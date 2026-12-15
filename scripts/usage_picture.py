#!/usr/bin/env python3
"""Predispatch usage picture: Claude + Codex percent used and reset times.

Real local sources only:
- Claude: ~/.claude.json -> cachedUsageUtilization.utilization
  (five_hour / seven_day, utilization_precise percent, resets_at ISO)
- Codex: latest ~/.codex/sessions/**/rollout-*.jsonl event payload
  rate_limits (primary=5h window, secondary=week, used_percent, resets_at epoch)

Prints percentages only - no account ids, tokens, or session content.
Unknown source prints UNKNOWN. Exit 0 if at least one source read, else 2.
--guard mode: ALLOW|BLOCK|UNKNOWN lines per window, BLOCK at >=90%;
exit 3 if any BLOCK, else 4 if any UNKNOWN, else 0.
"""
import glob
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def claude_picture(home=None):
    path = (Path.home() if home is None else Path(home)) / ".claude.json"
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        util = data["cachedUsageUtilization"]["utilization"]
    except Exception:
        return None
    out = {}
    for key in ("five_hour", "seven_day"):
        w = util.get(key)
        if w:
            out[key] = (w.get("utilization_precise", w.get("utilization")), w.get("resets_at"))
    return out or None


def codex_picture(home=None):
    home = Path.home() if home is None else Path(home)
    files = sorted(
        glob.glob(str(home / ".codex" / "sessions" / "**" / "*.jsonl"), recursive=True),
        key=lambda p: Path(p).stat().st_mtime, reverse=True)
    best = None
    for path in files[:5]:
        for line in open(path, encoding="utf-8", errors="replace"):
            if "rate_limits" in line:
                try:
                    rl = json.loads(line).get("payload", {}).get("rate_limits")
                except Exception:
                    continue
                if rl:
                    best = rl
        if best:
            break
    if not best:
        return None
    out = {}
    for name, key in (("primary_5h", "primary"), ("secondary_week", "secondary")):
        w = best.get(key)
        if w and w.get("used_percent") is not None:
            reset = w.get("resets_at")
            iso = datetime.fromtimestamp(reset, timezone.utc).isoformat() if reset else None
            out[name] = (w["used_percent"], iso)
    return out or None


def _guard(home=None):
    pictures = {"claude": claude_picture(home), "codex": codex_picture(home)}
    windows = {
        "claude": ("five_hour", "seven_day"),
        "codex": ("primary_5h", "secondary_week"),
    }
    blocked = unknown = False
    for provider, names in windows.items():
        pic = pictures[provider]
        for window in names:
            entry = pic.get(window) if pic else None
            pct = entry[0] if entry else None
            try:
                value = float(pct)
            except (TypeError, ValueError):
                print(f"UNKNOWN {provider} {window} ? resets ?")
                unknown = True
                continue
            status = "BLOCK" if value >= 90 else "ALLOW"
            blocked = blocked or status == "BLOCK"
            print(f"{status} {provider} {window} {pct}% resets {entry[1] or '?'}")
    return 3 if blocked else 4 if unknown else 0


def main(argv=None, home=None):
    if argv is None:
        argv = sys.argv[1:]
    if "--guard" in argv:
        return _guard(home)
    found = 0
    for label, fn in (("claude", claude_picture), ("codex", codex_picture)):
        pic = fn(home)
        if not pic:
            print(f"{label}: UNKNOWN")
            continue
        found += 1
        for window, (pct, reset) in pic.items():
            print(f"{label} {window}: {pct}% used, resets {reset}")
    return 0 if found else 2


if __name__ == "__main__":
    sys.exit(main())

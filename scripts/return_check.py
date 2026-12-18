"""Return check: reject partial work, accept a complete PASS or an honest FAIL."""
import argparse
import re
import subprocess
import sys
from pathlib import Path

from ticket_lint import canonical_rules, check_ids, may_touch, rules_block

FIELDS = ["STATUS", "Attempt", "Identity", "Skills", "Commits",
          "Gate", "Checks", "Files", "UNCHECKED", "Notes"]
TEMPLATE = Path(__file__).resolve().parents[1] / "templates" / "return.md"
PLACEHOLDER = re.compile(r"<[^<>\n]+>")
EVIDENCE = re.compile(r"^(PASS|FAIL) (.+) exit=(-?\d+)\b")


def _fields(text):
    matches = list(re.finditer(r"^(" + "|".join(FIELDS) + r"):[ \t]*", text, re.M))
    found = [match[1] for match in matches]
    values = {
        match[1]: text[match.end():matches[i + 1].start() if i + 1 < len(matches) else len(text)].strip()
        for i, match in enumerate(matches)
    }
    return found, values


def check(ticket_text, return_text, actual_files=None, base_dir=None):
    """Return (verdict, reasons) for one Return against its ticket."""
    reasons = []
    found, values = _fields(return_text)
    missing = [field for field in FIELDS if field not in found]
    repeated = [field for field in FIELDS if found.count(field) > 1]
    if missing:
        reasons.append(f"Missing Return fields: {', '.join(missing)}")
    if repeated:
        reasons.append(f"Repeated Return fields: {', '.join(repeated)}")
    if not missing and not repeated and found != FIELDS:
        reasons.append("Return fields out of order")
    if reasons:
        return "REJECT", reasons
    empty = [field for field in FIELDS if not values[field]]
    if empty:
        return "REJECT", [f"Empty Return fields: {', '.join(empty)}"]

    status = values["STATUS"].splitlines()[0].strip()
    if status not in ("PASS", "FAIL"):
        reasons.append(f"STATUS must be PASS or FAIL, got {status!r}")
    template_tokens = set(PLACEHOLDER.findall(TEMPLATE.read_text(encoding="utf-8")))
    left = sorted(template_tokens & set(PLACEHOLDER.findall(return_text)))
    if left:
        reasons.append(f"Raw template tokens left: {', '.join(left)}")
    if "WP-000" in return_text:
        reasons.append("Raw template text left: WP-000")
    if "missing" in values["Skills"].lower():
        reasons.append("Skills report contains missing")
    if rules_block(ticket_text) == canonical_rules() and status == "PASS":
        skills = values["Skills"]
        if re.search(r"\bgsd=lite\b", skills):
            reasons.append("GSD-lite forbidden: lane stop")
        elif not re.search(r"\bgsd=core:\S+", skills):
            reasons.append("GSD load proof missing: lane stop")

    files = set(re.findall(r"^- (.+)$", values["Files"], re.M))
    outside = sorted(files - set(may_touch(ticket_text)))
    if outside:
        reasons.append(f"SCOPE: Files outside May touch: {', '.join(outside)}")
    if actual_files is not None and set(actual_files) != files:
        actual = set(actual_files)
        reasons.append("FILES: actual files differ: "
                       f"missing={sorted(files - actual)} extra={sorted(actual - files)}")
    if base_dir is not None:
        base = Path(base_dir)
        for path in sorted(files):
            if not (base / path).exists():
                reasons.append(f"FALSE_CLAIM: claimed file does not exist: {path}")
    if reasons:
        return "REJECT", reasons
    if status == "FAIL":
        return "HONEST_FAIL", []

    if values["UNCHECKED"] != "none":
        reasons.append("UNCHECKED is not none")
    gate = values["Gate"].splitlines()
    if len(gate) < 2 or not any(re.match(r"exit=0\b", line.strip()) for line in gate[1:]):
        reasons.append("Gate block has no exit=0")
    evidence = {}
    for line in values["Checks"].splitlines():
        match = re.match(r"^- (C-\d+):", line)
        if not match:
            continue
        parsed = EVIDENCE.match(line.split(":", 1)[1].strip())
        if not parsed:
            reasons.append(f"Incomplete check evidence: {line.strip()}")
            continue
        evidence.setdefault(match[1], set()).add(parsed[1])
    for check_id, _ in check_ids(ticket_text):
        if "PASS" not in evidence.get(check_id, set()):
            reasons.append(f"Check {check_id} absent or not PASS")
    if reasons:
        return "REJECT", reasons
    return "ACCEPT", []


def _actual_files(repo, return_text):
    _, values = _fields(return_text)
    identity = dict(re.findall(r"\b(branch|base|head)=(\S+)", values.get("Identity", "")))
    if "base" not in identity or "head" not in identity:
        raise ValueError("Identity lacks base= or head=")
    result = subprocess.run(
        ["git", "-C", repo, "diff", "--name-only", "-z", identity["base"], identity["head"]],
        capture_output=True)
    if result.returncode:
        raise ValueError(result.stderr.decode("utf-8", "replace").strip() or "git diff failed")
    return [path for path in result.stdout.decode("utf-8").split("\0") if path]


def main(argv=None):
    parser = argparse.ArgumentParser(description="Return check: reject partial work.")
    parser.add_argument("ticket")
    parser.add_argument("return_file")
    parser.add_argument("--repo", help="compute actual files from Identity base/head in this git repo")
    parser.add_argument("--base-dir", help="claimed Files must exist under this dir (default: --repo)")
    args = parser.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ticket = Path(args.ticket).read_text(encoding="utf-8")
    report = Path(args.return_file).read_text(encoding="utf-8")
    actual = None
    if args.repo:
        try:
            actual = _actual_files(args.repo, report)
        except (ValueError, OSError) as error:
            print("REJECT")
            print(f"GIT: {error}")
            return 1
    verdict, reasons = check(ticket, report, actual,
                             base_dir=args.base_dir or args.repo)
    print(verdict)
    for reason in reasons:
        print(reason)
    return {"ACCEPT": 0, "HONEST_FAIL": 2}.get(verdict, 1)


if __name__ == "__main__":
    sys.exit(main())

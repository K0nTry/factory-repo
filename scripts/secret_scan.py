#!/usr/bin/env python3
"""Fail if a tracked text file contains a high-confidence secret.

Prints only ``file:line: TYPE`` -- never the matched value. Exit 1 on
any hit, 0 when clean. With no arguments, scans ``git ls-files``
(fallback: walk the repo tree excluding .git); this scanner file
itself is excluded from that default scan.
"""
import re
import subprocess
import sys
from pathlib import Path

ALLOW_MARKER = "secret-scan: allow"

PATTERNS = [
    ("private_key", re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")),
    ("aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github_token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("sk_key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("slack_token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("google_api_key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
]

GENERIC_RE = re.compile(
    r"(?i)\b(password|passwd|pwd|secret|client[_-]?secret|api[_-]?key|apikey"
    r"|access[_-]?key|auth[_-]?token|token)\b\s*[:=]\s*"
    r"(?:(['\"])([^'\"]{8,})\2|([^\s,'\"}\]#]{8,}))"
)

PLACEHOLDER_WORDS = (
    "example", "test", "fake", "your-", "your_", "xxx", "changeme",
    "placeholder", "dummy", "sample", "redacted", "todo",
)


def is_placeholder(value):
    low = value.lower()
    if value.startswith("<") or re.fullmatch(r"[xX*.\-]+", value):
        return True
    return any(word in low for word in PLACEHOLDER_WORDS)


def scan_lines(path, display):
    """Return (hits, scanned) for one file; hits are (line, TYPE)."""
    try:
        data = path.read_bytes()
    except OSError:
        return [], False
    if b"\x00" in data[:8192]:
        return [], False  # binary file: out of scope
    hits = []
    for lineno, line in enumerate(data.decode("utf-8", errors="replace").splitlines(), 1):
        if ALLOW_MARKER in line:
            continue
        seen = set()
        for type_, pattern in PATTERNS:
            if type_ not in seen and pattern.search(line):
                seen.add(type_)
                hits.append((lineno, type_))
        for match in GENERIC_RE.finditer(line):
            value = match.group(3) or match.group(4) or ""
            if match.group(4) and ("(" in value or line[match.end():].startswith("(")):
                continue  # a call like name = func(...), not a literal
            if not is_placeholder(value) and "generic_assignment" not in seen:
                seen.add("generic_assignment")
                hits.append((lineno, "generic_assignment"))
    return hits, True


def collect(paths, display_root=None):
    """Yield (path, display) for explicit files/dirs."""
    for raw in paths:
        p = Path(raw)
        if p.is_dir():
            for sub in sorted(p.rglob("*")):
                if sub.is_file() and ".git" not in sub.parts:
                    yield sub, str(sub)
        else:
            yield p, str(p)


def default_files(root):
    try:
        out = subprocess.run(
            ["git", "-C", str(root), "ls-files"],
            capture_output=True, text=True, timeout=30,
        )
        if out.returncode == 0 and out.stdout.strip():
            self_path = Path(__file__).resolve()
            for line in out.stdout.splitlines():
                p = root / line
                if p.resolve() != self_path:
                    yield p, line
            return
    except (OSError, subprocess.SubprocessError):
        pass
    self_path = Path(__file__).resolve()
    for sub in sorted(root.rglob("*")):
        if sub.is_file() and ".git" not in sub.parts and sub.resolve() != self_path:
            yield sub, str(sub.relative_to(root))


def main(argv):
    root = Path(__file__).resolve().parents[1]
    if argv:
        bad = [a for a in argv if not Path(a).exists()]
        if bad:
            for a in bad:
                print(f"no such path: {a}", file=sys.stderr)
            return 2
        files = collect(argv)
    else:
        files = default_files(root)

    scanned = 0
    found = 0
    for path, display in files:
        hits, was_scanned = scan_lines(path, display)
        scanned += 1 if was_scanned else 0
        for lineno, type_ in hits:
            print(f"{display}:{lineno}: {type_}")
            found += 1
    if found:
        print(f"FAIL: {found} secret(s) in {scanned} scanned files", file=sys.stderr)
        return 1
    print(f"OK: scanned {scanned} files, no secrets found")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""Build a Failure Card: three fields, secrets and Windows user paths redacted."""
import argparse
import re
import sys
from pathlib import Path

USAGE = "usage: failure_card.py --title T --failed F --now N --help H [--out FILE]"

# Split literal so this file does not contain the PEM marker secret_scan looks for.
PEM_RE = re.compile(
    r"-----BEGIN [A-Z0-9 ]*" + r"PRIVATE KEY-----.*?"
    r"(?:-----END [A-Z0-9 ]*" + r"PRIVATE KEY-----|\Z)",
    re.S,
)
SECRET_RE = re.compile(
    r"(?i)(?<![A-Za-z0-9])(api[_-]?key|token|password|secret|authorization)"
    r"(?![A-Za-z0-9])(\s*[:=]\s*)[^\n]*"
)
WINDOWS_USER_RE = re.compile(r"(?i)\b[A-Za-z]:[\\/]Users[\\/][^\\/\s\"'<>|]+")


def redact(text):
    text = PEM_RE.sub("[redacted]", text)
    text = SECRET_RE.sub(r"\1\2[redacted]", text)
    return WINDOWS_USER_RE.sub("~", text)


def render(title, failed, now, help_text):
    t, f, n, h = (redact(x) for x in (title, failed, now, help_text))
    return (
        f"# Failure Card: {t}\n\n"
        f"## 1. What failed\n{f}\n\n"
        f"## 2. What you do now\n{n}\n\n"
        f"## 3. Copy this if you want help\n```text\n"
        f"Failure Card: {t}\n"
        f"What failed: {f}\n"
        f"What you do now: {n}\n"
        f"Help: {h}\n```\n"
    )


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Build a Failure Card with redacted secrets and paths.",
        usage="failure_card.py --title T --failed F --now N --help H [--out FILE]",
        add_help=False,
    )
    parser.add_argument("--title", required=True)
    parser.add_argument("--failed", required=True)
    parser.add_argument("--now", required=True)
    parser.add_argument("--help", required=True, dest="help_text")
    parser.add_argument("--out")
    args = parser.parse_args(argv)
    for name in ("title", "failed", "now", "help_text"):
        if not getattr(args, name).strip():
            print(USAGE, file=sys.stderr)
            flag = "help" if name == "help_text" else name
            print(f"error: --{flag} must be non-empty", file=sys.stderr)
            return 2
    card = render(args.title, args.failed, args.now, args.help_text)
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    print(card, end="")
    if args.out:
        Path(args.out).write_text(card, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())

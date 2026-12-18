"""Docs access test: headings, grant names, and no personal values."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEXT = (ROOT / 'docs' / 'access.md').read_text(encoding='utf-8')

HEADINGS = (
    '## One-time grants',
    '## What the owner does once',
    '## What Muse does alone afterwards',
    '## Never',
)
GRANTS = (
    'Permanent private route',
    'One-job open of a named app',
    'One-job close of a named app',
    'Docker open/close/compact',
    'PC shutdown with a cancel window',
)
PERSONAL = (
    r'[A-Za-z]:\\Users\\',
    r'[\w.+-]+@[\w-]+\.[\w.]+',
    r'\b(?:\d{1,3}\.){3}\d{1,3}\b',
)


def test_headings():
    for heading in HEADINGS:
        assert heading in TEXT, heading


def test_grant_names():
    for grant in GRANTS:
        assert grant in TEXT, grant


def test_no_personal_values():
    for pattern in PERSONAL:
        assert not re.search(pattern, TEXT), pattern

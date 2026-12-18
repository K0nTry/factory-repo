"""Muse guide test: seven headings in order and four lesson-route layer names."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs" / "muse.md"
TEXT = DOC.read_text(encoding="utf-8")

HEADINGS = [
    "Start",
    "Intent card",
    "Goal confirmation",
    "Intent lock",
    "Judge the whole result",
    "Messages to the owner",
    "Lesson-route",
]
LAYERS = ["script check", "template", "rulebook line", "Muse guide line"]


def test_seven_headings_in_order():
    found = [line[3:].strip() for line in TEXT.splitlines() if line.startswith("## ")]
    assert found == HEADINGS


def test_four_layer_names_in_order():
    for layer in LAYERS:
        assert layer in TEXT, layer
    positions = [TEXT.index(layer) for layer in LAYERS]
    assert positions == sorted(positions)

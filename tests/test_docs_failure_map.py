"""Failure map test: F0-F18 rows each carry a non-empty permitted move; F0 text present."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEXT = (ROOT / 'docs' / 'failure-map.md').read_text(encoding='utf-8')


def rows():
    table = {}
    for line in TEXT.splitlines():
        cells = [cell.strip() for cell in line.strip().strip('|').split('|')]
        if len(cells) == 3 and cells[0].startswith('F') and cells[0][1:].isdigit():
            table[cells[0]] = cells
    return table


def test_rows_have_moves():
    table = rows()
    for number in range(19):
        fid = 'F%d' % number
        assert fid in table, fid
        assert table[fid][2], '%s has an empty move' % fid


def test_f0_text_present():
    assert '| F0 | Anything not in this table |' in TEXT
    assert 'lesson-route' in TEXT

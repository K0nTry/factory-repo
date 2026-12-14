import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / 'templates'
sys.path.insert(0, str(ROOT / 'scripts'))
from ticket_lint import lint


def _read(name):
    return (TEMPLATES / name).read_text(encoding='utf-8')


def test_spec_fields():
    lines = [line for line in _read('SPEC.md').splitlines() if line.strip()]
    fields = ['Goal:', 'Why:', 'Done means:', 'Not doing:', 'Target:',
              'Paid calls allowed:', 'Owner decisions:']
    assert lines[0] == '# SPEC'
    assert len(lines) == 1 + len(fields)
    for line, field in zip(lines[1:], fields):
        assert line.startswith(field + ' '), line


def test_plan_and_ticket_lint_clean():
    plan = _read('PLAN.md')
    ticket = _read('ticket.md')
    assert lint(plan, {'ticket.md': ticket}, [], []) == []
    for section in ['Context:', 'Architecture (ARCH):', 'Non-goals:',
                    'Allowed paths:', 'Frozen:', 'Work packages:', 'Checks:',
                    'Paid calls planned:']:
        assert section in plan
    for field in ['Milestone:', 'Difficulty:', 'Depends on:', 'May touch:',
                  'Tasks:', 'Gate:']:
        assert field in plan
    assert 'C-01: exact check text from PLAN' in plan
    assert 'Gate resource:' in plan and 'distinct name per WP' in plan
    assert 'Gate resource:' in ticket and 'same distinct name as PLAN' in ticket
    assert 'exactly one Notes field' in ticket


def test_state_max_15_lines():
    lines = _read('STATE.md').splitlines()
    assert len(lines) <= 15
    fields = ['Job:', 'Updated:', 'Goal:', 'Phase:', 'Decisions:', 'VERIFIED:',
              'NOT VERIFIED:', 'Attempts:', 'Paid calls used:', 'Stop reason:',
              'Next:', 'Result:']
    for field in fields:
        assert sum(line.startswith(field) for line in lines) == 1, field
    phase = next(line for line in lines if line.startswith('Phase:'))
    for word in ['setup', 'split', 'build', 'verify', 'deliver', 'judged', 'STOPPED']:
        assert word in phase


def test_review_fields():
    review = _read('review.md')
    for field in ['Repo and commit:', 'Goal:', 'Product criteria:', 'What changed:',
                  'How to check it yourself:', 'Evidence:', 'UNPROVEN:', 'Questions:']:
        assert field in review
    criteria = [
        'installs cleanly at the correct path',
        'one clear place to look',
        "the friend's Muse can act as supervisor/translator",
        'goal in, result out, owner never in technical gates',
        'failures stop cleanly, never silently pass',
        'cost controlled',
        'shareable and reviewable with no secrets or personal data',
    ]
    for criterion in criteria:
        assert criterion in review
    assert review.count('<PASS|FAIL>') == 7
    assert review.count('<file>:<line>') == 7
    assert 'Do not trust our evidence; check the code.' in review

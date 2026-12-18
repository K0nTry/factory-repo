import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))
from ticket_lint import lint
from gate import run_gate
from heartbeat import is_stale

PLAN = "C-01: login works\nC-02: logout works\n"
GOOD = """# WP-001
Milestone: M1
Harness: opencode
Lane: builder
Model: opencode/muse-ember-1.1-free
Effort: max
Paid: no
Approval: not-required
May touch:
- src/login.py
Tasks:
1. implement
Checks:
- C-01: login works
- C-02: logout works
Gate: pytest -q
Rules:
Never push, merge, rebase, reset, switch branch, or touch main.
"""
BAD = GOOD.replace('logout works', 'logout maybe').replace('src/login.py', 'src/frozen.py')

def test_lint_pass():
    assert lint(PLAN, {'WP-001': GOOD}, ['src/'], ['src/frozen.py']) == []

def test_lint_catches_drift_and_frozen():
    errs = lint(PLAN, {'WP-001': BAD}, ['src/'], ['src/frozen.py'])
    assert any('differs' in e for e in errs)
    assert any('frozen' in e for e in errs)

def test_gate_exit_codes():
    assert run_gate('python -c "raise SystemExit(0)"')[0] == 0
    assert run_gate('python -c "raise SystemExit(1)"')[0] != 0

def test_heartbeat_stale(tmp_path):
    state = tmp_path / 'STATE.md'
    state.write_text('running')
    now = state.stat().st_mtime
    assert not is_stale(state, 30, now=now + 60)
    assert is_stale(state, 30, now=now + 31 * 60)

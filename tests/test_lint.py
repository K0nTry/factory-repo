import subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))
from ticket_lint import lint

ROOT = Path(__file__).resolve().parent.parent
LINT = ROOT / 'scripts' / 'ticket_lint.py'
PLAN_TEXT = 'C-01: exact check text from PLAN\n'
RULES = """Rules:
Load skills: unlazy (whole) and ponytail at level lite before work.
Use GSD Core execution-only if installed in this folder, else GSD-lite: do Tasks in order, run the Gate after each, one commit per task.
Edit and commit only May touch files. Never use git add -f. Never commit returns/, GATES.md, .unlazy/.
Never push, merge, rebase, reset, switch branch, or touch main.
Run every Check yourself and paste the real command, exit code and output. Anything not run goes under UNCHECKED.
Write the Return exactly in the Return format — exactly one Notes field, last and never repeated — then stop."""


def _ticket(checks='- C-01: one\n', may='- src/a.py\n'):
    return f'# WP-001\nMilestone: M1\nMay touch:\n{may}Tasks:\n1. do it\nChecks:\n{checks}Gate: python -m pytest -q\n'


def _run(*args):
    return subprocess.run([sys.executable, str(LINT), *map(str, args)], capture_output=True,
                          text=True, encoding='utf-8', errors='replace')


def _plan(tmp_path, text='C-01: one\n'):
    plan = tmp_path / 'PLAN.md'
    plan.write_text(text, encoding='utf-8')
    return plan


def test_dir_expansion(tmp_path):
    plan = _plan(tmp_path, 'C-01: one\nC-02: two\n')
    tickets = tmp_path / 'tickets'
    tickets.mkdir()
    (tickets / 'a.md').write_text(_ticket(), encoding='utf-8')
    (tickets / 'b.md').write_text(_ticket('- C-02: two\n'), encoding='utf-8')
    (tickets / 'c.txt').write_text('garbage', encoding='utf-8')
    proc = _run(plan, tickets)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert proc.stdout.strip() == 'PASS'


def test_allow_exact_file_not_neighbor(tmp_path):
    plan = _plan(tmp_path)
    ticket = tmp_path / 'WP-002.md'
    ticket.write_text(_ticket(may='- scripts/ticket_lint.py\n- scripts/ticket_lint.py.bak\n'),
                      encoding='utf-8')
    proc = _run(plan, ticket, '--allow', 'scripts/ticket_lint.py')
    assert proc.returncode == 1
    assert 'path outside milestone: scripts/ticket_lint.py.bak' in proc.stdout
    assert proc.stdout.count('path outside milestone') == 1
    proc = _run(plan, ticket, '--allow', 'scripts/')
    assert proc.returncode == 0, proc.stdout
    assert proc.stdout.strip() == 'PASS'


def test_frozen(tmp_path):
    plan = _plan(tmp_path)
    ticket = tmp_path / 'WP-002.md'
    ticket.write_text(_ticket(may='- tests/test_core.py\n'), encoding='utf-8')
    proc = _run(plan, ticket, '--frozen', 'tests/test_core.py')
    assert proc.returncode == 1
    assert 'frozen file in May touch: tests/test_core.py' in proc.stdout


def test_missing_may_touch(tmp_path):
    plan = _plan(tmp_path)
    ticket = tmp_path / 'WP-002.md'
    ticket.write_text(_ticket(may=''), encoding='utf-8')
    proc = _run(plan, ticket)
    assert proc.returncode == 1
    assert 'missing May touch' in proc.stdout


def test_rules_block():
    text = (ROOT / 'templates' / 'ticket.md').read_text(encoding='utf-8')
    assert RULES in text
    assert 'Return: write returns/WP-000.md (do not commit it) and stop. No merge, no next package.' in text
    assert not [line for line in RULES.splitlines()[1:] if line.startswith('- ')]


def test_utf8(tmp_path):
    plan = _plan(tmp_path, 'C-01: έλεγχος καλός\n')
    tickets = tmp_path / 'tickets'
    tickets.mkdir()
    (tickets / 'WP-003.md').write_text(
        _ticket('- C-01: έλεγχος καλός\n', '- δοκιμές/αρχείο.py\n'), encoding='utf-8')
    proc = _run(plan, tickets)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert proc.stdout.strip() == 'PASS'
    proc = _run(plan, tickets, '--allow', 'src/')
    assert proc.returncode == 1
    assert 'δοκιμές/αρχείο.py' in proc.stdout


def test_template_lints_clean():
    path = ROOT / 'templates' / 'ticket.md'
    assert lint(PLAN_TEXT, {str(path): path.read_text(encoding='utf-8')}, [], []) == []

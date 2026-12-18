import subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))
from ticket_lint import NON_BUILDER_LANES, canonical_rules, lint

ROOT = Path(__file__).resolve().parent.parent
LINT = ROOT / 'scripts' / 'ticket_lint.py'
PLAN_TEXT = 'C-01: exact check text from PLAN\n'
RULES = """Rules:
Load skills: unlazy (whole) and ponytail at level lite before work.
Builder lanes: load GSD Core execution-only and report it as gsd=core:<loaded GSD skill name>; if it does not load, stop with STATUS: FAIL, gsd=missing and a Failure Card (never GSD-lite). Do Tasks in order, run the Gate after each, one commit per task.
Edit and commit only May touch files. Never use git add -f. Never commit returns/, GATES.md, .unlazy/.
Never push, merge, rebase, reset, switch branch, or touch main.
Run every Check yourself and paste the real command, exit code and output. Anything not run goes under UNCHECKED.
Write the Return exactly in the Return format — exactly one Notes field, last and never repeated — then stop."""


FIELDS = ('Harness: opencode\nLane: builder\nModel: opencode/muse-ember-1.1-free\n'
          'Effort: max\nPaid: no\nApproval: not-required\n')


def _ticket(checks='- C-01: one\n', may='- src/a.py\n', fields=FIELDS, rules=True):
    suffix = RULES + '\n' if rules is True else ('Rules:\n' if rules == 'empty' else '')
    return f'# WP-001\nMilestone: M1\n{fields}May touch:\n{may}Tasks:\n1. do it\nChecks:\n{checks}Gate: python -m pytest -q\n{suffix}'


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


def test_canonical_rules_lane_blocks():
    builder = canonical_rules()
    assert builder == RULES
    assert canonical_rules('builder') == builder
    non_builder = ('Rules:\n'
                   'Non-builder lane: text in, text out. Never edit, add, stage or commit repository files.\n'
                   'Write only the output this ticket names, under runs/<job>/, then stop.\n'
                   'Copy PLAN text verbatim (Goal, May touch, Checks, Gate, Rules); invent nothing.\n'
                   'Never push, merge, rebase, reset, switch branch, or touch main.\n'
                   'Anything you could not do goes in your reply under UNCHECKED.')
    assert canonical_rules('text') == non_builder
    for lane in NON_BUILDER_LANES:
        assert canonical_rules(lane) == non_builder
        assert canonical_rules(lane) != builder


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


def _fields(model='opencode/muse-ember-1.1-free', effort='max', paid='no',
            approval='not-required', harness='opencode', lane='builder'):
    lines = []
    if harness is not None:
        lines.append(f'Harness: {harness}')
    if lane is not None:
        lines.append(f'Lane: {lane}')
    if model is not None:
        lines.append(f'Model: {model}')
    if effort is not None:
        lines.append(f'Effort: {effort}')
    if paid is not None:
        lines.append(f'Paid: {paid}')
    if approval is not None:
        lines.append(f'Approval: {approval}')
    return '\n'.join(lines) + '\n' if lines else ''


def test_missing_dispatch_fields():
    for field, kw in (('Harness', dict(harness=None)), ('Lane', dict(lane=None)),
                      ('Model', dict(model=None)), ('Effort', dict(effort=None)),
                      ('Paid', dict(paid=None)), ('Approval', dict(approval=None))):
        errs = lint(PLAN_TEXT, {'t.md': _ticket(fields=_fields(**kw))}, [], [])
        assert f't.md: missing {field}' in errs, (field, errs)


def test_invalid_effort_and_paid():
    errs = lint(PLAN_TEXT, {'t.md': _ticket(fields=_fields(effort='turbo'))}, [], [])
    assert 't.md: invalid Effort: turbo' in errs
    errs = lint(PLAN_TEXT, {'t.md': _ticket(fields=_fields(paid='maybe'))}, [], [])
    assert 't.md: invalid Paid: maybe' in errs
    errs = lint(PLAN_TEXT, {'t.md': _ticket(fields=_fields(model='<model>'))}, [], [])
    assert 't.md: missing Model' in errs


def test_invalid_or_duplicate_difficulty():
    for fields, reason in [('Difficulty: XL\n', 'invalid Difficulty: XL'),
                           ('Difficulty:\n', 'invalid Difficulty: (empty)'),
                           ('Difficulty: S\nDifficulty: M\n', 'duplicate Difficulty')]:
        errs = lint('C-01: one\n', {'t.md': _ticket(fields=FIELDS + fields)}, [], [])
        assert errs == [f't.md: {reason}']


def test_paid_yes_requires_approval():
    errs = lint(PLAN_TEXT,
                {'t.md': _ticket(fields=_fields(paid='yes', approval='not-required'))},
                [], [])
    assert 't.md: Paid=yes without Approval' in errs
    errs = lint('C-01: one\n',
                {'t.md': _ticket(fields=_fields(paid='yes', approval='approved'))},
                [], [])
    assert errs == []


def test_paid_yes_fake_approval_blocked():
    for approval in ('n/a', 'N/A', 'none', '-', ''):
        errs = lint(PLAN_TEXT,
                    {'t.md': _ticket(fields=_fields(paid='yes', approval=approval))},
                    [], [])
        assert 't.md: Paid=yes without Approval' in errs, (approval, errs)


def test_approval_enum():
    for approval in ('n/a', 'N/A', 'none', 'pending', '', 'not-required',
                     'not_required_with_reason', 'owner-2026-12-16',
                     'not_required_with_reason: owner waived',
                     'not_required_with_reason-owner waived'):
        errs = lint(PLAN_TEXT,
                    {'t.md': _ticket(fields=_fields(paid='yes', approval=approval))},
                    [], [])
        assert 't.md: Paid=yes without Approval' in errs, (approval, errs)
    errs = lint(PLAN_TEXT,
                {'t.md': _ticket(fields=_fields(paid='yes', approval='rejected'))},
                [], [])
    assert 't.md: Approval rejected' in errs, errs
    for approval in ('approved', 'approved: owner-2026-12-16',
                     'approved owner-2026-12-16',
                     'owner-approved-2026-12-18-sol-medium-wave2'):
        errs = lint('C-01: one\n',
                    {'t.md': _ticket(fields=_fields(paid='yes', approval=approval))},
                    [], [])
        assert errs == [], (approval, errs)


def test_thinking_effort_allowed():
    fields = _fields(effort='thinking')
    assert lint('C-01: one\n', {'t.md': _ticket(fields=fields)}, [], []) == []


def test_wave2_sol_ticket_lints_clean():
    fields = _fields(harness='codex', lane='U1', model='gpt-6.2-sol', effort='medium',
                     paid='yes', approval='owner-approved-2026-12-18-sol-medium-wave2')
    assert lint('C-01: one\n', {'t.md': _ticket(fields=fields)}, [], []) == []


def test_missing_rules_block(tmp_path):
    errs = lint(PLAN_TEXT, {'t.md': _ticket(rules=False)}, [], [])
    assert 't.md: missing Rules' in errs
    errs = lint(PLAN_TEXT, {'t.md': _ticket(rules='empty')}, [], [])
    assert 't.md: missing Rules' in errs
    plan = _plan(tmp_path)
    ticket = tmp_path / 'WP-002.md'
    ticket.write_text(_ticket(rules=False), encoding='utf-8')
    proc = _run(plan, ticket)
    assert proc.returncode == 1
    assert 'missing Rules' in proc.stdout


def test_template_lints_clean():
    path = ROOT / 'templates' / 'ticket.md'
    assert lint(PLAN_TEXT, {str(path): path.read_text(encoding='utf-8')}, [], []) == []

import subprocess, sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))
import predispatch
from ticket_lint import canonical_rules

ROOT = Path(__file__).resolve().parent.parent
PREDISPATCH = ROOT / 'scripts' / 'predispatch.py'
BOARD_HEADER = ('| WP | Status | Wave | Depends on | Conflicts with | Owner |'
                ' Attempt | Updated | Note | Ticket |')


def _ticket(job, wp, paid='no', approval='not-required', model=None, effort='max',
            rules=None, harness='opencode', lane='builder', skills=None):
    tdir = job / 'tickets'
    tdir.mkdir(parents=True, exist_ok=True)
    block = canonical_rules() if rules is None else rules
    suffix = f'{block}\n' if block else ''
    if model is None:
        model = 'gpt-6.2-sol' if paid == 'yes' else 'opencode/muse-ember-1.1-free'
    fields = {'Harness': harness, 'Lane': lane, 'Model': model, 'Effort': effort,
              'Paid': paid, 'Approval': approval, 'Skills': skills}
    header = ''.join(f'{key}: {value}\n' for key, value in fields.items() if value is not None)
    path = tdir / f'{wp}.md'
    path.write_text(f'# {wp}\nMilestone: M1\n{header}{suffix}', encoding='utf-8')
    return path


def _board(job, rows):
    lines = [BOARD_HEADER, '| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for wp, status, attempt in rows:
        lines.append(f'| {wp} | {status} | 1 | none | - | - | {attempt} | - | - | - |')
    (job / 'BOARD.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')


def _guard(code, calls):
    def fn():
        calls.append(code)
        return code
    return fn


def test_free_allow_without_usage_call(tmp_path):
    job = tmp_path / 'job'
    _ticket(job, 'WP-001')
    _board(job, [('WP-001', 'TODO', 0)])
    calls = []
    decision, reasons, _f = predispatch.check(job, 'WP-001', guard_fn=_guard(3, calls))
    assert decision == 'ALLOW' and reasons == []
    assert calls == []


def test_paid_without_approval_block(tmp_path):
    job = tmp_path / 'job'
    _ticket(job, 'WP-001', paid='yes', approval='not-required')
    _board(job, [('WP-001', 'TODO', 0)])
    calls = []
    decision, reasons, _f = predispatch.check(job, 'WP-001', guard_fn=_guard(0, calls))
    assert decision == 'BLOCK'
    assert calls == []
    assert any('Paid=yes without Approval' in r for r in reasons)


def test_paid_fake_approval_block_no_guard_call(tmp_path):
    job = tmp_path / 'job'
    job.mkdir(parents=True)
    _board(job, [('WP-001', 'TODO', 0)])
    for approval in ('n/a', 'N/A', 'none', '-'):
        _ticket(job, 'WP-001', paid='yes', approval=approval)
        calls = []
        decision, reasons, _f = predispatch.check(job, 'WP-001', guard_fn=_guard(0, calls))
        assert decision == 'BLOCK', (approval, reasons)
        assert calls == [], approval
        assert any('Paid=yes without Approval' in r for r in reasons), (approval, reasons)


def test_paid_usage_block_and_unknown_block(tmp_path):
    job = tmp_path / 'job'
    _ticket(job, 'WP-001', paid='yes', approval='approved')
    _board(job, [('WP-001', 'TODO', 0)])
    decision, reasons, _f = predispatch.check(job, 'WP-001', guard_fn=lambda: 3)
    assert decision == 'BLOCK' and 'usage guard BLOCK' in reasons
    decision, reasons, _f = predispatch.check(job, 'WP-001', guard_fn=lambda: 4)
    assert decision == 'BLOCK' and 'usage guard UNKNOWN' in reasons
    decision, reasons, _f = predispatch.check(job, 'WP-001', guard_fn=lambda: 0)
    assert decision == 'ALLOW' and reasons == []


def test_second_concurrent_paid_block(tmp_path):
    job = tmp_path / 'job'
    _ticket(job, 'WP-001', paid='yes', approval='approved')
    _ticket(job, 'WP-002', paid='yes', approval='approved')
    _board(job, [('WP-001', 'RUNNING', 0), ('WP-002', 'TODO', 0)])
    decision, reasons, _f = predispatch.check(job, 'WP-002', guard_fn=lambda: 0)
    assert decision == 'BLOCK'
    assert any('max_concurrent_paid' in r for r in reasons)


def test_attempt_cap_block(tmp_path):
    job = tmp_path / 'job'
    _ticket(job, 'WP-001')
    _board(job, [('WP-001', 'TODO', 2)])
    decision, reasons, _f = predispatch.check(job, 'WP-001', guard_fn=lambda: 0)
    assert decision == 'BLOCK'
    assert any('attempt cap' in r for r in reasons)


def test_missing_ticket_block(tmp_path):
    job = tmp_path / 'job'
    job.mkdir()
    _board(job, [('WP-001', 'TODO', 0)])
    decision, reasons, _f = predispatch.check(job, 'WP-001', guard_fn=lambda: 0)
    assert decision == 'BLOCK' and 'missing ticket' in reasons


def test_log_line_appended(tmp_path):
    job = tmp_path / 'job'
    _ticket(job, 'WP-001', paid='yes', approval='not-required')
    _board(job, [('WP-001', 'TODO', 0)])
    predispatch.check_and_log(job, 'WP-001', guard_fn=lambda: 0)
    lines = (job / 'predispatch.log').read_text(encoding='utf-8').splitlines()
    assert len(lines) == 1
    assert 'ticket=WP-001' in lines[0] and 'paid=yes' in lines[0]
    assert 'decision=BLOCK' in lines[0] and 'model=' in lines[0]


def test_cli_exit_codes(tmp_path):
    job = tmp_path / 'job'
    _ticket(job, 'WP-001')
    _board(job, [('WP-001', 'TODO', 0)])
    proc = subprocess.run([sys.executable, str(PREDISPATCH), str(job), 'WP-001'],
                          capture_output=True, text=True, encoding='utf-8',
                          errors='replace')
    assert proc.returncode == 0 and proc.stdout.strip() == 'ALLOW WP-001'
    _ticket(job, 'WP-001', paid='yes', approval='not-required')
    proc = subprocess.run([sys.executable, str(PREDISPATCH), str(job), 'WP-001'],
                          capture_output=True, text=True, encoding='utf-8',
                          errors='replace')
    assert proc.returncode == 3
    assert proc.stdout.startswith('BLOCK WP-001:')
    assert 'Paid=yes without Approval' in proc.stdout


def test_missing_rules_block_and_cli_exit_3(tmp_path):
    job = tmp_path / 'job'
    _ticket(job, 'WP-001', rules='')
    _board(job, [('WP-001', 'TODO', 0)])
    decision, reasons, _f = predispatch.check(job, 'WP-001', guard_fn=lambda: 0)
    assert decision == 'BLOCK' and 'missing Rules' in reasons
    proc = subprocess.run([sys.executable, str(PREDISPATCH), str(job), 'WP-001'],
                          capture_output=True, text=True, encoding='utf-8',
                          errors='replace')
    assert proc.returncode == 3
    assert proc.stdout.startswith('BLOCK WP-001:')
    assert 'missing Rules' in proc.stdout


def test_altered_rules_block(tmp_path):
    job = tmp_path / 'job'
    altered = canonical_rules().replace('level lite', 'level full', 1)
    assert altered != canonical_rules()
    _ticket(job, 'WP-001', rules=altered)
    _board(job, [('WP-001', 'TODO', 0)])
    decision, reasons, _f = predispatch.check(job, 'WP-001', guard_fn=lambda: 0)
    assert decision == 'BLOCK'
    assert 'Rules differs from canonical template' in reasons


def test_canonical_rules_allow(tmp_path):
    job = tmp_path / 'job'
    _ticket(job, 'WP-001')
    _board(job, [('WP-001', 'TODO', 0)])
    decision, reasons, _f = predispatch.check(job, 'WP-001', guard_fn=lambda: 0)
    assert decision == 'ALLOW' and reasons == []


def test_paid_sol_medium_with_wave2_owner_approval(tmp_path):
    _ticket(tmp_path, 'WP-001', harness='codex', lane='U1', model='gpt-6.2-sol',
            effort='medium', paid='yes', approval='owner-approved-2026-12-18-sol-medium-wave2')
    _board(tmp_path, [('WP-001', 'TODO', 0)])
    calls = []
    decision, reasons, _ = predispatch.check(
        tmp_path, 'WP-001', harness='codex', guard_fn=_guard(0, calls))
    assert (decision, reasons, calls) == ('ALLOW', [], [0])


def test_ember_orchestrator_with_fable_loop(tmp_path):
    _ticket(tmp_path, 'WP-001', lane='orchestrator', effort='thinking', skills='fable-loop')
    assert predispatch.check(tmp_path, 'WP-001')[:2] == ('ALLOW', [])


@pytest.mark.parametrize(('declared', 'selected', 'reason'), [
    ('pi', None, 'builder harness pi is not allowed'),
    ('codex', 'pi', 'builder harness pi is not allowed'),
    ('codex', 'opencode', 'selected harness differs from ticket Harness'),
])
def test_builder_harness_block(tmp_path, declared, selected, reason):
    _ticket(tmp_path, 'WP-001', harness=declared, lane='U1')
    command = [sys.executable, str(PREDISPATCH), str(tmp_path), 'WP-001']
    if selected is not None:
        command.extend(['--harness', selected])
    proc = subprocess.run(command, capture_output=True, text=True, encoding='utf-8')
    assert proc.returncode == 3 and proc.stdout.startswith('BLOCK WP-001:')
    assert reason in proc.stdout


@pytest.mark.parametrize('skills', [None, 'unlazy', 'fable-loop-disabled'])
def test_orchestrator_without_fable_loop_blocks(tmp_path, skills):
    _ticket(tmp_path, 'WP-001', lane='orchestrator', skills=skills)
    decision, reasons, _ = predispatch.check(tmp_path, 'WP-001')
    assert (decision, reasons) == ('BLOCK', ['orchestrator requires Skills: fable-loop'])


def test_two_active_qwen_lanes_block(tmp_path):
    _ticket(tmp_path, 'WP-001', lane='U1', model='opencode/qwen3-coder')
    _ticket(tmp_path, 'WP-002', lane='U2', model='openrouter/Qwen/qwen3-coder:free')
    _ticket(tmp_path, 'WP-003', lane='U3')
    _board(tmp_path, [('WP-001', 'RUNNING', 0), ('WP-002', 'VERIFY', 0),
                      ('WP-003', 'TODO', 0)])
    decision, reasons, _ = predispatch.check(tmp_path, 'WP-003')
    assert decision == 'BLOCK' and any('active qwen lane' in reason for reason in reasons)


def test_qwen_dispatch_counts_candidate_and_ignores_finished_lanes(tmp_path):
    for wp in ('WP-001', 'WP-002'):
        _ticket(tmp_path, wp, lane=wp, model='opencode/qwen3-coder')
    for status, expected in (('RUNNING', 'BLOCK'), ('DONE', 'ALLOW')):
        _board(tmp_path, [('WP-001', status, 0), ('WP-002', 'TODO', 0)])
        assert predispatch.check(tmp_path, 'WP-002')[0] == expected


@pytest.mark.parametrize('missing', ['Harness', 'Lane', 'Model', 'Effort', 'Paid', 'Approval'])
def test_missing_dispatch_field_blocks(tmp_path, missing):
    path = _ticket(tmp_path, 'WP-001')
    lines = path.read_text(encoding='utf-8').splitlines(keepends=True)
    path.write_text(''.join(line for line in lines if not line.startswith(f'{missing}:')),
                    encoding='utf-8')
    decision, reasons, _ = predispatch.check(tmp_path, 'WP-001')
    assert decision == 'BLOCK' and f'missing {missing}' in reasons


@pytest.mark.parametrize(('overrides', 'reason'), [
    ({'effort': 'turbo'}, 'invalid Effort: turbo'),
    ({'paid': 'maybe'}, 'invalid Paid: maybe'),
    ({'paid': 'yes', 'approval': 'rejected'}, 'Approval rejected'),
    ({'paid': 'yes', 'approval': 'not_required_with_reason: waived'}, 'Paid=yes without Approval'),
    ({'paid': 'yes', 'approval': 'approved', 'model': 'opencode/muse-ember-1.1-free'},
     'Paid=yes disagrees with free Model'),
])
def test_inconsistent_dispatch_field_blocks(tmp_path, overrides, reason):
    _ticket(tmp_path, 'WP-001', **overrides)
    calls = []
    decision, reasons, _ = predispatch.check(
        tmp_path, 'WP-001', policy={**predispatch.DEFAULTS, 'paid_requires_approval': False},
        guard_fn=_guard(0, calls))
    assert decision == 'BLOCK' and reason in reasons
    assert calls == []


def test_conflicting_model_declarations_block(tmp_path):
    path = _ticket(tmp_path, 'WP-001')
    text = path.read_text(encoding='utf-8').replace('Effort:', 'Model: gpt-6.2-sol\nEffort:')
    path.write_text(text, encoding='utf-8')
    decision, reasons, _ = predispatch.check(tmp_path, 'WP-001')
    assert decision == 'BLOCK' and 'duplicate Model' in reasons

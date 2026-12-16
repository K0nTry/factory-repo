import subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))
import predispatch
from ticket_lint import canonical_rules

ROOT = Path(__file__).resolve().parent.parent
PREDISPATCH = ROOT / 'scripts' / 'predispatch.py'
BOARD_HEADER = ('| WP | Status | Wave | Depends on | Conflicts with | Owner |'
                ' Attempt | Updated | Note | Ticket |')


def _ticket(job, wp, paid='no', approval='not-required', model='opencode/muse-ember-1.1-free',
            effort='max', rules=None):
    tdir = job / 'tickets'
    tdir.mkdir(parents=True, exist_ok=True)
    block = canonical_rules() if rules is None else rules
    suffix = f'{block}\n' if block else ''
    (tdir / f'{wp}.md').write_text(
        f'# {wp}\nMilestone: M1\nModel: {model}\nEffort: {effort}\n'
        f'Paid: {paid}\nApproval: {approval}\n{suffix}', encoding='utf-8')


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

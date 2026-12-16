import subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))
import run_ledger
import run_report

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / 'scripts' / 'run_report.py'


def _record(**over):
    rec = {
        'run_id': 'run-1', 'ticket_id': 'WP-001',
        'started_at': '2026-12-16T10:00', 'ended_at': '2026-12-16T10:30',
        'model': 'opencode/muse-ember-1.1-free', 'effort': 'max',
        'role': 'builder', 'gate_verdict': 'pass', 'gate_checks': ['C-1'],
        'approval': 'owner-2026-12-16', 'claims': ['scripts/x.py'],
        'proof_artifacts': ['scripts/x.py'], 'outcome': 'DONE',
        'bounce_count': 0, 'defects': [], 'owner_interventions': 0,
    }
    rec.update(over)
    return rec


def _defect(**over):
    d = {'class': 'FALSE_CLAIM', 'stage_introduced': 'build',
         'stage_caught': 'close-out', 'catcher': 'owner', 'repeat_of': None,
         'fence_status': 'fenced'}
    d.update(over)
    return d


def _records():
    # run-1: DONE bounce 0, no mismatch. run-2: DONE bounce 1, mismatch.
    # run-3: failed, no mismatch. 4 defects: one repeat_of, one same
    # class+cause as an earlier defect -> 2 repeats out of 4.
    return [
        _record(run_id='run-1', defects=[
            _defect(cause='claimed missing path'),
            _defect(**{'class': 'OMITTED_RULES', 'stage_introduced': 'dispatch',
                       'stage_caught': 'predispatch', 'catcher': 'gate',
                       'cause': 'rules omitted'})]),
        _record(run_id='run-2', bounce_count=1,
                claims=['scripts/y.py', 'evidence/missing.log'],
                proof_artifacts=['scripts/y.py'], defects=[
                    _defect(catcher='verifier', cause='claimed missing path'),
                    _defect(**{'class': 'APPROVAL_AMBIGUITY',
                               'stage_introduced': 'dispatch',
                               'stage_caught': 'predispatch',
                               'cause': 'approval unclear',
                               'repeat_of': 'DEF-0'})]),
        _record(run_id='run-3', outcome='failed',
                claims=['scripts/z.py'], proof_artifacts=['scripts/z.py']),
    ]


def test_defects_by_class_and_catcher_split():
    stats = run_report.compute(_records())
    assert stats['total_runs'] == 3
    assert stats['defects_by_class'] == {
        'FALSE_CLAIM': 2, 'OMITTED_RULES': 1, 'APPROVAL_AMBIGUITY': 1}
    assert stats['catcher_split'] == {'owner': 2, 'gate': 1, 'verifier': 1}
    assert stats['owner_caught'] == 2


def test_repeat_rate_explicit_and_same_cause():
    stats = run_report.compute(_records())
    assert stats['repeat_error_rate'] == 0.5


def test_repeat_cause_fallback_is_stage_introduced():
    records = [
        _record(run_id='a', defects=[_defect(cause='build')]),
        _record(run_id='b', defects=[_defect()]),  # no cause -> 'build'
    ]
    assert run_report.compute(records)['repeat_error_rate'] == 0.5


def test_first_pass_yield_and_mismatch_rate():
    stats = run_report.compute(_records())
    assert stats['first_pass_yield'] == 1 / 3
    assert stats['claim_proof_mismatch_rate'] == 1 / 3


def test_compute_empty_records():
    stats = run_report.compute([])
    assert stats == {
        'total_runs': 0, 'defects_by_class': {}, 'catcher_split': {},
        'owner_caught': 0, 'repeat_error_rate': 0.0,
        'first_pass_yield': 0.0, 'claim_proof_mismatch_rate': 0.0}


def test_markdown_has_numbers_and_previous_runs():
    text = run_report.markdown(_records())
    assert text.startswith('# Run report')
    assert '## This run' in text
    assert '## Previous runs' in text
    assert 'FALSE_CLAIM=2' in text
    assert 'owner-caught: 2' in text
    assert '0.50' in text  # repeat rate, and previous-runs yield/mismatch (1/2)


def test_markdown_no_records_and_single():
    text = run_report.markdown([])
    assert 'no records' in text
    assert 'no previous runs' in text
    single = run_report.markdown(_records()[:1])
    assert 'run-1' in single
    assert 'no previous runs' in single


def test_cli_exit0_prints_markdown(tmp_path):
    path = tmp_path / 'ledger.jsonl'
    for record in _records():
        run_ledger.append_record(path, record)
    proc = subprocess.run([sys.executable, str(REPORT), str(path)],
                          capture_output=True, text=True, encoding='utf-8',
                          errors='replace')
    assert proc.returncode == 0
    assert '# Run report' in proc.stdout
    assert '## Previous runs' in proc.stdout


def test_cli_missing_file_exit2(tmp_path):
    proc = subprocess.run(
        [sys.executable, str(REPORT), str(tmp_path / 'nope.jsonl')],
        capture_output=True, text=True, encoding='utf-8', errors='replace')
    assert proc.returncode == 2
    assert proc.stderr.strip()
    assert proc.stdout == ''

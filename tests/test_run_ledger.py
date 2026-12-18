import json, subprocess, sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))
import run_ledger

ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / 'scripts' / 'run_ledger.py'
REPORT = ROOT / 'scripts' / 'run_report.py'


def _record(**over):
    rec = {
        'run_id': 'run-1', 'ticket_id': 'WP-001',
        'started_at': '2026-12-16T10:00', 'ended_at': '2026-12-16T10:30',
        'model': 'opencode/muse-ember-1.1-free', 'effort': 'max',
        'role': 'builder', 'gate_verdict': 'pass', 'gate_checks': ['C-1'],
        'approval': 'owner-2026-12-16', 'claims': ['wrote scripts/x.py'],
        'proof_artifacts': ['evidence/x.log'], 'outcome': 'DONE',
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


def test_append_read_round_trip(tmp_path):
    path = tmp_path / 'runs' / 'ledger.jsonl'
    written = run_ledger.append_record(path, _record())
    assert written['run_id'] == 'run-1'
    assert written['components_invoked'] == []
    assert run_ledger.read_records(path) == [written]


def test_second_append_keeps_first(tmp_path):
    path = tmp_path / 'ledger.jsonl'
    first = run_ledger.append_record(path, _record())
    second = run_ledger.append_record(path, _record(run_id='run-2', outcome='failed'))
    lines = path.read_text(encoding='utf-8').splitlines()
    assert len(lines) == 2
    assert run_ledger.read_records(path) == [first, second]


def test_missing_field_names_it(tmp_path):
    rec = _record()
    del rec['outcome']
    with pytest.raises(ValueError, match='outcome'):
        run_ledger.append_record(tmp_path / 'ledger.jsonl', rec)
    assert not (tmp_path / 'ledger.jsonl').exists()


def test_invalid_outcome_and_catcher(tmp_path):
    with pytest.raises(ValueError, match='outcome'):
        run_ledger.append_record(tmp_path / 'ledger.jsonl', _record(outcome='ok'))
    rec = _record(defects=[_defect(catcher='builder')])
    with pytest.raises(ValueError, match='catcher'):
        run_ledger.append_record(tmp_path / 'ledger.jsonl', rec)
    rec = _record(defects=[_defect(fence_status='open')])
    with pytest.raises(ValueError, match='fence_status'):
        run_ledger.append_record(tmp_path / 'ledger.jsonl', rec)
    rec = _record(defects=[_defect()])
    del rec['defects'][0]['stage_caught']
    with pytest.raises(ValueError, match='stage_caught'):
        run_ledger.append_record(tmp_path / 'ledger.jsonl', rec)


def test_bool_and_negative_counters(tmp_path):
    for over in ({'bounce_count': True}, {'owner_interventions': -1}):
        with pytest.raises(ValueError, match='int >= 0'):
            run_ledger.append_record(tmp_path / 'ledger.jsonl', _record(**over))


def test_timestamps_required(tmp_path):
    for field in ('started_at', 'ended_at'):
        rec = _record()
        del rec[field]
        with pytest.raises(ValueError, match=field):
            run_ledger.append_record(tmp_path / 'ledger.jsonl', rec)


def test_report_prints_recorded_defect_classes(tmp_path):
    path = tmp_path / 'ledger.jsonl'
    classes = ('FALSE_CLAIM', 'WRONG_HARNESS')
    run_ledger.append_record(path, _record(defects=[_defect(**{'class': c}) for c in classes]))
    proc = subprocess.run([sys.executable, str(REPORT), str(path)],
                          capture_output=True, text=True, encoding='utf-8',
                          errors='replace')
    assert proc.returncode == 0, proc.stderr
    for cls in classes:
        assert cls in proc.stdout
    assert 'defects by class' in proc.stdout
    assert 'first-pass yield' in proc.stdout


def test_read_skips_blank_lines(tmp_path):
    path = tmp_path / 'ledger.jsonl'
    path.write_text('{"run_id": "a"}\n\n   \n{"run_id": "b"}\n', encoding='utf-8')
    assert [r['run_id'] for r in run_ledger.read_records(path)] == ['a', 'b']


def test_read_bad_json_names_line(tmp_path):
    path = tmp_path / 'ledger.jsonl'
    path.write_text('{"run_id": "a"}\nnot json\n', encoding='utf-8')
    with pytest.raises(ValueError, match=':2:'):
        run_ledger.read_records(path)


def test_cli_counts_records(tmp_path):
    path = tmp_path / 'ledger.jsonl'
    run_ledger.append_record(path, _record())
    proc = subprocess.run([sys.executable, str(LEDGER), str(path)],
                          capture_output=True, text=True, encoding='utf-8',
                          errors='replace')
    assert proc.returncode == 0 and proc.stdout.strip() == 'records=1'

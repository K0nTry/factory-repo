import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
from wiring_check import (defined_but_not_invoked, main as wiring_main,
                          invoked_components)

WIRING = ROOT / 'scripts' / 'wiring_check.py'


def _scripts(tmp_path):
    scripts = tmp_path / 'scripts'
    scripts.mkdir()
    for name in ('gate.py', 'predispatch.py', 'ledger.py'):
        (scripts / name).write_text('# stub\n', encoding='utf-8')
    return scripts


def _ledger(tmp_path, records):
    path = tmp_path / 'ledger.jsonl'
    path.write_text(''.join(json.dumps(r) + '\n' for r in records), encoding='utf-8')
    return path


def test_defined_but_not_invoked(tmp_path):
    scripts = _scripts(tmp_path)
    records = [{'components_invoked': ['gate']}, {'no_components_field': []}]
    assert invoked_components(records) == {'gate'}
    assert defined_but_not_invoked(scripts, records) == ['ledger', 'predispatch']


def test_cli_exit_1_lists_uninvoked(tmp_path):
    scripts = _scripts(tmp_path)
    ledger = _ledger(tmp_path, [{'components_invoked': ['gate']}])
    proc = subprocess.run([sys.executable, str(WIRING), str(ledger),
                           '--scripts-dir', str(scripts)],
                          capture_output=True, text=True, encoding='utf-8',
                          errors='replace')
    assert proc.returncode == 1
    assert proc.stdout.splitlines() == ['defined_but_not_invoked: ledger',
                                        'defined_but_not_invoked: predispatch']


def test_cli_exit_0_all_invoked(tmp_path):
    scripts = _scripts(tmp_path)
    ledger = _ledger(tmp_path, [{'components_invoked': ['gate', 'predispatch', 'ledger']}])
    proc = subprocess.run([sys.executable, str(WIRING), str(ledger),
                           '--scripts-dir', str(scripts)],
                          capture_output=True, text=True, encoding='utf-8',
                          errors='replace')
    assert proc.returncode == 0
    assert proc.stdout.strip() == 'OK all invoked'
    assert wiring_main([str(ledger), '--scripts-dir', str(scripts)]) == 0


def test_missing_ledger_reports_all(tmp_path):
    scripts = _scripts(tmp_path)
    proc = subprocess.run([sys.executable, str(WIRING), str(tmp_path / 'absent.jsonl'),
                           '--scripts-dir', str(scripts)],
                          capture_output=True, text=True, encoding='utf-8',
                          errors='replace')
    assert proc.returncode == 1
    assert proc.stdout.splitlines() == [
        'defined_but_not_invoked: gate',
        'defined_but_not_invoked: ledger',
        'defined_but_not_invoked: predispatch',
    ]

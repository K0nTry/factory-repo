"""Seed journey: zero-credential first 5 minutes against a temp target."""
import contextlib
import csv
import io
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / 'scripts'
sys.path.insert(0, str(SCRIPTS))
import usage_picture  # noqa: E402

DOCS = ('GOAL.md', 'ROADMAP.md', 'DESIGN.md', 'DECISIONS.md', 'STATE.md')


def _run(script, *args):
    return subprocess.run(
        [sys.executable, str(SCRIPTS / script), *map(str, args)],
        capture_output=True, text=True, encoding='utf-8', errors='replace',
        timeout=15,
    )


def _out(proc):
    return proc.stdout + proc.stderr


def test_seed_journey_zero_credential(tmp_path):
    target = tmp_path / 'target'

    # 1. New project: the five starter docs exist.
    proc = _run('init_project.py', 'init-project', target)
    assert proc.returncode == 0, _out(proc)
    for name in DOCS:
        assert (target / 'docs' / name).is_file(), name

    # 2. New job: PLAN, STATE and BOARD exist under runs/job1.
    proc = _run('init_project.py', 'init-job', target, 'job1')
    assert proc.returncode == 0, _out(proc)
    job = target / 'runs' / 'job1'
    for name in ('PLAN.md', 'STATE.md', 'BOARD.md'):
        assert (job / name).is_file(), name

    # 3. Fresh templates fail check-project on placeholders (exit 1).
    proc = _run('init_project.py', 'check-project', target)
    assert proc.returncode == 1, _out(proc)
    for name in DOCS:
        assert f'placeholder: docs/{name}' in proc.stdout, proc.stdout

    # 4. Unconfirmed goal refuses board init; Failure Card renders refusal.
    proc = _run('board.py', 'init', '--plan', job / 'PLAN.md', job)
    assert proc.returncode != 0, _out(proc)
    refusal = _out(proc).strip()
    assert 'GOAL' in refusal, refusal
    card = _run(
        'failure_card.py',
        '--title', 'GOAL GATE',
        '--failed', refusal,
        '--now', 'Owner writes GOAL-REQUEST.md and confirms the goal',
        '--help', 'See core/flow.md',
    )
    assert card.returncode == 0, _out(card)
    for heading in ('## 1. What failed', '## 2. What you do now',
                    '## 3. Copy this if you want help'):
        assert heading in card.stdout, card.stdout
    assert refusal in card.stdout, card.stdout

    # 5. Heartbeat: FRESH exit 0, STALE exit 1 (script semantics).
    proc = _run('heartbeat.py', job / 'STATE.md', '5')
    status = proc.stdout.strip()
    assert status in ('FRESH', 'STALE'), status
    assert proc.returncode == {'FRESH': 0, 'STALE': 1}[status], _out(proc)

    # 6. Usage picture with an empty home reports UNKNOWN without crashing.
    empty_home = tmp_path / 'home'
    empty_home.mkdir()
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = usage_picture.main([], home=empty_home)
    out = buf.getvalue()
    assert code == 2, (code, out)
    assert 'claude: UNKNOWN' in out, out
    assert 'codex: UNKNOWN' in out, out

    # 7. proof_check accepts a complete 1-row wakeup CSV.
    wakeup = tmp_path / 'wakeup.csv'
    with open(wakeup, 'w', newline='', encoding='utf-8') as handle:
        writer = csv.writer(handle)
        writer.writerow(('setup', 'kind', 'injected_at', 'notified_at',
                         'timely', 'route', 'note'))
        writer.writerow(('A', 'finish', '2026-12-15T10:00:00Z',
                         '2026-12-15T10:00:30Z', 'yes', 'notify', 'seed'))
    proc = _run('proof_check.py', 'wakeup', wakeup)
    assert proc.returncode == 0, _out(proc)
    assert 'VERDICT PASS' in proc.stdout, proc.stdout

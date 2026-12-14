import subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / 'scripts'))
from gate import _sync_tests, red_green, run_gate
from heartbeat import status

ROOT = Path(__file__).resolve().parent.parent
IDENTITY = ['-c', 'user.name=test', '-c', 'user.email=' + 'test' + '@' + 'example.invalid']
CHECK = 'python -c "import impl, sys; sys.exit(0 if impl.VALUE == 2 else 1)"'


def _git(repo, *args):
    return subprocess.run(['git', *IDENTITY, *args], cwd=repo, capture_output=True, text=True,
                          encoding='utf-8', errors='replace')


def _commit(repo, message):
    _git(repo, 'add', '-A')
    done = _git(repo, 'commit', '-q', '-m', message)
    assert done.returncode == 0, done.stderr


def _repo(tmp_path, base_value, head_value):
    repo = tmp_path / 'repo'
    repo.mkdir()
    assert _git(repo, 'init', '-q').returncode == 0
    (repo / 'impl.py').write_text(f'VALUE = {base_value}\n', encoding='utf-8')
    _commit(repo, 'base')
    base = _git(repo, 'rev-parse', 'HEAD').stdout.strip()
    (repo / 'impl.py').write_text(f'VALUE = {head_value}\n', encoding='utf-8')
    (repo / 'test_value.py').write_text('import impl\n\ndef test_value():\n    assert impl.VALUE == 2\n', encoding='utf-8')
    _commit(repo, 'head')
    head = _git(repo, 'rev-parse', 'HEAD').stdout.strip()
    return repo, base, head


def test_run_gate_timeout():
    code, tail = run_gate([sys.executable, '-c', 'import time; time.sleep(2)'], timeout=0.2)
    assert code == 124
    assert tail.startswith('TIMEOUT after 0.2s')


def test_red_green_ok(tmp_path):
    repo, base, head = _repo(tmp_path, 1, 2)
    assert red_green(base, head, CHECK, repo=repo) == (1, 0, 'OK')


def test_red_green_not_red(tmp_path):
    repo, base, head = _repo(tmp_path, 2, 2)
    assert red_green(base, head, CHECK, repo=repo) == (0, 0, 'NOT RED ON BASE')


def test_red_green_not_green(tmp_path):
    repo, base, head = _repo(tmp_path, 1, 1)
    assert red_green(base, head, CHECK, repo=repo) == (1, 1, 'NOT GREEN ON HEAD')


def test_red_green_cleans_worktrees(tmp_path):
    repo, base, head = _repo(tmp_path, 1, 2)
    red_green(base, head, CHECK, repo=repo)
    listed = _git(repo, 'worktree', 'list', '--porcelain').stdout
    assert listed.count('worktree ') == 1


def test_heartbeat_missing(tmp_path):
    missing = tmp_path / 'STATE.md'
    assert status(missing) == 'MISSING'
    proc = subprocess.run([sys.executable, str(ROOT / 'scripts' / 'heartbeat.py'), str(missing)],
                          capture_output=True, text=True, encoding='utf-8', errors='replace')
    assert proc.returncode == 2
    assert proc.stdout.strip() == 'MISSING'


def test_head_test_bytes_used(tmp_path):
    repo, base, head = _repo(tmp_path, 1, 2)
    (repo / 'test_value.py').write_text('import impl\n\ndef test_value():\n    assert impl.VALUE == 1\n', encoding='utf-8')
    assert red_green(base, head, CHECK, repo=repo) == (1, 0, 'OK')


def test_committed_unicode_filename(tmp_path):
    repo, base, _ = _repo(tmp_path, 2, 2)
    name = 'test_δοκιμή.py'
    (repo / name).write_text('raise SystemExit(0)\n', encoding='utf-8')
    _commit(repo, 'add a test with a Greek filename')
    head = _git(repo, 'rev-parse', 'HEAD').stdout.strip()
    assert red_green(base, head, [sys.executable, name], repo=repo) == (0, 0, 'NOT RED ON BASE')


def test_head_test_sync(tmp_path):
    head, base = tmp_path / 'head', tmp_path / 'base'
    (head / 'tests').mkdir(parents=True)
    (base / 'tests').mkdir(parents=True)
    (head / 'tests' / 'test_new.py').write_text('new', encoding='utf-8')
    (base / 'tests' / 'test_old.py').write_text('old', encoding='utf-8')
    _sync_tests(head, base, ['tests/test_new.py', 'tests/test_old.py'])
    assert (base / 'tests' / 'test_new.py').read_text(encoding='utf-8') == 'new'
    assert not (base / 'tests' / 'test_old.py').exists()


def test_timeout_marker_with_long_output():
    command = [sys.executable, '-c',
               'import time; print("\\n".join(str(i) for i in range(200)), flush=True); time.sleep(5)']
    code, tail = run_gate(command, timeout=1)
    assert code == 124
    assert tail.startswith('TIMEOUT after 1s')
    assert '199' in tail
    assert len(tail.splitlines()) <= 41


def test_cli_preserves_argv(tmp_path):
    repo, base, head = _repo(tmp_path, 1, 2)
    proc = subprocess.run([sys.executable, str(ROOT / 'scripts' / 'gate.py'), '--red-green',
                           base, head, '--', sys.executable, '-c', 'import sys; sys.exit(0)'],
                          cwd=repo, capture_output=True, text=True, encoding='utf-8', errors='replace')
    assert proc.returncode == 1
    assert 'base exit=0' in proc.stdout
    assert 'head exit=0' in proc.stdout
    assert 'RED-GREEN: NOT RED ON BASE' in proc.stdout


def test_cli_quoted_shell(tmp_path):
    repo, base, head = _repo(tmp_path, 1, 2)
    command = f'"{sys.executable}" -c "import sys; sys.exit(3)"'
    proc = subprocess.run([sys.executable, str(ROOT / 'scripts' / 'gate.py'), '--red-green',
                           base, head, '--', command],
                          cwd=repo, capture_output=True, text=True, encoding='utf-8', errors='replace')
    assert proc.returncode == 1
    assert 'base exit=3' in proc.stdout
    assert 'head exit=3' in proc.stdout
    assert 'RED-GREEN: NOT GREEN ON HEAD' in proc.stdout

"""Run one Gate command, report exit code and last lines. Red-before-green is
checked by the orchestrator running this on base (must fail) and head (must pass)."""
import shutil, subprocess, sys, tempfile
from pathlib import Path

MAX_TAIL = 40


def _tail(out):
    return '\n'.join((out or '').splitlines()[-MAX_TAIL:])


def run_gate(command, cwd='.', timeout=60):
    try:
        proc = subprocess.run(command, shell=isinstance(command, str), cwd=cwd,
                              capture_output=True, text=True, encoding='utf-8',
                              errors='replace', timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        out, err = exc.output or '', exc.stderr or ''
        if isinstance(out, bytes):
            out = out.decode('utf-8', 'replace')
        if isinstance(err, bytes):
            err = err.decode('utf-8', 'replace')
        return 124, f'TIMEOUT after {timeout}s\n' + _tail(out + '\n' + err)
    return proc.returncode, _tail((proc.stdout or '') + '\n' + (proc.stderr or ''))


def _git(repo, *args):
    return subprocess.run(['git', '-C', repo, *args], capture_output=True, text=True,
                          encoding='utf-8', errors='replace')


def _sync_tests(head_wt, base_wt, names):
    for name in names:
        src, dst = Path(head_wt) / name, Path(base_wt) / name
        if src.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(src.read_text(encoding='utf-8'), encoding='utf-8')
        elif dst.exists():
            dst.unlink()


def red_green(base, head, command, repo='.'):
    """Prove the Gate fails on base and passes on head, in throwaway worktrees.
    Head's committed test bytes are copied into the base worktree so the new
    tests run against base code; the caller's checkout, branch and index stay
    untouched."""
    repo = str(Path(repo).resolve())
    names = _git(repo, 'diff', '--no-renames', '--name-only', '-z', base, head)
    if names.returncode != 0:
        raise RuntimeError(names.stderr.strip() or 'git diff failed')
    test_files = [name for name in names.stdout.split('\0') if name and Path(name).match('test_*.py')]
    tmp = tempfile.mkdtemp(prefix='gate-red-green-')
    base_wt, head_wt = str(Path(tmp) / 'base'), str(Path(tmp) / 'head')
    try:
        for wt, ref in ((base_wt, base), (head_wt, head)):
            added = _git(repo, 'worktree', 'add', '--detach', wt, ref)
            if added.returncode != 0:
                raise RuntimeError(added.stderr.strip() or 'git worktree add failed')
        _sync_tests(head_wt, base_wt, test_files)
        base_code, _ = run_gate(command, cwd=base_wt)
        head_code, _ = run_gate(command, cwd=head_wt)
    finally:
        for wt in (base_wt, head_wt):
            _git(repo, 'worktree', 'remove', '--force', wt)
        shutil.rmtree(tmp, ignore_errors=True)
    if base_code == 0:
        verdict = 'NOT RED ON BASE'
    elif head_code != 0:
        verdict = 'NOT GREEN ON HEAD'
    else:
        verdict = 'OK'
    return base_code, head_code, verdict


if __name__ == '__main__':
    args = sys.argv[1:]
    if args[:1] == ['--red-green']:
        if '--' not in args:
            print('usage: gate.py --red-green BASE HEAD -- COMMAND...', file=sys.stderr)
            sys.exit(2)
        sep = args.index('--')
        refs, cmd_args = args[1:sep], args[sep + 1:]
        if len(refs) != 2 or not cmd_args:
            print('usage: gate.py --red-green BASE HEAD -- COMMAND...', file=sys.stderr)
            sys.exit(2)
        command = cmd_args[0] if len(cmd_args) == 1 else cmd_args
        base_code, head_code, verdict = red_green(refs[0], refs[1], command)
        print(f'base exit={base_code}')
        print(f'head exit={head_code}')
        print(f'RED-GREEN: {verdict}')
        sys.exit(0 if verdict == 'OK' else 1)
    code, tail = run_gate(' '.join(args))
    print(tail)
    print(f'exit={code}')
    sys.exit(code)

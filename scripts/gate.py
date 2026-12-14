"""Run one Gate command, report exit code and last lines. Red-before-green is
checked by the orchestrator running this on base (must fail) and head (must pass)."""
import subprocess, sys

def run_gate(command, cwd='.'):
    proc = subprocess.run(command, shell=True, cwd=cwd, capture_output=True, text=True, timeout=60)
    tail = '\n'.join((proc.stdout + proc.stderr).splitlines()[-40:])
    return proc.returncode, tail

if __name__ == '__main__':
    code, tail = run_gate(' '.join(sys.argv[1:]))
    print(tail)
    print(f'exit={code}')
    sys.exit(code)

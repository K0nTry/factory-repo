"""Health is a fresh timestamp, not silence."""
import sys, time
from pathlib import Path

def state_age_minutes(path, now=None):
    now = time.time() if now is None else now
    return (now - Path(path).stat().st_mtime) / 60

def is_stale(path, max_age_minutes=30, now=None):
    return state_age_minutes(path, now) > max_age_minutes

def status(path, max_age_minutes=30, now=None):
    if not Path(path).exists():
        return 'MISSING'
    return 'STALE' if is_stale(path, max_age_minutes, now) else 'FRESH'

if __name__ == '__main__':
    state = status(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 30)
    print(state)
    sys.exit({'FRESH': 0, 'STALE': 1, 'MISSING': 2}[state])

"""Health is a fresh timestamp, not silence."""
import sys, time
from pathlib import Path

def state_age_minutes(path, now=None):
    now = time.time() if now is None else now
    return (now - Path(path).stat().st_mtime) / 60

def is_stale(path, max_age_minutes=30, now=None):
    return state_age_minutes(path, now) > max_age_minutes

if __name__ == '__main__':
    stale = is_stale(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 30)
    print('STALE' if stale else 'FRESH')
    sys.exit(1 if stale else 0)

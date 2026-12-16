"""Wiring check: every defined script component must be invoked somewhere.

A component is a *.py stem in the scripts dir. Invocations come from the
run ledger's `components_invoked` lists (run_ledger.read_records). Each
defined-but-not-invoked component is printed as
'defined_but_not_invoked: <name>'; that line is the defect field for the
ledger (defect field defined_but_not_invoked, UNPLUGGED_COMPONENT).
A missing ledger counts as zero records, so every component is reported.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_ledger import read_records

DEFAULT_SCRIPTS_DIR = Path(__file__).resolve().parent


def defined_components(scripts_dir):
    """Sorted *.py stems in scripts_dir (a __pycache__ dir holds no *.py)."""
    return sorted(p.stem for p in Path(scripts_dir).glob('*.py'))


def invoked_components(records):
    """Union of components_invoked across records that carry the field."""
    invoked = set()
    for record in records or []:
        if isinstance(record, dict):
            invoked.update(record.get('components_invoked') or [])
    return invoked


def defined_but_not_invoked(scripts_dir, records):
    return sorted(set(defined_components(scripts_dir)) - invoked_components(records))


def main(argv=None):
    parser = argparse.ArgumentParser(
        description='Wiring check: defined components never invoked in the ledger.')
    parser.add_argument('ledger', help='ledger JSONL path (missing = no records)')
    parser.add_argument('--scripts-dir', default=str(DEFAULT_SCRIPTS_DIR))
    args = parser.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass
    missing = defined_but_not_invoked(args.scripts_dir, read_records(Path(args.ledger)))
    if missing:
        for name in missing:
            print(f'defined_but_not_invoked: {name}')
        return 1
    print('OK all invoked')
    return 0


if __name__ == '__main__':
    sys.exit(main())

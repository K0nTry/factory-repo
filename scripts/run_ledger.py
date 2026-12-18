"""Append-only run ledger and defect log (JSONL).

One run = one JSON line with a fixed schema. The ledger is written on the
orchestrator/supervisor side only; builders never write it. Defects carry
class, the stage that introduced and caught them, the catcher, the repeat
link and the fence status, so repeat rates can be computed later.
"""
import argparse, json, sys
from pathlib import Path

REQUIRED_FIELDS = (
    'run_id', 'ticket_id', 'started_at', 'ended_at', 'model', 'effort',
    'role', 'gate_verdict', 'gate_checks', 'approval', 'claims',
    'proof_artifacts', 'outcome', 'bounce_count', 'defects',
    'owner_interventions',
)
OUTCOMES = {'DONE', 'failed', 'bounced'}
CATCHERS = {'gate', 'verifier', 'Muse', 'owner'}
FENCE_STATUSES = {'fenced', 'provisional', 'unfenced'}
DEFECT_FIELDS = ('class', 'stage_introduced', 'stage_caught', 'catcher',
                 'repeat_of', 'fence_status')


def validate_record(record):
    """Return a normalized copy; ValueError names missing or invalid fields."""
    rec = dict(record)
    rec.setdefault('components_invoked', [])
    missing = [f for f in REQUIRED_FIELDS if f not in rec]
    if missing:
        raise ValueError('missing required fields: ' + ', '.join(missing))
    for field in ('gate_checks', 'claims', 'proof_artifacts',
                  'components_invoked', 'defects'):
        if not isinstance(rec[field], list):
            raise ValueError(f'{field} must be a list')
    if rec['outcome'] not in OUTCOMES:
        raise ValueError(f"invalid outcome: {rec['outcome']!r}")
    for field in ('bounce_count', 'owner_interventions'):
        value = rec[field]
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f'{field} must be an int >= 0')
    for i, defect in enumerate(rec['defects']):
        if not isinstance(defect, dict):
            raise ValueError(f'defects[{i}] must be a dict')
        missing = [k for k in DEFECT_FIELDS if k not in defect]
        if missing:
            raise ValueError(f"defects[{i}] missing: {', '.join(missing)}")
        if defect['catcher'] not in CATCHERS:
            raise ValueError(f"defects[{i}] invalid catcher: {defect['catcher']!r}")
        if defect['fence_status'] not in FENCE_STATUSES:
            raise ValueError(
                f"defects[{i}] invalid fence_status: {defect['fence_status']!r}")
    return rec


def append_record(path, record):
    """Validate and append one run record as a JSON line; return what was written.

    Orchestrator/supervisor side only: builders never write the ledger.
    The file is opened in append mode, so an existing record is never replaced.
    """
    written = validate_record(record)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a', encoding='utf-8') as f:
        f.write(json.dumps(written, ensure_ascii=False) + '\n')
    return written


def read_records(path):
    """Parse a JSONL ledger; blank lines are skipped, bad JSON names its line."""
    path = Path(path)
    if not path.exists():
        return []
    records = []
    for number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
        if not line.strip():
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise ValueError(f'{path}:{number}: bad JSON: {exc.msg}') from exc
    return records


def main(argv=None):
    parser = argparse.ArgumentParser(
        description='Run ledger: count run records.')
    parser.add_argument('path', help='ledger JSONL path')
    args = parser.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass
    print(f'records={len(read_records(Path(args.path)))}')
    return 0


if __name__ == '__main__':
    sys.exit(main())

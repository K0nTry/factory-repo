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

SEED_DEFECTS = (
    {'defect_id': 'DEF-2026-12-16-01', 'class': 'FALSE_CLAIM',
     'stage_introduced': 'build', 'stage_caught': 'close-out',
     'catcher': 'owner', 'repeat_of': None, 'fence_status': 'fenced',
     'cause': 'claimed artifact path did not exist'},
    {'defect_id': 'DEF-2026-12-16-02', 'class': 'OMITTED_RULES',
     'stage_introduced': 'dispatch', 'stage_caught': 'predispatch',
     'catcher': 'Muse', 'repeat_of': None, 'fence_status': 'fenced',
     'cause': 'Rules block left out of the ticket'},
    {'defect_id': 'DEF-2026-12-16-03', 'class': 'APPROVAL_AMBIGUITY',
     'stage_introduced': 'dispatch', 'stage_caught': 'predispatch',
     'catcher': 'Muse', 'repeat_of': None, 'fence_status': 'fenced',
     'cause': 'Approval=n/a counted as approval'},
    {'defect_id': 'DEF-2026-12-16-04', 'class': 'UNPLUGGED_COMPONENT',
     'stage_introduced': 'build', 'stage_caught': 'smoke',
     'catcher': 'owner', 'repeat_of': None, 'fence_status': 'fenced',
     'cause': 'defined components never invoked until owner spotted them'},
    # WP-01 hardening classes (2026-12-18): class records seeded
    # provisional — no fence exists for them yet (see docs/run-ledger.md).
    {'defect_id': 'DEF-2026-12-18-01', 'class': 'WRONG_HARNESS',
     'stage_introduced': 'dispatch', 'stage_caught': 'predispatch',
     'catcher': 'Muse', 'repeat_of': None, 'fence_status': 'provisional',
     'cause': 'run executed under the wrong harness for the ticket'},
    {'defect_id': 'DEF-2026-12-18-02', 'class': 'PARALLEL_QWEN',
     'stage_introduced': 'dispatch', 'stage_caught': 'build',
     'catcher': 'verifier', 'repeat_of': None, 'fence_status': 'provisional',
     'cause': 'parallel Qwen lanes interfered with each other'},
    {'defect_id': 'DEF-2026-12-18-03', 'class': 'LANE_MISMATCH',
     'stage_introduced': 'dispatch', 'stage_caught': 'predispatch',
     'catcher': 'Muse', 'repeat_of': None, 'fence_status': 'provisional',
     'cause': 'work dispatched to a lane that does not match the ticket'},
    {'defect_id': 'DEF-2026-12-18-04', 'class': 'SILENT_EVENT',
     'stage_introduced': 'build', 'stage_caught': 'close-out',
     'catcher': 'verifier', 'repeat_of': None, 'fence_status': 'provisional',
     'cause': 'state-changing event occurred with no surfaced record'},
    {'defect_id': 'DEF-2026-12-18-05', 'class': 'BELOW_BAR_PROGRESS',
     'stage_introduced': 'build', 'stage_caught': 'close-out',
     'catcher': 'verifier', 'repeat_of': None, 'fence_status': 'provisional',
     'cause': 'progress below the quality bar was accepted as done'},
    {'defect_id': 'DEF-2026-12-18-06', 'class': 'OVER_ESCALATION',
     'stage_introduced': 'dispatch', 'stage_caught': 'close-out',
     'catcher': 'owner', 'repeat_of': None, 'fence_status': 'provisional',
     'cause': 'issue escalated beyond the level the ticket authorized'},
    {'defect_id': 'DEF-2026-12-18-07', 'class': 'RECOVERY_LOST',
     'stage_introduced': 'build', 'stage_caught': 'close-out',
     'catcher': 'verifier', 'repeat_of': None, 'fence_status': 'provisional',
     'cause': 'recovery state lost after a failure, forcing a restart'},
)

# Defect classes added by the intent/hardening layer (WP-01). The first
# four classes in DEFECT_CLASSES are the 2026-12-16 baseline.
NEW_DEFECT_CLASSES = (
    'WRONG_HARNESS', 'PARALLEL_QWEN', 'LANE_MISMATCH', 'SILENT_EVENT',
    'BELOW_BAR_PROGRESS', 'OVER_ESCALATION', 'RECOVERY_LOST',
)
DEFECT_CLASSES = tuple(s['class'] for s in SEED_DEFECTS)


def validate_record(record):
    """Return a normalized copy; ValueError names missing or invalid fields."""
    rec = dict(record)
    rec.setdefault('components_invoked', [])
    # Optional: stable string identifying the stack (harness/model/toolchain)
    # so metrics can be grouped per stack. started_at/ended_at are required.
    rec.setdefault('stack_fingerprint', None)
    if rec['stack_fingerprint'] is not None and not isinstance(
            rec['stack_fingerprint'], str):
        raise ValueError('stack_fingerprint must be a string or None')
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


def seed_defect_log(path):
    """Append seed defects missing from the log; return how many were added."""
    path = Path(path)
    known = {r.get('defect_id') for r in read_records(path) if isinstance(r, dict)}
    path.parent.mkdir(parents=True, exist_ok=True)
    added = 0
    with path.open('a', encoding='utf-8') as f:
        for defect in SEED_DEFECTS:
            if defect['defect_id'] in known:
                continue
            f.write(json.dumps(defect, ensure_ascii=False) + '\n')
            added += 1
    return added


def main(argv=None):
    parser = argparse.ArgumentParser(
        description='Run ledger: count run records or seed the defect log.')
    parser.add_argument('path', help='ledger or defect log JSONL path')
    parser.add_argument('--seed', action='store_true',
                        help='seed the known defect classes into the log at path')
    args = parser.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass
    if args.seed:
        print(f'seeded={seed_defect_log(Path(args.path))}')
    else:
        print(f'records={len(read_records(Path(args.path)))}')
    return 0


if __name__ == '__main__':
    sys.exit(main())

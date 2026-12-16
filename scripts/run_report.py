#!/usr/bin/env python3
"""Run report: aggregate metrics from a run ledger (JSONL).

Reads records written by ``run_ledger.py`` and prints a markdown report:
the last run on its own, plus an aggregate over all previous runs.
No network, no dependencies beyond the standard library.
"""
import argparse, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_ledger import read_records


def _run_records(records):
    # Defect-only seed lines (no run_id) are not runs; skip them so they
    # never inflate run denominators.
    return [r for r in records if isinstance(r, dict) and 'run_id' in r]


def compute(records):
    """Aggregate metrics over run records (dicts as in the ledger)."""
    records = _run_records(list(records))
    defects = [d for r in records for d in (r.get('defects') or [])]
    repeats = 0
    seen = set()
    for defect in defects:
        cause = defect.get('cause')
        if cause is None:
            cause = defect.get('stage_introduced')
        key = (defect.get('class'), cause)
        if defect.get('repeat_of') is not None or key in seen:
            repeats += 1
        seen.add(key)
    total = len(records)
    first_pass = sum(
        1 for r in records
        if r.get('outcome') == 'DONE' and r.get('bounce_count') == 0)
    mismatches = sum(
        1 for r in records
        if set(r.get('claims') or []) - set(r.get('proof_artifacts') or []))
    return {
        'total_runs': total,
        'defects_by_class': dict(Counter(d.get('class') for d in defects)),
        'catcher_split': dict(Counter(d.get('catcher') for d in defects)),
        'owner_caught': sum(1 for d in defects if d.get('catcher') == 'owner'),
        'repeat_error_rate': repeats / len(defects) if defects else 0.0,
        'first_pass_yield': first_pass / total if total else 0.0,
        'claim_proof_mismatch_rate': mismatches / total if total else 0.0,
    }


def _counts(counts):
    if not counts:
        return 'none'
    return ', '.join(f'{k}={counts[k]}' for k in sorted(counts))


def _stats_lines(stats):
    return [
        f'- defects by class: {_counts(stats["defects_by_class"])}',
        f'- catcher split: {_counts(stats["catcher_split"])}',
        f'- owner-caught: {stats["owner_caught"]}',
        f'- repeat-error rate: {stats["repeat_error_rate"]:.2f}',
        f'- first-pass yield: {stats["first_pass_yield"]:.2f}',
        f'- claim-proof mismatch rate: {stats["claim_proof_mismatch_rate"]:.2f}',
    ]


def markdown(records):
    """Markdown report: 'This run' = last record, 'Previous runs' = the rest."""
    records = _run_records(list(records))
    lines = ['# Run report', '', '## This run', '']
    if not records:
        lines.append('no records')
    else:
        last = records[-1]
        lines.append(f"- run_id: {last.get('run_id', '-')}")
        lines.append(f"- outcome: {last.get('outcome', '-')}")
        lines.extend(_stats_lines(compute([last])))
    lines += ['', '## Previous runs', '']
    previous = records[:-1] if len(records) >= 2 else records
    lines.extend(_stats_lines(compute(previous)))
    if len(records) < 2:
        lines.append('- no previous runs')
    return '\n'.join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description='Print a markdown run report for a ledger JSONL file.')
    parser.add_argument('path', help='ledger JSONL path')
    args = parser.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass
    path = Path(args.path)
    if not path.is_file():
        print(f'error: ledger not found: {path}', file=sys.stderr)
        return 2
    try:
        records = read_records(path)
    except ValueError as exc:
        print(f'error: {exc}', file=sys.stderr)
        return 2
    print(markdown(records))
    return 0


if __name__ == '__main__':
    sys.exit(main())

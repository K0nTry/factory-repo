#!/usr/bin/env python3
"""Predispatch gate: no dispatch without ticket fields, policy, paid approval.

Checks the ticket's dispatch fields, harness and lane, the intent card for
medium and large work, cost_policy.yaml, concurrent paid and qwen work on
BOARD.md, the attempt cap,
and — for paid tickets only — `usage_picture.py --guard` (BLOCK or UNKNOWN
stops paid dispatch). Prints ALLOW or BLOCK with reasons; exit 0 on ALLOW,
3 on BLOCK. Every check appends one auditable line to the job's
predispatch.log (timestamp, ticket, model, paid, decision, reasons).
Free tickets never trigger the usage call.
"""
import argparse, re, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ticket_lint import dispatch_field_errors, rules_errors, ticket_fields

DEFAULT_POLICY = Path(__file__).resolve().parent.parent / 'cost_policy.yaml'
GUARD_SCRIPT = Path(__file__).resolve().parent / 'usage_picture.py'
INTENT_SECTIONS = ('Owner words', 'Goal', 'Bar', 'Must not change', 'Speed and cost',
                   'Proof of done', 'Gates')
DEFAULTS = {
    'paid_requires_approval': True,
    'max_concurrent_paid': 1,
    'max_attempts': 2,
    'usage_guard_block_stops_paid': True,
    'usage_guard_unknown_stops_paid': True,
}


def load_policy(path=None):
    """Flat `key: value` YAML subset (bool/int/str); defaults under file values."""
    path = Path(path) if path else DEFAULT_POLICY
    policy = dict(DEFAULTS)
    for line in path.read_text(encoding='utf-8').splitlines():
        m = re.match(r'^([A-Za-z_][A-Za-z0-9_]*):\s*(\S+)\s*$', line)
        if not m:
            continue
        key, raw = m.groups()
        if raw == 'true':
            value = True
        elif raw == 'false':
            value = False
        else:
            try:
                value = int(raw)
            except ValueError:
                value = raw
        policy[key] = value
    return policy


def _find_ticket(jobdir, wp):
    tdir = Path(jobdir) / 'tickets'
    found = None
    if tdir.is_dir():
        for path in sorted(tdir.glob('*.md')):
            text = path.read_text(encoding='utf-8', errors='replace')
            heading = re.search(r'^#\s*(WP-\d+)', text, re.M)
            if path.stem == wp or (heading and heading.group(1) == wp):
                found = text
                if path.stem == wp:
                    break
    return found


def _board_rows(jobdir):
    path = Path(jobdir) / 'BOARD.md'
    rows = {}
    if not path.is_file():
        return rows
    for line in path.read_text(encoding='utf-8', errors='replace').splitlines():
        if not line.startswith('|'):
            continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) == 10 and re.fullmatch(r'WP-\d+', cells[0]):
            try:
                attempt = int(cells[6])
            except ValueError:
                attempt = 0
            rows[cells[0]] = {'status': cells[1], 'attempt': attempt}
    return rows


def _active_ticket_fields(jobdir, rows, exclude_wp):
    for wp, row in rows.items():
        if wp == exclude_wp or row['status'] not in ('RUNNING', 'VERIFY'):
            continue
        text = _find_ticket(jobdir, wp)
        if text:
            yield ticket_fields(text)


def _is_qwen(fields):
    return bool(re.search(r'(?<![a-z0-9])qwen', fields['Model'] or '', re.I))


def _run_guard():
    proc = subprocess.run([sys.executable, str(GUARD_SCRIPT), '--guard'],
                          capture_output=True, text=True, encoding='utf-8',
                          errors='replace')
    return proc.returncode


def _intent_errors(jobdir):
    path = jobdir / 'INTENT.md'
    try:
        text = path.read_text(encoding='utf-8-sig')
    except FileNotFoundError:
        return ['missing INTENT.md']
    except (OSError, UnicodeError):
        return ['INTENT.md unreadable']
    headings = set(re.findall(r'^##[ \t]+(.+?)(?:[ \t]+#+)?[ \t]*$', text, re.M))
    return [f'INTENT.md missing section: {name}' for name in INTENT_SECTIONS
            if name not in headings]


def check(jobdir, wp, policy=None, guard_fn=None, harness=None):
    """Return (decision, reasons, fields), checking the host's harness if supplied."""
    jobdir = Path(jobdir)
    reasons = []
    fields = ticket_fields('')
    try:
        if policy is None or isinstance(policy, (str, Path)):
            policy = load_policy(policy)
    except Exception:
        policy = dict(DEFAULTS)
        reasons.append('cost policy unreadable')
    text = _find_ticket(jobdir, wp)
    field_errors = []
    if text is None:
        reasons.append('missing ticket')
    else:
        fields = ticket_fields(text)
        field_errors = dispatch_field_errors(text, allow_waiver=False)
        if (fields['Difficulty'] or '').upper() in ('M', 'L'):
            field_errors.extend(_intent_errors(jobdir))
        declared_harness = (fields['Harness'] or '').lower()
        selected_harness = declared_harness if harness is None else harness.strip().lower()
        lane = (fields['Lane'] or '').lower()
        if lane == 'orchestrator':
            header = text.partition('\nRules:')[0]
            skills = re.search(r'^Skills:[ \t]*([^\n]*)', header, re.M)
            if not skills or 'fable-loop' not in re.split(r'[,\s]+', skills[1].lower()):
                field_errors.append('orchestrator requires Skills: fable-loop')
        elif 'pi' in (declared_harness, selected_harness):
            field_errors.append('builder harness pi is not allowed')
        if declared_harness and selected_harness != declared_harness:
            field_errors.append('selected harness differs from ticket Harness')
        if ((fields['Paid'] or '').lower() == 'yes'
                and (fields['Model'] or '').lower().endswith('-free')):
            field_errors.append('Paid=yes disagrees with free Model')
        reasons += field_errors
        reasons += rules_errors(text)
    rows = _board_rows(jobdir)
    active_fields = list(_active_ticket_fields(jobdir, rows, wp))
    if sum(_is_qwen(active) for active in active_fields) + _is_qwen(fields) > 1:
        reasons.append('more than one active qwen lane on BOARD including this dispatch')
    row = rows.get(wp)
    if row and row['attempt'] >= int(policy['max_attempts']):
        reasons.append(f"attempt cap reached ({row['attempt']}/{policy['max_attempts']})")
    paid = (fields['Paid'] or '').lower() == 'yes'
    if paid and not field_errors:
        running = sum((active['Paid'] or '').lower() == 'yes' for active in active_fields)
        if running >= int(policy['max_concurrent_paid']):
            reasons.append(
                f"max_concurrent_paid reached ({running}/{policy['max_concurrent_paid']})")
        guard = guard_fn or _run_guard
        try:
            code = guard()
        except Exception:
            code = 4
        if code == 3 and policy['usage_guard_block_stops_paid']:
            reasons.append('usage guard BLOCK')
        elif code != 0 and policy['usage_guard_unknown_stops_paid']:
            reasons.append('usage guard UNKNOWN')
    return ('BLOCK' if reasons else 'ALLOW'), reasons, fields


def _append_log(log_path, wp, fields, decision, reasons):
    clean = lambda v: str(v).replace('|', '/').replace('\n', ' ').strip() or '-'
    stamp = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    line = (f"{stamp} ticket={clean(wp)} model={clean(fields['Model'] or '-')}"
            f" paid={clean((fields['Paid'] or '-').lower())} decision={decision}"
            f" reasons={clean('; '.join(reasons) or '-')}\n")
    with open(log_path, 'a', encoding='utf-8') as fh:
        fh.write(line)


def check_and_log(jobdir, wp, policy=None, guard_fn=None, log_path=None, harness=None):
    decision, reasons, fields = check(jobdir, wp, policy=policy, guard_fn=guard_fn,
                                      harness=harness)
    target = Path(log_path) if log_path else Path(jobdir) / 'predispatch.log'
    try:
        _append_log(target, wp, fields, decision, reasons)
    except Exception:
        pass
    return decision, reasons, fields


def main(argv=None):
    parser = argparse.ArgumentParser(
        description='Predispatch gate: ALLOW (exit 0) or BLOCK (exit 3).')
    parser.add_argument('jobdir')
    parser.add_argument('wp')
    parser.add_argument('--policy', default=None)
    parser.add_argument('--log', default=None)
    parser.add_argument('--harness', help='Harness selected for the dispatch')
    args = parser.parse_args(argv)
    decision, reasons, _fields = check_and_log(
        Path(args.jobdir), args.wp, policy=args.policy, log_path=args.log, harness=args.harness)
    if decision == 'ALLOW':
        print(f'ALLOW {args.wp}')
        return 0
    print(f"BLOCK {args.wp}: {'; '.join(reasons)}")
    return 3


if __name__ == '__main__':
    sys.exit(main())

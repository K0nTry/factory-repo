"""Mechanical ticket checks T1-T7 subset: coverage, scope, size, gate presence."""
import argparse, re, sys
from pathlib import Path

def may_touch(text):
    """Bullets directly under `May touch:`, up to the first non-bullet line."""
    paths, inside = [], False
    for line in text.splitlines():
        if line.strip() == 'May touch:':
            inside = True
            continue
        if not inside:
            continue
        if not line.startswith('- '):
            break
        words = line[2:].split()
        if words:
            paths.append(words[0])
    return paths

def check_ids(text):
    return [(cid, ctext.strip()) for cid, ctext in
            re.findall(r'^-\s+(C-\d+):\s*(.+)$', text, re.M)]

def _allowed(path, allows):
    # A trailing slash is a directory prefix; anything else is one exact file.
    return any(path.startswith(a) if a.endswith('/') else path == a for a in allows)

def lint(plan_text, ticket_texts, milestone_paths, frozen):
    errors = []
    plan_checks = dict(re.findall(r'^(C-\d+):\s*(.+)$', plan_text, re.M))
    seen = {}
    for name, text in ticket_texts.items():
        if 'Milestone:' not in text:
            errors.append(f'{name}: missing Milestone')
        if 'Gate:' not in text:
            errors.append(f'{name}: missing Gate')
        paths = may_touch(text)
        if not paths:
            errors.append(f'{name}: missing May touch')
        tasks = re.findall(r'^\d+\.\s', text, re.M)
        if len(tasks) > 5:
            errors.append(f'{name}: more than 5 tasks')
        for path in paths:
            if path in frozen:
                errors.append(f'{name}: frozen file in May touch: {path}')
            elif milestone_paths and not _allowed(path, milestone_paths):
                errors.append(f'{name}: path outside milestone: {path}')
        for cid, ctext in check_ids(text):
            seen[cid] = ctext
            if cid in plan_checks and plan_checks[cid].strip() != ctext:
                errors.append(f'{name}: check {cid} text differs from PLAN')
    missing = set(plan_checks) - set(seen)
    if missing:
        errors.append(f'uncovered plan checks: {sorted(missing)}')
    return errors

def _ticket_paths(args):
    paths = []
    for arg in args:
        p = Path(arg)
        paths.extend(sorted(p.glob('*.md')) if p.is_dir() else [p])
    return paths

def main(argv=None):
    parser = argparse.ArgumentParser(
        description='Ticket lint: coverage, scope, size and gate presence.')
    parser.add_argument('plan')
    parser.add_argument('tickets', nargs='+', help='ticket file or a directory of *.md')
    parser.add_argument('--allow', default='', help='comma-separated allowed paths')
    parser.add_argument('--frozen', default='', help='comma-separated frozen paths')
    args = parser.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass
    plan = Path(args.plan).read_text(encoding='utf-8')
    tickets = {str(p): p.read_text(encoding='utf-8') for p in _ticket_paths(args.tickets)}
    allows = [p for p in args.allow.split(',') if p]
    frozen = [p for p in args.frozen.split(',') if p]
    errs = lint(plan, tickets, allows, frozen)
    print('\n'.join(errs) if errs else 'PASS')
    return 1 if errs else 0

if __name__ == '__main__':
    sys.exit(main())

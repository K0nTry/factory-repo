"""Mechanical ticket checks T1-T7 subset: coverage, scope, size, gate presence."""
import re, sys
from pathlib import Path

def lint(plan_text, ticket_texts, milestone_paths, frozen):
    errors = []
    plan_checks = dict(re.findall(r'^(C-\d+):\s*(.+)$', plan_text, re.M))
    seen = {}
    for name, text in ticket_texts.items():
        if 'Milestone:' not in text:
            errors.append(f'{name}: missing Milestone')
        if 'Gate:' not in text:
            errors.append(f'{name}: missing Gate')
        tasks = re.findall(r'^\d+\.\s', text, re.M)
        if len(tasks) > 5:
            errors.append(f'{name}: more than 5 tasks')
        for path in re.findall(r'^-\s+(\S+)$', text, re.M):
            if path in frozen:
                errors.append(f'{name}: frozen file in May touch: {path}')
            elif milestone_paths and not any(path.startswith(p) for p in milestone_paths):
                errors.append(f'{name}: path outside milestone: {path}')
        for cid, ctext in re.findall(r'^-\s+(C-\d+):\s*(.+)$', text, re.M):
            seen[cid] = ctext.strip()
            if cid in plan_checks and plan_checks[cid].strip() != ctext.strip():
                errors.append(f'{name}: check {cid} text differs from PLAN')
    missing = set(plan_checks) - set(seen)
    if missing:
        errors.append(f'uncovered plan checks: {sorted(missing)}')
    return errors

if __name__ == '__main__':
    plan = Path(sys.argv[1]).read_text()
    tickets = {p: Path(p).read_text() for p in sys.argv[2:]}
    errs = lint(plan, tickets, [], [])
    print('\n'.join(errs) if errs else 'PASS')
    sys.exit(1 if errs else 0)

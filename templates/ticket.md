# WP-000: title
Milestone: M1
Difficulty: S
Depends on: none
May touch:
- path/to/file
Context: verbatim excerpt from ARCH
Tasks:
1. first task
Checks:
- C-01: exact check text from PLAN
Gate: exact command, must fail on base and pass after
Return: write returns/WP-000.md (do not commit it) and stop. No merge, no next package.
Rules:
Load skills: unlazy (whole) and ponytail at level lite before work.
Use GSD Core execution-only if installed in this folder, else GSD-lite: do Tasks in order, run the Gate after each, one commit per task.
Edit and commit only May touch files. Never use git add -f. Never commit returns/, GATES.md, .unlazy/.
Never push, merge, rebase, reset, switch branch, or touch main.
Run every Check yourself and paste the real command, exit code and output. Anything not run goes under UNCHECKED.
Write the Return exactly in the Return format, then stop.

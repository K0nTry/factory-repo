# PLAN
Context: Build M1 core reminders for the sample reminder CLI.
Plan rev: 1
Goal milestone: M1
Design anchors: docs/DESIGN.md#Structure, docs/DESIGN.md#Interfaces, docs/DESIGN.md#Constraints
Frozen: docs/frozen/
Allowed paths: src/, tests/
Non-goals: No user accounts, no cloud sync, no mobile app.
Goal: Build M1 core reminders for the sample reminder CLI.
Done means: WP-01 and WP-02 gates pass (python -m pytest tests/test_reminder.py -q and python -m pytest tests/test_cli.py -q) and riders can add, list, and complete reminders and see due reminders reported.
Not-count example: Creating the source files or merging code without the WP gates passing does not count as done.

Work packages:
### WP-01: Reminder storage and due logic
Milestone: M1
Goal: Store reminders reliably and report which are due.
Goal: Store reminders reliably and report which are due.
Difficulty: S
Depends on: none
May touch:
- src/reminder.py
Reads:
- docs/GOAL.md#Why
- docs/DESIGN.md#Structure
- docs/DESIGN.md#Interfaces
Tasks:
1. Add the reminder model and JSON file storage.
2. Add due checks and the notifier function.
Gate: python -m pytest tests/test_reminder.py -q
Gate resource: none
Checks:
C-01: Adding a reminder and reloading storage returns the same title, due date, and done flag.
C-02: A reminder due today is reported and a future reminder is not.

### WP-02: Command line entry point
Milestone: M1
Goal: Let riders add, list and complete reminders from the command line.
Goal: Let riders add, list and complete reminders from the command line.
Difficulty: S
Depends on: WP-01
May touch:
- src/cli.py
Reads:
- docs/DESIGN.md#Constraints
- docs/DESIGN.md#Frozen
- docs/DECISIONS.md#Decisions
Tasks:
1. Add the add, list, and done commands on top of WP-01 storage.
2. Print due reminders at startup, one per line.
Gate: python -m pytest tests/test_cli.py -q
Gate resource: none
Checks:
C-03: Running add then list shows the reminder with its due date.
C-04: A due reminder prints at startup and a done reminder leaves the due list.
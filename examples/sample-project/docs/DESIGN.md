# DESIGN
Status: CONFIRMED

## Structure
- src/reminder.py: the reminder model, JSON file storage, due checks, and the
  notifier that reports what is due. Storage and notifier are functions in this
  module, not separate files.
- src/cli.py: the command line entry point. It parses arguments and prints
  results; it holds no reminder logic of its own.
- tests/: pytest suites for the storage logic and the CLI.

## Interfaces
- CLI commands: add a reminder with a title and due date, list all reminders,
  mark one done, and print the reminders due today or overdue.
- Storage format: a JSON file holding a list of objects, each with title, due
  date, and done flag. The file path comes from the command line or a default
  next to the working directory.
- Notifier output: one line per due reminder, title first, then the due date.

## Constraints
Python standard library only. No network access. All reminder data stays in
the local JSON file; nothing is sent anywhere.

## Frozen
docs/frozen/ is never edited by jobs. Changing anything under docs/frozen/
needs the product owner's approval first.

## Contracts
No separate contract files in this sample; the Interfaces section above is the
whole contract.

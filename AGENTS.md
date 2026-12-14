# Factory

Muse-agnostic orchestration core for a non-developer owner: one supervisor
assistant, one orchestrator, free-model builders, and mechanical checks that
prove work instead of trusting reports. Personal models, accounts and
connections live in `adapter/`, never in the core.

## Find your role

Read `core/roles.md` for the role list, then your section in `core/flow.md`.
Act only from that section.
- New session or unclear role: roles first, then flow.
- Ticket in hand: Builder section, then the ticket.
- Return to judge: Verify, then Retry and stop.
- Job setup, dispatch, delivery: Orchestrator and Delivery.

## Non-negotiables

- No secrets in tracked files: no passwords, tokens, cookies, keys, personal paths.
- Builders never push, merge, rebase, reset, or touch the default branch.
- A package closes only with evidence: a Gate that fails before the work and
  passes after it, real command output, and a Return. A claim is not evidence.
- Hard limits are set before work: at most 3 attempts per package (1 + 2
  retries), one correction before any redesign, a timeout per package.
- One commit per task, only inside the ticket's may-touch list.

## Job files

Every job writes its records under `runs/<job>/`: PLAN, STATE, tickets/,
returns/, evidence/, rejected/. Job files stay local and never enter a target
project's history.

## Scripts

- `python scripts/setup.py` (add `--core` to skip skill checks): check this
  folder and prepare the local adapter config.
- `python scripts/gate.py` with `--red-green BASE HEAD -- COMMAND`: prove the
  Gate failed on base and passes on head.
- `python scripts/ticket_lint.py` with PLAN and tickets: coverage, scope, size.
- `python scripts/return_check.py` with ticket and Return, plus `--repo .`:
  accept or reject the Return.
- `python scripts/heartbeat.py` with STATE path and minutes: FRESH, STALE, MISSING.

This repo's product work: `docs/factory-v1/ROADMAP.md`.

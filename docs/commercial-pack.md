# Muse Factory — commercial pack (v1)

**Prototype.** Muse Factory is a working prototype for supervised local use,
not a production product. It is Windows-first: macOS and Linux are
untested. This page mirrors the honesty in `README.md` — every claim
below traces to scripts, tests or docs in this repository.

## What Muse Factory is

Muse Factory is a rulebook plus small local checking scripts. It lets a
non-developer owner have their own AI agent apps carry out a software
job, and it closes each piece of work only on proof: a test that fails
before the work (red) and passes after it (green). An agent's report is
a claim; a passing check is evidence.

## Who it is for

A non-developer owner who has their own AI agent apps (for example in
T3 Code or OpenCode), a Windows machine, Git and Python, and wants
software work done under supervision — without reading code, diffs or
logs. The owner gives the goal in plain words — nothing else, no
project folder to bring: Muse records and confirms the goal, finds or
sets up the project folder and everything else, and decides failures
first (fix or re-route); the owner decides only approvals and exceptions
Muse brings as a very hard gate.

## What it does today

- **Scoped tickets.** Work is split into small tickets, each with the
  exact list of files it may touch (`scripts/ticket_lint.py` checks
  coverage and scope).
- **Gates, red then green.** Each ticket's Gate must fail on the code
  before the work and pass on the code after it
  (`scripts/gate.py`), and the full test suite must pass. The test
  suite passes.
- **Returns checked.** Each hand-back is checked against its ticket
  (`scripts/return_check.py`), including commit identity and scope.
- **Failure cards.** Every FAIL or BLOCKED return carries a short,
  plain-words card for Muse first: what failed, what to do now, and
  what to copy if help is wanted (`scripts/failure_card.py`,
  `templates/failure-card.md`).
- **Supervision watcher.** A local watcher reports session states so
  stalled or finished agent sessions are visible
  (`scripts/supervision_watch.py`); a stale heartbeat reads as
  supervision lost (`scripts/heartbeat.py`).
- **Usage guard.** A predispatch picture of Claude and Codex usage
  percentage and reset times, with ALLOW/BLOCK warnings near the limit
  (`scripts/usage_picture.py`, guard mode).
- **Evidence and proof checks.** Proof CSVs are structurally checked
  (`scripts/proof_check.py`), and shareable evidence cards are built
  redacted from Returns (`scripts/evidence_card.py`). A summary of
  proven runs lives in `docs/evidence.md`.

## What it does NOT do

- Muse Factory runs no AI models of its own. Your own agent apps do the
  work; Muse Factory only checks what they hand back.
- Builders never push, merge, rebase, reset, or touch the default
  branch. Delivery to a remote is a human decision, outside the tools.
- There is no hosted service, no account, and no support promise
  beyond best-effort GitHub Issues (`SUPPORT.md`).
- macOS and Linux are untested for end users. Windows-first only.
- Job files stay local on your machine and never enter the target
  project's history (`TRUST.md`, `PRIVACY.md`).
- Not for client work, money, or personal data: supervised local use
  on your own machine only.

## Decision recorded: v1 is free

> **v1 DECISION RECORDED: v1 is free.**
> v1 is distributed free of charge by owner decision 2026-12-15.
> No price and no paid tier are defined yet. Any future commercial
> terms require a new owner decision, and a licence decision
> (pending — see below).

## Licence

No open-source licence is granted yet. The licence decision is
pending, and no licence terms are promised here. See the Licence
section in `README.md` and in `TRUST.md`.

## Start

Owner path: `ONBOARD.md`, then `docs/install.md`. What a host may
call: `docs/plugin-contract.md` and `factory.plugin.json`.

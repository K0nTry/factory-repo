# Reading map

Who reads what, and nothing else. A role reads further only when its entry
below says so; chat history is never a source.

Muse confirms the goal from the owner's verbatim words; agents below Muse must not self-confirm.

| Role | Reads |
|---|---|
| Muse supervisor | GOAL, ROADMAP, project STATE, job STATE, BOARD summary |
| Architect | GOAL, DESIGN, DECISIONS, current milestone (ROADMAP marker) |
| Pi (core text station) | locked PLAN + listed DESIGN sections only (Reads-listed) |
| Orchestrator | BOARD, STATE, script output headers, ticket headers |
| Builder | ticket + May-touch files only — conflict with anything else -> NEEDS-DECISION (exact token, stop, do not improvise) |
| Verifier | checks, gate output, return, evidence, diff |

## Reference format and validation

Reads refs are doc#heading: a path relative to the project root, a #, then
the exact heading text, for example docs/DESIGN.md#Interfaces.
Refs are validated mechanically, never by eye: init/check-project (via
scripts/init_project.py) check the refs a ticket lists and the project
documents themselves. A ref whose heading is missing
fails validation; fix the ref or the heading, never hand-wave it.

## Streaming split

One line: the BOARD Ticket column is derived (MISSING/LINTED/STALE); every ticket carries its WP Goal verbatim across retries/rotation; Checks and Returns are evidence against that Goal, never substitutes for it. every ticket carries its WP Goal verbatim across retries/rotation; Checks and Returns are evidence against that Goal, never substitutes for it.
split-pending is an error flag in reconcile only when deps are DONE and the
ticket is not LINTED, and partial PLAN coverage blocks job close
(`board.py reconcile <jobdir> --close-check`), not dispatch of linted ready
tickets — see `core/flow.md` (Streaming split).

## Project documents and the Muse Factory record

A new project starts from templates/project/ via scripts/init_project.py:
five documents — GOAL, ROADMAP, DESIGN, DECISIONS, STATE — created with
init-project <target>, then a job with init-job <target> <job>;
check-project validates the result. Mapping, one line each: GOAL states
the goal; ROADMAP holds milestones and order; DESIGN holds architecture and
interfaces; DECISIONS is the append-only decision log; STATE is the
project-level successor to the old Muse Factory STATE concept (job STATE stays
per job under runs/<job>/).

The factory-v1 ROADMAP/DESIGN/STATE are this Muse Factory repository's own internal
docs, not a template for new projects: new projects use the
templates/project/ equivalents in target docs/. factory-v1 SPECS.md stays
internal/optional; new projects put large specs beside DESIGN under
Contracts only if large. factory-v1 TASKS.md is retired for new projects:
no TASKS template — roadmap milestones + BOARD/tickets own tasks.
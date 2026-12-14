<!--
Optional Pi prompt layer — ticket-split prompt (Astra-style).
Source: https://promptessor.com/blog/gpt-6-3-astra-prompting-guide
Given to Pi / Step 5 by the Orchestrator for the ticket-split step
(core/flow.md, Ticket split). Output is checked by scripts/ticket_lint.py
before any dispatch. Default off: nothing in core/ or scripts/ references
this file.
-->

# Ticket-split prompt: locked PLAN -> factory tickets

Give this prompt to Pi / Step 5 with the locked PLAN attached. It writes one
ticket per work package in the factory ticket format, then proves them with
the orchestrator's own lint before anything is dispatched.

OBJECTIVE:
One ticket per work package in the attached locked PLAN, in the exact format
of `templates/ticket.md`, copying the plan verbatim: title, milestone,
difficulty, depends on, may touch, context, tasks, checks, gate, return, and
the builder rules block word for word. Invent nothing.

REPOSITORY CONTEXT:
The target repository, its baseline commit, the locked PLAN, and the factory
sources this flow already defines: `templates/PLAN.md`, `templates/ticket.md`,
`templates/return.md`, `core/rules.md`, `core/flow.md`.

EXISTING CONVENTIONS:
The ticket-split step of `core/flow.md` (Ticket split): free model, own thread,
one ticket per package, verbatim copy. The builder rules block at the end of
`templates/ticket.md` is copied word for word into every ticket; it is never
reworded, shortened, or extended.

AUTHORIZED OPERATIONS:
Read the PLAN and the factory templates. Write ticket files under
`runs/<job>/tickets/` only. No code edits anywhere, no commits, no branch
operations, no dispatch of builders.
After writing tickets, Pi runs `python scripts/board.py init runs/<job>` to create the initial TODO BOARD rows in `runs/<job>/BOARD.md` and reports any FLAG lines.

MANDATORY CONSTRAINTS:
- The ticket skeleton is exactly the one in `templates/ticket.md`; field names
  are literal, colon included:

  ```text
  # WP-000: title
  Goal: <WP Goal copied verbatim from locked PLAN; never invent or rewrite it>
  Milestone: <from plan>
  Plan rev: <from plan>
  Difficulty: <S|M|L>
  Depends on: <none or WP-000>
  May touch:
  - <plan path>
  Context: <verbatim excerpt from ARCH>
  Read:
  - <doc#heading copied from the WP's Reads in the plan>
  Tasks:
  1. <task>
  Checks:
  - C-01: <plan text verbatim>
  Gate: <plan command, fails on base, passes after>
  Gate resource: <same distinct name as PLAN for parallel WPs, else none>
  Return: write returns/WP-000.md (do not commit it) and stop. No merge, no next package.
  Rules:
  <the builder rules block word for word>
  ```

- The lint in `scripts/ticket_lint.py` fails a ticket missing any of
  `Milestone:`, `Gate:`, or `May touch:`.
- At most 5 tasks per ticket, numbered `1.` ... `5.`
- May touch paths only from the package's plan list and inside the plan's
  Allowed paths; never a Frozen path.
- Check ids and texts identical to the PLAN (`C-01: ...`), never renamed or
  rewritten; every plan check covered by some ticket.
- Gate is the plan's exact command, stated to fail on base and pass after.
- Gate resource is the PLAN's verbatim; parallel WPs carry distinct names,
  else pytest gates serialize on shared `test-suite`.
- Context is a verbatim excerpt from the plan's ARCH, not a summary.
- Goal is copied verbatim from the locked PLAN WP Goal into the ticket Goal field; Pi never invents or rewrites it. The same Goal rides on every retry/rotation; only state, attempt and correction notes change.
- Reads bullets are copied verbatim from the WP's Reads in the locked PLAN
  (doc#heading, relative to the project root); invent no refs.
- Streaming split: critical path and dependents first, lookahead one
  wave / N; an interface-dependent ticket only after its predecessor is
  DONE. A drifting TODO ticket is STALE (re-split, re-lint); never silently
  change RUNNING/VERIFY; DONE is never rewritten, changes go in a new WP.
  Canonical text: `core/flow.md` (Streaming split, Amendment rules).

ACCEPTANCE CRITERIA:
`python scripts/ticket_lint.py <PLAN> runs/<job>/tickets/ --allow <plan allowed paths, comma-separated> --frozen <plan frozen paths, comma-separated>`
prints PASS with exit 0, every plan check is covered, and every may-touch path
is inside the milestone allowance. Coverage, scope, size, and gate presence
are exactly what the lint measures (`scripts/ticket_lint.py`, ticket checks
T1-T7 subset as landed in the repo).

VERIFICATION:
Run the lint command yourself and paste the real command, exit code, and
output into the split report. Anything not run goes under UNCHECKED. Never
claim PASS without the printed output.

STOP CONDITIONS:
Stop when lint prints PASS. On lint errors, resubmit once with the errors
fixed; a second failure goes back with the lint errors and a different free
model; three failures stop the split and go to the supervisor
(`core/flow.md`, Ticket split). Never dispatch a builder, never merge, never
touch the default branch, never "fix" the plan: a plan problem is a Change
Request to the supervisor, not a silent edit.
After init, the orchestrator alone transitions BOARD rows; Pi/builders never edit BOARD.md.

OUTPUT:
1. The ticket files under `runs/<job>/tickets/`, one per package, named
   `WP-000.md`.
2. A split report: which package each ticket came from, how each may-touch and
   gate was copied from the plan, and the real lint output with exit code.
3. Any check marked UNCHECKED, and any plan ambiguity found, stated plainly.
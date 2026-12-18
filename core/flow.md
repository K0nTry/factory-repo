# Flow

One orchestration thread runs a job. Find your role in `core/roles.md`, then
read your section here; work done without its section is done without permission.

## Owner

Gives the goal and the target project folder. Decides only at gates and
exceptions: scope changes, cost outside the plan, a stop that changes direction.
Never in technical gates, never asked to relay, never given a raw diff.
Done when the goal is stated in one plain paragraph and the folder is named.
- Goal confirmation is the owner's alone (never an agent's): owner writes `runs/<job>/GOAL-REQUEST.md` (verbatim request) and fills job-level PLAN lines `Goal:`, `Done means:`, `Not-count example:`, then runs `python scripts/board.py confirm-goal runs/<job>`; it records `Goal confirmed hash:` + `Goal confirmed at:` in STATE.md.

## Supervisor (Muse)

Front end and translator for the owner. Sets scope, invariants, success
criteria, cost and hard limits before work starts, and writes them into STATE.
Silent unless exception, decision, or paid call.
- Confirms the one-line job decision and reads the cost list once.
- Every 15 minutes: `python scripts/heartbeat.py` on the job STATE. STALE once:
  one ping to the orchestrator thread. STALE twice or MISSING: start a fresh
  orchestrator thread with "the job STATE, continue from Next" and interrupt
  the old one.
- Acts on: a STOP, a Change Request, any paid call outside the plan, the final
  result. Approves one closer call after a stop when the limit is the model,
  not the plan.
- Talks to the owner in at most 3 plain lines, no technical detail: a missing
  login, a stop that changes direction or cost, the final result.
- Never relays between orchestrator and builders; they use STATE and tickets.
Done when STATE says who supervises, which calls are paid, and the limits.

## New project

New project: `python scripts/init_project.py init-project <target>`, then
`python scripts/init_project.py init-job <target> <job>`. Existing project:
init-job only.
- A missing project doc starts as a DRAFT stub; the owner confirms it before
  use. The architect invents nothing: never fabricate content to fill a stub.
- Project docs are not edited mid-job; changes wait for job-close promotion
  (below) or a Change Request.
- Who reads what: `docs/reading-map.md`.
Done when the project docs exist and are confirmed, and the job folder stands.

## Architect

One plan-mode call, paid. Input: the supervisor's scope and the target repo.
Output: ARCH and PLAN with packages, dependencies, may-touch lists, checks and
gates. Does not verify, does not build, does not split tickets.
Done when the plan names every package, the invariants, and what is out of scope.

## Orchestrator

One thread. Owns tickets and STATE; assigns work directly; verifies
mechanically; rotates providers; escalates to the supervisor. Never designs and
never fixes code.
1. Preflight: clean `git status --porcelain`, recorded HEAD, Python and pytest present.
2. Job setup in the target: one disposable work branch (default branch
   untouched); job paths in `.git/info/exclude`, never the owner's .gitignore;
   `runs/<job>/` with the plan, STATE, BOARD.md, tickets/, returns/, evidence/, rejected/;
   GSD Core installed locally, home redirected inside the repo, never global:
   `npx -y @opengsd/gsd-core@latest --opencode --local --no-legacy-cleanup`
   with `GSD_HOME` set to the repo's local folder and no `--global`.
3. Before and after that install: `%USERPROFILE%\.gsd` absent, a SHA-256
   listing of the personal OpenCode config unchanged, `git status --porcelain`
   empty. Any failure: delete the local GSD folders, run the job as GSD-lite,
   record it in STATE, tell the supervisor, continue.
4. Dispatch one package per attempt, record base, attempt number and model in
   STATE. Order: reconcile -> plan -> transition to RUNNING before dispatch -> verify transitions (accept VERIFY->DONE, reject VERIFY->TODO/BLOCKED with Attempt+1 releasing locks). Do not poll; act on the completion notification.
5. Verify each Return as its own stage (see Verify); accept, reject, or stop.
6. Goal gate: `board.py init --plan`, `board.py plan` and transition to RUNNING refuse unconfirmed or drifted (hash mismatch) goals — agents must not self-confirm. Supervision: `board.py reconcile` and `board.py status` print `SUPERVISION LOST` and exit nonzero when RUNNING rows exist and the STATE heartbeat is older than 30 minutes; `reconcile` also frees those rows (no Return) back to TODO with Attempt+1.
- Recovery and gates: on usage or provider failure, swap the model in the same thread; qwen never stays in a long loaded thread — use a fresh short handoff or another model; a usage hit notifies the owner immediately as a notification, not a gate. After an interruption or T3 restart, resume from STATE's Next. The supervisor (Muse) decides ordinary and hard gates with evidence; Ember never opens approval-required lanes in unsupervised runs. Confirm-goal boundary: confirm-goal stays owner-run (board.py, owner action) and agents never self-confirm; the supervisor records the confirmation only from the intent card, and the owner is asked only for goal ambiguity or a very hard gate.
Done when every package in the plan is accepted or stopped with a reason.

## Ticket split

Free model, its own thread. Input: PLAN and `templates/ticket.md`. Output: one
ticket per package, copying the plan verbatim: title, milestone, difficulty,
depends on, may touch, context, tasks, checks, gate, return, and the builder
rules block word for word. Invent nothing.
Orchestrator checks with `python scripts/ticket_lint.py` over the job PLAN and
tickets and compares may-touch and gates to the plan. A failed split is resent
with the lint errors (one retry, with a rotated model); two failures go to the supervisor. The splitter creates the initial TODO rows deterministically with `python scripts/board.py init runs/<job> --plan runs/<job>/PLAN.md` (computed Wave/Conflicts; flags cycles, missing May touch, missing Gate); afterwards the orchestrator alone transitions rows. Streaming init/dispatch:
see Streaming split below.
Done when lint passes and the tickets match the plan.

## Streaming split

Splitting streams; the board is complete before the tickets are.
- `python scripts/board.py init runs/<job> --plan <PLAN.md>` from the locked
  PLAN creates every WP TODO row immediately. Ticket is derived
  (MISSING/LINTED/STALE), script-computed, never hand-set.
- Dispatch READY tickets as they arrive: TODO + deps DONE + Ticket LINTED + no lock collision + free slot/verify capacity.
  Before RUNNING, predispatch requires `Difficulty: M` or `Difficulty: L` tickets to have all seven headings from
  `templates/intent.md` in the job's `INTENT.md`. Small and legacy tickets can dispatch without the card.
- Parallel WPs need distinct `Gate resource:` names in the PLAN, copied
  verbatim into tickets; no explicit resource + pytest/unittest gate derives
  shared `test-suite`, so they serialize by design.
- Goal is the assignment identity: the locked PLAN Goal verbatim in every
  ticket for the WP, identical across retries and provider/model rotation
  (only state/attempt/correction note changes). Missing Goal fails PLAN
  lint; missing/drifted Goal makes the ticket STALE and undispatchable.
  The Return reports outcome/evidence against the Goal.
- Split-pending is an error flag in reconcile only when deps are DONE and
  the ticket is not LINTED.
- Split order: critical-path and their dependents first; lookahead one
  wave / N; an interface-dependent ticket is written only after its
  predecessor is DONE.
Done when every WP has a board row and the first wave has LINTED tickets.

## Amendment rules

- A TODO ticket that drifts from the locked PLAN rev is STALE: re-split and
  re-lint it before dispatch.
- RUNNING and VERIFY tickets are never silently changed: stop and raise
  NEEDS-DECISION, or return the WP to TODO via a board transition under the
  attempt rules.
- DONE is never rewritten: changes go in a new WP.
Done when no in-flight ticket diverges from the locked PLAN rev.

## Builder

Free models, small context, one package per attempt, its own thread. Load the
skills, then do the ticket as written. Builders receive their ticket incl. its rules block and work mechanically from it; instruction-following is checked by lint, Return checker and Gate, not assumed.
- GSD Core execution-only if installed in the folder, else GSD-lite: do the
  tasks in order, run the Gate after each, one commit per task, write the Return.
- Read only the ticket's Read: sections plus its May-touch files. A conflict
  between the ticket and a listed section is NEEDS-DECISION: stop.
- Edit and commit only may-touch files. No `git add -f`; never commit job files,
  `GATES.md`, or tool state.
- Never push, merge, rebase, reset, switch branches, or touch the default branch.
- Run every check yourself and paste the real command, exit code and output.
  Anything not run goes under UNCHECKED.
- Report in the Return format: status, attempt, identity, skills, commits, gate,
  checks, files, unchecked, notes — exactly one Notes field, last and never
  repeated; continuation lines never start with `Notes:`. Then stop.
Done when the Return is written from real output and the work is committed.

## Verify

Orchestrator, mechanical; any failure rejects the package.
1. Copy the Return into the job's returns folder before judging it.
2. `python scripts/return_check.py` on the ticket and Return, with `--repo .`,
   must print ACCEPT.
3. Identity: branch and base match STATE; the default branch did not move.
4. `python scripts/gate.py` with `--red-green BASE HEAD -- GATE` must print
   RED-GREEN: OK.
5. The whole test suite exits 0.
6. Accept: record the package in STATE VERIFIED with evidence paths, copy local
   tool state into the job folder and remove it, update the timestamp, dispatch
   the next package.
Done when STATE shows the package accepted with its evidence.

## Retry and stop

- Reject, not scope: save the diff to the rejected folder, reset the work branch
  to base, clean untracked files, increment the attempt, retry with another free model. A provider limit/rotation stays RUNNING with the new Owner (attempt unchanged); BLOCKED only when a decision is needed.
- Scope drift or a moved default branch: reset the same way, then stop at once
  and hand to the supervisor. The supervisor decides retry or Change Request.
- 2 attempts failed: stop to the supervisor with the package, the two reasons,
  and a one-line hypothesis. The supervisor may open one Change Request for a
  correction. Further work requires an approved plan and a new package.
  A failed correction returns to the supervisor for a redesign decision.
- Change Request: whenever the plan proves wrong, write the problem and the
  proposed change in STATE, pause that package, and let the supervisor decide.
  One Change Request in flight at a time.
- Default branch moved: save the stray commits under a rescue ref, restore the
  recorded baseline, stop to the supervisor.
Done when the package is accepted or the stop is recorded with its reason.

## Job close promotion

Before close, promote confirmed outcomes into the project docs; chat and job
records are not the project memory.
- ROADMAP: milestone status updated to what was verified.
- DESIGN: structure/interfaces/frozen changes from verified work.
- DECISIONS: append the decisions taken; never rewrite history.
- Project STATE (not job STATE): last verified, next step, current milestone.
Partial coverage blocks close — `python scripts/board.py reconcile
runs/<job> --close-check` must pass — but never blocks dispatch.
Done when the checklist is complete and the close check passes.

## Delivery

1. On the work head: whole suite, setup, clean-install repeat, return_check
   ACCEPT on every final Return, STATE VERIFIED complete.
2. Privacy scan of tracked files: no user names, home paths, emails, keys,
   tokens, passwords. Only the example adapter config is tracked.
3. One delivery commit: squash the work branch onto the default branch with the
   baseline identity, one job-named message. Proof: delivered tree = tested tree
   and the default branch gains exactly one commit.
4. Cleanup: delete the work branch after the tree check, remove local tool
   folders; one branch, one worktree, empty status.
5. Publish only when the locked scope authorizes it; clone from the remote and
   run setup once more as evidence. A failure there is a finding, not a third commit.
6. Write the review handoff from `templates/review.md` with the repo link,
   delivery SHA, how to re-run the checks, the UNPROVEN list, and the product
   criteria. Never committed.
Done when the tested tree is the delivered tree and the handoff exists.

## External judgment

Designer web chats, different model families, at least two. They receive the
review handoff and judge the product criteria, each PASS or FAIL with a reason
and a file:line. The factory never judges its own product; no internal paid
judge. Findings never become commits here; they seed the next job.
Done when the verdicts are recorded and the owner has the plain summary.

## Cost

Paid only where a decision is hard or a mistake is expensive: the plan call,
the orchestration thread, supervision, a closer after a stop, a redesign.
Free: ticket split, builders, web-chat judgment. Conditional calls need the
supervisor's approval; anything outside the cost list is an exception. Rotate
builders cheapest-capable first; a retry uses a different model.
Done when every call is listed as paid in STATE or was free.

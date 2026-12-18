# Muse Factory v1 design

The architecture of the Muse Factory folder and the decisions that govern its work and delivery. Criteria live in [SPECS.md](SPECS.md). Order and dependencies live in [ROADMAP.md](ROADMAP.md).

## Architecture

The folder is the product. Its behaviour lives in files, not in a service: any agent session that opens the folder must recover its role, its flow and its record from those files.

| Layer | Location | Role in the architecture |
|---|---|---|
| Roles | `core/roles.md` | Who exists, what each one may decide, and which model class does the work |
| Rules | `core/rules.md` | Truth hierarchy, evidence requirement, red-before-green, heartbeat, hard limits |
| Flow | `core/flow.md` | The end-to-end sequence for any target project: owner, supervisor, architect, orchestrator, ticket split, builder, verify, retry and stop, delivery, external judgment, cost |
| Entry points | `AGENTS.md`, `CLAUDE.md` | A fresh session finds its role and its flow section; the second file only imports the first |
| Mechanism | `scripts/` | `setup.py` proves the install; `ticket_lint.py` checks tickets; `gate.py` runs the gate and the red-before-green comparison; `heartbeat.py` reports freshness; `return_check.py` accepts or rejects a Return |
| Contract templates | `templates/` | Spec, plan, state, ticket and review handoff, so a new job starts filled rather than improvised |
| Job records | `runs/<job>/` | Local, ignored, per-job: plan, split tickets, evidence, rejected attempts, Returns, phase record |
| Living records | `docs/factory-v1/` | The durable, tracked record of this job: roadmap, specs, design, phase, attempts |
| Configuration | `adapter/config.example.yaml` | Owner-neutral example; the real file is local and ignored |

Control flow, one job: the owner states a goal in plain words; Muse finds or sets up the target project folder, sets scope, invariants, cost and limits, then stays silent; the architect plan is fixed once; the orchestrator runs job setup on the target, lints the split tickets, dispatches one builder per attempt, and verifies each Return mechanically. A package is a ticket with a gate that must fail before the work and pass after it. Inside the package the builder uses the locally installed tooling in execution-only mode, with a lighter fallback if that tooling is absent; it never plans, never pushes, never touches the published branch.

Verification is layered by cost. Static ticket lint, then the package gate compared between the base and head commit, then the Return check against the ticket's own checks and allowed paths, then the whole suite. Each layer writes raw command output; no layer writes a verdict word that is not backed by an exit code. End-to-end proof runs the flow twice on a non-Muse Factory target, once on a success path and once on a deliberately impossible gate, so the failure path is demonstrated rather than assumed. Delivery is a single squash of the work branch onto the published branch, proven by comparing the tree hashes of the tested branch and the delivered commit. Judgment is external.

## Decisions

| # | Decision | Reason | Boundary it sets |
|---|---|---|---|
| 1 | Local-only work branch, squash delivery | A commit-based evidence model and one package per task need commits, while published history must stay at two commits: the baseline and the delivery | Builders and the orchestrator commit only on a disposable local branch; the supervisor squashes it into the one delivery commit; the published branch changes only through that commit |
| 2 | Free routing for building work | Cost is a product criterion, not an afterthought | Builders are only models the catalogue shows as free; a model not shown as free needs supervisor approval; each retry uses a different model from the one that failed |
| 3 | Retries and STOP are fixed in advance | Failures must end in a decision, never in an endless loop | At most two attempts per package, one correction at a time, a partial Return is rejected, scope drift or a moved published branch stops the job to the supervisor (Muse) — never straight to the owner; attempts exhausted are Muse's fix-or-re-route decision, and after the correction budget the next step is a redesign call, decided by the supervisor |
| 4 | Role separation, with the owner outside technical gates | The owner buys a result, not a review meeting | The supervisor speaks only on exceptions, decisions, paid calls and the result; the orchestrator verifies mechanically; the architect does not verify; builders never judge their own work |
| 5 | Privacy by default | The folder is shared, so nothing personal may be committed | Job records, evidence, Returns and any personal detail stay in ignored local scratch; tracked files carry relative paths and neutral example data only; the local configuration is ignored |
| 6 | External judgment only | Muse Factory cannot grade itself without bias | The review pack states repo, commit, the seven criteria and how to check the work; two or more designer chats from different families judge it; findings never become commits inside the judged job |
| 7 | Verification and delivery have separate owners | Sol records the evidence and Muse decides readiness | Sonnet handles repository setup and the single delivery commit after Muse clears readiness. Pi is a later job. |
| 8 | Retain the live proof gate | Clean installer and package replays cover mechanics. The owner-facing result requires observed jobs and an actual Muse role response. | V3 closed on a recorded Return ACCEPT (exit 0) with its OpenCode fingerprint gap closed by owner attestation only. V4 closed on the mechanical STOP: HONEST_FAIL, HONEST_FAIL, REJECT. V6 remains UNPROVEN by owner decision. WP-08 closed on that recorded basis, carrying the remaining gaps in its UNPROVEN list. |

Later design choices inherited from the baseline and kept unchanged: the red-before-green gate, the heartbeat as the definition of health, the ticket as the unit of work with an explicit allowed-path list, and a target-project job setup that excludes job folders locally rather than editing the target's tracked ignore file.

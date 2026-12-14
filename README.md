# Factory

[![CI](https://github.com/K0nTry/factory-repo/actions/workflows/ci.yml/badge.svg)](https://github.com/K0nTry/factory-repo/actions/workflows/ci.yml)

![Factory: an owner's goal flows through a supervisor, a locked plan and free-model builders, and every package passes a mechanical red-green check before it counts as done](assets/readme-hero.png)

**Prototype.** Factory is a working prototype for supervised local use, not a production product.

**A model-agnostic orchestration core that turns a plainly stated goal into verified work — and refuses to take any agent's word for it.**

Factory coordinates AI coding agents for an owner who is not a developer. A supervisor assistant (Muse) translates the owner's goal, one paid planning call locks a plan, free models build small packages, and mechanical checks decide what counts as done. A package closes only on evidence: a Gate that fails before the work and passes after it, real command output, and a structured Return.

> **Status:** v1, first real job closed. Tests run locally with `python -m pytest -q` after `python -m pip install -r requirements-dev.txt`; a CI workflow (`.github/workflows/ci.yml`) runs the suite and secret scan on push/PR to main. No open-source licence is granted (see [Contributing](#contributing)). Several things are deliberately listed as **unproven** — see [Honest limits](#honest-limits).

---

## Για τον ιδιοκτήτη (στα Ελληνικά)

Λες στο Muse σου τον στόχο και τον φάκελο του project. Το Muse σχεδιάζει τη δουλειά, δωρεάν μοντέλα τη χτίζουν σε μικρά κομμάτια, και κάθε κομμάτι κλείνει μόνο αν ένας αυτόματος έλεγχος αποδείξει ότι δουλεύει. Σου μιλάει μόνο για απόφαση, για κόστος εκτός πλάνου, ή για το τελικό αποτέλεσμα.
Εγκατάσταση βήμα βήμα: `docs/install.md`. Πού κοιτάς: `runs/<δουλειά>/STATE.md` και `runs/<δουλειά>/BOARD.md`.

---

## Contents

- [What Factory is — and is not](#what-factory-is--and-is-not)
- [The problem it solves](#the-problem-it-solves)
- [How it works](#how-it-works)
- [Quick start](#quick-start)
- [Repository map](#repository-map)
- [Evidence and status](#evidence-and-status)
- [Honest limits](#honest-limits)
- [Safety boundaries](#safety-boundaries)
- [Contributing](#contributing)

## What Factory is — and is not

**Factory is:**

- A set of role definitions (`core/roles.md`), a job flow (`core/flow.md`) and hard rules (`core/rules.md`) that any capable agent can follow.
- A handful of dependency-free Python scripts that check the work mechanically: ticket lint, red-green Gate proof, Return validation, heartbeat freshness, and a computed task board.
- Templates for plans, tickets, Returns, boards and the five starter project documents.
- Model-agnostic: personal models, accounts and connections live only in the local adapter config (`adapter/config.example.yaml` is the tracked example), never in the core.

**Factory is not:**

- An agent runtime, an IDE, or a hosted service. It runs no models itself; your own tools (Muse, Claude Code, Codex, T3, OpenCode) do.
- A judge of its own product. Final product judgment is external — at least two web chats from different model families review a handoff.
- A guarantee that any particular model behaves. It assumes builders may claim success falsely and is designed to catch that.

## The problem it solves

AI agents report "done" when the work is not done. Long chats drift from the original goal. Retries on a different model quietly change what is being built. Paid models get used for mechanical work. A non-developer owner cannot read a diff to tell the difference.

Factory answers each of these with a mechanism rather than trust:

| Problem | Mechanism |
|---|---|
| False "done" | Red-green Gate proof plus a Return checker; claims without command output are rejected. |
| Goal drift across retries | Each ticket carries its plan Goal verbatim; a drifted Goal makes the ticket STALE and undispatchable. |
| Unbounded retries | At most 3 attempts per package, one correction before any redesign, a timeout per package. |
| Wasted paid calls | Paid models only for planning, orchestration, supervision and hard recovery; tickets and builders use free models. |
| Silent stalls | A heartbeat check on the job STATE: health is a fresh timestamp, not silence. |
| Owner overload | The supervisor speaks to the owner in at most three plain lines, only on decisions, exceptions, paid calls and the final result. |

## How it works

```text
Owner ── goal + folder ──▶ Muse (supervisor / translator)
                              │  scope, invariants, limits, cost → STATE
                              ▼
                         Architect (one paid plan-mode call)
                              │  locked PLAN: packages, Goals, may-touch, Gates
                              ▼
                         Ticket split (free model; Pi optional, default off)
                              │  one ticket per package, linted
                              ▼
                         Orchestrator (one thread)
                              │  BOARD, dispatch, rotation, escalation
                              ▼
                         Builders (free models, one package per attempt)
                              │  commits + Return with real output
                              ▼
                         Verify (mechanical) ──▶ accept / retry / stop
```

**Roles.** The owner gives the goal and decides only at gates and exceptions. Muse supervises and translates; it never relays messages between orchestrator and builders. The architect plans but never builds or verifies. The orchestrator owns tickets, STATE and the board, and never designs or fixes code. Builders do exactly one ticket. Full definitions: `core/roles.md`, then your section in `core/flow.md`.

### The Goal is the assignment identity

Every package in the locked PLAN has a **Goal** — the enduring state the package must achieve. The ticket copies that Goal verbatim and keeps it identical across every attempt, retry and model rotation; only state, attempt number and correction notes change. Outcome, Checks and the Return are evidence *against* the Goal; they never replace it. A missing Goal fails plan lint; a drifted Goal marks the ticket STALE. This is how a persistent assignment survives handoffs between agents that share no memory.

### Streaming board dispatch

`scripts/board.py` builds `runs/<job>/BOARD.md` from the locked PLAN, creating every package's TODO row at once (`board init --plan`). The board is a computed map; the ticket remains the source of truth, and after init only the orchestrator changes rows.

Splitting streams: as soon as a ticket lands and passes lint, its package can dispatch while later tickets are still being written. A package dispatches only when it is TODO, its dependencies are DONE, its ticket is LINTED, it has no lock collision and a slot is free. Running and verifying tickets are never silently changed; DONE is never rewritten. Partial plan coverage blocks job close (`board.py reconcile <job> --close-check`), never dispatch.

Parallel packages need distinct `Gate resource:` names in the PLAN (copied verbatim into each ticket): pytest/unittest gates with no explicit resource all derive the shared `test-suite` resource and serialize, however different their test files are.

### Verification

For every Return the orchestrator runs, in order: the Return checker (`scripts/return_check.py`, must ACCEPT), an identity check against STATE, the red-green Gate proof (`gate.py --red-green BASE HEAD -- GATE`, must print `RED-GREEN: OK`), and the whole test suite. Any failure rejects the package; rejected diffs are kept under the job's `rejected/` folder.

### Starter project documents

A new project starts with five documents from `templates/project/`, created by `init-project`:

| Document | Holds |
|---|---|
| GOAL | Why the project exists, how the owner knows it is done, non-goals. Owner-owned. |
| ROADMAP | Milestones and their order. |
| DESIGN | Architecture, interfaces, frozen areas. |
| DECISIONS | Append-only decision log. |
| STATE | Project-level status: last verified, next step, current milestone. |

Missing documents start as DRAFT stubs that the owner confirms; the architect never invents content to fill them. Project documents change only at job close (promotion of verified outcomes) or through a Change Request. A filled-in example lives in `examples/sample-project/`.

### Reading map and token discipline

Each role reads a fixed, minimal set of files — nothing else, and never chat history. Builders receive only their ticket (incl. its rules block) and its may-touch files and work mechanically from it; instruction-following is checked by lint/Return/Gate, not assumed, and a conflict with anything else is `NEEDS-DECISION` and a stop, not improvisation. Ticket references use the `<doc path>#<heading>` form (for example DESIGN.md#Interfaces) and are validated mechanically. Full table: `docs/reading-map.md`.

### Pi: optional, off by default

`optional/pi/` holds prompt templates for an alternative ticket-split step (a plan-mode prompt and a ticket-split prompt). Nothing in the core, the scripts or the adapter references it; setup never reads it. When used, Pi only writes tickets and runs the board init — it never plans and never dispatches — and the same ticket lint gates its output. The core runs identically without it.

## Quick start

Requirements: Windows (the guide is written for it), Git, Python 3.9+ (tested 3.12.10). The core runtime installs no packages; dev/test dependencies come from `requirements-dev.txt`.

1. **Clone** — setup refuses a ZIP copy. Recommended path is `C:\src\factory-repo`:
   ```text
   git clone https://github.com/K0nTry/factory-repo.git C:\src\factory-repo
   ```
2. **Install the dev/test dependencies, then set up** inside the folder:
   ```text
   python -m pip install -r requirements-dev.txt
   python scripts/setup.py --core
   ```
   It checks Python, creates your local adapter config from the example (never overwriting an existing one), checks the core files and runs the core tests. For a first run use `--core` to skip the optional skill checks; a full run without it also checks skills.
3. **Configure** the local adapter config with models from your own tools. Never commit passwords, tokens or cookies.
4. **Connect** the folder to your agent tools and open it in Muse; asked "what is your role here?", it should answer *supervisor*.
5. **Start a project and a job:**
   ```text
   python scripts/init_project.py init-project <target>
   python scripts/init_project.py init-job <target> <job>
   python scripts/init_project.py check-project <target>
   ```
   The `confirm-goal` step is owner-run only — the owner runs `python scripts/board.py confirm-goal <target>/runs/<job>`; agents never self-confirm. Existing projects need only `init-job`.

The full step-by-step guide (in Greek, for non-developers), including skill setup and the Claude/Codex skill junction: **`docs/install.md`**.

## Repository map

One reference point for where everything lives:

| Path | Purpose |
|---|---|
| `AGENTS.md` | Agent entry point and non-negotiables (`CLAUDE.md` imports it). |
| `core/roles.md` | Who does what. |
| `core/flow.md` | The job flow, one section per role. |
| `core/rules.md` | Truth hierarchy and hard limits. |
| `scripts/setup.py` | Folder check and local config preparation. |
| `scripts/init_project.py` | `init-project`, `init-job`, `check-project`. |
| `scripts/ticket_lint.py` | Plan coverage, scope and size check for tickets. |
| `scripts/board.py` | Board `init`, `reconcile`, `plan`, `transition`. |
| `scripts/gate.py` | Red-green Gate proof. |
| `scripts/return_check.py` | Accept or reject a builder Return. |
| `scripts/heartbeat.py` | STATE freshness: FRESH, STALE or MISSING. |
| `templates/` | PLAN, ticket, Return, BOARD, STATE, SPEC, review handoff; `templates/project/` starter docs. |
| `adapter/config.example.yaml` | Example of the personal, untracked adapter config. |
| `docs/install.md` | Installation guide (Greek). |
| `docs/reading-map.md` | Who reads what. |
| `docs/evidence.md` | Evidence model, raw results, UNPROVEN list. |
| `docs/factory-v1/ROADMAP.md` | This repo's own product roadmap and job record. |
| `examples/sample-project/` | Example project documents and job board. |
| `optional/pi/` | Optional Pi ticket-split templates (default off). |
| `tests/` | The test suite. |

Job records are written under `runs/<job>/` (PLAN, STATE, BOARD.md, tickets, returns, evidence, rejected). They are git-ignored and never enter a target project's history.

## Evidence and status

- **Test suite:** run locally with `python -m pytest -q` (after `python -m pip install -r requirements-dev.txt`). A CI workflow (`.github/workflows/ci.yml`) runs the suite and secret scan on push/PR to main; the CI badge above shows the hosted result.
- **First real job (Factory v1):** packages built by free models, each verified by the scripts above. Proofs V1, V2 and V5 passed; V3 closed with Return ACCEPT and red-green OK (one recorded gap, below); V4 was a deliberate honest-failure run where three counted attempts failed and the job stopped mechanically instead of claiming success.
- **Mechanical checks catch gaps:** in trials, ticket lint rejected an incomplete ticket, the Return checker rejected incomplete Returns, and an always-green Gate was rejected by the red-green proof.

Every number, model and attempt is recorded in `docs/evidence.md`.

## Honest limits

These are recorded as **UNPROVEN** in `docs/evidence.md` and are not claimed here:

- **Prototype, local supervised use.** Factory is a working prototype, not a production product; it needs a human supervisor running it locally.
- **Goal confirmation.** Owner-run only: the owner runs `python scripts/board.py confirm-goal runs/<job>`; unconfirmed or drifted goals refuse board `init --plan`, `plan` and transition to RUNNING.
- **Supervision depends on heartbeat.** RUNNING work with a heartbeat older than 30 minutes is `SUPERVISION LOST` (`board.py reconcile`/`status` print it and exit nonzero; `reconcile` also frees that work back to TODO, counting the attempt).
- **Secret scan limits.** The scan matches high-confidence secret patterns only; it is not proof that no secrets are present.
- **Internal measurement gaps.** OpenCode fingerprint and owner-message checks for V3/V4 are internal measurement gaps, not verified controls.
- **Muse probe and builder skills.** The fresh Muse role probe (V6) has no recorded response; builder skill loading rests on Return self-reports, with no machine attestation.

## Safety boundaries

- **Full access is execution permission, not freedom of goal.** Agents may run commands; they may not change what is being built.
- Builders never push, merge, rebase, reset, switch branches or touch the default branch, and commit only files on their ticket's may-touch list — one commit per task.
- Work happens on a disposable work branch. The default branch changes only through a single delivery commit whose tree equals the tested tree.
- Scope drift or a moved default branch stops the job and returns it to the supervisor.
- No secrets in tracked files: no passwords, tokens, cookies, keys or personal paths. Delivery includes a privacy scan of tracked files.
- Publishing happens only when the locked scope explicitly authorizes it.

## Contributing

Factory is developed through its own flow: changes are planned as packages, built on a work branch, verified by the scripts and tests, and delivered as one commit. Before proposing a change, read `AGENTS.md`, run `python -m pip install -r requirements-dev.txt`, then `python -m pytest -q`. Product direction lives in `docs/factory-v1/ROADMAP.md`.

No open-source licence is granted. All rights reserved; private evaluation only, until/unless the owner chooses a licence.

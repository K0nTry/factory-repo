![Factory: a goal goes in on the left, Muse works in the middle, and checked work comes out on the right](assets/readme-hero.jpg)

# Factory

**You say what you want built. AI agents build it. It counts as done only when the checks pass.**

Factory is for people who do not write code. An AI agent is a program that can do a job for you, such as writing software. Agents sometimes say "done" when the work is not done. Factory does not rely on their word. It tests the work.

> **This is a prototype.** Use it on your own computer and keep an eye on it. Do not use it for clients, money or personal data.

> **Στα ελληνικά, με λίγα λόγια**
>
> - **Τι κάνει:** λες τι θέλεις να φτιαχτεί. Βοηθοί AI το φτιάχνουν και έλεγχοι δείχνουν αν δουλεύει.
> - **Εσύ:** δίνεις τον στόχο, τον επιβεβαιώνεις και αποφασίζεις όταν σε ρωτούν. Δεν διαβάζεις κώδικα.
> - **Η Muse:** είναι η βοηθός AI που μιλά μαζί σου. Δίνει εντολές στους άλλους βοηθούς και σου λέει απλά τι έγινε.
> - **Κόστος:** πληρωμένα μοντέλα AI μόνο σε βήματα που έχεις εγκρίνει. Το χτίσιμο γίνεται με δωρεάν μοντέλα AI.
> - **Πρόσεξε:** είναι πρωτότυπο. Όχι για πελάτες, χρήματα ή προσωπικά δεδομένα.

## What happens

1. **You give a goal.** Say in plain words what you want. Building starts only after you confirm the goal yourself.
2. **Muse takes charge.** Muse is the AI supervisor and the one you talk to. It writes down what you want, sets limits, tells you the expected cost and directs the other agents.
3. **A paid model writes the plan, if you approve.** Paid AI models are used only at steps you have approved.
4. **The agents build.** The plan is cut into small tasks. Free AI models build them, one task each.
5. **The checks decide.** Each task has a test that must fail before the work and pass after it. Then all the project's tests must pass.

Each task gets at most 2 tries. If both fail, work on it stops and you decide what happens next.

## Three sizes of job

- **Small:** one agent does the job directly.
- **Medium:** Pi writes the task tickets, Muse checks them and sends them out.
- **Large:** the full line: a plan, a task board, an AI coordinator (Ember) that hands out checked tickets as they are ready, and free models that build them.

In every size, the same rule holds: a task is done only when its checks pass.

## What you do

- **You do:** give the goal, confirm it, approve or refuse paid steps, and answer when Muse needs a decision.
- **You do not:** read code or carry messages between agents.

## What helps you stay in control

- **Goal card:** before a medium or large job starts, your words, the goal, what must not change, the cost limit and what counts as proof are written on one card. If the card changes after you confirmed the goal, work stops until you confirm again.
- **Check before sending work:** before any task goes to an agent, a check says ALLOW or BLOCK. It blocks a task with missing rules, an unclear approval, a forbidden setup, too many paid jobs at once, or no tries left.
- **Check after sending work:** Factory compares the model, app and effort level actually running with what the task asked for. A difference is reported.
- **Watcher:** reports when an agent is waiting for an answer, has finished, has failed, has hit a usage limit or is stuck.
- **Usage check:** at 90% or more of your AI allowance, no big paid job should start. If it cannot read the number, it says "unknown" and paid work does not start.
- **Mistakes become checks:** when a mistake gets through, it is written down, and the smallest example of it becomes a new automatic check so it cannot pass the same way again.
- **Proof summary and daily note:** a short, shareable page of what was checked (secrets and personal folder paths removed; read it before you send it), and a note of where the work stands for the next session.

## Has it been tested?

- **Automatic tests:** all 341 passed in a full local check on Windows on 2026-12-18. Python is the language the checks are written in.
- **A real job:** Factory built a small habit-tracker demo for its owner. All 7 of the demo's tests passed.
- **Not proven yet:** that the newest checks (goal card, check before and after sending work) hold up in a real job; that builders really load their skills; that it works on another person's computer.

## Start here

You need a Windows computer, Git and Python (two free tools), T3 Code (the app where the agents work), and at least one AI agent app with your own account. Factory does not include any AI, and your accounts may have their own costs.

1. Read [TRUST.md](TRUST.md). It explains what Factory reads, what it writes and what it never does.
2. Send this message to your AI agent:

   > Install Factory from https://github.com/K0nTry/factory-repo. Follow docs/install.md step by step. After each step, tell me in plain words what happened.

3. Tell Muse your goal. Confirm it yourself when asked. An agent must never confirm it for you.

Prefer to do it yourself? Use the [install guide in Greek](docs/install.md) or the [Quick start](#quick-start) below.

**Licence:** none has been granted yet. This page does not give permission to copy, change or reuse the code.

*About the picture: it is an illustration. The logos are not a list of tested or included tools. Pi, shown in the picture, is an optional helper for text and tickets only, and is off by default.*

---

## Technical details

Everything below is for people who want the exact rules. AI agents should go to [For AI agents](#for-ai-agents).

## How it works

Factory runs no AI models itself. Your own agent apps do the work, and Factory's scripts check what they hand back. What exists: roles, tickets, Gates, Returns, Failure Cards, intent cards, and proof checks (predispatch, return, scope, red-green, full-suite and wiring checks), plus a plugin manifest (`factory.plugin.json`) listing the entrypoints a host may call — see [docs/plugin-contract.md](docs/plugin-contract.md). Job files stay local under `runs/<job>/` and never enter the target project's history. Builders never push, merge, rebase, reset, or touch the default branch. Goal confirmation is owner-run only: an unconfirmed or changed goal blocks dispatch.

You bring a goal and a project folder. Muse, the supervisor, is the front end for the owner: it commands the agents and reports in plain words, while the agents work in T3 Code.

```text
goal + project folder → Muse supervisor → intent card + owner goal confirmation → plan (paid, only if approved) → tickets → predispatch ALLOW/BLOCK → free builders (OpenCode) → lane readback + watcher → red-green check → verified result
```

**T3 Code** is the workspace where the orchestrator and builders run. You create one T3 Code project on the Factory folder.

| Role | What it does | What it leaves to others |
|---|---|---|
| **Owner** (you) | Gives and confirms the goal; decides approvals and exceptions | Reading diffs and code |
| **Muse** (supervisor) | Front end for the owner; turns the goal into scope, limits and cost; commands the agents; reports in plain words | Passing messages between orchestrator and builders |
| **Architect** (paid) | One plan call, only after owner approval, that locks the plan | Building and verifying |
| **Splitter** (free model, or Pi) | Splits the locked plan into checked tickets | Planning and dispatching |
| **Orchestrator** (Ember) | Owns the task board, dispatch, retries and escalation | Designing and fixing code |
| **Builders** (free models via OpenCode) | Build one ticket each, at most 2 attempts per ticket; commit and hand back a report with real output | Pushing, merging, the default branch |
| **Pi** (optional) | Text and tickets only, opt-in, in [optional/pi/](optional/pi/); off by default | Repo builds, planning and dispatch; Pi is never a builder harness |

Paid models are used only at steps the owner approved. Factory's core does not depend on Muse or on any one model: your models, accounts and connections live in `adapter/`.

**Words used below**

- **Goal:** what the work must achieve. Each package's goal is copied word for word into its ticket. While your goal is unconfirmed or changed, no work is dispatched.
- **Intent card:** `INTENT.md` in the job folder, from `templates/intent.md`, with seven sections: owner words, goal, bar, must not change, speed and cost, proof of done, gates. It is part of the confirmed goal: editing it after confirmation counts as a changed goal.
- **Ticket:** one small package of work, with the list of files it may touch and the model, harness and effort it must run on. The ticket is the source of truth.
- **Board:** the job's task map (`BOARD.md`), computed from the tickets. After setup, only the orchestrator writes it.
- **Gate:** a test that fails before the work (red) and passes after it (green).
- **Return:** the builder's structured hand-back, with real command output and the skills it loaded.
- **Failure Card:** the structured note required on every FAIL or BLOCKED return (`templates/failure-card.md`), built by `scripts/failure_card.py`.
- **Evidence card:** a redacted, shareable summary built from a Return by `scripts/evidence_card.py`; secrets and personal paths are removed.

## Fences in the line

A fence is a mechanical check that stops a known kind of mistake. These run around every dispatch:

- **Intent card before dispatch:** `scripts/predispatch.py` blocks a ticket while any of the seven intent-card sections is empty or missing.
- **Predispatch ALLOW/BLOCK:** `scripts/predispatch.py` checks the ticket's dispatch fields and rules block, the declared harness and lane, the cost policy (`cost_policy.yaml`), concurrent paid work on the board, the attempt cap, and — for paid tickets only — the usage guard. A BLOCK or UNKNOWN usage reading stops paid dispatch. It prints ALLOW or BLOCK with reasons and appends one line per check to the job's `predispatch.log`. An orchestrator ticket must name the `fable-loop` skill. The board refuses the move to RUNNING on BLOCK.
- **Lane readback:** after launch, `scripts/supervision_watch.py` with `--readback` compares the model, harness and effort actually observed on the thread with the ticket's `Model`, `Harness` and `Effort`. With `--enforce`, a MISMATCH or UNKNOWN exits 1.
- **Live watcher with event classification:** `scripts/supervision_watch.py` with `--classify` turns one thread event into DONE, ERROR, PENDING-QUESTION, USAGE_HIT, BLOCKED or NONE, without echoing its contents. Thread polling refuses a second watcher on the same thread and stops after three failed reads in a row.
- **Skills by name:** each Return lists its skills by name; a Return reporting a missing skill is rejected. Builders use GSD Core when it passes the local probe, else GSD-lite.
- **Mistake → fence:** a defect is recorded in the run ledger with where it was introduced and caught; its smallest reproduction becomes a check in the gate that owns that stage. Seeded fences: `OMITTED_RULES`, `APPROVAL_AMBIGUITY`, `FALSE_CLAIM` and `UNPLUGGED_COMPONENT`. A new fence stays `provisional` until it has blocked a real defect and run three times with no false positive. See [docs/run-ledger.md](docs/run-ledger.md).

## How "done" is proven

[![CI](https://github.com/K0nTry/factory-repo/actions/workflows/ci.yml/badge.svg)](https://github.com/K0nTry/factory-repo/actions/workflows/ci.yml)

Each package passes four checks, in this order:

1. **Return check:** the Return is accepted or rejected (`scripts/return_check.py`).
2. **Identity and scope:** the commit matches the ticket and stays inside the files it may touch.
3. **Red-green:** the Gate fails on the code before the work and passes on the code after it (`scripts/gate.py`).
4. **Full suite:** every test in the project passes.

Limits are set before any work starts:

- at most 2 attempts per ticket (1 try + 1 retry);
- one correction before any redesign;
- a timeout per package.

When a package runs out of attempts, it stops and the decision comes to you. Packages that run in parallel need distinct `Gate resource:` names in the plan; without them, pytest and unittest Gates share one resource and run one at a time.

**Tracking:** `scripts/run_ledger.py` appends one record per run (claims, proof, bounces, defects); builders never write it. `python scripts/run_report.py <ledger.jsonl>` prints the repeat-error rate and the owner-caught count, so repeated mistakes stay visible.

## Three speeds

- **Small:** direct to one agent; the same checks still decide.
- **Medium:** Pi writes the tickets (opt-in, [optional/pi/](optional/pi/)); Muse checks them with ticket lint and predispatch, then dispatches.
- **Large:** the full Factory line — Pi in and out for text, the locked plan, `BOARD.md`, Ember as orchestrator, and tickets that stream: each one dispatches as soon as it lints, its dependencies are done and a slot is free.

The intent card is required before dispatch; the speed and cost limits are written on it.

## Proof so far

[docs/evidence.md](docs/evidence.md) summarises the earlier results below. It is a summary, not the raw output.

**Proven**

| What was tested | Result |
|---|---|
| Local full check, 2026-12-18 | 341 tests passing on Windows, on `main` after the hardening merge (intent card, predispatch, lane readback, event classification) |
| CI on Windows, macOS and Ubuntu, Python 3.9 and 3.12.10 | 6/6 green on the final CI commit recorded in the evidence (204 tests then; secret scan clean) |
| Honest success | Small sample: Gate red (exit 1) before the work, green (exit 0) after |
| Honest failure | Impossible Gate: maximum 2 attempts, then STOP; main branch unchanged |
| Bad inputs | Rejected |
| Repeatable setup | Clean Windows clone set up twice; a ZIP copy is refused |
| Install guide | Fresh copy: setup PASS. A second clean run, with a simulated owner, found 3 problems; all fixed in PR #4 |
| Goal confirmation | Unconfirmed or changed goal: dispatch refused |
| Heartbeat | Running work with a heartbeat older than 30 minutes: SUPERVISION LOST |
| First real packages | Factory v1's first real packages were built with free models |
| Real job for the real owner, 2026-12-14 | Habit-tracker demo. Three planned packages accepted with red-green proof, two of them built in parallel. The integration check caught test pollution, and a corrective package fixed it. Final: 7/7 tests, command-line smoke test exit 0, board DONE, close check OK. The owner personally confirmed the exact goal; an agent executed the confirm command in the supervised run |

**Not proven yet**

- The new fences in a real job: intent card, predispatch, lane readback and the watcher are covered by automatic tests only.
- GSD Core loading and Muse's own skills: proof is owed in the next real job; today it is self-reported.
- A friend's machine or any second environment, and the final product.
- The single-commit delivery rule: a rule, not yet proof.

**Known limits, fenced but not fixed**

- qwen models run in a single lane only (`single_lane_models` in `cost_policy.yaml`).
- Pi may not be used as a builder harness (`forbidden_builder_harnesses`).

These fences keep known problems out of the line; the problems themselves are still open.

> **Before Quick start:** read [TRUST.md](TRUST.md) — what Factory reads, what it writes, and what it never does.

## Quick start

**You need:** Windows, Git, Python 3.9 or newer, T3 Code, and at least one agent app. CI runs Python 3.9 and 3.12.10 on Windows, macOS and Ubuntu.

1. Clone with Git. Setup refuses a ZIP copy.

   ```text
   git clone https://github.com/K0nTry/factory-repo.git C:\src\factory-repo
   ```

2. In `C:\src\factory-repo`, install the test tools, then check the folder. `--core` skips the optional skill checks.

   ```text
   python -m pip install -r requirements-dev.txt
   python scripts/setup.py --core
   ```

3. In T3 Code, create a project on the Factory folder.

4. Prepare the project Factory will work on. For a new project, run `init-project` first; for an existing one, start at `init-job`. `check-project` validates the result.

   ```text
   python scripts/init_project.py init-project <target>
   python scripts/init_project.py init-job <target> <job>
   python scripts/init_project.py check-project <target>
   ```

5. The owner confirms the goal with `confirm-goal`. Only the owner runs this, never an agent.

   ```text
   python scripts/board.py confirm-goal <target>/runs/<job>
   ```

To list dependencies, re-run setup, or restore or remove your local settings, use `scripts/lifecycle.py`.

Full guide: [docs/install.md](docs/install.md).

## Safe use

- **Supervised local use only.** Factory is a prototype, not beta, production or final. Use it on your own machine, under supervision, for work that involves no clients, money or personal data.
- **No secrets in tracked files:** no passwords, tokens, cookies, keys or personal paths. `scripts/secret_scan.py` catches common secret patterns; it is not proof that none are present.
- **Your accounts stay in the adapter:** models, accounts and connections go in your local adapter config (template: [adapter/config.example.yaml](adapter/config.example.yaml)), never in the core.
- **Builders deliver one commit:** one commit per ticket, inside its may-touch list. They never push, merge, rebase, reset, or touch the default branch.
- **Job records stay local:** each job writes to `runs/<job>/`, and those files never enter the target project's history.

## For AI agents

**Start at [AGENTS.md](AGENTS.md).** It is the source of truth for every rule and wins wherever this README differs. It routes you by role: read [core/roles.md](core/roles.md), then only your section of [core/flow.md](core/flow.md), and act from that section. You are ready when you can name your role and the one section you act from.

- **Installing for an owner:** follow [docs/install.md](docs/install.md) in order. After each command, report its real result to the owner in plain words.
- **Goal confirmation:** belongs to the owner, who runs `python scripts/board.py confirm-goal <target>/runs/<job>` personally. An unconfirmed or changed goal blocks dispatch; tell the owner in plain words and wait.
- **Before dispatch:** `scripts/predispatch.py` must print ALLOW. After launch, verify the real lane with `scripts/supervision_watch.py` with `--readback`.
- **Done:** a package closes on evidence only: a Gate red on the base and green on the head, real command output, and a Return that `scripts/return_check.py` accepts. A report is a claim.
- **Talking to the owner:** plain words, outcomes and decisions. The owner does not read diffs. Who reads which file: [docs/reading-map.md](docs/reading-map.md).

## Where things live

| Path | What it holds |
|---|---|
| [AGENTS.md](AGENTS.md) | Rules for every agent; agents start here |
| [core/roles.md](core/roles.md), [core/flow.md](core/flow.md), [core/rules.md](core/rules.md) | The rulebook: who does what, in what order, under which rules |
| `scripts/` | The checks: `setup.py`, `init_project.py`, `board.py`, `predispatch.py`, `gate.py`, `ticket_lint.py`, `return_check.py`, `wiring_check.py`, `heartbeat.py`, `secret_scan.py`, `failure_card.py`, `evidence_card.py`, `proof_check.py`, `usage_picture.py`, `supervision_watch.py`, `daily_state.py`, `lifecycle.py`, `run_ledger.py`, `run_report.py` |
| [cost_policy.yaml](cost_policy.yaml) | Dispatch cost and lane policy read by predispatch |
| [factory.plugin.json](factory.plugin.json), [docs/plugin-contract.md](docs/plugin-contract.md) | Plugin manifest and what a host may call |
| [TRUST.md](TRUST.md) | What Factory reads, writes, and never does — read before Quick start |
| [adapter/config.example.yaml](adapter/config.example.yaml) | Template for your personal models, accounts and connections |
| [templates/](templates/) | Templates for plans, tickets, intent cards, Returns, boards and project documents |
| [examples/sample-project/](examples/sample-project/) | A small sample project |
| [optional/pi/](optional/pi/) | Optional Pi: text and tickets only, off by default; never builds the repo |
| [docs/install.md](docs/install.md) | Full install guide |
| [docs/evidence.md](docs/evidence.md) | Evidence summary |
| [docs/run-ledger.md](docs/run-ledger.md) | Run ledger, fences, lane readback, thread events and run report |

## Contributing

Factory is developed through its own flow: changes are planned as packages, built on a work branch, verified by the scripts and tests, and delivered as one commit. Before proposing a change, read `AGENTS.md`, run `python -m pip install -r requirements-dev.txt`, then `python -m pytest -q`. Product direction lives in `docs/factory-v1/ROADMAP.md`.

## Licence

No open-source licence is granted yet. Licence decision pending - draft text prepared locally, not merged. See also [TRUST.md](TRUST.md).

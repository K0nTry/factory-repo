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
> - **Κόστος:** το σχέδιο θέλει μία πληρωμένη κλήση AI, μόνο με την έγκρισή σου. Το χτίσιμο γίνεται με δωρεάν μοντέλα AI.
> - **Πρόσεξε:** είναι πρωτότυπο. Όχι για πελάτες, χρήματα ή προσωπικά δεδομένα.

## What happens

1. **You give a goal.** Say in plain words what you want. Building starts only after you confirm the goal yourself.
2. **Muse takes charge.** Muse is the AI supervisor and the one you talk to. It sets limits, tells you the expected cost and directs the other agents.
3. **Opus writes the plan.** Opus is a paid AI model. It is called once for the plan, and only if you approve.
4. **The agents build.** The plan is cut into small tasks. Ember, the AI coordinator, hands them out to free AI models.
5. **The checks decide.** Each task has a test that must fail before the work and pass after it. Then all the project's tests must pass.

Each task gets at most 2 tries. If both fail, work on it stops and you decide what happens next.

## What you do

- **You do:** give the goal, confirm it, approve or refuse the paid plan, and answer when Muse needs a decision.
- **You do not:** read code or carry messages between agents.

## What helps you stay in control

- **Usage check:** looks at how much of your AI allowance is used. At 90% or more, no big paid job should start. If it cannot read the number, it says "unknown".
- **Watcher:** reports when an agent is waiting for an answer, has finished or is stuck.
- **Proof summary:** a short page showing what was checked. It is made for sharing, with secrets and personal folder paths removed. Read it before you send it.
- **Daily note:** saves where the work stands, so the next session can continue from there.
- **Setup tool:** checks that Factory is ready to run. It can also back up, restore or remove your Factory settings.

## Has it been tested?

- **Automatic tests:** all 248 passed in the last full local check, on Windows. Python is the language the checks are written in.
- **A real job:** Factory built a small habit-tracker demo for its owner. All 7 of the demo's tests passed.
- **Not proven yet:** that it works on another person's computer.

## Start here

You need a Windows computer, Git and Python (two free tools), T3 Code (the app where the agents work), and at least one AI agent app with your own account. Factory does not include any AI, and your accounts may have their own costs.

1. Read [TRUST.md](TRUST.md). It explains what Factory reads, what it writes and what it never does.
2. Send this message to your AI agent:

   > Install Factory from https://github.com/K0nTry/factory-repo. Follow docs/install.md step by step. After each step, tell me in plain words what happened.

3. Tell Muse your goal. Confirm it yourself when asked. An agent must never confirm it for you.

Prefer to do it yourself? Use the [install guide in Greek](docs/install.md) or the [Quick start](#quick-start) below.

**Licence:** none has been granted yet. This page does not give permission to copy, change or reuse the code.

*About the picture: it is an illustration. The logos are not a list of tested or included tools. Pi, shown in the picture, is an optional helper for text only and is off by default.*

---

## Technical details

Everything below is for people who want the exact rules. AI agents should go to [For AI agents](#for-ai-agents).

## How it works

Factory runs no AI models itself. Your own agent apps do the work, and Factory's scripts check what they hand back. What exists: roles, tickets, Gates, Returns, Failure Cards, and proof checks (return, scope, red-green and full-suite checks), plus a plugin manifest (`factory.plugin.json`) listing the entrypoints a host may call — see [docs/plugin-contract.md](docs/plugin-contract.md). Job files stay local under `runs/<job>/` and never enter the target project's history. Builders never push, merge, rebase, reset, or touch the default branch. Goal confirmation is owner-run only: an unconfirmed or changed goal blocks dispatch.

You bring a goal and a project folder. Muse, the supervisor, commands the agents and reports to you in plain words, while the agents work in T3 Code.

```text
goal + project folder → Muse supervisor → owner approval → Opus architect (one plan call) → Ember orchestrator → tickets → free builders → red-green check → verified result
```

**T3 Code** is the workspace where the orchestrator and builders run. You create one T3 Code project on the Factory folder.

| Role | What it does | What it leaves to others |
|---|---|---|
| **Owner** (you) | Gives and confirms the goal; decides approvals and exceptions | Reading diffs and code |
| **Muse** (supervisor) | Commands the agents; turns the goal into scope, limits and cost; reports to you in plain words | Passing messages between orchestrator and builders |
| **Architect** (Opus) | One paid plan call, only after owner approval, that locks the plan | Building and verifying |
| **Splitter** (free model) | Splits the locked plan into checked tickets | Planning and dispatching |
| **Orchestrator** (Ember, max effort) | Owns the task board, dispatch, retries and escalation | Designing and fixing code |
| **Builders** (free models, max effort) | Build one ticket each, at most 2 attempts per ticket; commit and hand back a report with real output | Pushing, merging, the default branch |
| **Pi** (optional) | Text-only template/text help in [optional/pi/](optional/pi/); off by default | Repo builds, planning and dispatch |

The only paid call named here is the architect's one plan call; the orchestrator is Ember at max effort and the builders are free models at max effort. Factory's core does not depend on Muse or on any one model: your models, accounts and connections live in `adapter/`.

**Words used below**

- **Goal:** what the work must achieve. Each package's goal is copied word for word into its ticket. While your goal is unconfirmed or changed, no work is dispatched.
- **Ticket:** one small package of work, with the list of files it may touch. The ticket is the source of truth.
- **Board:** the job's task map (`BOARD.md`), computed from the tickets. After setup, only the orchestrator writes it.
- **Gate:** a test that fails before the work (red) and passes after it (green).
- **Return:** the builder's structured hand-back, with real command output.
- **Failure Card:** the structured note required on every FAIL or BLOCKED return (`templates/failure-card.md`), built by `scripts/failure_card.py`.
- **Evidence card:** a redacted, shareable summary built from a Return by `scripts/evidence_card.py`; secrets and personal paths are removed.

**Supervision, usage and handoff**

- **Usage guard:** before dispatch, run `scripts/usage_picture.py` with `--guard`. No big paid job at 90% or more of the day/week window; on a hit, rotate to a free model. An unknown reading is stated honestly as UNKNOWN, never treated as clear.
- **Supervision watcher:** `scripts/supervision_watch.py` reports PENDING-QUESTION, FINISH and STALL (and FAILED/INTERRUPTED) session states.
- **Daily state:** `scripts/daily_state.py` settle writes the day's note from the job STATE and records the previous thread id for handoff.
- **Lifecycle:** `scripts/lifecycle.py` lists dependencies and runs the setup check for install and update, backing up the local config first. Rollback restores that config backup; uninstall removes only the config and its backup. It does not download new versions.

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

## Tracking and self-correction

- **Run ledger:** `scripts/run_ledger.py` appends one record per run — claims, proof, bounces and defects. Records are append-only, and builders never write the ledger. See [docs/run-ledger.md](docs/run-ledger.md).
- **Defect → fence:** a defect is first recorded with where it was introduced and caught, then the smallest reproduction fixture that shows it becomes a mechanical check. Four fences are seeded: `OMITTED_RULES`, `APPROVAL_AMBIGUITY`, `FALSE_CLAIM` and `UNPLUGGED_COMPONENT`. A fence counts as `fenced` only when its fixture blocks and the rest of the suite stays green.
- **Run report:** `python scripts/run_report.py <ledger.jsonl>` prints the repeat-error rate (the share of defects repeating an earlier one) and the owner-caught count (defects the owner caught), so repeated mistakes stay visible instead of becoming a claim.

## Three speeds

- **Small:** a direct builder route, free models only, for small work.
- **Medium:** Muse prepares the tickets, then the same checks decide.
- **Large:** the full line — Pi Fable entry → Claude plan → Pi Astra tickets → Ember orchestrator → GSD builders, each ticket still under the same limits and checks.

## Proof so far

[docs/evidence.md](docs/evidence.md) summarises the results below. It is a summary, not the raw output.

**Proven**

| What was tested | Result |
|---|---|
| CI on Windows, macOS and Ubuntu, Python 3.9 and 3.12.10 | 6/6 green on the final CI commit (204 tests then; secret scan clean); latest local full check: 248 tests passing |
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

- A friend's machine or any second environment, and the final product.
- A fresh Muse role check: no recorded response yet.
- Builders loading their skills: self-reported only.
- The single-commit delivery rule: a rule, not yet proof.

> **Before Quick start:** read [TRUST.md](TRUST.md) — what Factory reads, what it writes, and what it never does.

## Quick start

**You need:** Windows, Git, Python 3.9 or newer, T3 Code, and at least one agent app. CI runs Python 3.9 and 3.12.10 on Windows, macOS and Ubuntu — 6/6 green on the final CI commit (204 tests then); the latest local full check is 248 tests.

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
- **Done:** a package closes on evidence only: a Gate red on the base and green on the head, real command output, and a Return that `scripts/return_check.py` accepts. A report is a claim.
- **Talking to the owner:** plain words, outcomes and decisions. The owner does not read diffs.
- **Who reads which file:** [docs/reading-map.md](docs/reading-map.md).

## Where things live

| Path | What it holds |
|---|---|
| [AGENTS.md](AGENTS.md) | Rules for every agent; agents start here |
| [core/roles.md](core/roles.md), [core/flow.md](core/flow.md), [core/rules.md](core/rules.md) | The rulebook: who does what, in what order, under which rules |
| `scripts/` | The checks: `setup.py`, `init_project.py`, `board.py`, `gate.py`, `ticket_lint.py`, `return_check.py`, `heartbeat.py`, `secret_scan.py`, `failure_card.py`, `evidence_card.py`, `proof_check.py`, `usage_picture.py`, `supervision_watch.py`, `daily_state.py`, `lifecycle.py`, `run_ledger.py`, `run_report.py` |
| [factory.plugin.json](factory.plugin.json), [docs/plugin-contract.md](docs/plugin-contract.md) | Plugin manifest and what a host may call |
| [TRUST.md](TRUST.md) | What Factory reads, writes, and never does — read before Quick start |
| [adapter/config.example.yaml](adapter/config.example.yaml) | Template for your personal models, accounts and connections |
| [templates/](templates/) | Templates for plans, tickets, Returns, boards and project documents |
| [examples/sample-project/](examples/sample-project/) | A small sample project |
| [optional/pi/](optional/pi/) | Optional Pi: text-only template/text help, off by default; never builds the repo |
| [docs/install.md](docs/install.md) | Full install guide |
| [docs/reading-map.md](docs/reading-map.md) | Who reads which file |
| [docs/evidence.md](docs/evidence.md) | Evidence summary |
| [docs/run-ledger.md](docs/run-ledger.md) | Run ledger, defect log, fences and run report |

## Contributing

Factory is developed through its own flow: changes are planned as packages, built on a work branch, verified by the scripts and tests, and delivered as one commit. Before proposing a change, read `AGENTS.md`, run `python -m pip install -r requirements-dev.txt`, then `python -m pytest -q`. Product direction lives in `docs/factory-v1/ROADMAP.md`.

## Licence

No open-source licence is granted yet. Licence decision pending - draft text prepared locally, not merged. See also [TRUST.md](TRUST.md).

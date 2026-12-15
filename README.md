# Factory

[![CI](https://github.com/K0nTry/factory-repo/actions/workflows/ci.yml/badge.svg)](https://github.com/K0nTry/factory-repo/actions/workflows/ci.yml)

**Prototype.** Factory is a working prototype for supervised local use, not a production product. It is Windows-first: macOS and Linux are untested.

**Agents do the work. Checks decide when it is done.**

Factory is a rulebook plus a few small checking scripts. It lets your own AI agent apps carry out a software job for someone who does not write code, and it closes each piece of work only on proof. An agent's report is a claim; a passing check is evidence.

Factory runs no AI models itself. Your own agent apps do the work, and Factory's scripts check what they hand back. What exists: roles, tickets, Gates, Returns, Failure Cards, and proof checks (return, scope, red-green and full-suite checks), plus a plugin manifest (`factory.plugin.json`) listing the entrypoints a host may call — see [docs/plugin-contract.md](docs/plugin-contract.md). Job files stay local under `runs/<job>/` and never enter the target project's history. Builders never push, merge, rebase, reset, or touch the default branch. Goal confirmation is owner-run only: an unconfirmed or changed goal blocks dispatch.

- **You, the owner:** give the goal, confirm it, and decide approvals and exceptions. You never read code.
- **Muse, the supervisor in this setup:** turns your goal into scope, limits and cost, and reports to you in plain words.
- **The agents:** lock a plan, split it into small tickets, and build the tickets in parallel.
- **Proof:** each piece needs a test that fails before the work and passes after it. Then the whole test suite must pass.

*AI agent reading this? Go to [For AI agents](#for-ai-agents).*

> **Για τον ιδιοκτήτη, στα ελληνικά**
>
> - **Τι είναι:** κανόνες και μικροί έλεγχοι που βάζουν AI βοηθούς να κάνουν μια δουλειά λογισμικού για σένα. Κάθε κομμάτι κλείνει μόνο όταν ένας έλεγχος αποδείξει ότι έγινε.
> - **Εσύ:** λες τον στόχο, τον επιβεβαιώνεις και αποφασίζεις όταν οι κανόνες σταματούν και σε ρωτούν. Κώδικα δεν διαβάζεις.
> - **Η Muse:** μετατρέπει τον στόχο σε εύρος, όρια και κόστος και σου τα λέει απλά. Το σχέδιο το κλειδώνει ξεχωριστός σχεδιαστής· τη δουλειά τη χτίζουν δωρεάν μοντέλα.
> - **Απόδειξη:** ένα τεστ αποτυγχάνει πριν τη δουλειά και περνά μετά· στο τέλος περνούν όλα τα τεστ.
> - **Όριο:** πρωτότυπο για τοπική χρήση με επίβλεψη, Windows-first. Όχι για πελάτες, χρήματα ή προσωπικά δεδομένα.

## How it works

You bring a goal and a project folder. Muse sits at the centre: it talks with you, while the agents work in T3 Code.

```text
goal + project folder → Muse → locked plan → tickets → builders in parallel → red-green check → verified result
```

**T3 Code** is the workspace where the orchestrator and builders run. You create one T3 Code project on the Factory folder.

| Role | What it does | What it leaves to others |
|---|---|---|
| **Owner** (you) | Gives and confirms the goal; decides approvals and exceptions | Reading diffs and code |
| **Muse** (supervisor) | Turns the goal into scope, limits and cost; reports to you in plain words | Passing messages between orchestrator and builders |
| **Architect** | One paid planning call that locks the plan | Building and verifying |
| **Splitter** (free model) | Splits the plan into checked tickets | Planning and dispatching |
| **Orchestrator** (one thread) | Owns the task board, dispatch, retries and escalation | Designing and fixing code |
| **Builders** (free models) | Build one ticket each; commit and hand back a report with real output | Pushing, merging, the default branch |

Paid models are used only for planning, orchestration, supervision and hard recovery. Factory's core does not depend on Muse or on any one model: your models, accounts and connections live in `adapter/`.

**Words used below**

- **Goal:** what the work must achieve. Each package's goal is copied word for word into its ticket. While your goal is unconfirmed or changed, no work is dispatched.
- **Ticket:** one small package of work, with the list of files it may touch. The ticket is the source of truth.
- **Board:** the job's task map (`BOARD.md`), computed from the tickets. After setup, only the orchestrator writes it.
- **Gate:** a test that fails before the work (red) and passes after it (green).
- **Return:** the builder's structured hand-back, with real command output.
- **Failure Card:** the structured note required on every FAIL or BLOCKED return (`templates/failure-card.md`), built by `scripts/failure_card.py`.

## How "done" is proven

Each package passes four checks, in this order:

1. **Return check:** the Return is accepted or rejected (`scripts/return_check.py`).
2. **Identity and scope:** the commit matches the ticket and stays inside the files it may touch.
3. **Red-green:** the Gate fails on the code before the work and passes on the code after it (`scripts/gate.py`).
4. **Full suite:** every test in the project passes.

Limits are set before any work starts:

- at most 3 attempts per package (1 try + 2 retries);
- one correction before any redesign;
- a timeout per package.

When a package runs out of attempts, it stops and the decision comes to you. Packages that run in parallel need distinct `Gate resource:` names in the plan; without them, pytest and unittest Gates share one resource and run one at a time.

## Proof so far

[docs/evidence.md](docs/evidence.md) summarises the results below. It is a summary, not the raw output.

**Proven**

| What was tested | Result |
|---|---|
| CI on Windows, Python 3.12.10 | Full test suite passes; secret scan clean |
| Honest success | Small sample: Gate red (exit 1) before the work, green (exit 0) after |
| Honest failure | Impossible Gate: 3 attempts, then STOP; main branch unchanged |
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
- macOS and Linux: untested. Factory is Windows-first.

> **Before Quick start:** read [TRUST.md](TRUST.md) — what Factory reads, what it writes, and what it never does.

## Quick start

**You need:** Windows, Git, Python 3.9 or newer (tested on 3.12.10), T3 Code, and at least one agent app.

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
| `scripts/` | The checks: `setup.py`, `init_project.py`, `board.py`, `gate.py`, `ticket_lint.py`, `return_check.py`, `heartbeat.py`, `secret_scan.py`, `failure_card.py`, `proof_check.py`, `usage_picture.py` |
| [factory.plugin.json](factory.plugin.json), [docs/plugin-contract.md](docs/plugin-contract.md) | Plugin manifest and what a host may call |
| [TRUST.md](TRUST.md) | What Factory reads, writes, and never does — read before Quick start |
| [adapter/config.example.yaml](adapter/config.example.yaml) | Template for your personal models, accounts and connections |
| [templates/](templates/) | Templates for plans, tickets, Returns, boards and project documents |
| [examples/sample-project/](examples/sample-project/) | A small sample project |
| [optional/pi/](optional/pi/) | Optional Pi splitter, off by default |
| [docs/install.md](docs/install.md) | Full install guide |
| [docs/reading-map.md](docs/reading-map.md) | Who reads which file |
| [docs/evidence.md](docs/evidence.md) | Evidence summary |

## Contributing

Factory is developed through its own flow: changes are planned as packages, built on a work branch, verified by the scripts and tests, and delivered as one commit. Before proposing a change, read `AGENTS.md`, run `python -m pip install -r requirements-dev.txt`, then `python -m pytest -q`. Product direction lives in `docs/factory-v1/ROADMAP.md`.

## Licence

No open-source licence is granted yet. Licence decision pending - draft text prepared locally, not merged. See also [TRUST.md](TRUST.md).

# Onboard to Factory

Factory is a prototype for supervised local use, not a production product.
It is Windows-first. You need Windows, Git, Python, T3 Code, and an agent app.

## Start in 5 steps

1. **Get the folder.** Clone with Git into a folder of your own:

   ```text
   git clone https://github.com/K0nTry/factory-repo.git C:\src\factory-repo
   ```

   Setup refuses a ZIP copy.
2. **Check the folder.** In the Factory folder, run `python scripts/setup.py`.
   Add `--core` to skip the optional skill checks:

   ```text
   python scripts/setup.py --core
   ```

3. **Read in order.** Read this page, then `core/roles.md`, then only your
   section in `core/flow.md`. Stop there; each role reads only its section.
4. **Prepare the job and confirm the goal.** From the Factory folder, create
   the target's starter docs and job, then check the target:

   ```text
   python scripts/init_project.py init-project <target>
   python scripts/init_project.py init-job <target> <job>
   python scripts/init_project.py check-project <target>
   ```

   `check-project` lists placeholders until you fill them and prints `OK` when
   clean. You write `GOAL-REQUEST.md` in `<target>/runs/<job>/` and fill
   `Goal:`, `Done means:` and `Not-count example:` in its `PLAN.md` in your own
   words. Muse confirms the goal from those words and runs:

   ```text
   python scripts/board.py confirm-goal <target>/runs/<job>
   ```

   Until Muse confirms it, Factory refuses to start work.
5. **First ticket.** Work starts from a ticket. The ticket is the truth: touch
   only its may-touch files, prove the Gate red then green, and hand back a
   Return with the real output. No proof, not done.

Agents: read `docs/access.md` first, then start at `AGENTS.md` if your role is unclear.
Human detail: `README.md` (Quick start) and `docs/reading-map.md`.

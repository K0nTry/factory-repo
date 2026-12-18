# Muse Factory — metrics hypotheses

Every claim below is a hypothesis to test, not a result. No
percentage in this file is a measured fact unless its Status cell
says so. Local runs are evidence on one machine, not public proof
for other machines or other owners.

| Hypothesis | Metric | How we would measure | Status |
|---|---|---|---|
| A new owner can go from clone to a confirmed goal in under 5 minutes | Minutes from setup start to goal-confirmed timestamp, per fresh machine | Time a clean-machine run following `docs/install.md`; record start and confirmation times in the job evidence | GUESS - not measured |
| A failure card is understandable to a non-developer | Owner can say, unprompted, what failed and what to do next | After a real FAIL, ask the owner to paraphrase the card (`templates/failure-card.md` shape from `scripts/failure_card.py`); record their words, pass only if both fields are restated correctly | GUESS - not measured |
| The owner is woken in time when work finishes, stalls, hits cost, or blocks | Timely rate: rows with timely=yes within each kind's deadline, per setup | Fake-task trials per `docs/wakeup-protocol.md`, judged by `scripts/proof_check.py` (wakeup mode); a setup passes at 19 of 20 timely | GUESS - not measured; measured locally: 8 of 8 timely in local wake-up trials (runs/ evidence, not public proof) |
| Gates catch work that is not actually done | Share of bad or incomplete Returns stopped by the red-green Gate or the return check, before acceptance | Count rejected Returns and red-on-base results in job records (`scripts/gate.py`, `scripts/return_check.py`) over accepted ones | GUESS - not measured |
| The full test suite stays green as the rulebook grows | Suite result (pass/fail) and collected test count per run | Run the suite from the repository root and record command output | GUESS - not measured as a rate; measured locally: 204 tests collected, suite passes locally (runs/ evidence, not public proof) |
| Stalled supervision is noticed before the owner has to ask | Minutes from last heartbeat or session state change to a supervision-lost verdict | Watcher and heartbeat records (`scripts/supervision_watch.py`, `scripts/heartbeat.py`) compared with owner-visible events | GUESS - not measured |
| The usage guard warns before a quota block surprises the owner | Warnings issued before a blocked dispatch, and blocks avoided | Predispatch guard lines (`scripts/usage_picture.py`) logged per dispatch, compared with provider refusals | GUESS - not measured |
| A second, unrelated machine can set Muse Factory up from the docs alone | Setup pass/fail and problems found, per fresh environment | Clean-clone setup following `ONBOARD.md` and `docs/install.md` on a machine that is not the author's | GUESS - not measured |
| The owner never needs to read code to run a job | Count of owner decisions that required reading a diff or a log | Job record review at close: every owner prompt classified as plain-words decision or code-reading request | GUESS - not measured |

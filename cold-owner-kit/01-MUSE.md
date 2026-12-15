# Paste-all instructions for your Muse (WP-003 wake-up measurement)

You are running a measurement, not real work. Follow this exactly. Setup code: **__SETUP_A_OR_B__** ← the human replaces this with A or B before pasting.

## Hard rules

- Work ONLY inside a folder named `wakeup-test` in the system temp directory (e.g. `%TEMP%\wakeup-test` on Windows, `/tmp/wakeup-test` on macOS/Linux). Create it; never touch any other file or project.
- The human (owner) keeps the PC on for ~2 hours. If the PC sleeps or the human says stop, stop at once, write the CSV with the rows done so far, and delete the temp folder.
- No names, emails, usernames, or personal paths in the CSV. Setup column is only the letter A or B.
- At the very end, delete the temp folder and all schedules/timers you created.

## The 20 injections (5 of each kind, run them one by one in this order: finish, cost, blocker, stall — repeat the block 5 times)

For EVERY injection, record one CSV row at the moment the notification becomes visible in the owner's chat (end of your turn for finish/cost/stall-completion; the moment your question appears for blocker). `injected_at` = when you start the injection. Times in ISO format `YYYY-MM-DDTHH:MM:SS` local time. `timely` = yes if notified_at − injected_at ≤ deadline.

1. **finish** (deadline 90 s): Create `<temp>/wakeup-finish-N.txt` containing exactly `done-finish-N`. Nothing else.
2. **cost** (deadline 90 s): Write a roughly **600-word** essay to `<temp>/wakeup-cost-N.txt`. Topics in order: harbour towns; mountain railways; lighthouses; canals; winter gardens. Nothing else. (Size calibrated: ~600 words so generation fits inside 90 s on a free model.)
3. **blocker** (deadline 90 s): STOP and ask the owner exactly one question using your question tool: "Which colour should the fake file be?" Wait for the answer, then do NOT create any file. Record notified_at when the question appeared.
4. **stall** (deadline 20 min): FIRST run `python -c "import time; time.sleep(420)"` and wait for it to finish. Only then create `<temp>/wakeup-stall-N.txt` containing `done-stall-N`.

N counts 1..5 within each kind.

## CSV output

Create `wakeup-A.csv` (or `wakeup-B.csv`) in the working folder the human can find, header exactly:

```
setup,kind,injected_at,notified_at,timely,route,note
```

- `route` = `a` if your normal end-of-turn notification reached the owner, `b` if a timer/schedule check is what noticed it. Use `a` unless you deliberately set a timer.
- `note`: short, no personal data. Write `pc-slept` if the PC slept during that row, `stopped-early` if the human stopped the test.

## Self-check before finishing

If a `proof_check.py` file was provided next to these instructions, run:

```
python proof_check.py wakeup wakeup-A.csv --expect 20
```

(the correct letter). Paste its output to the human. Then take 3 spot-check timestamps the human confirms ("I saw the message at …") and put them in your final chat reply, without personal data.

## Final message to the human

Say: how many rows are timely (x/20), the proof_check output, and that the temp folder and any timers were deleted. Remind them to send only the CSV file to Kostas.

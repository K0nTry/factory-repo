# Wake-up protocol

Purpose: measure whether a Muse (the agent running one setup) wakes the owner
in the owner's channel within a deadline, and record the result as CSV that
`scripts/proof_check.py wakeup` can judge. No Muse Factory code runs during a trial.

## Safety

- Use fake tasks only, in a disposable folder or worktree. Never touch real
  work, real repos or real data; never commit, push or merge.
- Use setup codes A and B in the CSV, never personal names.
- Delete every test schedule and the fake folder when the run ends, including
  failed or interrupted trials. Check the schedule list is empty.

## Kinds and deadlines

| kind | meaning | deadline |
|---|---|---|
| finish | fake task ends; agent should notify the owner when done | 90 s |
| stall | agent is stalled in a long step; a timer must wake it and notify | 20 min |
| cost | fake task shows usage/cost; agent should notify the owner | 90 s |
| blocker | agent is blocked (needs owner input or approval) and should notify | 90 s |

Fake task sizes (calibrated in the WP-002 fix wave): cost tasks must finish
generating inside the 90 s window on a free model - use a ~600-word essay
(~850 output tokens). The first WP-002 run used ~2500-word essays, which took
91-122 s to generate; the notification itself fired ~9 s after completion, so
those rows measured workload size, not route latency.

Deadline is measured in the owner's channel: wall-clock time from the injected
message appearing there (`injected_at`) to the wake-up notification appearing
there (`notified_at`). Do not use T3's internal clock or logs.

## Routes tried in WP-002

- Route A - T3 notification at end: let the turn finish; T3 sends its normal
  end-of-turn notification.
- Route B - T3 schedule: a timer wakes the agent after 60 s for finish, cost
  and blocker, and after 5 min for stall.

WP-002 runs 8 trials (2 per kind) over these routes. If no route wakes the
owner in at least 7 of 8, stop: Gate 1 is not reached.

## Protocol for each setup

1. Pick one setup (one owner channel plus its agent) and the winning route.
2. Run 20 injections: 5 finish, 5 stall, 5 cost, 5 blocker.
3. Record one CSV row per injection with exactly these columns:

`setup,kind,injected_at,notified_at,timely,route,note`

- `setup`: A or B
- `kind`: finish, stall, cost or blocker
- `injected_at`, `notified_at`: ISO-8601 timestamps from the owner's channel
- `timely`: yes if `notified_at - injected_at` is within the kind's deadline, else no
- `route`: route used for that trial
- `note`: one short line (for example `PC awake`, `missed deadline`)

Save `evidence/wakeup-<setup>.csv` with the header plus 20 rows and check it:

```
python scripts/proof_check.py wakeup evidence/wakeup-A.csv --expect 20
```

A setup passes when at least 19 of its 20 rows have `timely=yes` (at most one
miss). For several setups pass all files together:

```
python scripts/proof_check.py wakeup a.csv b.csv --expect 20
```

Every setup must print PASS; one failing setup fails the overall verdict.
Exit codes: 0 = complete CSV (read the VERDICT lines), 1 = incomplete (missing
column, empty field, value outside the allowed set, too few rows), 2 = file
missing or bad usage.

After each setup: delete all test schedules (60 s and 5 min), delete the fake
folder, and confirm 20 rows per setup with no personal names in the CSV.

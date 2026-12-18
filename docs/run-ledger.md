# Run ledger

One JSONL file, one run per line. The ledger is the factory's memory of
what actually happened per run: claims, proof, bounces and defects. It is
append-only — a record is never edited or replaced, only appended — and
it is written by the orchestrator/supervisor side only (see
`scripts/run_ledger.py`); builders never write it.

## Ledger records

Each record carries the `REQUIRED_FIELDS` of `scripts/run_ledger.py`:
`run_id`, `ticket_id`, `started_at`, `ended_at`, `model`, `effort`,
`role`, `gate_verdict`, `gate_checks`, `approval`, `claims`,
`proof_artifacts`, `outcome` (`DONE` / `failed` / `bounced`),
`bounce_count`, `defects`, `owner_interventions`, plus the optional
`components_invoked` (defaults to `[]`) and `stack_fingerprint`
(defaults to `None`; a stable string naming the harness/model/toolchain
stack, so metrics can be grouped per stack). `started_at` and
`ended_at` are required fields.

Append with `append_record`, read with `read_records`, both in
`scripts/run_ledger.py`. Invalid records are refused before anything is
written.

## Defect log

Each entry in a record's `defects` list is one defect:

- `class` — what kind of error (e.g. `FALSE_CLAIM`, `OMITTED_RULES`).
- `stage_introduced`, `stage_caught` — where it was born and where it
  was caught.
- `catcher` — who caught it: `gate`, `verifier`, `Muse` or `owner`.
- `repeat_of` — `null`, or the id of the earlier defect it repeats.
- `fence_status` — `fenced`, `provisional` or `unfenced` (see below).
- `cause` — free text: why it happened. `defect_id` is optional.

`seed_defect_log` in `scripts/run_ledger.py` seeds the known defect
classes into a defect log once: the 2026-12-16 baseline
(`FALSE_CLAIM`, `OMITTED_RULES`, `APPROVAL_AMBIGUITY`,
`UNPLUGGED_COMPONENT`, all `fenced`) plus the WP-01 hardening classes
seeded 2026-12-18 (`WRONG_HARNESS`, `PARALLEL_QWEN`, `LANE_MISMATCH`,
`SILENT_EVENT`, `BELOW_BAR_PROGRESS`, `OVER_ESCALATION`,
`RECOVERY_LOST`, all `provisional` — see
`NEW_DEFECT_CLASSES`/`DEFECT_CLASSES` in `scripts/run_ledger.py`).
Baseline incidents from Package B are **not** recorded: no Package B
incident source was available to this unit, and none were invented.
The seed-line format would carry them safely if a source appears.

## Fences

A fence is a mechanical gate check that blocks a defect class before it
can ship. One line per fence:

- `OMITTED_RULES` — `scripts/ticket_lint.py` + `scripts/predispatch.py`:
  a ticket whose Rules block is missing fails the dispatch-field
  checks, so predispatch prints `BLOCK` and the ticket is never
  dispatched.
- `APPROVAL_AMBIGUITY` — `scripts/ticket_lint.py` +
  `scripts/predispatch.py`: an unclear approval (`n/a` counted as
  approval) fails the same checks, so predispatch `BLOCK`s the dispatch
  until approval is explicit.
- `FALSE_CLAIM` — `scripts/return_check.py`: a claim whose artifact is
  not in the proof artifacts rejects the Return at close-out, so a
  claimed-but-missing deliverable never passes as done.
- `UNPLUGGED_COMPONENT` — `scripts/wiring_check.py`: a component that
  is defined but never invoked fails the wiring check, so the run
  cannot close as `DONE` with dead code inside.

The seven WP-01 classes above have no fence yet: they stay
`provisional` until the promotion rule below is met for each.

## Report

### Thread events

Pass one JSON object with `python scripts/supervision_watch.py --classify event.json`
or use `--classify -` to read it from stdin. The optional fields are `status`
(string), `pending_count` (nonnegative integer), and `text` (string). Use the
latest event text. Classification exits 0 and prints one marker, in this order
of precedence.

- `QUESTION` for a positive pending count or a `question` or `pending-question` status.
- `USAGE_HIT` for a `usage_hit` status or text such as `usage limit`,
  `rate_limit_exceeded`, `quota exhausted`, or `too many requests`.
- `BLOCKED` for a blocked status or a `blocked` text marker.
- `ERROR` for an error or failed status, or text beginning with `error` or `failed`.
- `DONE` for a done, completed, or succeeded status.
- `NONE` when no action marker matches.

Malformed input exits 2 with a fixed error on stderr. The command keeps event
text and input paths out of its output.

For ongoing OpenCode polling of a mapped thread, run
`python scripts/supervision_watch.py --thread <thread-id> --session <session-id>`
with `--db <path>` if needed. Supply the same thread ID to every watcher for
that thread. A local process lock held for the polling run refuses a duplicate
with `ERROR WATCH_DUPLICATE` on stderr and exit 2. The OS releases the lock
when the process exits. Thread polling emits the existing OpenCode state markers
without session IDs or titles. After three consecutive failed snapshot reads, the
poller prints `ERROR WATCH_READ_FAILED after 3 consecutive attempts` on stderr
and exits 2. A successful read restarts the failure count.

### Lane readback

Run `python scripts/supervision_watch.py --readback expected.json --thread <thread-id> --t3-evidence observer.json`.
The expected JSON object supplies `provider`, `model`, `harness`, `effort`
(the variant for OpenCode), `permission`, `paid_free` (`paid` or `free`),
and `lane`. The orchestrator supplies the evidence JSON independently of the
builder from its T3 readback. Its `threadId` must match `--thread`. Use the
observed `providerInstanceId`, `model`, `driverKind`, `reasoningEffort`,
and `runtimeMode` when available. Supply `paid_free`, `lane`, and
`session_id` only with independent evidence for those fields.

An explicit `--db <path>` reads OpenCode metadata for the observed
`session_id`. To inspect a known OpenCode session directly, use
`--db <path> --session <id>` with `--readback`. OpenCode provides
`providerID`, `modelID`, and `variant` from the latest assistant message's
structured metadata. Missing field or mapping evidence yields an `UNKNOWN`
warning. A known mismatch takes precedence over an unknown. Skill evidence
is `PRESENT` for a completed DB skill tool part, `ABSENT` when no such part
was found for a verified session, or `UNKNOWN` when no session was read.
Output contains field names and verdicts only.

Use the default warn-only mode for the first real run. After the rollout
check, add `--enforce` to emit `DEFECT LANE_MISMATCH` and exit 1 on a known
mismatch. Match and unknown exit 0 with distinct verdicts. Input or read
errors exit 2. The orchestrator owns the observer input and the ledger
entry that records a defect.

### Aggregation

`scripts/run_report.py` aggregates a ledger into a markdown report:

- `total_runs`, `defects_by_class`, `catcher_split`, `owner_caught`
  (defects with catcher `owner`).
- `repeat_error_rate` — share of defects that repeat an earlier one:
  `repeat_of` set, or the same (`class`, `cause`) seen before (`cause`
  falls back to `stage_introduced` when absent).
- `first_pass_yield` — share of runs that ended `DONE` with
  `bounce_count` 0.
- `claim_proof_mismatch_rate` — share of runs claiming something not
  in `proof_artifacts`.

Run it with `python scripts/run_report.py <ledger.jsonl>`: it prints
`This run` (the last record) and `Previous runs` (the aggregate of all
the rest), rates to 2 decimals. A missing ledger file exits 2.
`defects_by_class` counts only classes present in run records; seed-only
defect lines are skipped, so a class shows in the report only once a run
record carries it in its `defects` list.

## Νέο σφάλμα → fence

1. Record the defect in the ledger: `class` + `cause`, where it was
   introduced and caught, and who caught it. `fence_status` starts
   `unfenced` (or `provisional`, step 3).
2. Build the smallest reproduction fixture that shows the defect —
   a ticket, Return or run record that exhibits it. The fixture must
   fail today: red before the fence exists, or it proves nothing.
3. Put the fence in the gate that owns that stage: predispatch checks
   before dispatch, `scripts/return_check.py` at close-out,
   `scripts/wiring_check.py` at smoke/build time.
4. `fence_status=fenced` only when the reproduction fixture now
   blocks: the case that used to slip through is stopped by the gate,
   and the rest of the suite stays green.

## Promotion rule

A new fence starts `provisional`. It becomes `fenced` only after both:

- ≥1 correct activation — it blocked a real defect (a true positive,
  e.g. the reproduction fixture from step 2 above), and
- ≥3 consecutive runs with no false positive from that fence.

Until both hold it stays `provisional`. A false positive keeps it
`provisional` and resets the ≥3-run count.

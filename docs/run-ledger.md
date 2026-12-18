# Run ledger

One JSONL file, one run per line. The ledger is the Muse Factory's memory of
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
`components_invoked` (defaults to `[]`).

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

## Report

### Thread events

Run `python scripts/supervision_watch.py --classify event.json` (use `-` for stdin).
It prints one marker for `status`, `pending_count`, and `text`. Pending questions take precedence.
Completed events give `DONE` or `ERROR` for failure text. Interruptions, cancellations, timeouts, and stops give `ERROR`.
Other events can give `USAGE_HIT` or `BLOCKED`. Only running or working events can give `NONE` and unrecognized status falls back to `ERROR`.
Malformed input exits 2. Event text and paths are kept private.

Message policy for these markers:

| Marker | Message Muse? | Content |
|---|---|---|
| `NONE` | No — stay silent | none |
| `DONE` | Only then | result |
| `QUESTION` (`PENDING-QUESTION`) | Only then | decision needed |
| `BLOCKED` / `ERROR` | Only then | blocker |
| `USAGE_HIT` | Only then | usage hit |

Message Muse only on the marked rows, in at most three plain lines each; `NONE` is silent.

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

Run `python scripts/supervision_watch.py --readback --ticket ticket.md --thread <thread-id> --t3-evidence observer.json`.
Supply the matching `threadId` and observed `model`, `driverKind` (or `harness`), and `reasoningEffort` (or `variant`).
These must match the ticket's `Model`, `Harness`, and `Effort`. Provide `providerInstanceId` (or `provider`) and `runtimeMode` (or `permission`) as observed fields.
The readback compares harness/model/effort/role/permission when the ticket declares `Lane` and `Permission`: the observed role must match `Lane` and the observed permission must match `Permission`.
The command reports verdicts and field names, plus the observed model's cost class (`-free` or `:free` means free).
With `--enforce`, `MISMATCH` and `UNKNOWN` exit 1. Warn-only mode exits 0 and invalid input exits 2.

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
`defects_by_class` counts classes found in run records.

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

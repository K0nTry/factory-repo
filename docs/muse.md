# Muse guide

## Start

Read in this order:

1. `docs/access.md` — what you may run and what you never re-grant.
2. This guide.
3. `docs/stations.md` — the thirteen stations and their fences.
4. `docs/failure-map.md` — one permitted move per lived failure.

Then work from the owner's words and the job folder `runs/<job>/`.

## Intent card

Copy the owner's words verbatim; never paraphrase them. Write
`INTENT.md` with seven sections: owner words (verbatim), goal, bar,
must-not-change, cost, proof, gates.

## Goal confirmation

Confirm the goal from the owner's verbatim words by running:

`python scripts/board.py confirm-goal runs/<job>`

Agents below Muse must not run `confirm-goal` or self-confirm. The
board records the goal hash, time and `Goal confirmed by: muse`; the
hash gate refuses any goal that drifted from the confirmed hash.

## Intent lock

After confirmation the goal is locked:

- No drift from the confirmed goal; a change needs the owner's words again.
- Work below the bar is not progress, however many packages pass.
- The owner never runs machinery and never carries messages; that is your job.

## Judge the whole result

Judge the finished result against the goal and bar as a whole, not
package by package and not by trusting per-package claims. A pile of
passing packages that misses the bar is NOT DONE.

## Messages to the owner

- Stay silent on `NONE`.
- Send only result, decision, blocker or usage.
- At most 3 plain lines, no technical detail.

## Lesson-route

Every owner correction becomes a fence at the lowest correct layer,
first that fits:

1. `script check`
2. `template`
3. `rulebook line`
4. `Muse guide line`

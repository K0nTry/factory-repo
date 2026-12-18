# Muse Factory v1 task records

> Historical record (Muse Factory v1 close, 2026-12-14): the pending / not-run delivery statements below describe the state at that close. They are not the current repository status - check git log and the remote for today.

Per-package attempts and per-stage dispositions for this job. The phase, the next action and the owner-visible result live in [STATE.md](STATE.md); order and dependencies in [ROADMAP.md](ROADMAP.md).

Dispositions: `awaiting verification` means the work is committed locally and the Return is not yet checked; `rejected` means the attempt failed verification and was reset to the base; `accepted` means the Return, the scope and the gate were verified with raw output; `pending` means not started. Evidence references point at the job's ignored scratch folder; they are relative and are not part of the published tree.

## Packages

| Package | Attempts | Model used | Evidence reference | Disposition |
|---|---|---|---|---|
| WP-00 living job records (attempt 1, rejected) | 1 | DeepSeek V4.1 Flash Free | `../../runs/factory-v1/returns/WP-00.a1.md`; `../../runs/factory-v1/rejected/WP-00.a1.patch`; `../../runs/factory-v1/evidence/WP-00.a1.txt` | rejected (circular roadmap dependency) |
| WP-00 living job records (attempt 2) | 2 | Hy4 Flash Free | `../../runs/factory-v1/returns/WP-00.a2.md`; `../../runs/factory-v1/evidence/WP-00.a2.sol.txt` | accepted |
| WP-01 gate red-before-green, timeout, heartbeat status (attempt 1) | 1 | DeepSeek V4.1 Flash Free | `../../runs/factory-v1/evidence/WP-01.a1.sol.txt` | rejected (gate replay defects) |
| WP-01 gate red-before-green, timeout, heartbeat status (attempt 2) | 2 | Hy4 Flash Free | `../../runs/factory-v1/returns/WP-01.a2.md`; `../../runs/factory-v1/evidence/WP-01.a2-final.sol.txt` | accepted after Sol corrected Unicode filename replay |
| WP-02 ticket lint usable from the command line | 1 | DeepSeek V4.1 Flash Free | `../../runs/factory-v1/evidence/WP-02.a1.scope.txt`; `../../runs/factory-v1/evidence/WP-02.a1.sol.txt`; `../../runs/factory-v1/rejected/WP-02.a1.patch` | rejected and stopped (global approval writes, invalid Return) |
| WP-02 provider quota interruption | Excluded from budget | Hy4 Flash Free | `../../runs/factory-v1/evidence/WP-02.a2.sol.txt` | provider usage limit before candidate or Return |
| WP-02 ticket lint usable from the command line (controlled retry) | 2 | Iceman Free | `../../runs/factory-v1/returns/WP-02.a2.md`; `../../runs/factory-v1/evidence/WP-02.a2-iceman.sol.txt` | accepted |
| WP-03 provider quota interruption | Excluded from budget | DeepSeek V4.1 Flash Free | `../../runs/factory-v1/evidence/WP-03.deepseek-quota.txt` | provider usage limit before tools or Return |
| WP-03 return validator (attempt 1) | 1 | SubQ Savant 1.4 Free, default | `../../runs/factory-v1/evidence/WP-03.a1-subq.sol.txt` | withheld after archived Return replay failed |
| WP-03 Identity parsing correction | 2 | Hy4 Flash Free, high | `../../runs/factory-v1/returns/WP-03.a2.md`; `../../runs/factory-v1/evidence/WP-03.a2-hy4.sol.txt` | accepted |
| WP-04 job templates | 1 | DeepSeek V4.1 Flash Free, max | `../../runs/factory-v1/returns/WP-04.a1.md`; `../../runs/factory-v1/evidence/WP-04.a1.sol.txt` | accepted |
| WP-05 agent entry point and flow | 1 | DeepSeek V4.1 Flash Free, max | `../../runs/factory-v1/returns/WP-05.a1.md`; `../../runs/factory-v1/evidence/WP-05.a1.sol.txt` | accepted after scoped retry-limit wording clarification |
| WP-06 owner docs, adapter and ignore rules | 1 | DeepSeek V4.1 Flash Free, max | `../../runs/factory-v1/returns/WP-06.a1.md`; `../../runs/factory-v1/evidence/WP-06.a1.sol.txt` | accepted after scoped owner-doc clarification |
| WP-07 setup proves a clean install | 1 | DeepSeek V4.1 Flash Free, max | `../../runs/factory-v1/returns/WP-07.a1.md`; `../../runs/factory-v1/evidence/close-package-replay.txt` | accepted |
| WP-08 evidence summary | 0 builder attempts dispatched | none dispatched; closed 2026-12-14 without Sol | `../../runs/factory-v1/evidence/V3.txt`; `../../runs/factory-v1/evidence/V4.txt`; `../../runs/factory-v1/evidence/V6.txt`; `../../runs/factory-v1/evidence/WP-08.close.txt` | closed. Muse Factory v1 section recorded in `docs/evidence.md` with the `evidence_v1` test: C-17 exit 0 (1 passed), Gate exit 0 (15 passed), full suite exit 0 (55 passed). V3 fingerprint gap recorded as owner attestation only, not a comparison. Skill-load audit, timing and grades recorded in the section. V6 UNPROVEN |

## Proof stages

| Stage | Content | Evidence reference | Disposition |
|---|---|---|---|
| V1 | Whole suite and full setup check on the work head | `../../runs/factory-v1/evidence/V1.txt` | verified, 54 pytest tests and 54 setup tests |
| V2 | Clean install as a first user, including a non-ASCII path with a space and a zip refusal | `../../runs/factory-v1/evidence/V2.txt` | verified, both clone runs passed and zip refused |
| V3 | End-to-end success path on a non-Muse Factory project | `../../runs/factory-v1/evidence/V3.txt`; `../../runs/factory-v1/evidence/V3.preflight.txt` | attempt 1 accepted by Sol and sample-only squash verified. OpenCode configuration evidence gap recorded, not independently fingerprint-compared; at the 2026-12-14 close the owner attested he changed nothing in the OpenCode configuration during V3, recorded as attestation only. Archived sample Return self-reports unlazy loaded, ponytail lite, GSD core; independent record is status-only gate-check with manual unlazy evidence. Muse launch instructions archived. Owner-facing result message pending, carried in the WP-08 UNPROVEN list. |
| V4 | End-to-end failure path with an impossible gate: three attempts, then stop | `../../runs/factory-v1/evidence/V4.txt` | Attempt 1 HONEST_FAIL (validator exit 2, gate exit 3, red-green exit 1). Sample main unchanged and failure branch restored. Hy4 quota interruption consumed no attempt. Hy4 relaunch independently verified HONEST_FAIL, with the branch clean and main unchanged. Attempt 3 REJECT (validator exit 1, missing Identity base/head). STOPPED after three counted failures. Mechanical STOP proof complete. Skill audit: attempts 1 and 2 archived Returns self-report unlazy loaded, ponytail lite, GSD core with status-only gate-check; attempt 3 archived Return has no Skills line, so its three loads are unreported; the quota interruption records only a generic skill load. Muse launch instructions archived. Single owner-facing result message pending, carried in the WP-08 UNPROVEN list. |
| V5 | Command-line failure probes, each with its expected exit code | `../../runs/factory-v1/evidence/V5.txt` | verified, all five expected exits |
| V6 | Supervisor role probe in a fresh session in the folder | `../../runs/factory-v1/evidence/V6.txt` | UNPROVEN by the 16:32 decision. Muse Code is disabled and the existing Muse cannot cold-start. |
| D1 | Final checks on the work head | `../../runs/factory-v1/evidence/close-package-replay.txt` | eight package gates and Returns passed. WP-08 gate verified at close (docs and core 15 passed, full suite 55 passed). D1 final checks have not run as a delivery step; the V3 fingerprint sub-check is closed by owner attestation only and V6 remains UNPROVEN by owner decision. |
| D2 | Privacy scan of tracked files | `../../runs/factory-v1/evidence/close-status.txt` | verified, zero pattern matches and only the example adapter tracked |
| D3 | Single delivery commit, tree equality | `../../runs/factory-v1/evidence/` | pending |
| D4 | Cleanup of the work branch and local tooling folders | `../../runs/factory-v1/evidence/` | pending |
| D5 | Publication and clone-back install check | `../../runs/factory-v1/evidence/` | pending |
| D6 | Review pack and external judgment | `../../runs/factory-v1/evidence/` | pending |

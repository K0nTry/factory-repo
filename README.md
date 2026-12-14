# Factory

Muse-agnostic orchestration core for a non-developer owner, a supervisor assistant,
one orchestrator, and free builders. The core is roles, templates, and mechanical
checks. Personal models, accounts, and connections live in `adapter/` and never
in the core.

## Layout
- `core/` roles and rules, same for every user
- `templates/` SPEC, PLAN, ticket, STATE, Return
- `scripts/` ticket lint, Gate runner, heartbeat check
- `adapter/` example personal configuration, copy and fill locally
- `docs/` connection and recovery guides

## Recovery
Clone this repo, copy `adapter/config.example.yaml` to `adapter/config.yaml`,
fill your own models and connections, reconnect your accounts. No secrets are
stored in this repo.
- First time? Follow `docs/install.md` for step-by-step setup in an empty folder.
- Probe and test evidence: `docs/evidence.md`.

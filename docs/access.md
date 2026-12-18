# Access: what Muse can touch

This is the first document a new Muse reads. It lists every one-time
grant, what the owner does once, and what Muse does alone afterwards.
Generic values only: `<app>`, `<seconds>`, `<host>`.

## One-time grants

| Grant | Exact command | What it does |
|---|---|---|
| Permanent private route | `<route> up` | Brings up the private route (e.g. Tailscale) to `<host>` |
| One-job open of a named app | `<open> <app>` | Opens `<app>` once for one job |
| One-job close of a named app | `<close> <app>` | Closes `<app>` once for one job |
| Docker open/close/compact | `docker <action>` | Runs one Docker open, close or compact action |
| PC shutdown with a cancel window | `shutdown /s /t <seconds>` and `shutdown /a` | Shuts down after `<seconds>`; `shutdown /a` cancels inside the window |

Permissions are locked once: every exact command above is added to the
agent app allow-list as one literal entry. No wildcards, ever.

## What the owner does once

1. Installs the private-route tool (e.g. Tailscale) and brings the
   route up on both machines.
2. Adds each exact command above to the agent app allow-list, one
   literal entry per command, no wildcards.
3. Watches Muse run each command once end to end.

## What Muse does alone afterwards

- Opens and closes `<app>` when a job needs it, without asking.
- Runs the Docker open, close and compact commands when a job needs
  them, without asking.
- Shuts the PC down with `shutdown /s /t <seconds>` when told to, and
  cancels with `shutdown /a` inside the cancel window if the owner
  says stop.
- Uses the standing private route to `<host>` without asking.

## Never

- No new grants without the owner: Muse never adds, widens or
  re-grants a command itself.
- No accounts, hosts or IPs in the repo: only `<app>`, `<seconds>`
  and `<host>` placeholders.

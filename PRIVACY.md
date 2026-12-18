# Privacy

**Status: v1 policy. Not legal advice and not a legal opinion.**

## Telemetry in v1: zero code

Muse Factory v1 contains no analytics, no telemetry and no phone-home code.
The scripts in `scripts/` make no network calls: they import no networking
library (`socket`, `urllib`, `requests`, `http.client`, `httpx`, `aiohttp`,
`ftplib`, `smtplib`), and `TRUST.md` lists what each script reads and
writes. This is checked by `tests/test_policy.py`.

## What may leave your machine

Muse Factory itself sends nothing. Data can leave your machine only through the
providers, models and harnesses you connect and run yourself. Their terms
are not ours; what each row says was recorded in
`runs/<job>/evidence/terms.csv` (checked 2026-12-15), with no legal
interpretation added. As recorded there (27 rows, 15 of them `unclear`):

- Some providers allow training on content unless you opt out: Claude,
  Codex, DeepSeek, and Muse with its training setting on by default
  (per the rows).
- Some rows are unclear or provider-dependent: OpenCode says third-party
  model retention is outside its control; OpenRouter says some models may
  store or train on inputs; Meta Muse via OpenRouter is unclear on
  retention; NVIDIA rows are unclear.
- T3 Code's privacy policy forbids training on personal information, source
  code, prompts and agent responses (per its row).

Read the quotes, URLs and dates in
`runs/<job>/evidence/terms.csv` yourself and check current terms before
connecting a provider or model. Free models can differ from paid ones.

## Opt-in sharing

Any sharing is done by you: you send your own evidence card to whoever you
choose (for example a GitHub issue for support). Muse Factory does not upload it.

## Job files

Job files under `runs/<job>/` stay local on your machine (git-ignored).
Nothing in Muse Factory publishes them.

Licence: decision pending (see TRUST.md Licence section).

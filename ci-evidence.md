# CI evidence

## Local record (2026-12-27)

- Harness: `python3 evidence/2026-12-27-orderbook/harness/model.py
  evidence/2026-12-27-orderbook/logs/harness.json` — passed 54/54, exit 0.
  Full digest (SHA-256):
  `15300d276625ca38ba4e07a9beeab2ee1ff7b3118c0c7071907dc85e2a61e3f9`.
  Unedited output: `evidence/2026-12-27-orderbook/logs/harness.log` and
  `logs/harness.json`. Synthetic model; does not execute postfiatd.
- Upstream pin: `scripts/verify-upstream-pin.sh` against the local
  read-only checkout of `postfiatorg/postfiatd`
  `0085a1ff885d6a446369cf73a4430f75af22be55` — all 10 file digests and
  16 anchor lines PASS, exit 0 (`PIN VERIFICATION PASSED`).
- Manifest: `sha256sum -c MANIFEST.sha256` in
  `evidence/2026-12-27-orderbook` — all 7 files OK, exit 0, both in the
  working tree and in a fresh clean clone.
- Tamper: one byte appended to a copy of `REPORT.md`; `sha256sum -c
  MANIFEST.sha256` reported `REPORT.md: FAILED` and exited 1, as required.
- Clean clone: fresh clone reran the harness with exit 0 and output
  byte-identical to the recorded `logs/harness.json` and
  `logs/harness.log` (see `clean-clone-transcript.txt`); a second fresh
  clone after the transcript/manifest commit reproduced the same result
  and passed the manifest check.
- Workflow YAML parses cleanly locally; hosted execution is still pending
  (placeholder below).

## Hosted CI

Placeholder: hosted workflow runs (`.github/workflows/ci.yml`,
`.github/workflows/tamper-abort.yml`) have not been executed yet; no
hosted run URL or status is claimed here. The workflows rerun the harness
with byte-identical output and full-digest assertions, check the manifest,
verify tamper detection, fresh-fetch the pinned upstream commit and verify
its anchors, and rerun from a clean clone.

# postfiatd order book crossing: BookTip, quality and autobridging evidence

Technical record of order-book offer crossing in postfiatd, pinned to
`postfiatorg/postfiatd` commit `0085a1ff885d6a446369cf73a4430f75af22be55`:
the `Book` in/out/domain identity, `Quality` as the out/in ratio stored
inverted, `BookTip` highest-quality-first traversal, `OfferStream`
grooming of missing/expired/unfunded/tiny offers, the
`BookOfferCrossingStep` quality threshold and self-cross deletion rule,
autobridging through an XRP intermediate between two books when neither
side is native, and `CreateOffer::flowCross` remainder/placement outcomes.
Every claim cites the pinned upstream text by file and line; no upstream
code is included in this repository.

## Contents

- `evidence/2026-12-27-orderbook/REPORT.md` — analysis with pinned anchors.
- `evidence/2026-12-27-orderbook/INDEX.md` — one row per harness case.
- `evidence/2026-12-27-orderbook/harness/model.py` — stdlib-Python
  synthetic decision model, 54 cases. It does not execute postfiatd;
  balances, transfer rates, AMM liquidity and pathfinding are inputs.
- `evidence/2026-12-27-orderbook/logs/harness.json`, `logs/harness.log` —
  unedited output of the recorded run, including the full SHA-256 digest.
- `evidence/2026-12-27-orderbook/scripts/verify-upstream-pin.sh` — checks
  a read-only upstream checkout against the pin by file digest and anchor
  line; reads text only, executes no upstream code.
- `evidence/2026-12-27-orderbook/clean-clone-transcript.txt` — clean-clone
  rerun record with byte-identical harness output.
- `evidence/2026-12-27-orderbook/MANIFEST.sha256` — digests of the seven
  evidence files above.
- `ci-evidence.md` — local verification record and hosted CI status.

## How to run

```sh
python3 evidence/2026-12-27-orderbook/harness/model.py /tmp/harness.json
diff evidence/2026-12-27-orderbook/logs/harness.json /tmp/harness.json
cd evidence/2026-12-27-orderbook && sha256sum -c MANIFEST.sha256
evidence/2026-12-27-orderbook/scripts/verify-upstream-pin.sh /path/to/postfiatd-checkout
```

The harness prints one line per case, the pass count, and the full
SHA-256 digest of the canonical case results, and exits non-zero on any
failure.

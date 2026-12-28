# Order book crossing in postfiatd (pinned 0085a1ff885d6a446369cf73a4430f75af22be55)

Scope: `Book`, `Quality`, `BookTip`, `OfferStream`,
`BookOfferCrossingStep`, autobridging, and `CreateOffer::flowCross`.
All anchors are `path:line` in the pinned upstream tree, verified by
`scripts/verify-upstream-pin.sh` (10 file digests, 16 anchor lines).
The harness is a synthetic stdlib model; it does not execute postfiatd.
Result: 54/54 passed. Full SHA-256 digest:
`15300d276625ca38ba4e07a9beeab2ee1ff7b3118c0c7071907dc85e2a61e3f9`

## Book identity

- A book is an in/out pair of issues plus an optional domain:
  `include/xrpl/protocol/Book.h:35` (`class Book final`), fields at
  `Book.h:38-40`; equality compares in, out and domain (`Book.h:80-84`),
  so the same pair in different domains is a different book.
- `reversed(Book const& book)` is declared at `Book.h:75`; crossing reads
  the opposite book (taker pays/gets are reversed, see below).
- The directory base index derives from the book via `getBookBase` at
  `src/libxrpl/protocol/Indexes.cpp:117`, and quality is encoded in the
  directory index (`getQuality`, `Indexes.cpp:151`).

## Quality

- Quality is the logical out/in ratio, stored as its inverse so better
  quality sorts first in ascending index order:
  `include/xrpl/protocol/Quality.h:104-109`. Comparison inverts the stored
  value: `Quality.h:254-257`; higher quality is the better deal for the
  taker (`Quality.h:249-251`).
- Tick size bounds are 3..16 (`Quality.h:116-117`); `round(tickSize)` is
  declared at `Quality.h:174-179`.
- `ceil_in` caps the in amount and clamps out so no value is created
  (`src/libxrpl/protocol/Quality.cpp:74-99`, entry at `Quality.cpp:101`);
  `ceil_out` is the mirror (`Quality.cpp:115-141`, entry at
  `Quality.cpp:143`). Strict variants use strict rounding
  (`Quality.cpp:107-113`, `Quality.cpp:149-155`).
- Two-hop quality composes multiplicatively: `composed_quality` at
  `Quality.cpp:158`, multiplying the two rates with rounding up
  (`Quality.cpp:171`). This is the arithmetic behind an autobridged
  two-book strand quality.

## BookTip traversal

- `BookTip` presents raw offers highest quality to lowest, including
  missing/invalid/unfunded entries: `src/xrpld/app/tx/detail/BookTip.h:31-34`.
- Construction seeds the book base and the end-of-quality bound
  (`BookTip.cpp:24-29`). `step()` first deletes the current entry, then
  scans successors for the next directory page, skipping empty
  directories (`BookTip.cpp:33-79`); quality comes only from the first
  page index (`BookTip.cpp:46-48`, assigned at `BookTip.cpp:61`), and the
  next query starts just before that directory (`BookTip.cpp:64-68`).

## OfferStream grooming

- Offers are presented in decreasing quality and `step()` auto-removes
  missing, unfunded and expired offers:
  `src/xrpld/app/tx/detail/OfferStream.h:102-124`. Invalid-book streams
  return false immediately (`OfferStream.cpp:231-232`); the step counter
  bounds traversal (`OfferStream.cpp:244-246`, `OfferStream.h:39-60`).
- Removal order in `step()` (`OfferStream.cpp:226`): missing entry
  (`:249-254`), expired at or before ledger time (`:256-265`), zero amount
  (`:272-279`), deep-frozen (`:281-292`), no longer in its permissioned
  domain (`:294-304`), unfunded (`:314-344`), then tiny offers whose
  effective quality dropped (`:346-411`). Modifying this order is a
  protocol-breaking change (`OfferStream.cpp:228-229`).
- Found-unfunded (pristine-view funds equal current funds) is permanently
  removed; became-unfunded is only skipped (`OfferStream.cpp:324-340`).
  The same found/became distinction applies to tiny offers
  (`OfferStream.cpp:388-406`). Permanent removal deletes from the cancel
  view for `OfferStream` (`:415-418`) or records into `permToRemove` for
  `FlowOfferStream` (`:422-425`), so grooming survives transaction failure.

## Crossing step: threshold, self-cross, fees

- `BookOfferCrossingStep` (`src/xrpld/app/paths/detail/BookStep.cpp:370`)
  requires a limit quality (`BookStep.cpp:380-402`) and prunes by it only
  on the default path: `checkQualityThreshold` at `BookStep.cpp:464-467`
  returns `!defaultPath || quality >= qualityThreshold`. An autobridged
  (non-default) strand step is therefore not pruned by this threshold.
  The payment variant never prunes and never limits self-cross quality
  (`BookStep.cpp:281-310`).
- Self-cross rule (`limitSelfCrossQuality`, `BookStep.cpp:406-459`): on
  the default path, if the tip offer is the creator's own, at least as
  good as the threshold, and source and destination are both the owner,
  the old offer is permanently deleted and crossing continues, rather
  than crossing it or leaving it blocking the tip. The comment explicitly
  excludes autobridged crossing (`BookStep.cpp:419`, `:438-443`).
- Transfer-fee waiver: crossing does not charge the in-rate when the
  owner is the source (`getOfrInRate`, `BookStep.cpp:491-502`) nor the
  out-rate when the previous step is a book step and the owner is the
  destination (`getOfrOutRate`, `BookStep.cpp:506-518`).

## CreateOffer flowCross and autobridging

- `flowCross` (`src/xrpld/app/tx/detail/CreateOffer.cpp:321`) returns
  `tecUNFUNDED_OFFER` when the taker has no funds (`CreateOffer.cpp:334-342`),
  inflates `sendMax` by the gateway transfer rate when the taker is not
  the issuer (`:347-360`), caps it at the balance (`:373-375`), and sets
  the threshold quality from out over sendMax (`:364`). A passive offer
  increments the threshold so only strictly better offers cross
  (`:367-370`).
- Autobridging: the default path is always used, and when neither side
  is native an additional path with XRP as intermediate between two
  books is built (`CreateOffer.cpp:376-386`). If either side is native
  XRP, no second path is added.
- `tfSell` accepts more than specified, delivering up to the native or
  half-max issued cap (`CreateOffer.cpp:387-407`); partial payment is
  allowed unless `tfFillOrKill` (`:417`). Exceptions become
  `tecINTERNAL` (`:517-522`).
- Remainder preserves quality: sell scales out from remaining in
  (`CreateOffer.cpp:453-500`, rounding down under `fixReducedOffersV1`),
  non-sell scales in from remaining out (`:501-513`); exhausted funds
  clear the remainder so no offer is placed (`:439-447`).
- Placement (`applyGuts`, `CreateOffer.cpp:582`): fully crossed places
  nothing (`:763-766`); fill-or-kill remainder is `tecKILLED` (`:793-800`);
  immediate-or-cancel cancels the remainder, or `tecKILLED` when nothing
  crossed under `featureImmediateOfferKilled` (`:805-815`); reserve and
  directory-full failures surface as `tecINSUF_RESERVE_OFFER` /
  `tecDIR_FULL` (`:826-838`, `:854`).

## Model limits

Abstract integer units and exact rationals replace STAmount mantissa/
exponent rounding, so ceil/round cases check direction and clamping, not
bit-exact ledger amounts. Balances, frozen/domain state, transfer rates,
AMM synthetic offers and strand construction are inputs, not computed.
No upstream code was executed; claims rest on the pinned text anchors.

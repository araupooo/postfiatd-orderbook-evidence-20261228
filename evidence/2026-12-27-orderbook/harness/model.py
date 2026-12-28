#!/usr/bin/env python3
"""Synthetic decision model of postfiatd order-book crossing.

Stdlib only. This does NOT execute postfiatd and includes no upstream code.
It models, with exact rational arithmetic, the branch structure read at the
pinned commit: Quality ordering/composition/ceil limits, BookTip order,
OfferStream grooming, BookOfferCrossingStep threshold and self-cross rules,
autobridging through an XRP intermediate book pair, and CreateOffer
flowCross/placement outcomes. Amounts are abstract integer units; ledger
balances, transfer-rate lookup, AMM liquidity and pathfinding are inputs.
"""
import hashlib, json, math, sys
from fractions import Fraction as F

def q(out, inn):            # Quality(out, in): ratio out/in, higher is better for taker
    return F(out, inn)
def composed(a, b):         # composed_quality: product of the two hop rates
    return a * b
def ceil_in(amount, limit, quality):
    inn, out = amount
    if inn <= limit: return amount
    return (limit, min(out, math.ceil(F(limit) * quality)))
def ceil_out(amount, limit, quality):
    inn, out = amount
    if out <= limit: return amount
    return (min(inn, math.ceil(F(limit) / quality)), limit)
def tick_bounds(t):         # Quality::minTickSize=3, maxTickSize=16
    return 3 <= t <= 16
def book_key(inn, out, domain=None):
    return (inn, out, domain)
def reversed_book(b):
    return (b[1], b[0], b[2])
def booktip_order(offers):  # highest quality first; ties keep directory order
    return [o["id"] for o in sorted(offers, key=lambda o: (-o["quality"], o["seq"]))]
def booktip_step(state):
    # step() deletes the current entry, then advances; empty dirs are skipped
    rest = [x for x in state["dirs"] if x is not None]
    if not rest: return (False, None, [])
    return (True, rest[0], rest[1:])
def groom(o, now):
    """OfferStream::step removal reason, in upstream check order, or 'keep'."""
    if o.get("missing"): return "missing"
    if o.get("expiration") is not None and o["expiration"] <= now: return "expired"
    if o.get("in", 1) == 0 or o.get("out", 1) == 0: return "zero-amount"
    if o.get("deep_frozen"): return "deep-frozen"
    if o.get("domain") and not o.get("in_domain", True): return "out-of-domain"
    if o.get("funds", 1) <= 0:
        return "found-unfunded" if o.get("orig_funds", 0) == o.get("funds", 0) else "became-unfunded"
    if o.get("tiny"):
        return "found-tiny" if o.get("orig_funds") == o.get("funds") else "became-tiny"
    return "keep"
def perm_remove(reason):    # permRmOffer vs transient removal
    return reason in {"missing", "expired", "zero-amount", "deep-frozen",
                      "out-of-domain", "found-unfunded", "found-tiny"}
def step_counter(limit, taken):
    return taken < limit    # StepCounter::step fails once count >= limit
def threshold(out, send_max, passive):
    t = q(out, send_max)
    return ("strictly-better", t) if passive else ("at-least", t)
def crosses(offer_q, thr, passive):
    return offer_q > thr if passive else offer_q >= thr
def check_quality_threshold(default_path, offer_q, thr):
    # BookOfferCrossingStep: !defaultPath || quality >= threshold
    return (not default_path) or offer_q >= thr
def self_cross(default_path, offer_q, thr, src, dst, owner):
    if default_path and offer_q >= thr and src == owner and dst == owner:
        return "delete-old-offer"
    return "no-self-cross-rule"
def payment_self_cross():   # BookPaymentStep never limits self-cross quality
    return "never"
def autobridge(in_native, out_native):
    # extra XRP-intermediate path only when neither side is native
    return (not in_native) and (not out_native)
def send_max(taker_in, balance, gateway_rate=F(1), is_issuer=False):
    s = taker_in
    if gateway_rate != 1 and not is_issuer:
        s = math.ceil(taker_in * gateway_rate)
    return min(s, balance)
def flow_cross(balance, taker, sell=False, fill_or_kill=False, exception=False):
    if exception: return "tecINTERNAL"
    if balance <= 0: return "tecUNFUNDED_OFFER"
    deliver = "max" if sell else taker[1]
    return {"deliver": deliver, "partial": not fill_or_kill,
            "crossing": "sell" if sell else "yes"}
def remainder(taker, crossed_in, crossed_out, sell, funds_left=True, rate=None):
    if not funds_left: return (0, 0)
    rate = rate or F(taker[0], taker[1])   # in per out, preserves quality
    if sell:
        inn = max(0, taker[0] - crossed_in)
        return (inn, math.floor(F(inn) / rate))
    out = max(0, taker[1] - crossed_out)
    return (math.ceil(out * rate), out)
def placement(place, crossed, fill_or_kill=False, ioc=False, expired=False,
              reserve_ok=True, dir_full=False, immediate_killed=True):
    if expired: return "tecEXPIRED-or-tesSUCCESS"
    if place[0] == 0 or place[1] == 0: return "fully-crossed-no-place"
    if fill_or_kill: return "tecKILLED"
    if ioc:
        return "tecKILLED" if (not crossed and immediate_killed) else "cancel-remainder"
    if not reserve_ok:
        return "tecINSUF_RESERVE_OFFER" if not crossed else "place-despite-reserve"
    if dir_full: return "tecDIR_FULL"
    return "place-remainder" if crossed else "place-offer"
def waive_in_rate(owner, src):   # crossing: alice paying alice pays no transfer fee
    return owner == src
def waive_out_rate(prev_is_book, owner, dst):
    return bool(prev_is_book and owner == dst)

O = lambda i, qq, s: {"id": i, "quality": qq, "seq": s}
CASES = [
 # Quality: ratio, ordering, inverse storage, composition, ceil, tick
 ("q01-higher-out-per-in-better", q(3,2) > q(4,3), True),
 ("q02-equal-quality", q(2,2) == q(5,5), True),
 ("q03-worse-quality-lower", q(1,2) < q(1,1), True),
 ("q05-composed-product", str(composed(q(3,2), q(5,4))), "15/8"),
 ("q07-ceil-in-caps-in", ceil_in((100,50), 40, q(1,2)), (40,20)),
 ("q09-ceil-out-caps-out", ceil_out((100,50), 20, q(1,2)), (40,20)),
 ("q11-ceil-in-clamps-out-no-creation", ceil_in((100,30), 90, q(1,1)), (90,30)),
 ("q12-ceil-out-clamps-in-no-creation", ceil_out((30,100), 90, q(1,1)), (30,90)),
 ("q13-tick-min-3", tick_bounds(3), True),
 # Book identity and BookTip traversal
 ("b01-book-in-out-domain", book_key("USD/gw","XRP","d1"), ("USD/gw","XRP","d1")),
 ("b02-reversed-swaps-in-out", reversed_book(("A","B","d1")), ("B","A","d1")),
 ("b04-booktip-highest-quality-first",
  booktip_order([O("lo",q(1,2),0),O("hi",q(2,1),1),O("mid",q(1,1),2)]), ["hi","mid","lo"]),
 ("b06-booktip-step-advances", booktip_step({"dirs":["x","y"]}), (True,"x",["y"])),
 ("b07-booktip-empty-dir-skipped", booktip_step({"dirs":[None,"y"]}), (True,"y",[])),
 ("b08-booktip-exhausted", booktip_step({"dirs":[None]}), (False,None,[])),
 # OfferStream grooming, in check order
 ("s01-missing-removed", groom({"missing":True},100), "missing"),
 ("s02-expired-at-boundary", groom({"expiration":100},100), "expired"),
 ("s04-zero-amount-removed", groom({"in":0,"out":5},100), "zero-amount"),
 ("s05-deep-frozen-removed", groom({"deep_frozen":True},100), "deep-frozen"),
 ("s06-out-of-domain-removed", groom({"domain":"d","in_domain":False},100), "out-of-domain"),
 ("s07-found-unfunded-perm", (groom({"funds":0,"orig_funds":0},100),
                               perm_remove("found-unfunded")), ("found-unfunded",True)),
 ("s08-became-unfunded-transient", (groom({"funds":0,"orig_funds":9},100),
                                    perm_remove("became-unfunded")), ("became-unfunded",False)),
 ("s09-found-tiny-perm", groom({"funds":1,"orig_funds":1,"tiny":True},100), "found-tiny"),
 ("s10-became-tiny-transient", groom({"funds":1,"orig_funds":9,"tiny":True},100), "became-tiny"),
 ("s11-funded-valid-kept", groom({"funds":5,"in":5,"out":5},100), "keep"),
 ("s13-step-counter-limit", (step_counter(3,2), step_counter(3,3)), (True,False)),
 # Threshold, passive, self-cross, transfer-fee waiver
 ("c02-nonpassive-equal-crosses", crosses(q(1,2), q(1,2), False), True),
 ("c03-passive-equal-does-not-cross", crosses(q(1,2), q(1,2), True), False),
 ("c04-passive-better-crosses", crosses(q(3,4), q(1,2), True), True),
 ("c05-worse-never-crosses", crosses(q(1,4), q(1,2), False), False),
 ("c06-autobridge-step-no-threshold-prune", check_quality_threshold(False,q(1,4),q(1,2)), True),
 ("c07-default-step-threshold-prunes", check_quality_threshold(True,q(1,4),q(1,2)), False),
 ("c08-self-cross-default-deletes-old",
  self_cross(True,q(1,1),q(1,2),"alice","alice","alice"), "delete-old-offer"),
 ("c09-self-cross-autobridge-not-deleted",
  self_cross(False,q(1,1),q(1,2),"alice","alice","alice"), "no-self-cross-rule"),
 ("c10-other-owner-not-self-cross",
  self_cross(True,q(1,1),q(1,2),"alice","alice","bob"), "no-self-cross-rule"),
 ("c12-waive-in-alice-pays-alice", waive_in_rate("alice","alice"), True),
 ("c13-waive-out-book-to-owner", (waive_out_rate(True,"alice","alice"),
                                  waive_out_rate(False,"alice","alice")), (True,False)),
 # Autobridging and CreateOffer flowCross / placement
 ("a01-autobridge-both-issued", autobridge(False,False), True),
 ("a02-no-autobridge-in-native", autobridge(True,False), False),
 ("a04-autobridge-quality-composes",
  composed(q(2,1),q(3,4)) > q(1,1), True),
 ("a05-sendmax-gateway-rate", send_max(100,1000,F(11,10)), 110),
 ("a06-sendmax-capped-by-balance", send_max(100,105,F(11,10)), 105),
 ("a08-flowcross-unfunded", flow_cross(0,(100,50)), "tecUNFUNDED_OFFER"),
 ("a09-flowcross-sell-deliver-max",
  flow_cross(100,(100,50),sell=True)["deliver"], "max"),
 ("a10-fillorkill-no-partial",
  flow_cross(100,(100,50),fill_or_kill=True)["partial"], False),
 ("a11-remainder-nonsell-preserves-quality", remainder((100,50),30,15,False), (70,35)),
 ("a12-remainder-sell-preserves-quality", remainder((100,50),30,15,True), (70,35)),
 ("a13-remainder-funds-exhausted-clears",
  remainder((100,50),100,50,False,funds_left=False), (0,0)),
 ("a15-fully-crossed-no-place", placement((0,0),True), "fully-crossed-no-place"),
 ("a16-fillorkill-remainder-killed", placement((10,5),True,fill_or_kill=True), "tecKILLED"),
 ("a17-ioc-remainder-cancelled", placement((10,5),True,ioc=True), "cancel-remainder"),
 ("a18-ioc-uncrossed-killed", placement((10,5),False,ioc=True), "tecKILLED"),
 ("a19-place-remainder-after-partial", placement((10,5),True), "place-remainder"),
 ("a21-reserve-uncrossed", placement((10,5),False,reserve_ok=False), "tecINSUF_RESERVE_OFFER"),
]

def main():
    results, passed = [], 0
    for cid, got, exp in CASES:
        ok = got == exp
        passed += ok
        results.append({"id": cid, "got": str(got), "expected": str(exp), "pass": ok})
        print(f"{'PASS' if ok else 'FAIL'} {cid} got={got} expected={exp}")
    canon = json.dumps(results, sort_keys=True, separators=(",", ":")).encode()
    digest = hashlib.sha256(canon).hexdigest()
    print(f"passed {passed}/{len(CASES)}")
    print(f"sha256 {digest}")
    print("synthetic model; does not execute postfiatd")
    if len(sys.argv) > 1:
        doc = {"synthetic": True, "executes_postfiatd": False,
               "passed": passed, "total": len(CASES), "sha256": digest,
               "results": results}
        with open(sys.argv[1], "w") as fh:
            json.dump(doc, fh, indent=2, sort_keys=True); fh.write("\n")
    return 0 if passed == len(CASES) else 1

if __name__ == "__main__":
    sys.exit(main())

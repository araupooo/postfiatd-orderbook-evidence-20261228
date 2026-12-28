# Harness index

Synthetic model; does not execute postfiatd. Passed 54/54.
Full SHA-256 digest: `15300d276625ca38ba4e07a9beeab2ee1ff7b3118c0c7071907dc85e2a61e3f9`

| case | got | expected | result |
|---|---|---|---|
| q01-higher-out-per-in-better | True | True | PASS |
| q02-equal-quality | True | True | PASS |
| q03-worse-quality-lower | True | True | PASS |
| q05-composed-product | 15/8 | 15/8 | PASS |
| q07-ceil-in-caps-in | (40, 20) | (40, 20) | PASS |
| q09-ceil-out-caps-out | (40, 20) | (40, 20) | PASS |
| q11-ceil-in-clamps-out-no-creation | (90, 30) | (90, 30) | PASS |
| q12-ceil-out-clamps-in-no-creation | (30, 90) | (30, 90) | PASS |
| q13-tick-min-3 | True | True | PASS |
| b01-book-in-out-domain | ('USD/gw', 'XRP', 'd1') | ('USD/gw', 'XRP', 'd1') | PASS |
| b02-reversed-swaps-in-out | ('B', 'A', 'd1') | ('B', 'A', 'd1') | PASS |
| b04-booktip-highest-quality-first | ['hi', 'mid', 'lo'] | ['hi', 'mid', 'lo'] | PASS |
| b06-booktip-step-advances | (True, 'x', ['y']) | (True, 'x', ['y']) | PASS |
| b07-booktip-empty-dir-skipped | (True, 'y', []) | (True, 'y', []) | PASS |
| b08-booktip-exhausted | (False, None, []) | (False, None, []) | PASS |
| s01-missing-removed | missing | missing | PASS |
| s02-expired-at-boundary | expired | expired | PASS |
| s04-zero-amount-removed | zero-amount | zero-amount | PASS |
| s05-deep-frozen-removed | deep-frozen | deep-frozen | PASS |
| s06-out-of-domain-removed | out-of-domain | out-of-domain | PASS |
| s07-found-unfunded-perm | ('found-unfunded', True) | ('found-unfunded', True) | PASS |
| s08-became-unfunded-transient | ('became-unfunded', False) | ('became-unfunded', False) | PASS |
| s09-found-tiny-perm | found-tiny | found-tiny | PASS |
| s10-became-tiny-transient | became-tiny | became-tiny | PASS |
| s11-funded-valid-kept | keep | keep | PASS |
| s13-step-counter-limit | (True, False) | (True, False) | PASS |
| c02-nonpassive-equal-crosses | True | True | PASS |
| c03-passive-equal-does-not-cross | False | False | PASS |
| c04-passive-better-crosses | True | True | PASS |
| c05-worse-never-crosses | False | False | PASS |
| c06-autobridge-step-no-threshold-prune | True | True | PASS |
| c07-default-step-threshold-prunes | False | False | PASS |
| c08-self-cross-default-deletes-old | delete-old-offer | delete-old-offer | PASS |
| c09-self-cross-autobridge-not-deleted | no-self-cross-rule | no-self-cross-rule | PASS |
| c10-other-owner-not-self-cross | no-self-cross-rule | no-self-cross-rule | PASS |
| c12-waive-in-alice-pays-alice | True | True | PASS |
| c13-waive-out-book-to-owner | (True, False) | (True, False) | PASS |
| a01-autobridge-both-issued | True | True | PASS |
| a02-no-autobridge-in-native | False | False | PASS |
| a04-autobridge-quality-composes | True | True | PASS |
| a05-sendmax-gateway-rate | 110 | 110 | PASS |
| a06-sendmax-capped-by-balance | 105 | 105 | PASS |
| a08-flowcross-unfunded | tecUNFUNDED_OFFER | tecUNFUNDED_OFFER | PASS |
| a09-flowcross-sell-deliver-max | max | max | PASS |
| a10-fillorkill-no-partial | False | False | PASS |
| a11-remainder-nonsell-preserves-quality | (70, 35) | (70, 35) | PASS |
| a12-remainder-sell-preserves-quality | (70, 35) | (70, 35) | PASS |
| a13-remainder-funds-exhausted-clears | (0, 0) | (0, 0) | PASS |
| a15-fully-crossed-no-place | fully-crossed-no-place | fully-crossed-no-place | PASS |
| a16-fillorkill-remainder-killed | tecKILLED | tecKILLED | PASS |
| a17-ioc-remainder-cancelled | cancel-remainder | cancel-remainder | PASS |
| a18-ioc-uncrossed-killed | tecKILLED | tecKILLED | PASS |
| a19-place-remainder-after-partial | place-remainder | place-remainder | PASS |
| a21-reserve-uncrossed | tecINSUF_RESERVE_OFFER | tecINSUF_RESERVE_OFFER | PASS |

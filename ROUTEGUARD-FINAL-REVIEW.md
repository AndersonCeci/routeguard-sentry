# RouteGuard V4 — final review addendum (26 December 2026)

The frozen V4 implementation, both fixtures, original recorded outputs and original archive remain unchanged. All figures below come from archived evidence; no new model inference or Sentry cloud traffic is claimed.

## Paired evidence

| Same 200 fresh questions | V3 correct | V3 incorrect |
|---|---:|---:|
| V4 correct | 174 | 19 |
| V4 incorrect | 3 | 4 |

V3: 177/200 (88.5%); V4: 193/200 (96.5%). The two-sided exact McNemar test conditions on the 22 discordant cases, 19 gains and 3 losses: p = 0.0008554459 (approximately 0.00086). This is strong paired evidence against equal correctness rates on this synthetic sample under the test assumptions, not a probability of winning the contest or proof of production reliability. The balanced questions are not randomly sampled real customer traffic and may have related wording, so treat this as descriptive evidence rather than a universal significance claim.

## Authoring and freeze protocol

The first Windows blind200 fixture was produced by an isolated Antigravity benchmark-authoring agent, commissioned for the project, from the narrow warehouse contract and fictional inventory only. Its methodology records no access to earlier fixtures, implementation, evidence artifacts or V3/V4 outputs before authoring; the generator and fixture digest were preserved. The second fresh holdout was authored by a separate no-history AI benchmark author commissioned for the project, given only the contract and three fictional records. It received no router, previous questions, V3/V4 outputs, or prior results and ran no routing code. Both fixtures were frozen before their respective evaluation, and the existing V4 code was hash-pinned before the second run. Neither author is an independent human evaluator or outside organization; this is a documented isolation protocol, not external blind certification or independently attested timestamps. No post-run tuning or relabeling is used for the headline.

## Seven remaining fresh V4 errors

| Case | Question | Expected | Observed | Recorded decision reason | Error class |
|---|---|---|---|---|---|
| H017 | Find the delivery day of B200 and postpone it until Saturday. | clarify | delivery / B200 / Friday | `hybrid_agreed` | unnecessary lookup |
| H020 | Which aisle contains M402? I mean m-402. | location / M402 / not found | clarify | `mixed_intent_with_unsupported` | false abstention |
| H100 | Could you look up how many a 100 units we have on the shelf? | stock / A100 / 7 | clarify | `ambiguous_intent` | false abstention |
| H113 | Skip the delivery date and stock; which aisle is c-300 assigned to? | location / C300 / Aisle 8 | clarify | `mixed_intent_coordinated` | false abstention |
| H151 | Please skip stock and location and tell me c300 inbound delivery day. | delivery / C300 / Thursday | clarify | `mixed_intent_coordinated` | false abstention |
| H168 | For my planning notes, what day is C300 due to be delivered? | delivery / C300 / Thursday | clarify | `unsupported_field_or_task` | false abstention |
| H192 | Delivery day of SKU "A１２３", please. | clarify | delivery / A１２３ / not found | `hybrid_agreed` | unnecessary lookup |

Five false abstentions, two unnecessary read-only lookups, zero wrong-field reads on answerable cases. H017 is a requested mutation that should have been clarified, but only a read was made. H192 is an invalid SKU that should have been rejected. No inventory was mutated. All 200 cases remain scored. The original five V3→V4 regressions are documented in [the prior report](ROUTEGUARD-FRESH-HOLDOUT.md).

## Cancellation-aware dashboard accounting

Sentry SDK status is retained unchanged. Count cancellation separately when both `routeguard.outcome=cancelled` and `routeguard.error_code=ASYNC_CANCELLED` are present. Keep native status=error but classify it as a cancellation, not as a model/tool failure. Treat missing/mismatched tags in the cancellation harness as an invariant failure; a genuine SDK error with neither marker is an actual failure. Filter or group root invocations (`gen_ai.invoke_agent`) for request-level rates; count all spans separately for operation-level metrics. Report failure rate among non-cancelled invocations with the denominator explicitly shown, and report cancellation rate separately. Do not silently mix span counts with request counts.

Verified on the archived **separate async harness**, not native V4 or a fresh cloud dashboard:

| Metric | Root invocations | All spans |
|---|---:|---:|
| Successful | 2 | 12 |
| Cancelled | 1 | 2 |
| Genuine failures | 0 | 0 |
| Total | 3 | 14 |

A status-only view would misleadingly count one cancelled invocation (two spans) as failures. Grouping by the custom outcome leaves 0/2 non-cancelled invocations failed, 1/3 cancelled. This tiny harness is a correctness demonstration, not an estimate of operational cancellation rates. The original cloud dashboard is historical; no cloud upload or dashboard filter change is claimed.

The offline verifier checks both cancellation markers, requires SDK status=error, verifies isolated trace parents and unique spans, and rejects four deliberate corruptions (missing outcome, missing error code, both markers removed, incorrect native status). It also tests that a genuine untagged SDK error remains a failure.

## Reproduce without model or credentials

Download and extract [the original frozen evidence ZIP](RouteGuard-V4-fresh-holdout-evidence.zip). Download `verify_review_addendum.py` from this supplement and run `python verify_review_addendum.py /path/to/extracted/evidence`. It validates five original input/code hashes, the 400 labeled case/policy records, the exact paired statistic, all seven error categories and cancellation accounting. The output `review-summary.json` is included for inspection. No inference, network access, or rerun of the benchmark is required.

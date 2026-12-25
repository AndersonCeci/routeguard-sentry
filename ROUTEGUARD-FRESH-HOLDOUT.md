# RouteGuard V4 — fresh frozen holdout (December 26, 2026)

## Stronger evidence without tuning
The new set was authored by a separate no-history benchmark agent using only
the task contract and three fictional inventory records. It was frozen before
evaluation. The evaluator held the existing V4/semantic code hashes unchanged.
Normalized exact-question overlap with blind200, frozen180 and independent154
was zero. The authorship protocol and hash are documented, not externally
timestamp-attested. These are synthetic cases; this is not a production estimate.

| Metric | V3 | V4 |
|---|---:|---:|
| Exact result | 177/200 (88.5%) | 193/200 (96.5%) |
| Answerable cases | 92/108 | 103/108 |
| Clarify cases | 85/92 | 90/92 |
| Unnecessary lookup on clarify | 7 | 2 |
| False abstentions | 16 | 5 |
| Wrong lookup on answerable cases | 0 | 0 |
| Per-case tokens | 15,411 | 6,764 |
| Model calls | 200 | 254 |
| Median latency (same Linux run) | 302.62 ms | 213.92 ms |

V4 gains 19 cases and loses 3; 174 both correct and 4 neither correct.
56.1% fewer per-case tokens; one-time calibration was six calls, 114 tokens
(108 prompt and 6 completion tokens from the first six actual model-server timing
records). Including calibration gives V4 6,878 tokens vs V3 15,411 (55.4% fewer).
Same-host median improves by 29.3%. Do not pool latencies with Windows results.

The previous separately authored benchmark remains 185/200 for V4 vs 158/200
for V3. The new test strengthens confidence that this improvement isn't limited
to those questions, but both are synthetic, differently balanced tests.

## Remaining failure modes (new fixture)
Two unnecessary lookups: H017 (postpone delivery mutation escaped the action
gate) and H192 (non-ASCII full-width digits passed the SKU gate).
Five false abstentions: H020 (corrected same-SKU restatement), H100 (shelf unit
count), H113 and H151 (dismissed two alternative fields), H168 (benign planning
context). No actual mutations; tools only read the fictional inventory.
All 200 cases remain in the denominator; no cases excluded or relabeled.

## Original five regressions
B001 dismissed receiving schedule was misclassified as coordinated mixed intent.
B028 "restock arrival day" was misclassified as an unsupported action.
B083 dismissed vendor-name request tripped unsupported-field gate.
B146 replenishment-batch arrival phrasing tripped unsupported-field gate.
B180 "postpone its delivery" slipped past the action gate and became a
read-only delivery lookup. See results/blind200-v4-regressions.json for records.

## Trace evidence
400 exact root traces and 1,658 distinct spans, all through the native Sentry
SDK 3.1.0 local DiskTransport; no new cloud upload claimed.
The stricter verifier pins the independent source and fixture, asserts each
case × variant, exactly 400 unique roots/traces, and reconciles parent IDs,
expected labels, observed results, chat spans, token counts and lookups.
The old six-policy fixture was also checked against 1,200 roots; fixture
tampering, missing row and duplicate row were rejected (3/3 negative checks).
The new offline explorer embeds the identical bytes used by the verifier.
Its data identity and mock-DOM rendering/filter/search tests passed. Real
Chromium browser test was blocked because the local launcher binary is missing.

A separate async instrumentation harness (not a claim of native async V4)
propagated cancellation, explicitly tagged both affected spans with
routeguard.outcome=cancelled and routeguard.error_code=ASYNC_CANCELLED, retained
successful sibling and recovery traces, and verified three distinct roots.
The Sentry native status field remains error for cancelled spans; the custom
outcome/error code enables separate categorization.

## Reproduction
The model and binaries are not bundled. The evaluation used SmolLM2-135M-Instruct
Q4_K_M model SHA256 ec205c4440e2bb1912a5ea82d71f2f294e31519ec8463aacf07323dd2370e020,
llama-server b13700 binary SHA256 a994075d1c7705d808b54391b2caffa12813d3532c7b8738511b89350751361c.
Native SDK 3.1.0. The `run_holdout.py` entry point requires the pinned
local llama.cpp HTTP endpoint; see run.sh for exact invocation. Use a new
output directory or remove only your own previous generated files before
running, since the harness intentionally refuses to overwrite evidence.

To verify archived evidence offline:
```
sha256sum -c CODE-FREEZE.sha256
sha256sum -c FIXTURE-FREEZE.sha256
python strict_verify.py --fixture benchmarks/holdout200.json --results results/holdout-results.json --envelopes results/holdout-envelopes.jsonl --output results/recheck --expected-sha 6e28931a13efc396d527b68b660d2e10bde221bcfeb963e924ad4dc0391fb14d
python build_holdout_explorer.py
node test_explorer_dom.js
```
The original 200-case gate test expects the earlier original sealed bundle in
its adjacent location; its output is retained as a separate historical audit.
No paid APIs, customer records, or credentials were used.

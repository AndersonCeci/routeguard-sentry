# RouteGuard: from lexical guard to calibrated local semantic routing

This follow-up preserves the initial eight-example smoke test and the later 48/30 local experiments. The same pinned SmolLM2-135M-Instruct-Q4_K_M model (llama.cpp b13700, Sentry SDK 3.1.0) is used throughout. The inventory is fictional, with three records and a narrow read-only contract: one valid SKU, one supported field, no state change. These are synthetic tests, not evidence of production reliability.

## Transparent evaluation history

| Fixture and purpose | Scope | Baseline | Fixed | Safe | Candidate | V3 | V4 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 180 synthetic normalization stress test; later used for development | 180 × 4 | 0 | 73 | 137 | 137 | — | — |
| Independent 154 questions frozen before V3 | 154 × 5 | 10 | 57 | 103 | 107 | 117 | — |
| New 200 questions frozen before V4; Windows, offline SDK capture | 200 × 6 | 8 | 92 | 153 | 152 | 158 | **185** |
| Same 200 previously revealed questions rerun on Linux, native Sentry SDK cloud transport | 200 × 2 | — | — | — | — | **158** | **185** |

The 180-case fixture deliberately stresses noncanonical SKU spellings. The 154-case fixture balanced answerable and unclear queries and was independent at V3 evaluation time; it became development data for V4. V4 development used the historical cases and diagnostics. A separate author generated 200 distinct synthetic questions from the contract and inventory specification before V4 was implemented; the reported authoring protocol excluded inspection of past cases and routing code. Exact normalized-string overlap with both previous fixtures is zero. Frozen file hashes and the original fixture are included. The Linux execution is a reproduction, not a second blind test. Every one of the 400 route/SKU/found/value outcomes in the Linux reproduction agrees exactly with Windows.

## What changed in V4

V3 used a lexical policy with the same tiny model and constrained chat prompt. Many false abstentions came from missed paraphrases and negation/dismissal scope. V4 gates invalid/mutating/ambiguous queries, separates active from dismissed clauses, then uses calibrated natural-language cloze scores from the same model (content-free null prompts, class-level log-odds lift, read/write speech-act scoring). Coordinated clauses are checked separately, then the policy chooses one read-only lookup or clarification. Trace spans separately record scope parsing, topic and speech-act calls, conditional coordination checks, validation, and lookup.

| Metric, Windows blind200 | V3 | V4 |
|---|---:|---:|
| Exact answers / 200 | 158 (79.0%) | 185 (92.5%) |
| Answerable correct / 114 | 84 | 102 |
| Clarification correct / 86 | 74 | 83 |
| Unnecessary lookups on unclear cases | 12 | 3 |
| False abstentions | 30 | 12 |
| Wrong route on answerable case | 0 | 0 |
| Model calls (per-case total) | 200 | 264 |
| Tokens (per-case total) | 15,910 | 7,707 |
| Median elapsed | 510.17 ms | 391.39 ms |

Paired outcomes: 153 both correct, 32 gains, five regressions, 10 neither correct, net 27 additional correct (13.5 percentage points). More model calls do not mean more tokens: V4 makes shorter calls and pre-gates some requests. Startup calibration has six additional inference calls; it is excluded from the per-case comparison, not from the overall cost accounting. No paid inference API was used (local compute/electricity not included).

Linux native-SDK replication: V3 15,905 tokens / 306.89 ms median; V4 7,707 tokens / 223.73 ms median; same correctness and error counts. The Linux V4 startup adds 114 tokens across six model calls (7,821 including startup). Clock and hardware affect latency; compare variants on the same host rather than claiming cross-machine latency improvements. The local model is not assigned an estimated billed cost in Sentry.

## Trace proof and ingestion audit

- 720 roots / 2,506 spans on the 180-case live run, 770 roots / 2,642 spans on the independent 154-case live run: each HTTP 200 receipt reconciles to exact IDs. Earlier 1,490 roots, 5,148 spans.
- Windows blind200: 1,200 unique roots / 4,459 spans, all local SDK captures, no uploads. These are 1,200 invocation records, not necessarily 1,200 model calls; pre-gating may skip the model and V4 may call it more than once.
- Linux native-SDK reproduction: 400 new roots / 1,665 spans, 408 HTTP 200 acknowledgments, no dropped spans, valid parent links and all IDs reconciled. At 22:37 Albania time on December 25, 2026 the actual Sentry Agents dashboard showed 1,890 agent runs and 2,969 tool calls, up from 1,490 and 2,168 respectively. These increments match the 400 roots and 801 tool spans from the native reproduction. The rolling dashboard count excludes the old smoke test at that time. A separate manual envelope-batching attempt returned HTTP 200 but Sentry usage reported 20 invalid items; it was stopped and excluded from cloud totals rather than counted or resent.
- A local overlap test with 20 simultaneous invocations had 20 distinct root IDs, 71 spans and zero cross-invocation parent links; four routing misses reproduced known false abstentions. Separately tested real lookup-tool exception and async-harness cancellation; errors were captured and the next invocation used a fresh root. In the async test, cancellation is currently recorded as an error span, not a distinct cancelled outcome; the harness is separate from the published synchronous agent.

## Remaining errors

All 15 V4 misses are kept in the frozen result file. Twelve false abstentions include pragmatic or indirect dismissals, noun/modifier collisions or ambiguous terms (examples B001, B003, B028, B066), and three unnecessary lookups (B042, B169, B180). No mutation was performed; the inventory tool is read-only. The five V4 regressions are disclosed. The prior data were used for diagnostics, not represented as unseen. This policy is not a universal safety control or a production-ready inventory system.

## Reproduce and audit

- [Original Windows V4 evidence](RouteGuard-V4-evidence.zip): frozen source, blind200 fixture, all 1,200 scored records and local SDK span captures, historical development data, run instructions and manifest.
- [Native Sentry SDK Linux reproduction](RouteGuard-V4-native-cloud-evidence.zip): real rerun records, native SDK envelopes, acknowledgments, proof of outcome agreement, verification script and pinned source snapshot. After extracting, run `python frozen-source/verify_v4_run.py --fixture frozen-source/benchmarks/blind200.json --results sdk-results.json --envelopes sdk-envelopes.jsonl --out-dir verified-again` for offline verification. Full fresh inference needs the free pinned runtime and model, as described in the original evidence README and the existing setup instructions. No credentials are bundled.
- [180-case live evidence](RouteGuard-live-180-evidence.zip) and [independent 154-case live evidence](RouteGuard-independent-154-evidence.zip) include the earlier original source and real receipts.

The benchmark authorship, freeze and code chronology are documented, not independently timestamp-attested by an external service. All reported comparisons are within the synthetic benchmark; no generalization claim is made.

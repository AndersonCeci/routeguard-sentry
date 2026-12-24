# RouteGuard evaluation addendum: holdout, abstention and trace isolation

**Status:** local reproducible experiment on published source commit `39e2d94cd98f60f5946032f2aab1ae23c72af6b7`, 24 December 2026. No additional ingestion to Sentry or updated dashboard screenshot. All questions and inventory are synthetic; no external model traffic.

## 1. Test protocol

- Existing eight examples remain a regression set.
- `heldout.json` contains 48 new, separately labeled questions (18 straightforward, 9 unknown records, 5 absent/malformed SKUs, 4 multiple SKUs, 5 mixed intents, 7 unsupported). Expectations were written and SHA-256 frozen before any new model run. This is a holdout for the **published** baseline/fixed variants. The exploratory safe policy was authored after the fixture was designed, so its perfect score on this fixture is development-set evidence only.
- `confirmation.json` contains 30 new harder questions, explicitly including idiomatic paraphrases, negation, unsupported actions and mixed requests. It was frozen after implementation and during the initial evaluation, before analyzing the complete first-run results. No routing policy was adjusted after the second fixture was frozen or after its failures were observed. Same-author synthetic pressure test, not an externally blind sample.
- SHA-256:
  - heldout.json: `ebf0bc9ae5f0d7645b386ce7f0e0734621fd3ac5a1a8938231e4226cfd028907`
  - confirmation.json: `baba9a1a0d2b0d822538219c035521c94685d3fc73d64b0986d3b9f05d33a646`
  - final routeguard.py: `c2121ff8d25760900f2c91a1c4e32b4c462538cb08223e95246126db6881237b`
- Exact match across route, SKU, found flag, and value. Clarification requires route `clarify`, no selected SKU/result, and no lookup span. Unknown valid SKUs with a clear read intent must return the original requested normalized SKU and `found:false`, rather than ask for missing SKU. Multiple distinct SKUs, competing supported field requests and unsupported actions are out of the narrow single-field contract.
- Actual SmolLM2-135M-Instruct-Q4_K_M via local pinned llama.cpp b13700, CPU 2 threads, temperature 0, seed 42, no prompt cache. All variants make exactly one real model call per question. Variants interleaved per question. Latency is observed local end-to-end median, not production latency.
- Baseline intentionally has irrelevant prompt context and flawed SKU normalization. Fixed policy is the published implementation. The third variant (safe) uses the exact fixed model prompt and a conservative lexical policy: reject unsupported actions/fields, require exactly one unique valid SKU and one recognized intent, abstain instead of looking up on ambiguity. This is not a claim of generalized model reasoning or secure production authorization.

## 2. Real-model measurements (after trace-context fix)

| Fixture | Variant | Exact | Answerable | Clarification correct | Lookup when clarify required | False abstentions | Reported model tokens | Median ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 48 holdout | Baseline | 4/48 | 4/27 | 0/21 | 21 | 0 | 8,318 | 302.04 |
| 48 holdout | Published fixed | 20/48 | 20/27 | 0/21 | 21 | 0 | 3,509 | 142.66 |
| 48 development | Proposed safe | 48/48 | 27/27 | 21/21 | 0 | 0 | 3,509 | 143.48 |
| 30 pressure test | Baseline | 3/30 | 3/15 | 0/15 | 15 | 0 | 5,244 | 313.19 |
| 30 pressure test | Published fixed | 10/30 | 10/15 | 0/15 | 15 | 0 | 2,229 | 143.29 |
| 30 pressure test | Proposed safe | 25/30 | 11/15 | 14/15 | 1 | 4 | 2,229 | 148.67 |

On the 30-case final pressure test, the safe policy improves exact match from 33.3% to 83.3%, with one unnecessary lookup versus 15 in fixed. It still fails 5/30 cases. On answerable cases alone it is 11/15, versus fixed 10/15: the largest change is abstention policy, not model intelligence. The fixed and safe token totals agree exactly because prompts and model have not changed; the improved guard does not save additional model tokens. Fixed model-only route accuracy on answerable cases was 13/27 in the 48-case holdout and 7/15 in the 30-case pressure test.

Remaining safe failures (unchanged after observation):
- C02 “total number of pieces ready for pickup”: false abstention; stock paraphrase missed.
- C03 “On which day does B200 come in?”: false abstention; delivery paraphrase missed.
- C04 “How soon can c300 reach the warehouse?”: false abstention; shipment paraphrase missed.
- C07 “I need stock, not price, for C300.”: false abstention; unsupported-field regex cannot understand negation.
- C28 “ETA and current count for A100”: incorrect delivery lookup; policy recognizes ETA but misses count as a mixed-intent signal. This is a real remaining limitation, not silently fixed.

Original real-model regression re-run preserved baseline 0/8, fixed 8/8 and 1,371/571 reported tokens (medians 352.99/196.32 ms). Unit test doubles only validate plumbing.

## 3. Actual SDK trace-context bug, demonstrated locally

Before the remedy, the 48-case three-variant run produced 144 actual SDK span envelopes, with one invocation per envelope, 507 spans overall, but only **one distinct trace ID** across all 144 invocations. Repeated independent requests were sharing Sentry's propagation context. The 30-case pre-remedy run likewise produced 90 envelopes sharing one trace ID in its own process.

The one-line remedy is calling official SDK `sentry_sdk.new_trace()` before each independent invocation. This resets the propagation context. Child/model/tool spans continue to be children in the same request tree. After this trace-only change, the model choices, usage totals, exact scores and all non-latency result records on both fixtures were identical to pre-remedy results.

The local audit verifies 144 envelopes with **144 distinct trace IDs** and 90 envelopes with **90 distinct trace IDs**, total **234 independent requests**. It checks exactly one invocation and model span per envelope, parent relationship, matching model tokens, matching lookup operation and zero lookup spans after an actual clarify route. Safe lookups are 27/48 and 12/30 versus 48/48 and 30/30 in fixed. Original regression also yielded 16/16 distinct root trace IDs. The actual SDK envelopes are saved privately; this is **not evidence of new live dashboard ingestion**. The earlier published dashboard remains historical, not updated.

## 4. Reproduce

From the separate checkout or extracted package:

```bash
bash setup.sh
sha256sum -c heldout.sha256
sha256sum -c confirmation.sha256
env -u SENTRY_DSN SENTRY_AGENT_HINTS=0 PYTHONPATH=.runtime/deps python test_guard.py
env -u SENTRY_DSN SENTRY_AGENT_HINTS=0 PYTHONPATH=.runtime/deps python test_trace_isolation.py
# Always use fresh paths: the SDK's disk-only transport appends envelopes.
env -u SENTRY_DSN ROUTEGUARD_PORT=19151 ROUTEGUARD_ENVELOPES=my-heldout.jsonl \
  bash run.sh --heldout heldout.json --output my-heldout-results.json
python audit_evaluation.py heldout.json my-heldout-results.json my-heldout.jsonl
env -u SENTRY_DSN ROUTEGUARD_PORT=19152 ROUTEGUARD_ENVELOPES=my-confirmation.jsonl \
  bash run.sh --heldout confirmation.json --output my-confirmation-results.json
python audit_evaluation.py confirmation.json my-confirmation-results.json my-confirmation.jsonl
```

The held-out CLI refuses remote transmission even if --send-synthetic-to-sentry is specified. The base runner remains compatible. For a strict published-variant-only comparison, add --existing-only. No Sentry DSN or other credentials are needed. The actual SDK trace IDs and model timing may change on a clean rerun, and model outputs may differ on different runtime/model builds. The measured files above came from the pinned runner.

**Recommendation:** the larger evaluation and trace-context diagnosis support separate adoption of the trace-context fix. The trace-context remedy is well supported and suitable for adoption. The safe routing branch is a promising prototype; acknowledge the measured remaining limitations and avoid deploying it as a complete safety control. Do not claim remote telemetry unless a future separately authorized run confirms ingestion.

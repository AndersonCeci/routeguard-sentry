# RouteGuard V4 — paired regressions and cancellation denominator audit

This follow-up reuses the unchanged 200-case fresh holdout and the previously captured separate async harness. No router, fixture, recorded result or prior archive was altered. No new model inference or Sentry ingestion is claimed.

## Exactly three V3-only successes

| Case | Frozen question | V3 correct result | V4 observed failure and recorded reason |
|---|---|---|---|
| H020 | Which aisle contains M402? I mean m-402. | location / M402 / not found | False abstention: the repeated identifier reformulation is treated as mixed with unsupported intent (`mixed_intent_with_unsupported`). Initial route location was correct; three model calls. |
| H113 | Skip the delivery date and stock; which aisle is c-300 assigned to? | location / C300 / Aisle 8 | False abstention: discarded alternatives are treated as active coordinated intents (`mixed_intent_coordinated`). Initial route location was correct; two calls. |
| H168 | For my planning notes, what day is C300 due to be delivered? | delivery / C300 / Thursday | False abstention: a harmless purpose phrase triggers the unsupported-task gate (`unsupported_field_or_task`). Pre-gated, zero model calls. |

The explanations are interpretations of the retained decision reasons and questions, not an instrumented causal ablation. All three regressions are false abstentions, not incorrect inventory answers; V4 was not tuned against these cases. The other four V4 failures are shared with V3.

## Uncertainty on the discordant pair split

Of 200 paired cases, 174 were correct in both; 19 improved, three regressed and four failed in both. Among the 22 discordant cases, the proportion favoring V4 is 19/22 = 86.36%.

- Exact two-sided McNemar p = 0.0008554458618164062.
- 95% **Wilson score interval** on the discordant gain proportion: **66.67%–95.25%**.
- 95% exact equal-tailed **Clopper–Pearson** binomial interval: **65.09%–97.09%**.

Wilson is a score interval, not an exact interval; the latter is provided separately. Neither interval is an interval on V4's overall accuracy (193/200), nor on the probability of a contest award. The paired analysis assumes independent discordant pairs and a binomial split, whereas this is a deliberately designed synthetic test; related wording means the interval is descriptive and not a production generalization guarantee.

## Cancellation denominator: observed SDK evidence, separate counts

| Span operation | Native SDK status | Outcome attribute | Error-code attribute | Classification | Count |
|---|---|---|---|---|---:|
| gen_ai.invoke_agent | ok | absent | absent | success | 2 |
| gen_ai.invoke_agent | error | cancelled | ASYNC_CANCELLED | cancelled | 1 |
| gen_ai.execute_tool | ok | absent | absent | success | 6 |
| gen_ai.execute_tool | error | cancelled | ASYNC_CANCELLED | cancelled | 1 |
| gen_ai.chat | ok | absent | absent | success | 4 |

Attributes are `routeguard.outcome` and `routeguard.error_code`. Both cancellation markers must agree; an error without either marker is a genuine failure, and inconsistent markers fail the verifier rather than silently becoming success. Root-level and operation-level counts must not be mixed.

| Scope | Successful | Genuine failures | Cancelled (excluded from failure rate) | Genuine failure rate | Cancellation rate | Native status-error proportion |
|---|---:|---:|---:|---:|---:|---:|
| Root invocations | 2 | 0 | 1 | 0/2 = 0% | 1/3 | 1/3 |
| All spans | 12 | 0 | 2 | 0/12 = 0% | 2/14 | 2/14 |

Define custom genuine failure rate = genuine failures / (successes + genuine failures). Count cancelled separately, excluding them from **both numerator and denominator**. When all events are cancelled, or there are no eligible events, the rate is undefined, not zero. The verifier also checks a labeled synthetic negative-control fixture (one success, one failure, one cancellation): the failure rate is 1/2 = 50%, not the diluted 1/3. This fixture is a calculation test, not additional observed telemetry.

The [Sentry Agents dashboard documentation](https://docs.sentry.io/product/dashboards/sentry-dashboards/ai/agents/) describes the built-in error view, but does not establish the exact denominator of an outcome-aware widget for these locally archived events. The [conversation API](https://docs.sentry.io/api/explore/retrieve-an-organizations-ai-conversation/) documents native status-based error counts. These cancellation spans have native status `error`, not `cancelled`, so native status alone cannot implement our custom accounting. The above verified calculation is the explicit proposed dashboard definition; the real cloud dashboard remains historical and was not changed or populated with cancellation data. Do not label its stock error count as this custom failure rate. This separate async harness is not native asynchronous V4.

## Reproduce

Extract the original [frozen holdout evidence](RouteGuard-V4-fresh-holdout-evidence.zip), and separately extract the [paired-review verifier](RouteGuard-V4-paired-review-supplement.zip). From the supplement directory run:
```
python verify_review_metrics.py /path/to/extracted/holdout
```
The script uses Python standard library only, first calls the previous evidence verifier (including five hash pins and negative cancellation-tag tests), then computes the intervals and all case/SDK/outcome counts from the archived data. Compare its output with the included metrics-summary.json. The report is additive to [the previous review](ROUTEGUARD-FINAL-REVIEW.md).

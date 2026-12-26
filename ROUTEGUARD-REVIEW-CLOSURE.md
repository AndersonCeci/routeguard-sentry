# RouteGuard V4 — final evidence presentation checks

This additive review uses the same frozen 200-case fresh holdout and archived SDK cancellation harness. No V4 code, benchmark question, prediction, original archive or Sentry cloud dashboard was changed.

## Discordant split: n = 22

V4 wins 19 of 22 discordant pairs (86.36%); V3 wins three. The headline confidence interval for this small discordant sample is the **exact 95% Clopper–Pearson interval: 65.09%–97.09%**. As a comparison, the 95% Wilson score interval is 66.67%–95.25%. One fixed-denominator flip changes the gain proportion by 1/22, or 4.55 percentage points: 18/22 = 81.82% or 20/22 = 90.91%.

The interval applies to the discordant split only, not overall accuracy (193/200) or probability of winning a contest. The paired sample is synthetic; related question wording and the binomial independence assumption limit generalization.

## Undefined error rate is not zero

The offline reference presentation excludes cancellation from both numerator and denominator of genuine failure rate. The denominator code explicitly documents that zero eligible events means an undefined rate, including when every event was cancelled. The output preserves JSON `null`, shows `N/A`, and emits an informational log with the excluded count.

| Bucket | Eligible | Cancelled | Numeric rate | Display | Test |
|---|---:|---:|---:|---|---|
| Synthetic all cancelled | 0 | 4 | null | N/A | PASS; logged |
| Synthetic empty | 0 | 0 | null | N/A | PASS; logged |
| Synthetic one success, one failure, one cancellation | 2 | 1 | 0.5 | 50.00% | PASS |
| Observed archived harness roots | 2 | 1 | 0 | 0.00% | verified |
| Observed archived harness spans | 12 | 2 | 0 | 0.00% | verified |

The genuine zero-rate display is also unit-tested. Four automated presentation tests pass. The synthetic all-cancelled test asserts JSON round-trip null, N/A, zero eligible events, the precise cancellation count and one diagnostic log line:

```text
INFO:routeguard.audit.display:failure_rate_undefined eligible=0 cancelled=4
```

No additional live cancellation telemetry was created: the all-cancelled and mixed buckets are deliberately synthetic calculation and display tests. The built-in Sentry cloud widget remains unchanged; the offline reference is not an assertion about its denominator.

## Reproduction

Download the original [frozen holdout evidence](RouteGuard-V4-fresh-holdout-evidence.zip) and [final presentation audit supplement](RouteGuard-V4-review-closure-supplement.zip), and extract them separately. From the supplement directory:

```sh
sha256sum -c SHA256SUMS
python -m unittest -v verify_closure.DisplayTests
python verify_closure.py /path/to/extracted/holdout
```

Compare JSON output to closure-summary.json; the archived paired verifier also verifies source/fixture/result hash pins, case-count equality, cancellation markers and previous negative controls. The companion [paired review](ROUTEGUARD-PAIRED-REVIEW.md) retains the original regressions and span accounting. All earlier results stand unchanged.

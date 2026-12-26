# RouteGuard review closing check: diagnostic timestamp

The previous [review closure](ROUTEGUARD-REVIEW-CLOSURE.md) already tested and displayed the zero/undefined boundary. This additive offline check retains the same boundary cases together and makes the undefined-rate diagnostic identifiable by its check name and a real UTC timestamp. V4, benchmarks, earlier archives and the cloud Sentry widget remain unchanged.

| Synthetic control | Eligible | Cancelled | JSON rate | Display | Undefined diagnostic |
|---|---:|---:|---:|---|---|
| All cancelled | 0 | 4 | null | N/A | exactly one |
| Empty | 0 | 0 | null | N/A | exactly one |
| Eligible, no failures | 2 | 1 | 0.0 | 0.00% | none |
| Mixed (one success, one failure, one cancel) | 2 | 1 | 0.5 | 50.00% | none |

Each diagnostic is asserted to contain `check=genuine_failure_rate`, a timestamp in UTC ISO 8601 format ending in Z, the event name, eligible count and cancelled count. The parsed timestamp must fall within the observed call's start/end bounds. The two defined-rate cases assert no undefined diagnostic. Four logging/display tests pass, including JSON null round-trip. The underlying archived harness still yields genuine 0/2 root failures and 0/12 span failures, with cancels separate.

Download the [logging check package](RouteGuard-V4-logging-check-supplement.zip) and [frozen holdout](RouteGuard-V4-fresh-holdout-evidence.zip), extract them separately, and run from the logging directory:

```sh
sha256sum -c SHA256SUMS
python -m unittest -v verify_logging.LoggingTests
python verify_logging.py /path/to/holdout > reproduced.json 2> reproduced-diagnostics.log
cmp logging-summary.json reproduced.json
```

The included timestamped-diagnostics.log contains actual emitted log lines from the audit run, not new Sentry telemetry. New runs naturally have different timestamps, so compare deterministic JSON byte-for-byte and validate timestamps semantically through the tests rather than comparing log bytes. No inference rerun.

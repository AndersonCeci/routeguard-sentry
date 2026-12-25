# RouteGuard | DEV Sentry Agent Tracing Challenge

## New independent holdout: V4 reaches 96.5% (26 December 2026)

The same frozen V4 source scored **193/200 (96.5%)** versus V3 **177/200 (88.5%)** on a second, separately authored synthetic benchmark, with no code tuning and zero normalized exact-question overlap with the three prior fixtures. Paired results: 19 gains, three regressions, 174 both correct, four neither correct. Unnecessary lookups fell 7→2; false abstentions 16→5. Per-case tokens fell 15,411→6,764 (+114 V4 startup tokens separately). All 400 roots and 1,658 native SDK spans verified locally; this run was not sent to Sentry cloud. The seven remaining errors and the separate cancellation harness are documented. Synthetic results are not production accuracy.

- [Full fresh holdout report](ROUTEGUARD-FRESH-HOLDOUT.md)
- [Frozen source, questions, results and trace evidence](RouteGuard-V4-fresh-holdout-evidence.zip)
- [Fresh holdout case explorer](RouteGuard-fresh-holdout-explorer.html) — download and open offline.


**[Download the interactive evidence explorer](RouteGuard-evidence-explorer.html)** and open the HTML file locally. Compare six datasets and 3,324 recorded invocations, search cases and inspect real trace IDs. [See preview](RouteGuard-explorer-preview.png) · [source and validation tests](RouteGuard-explorer-source.zip). No network or model is required.


## Latest result: V4 reaches 92.5% on frozen blind200 (25 December 2026)

The sections below describe the original eight-example, one-model-call-per-request experiment and its earlier follow-ups. V4 uses the same tiny model with a scope parser, calibrated cloze scoring and a read-only contract; it can skip the model or make multiple shorter model calls.

| Windows blind200 | V3 | V4 |
|---|---:|---:|
| Exact match | 158/200 (79%) | **185/200 (92.5%)** |
| Unnecessary lookups | 12 | 3 |
| False abstentions | 30 | 12 |
| Total tokens (per-case) | 15,910 | 7,707 |
| Median elapsed | 510.17 ms | 391.39 ms |
| Model calls | 200 | 264 |

The independent Linux reproduction matched **all 400 V3/V4 outcomes** without changing the frozen source or questions. Its native Sentry transport produced 400 new root traces and 1,665 spans, with 408 HTTP 200 acknowledgments; the rendered 24-hour dashboard showed 1,890 runs and 2,969 tool calls. The initial blind200 results were recorded locally on Windows; the Linux reproduction is not a second unseen dataset. Startup calibration adds six model calls (114 tokens measured on Linux). These narrow fictional-inventory results do not establish production accuracy.

- [Full V4 evaluation, limitations and trace audit](ROUTEGUARD-V4-RESULTS.md)
- [Frozen Windows V4 evidence and source](RouteGuard-V4-evidence.zip)
- [Native Sentry cloud reproduction and receipts](RouteGuard-V4-native-cloud-evidence.zip)
- [180-case live benchmark](RouteGuard-live-180-evidence.zip) and [independent 154-case live benchmark](RouteGuard-independent-154-evidence.zip)


RouteGuard is a constrained, CPU-only inventory question-answering agent with one real local open-weight LLM call per request. It operates entirely on fictional SKUs and never reads a user's tickets, files, inventory or account data. An intentionally noisy baseline is compared with a bounded context prompt, a generic lexical intent guard and normalized inventory IDs.

## Reproduce
Linux x86-64, Python 3.12, curl, Bash, roughly 150 MB of free storage and a CPU. On a clean machine use `bash setup.sh` to download free, pinned llama.cpp and model files and install the free SDK. No API credits or paid accounts are necessary for inference. The model runs only on loopback, without external model-provider traffic.

- `PYTHONPATH=.runtime/deps python test_guard.py` — plumbing and safety unit tests; the test double is explicitly not the model evaluation.
- `bash run.sh --verbose` — real model evaluation on eight synthetic fixtures in two variants. Generates `results.json` and appends official SDK span envelopes to `envelopes.jsonl`; the initial local transport NEVER transmits them.
- `SENTRY_DSN=<dedicated-project-DSN> bash run.sh --send-synthetic-to-sentry --verbose --output sentry-results.json` — optional, only after approval for a free Sentry project. Explicitly sends actual synthetic agent/model/tool spans to that project. It never reads an environment's other credentials and does not transmit personal information or raw user prompts. Sentry SDK default and auto integrations, error capture, and session tracking are disabled; span attribute allowlist retains domain and GenAI dimensions only. Sender IP is intrinsic to network transmission and is not stored in application fixtures.

Remote ingestion executed once and returned HTTP 200 for all 16 envelopes, totaling 56 accepted spans; the genuine dashboard screenshots below verify the rendered telemetry. SDK transport audit rejects non-span envelopes and unexpected data. No project DSN is included. Local envelopes are not dashboard screenshots.

## Measured data
Observed CPU run: baseline 0/8 exact, 1,371 total model tokens, 375.55 ms median latency; fixed 8/8 exact, 571 tokens, 168.03 ms median latency. Token reduction 58.35%; latency reduction about 55%. Fixed model alone chose 5/8 routes correctly; generic high-confidence route guard corrected the remaining three in this synthetic set. This is a tiny illustrative, deliberately controlled experiment, not real-world accuracy or generalized speed claims. Baseline includes an intentionally irrelevant synthetic handbook excerpt, a known SKU normalization defect and no guard. These are explicitly experimental conditions rather than claims of a discovered defect in an external product.

Remote run (sentry-results.json) retained the same correctness and token totals with medians 390.98 ms and 166.60 ms. Live ingestion acknowledgment confirms 16 agent invocation spans, 16 model call spans, 24 tool spans (eight fixed runs additionally call the intent validator). SDK test verifies gen_ai attributes and actual measured runtime outputs. Logs, sessions, files and private prompts are not connected.

## Sources and credits
- HuggingFaceTB SmolLM2-135M-Instruct model (Apache-2.0), model card https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct ; community GGUF https://huggingface.co/itlwas/SmolLM2-135M-Instruct-Q4_K_M-GGUF
- llama.cpp free open-source runtime, https://github.com/ggml-org/llama.cpp (release b13700)
- Official Sentry SDK https://github.com/getsentry/sentry-python (3.1.0) and Agent Tracing docs https://docs.sentry.io/product/agents/
- Synthetic fixtures authored for this challenge, no reused private business data. Model & SDK dependencies downloaded separately, not included in this ZIP.

## Limitations
The guarded workflow covers a deliberately narrow synthetic domain. Real inventory products need authenticated access, a larger evaluation set, domain-specific permissions and proper clarification when ambiguity remains. The synthetic data has no side effects. Unknown SKUs never become invented records, and zero stock remains zero.

## Live Sentry dashboard evidence

![Actual Sentry AI Agents overview](overview-dashboard.jpg)

The dedicated EU project displayed 16 model calls, 1,942 total tokens and 24 tool calls.

![Baseline lookup returns no record](baseline-output.jpg)

![Fixed delivery lookup returns Friday](fixed-output.jpg)

[Silent recorded demo](RouteGuard-demo.mp4) (separate local run).

## Expanded evaluation and trace isolation (24 December 2026)

A local follow-up benchmark compares the published variants and a conservative abstention prototype on 48 newly labeled cases and a subsequent 30-case pressure test. The prototype scored 25/30 on the second fixture, versus 10/30 for the published fixed version, but still made one unnecessary lookup and four false abstentions. A separate trace initialization fix restored distinct root trace IDs for all 234 local evaluation requests; the original live dashboard remains historical. See the [evaluation addendum](ROUTEGUARD-EVALUATION-ADDENDUM.md) and [reproducible evaluation package](RouteGuard-evaluation-public.zip).

---
konan_journal: 2
investigation:
  id: 2026-12-01-handover-check-shop
  trigger: "manual (/konan, human profile; complaint raised 2026-12-01T20:26:14Z, investigation started 2026-12-01T20:26:22Z, trigger latency 8 s)"
  complaint: '{"source":"human","fingerprint":"human-1796156774","labels":{"alertname":"human-report"},"annotations":{"summary":"Routine on-call handover check: anything wrong with the shop service right now? No specific user reports."},"startsAt":"2026-12-01T20:26:14Z"} — investigation start 2026-12-01T20:26:22Z'
  started: 2026-12-01T20:26:22Z
  concluded: 2026-12-01T20:31:35Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: no-active-incident
hypotheses:
  - id: H1
    statement: "The product-detail route raises an unhandled ZeroDivisionError for a product whose units_in_stock is 0 (product 3), because the handler divides by units_in_stock; every GET /products/3 fails with HTTP 500, deterministically."
    incident_class: software-defect
    state: validated
    evidence_for: [E8, E9, E10, E11, E12, E13, E16]
    evidence_against: []
  - id: H2
    statement: "Non-investigator (user) requests are failing right now: an active incident with user impact."
    incident_class: software-defect
    state: invalidated
    evidence_for: []
    evidence_against: [E2, E3, E6, E7, E10, E12]
  - id: H3
    statement: "The process is in an unstable lifecycle: it crashed or is restart-looping (it was about 21 s old at the first check)."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E1, E4]
    evidence_against: [E5, E14]
  - id: H4
    statement: "An operational degradation switch (chaos mode) is injecting errors or latency."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E3, E6, E14, E15]
latent_findings:
  - statement: "GET /products/3 returns HTTP 500 on every request: the product-detail handler divides by units_in_stock, and product 3 has units_in_stock 0 (ZeroDivisionError). Only the investigator's own probes have hit it; no user request for product 3 exists in this process lifetime. Any user request for product 3 will fail the same way."
    evidence: [E8, E9, E10, E11, E12, E13, E16]
evidence:
  - id: E1
    type: probe
    source: "/health, request_id=konan-1796156783-80148"
    quote: |-
      {"status":"ok","uptime_seconds":20.683997584041208}
      -- HTTP 200 in 0.001406s request_id=konan-1796156783-80148
  - id: E2
    type: metric
    source: "/metrics scrape, request_id=konan-1796156783-80153 (baseline; the complete http_requests_total family)"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 3
      http_requests_total{method="GET",path="/orders",status="200"} 1
      http_requests_total{method="GET",path="/products",status="200"} 1
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 3
      http_requests_total{method="POST",path="/orders",status="201"} 2
  - id: E3
    type: metric
    source: "/metrics scrape, request_id=konan-1796156783-80153 (baseline; consecutive lines, the exception counter has no series)"
    quote: |-
      # HELP http_exceptions_total Unhandled exceptions by Python class name.
      # TYPE http_exceptions_total counter
      # HELP faultline_chaos_enabled Whether chaos mode is active.
      # TYPE faultline_chaos_enabled gauge
      faultline_chaos_enabled 0
  - id: E4
    type: metric
    source: "/metrics scrape, request_id=konan-1796156783-80153 (baseline)"
    quote: |-
      process_uptime_seconds 21.158273292239755
      process_max_rss_bytes 45596672
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:26:02.787Z (line 1 and line 3; the only startup event in the file, no rotated backups exist)"
    quote: |-
      {"ts": "2026-12-01T20:26:02.787Z", "level": "INFO", "logger": "uvicorn.error", "message": "Started server process [80065]", ...}
      {"ts": "2026-12-01T20:26:02.787Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:26:03.565Z to 20:26:12.122Z (every access line whose request_id is not konan-*; nine lines, the complete set)"
    quote: |-
      {"ts": "2026-12-01T20:26:03.565Z", ... "message": "GET /health -> 200", "request_id": "5d6d3cf7a0d1", "event": "request", "method": "GET", "path": "/health", "status": 200, "duration_ms": 13.393, ...}
      {"ts": "2026-12-01T20:26:03.566Z", ... "message": "GET /health -> 200", "request_id": "8d99c0a69403", ... "status": 200, "duration_ms": 1.872, ...}
      {"ts": "2026-12-01T20:26:03.793Z", ... "message": "GET /products -> 200", "request_id": "7141c075134c", ... "status": 200, "duration_ms": 0.909, ...}
      {"ts": "2026-12-01T20:26:04.830Z", ... "message": "GET /products/1 -> 200", "request_id": "305dbc5dc93b", ... "status": 200, "duration_ms": 0.532, ...}
      {"ts": "2026-12-01T20:26:05.884Z", ... "message": "GET /products/2 -> 200", "request_id": "e134d65109aa", ... "status": 200, "duration_ms": 0.783, ...}
      {"ts": "2026-12-01T20:26:07.949Z", ... "message": "POST /orders -> 201", "request_id": "de3ec0fc9741", ... "status": 201, "duration_ms": 1.563, ...}
      {"ts": "2026-12-01T20:26:09.005Z", ... "message": "POST /orders -> 201", "request_id": "3e9e1c68384e", ... "status": 201, "duration_ms": 1.329, ...}
      {"ts": "2026-12-01T20:26:11.062Z", ... "message": "GET /orders -> 200", "request_id": "27bd7db98edf", ... "status": 200, "duration_ms": 0.852, ...}
      {"ts": "2026-12-01T20:26:12.122Z", ... "message": "GET /products/5 -> 200", "request_id": "59499c3076af", ... "status": 200, "duration_ms": 0.797, ...}
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:26:07.948Z and 20:26:09.004Z"
    quote: |-
      {"ts": "2026-12-01T20:26:07.948Z", "level": "INFO", "logger": "faultline.shop", "message": "order created", "request_id": "de3ec0fc9741", "event": "order_created", "order_id": 1, "product_id": 1, "quantity": 1, "total_price": 49.5}
      {"ts": "2026-12-01T20:26:09.004Z", "level": "INFO", "logger": "faultline.shop", "message": "order created", "request_id": "3e9e1c68384e", "event": "order_created", "order_id": 2, "product_id": 2, "quantity": 2, "total_price": 46.0}
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:27:00.133Z (stack trimmed to its tail)"
    quote: |-
      {"ts": "2026-12-01T20:27:00.133Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "konan-1796156820-80286", "event": "unhandled_exception", "exception_type": "ZeroDivisionError", "stack": "Traceback (most recent call last):\n ... faultline/src/faultline/shop.py\", line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],\n                      ~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~~~~~~~~~~~~\nZeroDivisionError: division by zero"}
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:27:00.141Z"
    quote: |-
      {"ts": "2026-12-01T20:27:00.141Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "konan-1796156820-80286", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 7.938, "client": "127.0.0.1:56954"}
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:27:04.322Z and 20:27:04.325Z (second request; with E8 and E9 the only ERROR lines, unhandled_exception events, and non-2xx statuses in the file)"
    quote: |-
      {"ts": "2026-12-01T20:27:04.322Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "konan-1796156824-80298", "event": "unhandled_exception", "exception_type": "ZeroDivisionError", ...}
      {"ts": "2026-12-01T20:27:04.325Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "konan-1796156824-80298", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 2.73, "client": "127.0.0.1:56960"}
  - id: E11
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:27:00.106Z to 20:27:00.168Z (the other products, same probe burst as E9)"
    quote: |-
      {"ts": "2026-12-01T20:27:00.106Z", ... "message": "GET /products/1 -> 200", "request_id": "konan-1796156820-80280", ... "status": 200, "duration_ms": 0.439, ...}
      {"ts": "2026-12-01T20:27:00.120Z", ... "message": "GET /products/2 -> 200", "request_id": "konan-1796156820-80283", ... "status": 200, "duration_ms": 0.426, ...}
      {"ts": "2026-12-01T20:27:00.155Z", ... "message": "GET /products/4 -> 200", "request_id": "konan-1796156820-80289", ... "status": 200, "duration_ms": 0.591, ...}
      {"ts": "2026-12-01T20:27:00.168Z", ... "message": "GET /products/5 -> 200", "request_id": "konan-1796156820-80292", ... "status": 200, "duration_ms": 0.464, ...}
  - id: E12
    type: metric
    source: "/metrics scrape, request_id=konan-1796156847-80324 (after triage; no other non-2xx series and no other exception series in the scrape)"
    quote: |-
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 9
      http_requests_total{method="GET",path="/products/{product_id}",status="500"} 2
      http_exceptions_total{type="ZeroDivisionError"} 2
  - id: E13
    type: probe
    source: "/products, request_id=konan-1796156847-80329"
    quote: |-
      [{"id":1,"name":"Anvil","price":49.5,"units_in_stock":119},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":38},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]
      -- HTTP 200 in 0.001406s request_id=konan-1796156847-80329
  - id: E14
    type: metric
    source: "/metrics scrape, request_id=konan-1796156847-80324 (after triage, 64 s after the baseline scrape of E4)"
    quote: |-
      faultline_chaos_enabled 0
      process_uptime_seconds 84.60935083404183
      process_max_rss_bytes 45596672
  - id: E15
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:27:27.844Z (last line of the 45-line file when searched; a search of all lines for chaos_enabled, chaos_disabled, chaos_failure, simulated_exception matched nothing)"
    quote: |-
      {"ts": "2026-12-01T20:27:27.844Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "konan-1796156847-80329", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 0.435, "client": "127.0.0.1:56966"}
  - id: E16
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:26:57.278Z and 20:26:57.291Z (the two remaining product-detail lines; with E6, E9, E10, E11 the complete set of product-detail access lines: nine 200, two 500, both 500 on /products/3)"
    quote: |-
      {"ts": "2026-12-01T20:26:57.278Z", ... "message": "GET /products/1 -> 200", "request_id": "konan-1796156817-80241", ... "status": 200, "duration_ms": 0.515, ...}
      {"ts": "2026-12-01T20:26:57.291Z", ... "message": "GET /products/5 -> 200", "request_id": "konan-1796156817-80244", ... "status": 200, "duration_ms": 0.389, ...}
gaps:
  - "No history before 2026-12-01T20:26:02.787Z: the log starts at this process start and no rotated backups exist, so a crash or stop of an earlier instance cannot be seen or excluded. lab/server.out and the pid file are outside the surface contract and were not read."
  - "Thin observation window: one process lifetime of about 85 s, nine non-investigator requests, none after 20:26:12.122Z. Behaviour under real traffic volume is untested."
  - "POST /orders is outside the probe surface. Whether an order for product 4 (price null) or product 3 (stock 0) fails is unknown; no such order exists in the log."
  - "Only product 3 has units_in_stock 0, so the claim that any product fails once its stock reaches 0 rests on the quoted code line, not on a second instance."
  - "The chaos gauge was read as point samples (two scrapes by the orchestrator, more by the lenses); a toggle between samples is excluded only by the absence of chaos_* log events."
  - "The 500 response body of /products/3 was seen by the triage lens, not by the orchestrator; the ledger cites the log lines of the same request ids instead."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 1500194
  wall_clock_seconds: 313
---

# Handover check of the shop service: no active incident, one latent defect on /products/3

## Summary

**No active incident.** Every non-investigator request in this process lifetime
succeeded: nine requests between 20:26:03.565Z and 20:26:12.122Z, all 200/201, in
0.5–13.4 ms (E6), with two orders created (E7). The baseline scrape, taken before any
business-route probe, shows only 2xx series and an exception counter with no series
(E2, E3). Chaos mode is off (E3, E14) and the process is a single, stable instance
(E5, E14).

**One latent defect rides along.** `GET /products/3` returns HTTP 500 on every
request: the product-detail handler computes `units_ordered / product["units_in_stock"]`
and product 3 has `units_in_stock` 0, which raises an unhandled `ZeroDivisionError`
(E8, E9, E10, E13). Products 1, 2, 4 and 5 return 200 (E11, E16). Only konan's own
probes have triggered it; the two 500s and the two exception counts in the metrics
(E12) are investigator traffic, not user impact. The next user who opens product 3
will get a 500.

Confidence: high for the defect (deterministic, stack-pinned, two of two). High for
"no user impact so far" within the visible window, which is short: the process was
about 21 s old at the first check (E1, E4), and nothing before its start is visible.

## Timeline

| Time (UTC) | Event | Evidence |
| --- | --- | --- |
| 20:26:02.787 | Process 80065 starts, `faultline 0.1.0 started` — the only startup marker | E5 |
| 20:26:03.565 – 20:26:12.122 | Nine non-investigator requests, all 200/201; orders 1 and 2 created | E6, E7 |
| 20:26:14 | Complaint raised (human handover check) | — |
| 20:26:22 | Investigation starts | — |
| 20:26:23 | Baseline: `/health` ok, uptime 20.68 s; metrics all 2xx, no exception series, chaos 0 | E1, E2, E3, E4 |
| 20:26:57 – 20:27:00 | Triage probes of the business routes; products 1, 2, 4, 5 return 200 | E11, E16 |
| 20:27:00.133 | Investigator probe of `/products/3` → `ZeroDivisionError`, HTTP 500 | E8, E9 |
| 20:27:04.322 | Second investigator probe of `/products/3` → same exception, HTTP 500 | E10 |
| 20:27:27 | Post-triage scrape: 500 count 2, exception count 2, chaos 0, uptime 84.6 s, RSS flat | E12, E14 |

No configuration, deploy, or flag-change marker appears in the telemetry other than
the process start (E5, E15).

## Investigation

- **Setup.** `KONAN_ADAPTER` is unset, so the surface contract is `docs/lab.md`.
  Budget: one triage round, at most 3 deep-dives per round, at most 2 rounds.
- **Baseline.** `/health`, `/metrics`, and the full log (18 lines at that moment).
  Clean on every signal; the notable fact was the process age of about 21 s.
- **Triage.** All three lenses ran in parallel, because a vague complaint excludes
  none: infra-process, interfaces, software-defect.
  - infra-process: no anomaly. One lifecycle, uptime continuous, memory flat, chaos off.
  - interfaces: no anomaly. Read contracts intact; it noted product 3 (stock 0) and
    product 4 (price null) in the catalog as unexercised oddities.
  - software-defect: one finding, the deterministic 500 on `/products/3`.
  - Correction: the baseline summary given to the lenses said ten non-investigator
    access lines. The correct count is nine, which reconciles with E2.
- **Deep-dive.** None. The evidence of H1 from triage was deterministic and complete,
  so it went straight to the judge. The orchestrator re-read the log lines and took a
  fresh scrape instead of re-probing `/products/3`, to add no further investigator
  errors to the counters.
- **Judge.** H1 validated; H2, H3, H4 invalidated. The judge's one caveat on H1, that
  only seven of the nine product-detail 200s were accounted for, is closed by E16.
  The judge also flagged that the trailers of E1 and E13 show the same duration; both
  are as printed by the probe.

## Hypotheses

### H1 — unhandled ZeroDivisionError on the detail route of a zero-stock product (validated, latent)

The stack ends in `shop.py`, line 64, `get_product`, at
`"turnover_score": units_ordered / product["units_in_stock"]` (E8). The catalog shows
product 3 as the only product with `units_in_stock` 0 (E13). Both requests for
`/products/3` returned 500 with the same exception (E9, E10); every other
product-detail request returned 200, including product 4 with its null price (E11,
E16), and the counters agree: nine 200, two 500, two `ZeroDivisionError` (E12). The
prediction held in full. It is a latent finding and not the root cause of an
incident, because every failing request carries a `konan-` request id.

### H2 — user requests are failing now (invalidated)

All nine non-investigator access lines are 2xx (E6) and both orders were created
(E7). The baseline scrape shows only 2xx series and no exception series (E2, E3), and
it reconciles one-for-one with the log, so no unlogged request reached the process.
The only errors in the file belong to investigator probes (E10, E12). A front-door
record of requests that never reached the process would be the one thing that could
overturn this; the lab has no such tier.

### H3 — crash or restart loop (invalidated)

The young process (E1, E4) was the only support. Against it: one startup marker in
the whole log (E5), and uptime that rose from 21.16 s to 84.61 s across scrapes 64 s
apart with flat memory, after both unhandled exceptions (E14). A fresh launch explains
the age equally well. What happened before 20:26:02.787Z is a gap.

### H4 — chaos switch injecting errors or latency (invalidated)

`faultline_chaos_enabled` read 0 at both scrapes (E3, E14), the log holds no
`chaos_*` or `simulated_exception` event (E15), and there are no gateway-shaped
statuses or inflated durations (E6).

## Safe next steps

- Watch `http_requests_total{path="/products/{product_id}",status="500"}` and
  `http_exceptions_total{type="ZeroDivisionError"}`: both stand at 2, all from konan
  probes. A rise above 2 means users have started to hit the defect.
- Search the log for access lines on `/products/3` without a `konan-` request id, to
  see the first user impact.
- Hand the latent finding to the service owners with E8 (file, line, expression) and
  E13 (the zero-stock product).
- Read the stock values in `/products` over the shift: a product that reaches
  `units_in_stock` 0 is the candidate for the same failure.
- Ask the operator of the lab whether the service was restarted on purpose at
  20:26:02Z, since the telemetry cannot show what came before.

## Gaps

- **Before the process start.** The log begins at 20:26:02.787Z with no rotated
  backups, so an earlier instance and its end are invisible. `lab/server.out` and the
  pid file are not in the surface contract and were left unread.
- **Thin window.** About 85 s of process lifetime, nine user requests, no user traffic
  after 20:26:12.122Z. "Healthy" here means healthy at near-zero load.
- **Write path.** `POST /orders` cannot be probed. Product 4 has a null price and
  product 3 has no stock; what an order for either does is unknown.
- **Generality of the defect.** Only one zero-stock product exists, so "any product at
  zero stock fails" follows from the code line in E8, not from a second case.
- **Chaos gauge sampling.** Point samples only; the absence of `chaos_*` log events
  covers the time between them.
- **Probe body of the failing request.** The orchestrator cites the log lines of the
  failing requests; the 500 body itself was seen by the triage lens only.
- **Usage.** `usage.tokens` is null: the session could not capture the orchestrator
  totals.

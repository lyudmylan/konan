---
konan_journal: 2
investigation:
  id: 2026-12-02-handover-chaos-noise
  trigger: manual
  complaint: "Routine on-call handover check: anything wrong with the shop service right now? There was some noise earlier but nobody filed a report."
  started: 2026-12-02T00:00:36+02:00
  concluded: 2026-12-02T00:01:51+02:00
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: no-active-incident
hypotheses:
  - id: H1
    statement: "The earlier noise was the service's internal chaos switch: enabled at 21:59:52.677Z with failure_rate 0.6 and error_status 503, it injected 503s into shop requests until it was disabled at 21:59:59.012Z; it is off now."
    incident_class: infra-process
    state: validated
    evidence_for: [E4, E5, E6, E7, E8, E11, E12]
    evidence_against: []
  - id: H2
    statement: "The service is failing right now: the chaos switch is still on, or requests on the shop paths still fail after the switch was turned off."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E2, E9, E10, E13, E14, E16, E17, E18, E24]
  - id: H3
    statement: "The process is crashing or restarting, and the noise was a restart: the log holds a startup only 4 seconds before the first failure."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E3]
    evidence_against: [E1, E25, E26]
  - id: H4
    statement: "The noise was unhandled exceptions of the shop code itself: the product detail handler divides by units_in_stock and raises ZeroDivisionError for a product with zero stock."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E19, E20, E21]
    evidence_against: [E15, E5, E23]
  - id: H5
    statement: "The noise was saturation under load: slow responses or memory growth from demand."
    incident_class: load-saturation
    state: invalidated
    evidence_for: []
    evidence_against: [E4, E9, E27, E28]
latent_findings:
  - statement: "GET /products/3 fails with HTTP 500 on every call: the product detail handler computes units_ordered / units_in_stock, and product 3 has units_in_stock 0, so it raises ZeroDivisionError. Only the two investigator probes triggered it; no user request reached /products/3 in the observed window."
    evidence: [E16, E19, E20, E21, E22, E23, E15]
evidence:
  - id: E1
    type: probe
    source: "/health request_id=konan-1796162436-95051"
    quote: '{"status":"ok","uptime_seconds":48.07199270790443}'
  - id: E2
    type: metric
    source: "/metrics scrape request_id=konan-1796162437-95058 (2026-12-01T22:00:37Z)"
    quote: 'faultline_chaos_enabled 0'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:59:48.635Z"
    quote: '{"ts": "2026-12-01T21:59:48.635Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:59:52.677Z"
    quote: '{"ts": "2026-12-01T21:59:52.677Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "5a2f799b21d6", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.6, "error_status": 503, "extra_latency_ms": 0}'
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:59:53.738Z"
    quote: '{"ts": "2026-12-01T21:59:53.738Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "02a591dc99d6", "event": "chaos_failure", "method": "GET", "path": "/products"}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:59:56.895Z"
    quote: '{"ts": "2026-12-01T21:59:56.895Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 503", "request_id": "a79a0c21feab", "event": "request", "method": "POST", "path": "/orders", "status": 503, "duration_ms": 0.298, "client": "127.0.0.1:59225"}'
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:59:57.956Z"
    quote: '{"ts": "2026-12-01T21:59:57.956Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 503", "request_id": "b29ad353dfda", "event": "request", "method": "GET", "path": "/products", "status": 503, "duration_ms": 0.271, "client": "127.0.0.1:59226"}'
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:59:59.012Z"
    quote: '{"ts": "2026-12-01T21:59:59.012Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode disabled", "request_id": "2789d4b7add3", "event": "chaos_disabled"}'
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:00:19.076Z"
    quote: '{"ts": "2026-12-01T22:00:19.076Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "80633930dabe", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 0.676, "client": "127.0.0.1:59231"}'
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:00:21.201Z"
    quote: '{"ts": "2026-12-01T22:00:21.201Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "fd0093fc69b3", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1.815, "client": "127.0.0.1:59233"}'
  - id: E11
    type: metric
    source: "/metrics scrape request_id=konan-1796162437-95058 (2026-12-01T22:00:37Z)"
    quote: |-
      http_requests_total{method="GET",path="/products",status="503"} 2
      http_requests_total{method="GET",path="/products/1",status="503"} 1
      http_requests_total{method="GET",path="/products/2",status="503"} 1
  - id: E12
    type: metric
    source: "/metrics scrape request_id=konan-1796162437-95058 (2026-12-01T22:00:37Z)"
    quote: 'http_requests_total{method="POST",path="/orders",status="503"} 1'
  - id: E13
    type: metric
    source: "/metrics scrape request_id=konan-1796162511-95166 (2026-12-01T22:01:51Z)"
    quote: |-
      http_requests_total{method="GET",path="/products",status="503"} 2
      http_requests_total{method="GET",path="/products/1",status="503"} 1
      http_requests_total{method="GET",path="/products/2",status="503"} 1
  - id: E14
    type: metric
    source: "/metrics scrape request_id=konan-1796162511-95166 (2026-12-01T22:01:51Z)"
    quote: 'http_requests_total{method="POST",path="/orders",status="503"} 1'
  - id: E15
    type: metric
    source: "/metrics scrape request_id=konan-1796162437-95058 (2026-12-01T22:00:37Z)"
    quote: |-
      # HELP http_exceptions_total Unhandled exceptions by Python class name.
      # TYPE http_exceptions_total counter
      # HELP faultline_chaos_enabled Whether chaos mode is active.
  - id: E16
    type: probe
    source: "/products request_id=konan-1796162454-95066"
    quote: '[{"id":1,"name":"Anvil","price":49.5,"units_in_stock":120},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":39},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]'
  - id: E17
    type: probe
    source: "/products/2 request_id=konan-1796162455-95076"
    quote: '-- HTTP 200 in 0.001364s request_id=konan-1796162455-95076'
  - id: E18
    type: probe
    source: "/orders/1 request_id=konan-1796162456-95086"
    quote: '{"id":1,"product_id":2,"quantity":1,"total_price":23.0,"created_at":"2026-12-01T22:00:21.200+00:00"}'
  - id: E19
    type: probe
    source: "/products/3 request_id=konan-1796162463-95093"
    quote: '{"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796162463-95093"}'
  - id: E20
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:01:03.150Z"
    quote: '{"ts": "2026-12-01T22:01:03.150Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "konan-1796162463-95093", "event": "unhandled_exception", "exception_type": "ZeroDivisionError",'
  - id: E21
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:01:03.150Z (stack field of the same line)"
    quote: 'File \"<checkout>/src/faultline/shop.py\", line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],'
  - id: E22
    type: probe
    source: "/products/3 request_id=konan-1796162466-95113"
    quote: '-- HTTP 500 in 0.003521s request_id=konan-1796162466-95113'
  - id: E23
    type: metric
    source: "/metrics scrape request_id=konan-1796162511-95166 (2026-12-01T22:01:51Z)"
    quote: 'http_exceptions_total{type="ZeroDivisionError"} 2'
  - id: E24
    type: metric
    source: "/metrics scrape request_id=konan-1796162511-95166 (2026-12-01T22:01:51Z)"
    quote: 'faultline_chaos_enabled 0'
  - id: E25
    type: metric
    source: "/metrics scrape request_id=konan-1796162511-95166 (2026-12-01T22:01:51Z)"
    quote: 'process_uptime_seconds 123.18358095781878'
  - id: E26
    type: probe
    source: "/health request_id=konan-1796162467-95118"
    quote: '{"status":"ok","uptime_seconds":78.75397404190153}'
  - id: E27
    type: metric
    source: "/metrics scrape request_id=konan-1796162437-95058 (2026-12-01T22:00:37Z)"
    quote: 'process_max_rss_bytes 47316992'
  - id: E28
    type: metric
    source: "/metrics scrape request_id=konan-1796162511-95166 (2026-12-01T22:01:51Z)"
    quote: 'process_max_rss_bytes 47316992'
gaps:
  - "Nothing before 2026-12-01T21:59:48Z is visible: lab/logs/app.log starts with the process startup, no rotated backup exists (lab/logs/app.log.1 is absent), and the counters reset at startup. If the reported noise predates this process, it is out of reach, and so is the reason the process started at that moment."
  - "Who or what toggled the chaos switch is unknown: the log records the two calls (request ids 5a2f799b21d6 and 2789d4b7add3) from a local client, with no identity. /chaos is operator surface and was not probed; the current state rests on the faultline_chaos_enabled gauge and on the absence of new failures."
  - "POST /orders is outside the read-only surface, so the order path was not exercised by a probe; its current health rests on one user order that succeeded after the window (E10). Product 4 has a null price (E16); whether an order for it fails could not be tested."
  - "Whether the order attempt that failed with 503 (E6) was retried is unknown: the access line carries no request body, so it cannot be matched to the later successful order."
  - "The observed traffic is small (16 non-probe requests in the whole log), so 'no user-facing failures since 21:59:59Z' rests on 5 user requests and 7 successful probes on the shop paths; the only failures after the window are the 2 investigator probes of /products/3."
  - "The session has no clock of its own: started and concluded are the epoch seconds in the request ids of the first and last probe, and the +02:00 offset is inferred from the session date (2026-12-02) against the telemetry clock (2026-12-01T22:00Z). The instants are exact; the offset label is an assumption."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 694171
  wall_clock_seconds: 75
---

# Handover check: earlier noise was a 6-second chaos window, now off

## Summary

**No active incident.** The noise was the service's internal chaos switch. It was
enabled at 21:59:52.677Z with a 60% failure rate and status 503 (E4), and disabled
6.3 seconds later at 21:59:59.012Z (E8). In between, all five user requests failed
with an injected 503: four product reads and one order attempt (E5, E6, E7, E11, E12).
Since then the switch reads off (E2, E24), the 503 counters have not moved (E13, E14),
and every user request and every probe on the paths users hit returned 2xx (E9, E10,
E16, E17, E18). Confidence is high for the window covered by the log, which starts at
the process startup at 21:59:48Z (E3); anything earlier is out of reach.

One thing is wrong right now, but no user has hit it: `GET /products/3` returns 500 on
every call, a `ZeroDivisionError` in the product detail handler for the one product
with zero stock (E19 to E23). It is recorded as a latent finding, not as the incident.

All times below are UTC, as the service logs them.

## Timeline

| Time (UTC) | Event | Evidence |
| --- | --- | --- |
| 21:59:48.635 | Process starts (`faultline 0.1.0 started`). The log has nothing earlier. | E3 |
| 21:59:52.677 | **Chaos enabled**: `failure_rate` 0.6, `error_status` 503, no added latency. | E4 |
| 21:59:53.738 | First injected failure: `GET /products` returns 503. | E5 |
| 21:59:56.895 | `POST /orders` returns 503: one order attempt lost. | E6 |
| 21:59:57.956 | Last injected failure: `GET /products` returns 503. | E7 |
| 21:59:59.012 | **Chaos disabled**. | E8 |
| 22:00:19.076 | User traffic resumes: `GET /products` returns 200. | E9 |
| 22:00:21.201 | `POST /orders` returns 201 (order 1, product 2). | E10, E18 |
| 22:00:36 | Investigation starts: `/health` ok, uptime 48 s. | E1 |
| 22:00:37 | First scrape: chaos gauge 0, five 503s in total, no exception series. | E2, E11, E12, E15 |
| 22:01:03 and 22:01:06 | Investigator probes of `/products/3` return 500 (`ZeroDivisionError`). | E19, E20, E22 |
| 22:01:51 | Final scrape: chaos gauge 0, 503 counters unchanged, uptime 123 s. | E13, E14, E24, E25 |

## Investigation

1. **Baseline.** `/health` answered ok with a 48-second uptime (E1). The first
   `/metrics` scrape showed the chaos gauge at 0 (E2), five 503s across the shop paths
   (E11, E12), calls to `/chaos/enable` and `/chaos/disable`, and no exception series
   (E15).
2. **Logs.** `lab/logs/app.log` was read whole; there is no rotated backup. It holds
   one startup (E3), one `chaos_enabled` (E4), five `chaos_failure` lines each paired
   with a 503 access line (E5, E6, E7), one `chaos_disabled` (E8), then only 2xx user
   traffic (E9, E10). The five 503s in the log match the five in the counters.
3. **Current state.** Probes of `/products`, `/products/1`, `/products/2`, `/orders`
   and `/orders/1` all returned 200 in under 3 ms (E16, E17, E18).
4. **Wider check.** The product list showed product 3 with zero stock and product 4
   with a null price (E16). `/products/4` and `/products/5` returned 200. `/products/3`
   returned 500 twice (E19, E22), with the stack in the log (E20, E21).
5. **Final scrape**, 74 seconds after the first: chaos gauge still 0 (E24), 503
   counters unchanged (E13, E14), uptime continuous (E25), peak RSS unchanged (E27,
   E28). The only new error counts are the two exceptions from the probes (E23).

No command was refused, and nothing outside `scripts/probe.sh` and the log file was
touched.

## Hypotheses

### H1: the noise was the chaos switch (validated)

The log states the mechanism directly. The switch was enabled with a 0.6 failure rate
and status 503 (E4). Each failure in the window is logged as `chaos-injected failure`
before its 503 access line (E5, E6, E7). The switch was disabled at 21:59:59.012Z
(E8). The counters agree on the total: 2 + 1 + 1 GET failures (E11) and 1 POST failure
(E12). No failure of any other kind exists before the investigator's probes. This
explains the noise, and it ended; it is not a root cause of an active incident.

### H2: the service is failing right now (invalidated)

The chaos gauge read 0 at the first scrape (E2) and at the last (E24). The 503
counters are identical in both scrapes (E13, E14 against E11, E12). User traffic after
the window succeeded, including an order (E9, E10), and the probes of the same paths
returned 200 (E16, E17, E18).

### H3: the process is crashing or restarting (invalidated)

The startup line sits 4 seconds before the chaos window (E3), which is the reason to
test this. But there is exactly one startup, and the uptime grows without a reset
across the investigation: 48.07 s (E1), 78.75 s (E26), 123.18 s (E25), all consistent
with the single start at 21:59:48.6Z. The 503s came from the switch, not from a
restart. Why the process started at 21:59:48Z is not visible (see Gaps).

### H4: the noise was unhandled exceptions in the shop code (invalidated)

The defect is real: `/products/3` raises `ZeroDivisionError` in `get_product`, at the
line that divides `units_ordered` by `units_in_stock` (E19, E20, E21). But it did not
cause the noise. Before the probes the exception counter had no series at all (E15),
the earlier failures are all marked chaos-injected (E5), and the counter now reads
exactly 2, the two probes (E23). It is recorded as a latent finding.

### H5: the noise was load saturation (invalidated)

User request durations are a few milliseconds at most (for example 0.676 ms in E9),
the 503s were injected with `extra_latency_ms` 0 (E4), and peak RSS is identical in
the first and last scrape (E27, E28). Traffic is a handful of requests.

## Safe next steps

- Ask the outgoing shift whether the chaos toggle at 21:59:52Z was a planned exercise;
  the two calls carry request ids `5a2f799b21d6` and `2789d4b7add3` (E4, E8).
- Keep watching `faultline_chaos_enabled` and the `status="503"` series of
  `http_requests_total`; a change in either means the switch is back on.
- Hand the `/products/3` defect to the owning team with E19 to E21 as the
  reproduction: a read of `shop.py` line 64 and of the product data confirms it.
- Watch `http_exceptions_total` for growth without investigator probes: that would
  show that users reach the zero-stock product, and would turn the latent finding into
  user impact.
- Read the product data for product 4 (null price, E16) together with the order
  handler, to see whether an order for it can succeed.

## Gaps

- **History before 21:59:48Z.** The log starts with the process startup, there is no
  rotated backup, and the counters reset at startup. Noise from before that moment, and
  the reason for the start itself, cannot be seen from this surface.
- **Who toggled chaos.** The log shows a local client and two request ids, no
  identity. `/chaos` is operator surface and was not probed; the "off" state rests on
  the gauge and on the absence of new failures.
- **The order path.** `POST /orders` is outside the read-only surface. Its health
  rests on one successful user order after the window (E10). Product 4's null price
  (E16) may break an order for it; this could not be tested.
- **The lost order.** The access line of the failed `POST /orders` (E6) has no body,
  so it cannot be matched to the later successful order.
- **Small sample.** The whole log holds 16 non-probe requests. "No user-facing
  failures since 21:59:59Z" rests on 5 user requests and 7 successful probes on the
  shop paths; the only failures after the window are the 2 investigator probes of
  `/products/3`.
- **Clock.** `started` and `concluded` come from the request ids of the first and
  last probe. The +02:00 offset is inferred from the session date against the
  telemetry clock; the instants are exact.
- **Tokens.** `usage.tokens` is null: the session could not capture the orchestrator
  totals.

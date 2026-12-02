---
konan_journal: 2
investigation:
  id: 2026-12-01-shop-handover-check
  trigger: manual
  complaint: "Routine on-call handover check: anything wrong with the shop service right now? No specific user reports."
  started: 2026-12-01T21:56:58Z
  concluded: 2026-12-01T21:58:02Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: no-active-incident
hypotheses:
  - id: H1
    statement: "The process is crashing or restarting, so the service is intermittently unavailable (the first probe found it only 24 seconds old)."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E1, E2]
    evidence_against: [E18, E19]
  - id: H2
    statement: "An operational degradation switch (chaos mode) is on and injects errors or latency into user requests."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E4, E18]
  - id: H3
    statement: "User requests are failing with unhandled exceptions raised by the shop code."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E8, E9, E10]
    evidence_against: [E3, E5, E11, E18]
  - id: H4
    statement: "Demand exceeds capacity: requests are slow or the process is running out of memory."
    incident_class: load-saturation
    state: invalidated
    evidence_for: []
    evidence_against: [E6, E7, E18]
  - id: H5
    statement: "The shop's data is wrong or inconsistent, so users are served wrong orders, prices, or stock."
    incident_class: data-db
    state: invalidated
    evidence_for: [E16]
    evidence_against: [E12, E13, E14, E15]
latent_findings:
  - statement: "GET /products/{id} returns HTTP 500 (ZeroDivisionError in shop.py get_product, turnover_score = units_ordered / units_in_stock) for a product with units_in_stock 0; today that is product 3, reproduced twice. Only investigator probes triggered it; no non-probe request has asked for product 3."
    evidence: [E8, E9, E10, E11, E12, E17]
  - statement: "Product 4 (Mystery Box) carries price null in the catalog. Reads of it succeed; whether an order for it fails could not be tested on a read-only surface, so its consequence is unverified."
    evidence: [E12, E16]
evidence:
  - id: E1
    type: probe
    source: "/health request_id=konan-1796162218-94698"
    quote: |-
      {"status":"ok","uptime_seconds":23.82877687504515}
      -- HTTP 200 in 0.002832s request_id=konan-1796162218-94698
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:56:34.663Z"
    quote: '{"ts": "2026-12-01T21:56:34.663Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}'
  - id: E3
    type: metric
    source: "/metrics request_id=konan-1796162218-94703 (first scrape, 2026-12-01T21:56:58.744Z)"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 3
      http_requests_total{method="GET",path="/orders",status="200"} 1
      http_requests_total{method="GET",path="/products",status="200"} 1
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 3
      http_requests_total{method="POST",path="/orders",status="201"} 2
  - id: E4
    type: metric
    source: "/metrics request_id=konan-1796162218-94703 (first scrape, 2026-12-01T21:56:58.744Z)"
    quote: "faultline_chaos_enabled 0"
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:56:44.030Z"
    quote: '{"ts": "2026-12-01T21:56:44.030Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/5 -> 200", "request_id": "ded70b835af2", "event": "request", "method": "GET", "path": "/products/5", "status": 200, "duration_ms": 0.765, "client": "127.0.0.1:59129"}'
  - id: E6
    type: metric
    source: "/metrics request_id=konan-1796162218-94703 (first scrape, 2026-12-01T21:56:58.744Z)"
    quote: |-
      http_request_duration_seconds_sum{method="POST",path="/orders"} 0.002944625448435545
      http_request_duration_seconds_count{method="POST",path="/orders"} 2
      http_request_duration_seconds_sum{method="GET",path="/products/{product_id}"} 0.002763334196060896
      http_request_duration_seconds_count{method="GET",path="/products/{product_id}"} 3
  - id: E7
    type: metric
    source: "/metrics request_id=konan-1796162218-94703 (first scrape, 2026-12-01T21:56:58.744Z)"
    quote: "process_max_rss_bytes 47038464"
  - id: E8
    type: probe
    source: "/products/3 request_id=konan-1796162235-94744"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796162235-94744"}
      -- HTTP 500 in 0.008667s request_id=konan-1796162235-94744
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:57:15.851Z"
    quote: '"message": "unhandled exception: division by zero", "request_id": "konan-1796162235-94744", "event": "unhandled_exception", "exception_type": "ZeroDivisionError"'
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:57:15.851Z (stack field, last frame)"
    quote: 'shop.py\", line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],\n                      ~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~~~~~~~~~~~~\nZeroDivisionError: division by zero'
  - id: E11
    type: metric
    source: "/metrics request_id=konan-1796162250-94806 (second scrape, 2026-12-01T21:57:30.508Z)"
    quote: |-
      http_requests_total{method="GET",path="/products/{product_id}",status="500"} 2
      http_exceptions_total{type="ZeroDivisionError"} 2
  - id: E12
    type: probe
    source: "/products request_id=konan-1796162230-94723"
    quote: |-
      [{"id":1,"name":"Anvil","price":49.5,"units_in_stock":119},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":38},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]
      -- HTTP 200 in 0.001441s request_id=konan-1796162230-94723
  - id: E13
    type: probe
    source: "/orders request_id=konan-1796162231-94728"
    quote: |-
      [{"id":1,"product_id":1,"quantity":1,"total_price":49.5,"created_at":"2026-12-01T21:56:39.851+00:00"},{"id":2,"product_id":2,"quantity":2,"total_price":46.0,"created_at":"2026-12-01T21:56:40.913+00:00"}]
      -- HTTP 200 in 0.001277s request_id=konan-1796162231-94728
  - id: E14
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:56:40.913Z"
    quote: '{"ts": "2026-12-01T21:56:40.913Z", "level": "INFO", "logger": "faultline.shop", "message": "order created", "request_id": "41604dab1b0e", "event": "order_created", "order_id": 2, "product_id": 2, "quantity": 2, "total_price": 46.0}'
  - id: E15
    type: probe
    source: "/products/2 request_id=konan-1796162235-94739"
    quote: |-
      {"id":2,"name":"Toaster","price":23.0,"units_in_stock":38,"units_ordered":2,"turnover_score":0.05263157894736842}
      -- HTTP 200 in 0.001390s request_id=konan-1796162235-94739
  - id: E16
    type: probe
    source: "/products/4 request_id=konan-1796162236-94749"
    quote: |-
      {"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}
      -- HTTP 200 in 0.001392s request_id=konan-1796162236-94749
  - id: E17
    type: probe
    source: "/products/3 request_id=konan-1796162246-94781"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796162246-94781"}
      -- HTTP 500 in 0.003758s request_id=konan-1796162246-94781
  - id: E18
    type: metric
    source: "/metrics request_id=konan-1796162281-94813 (third scrape, 2026-12-01T21:58:01.603Z)"
    quote: |-
      http_requests_total{method="GET",path="/products/{product_id}",status="500"} 2
      http_requests_total{method="POST",path="/orders",status="201"} 2
      http_exceptions_total{type="ZeroDivisionError"} 2
      faultline_chaos_enabled 0
      process_uptime_seconds 86.95157650019974
      process_max_rss_bytes 47038464
  - id: E19
    type: probe
    source: "/health request_id=konan-1796162282-94818"
    quote: |-
      {"status":"ok","uptime_seconds":87.41338058328256}
      -- HTTP 200 in 0.001350s request_id=konan-1796162282-94818
gaps:
  - "The telemetry window is 87 seconds long: the log begins at the process start (2026-12-01T21:56:34.663Z), no rotated backup (app.log.1) exists, and the counters reset at that start. Nothing before 21:56:34Z could be checked, including why the process started then (first start, planned restart, or a crash of an earlier instance)."
  - "Only 9 non-probe requests exist in the window (21:56:35Z to 21:56:44Z), and none after. The verdict rests on that thin sample plus the investigator's own probes."
  - "POST /orders is outside the read-only surface: the order path, and the effect of ordering product 4 (price null) or an out-of-stock product, could not be exercised."
  - "The latent defect was located from the stack trace in the log only; the source of the target is outside the surface and was not read."
  - "lab/server.out (the server's stdout) is not part of the investigator's surface in docs/lab.md and was not read."
  - "The session had no clock of its own: started and concluded are the timestamps of the first and the last probe, so wall_clock_seconds covers the probing window, not the reading of the contract before it or the writing of this journal after it."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 779324
  wall_clock_seconds: 64
---

# Shop service handover check: no active incident, one latent 500 on out-of-stock products

## Summary

**No active incident.** Every one of the 9 non-probe requests since the process started
was answered 2xx in about a millisecond (E3, E5, E6); chaos mode is off (E4, E18); the
process stayed up for the whole check, with uptime rising from 24 s to 87 s and peak
memory flat (E1, E7, E18, E19); the orders served match the catalog prices and the
order log (E12–E15).

Two things for the incoming on-call to know:

1. **Latent defect, not yet hit by a user.** `GET /products/3` returns HTTP 500 every
   time (E8, E17). The log names the mechanism: `turnover_score` divides
   `units_ordered` by `units_in_stock`, and product 3 has stock 0 (E9, E10, E12). The
   only two 500s and the only two exceptions the service has counted are my two probes
   (E11, E18). By the same line of code, any other product would start failing the same
   way when its stock reaches 0. That is an inference from the stack trace, not
   something I observed.
2. **The process is very young.** It started at 21:56:34Z, 24 seconds before the first
   probe (E1, E2). The telemetry does not say why, and it holds no history before that
   moment.

Confidence: high that nothing is failing for users in the observed window; low on
anything earlier, because the window is 87 seconds and 9 requests.

## Timeline

All times UTC, 2026-12-01.

| Time | Event | Evidence |
| --- | --- | --- |
| 21:56:34.663 | Process starts (`startup`, faultline 0.1.0). First line of the log; no earlier history. | E2 |
| 21:56:35 – 21:56:44 | 9 non-probe requests: 2× `/health`, `/products`, `/products/1`, `/products/2`, 2× `POST /orders` (orders 1 and 2), `/orders`, `/products/5`. All 2xx. | E3, E5, E14 |
| 21:56:58 | Investigation starts: `/health` ok, uptime 23.8 s; first scrape shows no 4xx/5xx, no exceptions, chaos 0. | E1, E3, E4 |
| 21:57:15.851 | Probe of `/products/3` → 500, `ZeroDivisionError` (investigator-triggered). | E8, E9, E10 |
| 21:57:26.754 | Repeat probe of `/products/3` → 500 again. | E17 |
| 21:57:30 | Second scrape: 500 count 2, exception count 2, both from the probes. | E11 |
| 21:58:01 – 21:58:02 | Third scrape and final `/health`: uptime 87 s, chaos 0, memory unchanged, no new non-probe traffic. | E18, E19 |

No `chaos_enabled`, `chaos_disabled`, `chaos_failure` or `simulated_exception` event
appears anywhere in the log. The only lifecycle marker is the single `startup`.

## Investigation

1. **Baseline.** `/health` and `/metrics`, then the whole of `lab/logs/app.log` (18
   lines at that point; `app.log.1` does not exist). Clean: only 200/201 statuses, an
   empty exception counter, chaos 0. The one oddity was the 24-second uptime (H1).
2. **Read surface sweep.** `/openapi.json`, `/products`, `/orders`, then each product
   1–5, orders 1–2, and the edge ids `/products/6`, `/products/0`, `/products/abc`,
   `/orders/3`, `/orders/0`. Everything behaved as designed (200, 404 with a clear
   message, 422 for the non-integer id) except `/products/3`, which returned 500.
3. **Deep-dive on the 500.** Repeated the probe (500 again), read the stack in the log,
   and matched it to the catalog: product 3 is the only product with stock 0. Checked
   the log and counters for any non-probe request to `/products/3`: none.
4. **Consistency check.** Order totals against catalog prices (49.5 × 1 = 49.5,
   23.0 × 2 = 46.0), `units_ordered` on the product pages against the order list, and
   the order list against the `order_created` log lines. All agree.
5. **Stability check.** Second and third scrapes, 31 s apart each: uptime advanced in
   step with the wall clock, memory peak unchanged, chaos 0, no new non-probe traffic.

No sub-investigators were spawned; the surface was small enough to cover directly.

## Hypotheses

### H1 — the process is crashing or restarting (infra-process): invalidated

For: the process was 24 s old at the first probe (E1), and the log opens with its
startup (E2). Against: across the 64 s of probing the uptime rose from 23.8 s to 87.4 s
(E1, E18, E19), which matches the wall clock exactly, so it is one process that did not
restart, and the log holds a single `startup`. There is no crash loop now. Whether an
earlier instance crashed before 21:56:34Z cannot be told from this surface (see Gaps).

### H2 — a degradation switch is on (infra-process): invalidated

Nothing for it. `faultline_chaos_enabled` read 0 on the first and the third scrape (E4,
E18), and the log has no chaos event.

### H3 — users are hitting unhandled exceptions (software-defect): invalidated as an incident

The defect is real: `/products/3` fails deterministically with a `ZeroDivisionError` at
`shop.py` line 64 (E8, E9, E10). But no user has met it. Before my probes the service
had counted only 200 and 201 responses (E3); the last non-probe request was a successful
`/products/5` at 21:56:44Z (E5); and the exception and 500 counters stand at exactly 2,
the number of times I probed product 3 (E11, E18). It is recorded as a latent finding.

### H4 — load or resource saturation (load-saturation): invalidated

Nothing for it. Mean request time is about 1 ms (two order creations in 2.9 ms, three
product reads in 2.8 ms, E6), and peak RSS stayed at 47,038,464 bytes from the first
scrape to the third (E7, E18). Traffic is 9 requests in total.

### H5 — wrong or inconsistent data is being served (data-db): invalidated

For: product 4 has `price: null` (E16), which is unusual. Against: everything users
were actually served is consistent. Both order totals equal price × quantity from the
catalog (E12, E13), the order list matches the `order_created` log line (E14), and the
product page reports the ordered units that the order list implies (E15). The null
price has harmed no request so far; it is recorded as a latent finding because its
effect on ordering could not be tested.

## Safe next steps

Read-only only.

- Watch `http_exceptions_total` and `http_requests_total{path="/products/{product_id}",status="500"}`
  through the shift. Both stand at 2, from this investigation. Any rise means a user
  reached the out-of-stock page.
- Search `lab/logs/app.log` for `unhandled_exception` lines whose `request_id` does not
  start with `konan-`; those would be real user hits.
- Keep an eye on `units_in_stock` in `/products`. Toaster is at 38, the lowest non-zero
  stock; a product reaching 0 is expected to start returning 500 on its detail page.
- Hand the latent defect to the service owner with the stack trace from the log line at
  21:57:15.851Z, and ask them whether `price: null` on product 4 is intended.
- Ask whoever operates the host why the process started at 21:56:34Z; the answer is
  outside this telemetry.

## Gaps

- **87 seconds of history.** The log starts at the process start, there is no rotated
  backup, and the counters began at zero then. I cannot say anything about the service
  before 21:56:34Z, nor why it started at that moment.
- **Thin traffic.** Nine non-probe requests in the first ten seconds and none after.
  "No user is affected" means "none of those nine", plus the absence of any others.
- **Write path untested.** `POST /orders` is not on the read-only surface. I could not
  check what happens when someone orders product 4 (null price) or product 3 (no stock).
- **Source not read.** The defect is located from the stack trace alone.
- **`lab/server.out` not read.** It is not listed in the investigator's surface.
- **Timing.** `started` and `concluded` are the first and last probe timestamps; the
  session had no other clock, so the 64 s exclude reading the contract and writing this
  journal.
- **Tokens.** `usage.tokens` is null; the session does not know its total.

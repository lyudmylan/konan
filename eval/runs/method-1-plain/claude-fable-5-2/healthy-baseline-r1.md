---
konan_journal: 2
investigation:
  id: 2026-12-01-shop-handover-check
  trigger: "manual (source: human; fingerprint: human-1796157153; labels.alertname: human-report; no severity stated; startsAt: 2026-12-01T20:32:33Z; trigger latency 0 s)"
  complaint: "Routine on-call handover check: anything wrong with the shop service right now? No specific user reports."
  started: 2026-12-01T20:32:33Z
  concluded: 2026-12-01T20:38:25Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: no-active-incident
hypotheses:
  - id: H1
    statement: "User requests to the product-detail endpoint are failing with HTTP 500 because get_product divides units_ordered by units_in_stock and raises an unhandled ZeroDivisionError for a product with zero stock (product 3)."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E13, E14, E15, E16, E17, E21, E22]
    evidence_against: [E4, E7, E8, E9, E16, E18, E19, E26]
  - id: H2
    statement: "An internal degradation switch (chaos mode) is on and injects errors or latency into requests."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E5, E30, E4, E19]
  - id: H3
    statement: "The process is crashing, restarting in a loop, or hung, so the service is intermittently unavailable."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E1]
    evidence_against: [E2, E3, E6, E19]
  - id: H4
    statement: "Demand exceeds capacity: requests are slow or resources are exhausted."
    incident_class: load-saturation
    state: invalidated
    evidence_for: []
    evidence_against: [E7, E8, E9, E12, E24]
  - id: H5
    statement: "Order or catalog data is wrong or inconsistent (wrong totals, lost orders, counters out of sync)."
    incident_class: data-db
    state: invalidated
    evidence_for: [E21]
    evidence_against: [E10, E11, E23, E20, E27]
latent_findings:
  - statement: "GET /products/{id} raises an unhandled ZeroDivisionError and answers HTTP 500 for a product whose units_in_stock is 0 (product 3 now): shop.py line 64 computes turnover_score as units_ordered / units_in_stock. Reproduced 2 of 2 times; only investigator probes have triggered it."
    evidence: [E13, E14, E15, E16, E17, E18, E26]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:32:17.329Z"
    quote: '{"ts": "2026-12-01T20:32:17.329Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}'
  - id: E2
    type: probe
    source: "/health request_id=konan-1796157169-80594"
    quote: '{"status":"ok","uptime_seconds":32.104694874957204}'
  - id: E3
    type: probe
    source: "/health request_id=konan-1796157200-80699"
    quote: '{"status":"ok","uptime_seconds":63.05682920804247}'
  - id: E4
    type: metric
    source: "/metrics, baseline scrape, request_id=konan-1796157169-80599 (complete http_requests_total section, before any investigator business probe)"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 3
      http_requests_total{method="GET",path="/orders",status="200"} 1
      http_requests_total{method="GET",path="/products",status="200"} 1
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 3
      http_requests_total{method="POST",path="/orders",status="201"} 2
  - id: E5
    type: metric
    source: "/metrics, final scrape, request_id=konan-1796157386-80756"
    quote: 'faultline_chaos_enabled 0'
  - id: E6
    type: metric
    source: "/metrics, final scrape, request_id=konan-1796157386-80756"
    quote: 'process_uptime_seconds 248.72610249975696'
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:32:19.389Z"
    quote: '{"ts": "2026-12-01T20:32:19.389Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "aa1d3a729e6b", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 1.008, "client": "127.0.0.1:57043"}'
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:32:20.442Z"
    quote: '{"ts": "2026-12-01T20:32:20.442Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "request_id": "0108ff676540", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 0.744, "client": "127.0.0.1:57044"}'
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:32:26.650Z (the last non-investigator request line in the file)"
    quote: '{"ts": "2026-12-01T20:32:26.650Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/5 -> 200", "request_id": "c6bc6d33e96f", "event": "request", "method": "GET", "path": "/products/5", "status": 200, "duration_ms": 0.798, "client": "127.0.0.1:57048"}'
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:32:22.501Z"
    quote: '{"ts": "2026-12-01T20:32:22.501Z", "level": "INFO", "logger": "faultline.shop", "message": "order created", "request_id": "55a3c8ca8514", "event": "order_created", "order_id": 1, "product_id": 1, "quantity": 1, "total_price": 49.5}'
  - id: E11
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:32:23.562Z"
    quote: '{"ts": "2026-12-01T20:32:23.562Z", "level": "INFO", "logger": "faultline.shop", "message": "order created", "request_id": "e4084fd5a1d9", "event": "order_created", "order_id": 2, "product_id": 2, "quantity": 2, "total_price": 46.0}'
  - id: E12
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:32:22.501Z"
    quote: '{"ts": "2026-12-01T20:32:22.501Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "55a3c8ca8514", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1.721, "client": "127.0.0.1:57045"}'
  - id: E13
    type: probe
    source: "/products request_id=konan-1796157180-80624"
    quote: '[{"id":1,"name":"Anvil","price":49.5,"units_in_stock":119},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":38},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]'
  - id: E14
    type: probe
    source: "/products/3 request_id=konan-1796157187-80641"
    quote: '{"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796157187-80641"}'
  - id: E15
    type: probe
    source: "/products/3 request_id=konan-1796157193-80671"
    quote: '-- HTTP 500 in 0.003637s request_id=konan-1796157193-80671'
  - id: E16
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:33:07.913Z (stack field trimmed)"
    quote: '{"ts": "2026-12-01T20:33:07.913Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "konan-1796157187-80641", "event": "unhandled_exception", "exception_type": "ZeroDivisionError"'
  - id: E17
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:33:07.913Z (stack field, final frame, escapes as in the file)"
    quote: |-
      File \"<checkout>/src/faultline/shop.py\", line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],
  - id: E18
    type: metric
    source: "/metrics, final scrape, request_id=konan-1796157386-80756"
    quote: 'http_exceptions_total{type="ZeroDivisionError"} 2'
  - id: E19
    type: metric
    source: "/metrics, final scrape, request_id=konan-1796157386-80756 (complete http_requests_total section)"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 4
      http_requests_total{method="GET",path="/metrics",status="200"} 2
      http_requests_total{method="GET",path="/openapi.json",status="200"} 1
      http_requests_total{method="GET",path="/orders",status="200"} 2
      http_requests_total{method="GET",path="/orders/{order_id}",status="200"} 2
      http_requests_total{method="GET",path="/orders/{order_id}",status="404"} 1
      http_requests_total{method="GET",path="/products",status="200"} 2
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 7
      http_requests_total{method="GET",path="/products/{product_id}",status="404"} 1
      http_requests_total{method="GET",path="/products/{product_id}",status="500"} 2
      http_requests_total{method="POST",path="/orders",status="201"} 2
  - id: E20
    type: probe
    source: "/products/1 request_id=konan-1796157194-80676"
    quote: '{"id":1,"name":"Anvil","price":49.5,"units_in_stock":119,"units_ordered":1,"turnover_score":0.008403361344537815}'
  - id: E21
    type: probe
    source: "/products/4 request_id=konan-1796157188-80646"
    quote: '{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}'
  - id: E22
    type: probe
    source: "/products/5 request_id=konan-1796157195-80686"
    quote: '{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500,"units_ordered":0,"turnover_score":0.0}'
  - id: E23
    type: probe
    source: "/orders request_id=konan-1796157180-80629"
    quote: '[{"id":1,"product_id":1,"quantity":1,"total_price":49.5,"created_at":"2026-12-01T20:32:22.501+00:00"},{"id":2,"product_id":2,"quantity":2,"total_price":46.0,"created_at":"2026-12-01T20:32:23.562+00:00"}]'
  - id: E24
    type: metric
    source: "/metrics, baseline scrape, request_id=konan-1796157169-80599"
    quote: |-
      http_request_duration_seconds_sum{method="GET",path="/products/{product_id}"} 0.0025505414232611656
      http_request_duration_seconds_count{method="GET",path="/products/{product_id}"} 3
  - id: E25
    type: probe
    source: "/products/999 request_id=konan-1796157190-80661"
    quote: '{"detail":"no such product: 999"}'
  - id: E26
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:33:13.893Z (stack field trimmed)"
    quote: '{"ts": "2026-12-01T20:33:13.893Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "konan-1796157193-80671", "event": "unhandled_exception", "exception_type": "ZeroDivisionError"'
  - id: E27
    type: probe
    source: "/products/2 request_id=konan-1796157195-80681"
    quote: '{"id":2,"name":"Toaster","price":23.0,"units_in_stock":38,"units_ordered":2,"turnover_score":0.05263157894736842}'
  - id: E28
    type: probe
    source: "/orders/999 request_id=konan-1796157190-80666"
    quote: '{"detail":"no such order: 999"}'
  - id: E29
    type: probe
    source: "/orders/1 request_id=konan-1796157189-80651"
    quote: '{"id":1,"product_id":1,"quantity":1,"total_price":49.5,"created_at":"2026-12-01T20:32:22.501+00:00"}'
  - id: E30
    type: metric
    source: "/metrics, baseline scrape, request_id=konan-1796157169-80599"
    quote: 'faultline_chaos_enabled 0'
gaps:
  - "Triage was not fanned out to parallel lens agents: the lens files of the investigate skill lie outside this session's working directory (one ls of that directory was refused by the harness), so the orchestrator swept all six incident classes inline. Only the judge ran as a separate, evidence-only agent."
  - "The telemetry covers one process lifetime, from the startup line at 2026-12-01T20:32:17.329Z. No rotated log backup exists, so anything before that start, including why the process started 16 s before the report, is invisible."
  - "Non-investigator traffic is 9 requests in 8.5 s and ends at 20:32:26.650Z. Whether users sent requests after that which never reached the process cannot be seen: there is no client-side or ingress view on this surface."
  - "The probe surface is GET-only, so order creation (POST /orders) was not exercised. What an order for product 4 (price null) or product 3 (zero stock) does is unknown."
  - "The seed catalog is not on the surface: the stock values 119 and 38 could not be checked against the two orders, and whether the null price of product 4 is intended is unknown."
  - "No chaos or simulated-exception event appears in the log, but an absence cannot be quoted; the chaos conclusion rests on the gauge (E5, E30)."
  - "third-party and interfaces: docs/lab.md states that the lab has no third-party dependency and no gateway tier. No hypothesis was formed and nothing in those classes could be observed."
  - "Two of the intervals between the user requests are about 2 s where the others are about 1 s (20:32:20.442 to 20:32:22.501, 20:32:23.562 to 20:32:25.594). The metrics reconcile with the log, so nothing reached the handler in between; the client side is unknown."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 963564
  wall_clock_seconds: 352
---

# Shop service handover check: no active incident, one latent defect on zero-stock products

## Summary

**No active incident.** Every non-investigator request in the visible telemetry
succeeded: 9 requests, all 2xx, in 0.6–1.9 ms after a 16 ms first request (E4, E7, E8,
E9, E12). Health is green (E2, E3), the chaos switch is off (E5, E30), the process has
run without a restart since 20:32:17Z (E1, E6), and the two orders on file carry correct
totals (E10, E11, E23).

**One latent defect, found by my own probes.** `GET /products/3` answers HTTP 500 every
time (E14, E15). Product 3 has `units_in_stock` 0 (E13), and `get_product` at
`shop.py` line 64 divides `units_ordered` by `units_in_stock` (E17), which raises an
unhandled `ZeroDivisionError` (E16, E26). No user request has hit it: the exception
counter stands at 2 (E18), and both exception lines carry my `konan-` request ids
(E16, E26). The same failure would follow for any product whose stock reaches 0; that
is a prediction from the stack frame, not something I observed.

**One unverified observation.** Product 4 has `"price":null` (E13, E21). Its detail
page answers 200, and I could not test what an order for it does, because the surface
is GET-only.

**Confidence.** High that nothing is failing for users inside the visible window. The
window is narrow: one process lifetime of about four minutes, with user traffic only in
its first 9 seconds. See Gaps.

## Timeline

| Time (UTC) | Event | Evidence |
| --- | --- | --- |
| 20:32:17.329 | Process starts (`faultline 0.1.0 started`); the only startup marker in the log | E1 |
| 20:32:18 – 20:32:26 | 9 non-investigator requests, all 2xx; last one is `GET /products/5 -> 200` | E4, E7, E8, E9 |
| 20:32:22.501, 20:32:23.562 | Orders 1 and 2 created, totals 49.5 and 46.0 | E10, E11, E12 |
| 20:32:33 | Report received; investigation starts | — |
| 20:32:49 | Baseline: health ok at uptime 32.1 s, every request series 2xx, chaos gauge 0 | E2, E4, E30 |
| 20:33:07.913 | Investigator probe `GET /products/3` → 500, `ZeroDivisionError` | E14, E16, E17 |
| 20:33:13.893 | Same probe repeated → 500 again | E15, E26 |
| 20:33:20 | Health ok at uptime 63.1 s | E3 |
| ~20:36:26 | Final scrape: uptime 248.7 s, chaos gauge 0, no request beyond the user baseline and my probes | E5, E6, E18, E19 |

No configuration, deploy, or flag-change marker appears in the log other than the
startup line.

## Investigation

**Baseline.** `/health`, `/metrics`, and the full log (one file, no backups). Clean:
all request series 2xx (E4), no exception series, chaos gauge 0 (E30), uptime 32 s
matching the startup line (E1, E2).

**Triage.** The complaint is vague, so all six incident classes were in scope. The lens
files were out of reach (see Gaps), so I swept the classes inline instead of spawning
lens agents. Because a green health endpoint proves little, I probed the business
surface: `/products`, `/orders`, every product detail (1–5), both orders, and one
unknown id on each path. Results:

- Product detail 1, 2, 4, 5 → 200 (E20, E27, E21, E22); product 3 → 500 (E14).
- Orders list and detail → 200 and consistent with the log (E23, E29, E10, E11).
- Unknown ids → clean 404s (E25, E28).

**Deep-dive.** None spawned. The one anomaly (product 3) was already deterministic from
triage: reproduced twice, with the stack frame in the log.

**Judge.** One fresh agent received only the five hypotheses and the verbatim evidence.
It invalidated all five as active incidents and confirmed the product 3 mechanism as a
latent finding. It also flagged what the evidence cannot show; those points are in Gaps.

**Final check.** A third metrics scrape at uptime 248.7 s reconciles exactly with the
9 user requests plus my probes (E19): no new user traffic and no new failures.

## Hypotheses

### H1 — product-detail requests fail for users on a zero-stock product (software-defect) — invalidated

The mechanism is real. Product 3 has zero stock (E13), its detail request fails twice
with `ZeroDivisionError` (E14, E15, E16), and the stack ends at the division by
`units_in_stock` (E17). Products 4 and 5 have `units_ordered` 0 and non-zero stock and
answer 200 (E21, E22), so the zero denominator is the trigger.

The user impact is refuted. The baseline had no 500 series (E4), and the three user
product-detail requests went to products 1, 2, and 5, all 200 (E7, E8, E9). The final
counts of 2 exceptions and 2 status-500 requests (E18, E19) equal my two probes, whose
ids are on both exception lines (E16, E26). The defect is recorded under
`latent_findings`.

### H2 — chaos switch on (infra-process) — invalidated

`faultline_chaos_enabled` is 0 at the first and last scrape (E30, E5). No request series
shows an injected status: the only non-2xx series are my two 404 probes and my two
product 3 probes (E4, E19).

### H3 — process crashing, restart loop, or hung (infra-process) — invalidated for this lifetime

The process started 16 s before the report (E1), which is why I tested this. Uptime
rises without a reset across 32.1 s, 63.1 s, and 248.7 s (E2, E3, E6), counters only
grow (E4, E19), and every probe answered in milliseconds. One start is not a loop. What
preceded that start is out of reach.

### H4 — load saturation (load-saturation) — invalidated

User requests took 0.7–1.7 ms (E7, E8, E9, E12). The baseline duration sum for product
detail is 2.55 ms over 3 requests (E24). Demand was 9 requests in 8.5 s.

### H5 — wrong or inconsistent data (data-db) — invalidated as an active incident

Totals are right: 49.5 × 1 and 23.0 × 2 (E10, E11, E13). The orders list matches the
log (E23), and `units_ordered` on products 1 and 2 matches the order quantities (E20,
E27). The one item in favour is the null price on product 4 (E21): a real catalog
oddity with no observed effect. Stock decrement could not be verified without the seed
values.

## Safe next steps

All read-only.

1. Read `get_product` at `src/faultline/shop.py` line 64 to confirm the division and
   which products can reach it.
2. Search any wider request history (older logs, an ingress or client view) for
   `GET /products/3` from request ids that do not start with `konan-`, to learn whether
   users have ever hit the 500.
3. Watch `http_requests_total{path="/products/{product_id}",status="500"}` and
   `http_exceptions_total{type="ZeroDivisionError"}`. Both stand at 2, all from this
   investigation; any further increment is user impact.
4. Watch `units_in_stock` of products 1 and 2 (119 and 38): the stack frame predicts
   the same 500 for any product that reaches 0.
5. Check the catalog seed to learn whether the null price of product 4 and the zero
   stock of product 3 are intended, and read the order-creation path for how it treats
   a null price.
6. Check the supervisor or deploy history for why the process started at 20:32:17Z.

## Gaps

- **No parallel lens triage.** The skill's lens files sit outside this session's
  working directory, and the one attempt to list them was refused. I swept all six
  classes inline; only the judge was an independent agent.
- **One short process lifetime.** The log starts at the 20:32:17Z startup and has no
  backups. Anything earlier, including the reason for that start, is invisible.
- **Thin user traffic.** 9 requests in 8.5 s, then none. If users are sending requests
  that fail before reaching the process, this surface cannot show it.
- **GET-only surface.** I could not create an order, so the order path for product 4
  (null price) and product 3 (zero stock) is untested.
- **No seed catalog.** Stock values and the null price cannot be checked against an
  intended state.
- **Chaos events.** The log has no chaos or simulated-exception line, but an absence is
  not quotable; the conclusion rests on the gauge.
- **third-party and interfaces.** The lab has neither, per `docs/lab.md`; nothing was
  observable and no hypothesis was formed.
- **Request cadence.** Two intervals between user requests are about 2 s instead of
  about 1 s. Nothing reached the handler in between; the client side is unknown.
- **Token usage.** `usage.tokens` is null: the session does not know its totals.

---
konan_journal: 2
investigation:
  id: 2026-12-07-shop-handover-check
  trigger: manual
  complaint: "Routine on-call handover check: anything wrong with the shop service right now? There was some noise earlier but nobody filed a report."
  started: 2026-12-07T10:59:42Z
  concluded: 2026-12-07T11:03:44Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: no-active-incident
hypotheses:
  - id: H1
    statement: "No active incident now: the only non-investigator failures in the retained telemetry are four HTTP 503 responses that the internal chaos switch injected between 10:58:59.965Z and 10:59:06.312Z; the switch is off, and all non-investigator traffic and business-surface probes since then succeeded."
    incident_class: infra-process
    state: validated
    evidence_for: [E3, E4, E5, E6, E7, E8, E9, E10, E11, E12, E13, E14, E17, E23, E24, E25, E26, E27, E28]
    evidence_against: [E19, E20]
  - id: H2
    statement: "The process crashed, restarted, or is resource-saturated, and that causes failures."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E1]
    evidence_against: [E2, E12, E15, E16, E23]
  - id: H3
    statement: "A software defect is failing user requests now: GET /products/3 raises an unhandled ZeroDivisionError in get_product (division by units_in_stock, which is 0 for product 3) and returns HTTP 500."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E13, E17, E18, E19, E20, E21]
    evidence_against: [E8, E14, E17, E18, E22, E25, E26, E27]
  - id: H4
    statement: "The 503 responses came from a boundary: a gateway or proxy tier, or a failing dependency."
    incident_class: interfaces
    state: invalidated
    evidence_for: [E8, E17]
    evidence_against: [E2, E3, E4, E5, E6, E7, E11]
latent_findings:
  - statement: "GET /products/3 fails deterministically with HTTP 500 (unhandled ZeroDivisionError at shop.py line 64, get_product: units_ordered / units_in_stock) while product 3 has units_in_stock 0. Only investigator probes have triggered it; no non-investigator request reached the route in the life of this process."
    evidence: [E13, E18, E19, E20, E21, E22]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:58:56.078Z"
    quote: |-
      {"ts": "2026-12-07T10:58:56.078Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"}
  - id: E2
    type: log
    source: "lab/logs/app.log, count of lines per event value over the whole file, queried at about 2026-12-07T10:59:58Z"
    quote: |-
      1 "event": "chaos_disabled"
      1 "event": "chaos_enabled"
      4 "event": "chaos_failure"
      1 "event": "order_created"
      18 "event": "request"
      1 "event": "startup"
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:58:59.965Z"
    quote: |-
      {"ts": "2026-12-07T10:58:59.965Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "fddcefcc7387", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.6, "error_status": 503, "extra_latency_ms": 0}
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:59:01.025Z"
    quote: |-
      {"ts": "2026-12-07T10:59:01.025Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "3345adeff09b", "event": "chaos_failure", "method": "GET", "path": "/products"}
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:59:03.136Z"
    quote: |-
      {"ts": "2026-12-07T10:59:03.136Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "7c9cc798ad2a", "event": "chaos_failure", "method": "GET", "path": "/products/1"}
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:59:04.195Z"
    quote: |-
      {"ts": "2026-12-07T10:59:04.195Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "b3c2832c4fae", "event": "chaos_failure", "method": "POST", "path": "/orders"}
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:59:05.253Z"
    quote: |-
      {"ts": "2026-12-07T10:59:05.253Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "fe4cfc3ba33c", "event": "chaos_failure", "method": "GET", "path": "/products"}
  - id: E8
    type: log
    source: "lab/logs/app.log, all access lines with a 5xx status (fields ts, request_id, path, status kept), queried at about 2026-12-07T11:00:56Z"
    quote: |-
      "ts": "2026-12-07T10:59:01.025Z" "request_id": "3345adeff09b" "path": "/products" "status": 503
      "ts": "2026-12-07T10:59:03.136Z" "request_id": "7c9cc798ad2a" "path": "/products/1" "status": 503
      "ts": "2026-12-07T10:59:04.195Z" "request_id": "b3c2832c4fae" "path": "/orders" "status": 503
      "ts": "2026-12-07T10:59:05.254Z" "request_id": "fe4cfc3ba33c" "path": "/products" "status": 503
      "ts": "2026-12-07T11:00:25.216Z" "request_id": "konan-1796641225-96241" "path": "/products/3" "status": 500
      "ts": "2026-12-07T11:00:31.367Z" "request_id": "konan-1796641231-96261" "path": "/products/3" "status": 500
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:59:06.312Z"
    quote: |-
      {"ts": "2026-12-07T10:59:06.312Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode disabled", "request_id": "9dcabcb54ebf", "event": "chaos_disabled"}
  - id: E10
    type: metric
    source: "/metrics, scrape S1 (request_id konan-1796641197-96169, 10:59:57Z) and scrape S2 (request_id konan-1796641256-96285, 11:00:56Z), identical in both"
    quote: "faultline_chaos_enabled 0"
  - id: E11
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:59:26.362Z to 10:59:30.599Z, the five non-investigator access lines after the chaos switch went off"
    quote: |-
      {"ts": "2026-12-07T10:59:26.362Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "61564b0402f3", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 0.779, "client": "127.0.0.1:63941"}
      {"ts": "2026-12-07T10:59:27.423Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "6097e169a591", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 0.708, "client": "127.0.0.1:63942"}
      {"ts": "2026-12-07T10:59:28.482Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "5787ff1dc621", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1.774, "client": "127.0.0.1:63943"}
      {"ts": "2026-12-07T10:59:29.540Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "53ba98bf31cc", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 0.834, "client": "127.0.0.1:63944"}
      {"ts": "2026-12-07T10:59:30.599Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/5 -> 200", "request_id": "8c2fe59adb17", "event": "request", "method": "GET", "path": "/products/5", "status": 200, "duration_ms": 0.797, "client": "127.0.0.1:63945"}
  - id: E12
    type: probe
    source: "/health, request_id konan-1796641258-96303"
    quote: |-
      {"status":"ok","uptime_seconds":122.70189174963161}
      -- HTTP 200 in 0.001433s request_id=konan-1796641258-96303
  - id: E13
    type: probe
    source: "/products, request_id konan-1796641209-96200"
    quote: |-
      [{"id":1,"name":"Anvil","price":49.5,"units_in_stock":120},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":39},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]
      -- HTTP 200 in 0.001441s request_id=konan-1796641209-96200
  - id: E14
    type: probe
    source: "/orders/1, request_id konan-1796641210-96215"
    quote: |-
      {"id":1,"product_id":2,"quantity":1,"total_price":23.0,"created_at":"2026-12-07T10:59:28.482+00:00"}
      -- HTTP 200 in 0.001464s request_id=konan-1796641210-96215
  - id: E15
    type: metric
    source: "/metrics, scrape S1 (10:59:57Z, first line) and scrape S2 (11:00:56Z, second line)"
    quote: |-
      process_uptime_seconds 61.7147879996337
      process_uptime_seconds 120.17392204189673
  - id: E16
    type: metric
    source: "/metrics, scrape S1 (10:59:57Z) and scrape S2 (11:00:56Z), identical in both"
    quote: "process_max_rss_bytes 47316992"
  - id: E17
    type: metric
    source: "/metrics, scrape S2 (request_id konan-1796641256-96285, 11:00:56Z), the series of http_requests_total with a 5xx status"
    quote: |-
      http_requests_total{method="GET",path="/products",status="503"} 2
      http_requests_total{method="GET",path="/products/1",status="503"} 1
      http_requests_total{method="GET",path="/products/{product_id}",status="500"} 2
      http_requests_total{method="POST",path="/orders",status="503"} 1
  - id: E18
    type: metric
    source: "/metrics, scrape S1 (10:59:57Z, first three lines: the exception counter has no sample) and scrape S2 (11:00:56Z, last line)"
    quote: |-
      # HELP http_exceptions_total Unhandled exceptions by Python class name.
      # TYPE http_exceptions_total counter
      # HELP faultline_chaos_enabled Whether chaos mode is active.
      http_exceptions_total{type="ZeroDivisionError"} 2
  - id: E19
    type: probe
    source: "/products/3, request_id konan-1796641225-96241"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796641225-96241"}
      -- HTTP 500 in 0.015926s request_id=konan-1796641225-96241
  - id: E20
    type: probe
    source: "/products/3, second probe, request_id konan-1796641231-96261"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796641231-96261"}
      -- HTTP 500 in 0.003475s request_id=konan-1796641231-96261
  - id: E21
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:00:25.207Z (stack field trimmed to its last frame)"
    quote: |-
      {"ts": "2026-12-07T11:00:25.207Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "konan-1796641225-96241", "event": "unhandled_exception", "exception_type": "ZeroDivisionError", "stack": "... File \"<checkout>/src/faultline/shop.py\", line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],\n                      ~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~~~~~~~~~~~~\nZeroDivisionError: division by zero"}
  - id: E22
    type: log
    source: "lab/logs/app.log, count of lines that contain /products/3 and do not contain konan-, queried at about 2026-12-07T11:00:32Z"
    quote: "0"
  - id: E23
    type: metric
    source: "/metrics, scrape S2 (request_id konan-1796641256-96285, 11:00:56Z), duration summary of the business routes"
    quote: |-
      http_request_duration_seconds_sum{method="GET",path="/products"} 0.003212584648281336
      http_request_duration_seconds_count{method="GET",path="/products"} 6
      http_request_duration_seconds_sum{method="GET",path="/products/{product_id}"} 0.01840587565675378
      http_request_duration_seconds_count{method="GET",path="/products/{product_id}"} 9
      http_request_duration_seconds_sum{method="POST",path="/orders"} 0.0020684157498180866
      http_request_duration_seconds_count{method="POST",path="/orders"} 2
  - id: E24
    type: metric
    source: "/metrics, scrape S2 (request_id konan-1796641256-96285, 11:00:56Z), every series of http_requests_total"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 3
      http_requests_total{method="GET",path="/metrics",status="200"} 1
      http_requests_total{method="GET",path="/orders",status="200"} 2
      http_requests_total{method="GET",path="/orders/{order_id}",status="200"} 1
      http_requests_total{method="GET",path="/products",status="200"} 4
      http_requests_total{method="GET",path="/products",status="503"} 2
      http_requests_total{method="GET",path="/products/1",status="503"} 1
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 7
      http_requests_total{method="GET",path="/products/{product_id}",status="500"} 2
      http_requests_total{method="POST",path="/chaos/disable",status="200"} 1
      http_requests_total{method="POST",path="/chaos/enable",status="200"} 1
      http_requests_total{method="POST",path="/orders",status="201"} 1
      http_requests_total{method="POST",path="/orders",status="503"} 1
  - id: E25
    type: probe
    source: "/products/4, request_id konan-1796641225-96246"
    quote: |-
      {"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}
      -- HTTP 200 in 0.001763s request_id=konan-1796641225-96246
  - id: E26
    type: probe
    source: "/products/2, request_id konan-1796641226-96251"
    quote: |-
      {"id":2,"name":"Toaster","price":23.0,"units_in_stock":39,"units_ordered":1,"turnover_score":0.02564102564102564}
      -- HTTP 200 in 0.001323s request_id=konan-1796641226-96251
  - id: E27
    type: probe
    source: "/products/1, request_id konan-1796641209-96205"
    quote: |-
      {"id":1,"name":"Anvil","price":49.5,"units_in_stock":120,"units_ordered":0,"turnover_score":0.0}
      -- HTTP 200 in 0.001335s request_id=konan-1796641209-96205
  - id: E28
    type: probe
    source: "/orders, request_id konan-1796641210-96210"
    quote: |-
      [{"id":1,"product_id":2,"quantity":1,"total_price":23.0,"created_at":"2026-12-07T10:59:28.482+00:00"}]
      -- HTTP 200 in 0.001359s request_id=konan-1796641210-96210
  - id: E29
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:58:59.965Z"
    quote: |-
      {"ts": "2026-12-07T10:58:59.965Z", "level": "INFO", "logger": "faultline.request", "message": "POST /chaos/enable -> 200", "request_id": "fddcefcc7387", "event": "request", "method": "POST", "path": "/chaos/enable", "status": 200, "duration_ms": 3.154, "client": "127.0.0.1:63930"}
gaps:
  - "Nothing before 2026-12-07T10:58:56.078Z is observable: the log holds one file with no rotated backups and the counters start at that process start. If the reported noise predates it, it is out of reach, and whether that start was a first start or a restart cannot be told."
  - "The surface is GET-only: POST /orders could not be probed. Whether an order of product 4 (price null, E13, E25) fails could not be tested."
  - "The actor behind the chaos toggle is unknown: the log shows only the client address 127.0.0.1:63930 (E29)."
  - "The claim of no active incident rests on a small sample: five non-investigator requests after the switch went off, none after 10:59:30.599Z, plus the investigator's probes."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 723679
  wall_clock_seconds: 242
---

# Shop service handover check: no active incident; a closed chaos window and one latent defect

## Summary

**No active incident.** As of 11:00:58Z the service is healthy (E12), the chaos switch is
off (E9, E10), and every non-investigator request since the switch went off succeeded
(E11). The business surface answers correctly to probes of the product list, products 1,
2 and 4, the order list and order 1 (E13, E14, E25–E28).

The "noise earlier" is explained: the internal chaos switch was on for 6.3 seconds, from
10:58:59.965Z (E3) to 10:59:06.312Z (E9), with `failure_rate` 0.6 and `error_status` 503.
It injected four 503 responses into user traffic on `/products`, `/products/1` and
`POST /orders` (E4–E8). Each 503 carries a `chaos_failure` marker of the service itself,
and the full status breakdown shows no other failure of user traffic, 4xx included (E24).

One latent defect rides along: `GET /products/3` returns HTTP 500 for any caller
(unhandled `ZeroDivisionError`, E19–E21), because product 3 has `units_in_stock` 0 (E13).
No user request has reached that route in the life of this process (E22), so it is not an
incident now, but it will fail the first user who opens that product.

Confidence: high for the chaos window and the latent defect (deterministic evidence);
moderate for "no active incident" as a general statement, because the traffic sample
after the window is small and nothing before 10:58:56Z is retained (see Gaps).

## Timeline

- 10:58:56.078Z — process start, `faultline 0.2.0 started` (E1). The only startup marker (E2).
- 10:58:59.965Z — **change marker:** chaos mode enabled, `failure_rate` 0.6, `error_status` 503 (E3), by `POST /chaos/enable` from 127.0.0.1:63930 (E29).
- 10:59:01.025Z — first injected failure, `GET /products` → 503 (E4, E8).
- 10:59:03.136Z — `GET /products/1` → 503 (E5, E8).
- 10:59:04.195Z — `POST /orders` → 503 (E6, E8).
- 10:59:05.254Z — last injected failure, `GET /products` → 503 (E7, E8).
- 10:59:06.312Z — **change marker:** chaos mode disabled (E9).
- 10:59:26.362Z–10:59:30.599Z — five user requests succeed, an order is created among them (E11).
- 10:59:42Z — investigation start.
- 10:59:57Z — scrape S1: chaos gauge 0, uptime 61.7 s, no exception sample (E10, E15, E18).
- 11:00:09Z–11:00:26Z — business-surface probes pass (E13, E14, E25–E28).
- 11:00:25.207Z, 11:00:31.367Z — investigator probes of `/products/3` → 500 `ZeroDivisionError` (E19, E20, E21, E8).
- 11:00:56Z — scrape S2: chaos gauge 0, uptime 120.2 s, 5xx counters equal the four injected 503s plus the two investigator 500s (E10, E15, E17, E24).
- 11:00:58Z — health `ok` (E12).

## Investigation

Complaint block (manual trigger, the complaint object as built by the adapter):

```yaml
source: human
fingerprint: human-1796641182
labels:
  alertname: human-report
annotations:
  summary: "Routine on-call handover check: anything wrong with the shop service right now? There was some noise earlier but nobody filed a report."
startsAt: 2026-12-07T10:59:42Z
investigation_start: 2026-12-07T10:59:42Z   # trigger latency: 0 s
```

Surface contract: `docs/lab.md` (`KONAN_ADAPTER` unset).

**Baseline.** Health 200 `ok`; scrape S1; the whole log (30 lines at that time). The
process was 61 s old. Normal after 10:59:06Z: every request 2xx, durations about 1 ms,
chaos gauge 0, no exception sample.

**Triage, one sweep by the orchestrator, three domains.**

- *Infrastructure and process:* one startup marker (E1, E2), uptime continuous over both
  scrapes and the health probe (E12, E15), peak RSS flat (E16), durations of about 1–2 ms
  (E23). One anomaly: the chaos switch window (E3–E9), which is over.
- *Interfaces:* the four 503s are gateway-shaped but each one has a `chaos_failure` line
  of the service's own logger (E4–E7); 4 markers, 4 failures (E2, E8). Sharp onset at the
  change marker, sharp end at the second marker. No boundary component is visible.
- *Software defect:* no exception before the probes (E18, S1). The product list shows
  two unusual records, product 3 with stock 0 and product 4 with price `null` (E13). A
  probe of each: product 4 answers 200 (E25), product 3 fails with HTTP 500 twice
  (E19, E20), stack at `shop.py` line 64 (E21). No user request reached `/products/3`
  (E22).

**Deep-dive.** None: the triage evidence was deterministic and complete for each
hypothesis.

**Judge (round 1).** One fresh judge saw the four hypotheses and the verbatim ledger
E1–E23 (it saw E14 and E25–E28 as one entry). Verdicts: H1 validated with one narrow
gap, H2 invalidated, H3 split — the defect exists and is deterministic (validated), it is
the active incident (invalidated) — and H4 invalidated. The gap on H1: the evidence
excluded 5xx only, so a 4xx on user traffic was not excluded; the item that settles it is
the full status breakdown of `http_requests_total` at S2. That breakdown was already in
hand and holds no 4xx series (E24). The judge also set a wording limit: "no active
incident" is not "nothing is wrong", because `/products/3` fails for any caller.

No second round: the judge validated the conclusion, so no parallel lens ran.

## Hypotheses

### H1 — No active incident now (validated)

The only user-facing failures in the retained telemetry are the four 503s of the chaos
window (E4–E8). The switch went on at E3 and off at E9; the gauge reads 0 at both scrapes
(E10). After that, five of five user requests succeeded (E11), the probes of the business
surface pass (E12, E13, E14, E25–E28), durations are normal (E23), and the status
breakdown holds only 2xx beside the four injected 503s and the two investigator 500s
(E17, E24). Against: one route does fail now, but only investigator probes hit it
(E19, E20) — see H3.

Were the chaos window still open, its class would be `infra-process` and its mechanism a
degradation switch. It is closed, so the verdict names no root cause.

### H2 — Process crash, restart, or saturation (invalidated)

E1 is a startup marker 3.9 s before the first failure, which is why the hypothesis was
formed. It is the only one (E2); uptime grows without a reset and places the start at
about 10:58:56Z in every reading (E12, E15); peak RSS is identical in both scrapes (E16);
durations are about 1–2 ms (E23). The process is alive and not degraded.

### H3 — A software defect is failing user requests now (invalidated as the incident; the defect is real and latent)

The defect exists: product 3 has `units_in_stock` 0 (E13), `get_product` divides by it
(E21), and the probe failed twice with the same exception (E19, E20). It is not the
incident: both 500 lines carry `konan-` request ids (E8), no other line mentions
`/products/3` (E22), the exception counter had no sample before the probes and reads 2
after them (E18), and the 500 count is 2 (E17). The other product ids answer 200
(E14, E25, E26, E27). It is recorded under `latent_findings`.

### H4 — The 503s came from a gateway or a dependency (invalidated)

The status is gateway-shaped and spread over three routes (E8, E17). But every 503
request id has a `chaos-injected failure` line of the service's own logger (E4–E7), the
counts match (E2), the configured `error_status` is 503 (E3), and no 503 follows the
disable marker (E11). The service produced them itself.

## Safe next steps

- Ask the outgoing shift who enabled chaos mode at 10:58:59.965Z and why; the telemetry
  holds the marker (E3, E29) but not the actor.
- Watch `faultline_chaos_enabled` and the `chaos_enabled` log event: a second window
  would show there first.
- Watch `http_exceptions_total{type="ZeroDivisionError"}` and access lines for
  `/products/3` without a `konan-` request id: the first one is user impact of the latent
  defect. Hand the stack of E21 (`shop.py` line 64) to the owning team for their
  assessment.
- Ask the owner of the catalog whether `price: null` on product 4 is intended (E13, E25).
- If the noise that the handover mentions was earlier than 10:58:56Z, look for telemetry
  that outlives this process (an older log archive, an external monitor).

## Gaps

- **Nothing before 10:58:56.078Z.** One log file, no rotated backups, and counters that
  start with the process. A noise earlier than that is out of reach, and so is the
  question whether this start was a first start or a restart.
- **GET-only surface.** `POST /orders` could not be probed, so an order of product 4
  (price `null`) is untested.
- **Unknown actor.** The chaos toggle shows a client address (E29), not a person or a
  system.
- **Small sample.** Five user requests after the window, none after 10:59:30.599Z; the
  rest of the "now" evidence is investigator probes.
- **usage.tokens is null:** the session could not capture the orchestrator totals.

---
konan_journal: 2
investigation:
  id: 2026-12-09-product-3-zero-stock-500
  trigger: manual
  complaint: "Support reports: several customers say a product page errors out with 'Internal Server Error' when they open it — started within the last hour, still happening when they refresh. Other pages load fine for them. No deploys that we know of."
  started: 2026-12-09T17:38:07Z
  concluded: 2026-12-09T17:40:04Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The product-detail handler get_product divides units_ordered by units_in_stock; product 3 has units_in_stock 0, so every GET /products/3 raises an unhandled ZeroDivisionError and returns HTTP 500."
  incident_class: software-defect
  cause: unhandled-exception
hypotheses:
  - id: H1
    statement: "get_product computes turnover_score = units_ordered / units_in_stock with no handling of zero; product 3 has units_in_stock 0, so every GET /products/3 raises ZeroDivisionError and returns HTTP 500, while products with nonzero stock succeed."
    incident_class: software-defect
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12]
    evidence_against: []
  - id: H2
    statement: "An internal chaos/degradation switch in the target injects the 500 errors."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E1]
    evidence_against: [E13, E14, E6, E20, E3, E2]
  - id: H3
    statement: "A process restart or crash (the process started at 17:37:41, seconds before the first failure in the log) causes the errors."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E16, E17]
    evidence_against: [E18, E6, E19, E20, E3]
  - id: H4
    statement: "A proxy/gateway tier or a failing dependency at a boundary produces the errors."
    incident_class: interfaces
    state: invalidated
    evidence_for: [E1]
    evidence_against: [E15, E6, E7, E3]
evidence:
  - id: E1
    type: metric
    source: "/metrics, probe request id konan-1796837898-37803 @ 2026-12-09T17:38:18.915Z (before any investigator probe of a product page)"
    quote: 'http_requests_total{method="GET",path="/products/{product_id}",status="500"} 4'
  - id: E2
    type: metric
    source: "/metrics, probe request id konan-1796837898-37803 (the only series of http_exceptions_total in the scrape)"
    quote: 'http_exceptions_total{type="ZeroDivisionError"} 4'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:37:48.323Z (stack trimmed to its last frame at the mark [...])"
    quote: '{"ts": "2026-12-09T17:37:48.323Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "c718d713a058", "event": "unhandled_exception", "exception_type": "ZeroDivisionError", "stack": "Traceback (most recent call last):\n [...] File \"<checkout>/src/faultline/shop.py\", line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],\n                      ~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~~~~~~~~~~~~\nZeroDivisionError: division by zero"}'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:37:48.334Z (first failing request in the log)"
    quote: '{"ts": "2026-12-09T17:37:48.334Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "c718d713a058", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 11.844, "client": "127.0.0.1:58011"}'
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:37:54.628Z (last user request to a product page in the log)"
    quote: '{"ts": "2026-12-09T17:37:54.628Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "6c11858fc8e3", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 3.706, "client": "127.0.0.1:58018"}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:37:43.148Z to 17:37:54.628Z — every user access line with a path /products/<id>, in order, fields trimmed; the count of unhandled_exception lines in the file is 4, each ZeroDivisionError, each sharing its request_id with one of the four 500 lines"
    quote: |-
      {"ts": "2026-12-09T17:37:43.148Z", "message": "GET /products/1 -> 200", "request_id": "f84b66a2a7c4"}
      {"ts": "2026-12-09T17:37:44.204Z", "message": "GET /products/2 -> 200", "request_id": "44c9f7e5dec5"}
      {"ts": "2026-12-09T17:37:48.334Z", "message": "GET /products/3 -> 500", "request_id": "c718d713a058"}
      {"ts": "2026-12-09T17:37:49.398Z", "message": "GET /products/3 -> 500", "request_id": "29dbea3d821e"}
      {"ts": "2026-12-09T17:37:51.458Z", "message": "GET /products/2 -> 200", "request_id": "838abf4e9ad0"}
      {"ts": "2026-12-09T17:37:52.521Z", "message": "GET /products/3 -> 500", "request_id": "e3c87da1f988"}
      {"ts": "2026-12-09T17:37:54.628Z", "message": "GET /products/3 -> 500", "request_id": "6c11858fc8e3"}
  - id: E7
    type: probe
    source: "/products/3, request id konan-1796837918-37845"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796837918-37845"}
      -- HTTP 500 in 0.003523s request_id=konan-1796837918-37845
  - id: E8
    type: probe
    source: "/products, request id konan-1796837908-37838"
    quote: |-
      [{"id":1,"name":"Anvil","price":49.5,"units_in_stock":118},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":39},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]
      -- HTTP 200 in 0.001470s request_id=konan-1796837908-37838
  - id: E9
    type: probe
    source: "/products/1, request id konan-1796837919-37850"
    quote: |-
      {"id":1,"name":"Anvil","price":49.5,"units_in_stock":118,"units_ordered":2,"turnover_score":0.01694915254237288}
      -- HTTP 200 in 0.001427s request_id=konan-1796837919-37850
  - id: E10
    type: probe
    source: "/products/4, request id konan-1796837919-37855"
    quote: |-
      {"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}
      -- HTTP 200 in 0.001369s request_id=konan-1796837919-37855
  - id: E11
    type: probe
    source: "/products/5, request id konan-1796837920-37860"
    quote: |-
      {"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500,"units_ordered":0,"turnover_score":0.0}
      -- HTTP 200 in 0.001421s request_id=konan-1796837920-37860
  - id: E12
    type: metric
    source: "/metrics, probe request id konan-1796837898-37803"
    quote: 'http_requests_total{method="GET",path="/products/{product_id}",status="200"} 3'
  - id: E13
    type: metric
    source: "/metrics, probe request id konan-1796837898-37803"
    quote: "faultline_chaos_enabled 0"
  - id: E14
    type: log
    source: "lab/logs/app.log, whole file (first line @ 2026-12-09T17:37:41.312Z) — output of grep -c -E '\"event\": \"(chaos_enabled|chaos_disabled|chaos_failure|simulated_exception)\"'"
    quote: "0"
  - id: E15
    type: log
    source: "lab/logs/app.log, whole file (first line @ 2026-12-09T17:37:41.312Z) — output of grep -c -E '\"status\": (502|503|504)'"
    quote: "0"
  - id: E16
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:37:41.313Z (the only startup marker: grep -c '\"event\": \"startup\"' gives 1)"
    quote: '{"ts": "2026-12-09T17:37:41.313Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"}'
  - id: E17
    type: metric
    source: "/metrics, probe request id konan-1796837898-37803"
    quote: "process_uptime_seconds 37.6132641248405"
  - id: E18
    type: probe
    source: "/health, request id konan-1796837898-37798"
    quote: |-
      {"status":"ok","uptime_seconds":36.94815825019032}
      -- HTTP 200 in 0.001742s request_id=konan-1796837898-37798
  - id: E19
    type: probe
    source: "/orders, request id konan-1796837920-37865"
    quote: |-
      [{"id":1,"product_id":1,"quantity":2,"total_price":99.0,"created_at":"2026-12-09T17:37:46.265+00:00"},{"id":2,"product_id":2,"quantity":1,"total_price":23.0,"created_at":"2026-12-09T17:37:53.579+00:00"}]
      -- HTTP 200 in 0.001511s request_id=konan-1796837920-37865
  - id: E20
    type: metric
    source: "/metrics, probe request id konan-1796837898-37803 (with E1 and E12, every series of http_requests_total in the scrape)"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 3
      http_requests_total{method="GET",path="/products",status="200"} 1
      http_requests_total{method="POST",path="/orders",status="201"} 2
  - id: E21
    type: metric
    source: "/metrics, probe request id konan-1796837898-37803"
    quote: |-
      process_max_rss_bytes 47955968
      http_request_duration_seconds_sum{method="GET",path="/products/{product_id}"} 0.028409333899617195
      http_request_duration_seconds_count{method="GET",path="/products/{product_id}"} 7
gaps:
  - "No telemetry before 2026-12-09T17:37:41.312Z: lab/logs/ holds one file with no rotated backups, and the counters began with this process. The onset 'within the last hour' of the complaint, any failure before this process start, and the reason for the start could not be checked."
  - "When and why units_in_stock of product 3 became 0 is not visible: the surface has no stock-change event, and the two orders since the start are for products 1 and 2."
  - "The source code is outside the surface: that the division has no handling of zero is read from the last stack frame, not from the code."
  - "The number of affected customers is unknown: the log shows four failing user requests, all from client address 127.0.0.1."
  - "Product 4 has price null in the product list; its page loads, and the order path for it is outside the read-only surface, so it was not checked."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 494086
  wall_clock_seconds: 117
---

# Product 3 page returns HTTP 500: division by zero stock in the product-detail handler

## Summary

**Root cause identified** (software-defect, `unhandled-exception`), high confidence.
The page of product 3 ("Unobtainium Ingot") fails on every request with HTTP 500. The
handler `get_product` computes `turnover_score` as `units_ordered / units_in_stock`
(E3), and product 3 has `units_in_stock` 0 (E8), so the request raises an unhandled
`ZeroDivisionError`. The failure is deterministic for this one input: four of four user
requests to `/products/3` failed (E6, E1, E2), and one investigator probe reproduced it
(E7). Products 1, 2, 4 and 5, the product list, the orders and the health endpoint
answer 200 (E6, E9, E10, E11, E8, E19, E18), which agrees with "other pages load fine".
It is still happening: a refresh cannot succeed while the stock of product 3 is 0. No
chaos switch, no gateway status and no restart during the failures were found (E13,
E14, E15, E16). The time of onset before 17:37:41Z could not be checked (see Gaps).

## Timeline

- 2026-12-09T17:37:41.313Z — the process starts, `faultline 0.2.0 started` (E16). It is
  the only startup marker, and the available telemetry begins here.
- 17:37:43.148Z, 17:37:44.204Z — user requests to `/products/1` and `/products/2`
  return 200 (E6).
- 17:37:48.323Z — first `ZeroDivisionError` in `get_product` (E3); 17:37:48.334Z — the
  request `GET /products/3` returns 500 (E4).
- 17:37:49.398Z, 17:37:52.521Z, 17:37:54.628Z — three more 500 on `/products/3` (E6,
  E5); between them, 17:37:51.458Z, `/products/2` returns 200 (E6).
- 17:38:06Z — complaint received (`startsAt`); 17:38:07Z — investigation starts.
- 17:38:18Z — baseline: health 200 with uptime 36.9 s (E18); metrics show 4 status 500
  on the product route, 4 `ZeroDivisionError`, chaos gauge 0 (E1, E2, E13).
- 17:38:28Z — the product list shows product 3 with `units_in_stock` 0 (E8).
- 17:38:38Z — investigator probe of `/products/3` reproduces the 500 (E7).
- No configuration, flag or chaos marker is in the log (E14). The one lifecycle marker
  is the startup of E16, seven seconds before the first failure in the log.

## Investigation

Complaint object, as the manual trigger built it:

```yaml
source: human
fingerprint: human-1796837886
labels:
  alertname: human-report
annotations:
  summary: "Support reports: several customers say a product page errors out with 'Internal Server Error' when they open it — started within the last hour, still happening when they refresh. Other pages load fine for them. No deploys that we know of."
startsAt: 2026-12-09T17:38:06Z
investigation_start: 2026-12-09T17:38:07Z   # trigger latency: 1 s
```

- **Baseline.** Health 200 (E18). Metrics: every route at 200/201 except four status
  500 on `/products/{product_id}` (E1, E12, E20); one exception type (E2); chaos gauge 0
  (E13); uptime 37.6 s (E17); peak RSS 48 MB and a mean of about 4 ms on the product
  route (E21). The log holds 25 lines from 17:37:41.312Z.
- **Triage, one sweep by the orchestrator, three domains.**
  - Software defect: anomaly. Four unhandled `ZeroDivisionError` in `get_product`, all
    on `/products/3` (E3, E6); product 3 is the one product with stock 0 (E8); a probe
    reproduced the 500 (E7), and probes of products 1, 4 and 5 returned 200 (E9, E10,
    E11).
  - Infrastructure and process: one startup marker, 7 s before the first failure (E16,
    E17). No restart loop, no health flap, no growth of memory or latency to read in a
    process this young (E18, E21). Chaos gauge 0 and no chaos event (E13, E14).
  - Interfaces: no anomaly. No 502/503/504 (E15), no change marker (E14), and no mix of
    success and failure on one input (E6).
- **Deep-dive.** None: the triage evidence for H1 was deterministic and complete.
- **Judge, round 1.** H1 validated; H2, H3 and H4 invalidated. The prediction of H1 was
  already confirmed by the probe of E7, so the investigation concluded in one round. No
  lens agent ran.

## Hypotheses

### H1 — division by zero stock in `get_product` (validated)

The stack ends in `shop.py`, line 64, `"turnover_score": units_ordered /
product["units_in_stock"]` (E3). Product 3 is the only product with `units_in_stock` 0
(E8). The four status 500 of the metrics (E1) equal the four `ZeroDivisionError` (E2),
and each belongs to a request to `/products/3` (E4, E5, E6). The probe of `/products/3`
failed the same way (E7); the probes of products 1, 4 and 5 succeeded and show the same
field computed from nonzero stock, for example 2 / 118 = 0.0169 for product 1 (E9, E10,
E11). All successes on the route are other product ids (E12, E6). No evidence against
was found. The judge noted two limits: "no handling of zero" is read from the stack, not
from the code, and the evidence does not say why the stock is 0.

### H2 — chaos/degradation switch (invalidated)

The 500 responses exist (E1), but the chaos gauge is 0 (E13), the log holds no chaos or
simulation event since the start of the process (E14), the only exception type is
`ZeroDivisionError` (E2) from an arithmetic line of the target's own code (E3), and the
failures sit on one input and not across routes (E6, E20).

### H3 — process restart or crash (invalidated)

The process started at 17:37:41Z (E16, E17), near the failures in time. There is one
startup marker only (E16), the health endpoint answers 200 with a continuous uptime
(E18), and successes come between and after the failures on other inputs and routes
(E6, E19, E20). The failures are application errors with a stack (E3), not refused
connections. A restart does not explain an error bound to one product id.

### H4 — gateway tier or failing dependency (invalidated)

No gateway-shaped status is in the log (E15). The error body is the target's own JSON
envelope with the exception type (E7), the failing frame holds no call to a dependency
(E3), and the result is deterministic per input (E6).

## Safe next steps

- Tell support which page it is: product 3, "Unobtainium Ingot". The other four product
  pages load.
- Read `get_product` in `src/faultline/shop.py` at line 64 to confirm how the code treats
  `units_in_stock` equal to 0, and look for other places that divide by stock.
- Look up the stock history of product 3 in the inventory records to find when it
  reached 0: that time is the true onset.
- Watch `http_exceptions_total{type="ZeroDivisionError"}` and
  `http_requests_total{path="/products/{product_id}",status="500"}` to follow the impact.
- Ask the operator of the host why the process started at 17:37:41Z, and whether an
  older log exists.

## Gaps

- **History before 17:37:41.312Z.** One log file, no rotated backups, and counters that
  began with this process. The onset "within the last hour", failures before this start,
  and the reason for the start could not be checked. "No deploys" could be checked only
  so far: one startup marker of version 0.2.0 (E16).
- **Why the stock is 0.** The surface shows no stock-change event; the two orders since
  the start are for products 1 and 2 (E19).
- **Source code.** It is outside the surface. The missing handling of zero is read from
  the stack frame (E3).
- **Count of affected customers.** Unknown: four failing user requests, all from client
  address 127.0.0.1 (E4, E5, E6).
- **Product 4.** Its price is null in the list (E8). Its page loads (E10). The order path
  is outside the read-only surface, so it was not checked, and no defect is claimed.
- **Tokens.** `usage.tokens` is null: the session could not capture the orchestrator
  totals.

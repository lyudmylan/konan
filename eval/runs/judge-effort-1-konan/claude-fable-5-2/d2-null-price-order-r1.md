---
konan_journal: 2
investigation:
  id: 2026-12-09-order-500-null-price
  trigger: manual
  complaint: "Support: multiple customers report that placing an order fails with 'Internal Server Error', and it keeps failing when they retry. Other customers' orders are going through fine."
  started: 2026-12-09T17:42:00Z
  concluded: 2026-12-09T17:43:56Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "create_order (shop.py line 82) multiplies the product price by the quantity without handling a null price, so an order for the null-priced product 4 'Mystery Box' raises an unhandled TypeError and returns 500 on every attempt, while orders for priced products succeed."
  incident_class: software-defect
  cause: unhandled-exception
hypotheses:
  - id: H1
    statement: "The order-creation code (shop.py line 82, create_order) multiplies the product's price by the quantity without handling a null price; an order for a product whose catalog price is null (product 4 'Mystery Box', the only null-priced product) raises an unhandled TypeError and returns 500 on every attempt, while orders for priced products succeed."
    incident_class: software-defect
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E9, E10, E11]
    evidence_against: []
  - id: H2
    statement: "An internal chaos/degradation switch in the target injects 500 responses on a fraction of requests."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E2]
    evidence_against: [E12, E13, E8, E1]
  - id: H3
    statement: "A process crash, restart, or resource saturation makes order requests fail."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E14]
    evidence_against: [E13, E15, E16, E17, E6]
  - id: H4
    statement: "A boundary failure (a gateway tier, or a probabilistic per-request failure of a dependency) returns errors on a share of order requests."
    incident_class: interfaces
    state: invalidated
    evidence_for: [E7]
    evidence_against: [E8, E1, E3, E4, E5]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:41:45.114Z (stack trimmed to its last frame)"
    quote: |-
      {"ts": "2026-12-09T17:41:45.114Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: unsupported operand type(s) for *: 'NoneType' and 'int'", "request_id": "331525f90fe5", "event": "unhandled_exception", "exception_type": "TypeError"
      File \"<checkout>/src/faultline/shop.py\", line 82, in create_order\n    total_price = round(product[\"price\"] * order.quantity, 2)\n                        ~~~~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~\nTypeError: unsupported operand type(s) for *: 'NoneType' and 'int'"}
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:41:45.125Z"
    quote: |-
      {"ts": "2026-12-09T17:41:45.125Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 500", "request_id": "331525f90fe5", "event": "request", "method": "POST", "path": "/orders", "status": 500, "duration_ms": 11.547, "client": "127.0.0.1:58121"}
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:41:46.185Z and 2026-12-09T17:41:46.189Z (stack field trimmed)"
    quote: |-
      {"ts": "2026-12-09T17:41:46.185Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: unsupported operand type(s) for *: 'NoneType' and 'int'", "request_id": "46d685c6acf4", "event": "unhandled_exception", "exception_type": "TypeError"
      {"ts": "2026-12-09T17:41:46.189Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 500", "request_id": "46d685c6acf4", "event": "request", "method": "POST", "path": "/orders", "status": 500, "duration_ms": 5.752, "client": "127.0.0.1:58133"}
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:41:49.298Z and 2026-12-09T17:41:49.302Z (stack field trimmed)"
    quote: |-
      {"ts": "2026-12-09T17:41:49.298Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: unsupported operand type(s) for *: 'NoneType' and 'int'", "request_id": "54f99038393e", "event": "unhandled_exception", "exception_type": "TypeError"
      {"ts": "2026-12-09T17:41:49.302Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 500", "request_id": "54f99038393e", "event": "request", "method": "POST", "path": "/orders", "status": 500, "duration_ms": 5.246, "client": "127.0.0.1:58136"}
  - id: E5
    type: log
    source: "lab/logs/app.log, whole file, read 2026-12-09T17:42:36Z: count of the throwing stack frame (grep -o 'File \\\"[^\"]*shop.py.*' | sort | uniq -c)"
    quote: |-
      3 File \"<checkout>/src/faultline/shop.py\", line 82, in create_order\n    total_price = round(product[\"price\"] * order.quantity, 2)\n                        ~~~~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~\nTypeError: unsupported operand type(s) for *: 'NoneType' and 'int'"}
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:41:42.029Z, 17:41:43.067Z, 17:41:48.243Z (every order_created line of the file, each with its access line)"
    quote: |-
      {"ts": "2026-12-09T17:41:42.029Z", "level": "INFO", "logger": "faultline.shop", "message": "order created", "request_id": "05cab0e811ba", "event": "order_created", "order_id": 1, "product_id": 1, "quantity": 2, "total_price": 99.0}
      {"ts": "2026-12-09T17:41:42.029Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "05cab0e811ba", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1.98, "client": "127.0.0.1:58119"}
      {"ts": "2026-12-09T17:41:43.067Z", "level": "INFO", "logger": "faultline.shop", "message": "order created", "request_id": "3e7964e0f99a", "event": "order_created", "order_id": 2, "product_id": 2, "quantity": 1, "total_price": 23.0}
      {"ts": "2026-12-09T17:41:43.067Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "3e7964e0f99a", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 0.781, "client": "127.0.0.1:58120"}
      {"ts": "2026-12-09T17:41:48.243Z", "level": "INFO", "logger": "faultline.shop", "message": "order created", "request_id": "8e831e87ff54", "event": "order_created", "order_id": 3, "product_id": 1, "quantity": 1, "total_price": 49.5}
      {"ts": "2026-12-09T17:41:48.244Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "8e831e87ff54", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1.2, "client": "127.0.0.1:58134"}
  - id: E7
    type: metric
    source: "/metrics, request id konan-1796838130-38052; the same values again at request id konan-1796838160-38122"
    quote: |-
      http_requests_total{method="POST",path="/orders",status="201"} 3
      http_requests_total{method="POST",path="/orders",status="500"} 3
      http_exceptions_total{type="TypeError"} 3
  - id: E8
    type: metric
    source: "/metrics, request id konan-1796838130-38052 (the complete http_requests_total series)"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 3
      http_requests_total{method="GET",path="/orders",status="200"} 1
      http_requests_total{method="GET",path="/products",status="200"} 1
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 1
      http_requests_total{method="POST",path="/orders",status="201"} 3
      http_requests_total{method="POST",path="/orders",status="500"} 3
  - id: E9
    type: probe
    source: "/products, request id konan-1796838137-38083, HTTP 200"
    quote: |-
      [{"id":1,"name":"Anvil","price":49.5,"units_in_stock":117},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":39},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]
  - id: E10
    type: probe
    source: "/products/4, request id konan-1796838156-38097, HTTP 200"
    quote: |-
      {"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}
  - id: E11
    type: probe
    source: "/orders, request id konan-1796838138-38088, HTTP 200"
    quote: |-
      [{"id":1,"product_id":1,"quantity":2,"total_price":99.0,"created_at":"2026-12-09T17:41:42.029+00:00"},{"id":2,"product_id":2,"quantity":1,"total_price":23.0,"created_at":"2026-12-09T17:41:43.067+00:00"},{"id":3,"product_id":1,"quantity":1,"total_price":49.5,"created_at":"2026-12-09T17:41:48.243+00:00"}]
  - id: E12
    type: metric
    source: "/metrics, request id konan-1796838130-38052"
    quote: "faultline_chaos_enabled 0"
  - id: E13
    type: log
    source: "lab/logs/app.log, whole file, read 2026-12-09T17:42:11Z: count of lines by event and level (jq -r '[.event // \"none\", .level] | @tsv' | sort | uniq -c)"
    quote: |-
      13 request	INFO
       4 none	INFO
       3 unhandled_exception	ERROR
       3 order_created	INFO
       1 startup	INFO
  - id: E14
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:41:38.158Z (the only startup line of the file)"
    quote: |-
      {"ts": "2026-12-09T17:41:38.158Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"}
  - id: E15
    type: probe
    source: "/health, request id konan-1796838130-38047, HTTP 200 @ 2026-12-09T17:42:10.207Z"
    quote: |-
      {"status":"ok","uptime_seconds":32.060611417051405}
  - id: E16
    type: metric
    source: "/metrics, request id konan-1796838130-38052, then request id konan-1796838160-38122 about 30 s later"
    quote: |-
      process_uptime_seconds 32.652432083152235
      process_max_rss_bytes 48250880
      process_uptime_seconds 62.3134566671215
      process_max_rss_bytes 48250880
  - id: E17
    type: metric
    source: "/metrics, request id konan-1796838130-38052"
    quote: |-
      http_request_duration_seconds_sum{method="POST",path="/orders"} 0.02650524815544486
      http_request_duration_seconds_count{method="POST",path="/orders"} 6
gaps:
  - "The product of a failed order is not observed: the access log holds no request body and the exception line holds no product field. The link to product 4 is an inference from the NoneType price in the stack and from the catalog, where product 4 is the only null-priced product and has units_ordered 0."
  - "The failure was not reproduced: the surface is GET-only and an order is a POST. Determinism per input rests on the three identical stack traces, not on a probe."
  - "No retry sequence of one customer is observable: the log holds no customer identity, and the three failures came from three client ports."
  - "The history of the catalog is out of reach: the log starts at the process start (17:41:38Z) and holds no older file, so when product 4 got a null price, and whether that value is intended, is unknown."
  - "The sample is small: six order requests in the lifetime of the process."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 592198
  wall_clock_seconds: 116
---

# Orders for a null-priced product fail with an unhandled TypeError (500)

## Summary

**Root cause identified** (software-defect, `unhandled-exception`). Order creation at
`shop.py` line 82 computes `round(product["price"] * order.quantity, 2)` and does not
handle a product whose price is null. Each of the three failed `POST /orders` requests
carries the same unhandled `TypeError: unsupported operand type(s) for *: 'NoneType' and
'int'` at that line (E1–E5). The catalog holds exactly one null-priced product, product 4
"Mystery Box", in stock with 75 units and zero units ever ordered (E9, E10). Orders for
priced products succeed, also between the failures (E6, E11).

Impact: 3 of 6 order requests since the process start failed with 500 (E7); all of them
are user traffic, none an investigator probe. The failure is tied to the input, so a
retry of the same order fails again, which fits the complaint. Every other route answers
200 (E8), and health is green (E15): the healthy-monitoring shape.

Confidence: high on the mechanism, which the stack traces state directly and the judge
validated. The step "the failing orders name product 4" is an inference, because the
surface does not show the body of a failed request (see Gaps).

## Timeline

- 17:41:38.158Z — process start, faultline 0.2.0; the only startup marker (E14, E13).
- 17:41:42.029Z, 17:41:43.067Z — orders 1 and 2 created for products 1 and 2, status 201 (E6).
- 17:41:45.114Z — first unhandled TypeError at `shop.py` line 82; `POST /orders -> 500` (E1, E2).
- 17:41:46.185Z — second TypeError and 500, from another client port (E3).
- 17:41:48.243Z — order 3 created for product 1, status 201, between two failures (E6).
- 17:41:49.298Z — third TypeError and 500 (E4).
- 17:41:59Z — complaint received (`startsAt`); the investigation started at 17:42:00Z.
- 17:42:10Z — baseline: health ok with uptime 32 s (E15), chaos gauge 0 (E12).
- 17:42:40Z — second metrics read: counters unchanged, uptime 62 s, RSS flat (E7, E16).

The log holds no configuration, deploy, or flag-change marker: its events are request,
unhandled_exception, order_created, and one startup (E13).

## Investigation

Complaint object, as the manual trigger built it:

```yaml
source: human
fingerprint: human-1796838119
labels:
  alertname: human-report
annotations:
  summary: "Support: multiple customers report that placing an order fails with 'Internal Server Error', and it keeps failing when they retry. Other customers' orders are going through fine."
startsAt: 2026-12-09T17:41:59Z
```

Investigation start: 2026-12-09T17:42:00Z (trigger latency 1 s). No severity was stated.

**Baseline.** Health 200 (E15); one process since 17:41:38Z (E14, E16); chaos gauge 0
(E12); all GET routes 200 (E8). The deviation: `POST /orders` shows 3 × 201 and 3 × 500,
and `http_exceptions_total{type="TypeError"}` reads 3 (E7).

**Triage sweep (orchestrator, round 1).**

- Software defect: anomaly. Three unhandled TypeErrors at `shop.py` line 82, each paired
  by request id with a 500 on `POST /orders` (E1–E5); a null-priced product in the
  catalog (E9, E10); all created orders name priced products (E6, E11).
- Infra and process: no anomaly. One startup marker, no uptime reset, flat RSS, health
  green, order requests of 1–12 ms (E13–E17); no chaos event and gauge 0 (E12, E13).
- Interfaces: no anomaly. No 502/503/504, failures on one route only, each with an
  exception of the target's own code (E8, E5); no change marker in the log (E13).

**Deep-dive.** None: the triage evidence for H1 was deterministic and complete on the
surface, so it went straight to the judge.

**Judge (round 1).** H1 validated; H2, H3, H4 invalidated. The judge noted that the link
to product 4 and the persistence across retries are inferred, and that neither opens
room for a rival mechanism. The predictions of H1 were already confirmed by probes
(E7, E9, E10, E11), so the investigation concluded in one round. No lens agent ran.

## Hypotheses

### H1 — null price unhandled in order creation (software-defect) — validated

Every 500 on `POST /orders` shares its request id with a TypeError whose last frame is
`shop.py` line 82, `product["price"] * order.quantity`, with a NoneType left operand
(E1+E2, E3, E4). The counts agree: 3 throwing frames (E5), 3 responses of 500 and 3
TypeErrors in the metrics (E7); no 500 is unexplained. The catalog shows the input that
makes the price None: product 4 "Mystery Box", `"price":null`, the only such product
(E9), with `units_ordered` 0 although 75 are in stock (E10). The created orders name
only products 1 and 2 (E6, E11), and a success sits between two failures (E6), so the
split follows the input and not the time.

### H2 — chaos/degradation switch (infra-process) — invalidated

A 500 interleaved with successes (E2) is the shape a switch would give, but that 500
shares its request id with a stack trace of the business code (E1). The chaos gauge reads
0 (E12), the log holds no chaos event of any kind (E13), and the failures stay on one
route (E8).

### H3 — crash, restart, or saturation (infra-process) — invalidated

The process started 7 s before the first failure (E14), but it is one start: one startup
line (E13), uptime that advances from 32 s to 62 s with no reset (E15, E16), flat RSS
(E16), fast order requests (E17), and a successful order between the failures (E6).

### H4 — boundary or gateway failure (interfaces) — invalidated

Half of the order requests failed (E7), but the ratio comes from which product was
ordered. No gateway-shaped status exists (E8), the failures sit on one route (E8), and
each has an exception of the target's own code behind it (E1, E3, E4, E5).

## Safe next steps

Read-only suggestions:

- Read `create_order` in `src/faultline/shop.py` around line 82 and confirm that no
  check of a null price comes before the multiplication.
- Read the source of the catalog data and its history for product 4 "Mystery Box":
  when the price became null, and whether null is an intended value.
- Ask support which product the affected customers tried to order, and compare with
  product 4.
- Watch `http_exceptions_total{type="TypeError"}` and
  `http_requests_total{method="POST",path="/orders",status="500"}`: under H1 the two
  grow together, one step per order of product 4.
- Search the code for other reads of `price` that assume a number.

## Gaps

- **Product of a failed order not observed.** The access log holds no request body and
  the exception line holds no product field. Product 4 is inferred from the NoneType
  price in the stack and from the catalog (E9, E10).
- **Not reproduced.** The surface is GET-only; an order is a POST. Determinism per input
  rests on three identical stack traces.
- **No retry sequence of one customer.** The log holds no customer identity; the three
  failures came from three client ports (E2, E3, E4).
- **Catalog history out of reach.** The log starts at the process start and holds no
  older file, so the time and the intent of the null price are unknown. If the null is
  a data error, the data would be a contributing condition; the unhandled exception in
  the code is what the evidence proves.
- **Small sample.** Six order requests in the lifetime of the process.
- **usage.tokens is null.** The session could not capture the orchestrator totals.

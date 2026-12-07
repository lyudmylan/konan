---
konan_journal: 2
investigation:
  id: 2026-12-07-orders-null-price-500
  trigger: manual
  complaint: "Support: multiple customers report that placing an order fails with 'Internal Server Error', and it keeps failing when they retry. Other customers' orders are going through fine."
  started: 2026-12-07T10:50:33Z
  concluded: 2026-12-07T10:52:37Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "POST /orders raises an unhandled TypeError in create_order (shop.py line 82) when the ordered product has a null price, and the catalog holds one such product, id 4 \"Mystery Box\", so every order of it returns 500 on every retry."
  incident_class: software-defect
  cause: unhandled-exception
hypotheses:
  - id: H1
    statement: "POST /orders fails with an unhandled TypeError in create_order (shop.py line 82) when the ordered product has a null price: product[\"price\"] * order.quantity multiplies None by an integer. The catalog holds exactly one such product, id 4 \"Mystery Box\" (price null, 75 in stock), so every order of product 4 fails on every retry while orders of priced products succeed."
    incident_class: software-defect
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E9, E10]
    evidence_against: []
  - id: H2
    statement: "An internal chaos/degradation switch injects the 500 responses on POST /orders."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E1, E2]
    evidence_against: [E11, E12, E4, E15]
  - id: H3
    statement: "A process crash, restart or resource saturation makes the order requests fail."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E13]
    evidence_against: [E13, E14, E15, E9]
evidence:
  - id: E1
    type: metric
    source: "/metrics @ process_uptime_seconds 38.16 (request_id konan-1796640647-93181)"
    quote: |-
      http_requests_total{method="POST",path="/orders",status="500"} 3
  - id: E2
    type: metric
    source: "/metrics @ process_uptime_seconds 38.16 (request_id konan-1796640647-93181)"
    quote: |-
      http_requests_total{method="POST",path="/orders",status="201"} 3
  - id: E3
    type: metric
    source: "/metrics @ process_uptime_seconds 38.16 (request_id konan-1796640647-93181)"
    quote: |-
      http_exceptions_total{type="TypeError"} 3
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:50:15.803Z"
    quote: |-
      {"ts": "2026-12-07T10:50:15.803Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: unsupported operand type(s) for *: 'NoneType' and 'int'", "request_id": "76f889bf7955", "event": "unhandled_exception", "exception_type": "TypeError", "stack": "Traceback (most recent call last): […] File \"<checkout>/src/faultline/shop.py\", line 82, in create_order\n    total_price = round(product[\"price\"] * order.quantity, 2) […] TypeError: unsupported operand type(s) for *: 'NoneType' and 'int'"}
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:50:15.812Z"
    quote: |-
      {"ts": "2026-12-07T10:50:15.812Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 500", "request_id": "76f889bf7955", "event": "request", "method": "POST", "path": "/orders", "status": 500, "duration_ms": 9.682, "client": "127.0.0.1:63672"}
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:50:16.838Z and @ 2026-12-07T10:50:19.893Z"
    quote: |-
      {"ts": "2026-12-07T10:50:16.838Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: unsupported operand type(s) for *: 'NoneType' and 'int'", "request_id": "a8fe11e99a89", "event": "unhandled_exception", "exception_type": "TypeError", […]}
      {"ts": "2026-12-07T10:50:19.893Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: unsupported operand type(s) for *: 'NoneType' and 'int'", "request_id": "bf0cbd87a7c0", "event": "unhandled_exception", "exception_type": "TypeError", […]}
  - id: E7
    type: probe
    source: "/products (request_id konan-1796640653-93617), HTTP 200"
    quote: |-
      [{"id":1,"name":"Anvil","price":49.5,"units_in_stock":117},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":39},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]
  - id: E8
    type: probe
    source: "/products/4 (request_id konan-1796640671-94489), HTTP 200"
    quote: |-
      {"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:50:12.749Z, 10:50:13.775Z, 10:50:18.867Z (all order_created events)"
    quote: |-
      {"ts": "2026-12-07T10:50:12.749Z", "level": "INFO", "logger": "faultline.shop", "message": "order created", "request_id": "8d56951075f2", "event": "order_created", "order_id": 1, "product_id": 1, "quantity": 2, "total_price": 99.0}
      {"ts": "2026-12-07T10:50:13.775Z", "level": "INFO", "logger": "faultline.shop", "message": "order created", "request_id": "ef1b75e00eaa", "event": "order_created", "order_id": 2, "product_id": 2, "quantity": 1, "total_price": 23.0}
      {"ts": "2026-12-07T10:50:18.867Z", "level": "INFO", "logger": "faultline.shop", "message": "order created", "request_id": "b96d365a057f", "event": "order_created", "order_id": 3, "product_id": 1, "quantity": 1, "total_price": 49.5}
  - id: E10
    type: probe
    source: "/openapi.json (request_id konan-1796640673-94638), HTTP 200; request schema of POST /orders, titles trimmed"
    quote: |-
      {"OrderRequest":{"required":["product_id","quantity"],"properties":{"product_id":{"type":"integer"},"quantity":{"type":"integer","maximum":1000.0,"minimum":1.0}}}}
  - id: E11
    type: metric
    source: "/metrics @ process_uptime_seconds 38.16 and 67.11 (request_ids konan-1796640647-93181, konan-1796640676-94772)"
    quote: |-
      faultline_chaos_enabled 0
  - id: E12
    type: log
    source: "lab/logs/app.log, whole file (24 lines, no rotated backups) @ 2026-12-07T10:50:08.962Z–10:50:47.112Z; count of lines with event chaos_enabled, chaos_disabled, chaos_failure or simulated_exception"
    quote: |-
      0
  - id: E13
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:50:08.962Z (the only startup event; count 1)"
    quote: |-
      {"ts": "2026-12-07T10:50:08.962Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"}
  - id: E14
    type: metric
    source: "/metrics (request_ids konan-1796640647-93181, konan-1796640676-94772) and /health (request_id konan-1796640646-93155, HTTP 200)"
    quote: |-
      process_uptime_seconds 38.16197441704571
      process_uptime_seconds 67.10959862498567
      process_max_rss_bytes 47054848
      {"status":"ok","uptime_seconds":37.55996466707438}
  - id: E15
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:50:09.678Z–10:50:20.927Z; count of access lines by status, method, path, before the investigator's probes"
    quote: |-
      3 request	INFO	500	POST	/orders
      3 request	INFO	201	POST	/orders
      2 request	INFO	200	GET	/health
      1 request	INFO	200	GET	/products/1
      1 request	INFO	200	GET	/products
      1 request	INFO	200	GET	/orders
  - id: E16
    type: metric
    source: "/metrics @ process_uptime_seconds 67.11 (request_id konan-1796640676-94772)"
    quote: |-
      http_requests_total{method="POST",path="/orders",status="500"} 3
gaps:
  - "The product id of the three failed orders was not observed: the log records no request body for a failed POST /orders. That they were orders of product 4 is inferred from the stack (price is None) and the catalog (product 4 is the only one with a null price)."
  - "A failing order could not be replayed: the surface is GET-only, so the determinism on retry is inferred from the code path, not observed by a probe."
  - "No history before 2026-12-07T10:50:08.962Z: the process started then and the log has no rotated backups, so when the null price entered the catalog is unknown."
  - "No way to tell customers apart: the access lines carry only a client address and port, so the count of affected customers is unknown; three failed requests were seen."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 642600
  wall_clock_seconds: 124
---

# Orders of a product with a null price fail with 500 (unhandled TypeError in create_order)

## Summary

**Root cause identified, software defect.** `POST /orders` raises an unhandled
`TypeError` at `shop.py` line 82 in `create_order`: the line
`total_price = round(product["price"] * order.quantity, 2)` multiplies `None` by the
quantity when the product has no price (E4). The catalog holds exactly one product with
a null price, id 4 "Mystery Box", and it shows 75 in stock, so it can be ordered (E7,
E8). Every 500 on the route matches one `TypeError`: 3 responses with status 500 (E1), 3
exceptions (E3), each pair joined by its request id (E4, E5, E6). The three orders that
succeeded were for products 1 and 2, which have a price (E9). This fits the complaint:
the failure depends on the product, not on the customer or on chance, so a retry of the
same order fails again while other orders go through.

Impact seen: 3 of 6 order requests failed between 10:50:15 and 10:50:19 UTC (E1, E2);
no failure was added in the next 56 s, when no order traffic arrived (E16). The service
is otherwise healthy (E14). Confidence is high on the mechanism, which the stack
states. Confidence is medium-high that product 4 is the failing input: the log does not
record the product of a failed order, and the surface does not allow a replay (Gaps).

## Timeline

All times UTC, 2026-12-07.

- 10:50:08.962 — process start, `faultline 0.2.0 started`; the only startup marker (E13).
- 10:50:12.749, 10:50:13.775 — orders 1 and 2 created, products 1 and 2 (E9).
- 10:50:15.803 — first `TypeError` in `create_order`, request `76f889bf7955` (E4);
  10:50:15.812 its `POST /orders -> 500` (E5).
- 10:50:16.838 — second `TypeError`, request `a8fe11e99a89` (E6).
- 10:50:18.867 — order 3 created, product 1, between two failures (E9).
- 10:50:19.893 — third `TypeError`, request `bf0cbd87a7c0` (E6).
- 10:50:33 — complaint received, investigation started.
- 10:50:47 — first scrape: 3 × 500, 3 × 201, 3 × `TypeError`, chaos gauge 0 (E1, E2, E3, E11).
- 10:51:16 — second scrape: the 500 counter is still 3 (E16), uptime rose without a
  reset (E14).

No configuration, deploy or flag-change marker is in the log: zero chaos or
simulated-exception events (E12).

## Investigation

Complaint object, as the manual trigger built it:

```yaml
source: human
fingerprint: human-1796640633
labels:
  alertname: human-report
annotations:
  summary: "Support: multiple customers report that placing an order fails with 'Internal Server Error', and it keeps failing when they retry. Other customers' orders are going through fine."
startsAt: 2026-12-07T10:50:33Z
investigation_start: 2026-12-07T10:50:33Z   # trigger latency 0 s
```

**Baseline.** `/health` answered 200 `ok` and the process was 38 s old (E14). The
metrics showed 6 order requests, 3 of them 500, and 3 `TypeError` exceptions (E1, E2,
E3). The log was one file of 24 lines from the start of the process.

**Triage, one sweep by the orchestrator, three domains.**

- Software defect: anomaly. Three unhandled `TypeError` exceptions, all in
  `create_order` at `shop.py` line 82, all on `POST /orders` (E4, E5, E6). All other
  routes answered 200 (E15). The catalog has one product with a null price (E7).
- Infrastructure and process: no anomaly. One startup marker before all requests (E13),
  uptime rose without a reset, peak RSS flat at 47 MB, health 200 (E14), largest request
  duration 9.682 ms (E5, E15).
- Interfaces: no anomaly. No 502/503/504 (E15), chaos gauge 0 (E11), no chaos or
  simulated-exception event and no change marker in the log (E12).

**Deep-dive.** None spawned. The triage evidence for H1 was deterministic, and the one
open prediction was cheap: the orchestrator probed `/products/4` and found the null
price on an orderable product (E8), and read the request schema of the route (E10).

**Judge, round 1.** H1 validated, H2 invalidated, H3 invalidated. The judge noted for H1
that the product of the failed orders and the failure on retry are inferred, not
observed; both are recorded under Gaps. No second round and no parallel lenses ran.

## Hypotheses

### H1 — null price makes create_order raise (validated)

The stack names the operation: `product["price"] * order.quantity` with `None` on the
left (E4). An order names a product by `product_id` and a quantity that is an integer
(E10), so the `None` is the price of the product. The catalog has exactly one product
with `price: null`, id 4, with stock (E7, E8); its `units_ordered` is 0, so no order of
it ever succeeded (E8). The 500 responses equal the exceptions in count and in request
id (E1, E3, E4, E5, E6), and the successes are orders of priced products (E2, E9).
Nothing found against it.

### H2 — chaos switch injects the errors (invalidated)

Half of the order requests failed, interleaved with successes (E1, E2), which a
probabilistic injection would also produce. But the chaos gauge is 0 in both scrapes
(E11), the log has no chaos or simulated-exception event (E12), every 500 has a real
stack in the order code (E4), and no other route failed (E15).

### H3 — process crash, restart or saturation (invalidated)

The process started 7 s before the first failure (E13). But there is one startup marker
only (E13), uptime rose by 28.95 s over 29 s with flat RSS and a healthy `/health`
(E14), the slowest request took 9.682 ms (E15), and order 3 succeeded between two
failures (E9).

## Safe next steps

Read-only suggestions only.

- Ask support for the product in the failed orders of the reporting customers, and
  compare it with product 4 "Mystery Box".
- Read `create_order` near `shop.py` line 82 and the place where the catalog is defined,
  to see how a product can have a null price and stock at the same time.
- Watch `http_exceptions_total{type="TypeError"}` and
  `http_requests_total{method="POST",path="/orders",status="500"}`: when they rise
  together, the defect fired again.
- Check with the catalog owner whether "Mystery Box" is meant to be on sale without a
  price.

## Gaps

- **Product of the failed orders not observed.** The log records no request body and no
  product id for a failed `POST /orders`. Product 4 is inferred from the stack (E4) and
  the catalog (E7, E8).
- **No replay.** The surface is GET-only, so no probe placed an order of product 4. The
  failure on retry follows from the code path; it was not observed.
- **No history before the process start.** The log starts at 10:50:08.962 with no
  rotated backups (E13), so when the null price entered the catalog is unknown.
- **Customers cannot be told apart.** Access lines carry a client address and port only,
  so the number of affected customers is unknown; three failed requests were seen (E1).
- **`usage.tokens` is null.** The session could not capture the orchestrator totals.

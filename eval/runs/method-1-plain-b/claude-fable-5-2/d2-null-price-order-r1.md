---
konan_journal: 2
investigation:
  id: 2026-12-01-order-500-null-price
  trigger: manual
  complaint: "Support: multiple customers report that placing an order fails with 'Internal Server Error', and it keeps failing when they retry. Other customers' orders are going through fine."
  started: 2026-12-01T21:53:00Z
  concluded: 2026-12-01T21:54:10Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The order handler (create_order, shop.py line 82) multiplies the product's price by the quantity without handling a null price, and catalog product 4 (\"Mystery Box\") has price null, so every order for that product raises an unhandled TypeError and returns HTTP 500, on every retry, while orders for priced products succeed."
  incident_class: software-defect
  cause: unhandled-exception
hypotheses:
  - id: H1
    statement: "create_order raises an unhandled TypeError when the ordered product's price is null (shop.py line 82: price * quantity); product 4 is the one catalog product with a null price, so orders for it fail deterministically with HTTP 500 and orders for other products succeed."
    incident_class: software-defect
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12, E13, E14, E15, E26]
    evidence_against: []
  - id: H2
    statement: "The data layer holds a wrong record: the price of product 4 was lost or corrupted in a data store, and that data fault, not the code, is the cause to fix."
    incident_class: data-db
    state: inconclusive
    evidence_for: [E12, E13]
    evidence_against: [E16]
  - id: H3
    statement: "An operational chaos switch inside the service is on and injects error responses into a fraction of the requests."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E17, E4, E5, E11]
  - id: H4
    statement: "The process is unstable (crashing, restarting, or hanging) and orders fail while it is down or recovering."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E18, E19, E20, E11]
  - id: H5
    statement: "Order demand exceeds the capacity of the service and the overloaded requests fail."
    incident_class: load-saturation
    state: invalidated
    evidence_for: []
    evidence_against: [E21, E22, E23, E6]
latent_findings:
  - statement: "GET /products/{id} raises an unhandled ZeroDivisionError (shop.py line 64, units_ordered / units_in_stock) and returns HTTP 500 for a product with units_in_stock 0 (product 3). Only an investigator probe triggered it; no user request in the log hit it, and it is not the reported order failure."
    evidence: [E24, E25, E12]
evidence:
  - id: E1
    type: metric
    source: "/metrics, request_id=konan-1796161980-94486 @ 2026-12-01T21:53:00Z"
    quote: |-
      http_requests_total{method="POST",path="/orders",status="500"} 3
  - id: E2
    type: metric
    source: "/metrics, request_id=konan-1796161980-94486 @ 2026-12-01T21:53:00Z"
    quote: |-
      http_requests_total{method="POST",path="/orders",status="201"} 3
  - id: E3
    type: metric
    source: "/metrics, request_id=konan-1796161980-94486 @ 2026-12-01T21:53:00Z"
    quote: |-
      http_exceptions_total{type="TypeError"} 3
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:52:41.442Z"
    quote: |-
      {"ts": "2026-12-01T21:52:41.442Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: unsupported operand type(s) for *: 'NoneType' and 'int'", "request_id": "36ce770ffeba", "event": "unhandled_exception", "exception_type": "TypeError"
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:52:41.442Z (field stack, last frame)"
    quote: |-
      File \"<checkout>/src/faultline/shop.py\", line 82, in create_order\n    total_price = round(product[\"price\"] * order.quantity, 2)
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:52:41.453Z"
    quote: |-
      {"ts": "2026-12-01T21:52:41.453Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 500", "request_id": "36ce770ffeba", "event": "request", "method": "POST", "path": "/orders", "status": 500, "duration_ms": 12.215, "client": "127.0.0.1:59036"}
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:52:42.512Z"
    quote: |-
      {"ts": "2026-12-01T21:52:42.512Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: unsupported operand type(s) for *: 'NoneType' and 'int'", "request_id": "7ce40671dedd", "event": "unhandled_exception", "exception_type": "TypeError"
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:52:45.635Z"
    quote: |-
      {"ts": "2026-12-01T21:52:45.635Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: unsupported operand type(s) for *: 'NoneType' and 'int'", "request_id": "f50d4c77377c", "event": "unhandled_exception", "exception_type": "TypeError"
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:52:38.319Z"
    quote: |-
      {"ts": "2026-12-01T21:52:38.319Z", "level": "INFO", "logger": "faultline.shop", "message": "order created", "request_id": "a5ffce47a47b", "event": "order_created", "order_id": 1, "product_id": 1, "quantity": 2, "total_price": 99.0}
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:52:39.382Z"
    quote: |-
      {"ts": "2026-12-01T21:52:39.382Z", "level": "INFO", "logger": "faultline.shop", "message": "order created", "request_id": "fd825d250f0f", "event": "order_created", "order_id": 2, "product_id": 2, "quantity": 1, "total_price": 23.0}
  - id: E11
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:52:44.576Z"
    quote: |-
      {"ts": "2026-12-01T21:52:44.576Z", "level": "INFO", "logger": "faultline.shop", "message": "order created", "request_id": "d7c4d4fad8fb", "event": "order_created", "order_id": 3, "product_id": 1, "quantity": 1, "total_price": 49.5}
  - id: E12
    type: probe
    source: "/products, request_id=konan-1796161986-94492"
    quote: |-
      [{"id":1,"name":"Anvil","price":49.5,"units_in_stock":117},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":39},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]
  - id: E13
    type: probe
    source: "/products/4, request_id=konan-1796162009-94507"
    quote: |-
      {"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}
  - id: E14
    type: probe
    source: "/orders, request_id=konan-1796161987-94497"
    quote: |-
      [{"id":1,"product_id":1,"quantity":2,"total_price":99.0,"created_at":"2026-12-01T21:52:38.319+00:00"},{"id":2,"product_id":2,"quantity":1,"total_price":23.0,"created_at":"2026-12-01T21:52:39.381+00:00"},{"id":3,"product_id":1,"quantity":1,"total_price":49.5,"created_at":"2026-12-01T21:52:44.576+00:00"}]
  - id: E15
    type: probe
    source: "/openapi.json, request_id=konan-1796161987-94502"
    quote: |-
      "OrderRequest":{"properties":{"product_id":{"type":"integer","title":"Product Id"},"quantity":{"type":"integer","maximum":1000.0,"minimum":1.0,"title":"Quantity"}},"type":"object","required":["product_id","quantity"],"title":"OrderRequest"}
  - id: E16
    type: probe
    source: "/openapi.json, request_id=konan-1796161987-94502"
    quote: |-
      "/products":{"get":{"tags":["shop"],"summary":"List Products","operationId":"list_products_products_get"
  - id: E17
    type: metric
    source: "/metrics, request_id=konan-1796162014-94525 @ 2026-12-01T21:53:34Z"
    quote: |-
      faultline_chaos_enabled 0
  - id: E18
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:52:34.258Z"
    quote: |-
      {"ts": "2026-12-01T21:52:34.258Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}
  - id: E19
    type: metric
    source: "/metrics, request_id=konan-1796162014-94525 @ 2026-12-01T21:53:34Z"
    quote: |-
      process_uptime_seconds 60.750584417022765
  - id: E20
    type: probe
    source: "/health, request_id=konan-1796162050-94555"
    quote: |-
      {"status":"ok","uptime_seconds":95.8561352500692}
  - id: E21
    type: metric
    source: "/metrics, request_id=konan-1796162014-94525 @ 2026-12-01T21:53:34Z"
    quote: |-
      http_request_duration_seconds_sum{method="POST",path="/orders"} 0.027292375452816486
  - id: E22
    type: metric
    source: "/metrics, request_id=konan-1796162014-94525 @ 2026-12-01T21:53:34Z"
    quote: |-
      http_request_duration_seconds_count{method="POST",path="/orders"} 6
  - id: E23
    type: metric
    source: "/metrics, request_id=konan-1796162014-94525 @ 2026-12-01T21:53:34Z"
    quote: |-
      process_max_rss_bytes 48070656
  - id: E24
    type: probe
    source: "/products/3, request_id=konan-1796162045-94542"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796162045-94542"}
  - id: E25
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:54:05.549Z (field stack, last frame)"
    quote: |-
      File \"<checkout>/src/faultline/shop.py\", line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],
  - id: E26
    type: probe
    source: "/orders/4, request_id=konan-1796162009-94512"
    quote: |-
      {"detail":"no such order: 4"}
gaps:
  - "The product id of each failed order was not observed: the log lines of a failed POST /orders carry no request body, and the surface is GET-only, so an order for product 4 could not be placed to reproduce the failure. The link to product 4 is an inference: the exception proves that the ordered product had a null price, and the catalog shows exactly one such product."
  - "The origin of the null price is out of reach: the surface shows the catalog as served, not where it is stored, how it is loaded, or whether the value was ever different. This is why H2 stays inconclusive."
  - "The telemetry starts at the process start, 2026-12-01T21:52:34Z: lab/logs/app.log has no rotated backup and the counters are in-process. Failures that customers saw before that start, and the reason for that start, cannot be checked."
  - "Customers cannot be told apart: the access lines carry only a loopback client address and port, so 'multiple customers' is seen as three failed requests, not as a count of customers."
  - "The source code was not read (outside the surface): the defect is located by the stack trace in the log, not by reading shop.py."
  - "started and concluded are the timestamps of the first and the last probe: the session has no clock other than the probe request ids."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 710498
  wall_clock_seconds: 70
---

# Orders for the product with no price fail with HTTP 500 (unhandled TypeError in create_order)

## Summary

**Root cause identified, high confidence.** The order handler `create_order`
(`shop.py` line 82) computes `product["price"] * order.quantity` and does not handle a
null price. Catalog product 4, "Mystery Box", is served with `"price": null` (E12, E13),
so an order for it raises an unhandled `TypeError` and the service answers HTTP 500
(E4, E5, E6). The failure is deterministic per input: a retry of the same order fails
the same way, and orders for priced products succeed (E9, E10, E11). This matches the
complaint in both halves.

Impact in the observed window (21:52:34Z to 21:54:10Z): 3 of 6 `POST /orders` failed
(E1, E2), all three with the same exception (E3, E4, E7, E8). No failed order was
stored (E14, E26). Product 4 has 75 units in stock and 0 units ordered (E13): it is in the
catalog and cannot be bought. The condition was still present at the last check: the
price was still null at 21:53:29Z (E13).

One step is an inference and not an observation: the log of a failed order does not
carry the product id, and the surface is GET-only, so no order for product 4 was placed.
The exception proves that the ordered product had a null price, and exactly one product
in the catalog has one.

Classification: `software-defect` / `unhandled-exception`. Whether the null price is
itself a wrong record (H2, `data-db`) could not be decided from this surface.

A second, separate defect was found and is not the incident: `GET /products/3` returns
HTTP 500 with a `ZeroDivisionError` (E24, E25). Only an investigator probe triggered it.

## Timeline

All times UTC, 2026-12-01.

| Time | Event | Evidence |
| --- | --- | --- |
| 21:52:34.258 | Process starts, faultline 0.1.0. The only `startup` event in the log; no deploy, configuration, or chaos event follows. | E18 |
| 21:52:38.319 | Order 1 created, product 1, HTTP 201. | E9 |
| 21:52:39.382 | Order 2 created, product 2, HTTP 201. | E10 |
| 21:52:41.442 | First failure: `POST /orders` raises `TypeError` at `shop.py` line 82, HTTP 500. | E4, E5, E6 |
| 21:52:42.512 | Second failure, same exception. | E7 |
| 21:52:44.576 | Order 3 created, product 1, HTTP 201, between two failures. | E11 |
| 21:52:45.635 | Third failure, same exception. Last order request in the log. | E8 |
| 21:53:00 | Investigation starts. Counters: 3 × 201, 3 × 500 on `POST /orders`, 3 × `TypeError`. | E1, E2, E3 |
| 21:53:06 | Catalog read: product 4 has `"price": null`. | E12 |
| 21:53:29 | Product 4 read again: price still null, 0 units ordered. | E13 |
| 21:53:34 | Second scrape: chaos off, uptime 60.75 s, order counters unchanged. | E17, E19, E22 |
| 21:54:05 | Investigator probe `GET /products/3` returns HTTP 500, `ZeroDivisionError` (latent finding). | E24, E25 |
| 21:54:10 | Last check: `/health` ok, uptime 95.86 s. | E20 |

## Investigation

**Baseline.** `/health` answered ok. The first `/metrics` scrape showed the incident in
one line pair: `POST /orders` 3 × 201 and 3 × 500 (E1, E2), with 3 unhandled `TypeError`
(E3), chaos gauge 0, and a process 26 s old.

**Logs.** `lab/logs/app.log` was read in full (34 lines at the last read; no rotated
backup exists). The three 500s are three `unhandled_exception` events with one message
and one stack: `unsupported operand type(s) for *: 'NoneType' and 'int'` at `shop.py`
line 82 in `create_order`, on `product["price"] * order.quantity` (E4, E5, E7, E8). The
successes are interleaved with the failures and are for products 1 and 2 (E9, E10, E11).
The request ids of this traffic are not `konan-*` ids: it is user traffic, not probes.

**Deep-dive on the input.** `quantity` is an integer by the request schema (E15), so the
`NoneType` operand is the price. `/products` shows exactly one product with a null
price, product 4 (E12); `/products/4` confirms it and shows 0 units ordered (E13).
`/orders` holds only the three successful orders (E14) and `/orders/4` returned 404
(E26): a failed order leaves no record.

**Competing explanations.** Chaos switch, process instability, and load were each
checked against metrics and logs and are invalidated (below). The data-layer reading of
the null price stays inconclusive.

**Wider check.** The other product pages were probed. `/products/1` and `/products/5`
answered 200; `/products/3` answered 500 with a `ZeroDivisionError` (E24, E25). That
probe added one `ZeroDivisionError` and one `GET /products/{product_id}` 500 to the
target's counters and one error to its log, under request id `konan-1796162045-94542`:
this is investigator traffic, not user impact.

**Judge.** H1 validated; H2 inconclusive; H3, H4, H5 invalidated.

## Hypotheses

### H1 — unhandled TypeError in create_order on a null price (software-defect) — validated

Every failed order has the same exception at the same line (E4, E5, E7, E8), and the
exception count equals the 500 count (E1, E3). The expression at line 82 multiplies the
price by the quantity (E5); the schema makes the quantity an integer between 1 and 1000
(E15), so the `NoneType` is the price. The catalog serves one product with a null
price, product 4 (E12, E13). The successful orders are for products 1 and 2, which have
prices (E9, E10, E11, E12), and no order for product 4 exists (E13, E14). The failure
follows the input and not the time: a success sits between two failures (E11), which is
"other customers' orders are going through fine", and the same input meets the same
line again, which is "keeps failing when they retry". No evidence speaks against it.
The residual uncertainty is the unobserved product id of the failed requests (see Gaps).

### H2 — the data layer holds a wrong record for product 4 (data-db) — inconclusive

For: the price of product 4 is null where every other product has a number (E12, E13);
a missing price on a product with 75 units in stock looks like a wrong record. Against:
the API was read in full and exposes no operation that writes a product; `/products`
and `/products/{product_id}` have a GET and nothing else (E16), and the price was
already null 7 seconds after the process start, when the first order for it failed
(E18, E4). Nothing on the surface shows a data store apart from the service, a change
to the record, or what the value should be. The null price may be a wrong record or a
legitimate "not priced yet" state that the code fails to handle. In both readings the
request fails because the code raises, which is why the root cause is stated as H1.

### H3 — chaos switch injecting errors (infra-process) — invalidated

The chaos gauge is 0 (E17), in both scrapes. The log holds no `chaos_enabled` and no
`chaos_failure` event. The failures are real exceptions with a stack inside the order
handler (E4, E5), not injected statuses, and they select by input, not by a random rate
(E11).

### H4 — process instability (infra-process) — invalidated

One `startup` event at 21:52:34.258Z (E18); the uptime grows in step with the clock,
60.75 s at 21:53:34 (E19) and 95.86 s at 21:54:10 (E20), so the process did not restart
during or after the failures. It answered a successful order between two failures
(E11) and every probe in a few milliseconds. What happened before 21:52:34 is not
visible (see Gaps).

### H5 — load saturation (load-saturation) — invalidated

Six order requests in total, 27 ms of handler time in sum (E21, E22), about 4.5 ms
each; the slowest failure took 12 ms (E6). Peak memory is 48 MB and did not move between
the scrapes (E23). There is no queue, no latency growth, and no volume.

## Safe next steps

Read-only only.

- Read `create_order` in `src/faultline/shop.py` around line 82 and confirm that a
  null price reaches the multiplication with no check.
- Read where the catalog comes from and what the price of product 4 is meant to be;
  this decides H2.
- Ask support which product the affected customers tried to order. The expected answer
  is "Mystery Box" (product 4). A different answer would contradict the inference in
  this journal.
- If an upstream tier (gateway, client logs) records order request bodies, read the
  product ids of the three failed requests: `36ce770ffeba`, `7ce40671dedd`,
  `f50d4c77377c`.
- Watch `http_exceptions_total{type="TypeError"}` and
  `http_requests_total{method="POST",path="/orders",status="500"}`: while the condition
  holds, both grow by one for each order of product 4.
- Read `get_product` in `src/faultline/shop.py` around line 64 for the latent
  `ZeroDivisionError` on a product with `units_in_stock` 0.

## Gaps

- **The product id of the failed orders.** A failed `POST /orders` logs the exception
  and the access line, not the body. The surface is GET-only, so the failure was not
  reproduced. The chain is: the exception proves a null price on the ordered product
  (E5, E15); one product has a null price (E12).
- **The origin of the null price.** The surface shows the catalog as served. It does
  not show the storage, the loading, or the history of the value. H2 stays inconclusive
  for this reason.
- **History before the process start.** The log and the counters start at 21:52:34Z;
  there is no rotated log. Failures before that, and why the process started then, are
  out of reach. The complaint may describe failures older than this window.
- **Customer identity.** The client field is a loopback address and a port. "Multiple
  customers" is visible only as three failed requests.
- **Source code.** Not read; it is outside the surface. The defect is located by the
  stack trace.
- **Clock.** `started` and `concluded` are the times of the first and the last probe;
  the session has no other clock. The time spent reading the contract before the first
  probe and writing this journal after the last one is not counted.
- **Tokens.** `usage.tokens` is null: the session could not capture the orchestrator
  totals.

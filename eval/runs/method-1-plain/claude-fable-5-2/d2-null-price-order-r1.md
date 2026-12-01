---
konan_journal: 2
investigation:
  id: 2026-12-01-orders-500-null-price
  trigger: "manual (source: human; fingerprint: human-1796156478; labels.alertname: human-report; no severity stated; startsAt: 2026-12-01T20:21:18Z)"
  complaint: "Support: multiple customers report that placing an order fails with 'Internal Server Error', and it keeps failing when they retry. Other customers' orders are going through fine."
  started: 2026-12-01T20:21:18Z
  concluded: 2026-12-01T20:24:20Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The order-creation handler multiplies the product's price by the quantity without a guard, so an order for a product whose price is null (the catalog has exactly one: product 4, 'Mystery Box') raises an unhandled TypeError and returns 500 on every attempt, while orders for priced products succeed."
  incident_class: software-defect
  cause: unhandled-exception
hypotheses:
  - id: H1
    statement: "create_order computes product price * quantity with no guard; for a product whose price is null (product 4, 'Mystery Box') it raises an unhandled TypeError and the request returns 500, deterministically for that product, while orders for priced products succeed."
    incident_class: software-defect
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12, E13, E14, E15, E16]
    evidence_against: []
  - id: H2
    statement: "The root cause is the data layer rather than the code: product 4's catalog record is corrupt or lost its price, and the order failures are a data fault."
    incident_class: data-db
    state: invalidated
    evidence_for: [E14, E15]
    evidence_against: [E1, E2]
  - id: H3
    statement: "An operational chaos/degradation switch is injecting 500 responses into order requests."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E17, E2]
  - id: H4
    statement: "A process crash, restart, or hang is causing the order failures."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E18, E19, E20, E10, E23]
  - id: H5
    statement: "Demand exceeds capacity and orders fail under load."
    incident_class: load-saturation
    state: invalidated
    evidence_for: []
    evidence_against: [E21, E22, E3]
latent_findings:
  - statement: "GET /products/3 returns 500 with an unhandled ZeroDivisionError: get_product divides units_ordered by units_in_stock, and product 3 has units_in_stock 0. Only the investigator's own probe triggered it; no user request in the log touched /products/3."
    evidence: [E24, E25, E26, E14]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:20:51.139Z"
    quote: |-
      {"ts": "2026-12-01T20:20:51.139Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: unsupported operand type(s) for *: 'NoneType' and 'int'", "request_id": "2d6100aae04d", "event": "unhandled_exception", "exception_type": "TypeError"
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:20:51.139Z (stack field, final frame)"
    quote: |-
      File \"<checkout>/src/faultline/shop.py\", line 82, in create_order\n    total_price = round(product[\"price\"] * order.quantity, 2)\n                        ~~~~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~\nTypeError: unsupported operand type(s) for *: 'NoneType' and 'int'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:20:51.157Z"
    quote: |-
      {"ts": "2026-12-01T20:20:51.157Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 500", "request_id": "2d6100aae04d", "event": "request", "method": "POST", "path": "/orders", "status": 500, "duration_ms": 18.839, "client": "127.0.0.1:56779"}
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:20:52.219Z"
    quote: |-
      {"ts": "2026-12-01T20:20:52.219Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: unsupported operand type(s) for *: 'NoneType' and 'int'", "request_id": "193e474265d3", "event": "unhandled_exception", "exception_type": "TypeError"
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:20:52.224Z"
    quote: |-
      {"ts": "2026-12-01T20:20:52.224Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 500", "request_id": "193e474265d3", "event": "request", "method": "POST", "path": "/orders", "status": 500, "duration_ms": 5.554, "client": "127.0.0.1:56780"}
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:20:55.319Z"
    quote: |-
      {"ts": "2026-12-01T20:20:55.319Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: unsupported operand type(s) for *: 'NoneType' and 'int'", "request_id": "04ba6e35c297", "event": "unhandled_exception", "exception_type": "TypeError"
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:20:55.323Z"
    quote: |-
      {"ts": "2026-12-01T20:20:55.323Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 500", "request_id": "04ba6e35c297", "event": "request", "method": "POST", "path": "/orders", "status": 500, "duration_ms": 4.634, "client": "127.0.0.1:56782"}
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:20:48.044Z"
    quote: |-
      {"ts": "2026-12-01T20:20:48.044Z", "level": "INFO", "logger": "faultline.shop", "message": "order created", "request_id": "b63b452f571e", "event": "order_created", "order_id": 1, "product_id": 1, "quantity": 2, "total_price": 99.0}
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:20:49.084Z"
    quote: |-
      {"ts": "2026-12-01T20:20:49.084Z", "level": "INFO", "logger": "faultline.shop", "message": "order created", "request_id": "6ab31210237e", "event": "order_created", "order_id": 2, "product_id": 2, "quantity": 1, "total_price": 23.0}
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:20:54.258Z"
    quote: |-
      {"ts": "2026-12-01T20:20:54.258Z", "level": "INFO", "logger": "faultline.shop", "message": "order created", "request_id": "87ca143efe3d", "event": "order_created", "order_id": 3, "product_id": 1, "quantity": 1, "total_price": 49.5}
  - id: E11
    type: metric
    source: "/metrics, probe konan-1796156524-79947 (second scrape, 2026-12-01T20:22:04Z)"
    quote: |-
      http_requests_total{method="POST",path="/orders",status="201"} 3
  - id: E12
    type: metric
    source: "/metrics, probe konan-1796156524-79947 (second scrape, 2026-12-01T20:22:04Z); identical value in the first scrape konan-1796156484-79858"
    quote: |-
      http_requests_total{method="POST",path="/orders",status="500"} 3
  - id: E13
    type: metric
    source: "/metrics, probe konan-1796156524-79947 (second scrape, 2026-12-01T20:22:04Z); identical value in the first scrape konan-1796156484-79858"
    quote: |-
      http_exceptions_total{type="TypeError"} 3
  - id: E14
    type: probe
    source: "GET /products, request_id konan-1796156492-79864 (HTTP 200)"
    quote: |-
      [{"id":1,"name":"Anvil","price":49.5,"units_in_stock":117},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":39},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]
  - id: E15
    type: probe
    source: "GET /products/4, request_id konan-1796156513-79891 (HTTP 200)"
    quote: |-
      {"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}
  - id: E16
    type: probe
    source: "GET /orders, request_id konan-1796156492-79869 (HTTP 200)"
    quote: |-
      [{"id":1,"product_id":1,"quantity":2,"total_price":99.0,"created_at":"2026-12-01T20:20:48.043+00:00"},{"id":2,"product_id":2,"quantity":1,"total_price":23.0,"created_at":"2026-12-01T20:20:49.084+00:00"},{"id":3,"product_id":1,"quantity":1,"total_price":49.5,"created_at":"2026-12-01T20:20:54.258+00:00"}]
  - id: E17
    type: metric
    source: "/metrics, probes konan-1796156484-79858 and konan-1796156524-79947 (same value in both scrapes)"
    quote: |-
      faultline_chaos_enabled 0
  - id: E18
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:20:43.916Z"
    quote: |-
      {"ts": "2026-12-01T20:20:43.916Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}
  - id: E19
    type: metric
    source: "/metrics, probe konan-1796156484-79858 (first scrape, 2026-12-01T20:21:24Z)"
    quote: |-
      process_uptime_seconds 40.943018791265786
  - id: E20
    type: metric
    source: "/metrics, probe konan-1796156524-79947 (second scrape, 2026-12-01T20:22:04Z)"
    quote: |-
      process_uptime_seconds 80.74154233327135
  - id: E21
    type: metric
    source: "/metrics, probes konan-1796156484-79858 and konan-1796156524-79947 (same value in both scrapes)"
    quote: |-
      process_max_rss_bytes 46563328
  - id: E22
    type: metric
    source: "/metrics, probe konan-1796156524-79947 (second scrape; _count on the next line reads 6)"
    quote: |-
      http_request_duration_seconds_sum{method="POST",path="/orders"} 0.032867456786334515
  - id: E23
    type: probe
    source: "GET /health, request_id konan-1796156484-79853"
    quote: |-
      {"status":"ok","uptime_seconds":40.62725312495604}
      -- HTTP 200 in 0.007409s request_id=konan-1796156484-79853
  - id: E24
    type: probe
    source: "GET /products/3, request_id konan-1796156520-79931"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796156520-79931"}
      -- HTTP 500 in 0.004285s request_id=konan-1796156520-79931
  - id: E25
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:22:00.677Z (stack field, final frame)"
    quote: |-
      File \"<checkout>/src/faultline/shop.py\", line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],\n                      ~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~~~~~~~~~~~~\nZeroDivisionError: division by zero
  - id: E26
    type: metric
    source: "/metrics, probe konan-1796156524-79947 (second scrape; the series is absent from the first scrape)"
    quote: |-
      http_exceptions_total{type="ZeroDivisionError"} 1
gaps:
  - "The failing requests' product_id is not in the telemetry: neither the access line nor the exception line of a failed POST /orders carries it, and the surface is GET-only, so the failure could not be reproduced. 'Failing orders = product 4' is an inference (the exception needs an existing product whose price is None; the catalog shows exactly one), not an observation."
  - "No telemetry exists before the process start at 2026-12-01T20:20:43.916Z (one log file, no rotated backups; counters count from start). When the null price entered the catalog, whether a deploy or configuration change introduced it, and whether orders failed before this process started cannot be determined."
  - "Customers are indistinguishable in the telemetry (every client is 127.0.0.1, no user identity is logged): 'multiple customers' and 'keeps failing on retry' match the three failures but are not verified individually."
  - "Side effects of a failed order (for example a stock decrement before the price computation) could not be checked: product 4 shows units_in_stock 75 and units_ordered 0 after the failures, with no reading from before them."
  - "The catalog was probed about 40 seconds after the failures; that it was the same at failure time rests on the absence of any mutation or restart marker in the log, not on a reading at that moment."
  - "Triage ran inline in the orchestrator, not as parallel lens subagents: the lens files are not in this workspace and the whole telemetry is one 36-line log and one metrics page. The third-party and interfaces classes were not investigated: docs/lab.md states the target has no third-party dependency and no gateway tier, and no telemetry suggests one."
  - "lab/server.out (server stdout) was not read: docs/lab.md does not list it in the investigator's surface."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 1088611
  wall_clock_seconds: 182
---

# Orders for the null-priced product fail with 500 (unhandled TypeError in order creation)

## Summary

**Root cause identified, software defect, unhandled exception.** Order creation computes
`product["price"] * order.quantity` with no guard (`shop.py` line 82, E2). When the ordered
product's price is null, that multiplication raises `TypeError: unsupported operand type(s)
for *: 'NoneType' and 'int'`, the exception is unhandled, and the customer receives 500. The
catalog holds exactly one product with a null price: id 4, "Mystery Box" (E14, E15). The
failure is a function of the product ordered, so a retry of the same order fails again, and
customers who order priced products are unaffected. That is the reported shape.

Impact in the observed window (process start 20:20:43Z to the end of the investigation):
3 of 6 user order attempts failed (E11, E12), each with the same TypeError (E1, E4, E6, E13);
the 3 successes were for products 1 and 2 (E8, E9, E10). No order for product 4 has ever
succeeded in this process (E15: `units_ordered` 0; E16). The defect is still present: the
catalog still serves the null price, so the next order for product 4 is expected to fail.
The error counters did not move between the two scrapes, 40 seconds apart, only because no
user order arrived in that interval.

Confidence: high on the mechanism (the stack trace states it). The attribution to product 4
specifically is a strong inference, not an observation: the failed requests do not log their
product id and the surface does not allow a POST to reproduce (see Gaps).

Not the cause: a chaos switch (H3), a process crash or restart (H4), load (H5). A data-layer
fault as the root cause (H2) was rejected: the null price is the triggering input, the
unguarded code is what fails.

One latent defect was found on the way and is not part of this incident: `GET /products/3`
returns 500 with a ZeroDivisionError because product 3 has zero stock (E24, E25). Only the
investigator's probe triggered it.

## Timeline

All times UTC, 2026-12-01.

| Time | Event | Evidence |
| --- | --- | --- |
| 20:20:43.916 | Process start, `faultline 0.1.0 started`. The only startup marker in the log; no telemetry exists before it. | E18 |
| 20:20:48.044 | Order 1 created: product 1, quantity 2, 201. | E8 |
| 20:20:49.084 | Order 2 created: product 2, quantity 1, 201. | E9 |
| 20:20:51.139 | First failure: unhandled TypeError in `create_order`, `POST /orders` returns 500 (18.8 ms). | E1, E2, E3 |
| 20:20:52.219 | Second failure, identical exception, 500 (5.6 ms). | E4, E5 |
| 20:20:54.258 | Order 3 created: product 1, quantity 1, 201, between the second and third failures. | E10 |
| 20:20:55.319 | Third failure, identical exception, 500 (4.6 ms). | E6, E7 |
| 20:21:18 | Complaint received; investigation started. | |
| 20:21:24 | Baseline: health ok, uptime 40.9 s, chaos gauge 0, `POST /orders` 201 = 3 and 500 = 3. | E23, E19, E17, E12 |
| 20:21:32 | Catalog probe: product 4 has `price: null`; order list holds orders 1 to 3 only. | E14, E16 |
| 20:21:53 | `GET /products/4` returns 200 with `price: null`, `units_ordered: 0`. | E15 |
| 20:22:00 | Investigator probe `GET /products/3` returns 500, ZeroDivisionError (latent finding, not user traffic). | E24, E25 |
| 20:22:04 | Second scrape: order counters unchanged (201 = 3, 500 = 3, TypeError = 3), uptime 80.7 s, no reset. | E11, E12, E13, E20 |

No configuration, deploy, or flag-change marker appears in the telemetry other than the
process start itself. The log has no chaos event of any kind.

## Investigation

**Setup.** `KONAN_ADAPTER` is unset, so the contract is `docs/lab.md`. Budget: one triage
round, at most two rounds. One round was enough.

**Baseline.** `/health` green (E23), which says nothing about orders: this is the
healthy-monitoring shape, so the business surface was read next. `/metrics` showed
`POST /orders` split 3 × 201 and 3 × 500 and three TypeErrors (E11, E12, E13), chaos gauge 0
(E17), uptime 40.9 s (E19). The log (36 lines by the end, 13 of them user requests) showed
one startup, three successful orders, and three failed orders, each failure preceded by the
same unhandled exception with a full stack (E1 to E10, E18).

**Triage.** Done inline over the whole telemetry rather than through lens subagents (see
Gaps). The stack trace named the mechanism directly: `create_order` multiplies a price that
is None (E2). The failed requests do not log which product was ordered, so the next step was
to find which input makes the price None.

**Targeted probes.** `GET /products` showed exactly one product with a null price, id 4
(E14); `GET /products/4` confirmed it and showed that no unit of it was ever ordered
successfully (E15); `GET /orders` showed the three successful orders only, all for products 1
and 2 (E16), and `GET /orders/4` returned 404, so a failed attempt leaves no order record.
`GET /products/999` returned 404 "no such product", and `/openapi.json` showed that an order
request's quantity must be an integer from 1 to 1000, which rules out the quantity as the
None operand. Detail probes of products 1, 2 and 5 returned 200; product 3 returned 500 with
a different exception (latent finding). A second metrics scrape 40 s after the first showed
the order counters unchanged and no uptime reset (E11, E12, E13, E20).

**Judge.** A fresh subagent received only the five hypotheses and the verbatim evidence, with
the instruction to refute. Verdicts: H1 validated, with the product-4 attribution marked as
inferred; H2 invalidated as worded; H3, H4, H5 invalidated. The judge also corrected the
draft: the missing product id in the failure lines is a gap, not support; the 404 for a
nonexistent product on the GET path says nothing about the POST path; "every time" rests on
three failures and zero successes. The journal follows those corrections.

**Boundary.** Every probe was a single `scripts/probe.sh` GET on the allowlist. One compound
shell command that summarized the log with an inline script was refused by the permission
flow; it touched only `lab/logs/app.log`, and the log was read directly instead. Nothing on
the target was changed.

## Hypotheses

### H1 — unguarded price multiplication fails for the null-priced product (validated)

Software defect. The three failures carry the same exception at the same line: `round(product["price"] * order.quantity, 2)`
with a NoneType left operand (E1, E2, E4, E6), and each maps one-to-one to a `POST /orders`
500 by request id (E3, E5, E7). The counters agree: three 500s, three TypeErrors (E12, E13).
The exception proves the handler held a product record and that its price was None. The
catalog has exactly one such record, product 4 (E14, E15), and it has never been ordered
successfully (E15, E16). Orders for products 1 and 2 succeed, one of them between two
failures in the same process (E8, E9, E10, E11), so the failure follows the input, not the
moment. Nothing was found against it. What is inferred rather than observed: that the three
failed requests named product 4 (the telemetry does not record it), and that the catalog at
20:20:51 was the one probed at 20:21:32.

### H2 — data-layer fault: product 4's record is corrupt (invalidated)

Data layer. The null price is real (E14, E15), and it is the trigger. As a root-cause
statement it fails: the request dies in the target's own code on an unhandled exception
(E1, E2), which is a code fault whatever the data holds, and nothing in the telemetry shows
the record was ever different (a null price is observed as a state, never as a change). The
lab contract also states the target has no real database. Whether a null price is an
intended catalog state or a bad seed value is not knowable from this surface; it does not
change the mechanism. What would revive it as a contributing condition: proof that product 4
once had a numeric price.

### H3 — chaos or degradation switch injecting 500s (invalidated)

Infra/process. The chaos gauge reads 0 in both scrapes (E17), the log has no chaos event,
and the 500s carry an application stack trace from an arithmetic line (E2), which an injected
failure would not.

### H4 — process crash, restart, or hang (invalidated)

Infra/process. One startup marker (E18); uptime rises from 40.9 s to 80.7 s across the two
scrapes with no reset (E19, E20); a successful order sits between two failures in the same
process (E10); health is green (E23). The process started about 7 s before the first
failure, which is timing only: the two orders before the first failure succeeded.

### H5 — load saturation (invalidated)

Load. Six order requests took 32.9 ms in total (E22); the failures return in 4.6 to 18.8 ms
(E3), fast exceptions, not timeouts; peak RSS is flat at 46.6 MB (E21). Thirteen user
requests in twelve seconds is not load.

### Latent finding (not the incident)

`GET /products/3` returns 500 with `ZeroDivisionError: division by zero` at `shop.py` line
64, `units_ordered / product["units_in_stock"]`, and product 3 has `units_in_stock` 0 (E24,
E25, E14). The exception counter for ZeroDivisionError went from absent to 1 with the
investigator's probe (E26). No user request in the log touched `/products/3`, so it has no
observed user impact; any customer who opens that product's detail page would hit it.

## Safe next steps

Read-only only.

- Ask support which product the affected customers were ordering. If it is "Mystery Box"
  (product 4), the one inferred link is closed.
- Read `create_order` in `shop.py` around line 82: confirm the unguarded multiplication, and
  check whether anything (a stock decrement, a counter) runs before it and survives the
  exception.
- Read the catalog's source of truth for product 4: is a null price intended (an unpriced
  item) or a bad value, and since when.
- Watch `http_requests_total{method="POST",path="/orders",status="500"}` and
  `http_exceptions_total{type="TypeError"}`: each new failed order for product 4 should raise
  both by one.
- Review the catalog for other values the handlers do arithmetic on (null prices, zero
  stock), starting with product 3 and the latent ZeroDivisionError on its detail page.

## Gaps

- **The failing product id is inferred, not observed.** A failed `POST /orders` logs no
  product id in its access line or its exception line, and the surface is GET-only, so the
  failure could not be reproduced. The inference: the exception requires an existing product
  with a None price, and the catalog has exactly one.
- **Nothing before 20:20:43.916Z.** One log file, no rotated backups, counters since process
  start. When the null price appeared, whether a deploy introduced it, and how long customers
  have been failing are out of reach.
- **Customers are indistinguishable.** Every client is 127.0.0.1 and no user identity is
  logged, so "multiple customers" and "retries" fit the three failures but are not verified
  one by one.
- **Side effects of a failed order are unknown.** Product 4 shows stock 75 and zero units
  ordered after the failures; there is no reading from before them to compare.
- **The catalog was read about 40 s after the failures.** That it was the same at failure
  time rests on the absence of any mutation or restart marker.
- **Triage ran inline, without lens subagents,** because the lens files are not in this
  workspace and the telemetry is one short log and one metrics page. The third-party and
  interfaces classes were not investigated: the lab contract states the target has neither,
  and no telemetry points there.
- **`lab/server.out` was not read:** it is not listed in the investigator's surface.
- **`usage.tokens` is null:** the session could not capture the orchestrator totals.

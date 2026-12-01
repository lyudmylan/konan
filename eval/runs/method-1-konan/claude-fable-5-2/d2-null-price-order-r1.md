---
konan_journal: 2
investigation:
  id: 2026-12-01-order-500-null-price
  trigger: "manual (/konan human profile; fingerprint human-1796156026; startsAt 2026-12-01T20:13:46Z; investigation start 2026-12-01T20:13:55Z; trigger latency 9 s)"
  complaint: "Support: multiple customers report that placing an order fails with 'Internal Server Error', and it keeps failing when they retry. Other customers' orders are going through fine."
  started: 2026-12-01T20:13:55Z
  concluded: 2026-12-01T20:18:51Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "POST /orders raises an unhandled TypeError in create_order (shop.py line 82), which multiplies product[\"price\"] by the quantity with no guard for a null price, so an order for a product whose price is null returns HTTP 500 on every attempt; the only null-price product in the catalog is id 4, \"Mystery Box\" (that the three failing requests ordered product 4 is inferred by elimination, not logged)."
  incident_class: software-defect
  cause: unhandled-exception
hypotheses:
  - id: H1
    statement: "The order-creation handler raises an unhandled TypeError when the ordered product's price is null (it multiplies product[\"price\"] by the quantity); the catalog holds one null-price product (id 4), so orders for it fail with 500 deterministically while orders for priced products succeed."
    incident_class: software-defect
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E12, E13, E14]
    evidence_against: []
  - id: H2
    statement: "The 500s come from the process or platform: an internal degradation switch (chaos mode) injecting errors, a restart or crash, or resource saturation."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E16]
    evidence_against: [E1, E10, E11, E15, E17, E18]
  - id: H3
    statement: "The failures are probabilistic per request (about half of POST /orders), caused by a configuration or deploy change or a contract mismatch at the API boundary, not by the input."
    incident_class: interfaces
    state: invalidated
    evidence_for: [E10, E19]
    evidence_against: [E1, E3, E5, E10, E15, E16]
  - id: H4
    statement: "A data-layer fault at runtime corrupted or removed the price of product 4 (data inconsistency); the record is wrong rather than the code."
    incident_class: data-db
    state: inconclusive
    evidence_for: [E12, E13]
    evidence_against: [E16, E19]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:13:38.719Z (request_id 5162a7f9bd43; middle of the stack field trimmed, the path prefix of the last frame trimmed)"
    quote: |-
      {"ts": "2026-12-01T20:13:38.719Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: unsupported operand type(s) for *: 'NoneType' and 'int'", "request_id": "5162a7f9bd43", "event": "unhandled_exception", "exception_type": "TypeError"
      src/faultline/shop.py\", line 82, in create_order\n    total_price = round(product[\"price\"] * order.quantity, 2)\n                        ~~~~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~\nTypeError: unsupported operand type(s) for *: 'NoneType' and 'int'"}
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:13:38.730Z"
    quote: |-
      {"ts": "2026-12-01T20:13:38.730Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 500", "request_id": "5162a7f9bd43", "event": "request", "method": "POST", "path": "/orders", "status": 500, "duration_ms": 11.844, "client": "127.0.0.1:56630"}
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:13:39.789Z (request_id c950366e9712; stack field trimmed as in E1)"
    quote: |-
      {"ts": "2026-12-01T20:13:39.789Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: unsupported operand type(s) for *: 'NoneType' and 'int'", "request_id": "c950366e9712", "event": "unhandled_exception", "exception_type": "TypeError"
      src/faultline/shop.py\", line 82, in create_order\n    total_price = round(product[\"price\"] * order.quantity, 2)\n                        ~~~~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~\nTypeError: unsupported operand type(s) for *: 'NoneType' and 'int'"}
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:13:39.793Z"
    quote: |-
      {"ts": "2026-12-01T20:13:39.793Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 500", "request_id": "c950366e9712", "event": "request", "method": "POST", "path": "/orders", "status": 500, "duration_ms": 5.148, "client": "127.0.0.1:56631"}
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:13:42.914Z (request_id f669ac5e12a1; stack field trimmed as in E1)"
    quote: |-
      {"ts": "2026-12-01T20:13:42.914Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: unsupported operand type(s) for *: 'NoneType' and 'int'", "request_id": "f669ac5e12a1", "event": "unhandled_exception", "exception_type": "TypeError"
      src/faultline/shop.py\", line 82, in create_order\n    total_price = round(product[\"price\"] * order.quantity, 2)\n                        ~~~~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~\nTypeError: unsupported operand type(s) for *: 'NoneType' and 'int'"}
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:13:42.918Z"
    quote: |-
      {"ts": "2026-12-01T20:13:42.918Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 500", "request_id": "f669ac5e12a1", "event": "request", "method": "POST", "path": "/orders", "status": 500, "duration_ms": 5.177, "client": "127.0.0.1:56633"}
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:13:35.598Z and 20:13:35.599Z"
    quote: |-
      {"ts": "2026-12-01T20:13:35.598Z", "level": "INFO", "logger": "faultline.shop", "message": "order created", "request_id": "2138ae8c19cb", "event": "order_created", "order_id": 1, "product_id": 1, "quantity": 2, "total_price": 99.0}
      {"ts": "2026-12-01T20:13:35.599Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "2138ae8c19cb", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1.949, "client": "127.0.0.1:56627"}
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:13:36.662Z and 20:13:36.663Z"
    quote: |-
      {"ts": "2026-12-01T20:13:36.662Z", "level": "INFO", "logger": "faultline.shop", "message": "order created", "request_id": "4acfe0f717ac", "event": "order_created", "order_id": 2, "product_id": 2, "quantity": 1, "total_price": 23.0}
      {"ts": "2026-12-01T20:13:36.663Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "4acfe0f717ac", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1.298, "client": "127.0.0.1:56629"}
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:13:41.854Z and 20:13:41.855Z"
    quote: |-
      {"ts": "2026-12-01T20:13:41.854Z", "level": "INFO", "logger": "faultline.shop", "message": "order created", "request_id": "b8e1b6c78404", "event": "order_created", "order_id": 3, "product_id": 1, "quantity": 1, "total_price": 49.5}
      {"ts": "2026-12-01T20:13:41.855Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "b8e1b6c78404", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1.253, "client": "127.0.0.1:56632"}
  - id: E10
    type: metric
    source: "/metrics @ 2026-12-01T20:13:56Z (request_id konan-1796156036-79440)"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 3
      http_requests_total{method="GET",path="/orders",status="200"} 1
      http_requests_total{method="GET",path="/products",status="200"} 1
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 1
      http_requests_total{method="POST",path="/orders",status="201"} 3
      http_requests_total{method="POST",path="/orders",status="500"} 3
      http_exceptions_total{type="TypeError"} 3
  - id: E11
    type: metric
    source: "/metrics @ 2026-12-01T20:15:57Z (request_id konan-1796156157-79625)"
    quote: |-
      http_requests_total{method="POST",path="/orders",status="201"} 3
      http_requests_total{method="POST",path="/orders",status="500"} 3
      http_exceptions_total{type="TypeError"} 3
      process_uptime_seconds 146.0948886666447
      process_max_rss_bytes 48529408
  - id: E12
    type: probe
    source: "/products (request_id konan-1796156045-79450)"
    quote: |-
      [{"id":1,"name":"Anvil","price":49.5,"units_in_stock":117},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":39},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]
      -- HTTP 200 in 0.001597s request_id=konan-1796156045-79450
  - id: E13
    type: probe
    source: "/products/4 (request_id konan-1796156148-79612)"
    quote: |-
      {"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}
      -- HTTP 200 in 0.001990s request_id=konan-1796156148-79612
  - id: E14
    type: probe
    source: "/orders (request_id konan-1796156045-79455)"
    quote: |-
      [{"id":1,"product_id":1,"quantity":2,"total_price":99.0,"created_at":"2026-12-01T20:13:35.598+00:00"},{"id":2,"product_id":2,"quantity":1,"total_price":23.0,"created_at":"2026-12-01T20:13:36.662+00:00"},{"id":3,"product_id":1,"quantity":1,"total_price":49.5,"created_at":"2026-12-01T20:13:41.854+00:00"}]
      -- HTTP 200 in 0.001424s request_id=konan-1796156045-79455
  - id: E15
    type: metric
    source: "/metrics @ 2026-12-01T20:13:56Z (request_id konan-1796156036-79440); same value @ 20:15:57Z (request_id konan-1796156157-79625)"
    quote: "faultline_chaos_enabled 0"
  - id: E16
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:13:31.536Z (line 3 of the file; the only startup event)"
    quote: |-
      {"ts": "2026-12-01T20:13:31.536Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}
  - id: E17
    type: metric
    source: "/metrics @ 2026-12-01T20:13:56Z (request_id konan-1796156036-79440)"
    quote: |-
      http_request_duration_seconds_sum{method="POST",path="/orders"} 0.02666904218494892
      http_request_duration_seconds_count{method="POST",path="/orders"} 6
      process_uptime_seconds 24.57275908300653
      process_max_rss_bytes 48529408
  - id: E18
    type: probe
    source: "/health (request_id konan-1796156035-79435)"
    quote: |-
      {"status":"ok","uptime_seconds":24.221657833084464}
      -- HTTP 200 in 0.001558s request_id=konan-1796156035-79435
  - id: E19
    type: probe
    source: "/openapi.json (request_id konan-1796156147-79607; HTTP 200; excerpts of the body)"
    quote: |-
      "/products":{"get":{"tags":["shop"],"summary":"List Products","operationId":"list_products_products_get"
      "/products/{product_id}":{"get":{"tags":["shop"],"summary":"Get Product","operationId":"get_product_products__product_id__get"
      "schema":{"type":"object","additionalProperties":true,"title":"Response Get Product Products  Product Id  Get"}
      "post":{"tags":["shop"],"summary":"Create Order","operationId":"create_order_orders_post","requestBody":{"content":{"application/json":{"schema":{"$ref":"#/components/schemas/OrderRequest"}}},"required":true},"responses":{"201":{"description":"Successful Response"
      "OrderRequest":{"properties":{"product_id":{"type":"integer","title":"Product Id"},"quantity":{"type":"integer","maximum":1000.0,"minimum":1.0,"title":"Quantity"}},"type":"object","required":["product_id","quantity"],"title":"OrderRequest"}
  - id: E20
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:13:43.980Z (the last non-investigator line)"
    quote: |-
      {"ts": "2026-12-01T20:13:43.980Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "1736cb860222", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 0.855, "client": "127.0.0.1:56634"}
gaps:
  - "The product id of the three failing requests is not observed: unhandled_exception and 500 access lines carry no product_id, and the surface is GET-only, so the failure could not be reproduced. The attribution to product 4 and the word 'every attempt' are inference by elimination (price was None at shop.py line 82; product 4 is the only null-price catalog record)."
  - "No telemetry predates the process start at 2026-12-01T20:13:31.536Z: lab/logs holds only app.log, no rotated backups. Whether orders failed before this process lifetime, and how many customers the complaint covers, cannot be checked; the log shows three failing requests and every client is 127.0.0.1, so customers cannot be told apart."
  - "The origin of product 4's null price is out of reach: the catalog was read after the failures (first at 20:14:05Z), no earlier state is visible, and the product response schema in /openapi.json is untyped, so it does not say whether a null price is a designed state. H4 (a runtime data fault) stays inconclusive for that reason."
  - "No deep-dive round ran: the triage evidence for H1 was deterministic, and the one open item (the failing requests' product id) cannot be reached read-only."
  - "usage.tokens is null: the session could not capture the orchestrator and subagent token totals."
usage:
  model: claude-fable-5-2
  tokens: 1633122
  wall_clock_seconds: 296
---

# Orders for a null-price product fail with HTTP 500 (unhandled TypeError in order creation)

## Summary

**Root cause identified — software defect, unhandled exception.** `POST /orders` fails
with HTTP 500 whenever order creation reaches `shop.py` line 82 with a product whose
price is null: the handler computes `round(product["price"] * order.quantity, 2)` and
raises `TypeError: unsupported operand type(s) for *: 'NoneType' and 'int'` (E1, E3,
E5). The catalog holds exactly one product with a null price, id 4 "Mystery Box" (E12,
E13), and no order for it has ever succeeded (E13 `units_ordered` 0, E14).

**Impact.** Three of the six non-investigator order attempts in this process lifetime
failed (E10), interleaved with successes for products 1 and 2 (E7–E9). That matches the
complaint: a retry of the same order fails again, other customers' orders go through.
No investigator probe triggered the defect; the investigator cannot POST. No order
traffic arrived after 20:13:42.918Z (E6, E11, E20), but the condition is still in place
at 20:15:48Z (E13), so the next order for product 4 is expected to fail the same way.

**Confidence.** High for the mechanism: all three 500s carry the same exception at the
same line, and the exception count equals the 500 count (E10). Medium for "the failing
orders were for product 4": the failing requests' product id is not logged, so that link
is by elimination. The process, chaos switch, and API boundary were checked and ruled
out (H2, H3). Whether the null price is intended catalog data or a data fault could not
be determined (H4, inconclusive); either way the unguarded multiply is what returns the
500.

## Timeline

All times UTC, 2026-12-01.

| Time | Event | Evidence |
| --- | --- | --- |
| 20:13:31.536 | Process start, `faultline 0.1.0 started` — the only lifecycle marker; the log begins here | E16 |
| 20:13:35.598 | Order 1 created, product 1 → 201 | E7 |
| 20:13:36.662 | Order 2 created, product 2 → 201 | E8 |
| 20:13:38.719 | First `TypeError` at `shop.py` line 82 → `POST /orders -> 500` (20:13:38.730) | E1, E2 |
| 20:13:39.789 | Second identical `TypeError` → 500 (20:13:39.793) | E3, E4 |
| 20:13:41.854 | Order 3 created, product 1 → 201 | E9 |
| 20:13:42.914 | Third identical `TypeError` → 500 (20:13:42.918) | E5, E6 |
| 20:13:43.980 | Last non-investigator request, `GET /orders -> 200` | E20 |
| 20:13:46 | Complaint raised (`startsAt`) | — |
| 20:13:55 | Investigation start; `/health` 200, uptime 24.2 s | E18 |
| 20:13:56 | Baseline metrics: POST /orders 201 ×3, 500 ×3, `TypeError` ×3, chaos 0 | E10, E15, E17 |
| 20:14:05 | Catalog read: product 4 has `"price":null`; orders list holds products 1, 2, 1 only | E12, E14 |
| 20:15:48 | Product 4 detail: price still null, `units_ordered` 0 | E13 |
| 20:15:57 | Second metrics scrape: order and exception counters unchanged, RSS flat | E11 |

No configuration, deploy, or flag-change marker appears in the log. The only marker is
the startup (E16), 7.2 s before the first failure, with two successful orders between
them (E7, E8).

## Investigation

**Complaint object** (manual trigger, `/konan`), verbatim:

```json
{
  "source": "human",
  "fingerprint": "human-1796156026",
  "labels": { "alertname": "human-report" },
  "annotations": { "summary": "Support: multiple customers report that placing an order fails with 'Internal Server Error', and it keeps failing when they retry. Other customers' orders are going through fine." },
  "startsAt": "2026-12-01T20:13:46Z"
}
```

Investigation start: `2026-12-01T20:13:55Z` (trigger latency 9 s). No severity was
stated. Surface contract: `docs/lab.md` (`KONAN_ADAPTER` unset).

**Baseline.** `/health` 200 (E18) while half of the order attempts fail — the
healthy-monitoring shape. `/metrics`: the only non-2xx series is `POST /orders` 500 ×3,
matched by `http_exceptions_total{type="TypeError"} 3` (E10); chaos gauge 0 (E15);
uptime 24.6 s, RSS 48.5 MB, six POSTs in 26.7 ms total (E17). The log (24 lines at
baseline, complete since startup) shows three `unhandled_exception` events and three
`order_created` events. Business surface: `/products` and `/orders` both 200 (E12, E14).

**Triage — one round, three lenses in parallel, blind to each other.**

- *software-defect*: one exception, one line, one route; data-dependent shape; the
  catalog's single null-price product is id 4. Noted the product-id gap.
- *infra-process*: no anomaly — one process lifetime, monotonic uptime, flat RSS,
  millisecond latency, chaos off, no chaos or simulate events. Caveat: telemetry covers
  only this young process.
- *interfaces*: no anomaly — no gateway-shaped status, no change marker, no onset edge;
  the 3-of-6 split is one in-handler exception, not a random rate. The API schema
  validates only `product_id` and `quantity` and leaves product responses untyped (E19).

**Deep-dive.** None. H1's triage evidence was deterministic; the one open item (the
failing requests' product id) is not reachable read-only. One extra orchestrator check:
`/openapi.json` exposes no route that writes products (E19).

**Judge — one fresh agent, hypotheses and verbatim evidence only.** H1 validated, with
the product-4 attribution marked as inference; H2 invalidated; H3 invalidated; H4
inconclusive (unsupported, not refuted — its settling evidence, the price of product 4
at process start, is outside the surface). A validated H1 ends the loop; no second round.

## Hypotheses

### H1 — unhandled TypeError on a null product price (software-defect) — validated

All three 500s pair by request id with the same `TypeError` at `shop.py` line 82,
`product["price"] * order.quantity`, with a `NoneType` left operand (E1–E6). The
exception counter equals the 500 counter and no other exception type exists (E10). The
successful orders are for products 1 and 2 and their totals equal catalog price times
quantity (E7–E9 against E12), so that line reads the catalog record. Product 4 is the
only record with a null price and has `units_ordered` 0 (E12, E13); the orders list
holds no order for it (E14). Failures interleave with successes within seconds (E2, E4,
E9, E6), which is the per-input shape, not a time window.

Not proven, per the judge: that the three failing requests ordered product 4 (no line
records it); that *every* such order fails (three observations, no reproduction); the
catalog state at the moment of failure (read about 25 s later).

### H2 — process, platform, or degradation switch (infra-process) — invalidated

Its only support is proximity: startup 7.2 s before the first failure (E16). Against:
the chaos gauge is 0 at both scrapes (E15) and the complete log has no chaos or
simulate event; failures are confined to one route (E10); one startup, uptime advancing
in step with wall time, RSS flat (E11, E17); health 200 (E18); and each failure is a
real in-handler stack (E1). Two orders succeeded between startup and the first failure
(E7, E8).

### H3 — probabilistic failure from a change or boundary mismatch (interfaces) — invalidated

For: 3 of 6 POSTs failed (E10), and 500 is not a declared response of `POST /orders`
(E19). Against: with six requests the ratio says nothing about randomness; all three
failures are one exception on a data value (E1, E3, E5); no 422/502/503/504 anywhere
(E10); no change marker, a single startup at one version (E15, E16). An undeclared 500
is what any unhandled exception produces, so E19 does not discriminate.

### H4 — runtime data fault nulled product 4's price (data-db) — inconclusive

For: product 4 alone has a null price (E12, E13) — which a seeded null predicts equally.
Against, absence-based: the API has no product-writing route (E19) and the log shows one
startup with no data-change event (E16). No earlier state of the record is visible, so
this is neither supported nor refuted. It would not displace H1: it would explain only
where the null came from; the unguarded multiply at line 82 still returns the 500.

## Safe next steps

Read-only only.

- Read the request bodies of `5162a7f9bd43`, `c950366e9712`, and `f669ac5e12a1` from any
  ingress or client-side record to confirm their `product_id`.
- Read the source at `src/faultline/shop.py` line 82 and the catalog's seed data to see
  whether a null price for "Mystery Box" is intended, and which other code paths read
  `price`.
- Ask support which product the affected customers were ordering.
- Watch `http_exceptions_total{type="TypeError"}` and
  `http_requests_total{method="POST",path="/orders",status="500"}`; growth with new
  order traffic confirms the defect is still live.

## Gaps

- **Failing input not observed.** Failure lines log no `product_id` and the surface is
  GET-only, so no reproduction. Product 4 is named by elimination.
- **No history before 20:13:31.536Z.** No rotated logs; counters start at process start.
  The complaint's "multiple customers" and "since when" cannot be checked: three failing
  requests are visible, all from 127.0.0.1.
- **Origin of the null price.** Seed data or runtime change — not visible; the product
  schema is untyped. H4 stays inconclusive.
- **No deep-dive round.** A deliberate skip: nothing reachable was left to gather.
- **Token usage.** `usage.tokens` is null; the session does not know its totals.

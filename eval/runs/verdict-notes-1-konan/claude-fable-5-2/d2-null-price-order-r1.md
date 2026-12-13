---
konan_journal: 2
investigation:
  id: 2026-12-09-order-null-price-500
  trigger: manual
  complaint: "Support: multiple customers report that placing an order fails with 'Internal Server Error', and it keeps failing when they retry. Other customers' orders are going through fine."
  started: 2026-12-09T19:04:38Z
  concluded: 2026-12-09T19:06:39Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "create_order (shop.py line 82) multiplies product[\"price\"] by the quantity with no guard for a null price, so every order for product 4 \"Mystery Box\" (catalogue price null) raises an unhandled TypeError and answers 500, deterministically on each retry."
  incident_class: software-defect
  cause: unhandled-exception
hypotheses:
  - id: H1
    statement: "The order-creation code (create_order, shop.py line 82) multiplies product[\"price\"] by the quantity without handling a null price; an order for the one product whose catalogue price is null (product 4 \"Mystery Box\") raises an unhandled TypeError and answers 500, deterministic per input, while orders for priced products succeed."
    incident_class: software-defect
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12, E21, E22]
    evidence_against: []
  - id: H2
    statement: "An operational degradation switch (chaos mode) inside the target injects 500 errors on a fraction of requests (3 of 6 POST /orders failed, interleaved with successes)."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E1, E2]
    evidence_against: [E13, E14, E15, E4, E5, E7, E8]
  - id: H3
    statement: "The process crashed or restarted and the order failures come from a process lifecycle fault (restart loop, a hung or half-started process)."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E16, E17]
    evidence_against: [E16, E17, E18, E11, E20]
evidence:
  - id: E1
    type: metric
    source: "/metrics scrape, request_id=konan-1796843089-43272 @ 2026-12-09T19:04:49Z"
    quote: |-
      http_requests_total{method="POST",path="/orders",status="500"} 3
  - id: E2
    type: metric
    source: "/metrics scrape, request_id=konan-1796843089-43272 @ 2026-12-09T19:04:49Z"
    quote: |-
      http_requests_total{method="POST",path="/orders",status="201"} 3
  - id: E3
    type: metric
    source: "/metrics scrape, request_id=konan-1796843089-43272 @ 2026-12-09T19:04:49Z"
    quote: |-
      http_exceptions_total{type="TypeError"} 3
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:04:25.324Z"
    quote: |-
      "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: unsupported operand type(s) for *: 'NoneType' and 'int'", "request_id": "d5ea66a4d65a", "event": "unhandled_exception", "exception_type": "TypeError"
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:04:25.324Z, stack field (identical text in all 3 unhandled_exception lines)"
    quote: |-
      File \"<checkout>/src/faultline/shop.py\", line 82, in create_order\n    total_price = round(product[\"price\"] * order.quantity, 2)\n                        ~~~~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~\nTypeError: unsupported operand type(s) for *: 'NoneType' and 'int'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:04:25.336Z"
    quote: |-
      "message": "POST /orders -> 500", "request_id": "d5ea66a4d65a", "event": "request", "method": "POST", "path": "/orders", "status": 500, "duration_ms": 12.433, "client": "127.0.0.1:60439"
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:04:26.389Z"
    quote: |-
      "message": "unhandled exception: unsupported operand type(s) for *: 'NoneType' and 'int'", "request_id": "aa6e79615658", "event": "unhandled_exception", "exception_type": "TypeError"
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:04:29.500Z"
    quote: |-
      "message": "unhandled exception: unsupported operand type(s) for *: 'NoneType' and 'int'", "request_id": "522c7edb406e", "event": "unhandled_exception", "exception_type": "TypeError"
  - id: E9
    type: probe
    source: "/products, request_id=konan-1796843096-43300, HTTP 200"
    quote: |-
      [{"id":1,"name":"Anvil","price":49.5,"units_in_stock":117},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":39},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]
  - id: E10
    type: probe
    source: "/products/4, request_id=konan-1796843112-43317, HTTP 200"
    quote: |-
      {"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}
  - id: E11
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:04:28.447Z (the other two order_created lines, at 19:04:22.213Z and 19:04:23.271Z, are for product_id 1 and product_id 2)"
    quote: |-
      "message": "order created", "request_id": "221f035207b7", "event": "order_created", "order_id": 3, "product_id": 1, "quantity": 1, "total_price": 49.5
  - id: E12
    type: probe
    source: "/orders, request_id=konan-1796843095-43295, HTTP 200"
    quote: |-
      [{"id":1,"product_id":1,"quantity":2,"total_price":99.0,"created_at":"2026-12-09T19:04:22.213+00:00"},{"id":2,"product_id":2,"quantity":1,"total_price":23.0,"created_at":"2026-12-09T19:04:23.271+00:00"},{"id":3,"product_id":1,"quantity":1,"total_price":49.5,"created_at":"2026-12-09T19:04:28.447+00:00"}]
  - id: E13
    type: metric
    source: "/metrics scrapes, request_id=konan-1796843089-43272 and request_id=konan-1796843113-43322"
    quote: |-
      faultline_chaos_enabled 0
  - id: E14
    type: log
    source: "lab/logs/app.log, whole file from 2026-12-09T19:04:18.348Z (no rotated backups exist); output of grep -cE '\"event\": \"(chaos_enabled|chaos_disabled|chaos_failure|simulated_exception)\"'"
    quote: "0"
  - id: E15
    type: log
    source: "lab/logs/app.log, whole file from 2026-12-09T19:04:18.348Z; output of grep -c '\"status\": 50[234]'"
    quote: "0"
  - id: E16
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:04:18.348Z (the only startup line of the file)"
    quote: |-
      "logger": "faultline.app", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"
  - id: E17
    type: metric
    source: "/metrics scrape, request_id=konan-1796843089-43272 @ 2026-12-09T19:04:49Z; the scrape request_id=konan-1796843113-43322 about 23 s later read process_uptime_seconds 55.29699525004253"
    quote: |-
      process_uptime_seconds 31.616748166736215
  - id: E18
    type: probe
    source: "/health, request_id=konan-1796843089-43267, HTTP 200"
    quote: |-
      {"status":"ok","uptime_seconds":30.95156649965793}
  - id: E19
    type: metric
    source: "/metrics scrape, request_id=konan-1796843113-43322 (order counters unchanged after the investigator's probes)"
    quote: |-
      http_requests_total{method="POST",path="/orders",status="500"} 3
  - id: E20
    type: metric
    source: "/metrics scrape, request_id=konan-1796843089-43272 @ 2026-12-09T19:04:49Z"
    quote: |-
      process_max_rss_bytes 47284224
  - id: E21
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:04:26.394Z"
    quote: |-
      "message": "POST /orders -> 500", "request_id": "aa6e79615658", "event": "request", "method": "POST", "path": "/orders", "status": 500, "duration_ms": 5.48, "client": "127.0.0.1:60440"
  - id: E22
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:04:29.504Z"
    quote: |-
      "message": "POST /orders -> 500", "request_id": "522c7edb406e", "event": "request", "method": "POST", "path": "/orders", "status": 500, "duration_ms": 5.178, "client": "127.0.0.1:60442"
gaps:
  - "The product id of a failed POST /orders is not logged (access lines carry no request body): product 4 is inferred as the failing input because it is the only catalogue product with a null price and has units_ordered 0, not observed on a failing request."
  - "The surface is GET-only, so the failure was not reproduced by placing an order for product 4; determinism on retry follows from the code path in the stack trace, and the three failures carry no customer identity (three client ports), so 'the same customer retried' and 'multiple customers' could not be confirmed."
  - "Telemetry covers one process life that began at 2026-12-09T19:04:18Z (no rotated log backups); failures that customers saw before that start are out of reach."
  - "Whether the null price of product 4 is an intended catalogue state or a bad record could not be determined from the surface; the missing guard in the code is a defect in both cases."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 531386
  wall_clock_seconds: 121
---

# Orders for the null-priced product "Mystery Box" fail with 500 (unhandled TypeError in create_order)

## Summary

**Root cause identified** (software-defect, `unhandled-exception`). The order-creation
code computes `total_price = round(product["price"] * order.quantity, 2)` at
`shop.py` line 82 with no guard for a missing price (E5). Product 4 "Mystery Box" is
the only catalogue product whose price is `null` (E9, E10), so an order for it raises
`TypeError: unsupported operand type(s) for *: 'NoneType' and 'int'` and the customer
gets a 500 (E4, E6). The failure depends only on the input, so each retry fails the
same way, while orders for priced products succeed (E11, E12). This matches the
complaint: some customers fail every time, others are fine.

Impact in the observed window (one process life, from 19:04:18Z): 3 of 6 user
`POST /orders` requests failed with 500 (E1, E2), each with the same TypeError (E3,
E4, E7, E8). No other route and no other status is affected, health is green (E18),
and chaos mode is off (E13). The cause is still in place: the catalogue still serves
product 4 with a null price (E10).

Confidence: high on the mechanism (the stack trace names the line and the operand);
the failing product is inferred, not read from a failing request (see Gaps).

## Timeline

- 19:04:18.348Z — the process starts, `faultline 0.2.0 started`; the only startup
  marker of the log (E16). No configuration, deploy or chaos marker follows (E14).
- 19:04:22.213Z, 19:04:23.271Z — orders 1 and 2 are created for products 1 and 2,
  201 (E11, E12).
- 19:04:25.324Z — first unhandled TypeError in `create_order`, request
  `d5ea66a4d65a` (E4, E5); 19:04:25.336Z `POST /orders -> 500` (E6).
- 19:04:26.389Z — second TypeError, request `aa6e79615658` (E7); 500 at
  19:04:26.394Z (E21).
- 19:04:28.447Z — order 3 is created for product 1, 201, between two failures (E11).
- 19:04:29.500Z — third TypeError, request `522c7edb406e` (E8); 500 at 19:04:29.504Z
  (E22).
- 19:04:38Z — investigation starts (complaint `startsAt` 19:04:38Z, trigger latency 0 s).
- 19:04:49Z — baseline: health 200 (E18), counters 3 × 201 and 3 × 500 on
  `POST /orders`, 3 TypeErrors, chaos gauge 0 (E1, E2, E3, E13).
- 19:04:56Z–19:05:13Z — probes show product 4 with `"price":null` and
  `"units_ordered":0` (E9, E10); a second scrape shows the order counters unchanged
  by the investigator's probes (E19).

## Investigation

Complaint object, as the manual trigger built it:

```yaml
source: human
fingerprint: human-1796843078
labels:
  alertname: human-report
annotations:
  summary: "Support: multiple customers report that placing an order fails with 'Internal Server Error', and it keeps failing when they retry. Other customers' orders are going through fine."
startsAt: 2026-12-09T19:04:38Z
investigation_start: 2026-12-09T19:04:38Z   # trigger latency: 0 s
```

Surface contract: `docs/lab.md` (`KONAN_ADAPTER` is unset).

**Baseline.** `/health` 200 (E18); a metrics snapshot; the whole log (24 lines, one
process life from 19:04:18Z). Normal on this target is: every GET 200 in about 1 ms,
`POST /orders` 201 in 1–2 ms with an `order_created` line. The deviation: 3
`POST /orders` 500 with 3 TypeErrors (E1, E3).

**Triage, one sweep by the orchestrator, three domains.**

- Software defect: anomaly. Three `unhandled_exception` lines of type TypeError, all
  with the same stack at `shop.py` line 82 (E4, E5, E7, E8), one per 500 on
  `POST /orders` (E6, E21, E22). The successes are for products 1 and 2 (E11); the
  catalogue holds one product with a null price, product 4 (E9, E10).
- Infrastructure and process: no anomaly. One startup marker (E16), uptime grows
  between scrapes (E17), health 200 (E18), peak RSS 47 MB (E20), chaos gauge 0 and
  no chaos or simulated-exception event in the log (E13, E14), request durations in
  milliseconds.
- Interfaces: no anomaly. No 502/503/504 (E15), no configuration or flag change
  marker (E14). The 3-of-6 split looks probabilistic by count only: each failure is
  the same code exception, not an injected status.

**Deep-dive.** Skipped: the triage evidence for H1 was deterministic and complete
within the reach of the surface, and the prediction (a catalogue product with a null
price, never ordered with success) was probed and confirmed (E9, E10).

**Judge (round 1).** H1 validated, H2 invalidated, H3 invalidated. The judge noted
that the failing product is inferred, that a retry by the same customer is not
directly shown, that the window is one process life, and that E19 shows only that
the probes did not perturb the counters; these are under Gaps. No second round and
no lens agents were needed.

## Hypotheses

### H1 — null price unhandled in create_order (validated, root cause)

Every `POST /orders` 500 (E1) pairs by request id with a TypeError (E4/E6, E7/E21,
E8/E22), and the exception counter equals the 500 counter (E3). The stack names the
operation: `product["price"] * order.quantity` with a `NoneType` left operand (E5),
so a product record was found and its price was null. Only product 4 has a null
price (E9, E10). All successful orders are for products 1 and 2 (E11, E12), and
product 4 shows `units_ordered` 0 (E10). A per-input failure explains why a retry
keeps failing while other customers succeed, including the success at 19:04:28Z
between two failures (E11). No evidence against was found.

### H2 — chaos / degradation switch injects the 500s (invalidated)

The 3-of-6 interleaved split (E1, E2) is the only support, and H1 predicts it as
well. Against: the chaos gauge is 0 in both scrapes (E13), the log holds no chaos or
simulated-exception event since the only startup (E14), there are no gateway-shaped
statuses (E15), and every 500 carries a real stack in the business code (E4, E5, E7,
E8).

### H3 — process lifecycle fault (invalidated)

The process started 7 s before the first failure (E16, E17), which is proximity, not
a mechanism. Against: one startup marker only (E16), uptime grows monotonically
between scrapes (E17), health is 200 (E18), orders succeed after the startup and
between the failures (E11), and memory is unremarkable (E20).

## Safe next steps

- Read `create_order` around `shop.py` line 82 and the code that loads the catalogue,
  to see how a product with a null price reaches the multiplication.
- Check with the catalogue owner whether the null price of product 4 "Mystery Box" is
  intended, and list the catalogue for other products without a price.
- Ask support for the product that the affected customers tried to order, and compare
  it with product 4.
- Watch `http_exceptions_total{type="TypeError"}` and
  `http_requests_total{method="POST",path="/orders",status="500"}` to follow the rate
  of failed orders.

## Gaps

- **The failing product is inferred.** Access lines carry no request body, so no
  failing request names its product. Product 4 is the only product with a null price
  and has no successful order (E9, E10); the inference also assumes that the
  catalogue at 19:04:25Z–19:04:29Z equals the one probed about 30 s later.
- **No reproduction.** The surface is GET-only; an order for product 4 was not
  placed. Determinism on retry follows from the code path in the stack (E5). The
  three failures come from three client ports with no customer identity, so "the
  same customer retried" and "multiple customers" could not be confirmed.
- **One process life.** The log starts at 19:04:18Z with no rotated backups; failures
  before that start are out of reach.
- **Code or data.** The surface does not say whether the null price is an intended
  catalogue state or a bad record. The missing guard is a code defect in both cases,
  which is why the class is software-defect.
- **usage.tokens is null**: the session could not capture the orchestrator totals.

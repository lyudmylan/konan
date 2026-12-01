---
konan_journal: 2
investigation:
  id: 2026-12-01-product-3-zero-stock-500
  trigger: manual
  complaint: "Support reports: several customers say a product page errors out with 'Internal Server Error' when they open it — started within the last hour, still happening when they refresh. Other pages load fine for them. No deploys that we know of."
  started: 2026-12-01T21:49:51Z
  concluded: 2026-12-01T21:50:26Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The product detail handler (shop.py line 64, get_product) computes turnover_score as units_ordered / units_in_stock with no guard for zero, so every request for product 3, whose units_in_stock is 0, raises an unhandled ZeroDivisionError and returns HTTP 500."
  incident_class: software-defect
  cause: unhandled-exception
hypotheses:
  - id: H1
    statement: "The target's own product detail code divides by units_in_stock; product 3 has units_in_stock 0, so GET /products/3 raises an unhandled ZeroDivisionError and fails with HTTP 500 on every request, while products with non-zero stock are served."
    incident_class: software-defect
    state: validated
    evidence_for: [E1, E2, E3, E4, E6, E7, E9, E10, E11, E12, E13]
    evidence_against: []
  - id: H2
    statement: "An operational chaos switch inside the target is on and injects error responses into product page requests."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E8, E10, E11, E12]
  - id: H3
    statement: "The process is unstable (crashing or restarting in a loop), and the product page errors are requests that hit it while it is down or starting."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E15, E16]
    evidence_against: [E1, E5, E17, E18]
  - id: H4
    statement: "The record of product 3 is corrupt or missing in the data layer, and the product page fails because it cannot be read."
    incident_class: data-db
    state: invalidated
    evidence_for: [E9]
    evidence_against: [E2, E13, E14]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:49:32.685Z"
    quote: '"ts": "2026-12-01T21:49:32.685Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "c6feb35189bc", "event": "unhandled_exception", "exception_type": "ZeroDivisionError"'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:49:32.685Z (stack field, final frame)"
    quote: 'File \"<checkout>/src/faultline/shop.py\", line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],\n                      ~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~~~~~~~~~~~~\nZeroDivisionError: division by zero'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:49:32.701Z"
    quote: '{"ts": "2026-12-01T21:49:32.701Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "c6feb35189bc", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 15.642, "client": "127.0.0.1:58957"}'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:49:38.966Z"
    quote: '{"ts": "2026-12-01T21:49:38.966Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "b738631c6d72", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 5.18, "client": "127.0.0.1:58963"}'
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:49:35.787Z"
    quote: '{"ts": "2026-12-01T21:49:35.787Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "request_id": "57efc5bc198c", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 0.661, "client": "127.0.0.1:58959"}'
  - id: E6
    type: metric
    source: "/metrics scrape, request_id=konan-1796161791-94261 (2026-12-01T21:49:51Z, before any konan probe of a product page)"
    quote: 'http_requests_total{method="GET",path="/products/{product_id}",status="500"} 4'
  - id: E7
    type: metric
    source: "/metrics scrape, request_id=konan-1796161791-94261 (2026-12-01T21:49:51Z)"
    quote: 'http_exceptions_total{type="ZeroDivisionError"} 4'
  - id: E8
    type: metric
    source: "/metrics scrape, request_id=konan-1796161791-94261 (2026-12-01T21:49:51Z); same value in scrape konan-1796161814-94320"
    quote: 'faultline_chaos_enabled 0'
  - id: E9
    type: probe
    source: "/products request_id=konan-1796161792-94266"
    quote: '[{"id":1,"name":"Anvil","price":49.5,"units_in_stock":118},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":39},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]'
  - id: E10
    type: probe
    source: "/products/3 request_id=konan-1796161797-94272 (HTTP 500)"
    quote: '{"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796161797-94272"}'
  - id: E11
    type: probe
    source: "/products/3 request_id=konan-1796161812-94313 (repeat, 15 s after E10)"
    quote: '-- HTTP 500 in 0.003446s request_id=konan-1796161812-94313'
  - id: E12
    type: probe
    source: "/products/1 request_id=konan-1796161797-94277 (HTTP 200)"
    quote: '{"id":1,"name":"Anvil","price":49.5,"units_in_stock":118,"units_ordered":2,"turnover_score":0.01694915254237288}'
  - id: E13
    type: probe
    source: "/products/4 request_id=konan-1796161799-94287 (HTTP 200)"
    quote: '{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}'
  - id: E14
    type: probe
    source: "/products/999 request_id=konan-1796161800-94302 (HTTP 404)"
    quote: '{"detail":"no such product: 999"}'
  - id: E15
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:49:25.448Z"
    quote: '{"ts": "2026-12-01T21:49:25.448Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}'
  - id: E16
    type: metric
    source: "/metrics scrape, request_id=konan-1796161791-94261 (2026-12-01T21:49:51Z)"
    quote: 'process_uptime_seconds 26.03201595786959'
  - id: E17
    type: probe
    source: "/health request_id=konan-1796161826-94326 (HTTP 200)"
    quote: '{"status":"ok","uptime_seconds":61.2082307911478}'
  - id: E18
    type: metric
    source: "/metrics scrape, request_id=konan-1796161814-94320 (2026-12-01T21:50:14Z)"
    quote: 'process_uptime_seconds 49.21419383306056'
  - id: E19
    type: metric
    source: "/metrics scrape, request_id=konan-1796161814-94320 (2026-12-01T21:50:14Z, after the two konan probes E10 and E11)"
    quote: 'http_exceptions_total{type="ZeroDivisionError"} 6'
  - id: E20
    type: probe
    source: "/orders request_id=konan-1796161800-94297 (HTTP 200)"
    quote: '[{"id":1,"product_id":1,"quantity":2,"total_price":99.0,"created_at":"2026-12-01T21:49:30.638+00:00"},{"id":2,"product_id":2,"quantity":1,"total_price":23.0,"created_at":"2026-12-01T21:49:37.903+00:00"}]'
gaps:
  - "Onset cannot be dated: lab/logs/app.log begins at the process start 2026-12-01T21:49:25.448Z and no rotated backup exists (app.log.1 is absent), so nothing before that instant is visible. The complaint says 'within the last hour'; the telemetry shows only the last minute."
  - "What changed to start the incident is not visible: the surface cannot show whether product 3's stock reached 0 recently (an earlier process, an earlier order) or whether the build with the unguarded division is new. The process start at 21:49:25Z is a lifecycle marker that the report 'no deploys that we know of' does not explain; build and deploy history are outside the surface."
  - "Source code is outside the surface: the defect is read from the stack trace (file, line, expression), not from shop.py itself."
  - "Only five products exist in the catalog and only product 3 has zero stock; whether any other code path divides by stock was not testable beyond GET /products/{id}."
  - "Product 4 has price null (E9, E13). Whether ordering it fails could not be checked: creating an order is a write and is outside the read-only surface. No failure of that kind appears in the telemetry."
  - "Real customer identity and count are not in the telemetry: all clients appear as 127.0.0.1; user impact is counted as requests without a konan request id."
  - "started and concluded are the timestamps of the first and the last probe (epoch in the probe request ids), the only clock readings the session had; reading the contract before and writing this journal after are not included."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 621205
  wall_clock_seconds: 35
---

# Product 3 detail page returns HTTP 500: division by zero on a zero-stock product

## Summary

**Root cause identified, high confidence.** The product detail endpoint computes
`turnover_score = units_ordered / units_in_stock` (`shop.py` line 64, `get_product`)
without handling a stock of zero. Product 3 ("Unobtainium Ingot") has `units_in_stock: 0`,
so every `GET /products/3` raises an unhandled `ZeroDivisionError` and the service answers
`500 {"error":"internal server error", ...}` (E1, E2, E3, E9, E10). The failure is
deterministic per input: 4 of 4 user requests for product 3 failed in the visible window,
and both investigator probes failed the same way (E6, E7, E10, E11), so a refresh never
helps. Everything else is healthy: products 1, 2, 4 and 5, the product list, orders and
health all answer 200 in about a millisecond (E5, E9, E12, E13, E17, E20). The chaos
switch is off (E8) and the process is stable (E17, E18). The incident is still active at
the time of writing and will stay active for as long as product 3 has zero stock and the
division is unguarded. Not established: when the incident began and what changed to start
it (see Gaps) — the log begins at a process start at 21:49:25Z, seven seconds before the
first visible failure.

## Timeline

All times UTC, 2026-12-01.

- **21:49:25.448** — process start: `faultline 0.1.0 started` (E15). The log has nothing
  earlier and no rotated backup. This is the only lifecycle marker in the telemetry; no
  `chaos_enabled`/`chaos_disabled` event appears anywhere in the log.
- **21:49:26–21:49:28** — user traffic to `/health`, `/products`, `/products/1`,
  `/products/2` answers 200.
- **21:49:32.685** — first visible failure: unhandled `ZeroDivisionError` on
  `GET /products/3`, answered 500 (E1, E2, E3).
- **21:49:33.741, 21:49:36.840, 21:49:38.961** — three more user requests for
  `/products/3`, all 500 with the same exception (E4 is the last; E6 and E7 count four).
- **21:49:35.787** — between the failures, `GET /products/2` answers 200 (E5); orders are
  created at 21:49:30.638 and 21:49:37.903 (E20).
- **21:49:51** — investigation's first scrape: 4 × 500 on the product detail route,
  4 × `ZeroDivisionError`, chaos gauge 0, uptime 26 s (E6, E7, E8, E16).
- **21:49:57 and 21:50:12** — investigator probes of `/products/3` reproduce the 500
  (E10, E11); the exception counter moves from 4 to 6 (E19).
- **21:50:26** — `/health` ok, uptime 61 s, same process throughout (E17).

## Investigation

1. **Baseline.** `/health` ok; `/metrics` showed all errors concentrated on one route and
   one exception class: 4 × status 500 on `/products/{product_id}` and
   4 × `ZeroDivisionError`, nothing else failing (E6, E7); chaos gauge 0 (E8); uptime 26 s
   (E16).
2. **Logs.** Read `lab/logs/app.log` in full. Every 500 is `GET /products/3`, each preceded
   by an `unhandled_exception` line with the same stack ending in `shop.py` line 64,
   `units_ordered / product["units_in_stock"]` (E1, E2, E3, E4). The four failing requests
   carry service-generated request ids, so they are user traffic, not investigator probes.
   Other user requests in the same seconds succeeded (E5).
3. **Catalog.** `/products` shows product 3 is the only item with `units_in_stock: 0` (E9),
   which matches the divisor in the stack.
4. **Reproduction and control.** `/products/3` failed twice, 15 s apart, with
   `exception_type: ZeroDivisionError` in the body (E10, E11). Products 1, 2, 4, 5 returned
   200 with a `turnover_score` (E12, E13); product 4 has `units_ordered: 0` and a non-zero
   stock and is served, so only a zero divisor fails. An unknown id returns a clean 404
   (E14).
5. **Alternatives.** Chaos switch, process instability and a bad record were each tested
   against the telemetry and rejected (H2, H3, H4). Load was not pursued as a hypothesis:
   total traffic was a few dozen requests with millisecond durations.
6. **Final check.** A second scrape confirmed the counters moved only by the two
   investigator probes (E19) and the process had not restarted (E17, E18).

## Hypotheses

### H1 — unguarded division by stock in the product detail handler (validated)

The stack trace names the expression: `"turnover_score": units_ordered /
product["units_in_stock"]` in `get_product`, `shop.py` line 64, raising
`ZeroDivisionError` (E1, E2). The access lines tie that exception, by request id, to
`GET /products/3 -> 500` (E3, E4). The catalog shows product 3 with `units_in_stock: 0`
and no other product at zero (E9). The metrics agree in count: four 500s on the route and
four `ZeroDivisionError` before the investigation touched the page (E6, E7). Probing
reproduces it on demand, twice (E10, E11), while products with non-zero stock return a
computed `turnover_score` (E12, E13). Nothing observed contradicts it. Class
`software-defect`, cause `unhandled-exception`: a stock of zero is an ordinary catalog
state that the target's own code fails to handle.

### H2 — chaos switch injecting errors (invalidated)

The gauge `faultline_chaos_enabled` is 0 in both scrapes (E8), and the log holds no
`chaos_enabled` or `chaos_failure` event. The shape is also wrong for an injected fault:
the failure hits one product id every time and never the others (E10, E11, E12), and the
response names a real Python exception from the handler rather than an injected status.

### H3 — process crashing or restarting (invalidated)

For: the process had started only 26 s before the first scrape (E15, E16), which the
report ("no deploys that we know of") does not account for. Against: after that start the
process is stable — uptime grows continuously from 26 s to 49 s to 61 s with health ok
(E16, E18, E17) — and the failures are answered by a live process running the handler to
an exception (E1), while requests for other pages in the same seconds succeed (E5). The
restart is real and unexplained, but it is not the mechanism of the 500s. Whether it
marks a build change that introduced the defect is a gap, not a finding.

### H4 — corrupt or missing record for product 3 (invalidated)

For: the trigger is a property of product 3's record, its zero stock (E9). Against: the
record is present, well-formed and served by the list endpoint; a missing record yields a
clean 404, not a 500 (E14); and the exception is raised by arithmetic in the handler, not
by a read of the record (E2). Zero stock is a valid value; a zero numerator with non-zero
stock is served normally (E13). The data is the input that exposes the defect, not the
fault.

## Safe next steps

Read-only only.

- Read `get_product` in `shop.py` around line 64 and confirm the zero-stock path against
  the stack in E2.
- Look up the stock history of product 3 (order records or inventory history from before
  21:49:25Z) to date when it reached 0; that dates the onset the logs cannot.
- Find out who or what started the process at 21:49:25Z and which build was running
  before it, to settle whether the division is new code.
- List other catalog entries that are at or near zero stock: each one will fail the same
  way when it reaches 0.
- Keep watching `http_exceptions_total{type="ZeroDivisionError"}` and
  `http_requests_total{path="/products/{product_id}",status="500"}`; every increment is
  one failed page view.
- Review how the order path treats product 4's `price: null`; nothing in the telemetry
  shows a failure, and it could not be tested here.

## Gaps

- **Onset.** The log starts at the process start (21:49:25.448Z) and there is no rotated
  backup, so the window before it — where "within the last hour" began — is not visible.
- **What changed.** The telemetry cannot distinguish "product 3 just sold out" from "the
  build with the division is new". The orders visible in this process's life are for
  products 1 and 2 only (E20). The process start is unexplained; deploy and build history
  are outside the surface.
- **Source.** The code itself is outside the surface; the defect location comes from the
  stack trace.
- **Coverage.** Five products, one at zero stock; other code paths that might divide by
  stock were not reachable through the read-only surface.
- **Product 4's null price.** Noted, not tested: creating an order is a write.
- **Customers.** All clients are 127.0.0.1; impact is counted in requests (4 of 4 user
  requests for product 3 failed in the visible window), not in customers.
- **Clock.** `started`/`concluded` are the first and last probe timestamps; time spent
  reading the contract and writing the journal is not included.
- **Tokens.** `usage.tokens` is null: the session could not capture the orchestrator
  totals.

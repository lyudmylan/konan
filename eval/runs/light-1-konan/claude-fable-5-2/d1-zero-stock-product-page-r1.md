---
konan_journal: 2
investigation:
  id: 2026-12-07-product-3-zero-division
  trigger: "manual (source human, fingerprint human-1796640364, alertname human-report, startsAt 2026-12-07T10:46:04Z)"
  complaint: "Support reports: several customers say a product page errors out with 'Internal Server Error' when they open it — started within the last hour, still happening when they refresh. Other pages load fine for them. No deploys that we know of."
  started: 2026-12-07T10:46:05Z
  concluded: 2026-12-07T10:48:41Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The product-detail handler computes turnover_score as units_ordered / units_in_stock; product 3 has units_in_stock 0, so every GET /products/3 raises an unhandled ZeroDivisionError and answers HTTP 500."
  incident_class: software-defect
  cause: unhandled-exception
hypotheses:
  - id: H1
    statement: "The product-detail handler divides units_ordered by the product's units_in_stock to compute turnover_score; for product 3, whose units_in_stock is 0, it raises an unhandled ZeroDivisionError and every GET /products/3 answers HTTP 500, while the other product pages and routes serve normally."
    incident_class: software-defect
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12, E13, E14, E15]
    evidence_against: []
  - id: H2
    statement: "The process start at 10:45:39Z (a restart or a rollout) is the cause of the errors: the 500s exist because of that process event, not because of a per-input defect in the code."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E16, E17]
    evidence_against: [E1, E6, E7, E13, E14, E15, E20]
  - id: H3
    statement: "An internal chaos/degradation switch injects the HTTP 500 responses."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E2]
    evidence_against: [E1, E8, E10, E18, E19, E7]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:45:46.536Z"
    quote: '{"ts": "2026-12-07T10:45:46.536Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "81c37b69ac2f", "event": "unhandled_exception", "exception_type": "ZeroDivisionError", "stack": "Traceback (most recent call last):\n ... File \"<checkout>/src/faultline/shop.py\", line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],\n                      ~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~~~~~~~~~~~~\nZeroDivisionError: division by zero"}'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:45:46.545Z"
    quote: '{"ts": "2026-12-07T10:45:46.545Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "81c37b69ac2f", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 8.705, "client": "127.0.0.1:63542"}'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:45:47.580Z"
    quote: '{"ts": "2026-12-07T10:45:47.580Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "24ea27c96439", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 2.541, "client": "127.0.0.1:63544"}'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:45:50.640Z"
    quote: '{"ts": "2026-12-07T10:45:50.640Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "812500b90b79", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 2.717, "client": "127.0.0.1:63548"}'
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:45:52.730Z"
    quote: '{"ts": "2026-12-07T10:45:52.730Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "9e58059d4128", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 5.014, "client": "127.0.0.1:63550"}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:45:41.458Z"
    quote: '{"ts": "2026-12-07T10:45:41.458Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "2ca305a2f3d7", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 0.574, "client": "127.0.0.1:63538"}'
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:45:49.610Z"
    quote: '{"ts": "2026-12-07T10:45:49.610Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "request_id": "7b4aa6699ccd", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 0.451, "client": "127.0.0.1:63546"}'
  - id: E8
    type: metric
    source: "/metrics scraped 2026-12-07T10:46:18Z, request_id=konan-1796640378-86102"
    quote: 'http_requests_total{method="GET",path="/products/{product_id}",status="500"} 4'
  - id: E9
    type: metric
    source: "/metrics scraped 2026-12-07T10:46:18Z, request_id=konan-1796640378-86102"
    quote: 'http_requests_total{method="GET",path="/products/{product_id}",status="200"} 3'
  - id: E10
    type: metric
    source: "/metrics scraped 2026-12-07T10:46:18Z, request_id=konan-1796640378-86102"
    quote: 'http_exceptions_total{type="ZeroDivisionError"} 4'
  - id: E11
    type: probe
    source: "/products, request_id=konan-1796640389-86469 (HTTP 200)"
    quote: '[{"id":1,"name":"Anvil","price":49.5,"units_in_stock":118},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":39},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]'
  - id: E12
    type: probe
    source: "/products/3, request_id=konan-1796640398-87139 (HTTP 500 in 0.009024s)"
    quote: '{"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796640398-87139"}'
  - id: E13
    type: probe
    source: "/products/1, request_id=konan-1796640399-87185 (HTTP 200 in 0.001572s)"
    quote: '{"id":1,"name":"Anvil","price":49.5,"units_in_stock":118,"units_ordered":2,"turnover_score":0.01694915254237288}'
  - id: E14
    type: probe
    source: "/products/4, request_id=konan-1796640399-87214 (HTTP 200 in 0.001525s)"
    quote: '{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}'
  - id: E15
    type: probe
    source: "/products/5, request_id=konan-1796640400-87237 (HTTP 200 in 0.001378s)"
    quote: '{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500,"units_ordered":0,"turnover_score":0.0}'
  - id: E16
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:45:39.706Z"
    quote: '{"ts": "2026-12-07T10:45:39.706Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"}'
  - id: E17
    type: metric
    source: "/metrics scraped 2026-12-07T10:46:18Z, request_id=konan-1796640378-86102"
    quote: 'process_uptime_seconds 38.553268666844815'
  - id: E18
    type: metric
    source: "/metrics scraped 2026-12-07T10:46:18Z, request_id=konan-1796640378-86102"
    quote: 'faultline_chaos_enabled 0'
  - id: E19
    type: log
    source: "lab/logs/app.log, whole file @ 2026-12-07T10:46:40Z: grep -c -E '\"event\": \"(chaos_enabled|chaos_disabled|chaos_failure|simulated_exception)\"'"
    quote: '0'
  - id: E20
    type: probe
    source: "/health, request_id=konan-1796640377-86097 (HTTP 200 in 0.013702s)"
    quote: '{"status":"ok","uptime_seconds":37.93223029188812}'
  - id: E21
    type: probe
    source: "/orders, request_id=konan-1796640389-86502 (HTTP 200 in 0.001337s)"
    quote: '[{"id":1,"product_id":1,"quantity":2,"total_price":99.0,"created_at":"2026-12-07T10:45:44.508+00:00"},{"id":2,"product_id":2,"quantity":1,"total_price":23.0,"created_at":"2026-12-07T10:45:51.667+00:00"}]'
gaps:
  - "No telemetry before the process start at 2026-12-07T10:45:39.706Z: the log has no rotated backups and the counters began at that start. The complaint's onset ('within the last hour') cannot be dated, and whether /products/3 served before that start cannot be checked."
  - "The reason and the time at which product 3 reached units_in_stock 0 are not visible on the surface (no stock-change event in the logs)."
  - "The target's source code is outside the surface contract: the mechanism is read from the stack trace and the probe responses, not from the code."
  - "faultline_chaos_enabled was read once, at 10:46:18Z, after the user failures of 10:45:46Z–10:45:52Z; the absence of chaos events in the log covers that window, the gauge does not."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 486349
  wall_clock_seconds: 156
---

# Product 3 page fails with HTTP 500: division by zero on zero stock

## Summary

**Root cause identified (software defect, unhandled exception).** The product-detail
handler computes `turnover_score` as `units_ordered / units_in_stock` (E1: `shop.py`
line 64, `get_product`). Product 3 ("Unobtainium Ingot") has `units_in_stock` 0 (E11),
so every `GET /products/3` raises an unhandled `ZeroDivisionError` and answers HTTP 500
"internal server error" (E1, E2, E12). Impact on users: 4 of 4 user requests to
`/products/3` in the telemetry window failed (E2–E5, E8, E10); the 3 user requests to
products 1 and 2 succeeded (E6, E7, E9), and the list, orders and health routes serve
(E11, E21, E20). The failure is deterministic per input and a refresh does not help: one
read-only probe reproduced it (E12), and probes of products 1, 4 and 5 served (E13–E15).
Confidence is high: the judge validated H1 and its prediction was confirmed by probe.
The onset cannot be dated: the telemetry begins at a process start at 10:45:39Z (E16).

## Timeline

All times UTC, 2026-12-07.

- 10:45:39.706 — startup marker: `faultline 0.2.0 started` (E16). This is the only
  lifecycle or change marker in the telemetry. The complaint says "no deploys that we
  know of"; the telemetry shows a process start and nothing about its reason.
- 10:45:41.458 — user `GET /products/1` → 200 (E6): the product-detail route serves
  after the start.
- 10:45:46.536 — first logged `ZeroDivisionError` in `get_product` (E1); 10:45:46.545
  — `GET /products/3` → 500 (E2). This is the first request to `/products/3` in the log.
- 10:45:47.580, 10:45:50.640, 10:45:52.730 — three more user `GET /products/3` → 500
  (E3, E4, E5).
- 10:45:49.610 — user `GET /products/2` → 200, between the failures (E7).
- 10:46:04 — complaint received (`startsAt`); 10:46:05 — investigation start (trigger
  latency 1 s).
- 10:46:17–10:46:18 — baseline: health ok (E20); metrics show 4 × 500 on the
  product-detail route, 4 × `ZeroDivisionError`, chaos gauge 0, uptime 38.6 s
  (E8, E10, E18, E17).
- 10:46:38–10:46:40 — investigator probes: `/products/3` → 500 (E12);
  `/products/1`, `/4`, `/5` → 200 (E13, E14, E15).
- 10:48:41 — concluded.

## Investigation

Complaint object, as the manual trigger built it:

```yaml
source: human
fingerprint: human-1796640364
labels:
  alertname: human-report
annotations:
  summary: "Support reports: several customers say a product page errors out with 'Internal Server Error' when they open it — started within the last hour, still happening when they refresh. Other pages load fine for them. No deploys that we know of."
startsAt: 2026-12-07T10:46:04Z
```

Investigation start: 2026-12-07T10:46:05Z. Surface contract: `docs/lab.md`
(`KONAN_ADAPTER` is unset).

**Baseline.** `/health` 200 `ok` (E20). Metrics: all 5xx are on the product-detail
route (E8), one exception type (E10), chaos gauge 0 (E18), uptime 38.6 s (E17). The log
held 25 lines, from the start at 10:45:39.706Z, with no rotated backups.

**Triage — one sweep by the orchestrator, three domains.**

- *Software defect*: anomaly. Four `unhandled_exception` lines, all `ZeroDivisionError`
  at `shop.py` line 64 (E1), each paired by request id with a `GET /products/3` → 500
  (E2–E5). The same route serves other ids (E6, E7). `/products` shows product 3 as the
  only product with `units_in_stock` 0 (E11). One reproduction probe: 500 with the same
  exception type (E12); controls on products 1, 4, 5: 200 (E13–E15).
- *Infrastructure and process*: one startup marker (E16), 7 s before the first failure;
  one start only, health ok (E20), uptime in step with that start (E17), request
  durations in the low milliseconds on all routes, no chaos events in the log (E19),
  chaos gauge 0 (E18). The start became H2, the switch H3.
- *Interfaces*: no anomaly. Checks: no 502/503/504 series in the scrape (the only
  non-2xx series is E8); no config or flag change marker in the log (E19; the startup
  line E16 is the only marker); the failures are deterministic per input and not
  probabilistic (E2–E5 against E6, E7); the error envelope comes from the application
  itself with its exception type (E12).

**Deep-dive.** None: the triage evidence for H1 was deterministic and complete.

**Judge (round 1).** A fresh judge saw the hypothesis list and the verbatim evidence
only. Verdicts: H1 validated, H2 invalidated, H3 invalidated. The prediction of H1 was
already confirmed by probe (E12–E15), so the investigation concluded in one round; no
second round and no parallel lenses ran.

## Hypotheses

### H1 — division by zero on a product with zero stock (validated)

The stack trace names the operation: `"turnover_score": units_ordered /
product["units_in_stock"]` in `get_product`, `shop.py` line 64 (E1). The formula is
confirmed apart from the trace: product 1 returns `turnover_score`
0.01694915254237288 = 2 / 118 (E13), and products 4 and 5 return 0.0 (E14, E15).
Product 3 is the only product with `units_in_stock` 0 (E11). The counts close with no
remainder: four 500s on the product-detail route (E8), four `/products/3` → 500 access
lines (E2–E5), four `ZeroDivisionError` (E10), three 200s (E9) for the three other
user requests (E6, E7 and `/products/2` at 10:45:42Z). `/products/3` failed 5 of 5
(4 user requests and probe E12); products with stock served 6 of 6. No evidence
against was found. Limit that the judge named: "every request" is proven only for the
window since the process start.

### H2 — the process start caused the errors (invalidated)

For: a start at 10:45:39.706Z (E16, E17), 7 s before the first failure. Against: the
route served products 1 and 2 after the start (E6, E7); probes of other products serve
(E13–E15); one start only, health ok (E20); the exception is an arithmetic error on one
input (E1). The judge gave the 7 s proximity no weight: the log begins at the start, so
every event in it is shortly after the start, and the first failure is the first request
for `/products/3`. What would settle it the other way: a record from before
10:45:39.706Z that shows `GET /products/3` → 200 while `units_in_stock` was 0. No such
telemetry exists on the surface (see Gaps). Whether the 0.2.0 start brought in the
defective line is untested; that would still be a software defect.

### H3 — a chaos/degradation switch injects the 500s (invalidated)

For: only the 500 status itself (E2). Against: chaos gauge 0 (E18) and the failure
reproduced after that reading (E12); no chaos or simulated-exception event in the whole
log (E19); every 500 pairs with a `ZeroDivisionError` raised in the handler (E1, E8,
E10); `/products/2` served between the failures (E7), so the pattern is per input and
not probabilistic.

## Safe next steps

Read-only suggestions only:

- Read `get_product` in `src/faultline/shop.py` around line 64 and confirm that the
  `turnover_score` division has no guard for `units_in_stock == 0`.
- Check in the product data which other products can reach `units_in_stock` 0: each
  would fail the same way.
- Look in the history of the product data or of the stock for when product 3 reached
  0: that dates the onset, which this telemetry cannot.
- Compare the version before 0.2.0 (release notes or diff) to see whether the
  `turnover_score` field is new in this version.
- Watch `http_exceptions_total{type="ZeroDivisionError"}` and the 500 series of
  `/products/{product_id}` to follow the user impact.

## Gaps

- **No telemetry before 10:45:39.706Z.** The log has no rotated backups and the
  counters began at the process start. The complaint's onset ("within the last hour")
  cannot be dated, and whether `/products/3` served before that start cannot be
  checked. The reason for the start is not in the telemetry either.
- **Stock history.** Why and when product 3 reached `units_in_stock` 0 is not visible:
  the log has no stock-change event.
- **Source code.** The target's code is outside the surface contract; the mechanism is
  read from the stack trace (E1) and the probe responses (E13–E15).
- **Chaos gauge timing.** `faultline_chaos_enabled` was read once, at 10:46:18Z, after
  the user failures; for the failure window the absence of chaos events in the log
  (E19) is the evidence, not the gauge.
- **usage.tokens is null:** the session could not capture the orchestrator totals.

---
konan_journal: 2
investigation:
  id: 2026-12-09-product-3-zero-stock-500
  trigger: manual
  complaint: "Support reports: several customers say a product page errors out with 'Internal Server Error' when they open it — started within the last hour, still happening when they refresh. Other pages load fine for them. No deploys that we know of."
  started: 2026-12-09T19:00:29Z
  concluded: 2026-12-09T19:02:47Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The product-detail handler get_product (shop.py line 64) divides units_ordered by units_in_stock with no handling of zero, and product 3 has units_in_stock 0, so every GET /products/3 raises ZeroDivisionError and returns HTTP 500."
  incident_class: software-defect
  cause: unhandled-exception
hypotheses:
  - id: H1
    statement: "get_product (shop.py line 64) computes turnover_score = units_ordered / units_in_stock; product 3 has units_in_stock 0, so every GET /products/3 raises an unhandled ZeroDivisionError and returns 500, while products with stock above zero load."
    incident_class: software-defect
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E11]
    evidence_against: []
  - id: H2
    statement: "An operational chaos/degradation switch inside the target is on and injects the 500 responses."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E2]
    evidence_against: [E12, E13, E4, E7, E11]
  - id: H3
    statement: "The process start at 19:00:08Z (a restart or a rollout) is the cause of the errors: the process is crashing or restarting, or the start put a different build in place."
    incident_class: infra-process
    state: inconclusive
    evidence_for: [E14, E15, E17]
    evidence_against: [E16, E7, E11, E1]
  - id: H4
    statement: "The record of product 3 is wrong or corrupt in the data layer (stock 0 is bad data), and the data fault is the root cause rather than the code."
    incident_class: data-db
    state: invalidated
    evidence_for: [E8]
    evidence_against: [E1, E6, E18]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:00:14.676Z (stack frames between the first and the last trimmed at [...])"
    quote: |-
      {"ts": "2026-12-09T19:00:14.676Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "23ca8e2ec8a0", "event": "unhandled_exception", "exception_type": "ZeroDivisionError", "stack": "Traceback (most recent call last):\n  File \"<checkout>/src/faultline/middleware.py\", line 72, in _handle\n    return await call_next(request)\n [...] File \"<checkout>/src/faultline/shop.py\", line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],\n                      ~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~~~~~~~~~~~~\nZeroDivisionError: division by zero"}
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:00:14.688Z"
    quote: |-
      {"ts": "2026-12-09T19:00:14.688Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "23ca8e2ec8a0", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 12.225, "client": "127.0.0.1:60317"}
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:00:21.002Z"
    quote: |-
      {"ts": "2026-12-09T19:00:21.002Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "7a8297da86c0", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 3.711, "client": "127.0.0.1:60323"}
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:00:14.676Z, 19:00:15.749Z, 19:00:18.872Z, 19:00:20.998Z (every unhandled_exception line of the file, each trimmed before its stack; the four stacks are byte-identical)"
    quote: |-
      {"ts": "2026-12-09T19:00:14.676Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "23ca8e2ec8a0", "event": "unhandled_exception", "exception_type": "ZeroDivisionError"
      {"ts": "2026-12-09T19:00:15.749Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "21ba4f3e2d19", "event": "unhandled_exception", "exception_type": "ZeroDivisionError"
      {"ts": "2026-12-09T19:00:18.872Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "0fa472329322", "event": "unhandled_exception", "exception_type": "ZeroDivisionError"
      {"ts": "2026-12-09T19:00:20.998Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "7a8297da86c0", "event": "unhandled_exception", "exception_type": "ZeroDivisionError"
  - id: E5
    type: metric
    source: "/metrics, probe request_id=konan-1796842840-42951 @ 2026-12-09T19:00:40Z (before any investigator probe of a product route)"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 3
      http_requests_total{method="GET",path="/products",status="200"} 1
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 3
      http_requests_total{method="GET",path="/products/{product_id}",status="500"} 4
      http_requests_total{method="POST",path="/orders",status="201"} 2
  - id: E6
    type: metric
    source: "/metrics, probe request_id=konan-1796842840-42951 @ 2026-12-09T19:00:40Z (the only http_exceptions_total series)"
    quote: |-
      http_exceptions_total{type="ZeroDivisionError"} 4
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:00:17.816Z"
    quote: |-
      {"ts": "2026-12-09T19:00:17.816Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "request_id": "68f812c1e955", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 0.854, "client": "127.0.0.1:60320"}
  - id: E8
    type: probe
    source: "/products request_id=konan-1796842858-43005 (HTTP 200)"
    quote: |-
      [{"id":1,"name":"Anvil","price":49.5,"units_in_stock":118},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":39},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]
  - id: E9
    type: probe
    source: "/products/3 request_id=konan-1796842859-43010 (HTTP 500)"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796842859-43010"}
  - id: E10
    type: probe
    source: "/products/1 request_id=konan-1796842859-43015 (HTTP 200)"
    quote: |-
      {"id":1,"name":"Anvil","price":49.5,"units_in_stock":118,"units_ordered":2,"turnover_score":0.01694915254237288}
  - id: E11
    type: probe
    source: "/products/2 request_id=konan-1796842860-43020 (HTTP 200); /products/4 request_id=konan-1796842881-43061 (HTTP 200); /products/5 request_id=konan-1796842882-43066 (HTTP 200)"
    quote: |-
      {"id":2,"name":"Toaster","price":23.0,"units_in_stock":39,"units_ordered":1,"turnover_score":0.02564102564102564}
      {"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}
      {"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500,"units_ordered":0,"turnover_score":0.0}
  - id: E12
    type: metric
    source: "/metrics, probe request_id=konan-1796842840-42951 @ 2026-12-09T19:00:40Z"
    quote: |-
      faultline_chaos_enabled 0
  - id: E13
    type: log
    source: "lab/logs/app.log, whole file (the only log file; no rotated backup exists), count of lines that match the pattern \"event\": \"(chaos_enabled|chaos_disabled|chaos_failure|simulated_exception)\" or \"status\": 50[234], read after 2026-12-09T19:01:00Z"
    quote: |-
      0
  - id: E14
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:00:08.143Z (the only startup event of the file; the first line of the file is at 19:00:08.142Z)"
    quote: |-
      {"ts": "2026-12-09T19:00:08.143Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"}
  - id: E15
    type: probe
    source: "/health request_id=konan-1796842839-42946 @ 2026-12-09T19:00:39Z (HTTP 200)"
    quote: |-
      {"status":"ok","uptime_seconds":31.675829665735364}
  - id: E16
    type: probe
    source: "/health request_id=konan-1796842882-43071 @ 2026-12-09T19:01:22Z (HTTP 200)"
    quote: |-
      {"status":"ok","uptime_seconds":74.58944999985397}
  - id: E17
    type: metric
    source: "/metrics, probe request_id=konan-1796842840-42951 @ 2026-12-09T19:00:40Z"
    quote: |-
      process_uptime_seconds 32.24890483310446
      process_max_rss_bytes 48037888
  - id: E18
    type: probe
    source: "/orders request_id=konan-1796842860-43025 (HTTP 200)"
    quote: |-
      [{"id":1,"product_id":1,"quantity":2,"total_price":99.0,"created_at":"2026-12-09T19:00:12.616+00:00"},{"id":2,"product_id":2,"quantity":1,"total_price":23.0,"created_at":"2026-12-09T19:00:19.939+00:00"}]
gaps:
  - "Onset not verified: the telemetry starts at the process start of 2026-12-09T19:00:08Z (one log file, no rotated backup, counters since that start), so the complaint's 'started within the last hour' covers a time that the surface does not show."
  - "Whether the process start of 19:00:08Z changed the build or the data is not observable: no deploy record, no supervisor record and no earlier version marker are on the surface (H3 stays inconclusive on that point)."
  - "No write history of the stock of product 3: the surface cannot show whether units_in_stock was 0 from the seed or became 0 at some time."
  - "The source code is outside the surface: 'no handling of zero' is read from the stack line of E1, not from the source."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 554181
  wall_clock_seconds: 138
---

# Product 3 page returns HTTP 500: division by zero on a zero-stock product

## Summary

**Root cause identified** (software-defect, `unhandled-exception`). The product-detail
handler `get_product` (shop.py line 64) computes `turnover_score` as `units_ordered /
units_in_stock` (E1). Product 3 ("Unobtainium Ingot") has `units_in_stock` 0 (E8), so
every `GET /products/3` raises an unhandled `ZeroDivisionError` and answers HTTP 500.

**Impact:** all 4 user requests of `/products/3` in the telemetry failed (E4, E5), between
19:00:14Z and 19:00:21Z; the 3 user requests of other product pages, the product list and
the 2 orders succeeded (E5, E7). The failure is deterministic for this one input and is
still in place: an investigator probe reproduced it at 19:00:59Z (E9), and products 1, 2, 4
and 5 load (E10, E11). This matches the complaint: one product page fails on each refresh,
and other pages load.

**Confidence:** high for the mechanism (the judge validated H1; counts of 500s, exceptions
and stacks agree with no remainder). **Not explained:** the onset. The telemetry starts at
a process start at 19:00:08Z (E14), 6 seconds before the first failure, so the surface
cannot show whether the page worked before, or what changed "within the last hour".

## Timeline

- 19:00:08.143Z — process start, `faultline 0.2.0 started`; the only startup event (E14).
- 19:00:09Z–19:00:10Z — user requests of `/products/1` and `/products/2` answer 200 (counted in E5).
- 19:00:14.676Z — first `ZeroDivisionError` in `get_product` (E1); 19:00:14.688Z — first
  `GET /products/3 -> 500` (E2).
- 19:00:15.749Z, 19:00:18.872Z, 19:00:20.998Z — three more identical exceptions on
  `/products/3` (E4); 19:00:17.816Z — a user request of `/products/2` answers 200 between
  them (E7).
- 19:00:21.002Z — last user failure in the telemetry (E3).
- 19:00:28Z — complaint received; 19:00:29Z — investigation start.
- 19:00:40Z — metrics scrape: 4 responses of status 500 on the product route, 4
  `ZeroDivisionError`, chaos gauge 0, uptime 32 s (E5, E6, E12, E17).
- 19:00:59Z — investigator probe of `/products/3` reproduces the 500 (E9); products 1 and 2
  answer 200 (E10, E11).
- 19:01:22Z — health 200, uptime 74.6 s: no restart since the start (E16).

No configuration marker, flag marker or chaos marker is in the log (E13). The startup
event (E14) is the only lifecycle marker.

## Investigation

Complaint object, as the manual trigger built it:

```yaml
source: human
fingerprint: human-1796842828
labels:
  alertname: human-report
annotations:
  summary: "Support reports: several customers say a product page errors out with 'Internal Server Error' when they open it — started within the last hour, still happening when they refresh. Other pages load fine for them. No deploys that we know of."
startsAt: 2026-12-09T19:00:28Z
```

Investigation start: 2026-12-09T19:00:29Z (trigger latency: 1 second).

**Baseline.** Health 200 with uptime 31.7 s (E15); a metrics scrape (E5, E6, E12, E17); the
whole log, 25 lines in one file. Normal for this service: sub-millisecond to low-millisecond
answers of status 200 or 201, no exception.

**Triage (one sweep by the orchestrator, all three domains).**

- Software defect: anomaly. 4 unhandled `ZeroDivisionError` with one identical stack in
  `get_product` (E1, E4, E6), all on `/products/3` (E2, E3), with successes on other inputs
  of the same route (E7). Product 3 is the only record with stock 0 (E8). One read-only
  reproduction confirmed that the failure is deterministic (E9); products 1, 2, 4 and 5
  answer 200 (E10, E11).
- Infrastructure and process: one startup event at 19:00:08Z (E14) with uptime that grows
  with the wall clock (E15, E16, E17), health 200 on both probes, peak RSS 48 MB (E17),
  chaos gauge 0 (E12). No crash, no restart loop, no latency deviation. The start itself is
  a lifecycle marker near the onset, so it became H3.
- Interfaces: no anomaly. No status 502, 503 or 504, no chaos event and no simulated
  exception in the log (E13); the failures are deterministic for one input, not a fraction
  of requests.

**Deep-dive.** None: the triage evidence for H1 was deterministic and complete, so H1 went
straight to the judge.

**Judge (round 1).** H1 validated, H2 invalidated, H3 inconclusive, H4 invalidated. The
prediction of H1 had been confirmed by probe before the judge (E9, E10, E11), so the
investigation concluded in one round; no lens agent was started.

## Hypotheses

### H1 — unguarded division in `get_product` on a zero-stock product — validated

The stack names the operation: `"turnover_score": units_ordered / product["units_in_stock"]`
at shop.py line 64 (E1). The exception and the 500 share a request id on `/products/3`
(E1, E2), and the counts agree: 4 responses of status 500 on the product route (E5), 4
`ZeroDivisionError` as the only exception series (E6), 4 identical stacks (E4). Product 3
is the only record with `units_in_stock` 0 (E8). The prediction held: the failure
reproduces (E9), and every product with stock above zero answers 200 with a computed
`turnover_score` (E10, E11). A user success on `/products/2` lies between two user failures
(E7), so the failure depends on the input and not on the time. No evidence against was
found. The judge noted two limits: the onset is not explained, and "no guard" is read from
the stack line, not from the source.

### H2 — chaos/degradation switch — invalidated

Its only support is that a 500 exists (E2), which every hypothesis predicts. The chaos gauge
is 0 while the failure continues (E12, E9), the log holds no chaos event, no simulated
exception and no gateway status (E13), and the failures carry a real handler stack on one
input (E4) while other inputs and routes succeed (E7, E11).

### H3 — the process start as the cause — inconclusive

The process started at 19:00:08Z (E14, E15, E17), 6 seconds before the first failure. The
crash or restart-loop part is refuted: one startup event (E14), uptime that grows from
31.7 s to 74.6 s with the wall clock (E15, E16), health 200, other routes healthy (E7, E11),
and the failure is an arithmetic exception in a request handler (E1). The other part, that
the start put a different build or different data in place, could not be tested: no
telemetry exists from before the start. If it were true it would explain the onset of H1,
and it would not replace the mechanism of H1. What would settle it: the deploy or supervisor
record of what ran before 19:00:08Z.

### H4 — bad data as the root cause — invalidated

Product 3 is the only zero-stock record and the only failing one (E8), but that fact is the
input condition of H1, not a sign of corruption. The record is well-formed and the list
endpoint serves it with 200 (E8); the only exception is arithmetic in handler code, with no
data-layer error (E1, E6); no order touched product 3 in this process lifetime (E18). A
stock of zero is an ordinary state of a shop, so the handler that fails on it is the defect.

## Safe next steps

- Read `get_product` in `src/faultline/shop.py` around line 64 to confirm that the division
  has no handling of zero stock.
- Check the deploy and process-supervisor records for what started the process at
  2026-12-09T19:00:08Z, and whether an earlier build served `/products/3` with 200.
- Look up the history of the stock of product 3 (seed value, and any change with its time)
  to date the onset.
- Tell support that the failing page is the page of product 3 ("Unobtainium Ingot"), and that
  the product list and the other product pages are not affected.
- Watch `http_exceptions_total{type="ZeroDivisionError"}` and the status 500 counter of
  `/products/{product_id}` to follow the user impact.

## Gaps

- **Onset.** The telemetry starts at the process start of 19:00:08Z: one log file, no
  rotated backup, counters since that start. The complaint's "started within the last hour"
  names a time that the surface does not cover, so the investigation cannot say when the
  page first failed or whether it ever worked.
- **What the start changed.** No deploy record, supervisor record or earlier version marker
  is on the surface. Whether the start of 19:00:08Z put a different build or different data
  in place is unknown; H3 stays inconclusive on that point. The complaint's "no deploys that
  we know of" is a statement of the reporter, not evidence.
- **Stock history.** The surface has no write history of product 3, so it cannot show
  whether `units_in_stock` was 0 from the seed or became 0 later.
- **Source.** The source code is outside the surface; "no handling of zero" is read from the
  stack line of E1.
- **Tokens.** `usage.tokens` is null: the session could not capture the orchestrator totals.

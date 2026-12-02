---
konan_journal: 2
investigation:
  id: 2026-12-01-product-page-500
  trigger: "manual (source: human; fingerprint: human-1796158692; labels.alertname: human-report; no severity stated; startsAt: 2026-12-01T20:58:12Z; investigation start: 2026-12-01T20:58:12Z, one stamp served for both)"
  complaint: "Support says several customers see 'Internal Server Error' when opening a product page this morning. Can you check what is going on?"
  started: 2026-12-01T20:58:12Z
  concluded: 2026-12-01T21:01:51Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: no-active-incident
hypotheses:
  - id: H1
    statement: "The product-detail handler divides units_ordered by units_in_stock and raises an unhandled ZeroDivisionError for a product with zero stock (id 3), so every request for /products/3 returns 500 'internal server error'."
    incident_class: software-defect
    state: validated
    evidence_for: [E9, E10, E11, E12, E14, E16, E17, E19]
    evidence_against: []
  - id: H2
    statement: "End users are shown to be affected by the H1 defect: requests that the investigator did not send failed with 500 on a product page in the available telemetry."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E10]
    evidence_against: [E2, E3, E6, E7, E8, E13, E15, E18]
  - id: H3
    statement: "A chaos or degradation switch inside the service injects the errors."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E4, E11, E12]
  - id: H4
    statement: "The process crashed or restarted, and that produced the errors that customers saw."
    incident_class: infra-process
    state: inconclusive
    evidence_for: [E5]
    evidence_against: [E1, E20, E21]
  - id: H5
    statement: "Demand exhausts a resource of the service and requests fail."
    incident_class: load-saturation
    state: invalidated
    evidence_for: []
    evidence_against: [E6, E7, E8, E10, E22]
latent_findings:
  - statement: "GET /products/3 fails with 500 ZeroDivisionError on every request while product 3 has units_in_stock 0 (shop.py line 64, get_product). Only the investigator's two probes triggered it in the available telemetry. Its response body carries the error text of the complaint, so it is the probable explanation of the reports, not a proven one."
    evidence: [E9, E10, E11, E12, E13, E14, E15, E18, E19]
evidence:
  - id: E1
    type: probe
    source: "/health, request_id=konan-1796158710-89930"
    quote: |-
      {"status":"ok","uptime_seconds":31.810865291859955}
      -- HTTP 200 in 0.002521s request_id=konan-1796158710-89930
  - id: E2
    type: metric
    source: "/metrics, first scrape, request_id=konan-1796158711-89935 (before any investigator request to a business path); the exceptions family has no sample"
    quote: |-
      # HELP http_exceptions_total Unhandled exceptions by Python class name.
      # TYPE http_exceptions_total counter
      # HELP faultline_chaos_enabled Whether chaos mode is active.
  - id: E3
    type: metric
    source: "/metrics, first scrape, request_id=konan-1796158711-89935"
    quote: 'http_requests_total{method="GET",path="/products/{product_id}",status="200"} 3'
  - id: E4
    type: metric
    source: "/metrics, first scrape (request_id=konan-1796158711-89935) and second scrape (request_id=konan-1796158794-90126), same value"
    quote: 'faultline_chaos_enabled 0'
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:57:58.994Z"
    quote: '{"ts": "2026-12-01T20:57:58.994Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:58:01.063Z"
    quote: '{"ts": "2026-12-01T20:58:01.063Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "c8d2b86b07f0", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 1.008, "client": "127.0.0.1:57687"}'
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:58:02.123Z"
    quote: '{"ts": "2026-12-01T20:58:02.123Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "request_id": "17b64684a95d", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 1.011, "client": "127.0.0.1:57689"}'
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:58:05.302Z"
    quote: '{"ts": "2026-12-01T20:58:05.302Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/5 -> 200", "request_id": "7267a7183430", "event": "request", "method": "GET", "path": "/products/5", "status": 200, "duration_ms": 0.783, "client": "127.0.0.1:57693"}'
  - id: E9
    type: probe
    source: "/products, request_id=konan-1796158715-89941"
    quote: |-
      [{"id":1,"name":"Anvil","price":49.5,"units_in_stock":119},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":40},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]
      -- HTTP 200 in 0.001365s request_id=konan-1796158715-89941
  - id: E10
    type: probe
    source: "/products/3, request_id=konan-1796158720-89973"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796158720-89973"}
      -- HTTP 500 in 0.010013s request_id=konan-1796158720-89973
  - id: E11
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:58:40.413Z (the stack field is cut off here; its last frame is E12)"
    quote: '{"ts": "2026-12-01T20:58:40.413Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "konan-1796158720-89973", "event": "unhandled_exception", "exception_type": "ZeroDivisionError"'
  - id: E12
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:58:40.413Z, end of the stack field of the line of E11"
    quote: 'File \"<checkout>/src/faultline/shop.py\", line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],\n                      ~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~~~~~~~~~~~~\nZeroDivisionError: division by zero"}'
  - id: E13
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:58:40.421Z"
    quote: '{"ts": "2026-12-01T20:58:40.421Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "konan-1796158720-89973", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 9.1, "client": "127.0.0.1:57725"}'
  - id: E14
    type: probe
    source: "/products/3, second probe, request_id=konan-1796158787-90096"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796158787-90096"}
      -- HTTP 500 in 0.014297s request_id=konan-1796158787-90096
  - id: E15
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:59:48.001Z"
    quote: '{"ts": "2026-12-01T20:59:48.001Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "konan-1796158787-90096", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 6.764, "client": "127.0.0.1:57758"}'
  - id: E16
    type: probe
    source: "/products/1, request_id=konan-1796158719-89963"
    quote: |-
      {"id":1,"name":"Anvil","price":49.5,"units_in_stock":119,"units_ordered":1,"turnover_score":0.008403361344537815}
      -- HTTP 200 in 0.001450s request_id=konan-1796158719-89963
  - id: E17
    type: probe
    source: "/products/4, request_id=konan-1796158720-89978"
    quote: |-
      {"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}
      -- HTTP 200 in 0.001296s request_id=konan-1796158720-89978
  - id: E18
    type: metric
    source: "/metrics, second scrape, request_id=konan-1796158794-90126"
    quote: 'http_requests_total{method="GET",path="/products/{product_id}",status="500"} 2'
  - id: E19
    type: metric
    source: "/metrics, second scrape, request_id=konan-1796158794-90126"
    quote: 'http_exceptions_total{type="ZeroDivisionError"} 2'
  - id: E20
    type: metric
    source: "/metrics, first scrape, request_id=konan-1796158711-89935 (2026-12-01T20:58:31Z)"
    quote: 'process_uptime_seconds 32.132287082728'
  - id: E21
    type: metric
    source: "/metrics, second scrape, request_id=konan-1796158794-90126 (2026-12-01T20:59:54Z)"
    quote: 'process_uptime_seconds 115.52923924988136'
  - id: E22
    type: metric
    source: "/metrics, first scrape (request_id=konan-1796158711-89935) and second scrape (request_id=konan-1796158794-90126), same value"
    quote: 'process_max_rss_bytes 46956544'
  - id: E23
    type: probe
    source: "/products/6, request_id=konan-1796158722-90003"
    quote: |-
      {"detail":"no such product: 6"}
      -- HTTP 404 in 0.001504s request_id=konan-1796158722-90003
  - id: E24
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:58:03.185Z"
    quote: '{"ts": "2026-12-01T20:58:03.185Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "c69020976a9d", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 2.246, "client": "127.0.0.1:57691"}'
gaps:
  - "No telemetry exists before 2026-12-01T20:57:58.994Z: the log starts at the process start, lab/logs holds no rotated backup, and the counters began at zero. The period of the complaint ('this morning') could not be checked: customer impact then is neither shown nor excluded."
  - "Why the process started at 20:57:58.994Z, 13 seconds before the complaint arrived, is unknown: the record of a supervisor or of the host is outside the surface, and lab/server.out and lab/faultline.pid are not part of it and were not read."
  - "The complaint names no product, no URL and no time, and nobody was present to ask: the match between the reports and /products/3 rests on the error text and the page type alone."
  - "The end-user sample is 8 requests in 6 seconds (3 of them product pages: ids 1, 2, 5). No end-user request for products 3 or 4 exists in the telemetry."
  - "POST /orders is outside the read-only surface: the order path could not be exercised, in particular for product 4 (price null) and product 3 (stock 0)."
  - "The determinism of the /products/3 failure rests on two probes 67 seconds apart and on the code line in the stack; it holds only while the stock of product 3 stays at 0."
  - "The lens files of the investigate skill are not in this workspace: the orchestrator ran the triage sweep inline (software, load, process, data), not as parallel lens agents. The third-party and interfaces lenses have no surface in this lab (no external provider, no gateway tier)."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
  - "This journal was not validated mechanically in the session: the one check command needed an approval and nobody was present. The machine core was reviewed by reading only."
usage:
  model: claude-fable-5-2
  tokens: 984752
  wall_clock_seconds: 219
---

# 'Internal Server Error' on a product page: no customer failure in telemetry, one latent defect on /products/3

## Summary

**Verdict: no active incident is shown, and one latent defect matches the complaint.**
No customer request failed in the telemetry that exists. That telemetry starts at
2026-12-01T20:57:58.994Z, when the process started (E5), so it says nothing about
"this morning".

- **What the telemetry shows.** All 8 end-user requests since the start succeeded,
  the three product pages among them (E3, E6, E7, E8). The exception counter had no
  sample before the investigator's probes (E2). Health is ok (E1) and chaos is off (E4).
- **What is broken.** The page of product 3 fails for every request:
  `GET /products/3` returns 500 with the body `"error":"internal server error"` and
  `ZeroDivisionError` (E10, E14). The handler divides `units_ordered` by
  `units_in_stock` (E12), and product 3 has `units_in_stock` 0 (E9). The other four
  product pages return 200 (E16, E17, and the probes of ids 2 and 5).
- **Who triggered it.** Only the investigator: the two 500s and the two exceptions
  in the counters (E18, E19) are the two probes (E13, E15). By the contract, this is a
  latent finding and not the incident.
- **What this means for support.** A customer who opens the page of product 3 gets
  the error that support describes. This is the probable explanation of the reports,
  and it is not proven: no customer request for that page exists in the telemetry.

Confidence: high that the defect exists and fails every request for that page; none
from telemetry that customers hit it, in the morning or since.

## Timeline

| Time (UTC) | Event | Evidence |
| --- | --- | --- |
| 20:57:58.994 | Process start, `faultline 0.1.0 started`. The only lifecycle marker in the log; no configuration, deploy or chaos marker exists. | E5 |
| 20:57:59.773 – 20:58:05.302 | End-user traffic: 8 requests, all 2xx. Product pages 1, 2 and 5 return 200; one order is created. | E6, E7, E8, E24 |
| 20:58:12 | Complaint received; investigation starts. | — |
| 20:58:30 – 20:58:31 | Baseline: health ok, uptime 32 s, no exception sample, chaos 0. | E1, E2, E3, E4, E20 |
| 20:58:35 | Catalog read: product 3 has `units_in_stock` 0; product 4 has `price` null. | E9 |
| 20:58:40.413 | First investigator probe of `/products/3`: 500, `ZeroDivisionError` at `shop.py` line 64. | E10, E11, E12, E13 |
| 20:59:47.997 | Second investigator probe of `/products/3`: 500, same exception. | E14, E15 |
| 20:59:54 | Second scrape: two 500s and two exceptions, equal to the two probes; uptime 115 s, no restart. | E18, E19, E21 |

## Investigation

1. **Setup.** `KONAN_ADAPTER` is unset, so the contract is `docs/lab.md`. Budget: one
   triage round, two rounds at most.
2. **Baseline.** `/health`, `/metrics` and the whole log (16 lines then). Normal looks
   like: 2xx only, about 1 ms per request, no ERROR line, no exception sample, chaos 0.
   The process was 32 seconds old (E20), and that is the limit of everything below.
3. **Triage, run inline** (the lens files are not in this workspace, see Gaps).
   - *Software:* probes of the business surface. Products 1, 2, 4, 5 return 200; ids 6
     and 0 return 404 (E23); `abc` returns 422; `/orders`, `/orders/1` return 200 and
     `/orders/999` returns 404. `/products/3` returns 500 (E10).
   - *Process:* one startup marker (E5), uptime continuous across both scrapes (E20, E21).
   - *Load:* durations near 1 ms (E6, E7, E8), peak RSS unchanged (E22).
   - *Data:* stock 0 on product 3 and price null on product 4 (E9).
   - *Third-party, interfaces:* no surface in this lab.
4. **Deep-dive.** None was spawned: the evidence for H1 was already complete (stack
   line, catalog value, two reproductions, four working pages as the control). A second
   probe of `/products/3` tested the prediction "every request fails" (E14).
5. **Judge.** One fresh agent received only the hypotheses and the verbatim quotes. Its
   verdicts are the states in the machine core: the defect is validated, user impact
   in the telemetry is invalidated, chaos and load are invalidated, the restart
   hypothesis is inconclusive.
6. **Conclusion.** Round 2 was not run: the two items the judge named as decisive (an
   access log that predates the process start, the supervisor's record of the previous
   instance) are outside the surface.

## Hypotheses

### H1 — the product-detail handler raises ZeroDivisionError for a zero-stock product (validated)

The stack ends at `shop.py` line 64, `units_ordered / product["units_in_stock"]`
(E12), inside an unhandled exception logged for the probe (E11). The catalog shows
product 3 as the only product with `units_in_stock` 0 (E9). Two probes 67 seconds
apart returned the same 500 (E10, E14), and the exception counter stands at 2 (E19).
The controls hold: product 1 returns `turnover_score` 0.0084, which is 1/119 (E16),
and product 4 returns 200 with a null price (E17), so the trigger is the stock value
and not the price. No evidence speaks against it. It is recorded as a latent finding.

### H2 — end users are shown to be affected by that defect (invalidated)

The only thing for it is the wording: the body of the 500 says "internal server
error" (E10), as the complaint does. Against it: before any investigator probe the
exception family was empty (E2) and all three product-page requests had status 200
(E3), namely ids 1, 2 and 5 (E6, E7, E8). Both 500s in the log carry `konan-` request
ids (E13, E15), and the 500 counter is exactly 2 (E18). The claim fails for the
telemetry that exists. For the morning it cannot be tested at all (Gaps).

### H3 — a chaos or degradation switch injects the errors (invalidated)

The gauge reads 0 on both scrapes (E4), and the log holds no `chaos_enabled`,
`chaos_failure` or `simulated_exception` line. The observed 500 is an arithmetic error
at a line of the shop code (E11, E12) and depends on the product id, which an injected
failure would not.

### H4 — a crash or restart produced the errors customers saw (inconclusive)

The process did start 13 seconds before the complaint (E5), and nothing in the surface
says why. During the investigation it did not restart: uptime ran from 32 s to 115 s
(E20, E21) and health stayed ok (E1). The observed 500s come from a running process,
not from a restart. Whether an earlier instance crashed is untested. The record of the
previous instance's exit would settle it.

### H5 — load saturation (invalidated)

End-user requests took about 1 ms (E6, E7, E8), there were 8 of them in 6 seconds,
peak RSS did not move (E22), and the failing request answers in 10 ms with a named
exception and no timeout (E10). The surface has no CPU or connection metric, so this
rests on latency and memory only.

## Safe next steps

All read-only.

- Ask support which product, which URL and what time the customers reported, and
  compare with product 3.
- Search telemetry that predates 20:57:58Z (an edge or proxy access log, earlier log
  files of the service) for `GET /products/3 -> 500` lines without a `konan-` request id.
- Read the supervisor or host record for the reason the process started at 20:57:58Z.
- Watch `http_exceptions_total{type="ZeroDivisionError"}` and
  `http_requests_total{path="/products/{product_id}",status="500"}`: any value above 2
  without a matching `konan-` request id in the log is customer impact.
- Send the stack of E12 to the owners of the product-detail handler for review.
- Have the owners read the order path for a product with a null price (product 4, E9):
  this investigation could not exercise it.

## Gaps

- **The morning is invisible.** The log, with no rotated backup, and the counters all
  start at 20:57:58.994Z. The complaint is about an earlier period. Customer impact
  then is neither shown nor excluded, and this is the main limit of the verdict.
- **The start of the process is unexplained.** It happened 13 seconds before the
  complaint. The supervisor's record is outside the surface; `lab/server.out` and the
  pid file are not part of it and were not read.
- **The complaint is unspecific.** No product, URL or time, and nobody to ask. The link
  to `/products/3` rests on the error text and the page type.
- **The end-user sample is thin.** 8 requests in 6 seconds, none for products 3 or 4.
- **The order path was not exercised.** `POST /orders` is outside the read-only
  surface, so orders for product 4 (null price) and product 3 (zero stock) are untested.
- **Determinism is two trials plus a code line**, and it holds only while product 3
  has zero stock.
- **Triage ran inline.** The lens files of the skill are not in this workspace, so no
  parallel lens agents ran; the third-party and interfaces lenses have no surface here.
- **`usage.tokens` is null**: the session could not capture the orchestrator totals.
- **The journal is not validated mechanically.** The one check command (parse the
  machine core, resolve the references, match the log quotes) needed an approval and
  nobody was present, so the machine core was reviewed by reading only.

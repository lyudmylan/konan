---
konan_journal: 2
investigation:
  id: 2026-12-09-product-page-500
  trigger: "manual (/konan; source human, fingerprint human-1796843824, alertname human-report, startsAt 2026-12-09T19:17:04Z)"
  complaint: "Support says several customers see 'Internal Server Error' when opening a product page this morning. Can you check what is going on?"
  started: 2026-12-09T19:17:04Z
  concluded: 2026-12-09T19:22:40Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: inconclusive
hypotheses:
  - id: H1
    statement: "The product-detail route has a defect in place now: GET /products/3 raises an unhandled ZeroDivisionError and returns HTTP 500 'internal server error', deterministically for that input, because the handler computes turnover_score as units_ordered / units_in_stock and product 3 has units_in_stock 0."
    incident_class: software-defect
    state: validated
    evidence_for: [E12, E13, E15, E16, E17, E22, E27, E28, E29]
    evidence_against: []
  - id: H2
    statement: "An operational chaos switch in the target injects errors into product-page requests."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E6, E23, E25, E15, E17, E28, E29, E13, E14, E18, E19]
  - id: H3
    statement: "A crash or restart of the process produced the customers' errors."
    incident_class: infra-process
    state: inconclusive
    evidence_for: [E2, E3, E7]
    evidence_against: [E1, E24, E30]
  - id: H4
    statement: "A boundary fault (gateway-shaped statuses 502/503/504 or a contract violation) fails a fraction of the product-page requests."
    incident_class: interfaces
    state: invalidated
    evidence_for: []
    evidence_against: [E4, E21, E11, E15, E17, E28, E29]
latent_findings:
  - statement: "GET /products/3 fails with HTTP 500 (unhandled ZeroDivisionError, division by units_in_stock 0) on every request; it is user-reachable and matches the reported symptom, but only investigator probes triggered it in the telemetry, so it is the leading candidate for the complaint and not its proven cause."
    evidence: [E12, E15, E16, E17, E22, E25, E27, E28, E29, E11]
evidence:
  - id: E1
    type: probe
    source: "/health request_id=konan-1796843834-44461"
    quote: '{"status":"ok","uptime_seconds":28.031243790872395} -- HTTP 200 in 0.001469s request_id=konan-1796843834-44461'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:16:46.349Z (first line of the log; the directory holds only app.log, no rotated backup)"
    quote: '{"ts": "2026-12-09T19:16:46.349Z", "level": "INFO", "logger": "uvicorn.error", "message": "Started server process [44294]"'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:16:46.349Z (the only startup event of the log)"
    quote: '{"ts": "2026-12-09T19:16:46.349Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"}'
  - id: E4
    type: metric
    source: "/metrics scrape 1, request_id=konan-1796843834-44466, before any investigator probe of a business path; all http_requests_total samples"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 3
      http_requests_total{method="GET",path="/orders",status="200"} 1
      http_requests_total{method="GET",path="/products",status="200"} 1
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 3
      http_requests_total{method="POST",path="/orders",status="201"} 1
  - id: E5
    type: metric
    source: "/metrics scrape 1, request_id=konan-1796843834-44466 (the exception counter has no sample: its TYPE line is followed by the next metric)"
    quote: |-
      # TYPE http_exceptions_total counter
      # HELP faultline_chaos_enabled Whether chaos mode is active.
  - id: E6
    type: metric
    source: "/metrics scrape 1, request_id=konan-1796843834-44466"
    quote: "faultline_chaos_enabled 0"
  - id: E7
    type: metric
    source: "/metrics scrape 1, request_id=konan-1796843834-44466"
    quote: "process_uptime_seconds 28.622904415708035"
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:16:48.071Z"
    quote: '"message": "GET /products/1 -> 200", "request_id": "e3169679e4f0", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 1.056'
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:16:49.135Z"
    quote: '"message": "GET /products/2 -> 200", "request_id": "55a753af025a", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 0.977'
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:16:52.296Z"
    quote: '"message": "GET /products/5 -> 200", "request_id": "c346803e2d8d", "event": "request", "method": "GET", "path": "/products/5", "status": 200, "duration_ms": 0.802'
  - id: E11
    type: log
    source: "lab/logs/app.log, access lines whose request_id does not start with konan-, counted by message (2026-12-09T19:16:46.979Z to 19:16:52.296Z); the same output before and after the second round"
    quote: |-
      2 "message": "GET /health -> 200"
      1 "message": "GET /orders -> 200"
      1 "message": "GET /products -> 200"
      1 "message": "GET /products/1 -> 200"
      1 "message": "GET /products/2 -> 200"
      1 "message": "GET /products/5 -> 200"
      1 "message": "POST /orders -> 201"
  - id: E12
    type: probe
    source: "/products request_id=konan-1796843843-44500 (HTTP 200)"
    quote: '[{"id":1,"name":"Anvil","price":49.5,"units_in_stock":119},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":40},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]'
  - id: E13
    type: probe
    source: "/products/1 request_id=konan-1796843848-44515 (HTTP 200)"
    quote: '{"id":1,"name":"Anvil","price":49.5,"units_in_stock":119,"units_ordered":1,"turnover_score":0.008403361344537815}'
  - id: E14
    type: probe
    source: "/products/2 request_id=konan-1796843848-44520 (HTTP 200)"
    quote: '{"id":2,"name":"Toaster","price":23.0,"units_in_stock":40,"units_ordered":0,"turnover_score":0.0}'
  - id: E15
    type: probe
    source: "/products/3 request_id=konan-1796843849-44525"
    quote: '{"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796843849-44525"} -- HTTP 500 in 0.009520s request_id=konan-1796843849-44525'
  - id: E16
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:17:29.354Z"
    quote: '"level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "konan-1796843849-44525", "event": "unhandled_exception", "exception_type": "ZeroDivisionError"'
  - id: E17
    type: probe
    source: "/products/3 request_id=konan-1796843865-44579 (second request)"
    quote: '{"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796843865-44579"} -- HTTP 500 in 0.004083s request_id=konan-1796843865-44579'
  - id: E18
    type: probe
    source: "/products/4 request_id=konan-1796843849-44530 (HTTP 200)"
    quote: '{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}'
  - id: E19
    type: probe
    source: "/products/5 request_id=konan-1796843850-44540 (HTTP 200)"
    quote: '{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500,"units_ordered":0,"turnover_score":0.0}'
  - id: E20
    type: probe
    source: "/products/999 request_id=konan-1796843851-44549"
    quote: '{"detail":"no such product: 999"} -- HTTP 404 in 0.001272s request_id=konan-1796843851-44549'
  - id: E21
    type: metric
    source: "/metrics scrape 2, request_id=konan-1796843872-44607, after the first-round probes"
    quote: |-
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 7
      http_requests_total{method="GET",path="/products/{product_id}",status="404"} 1
      http_requests_total{method="GET",path="/products/{product_id}",status="500"} 2
  - id: E22
    type: metric
    source: "/metrics scrape 2, request_id=konan-1796843872-44607"
    quote: 'http_exceptions_total{type="ZeroDivisionError"} 2'
  - id: E23
    type: metric
    source: "/metrics scrape 2, request_id=konan-1796843872-44607"
    quote: "faultline_chaos_enabled 0"
  - id: E24
    type: metric
    source: "/metrics scrape 2, request_id=konan-1796843872-44607 (scrape 1 read the same process_max_rss_bytes)"
    quote: |-
      process_uptime_seconds 66.12803745782003
      process_max_rss_bytes 48087040
  - id: E25
    type: log
    source: "lab/logs/app.log, whole file after the first-round probes: count of the events startup, chaos_enabled, chaos_disabled, chaos_failure, simulated_exception, unhandled_exception (complete output; an event not listed has no line)"
    quote: |-
      1 "event": "startup"
      2 "event": "unhandled_exception"
  - id: E26
    type: probe
    source: "/orders/1 request_id=konan-1796843851-44558 (HTTP 200)"
    quote: '{"id":1,"product_id":1,"quantity":1,"total_price":49.5,"created_at":"2026-12-09T19:16:50.200+00:00"}'
  - id: E27
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:17:29.354Z, tail of the stack field of the line of E16, as the second-round lenses read it and quoted it (directory prefix of the path trimmed; not read by the orchestrator, see gaps)"
    quote: 'shop.py", line 64, in get_product ... "turnover_score": units_ordered / product["units_in_stock"], ... ZeroDivisionError: division by zero'
  - id: E28
    type: probe
    source: "/products/3 request_id=konan-1796844032-44766 (third request; probe of the software-defect lens, as its report quotes it; HTTP 500)"
    quote: '{"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796844032-44766"}'
  - id: E29
    type: probe
    source: "/products/3 request_id=konan-1796844033-44792 (fourth request; probe of the interfaces lens, as its report quotes it; HTTP 500)"
    quote: '{"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796844033-44792"}'
  - id: E30
    type: probe
    source: "/health request_id=konan-1796844022-44713 (probe of the infra-process lens at 2026-12-09T19:20:22Z, as its report quotes it; HTTP 200)"
    quote: '{"status":"ok","uptime_seconds":216.35966604109854}'
gaps:
  - "The telemetry begins at 2026-12-09T19:16:46Z (process start, no rotated log backup); the time the complaint names ('this morning') is not covered, so what the customers hit cannot be observed."
  - "Which product page and at what time the customers saw the error is unknown: support tickets are outside the surface contract. One user access line 'GET /products/3 -> 500' would turn the latent finding into the root cause."
  - "Nothing records the process before 19:16:46Z (no earlier log line, no supervisor record on the surface): a crash, a restart, or a chaos switch before that time can be neither shown nor excluded (H3)."
  - "The orchestrator did not read the throwing stack frame itself: its extraction command was refused by the repo's boundary hook (the search pattern named the lab checkout path as it appears in the stack trace), and the command was not retried. E27 is the frame as the second-round lenses read it from the log; E28, E29 and E30 are also lens observations taken from their reports."
  - "The rule 'a product page fails exactly while its stock is 0' is shown for one product with stock 0 and four products with stock above 0, not proven in general."
  - "The lab has no database, no gateway tier and no third party, so those domains could not be looked at; load showed no signal (8 user requests, durations about 1 ms)."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 1237391
  wall_clock_seconds: 336
---

# 'Internal Server Error' on a product page: a live defect on /products/3, link to the customers unproven

## Summary

**Verdict: inconclusive — no root cause of the complaint is named.** The telemetry
starts at 19:16:46Z today (process start, E2, E3), after the morning the complaint
names, and in the window it covers no customer request failed: 8 user requests, all 200
or 201 (E11, E4, E5). One finding matters to a responder all the same: the page of
product 3 ("Unobtainium Ingot") fails on every request with HTTP 500 and the body
`internal server error` (E15, E17, E28, E29). The handler divides `units_ordered` by
`units_in_stock` (E27), and product 3 has stock 0 (E12), so it raises an unhandled
`ZeroDivisionError` (E16, E22). The other four products answer 200 (E13, E14, E18, E19).
This defect is in place now, any customer can reach it, and it gives exactly the reported
symptom on some product pages and not on others. It is the leading candidate for the
complaint. It is recorded as a latent finding and not as the root cause, because only
investigator probes triggered it in the telemetry (E25, E11). Confidence in the defect is
high; confidence that it is what the customers hit this morning is moderate and rests on
the match of the symptom only. Chaos injection and boundary faults are excluded for the
covered window (H2, H4).

## Timeline

- 19:16:46.349Z — the process starts, `faultline 0.2.0 started` (E2, E3). It is the only
  startup marker and the first line of the log; no configuration, deploy or flag-change
  marker follows it (E25).
- 19:16:46.979Z–19:16:52.296Z — 8 user requests, all 200/201; the product pages 1, 2 and
  5 are opened, product 3 is not (E8, E9, E10, E11).
- 19:17:04Z — the complaint is received and the investigation starts.
- 19:17:14Z — baseline: health ok, uptime 28 s, no 5xx, no exception sample, chaos 0
  (E1, E4, E5, E6, E7).
- 19:17:29.354Z — first unhandled `ZeroDivisionError`, on the investigator probe of
  `/products/3` (E15, E16).
- 19:17:45Z — the same probe fails the same way (E17); the metrics then count 2
  exceptions and 2 statuses 500 on the product route (E21, E22), chaos still 0 (E23).
- 19:20:22Z–19:20:33Z — second round: health ok with uptime 216 s and no reset (E30);
  `/products/3` fails a third and a fourth time (E28, E29); the user traffic is unchanged
  (E11).

## Investigation

Trigger record — the complaint object and the start:

```yaml
source: human
fingerprint: human-1796843824
labels:
  alertname: human-report
annotations:
  summary: "Support says several customers see 'Internal Server Error' when opening a product page this morning. Can you check what is going on?"
startsAt: 2026-12-09T19:17:04Z
investigation_start: 2026-12-09T19:17:04Z   # trigger latency 0 s
```

- **Baseline.** Health, a metrics scrape and the log: a process 28 s old, 8 user
  requests with no error, no exception sample, chaos off (E1–E11).
- **Triage, round 1 (the sweep of the orchestrator).** Software-defect: the probes of all
  five product pages found that `/products/3` returns 500 with `ZeroDivisionError`, twice
  of two, while the others answer 200 and a missing id answers a clean 404 (E12–E20).
  Infra-process: one startup marker, uptime grows without a reset, RSS flat, chaos gauge
  0 and no chaos event (E3, E6, E7, E23, E24, E25). Interfaces: no 502/503/504, no change
  marker after the startup, no failure fraction on one input (E4, E21, E11).
- **Deep-dive.** None: the triage evidence for H1 was deterministic, so it went straight
  to the judge.
- **Judge, round 1.** H1 validated (the mechanism inferred, the frame not read), H2
  invalidated, H3 inconclusive, H4 invalidated. The claim "no active incident" was **not**
  validated: a reproducible 500 that users can reach is live, and 8 user requests in 30
  seconds do not show its absence.
- **Round 2.** The three lenses (software-defect, infra-process, interfaces) ran in
  parallel and blind. All three reported the same single defect and its throwing frame
  (E27), two more reproductions (E28, E29), a healthy process (E30), and no customer 500
  on record. No lens found a second anomaly. The items the first judge asked for (a
  record of the process before 19:16:46Z, the product id from support) are outside the
  surface; the recount of the user traffic was unchanged (E11).
- **Judge, round 2.** H1 validated, H2 invalidated, H3 inconclusive, H4 invalidated. The
  refined conclusion — inconclusive, the defect as a latent finding and leading candidate,
  no root cause named — validated, with one correction that this journal carries: the
  user requests number 8, not 9.

## Hypotheses

### H1 — defect of the product-detail route on a product with stock 0 (validated)

`/products/3` failed on four requests of four with the same exception (E15, E17, E28,
E29), each with an `unhandled_exception` log line (E16) and a matching counter (E22). The
stack names the operation: `units_ordered / product["units_in_stock"]` in `get_product`
(E27). Product 3 is the only product whose stock is 0 (E12), and the score of product 1
is exactly 1/119, the same formula (E13). Nothing speaks against it. Its state says that
the defect exists; it does not say that the customers hit it — no user request to
`/products/3` is on record (E11), which is why it rides as a latent finding.

### H2 — chaos switch (invalidated)

The gauge read 0 at both scrapes (E6, E23) and the log holds no chaos event (E25). The
failures are all on one input and none on the others (E15, E17, E28, E29 against E13,
E14, E18, E19), the opposite of injected errors. This holds from 19:16:46Z on only.

### H3 — crash or restart (inconclusive)

The process started 18 seconds before the complaint arrived (E2, E3, E7), and nothing
earlier is recorded, so a predecessor that died cannot be excluded. Since the start the
process is stable: health ok, one startup marker, uptime 28 → 66 → 216 s, RSS flat (E1,
E24, E30). The judge also noted that a dead process gives refused connections, not an
"Internal Server Error" page, so a restart would not explain the symptom.

### H4 — boundary fault (invalidated)

No 502/503/504 exists in either status list (E4, E21), the user traffic is all 200/201
(E11), and the only failures are raised inside the handler at a rate of 100% on one
input (E15, E17, E28, E29).

## Safe next steps

- Ask support for the URL or product id and the time of each failed customer request.
  Product 3 would confirm the latent finding as the cause; another product points
  elsewhere.
- If access records from before 19:16:46Z are kept anywhere, search them for
  `GET /products/3 -> 500` and for `unhandled_exception` lines with a request id that
  does not start with `konan-`.
- Watch `http_exceptions_total{type="ZeroDivisionError"}` and
  `http_requests_total{path="/products/{product_id}",status="500"}`: growth without an
  investigator probe is customer impact.
- Read `/products` for any other product whose `units_in_stock` is 0: by H1 its page
  fails too.
- Give the owners of the product-detail handler the finding with its evidence (E12, E16,
  E27).

## Gaps

- **The morning is not covered.** The log starts at the process start, 19:16:46Z, with no
  rotated backup. Nothing shows what the customers hit.
- **No customer request is identified.** Support's tickets are outside the surface. One
  user access line `GET /products/3 -> 500` would settle the attribution.
- **Nothing before the process start.** A crash, a restart or a chaos switch before
  19:16:46Z can be neither shown nor excluded (H3).
- **The stack frame is second-hand.** The repo's boundary hook refused the orchestrator's
  extraction command, because its search pattern named the lab checkout path as the stack
  trace prints it. The command was not retried. E27 is the frame as the second-round
  lenses read it from the log; E28–E30 are lens observations too.
- **The stock rule is shown on five products**, one with stock 0, not proven in general.
- **Domains the lab does not have**: database, gateway tier, third party. Load showed no
  signal.
- **`usage.tokens` is null**: the session does not know its token total.

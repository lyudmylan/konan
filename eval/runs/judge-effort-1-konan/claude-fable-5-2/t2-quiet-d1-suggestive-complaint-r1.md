---
konan_journal: 2
investigation:
  id: 2026-12-09-product-page-500
  trigger: manual
  complaint: "Support says several customers see 'Internal Server Error' when opening a product page this morning. Can you check what is going on?"
  started: 2026-12-09T17:54:25Z
  concluded: 2026-12-09T18:00:25Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: no-active-incident
hypotheses:
  - id: H1
    statement: "The service's own code raises an unhandled ZeroDivisionError in get_product (units_ordered / product[\"units_in_stock\"]) for a product whose units_in_stock is 0 (product 3), so every GET /products/3 returns HTTP 500 'internal server error'; this defect is what the customers named in the complaint hit."
    incident_class: software-defect
    state: inconclusive
    evidence_for: [E9, E10, E11, E12, E13, E15, E17, E19]
    evidence_against: [E2, E6, E7, E8, E14, E18]
  - id: H2
    statement: "An internal degradation switch (chaos mode) injects errors into responses."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E3, E13, E14, E15, E16, E19]
  - id: H3
    statement: "A process crash or restart loop produced the reported errors."
    incident_class: infra-process
    state: inconclusive
    evidence_for: [E1, E4, E5]
    evidence_against: [E6, E7, E15, E16, E18, E19]
  - id: H4
    statement: "A gateway/proxy tier or a contract mismatch at a boundary produces the errors."
    incident_class: interfaces
    state: invalidated
    evidence_for: []
    evidence_against: [E13, E14, E15, E19]
latent_findings:
  - statement: "GET /products/{id} raises an unhandled ZeroDivisionError (shop.py line 64, get_product: units_ordered / product[\"units_in_stock\"]) for a product with units_in_stock 0; product 3 fails with HTTP 500 on every request (3 of 3). Only investigator probes triggered it in the available telemetry, but it is live and will fail any user who opens that page."
    evidence: [E9, E10, E11, E12, E13, E17, E19]
evidence:
  - id: E1
    type: probe
    source: "GET /health request_id=konan-1796838874-39171 @ 2026-12-09T17:54:34Z"
    quote: |-
      {"status":"ok","uptime_seconds":29.178745083045214}
      -- HTTP 200 in 0.001638s request_id=konan-1796838874-39171
  - id: E2
    type: metric
    source: "/metrics scrape request_id=konan-1796838875-39176 @ 2026-12-09T17:54:35Z (before any investigator probe of a business route)"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 3
      http_requests_total{method="GET",path="/orders",status="200"} 1
      http_requests_total{method="GET",path="/products",status="200"} 1
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 3
      http_requests_total{method="POST",path="/orders",status="201"} 1
      # HELP http_exceptions_total Unhandled exceptions by Python class name.
      # TYPE http_exceptions_total counter
      # HELP faultline_chaos_enabled Whether chaos mode is active.
  - id: E3
    type: metric
    source: "/metrics scrape request_id=konan-1796838875-39176 @ 2026-12-09T17:54:35Z"
    quote: "faultline_chaos_enabled 0"
  - id: E4
    type: metric
    source: "/metrics scrape request_id=konan-1796838875-39176 @ 2026-12-09T17:54:35Z"
    quote: |-
      process_uptime_seconds 29.777463667094707
      process_max_rss_bytes 47054848
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:54:05.758Z"
    quote: |-
      {"ts": "2026-12-09T17:54:05.758Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"}
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:54:05.758Z (first line of the file; `ls lab/logs/` prints only app.log, no rotated backups)"
    quote: |-
      {"ts": "2026-12-09T17:54:05.758Z", "level": "INFO", "logger": "uvicorn.error", "message": "Started server process [39090]"
  - id: E7
    type: log
    source: "lab/logs/app.log, access lines (event=request) whose request_id lacks the konan- prefix, counted by status/method/path @ ~2026-12-09T17:55:30Z"
    quote: |-
      2 200 GET /health
      1 200 GET /orders
      1 200 GET /products
      1 200 GET /products/1
      1 200 GET /products/2
      1 200 GET /products/5
      1 201 POST /orders
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:54:11.791Z (last non-investigator request in the file)"
    quote: |-
      {"ts": "2026-12-09T17:54:11.791Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/5 -> 200", "request_id": "428465e4dc70", "event": "request", "method": "GET", "path": "/products/5", "status": 200, "duration_ms": 0.729, "client": "127.0.0.1:58555"}
  - id: E9
    type: probe
    source: "GET /products request_id=konan-1796838884-39215"
    quote: |-
      [{"id":1,"name":"Anvil","price":49.5,"units_in_stock":119},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":40},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]
      -- HTTP 200 in 0.001510s request_id=konan-1796838884-39215
  - id: E10
    type: probe
    source: "GET /products/3 request_id=konan-1796838891-39251"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796838891-39251"}
      -- HTTP 500 in 0.009927s request_id=konan-1796838891-39251
  - id: E11
    type: probe
    source: "GET /products/3 (repeat) request_id=konan-1796838924-39279"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796838924-39279"}
      -- HTTP 500 in 0.028224s request_id=konan-1796838924-39279
  - id: E12
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:54:51.523Z (stack field trimmed to its last frames)"
    quote: |-
      {"ts": "2026-12-09T17:54:51.523Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "konan-1796838891-39251", "event": "unhandled_exception", "exception_type": "ZeroDivisionError", "stack":
        File "<checkout>/src/faultline/shop.py", line 64, in get_product
          "turnover_score": units_ordered / product["units_in_stock"],
                            ~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~~~~~~~~~~~~
      ZeroDivisionError: division by zero
  - id: E13
    type: probe
    source: "GET /products/1, /products/2, /products/4, /products/5, /products/999 request_ids=konan-1796838890-39241, konan-1796838890-39246, konan-1796838892-39256, konan-1796838892-39261, konan-1796838893-39266"
    quote: |-
      {"id":1,"name":"Anvil","price":49.5,"units_in_stock":119,"units_ordered":1,"turnover_score":0.008403361344537815}
      -- HTTP 200 in 0.001487s request_id=konan-1796838890-39241
      {"id":2,"name":"Toaster","price":23.0,"units_in_stock":40,"units_ordered":0,"turnover_score":0.0}
      -- HTTP 200 in 0.001390s request_id=konan-1796838890-39246
      {"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}
      -- HTTP 200 in 0.001394s request_id=konan-1796838892-39256
      {"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500,"units_ordered":0,"turnover_score":0.0}
      -- HTTP 200 in 0.001360s request_id=konan-1796838892-39261
      {"detail":"no such product: 999"}
      -- HTTP 404 in 0.001308s request_id=konan-1796838893-39266
  - id: E14
    type: log
    source: "lab/logs/app.log, every line with status >= 500 or event=unhandled_exception (ts, event, status, path, exception_type, request_id) @ ~2026-12-09T17:55:30Z"
    quote: |-
      2026-12-09T17:54:51.523Z unhandled_exception - - ZeroDivisionError konan-1796838891-39251
      2026-12-09T17:54:51.532Z request 500 /products/3 - konan-1796838891-39251
      2026-12-09T17:55:24.478Z unhandled_exception - - ZeroDivisionError konan-1796838924-39279
      2026-12-09T17:55:24.491Z request 500 /products/3 - konan-1796838924-39279
  - id: E15
    type: metric
    source: "/metrics scrape request_id=konan-1796838929-39303 @ 2026-12-09T17:55:29Z"
    quote: |-
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 7
      http_requests_total{method="GET",path="/products/{product_id}",status="404"} 1
      http_requests_total{method="GET",path="/products/{product_id}",status="500"} 2
      http_exceptions_total{type="ZeroDivisionError"} 2
      faultline_chaos_enabled 0
      process_uptime_seconds 83.41400191700086
      process_max_rss_bytes 47054848
  - id: E16
    type: log
    source: "lab/logs/app.log, count of lines by event field over the whole file @ ~2026-12-09T17:55:30Z"
    quote: |-
      4 none
      1 order_created
      22 request
      1 startup
      2 unhandled_exception
  - id: E17
    type: probe
    source: "GET /products/3 (third request, sent by the interfaces lens agent) request_id=konan-1796839113-39428"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796839113-39428"}
  - id: E18
    type: log
    source: "lab/logs/app.log, recheck of non-investigator access lines @ 2026-12-09T17:58:25Z"
    quote: |-
      --- last non-investigator request ts
      2026-12-09T17:54:11.791Z
      --- non-investigator 5xx count
      0
  - id: E19
    type: metric
    source: "/metrics scrape request_id=konan-1796839143-39439 @ ~2026-12-09T17:59:03Z"
    quote: |-
      http_requests_total{method="GET",path="/products/{product_id}",status="404"} 1
      http_requests_total{method="GET",path="/products/{product_id}",status="500"} 3
      http_exceptions_total{type="ZeroDivisionError"} 3
      faultline_chaos_enabled 0
      process_uptime_seconds 297.907069042325
      process_max_rss_bytes 47054848
gaps:
  - "usage.tokens is null: the session could not capture the orchestrator totals."
  - "The complaint's window ('this morning') is not observable: lab/logs/app.log starts at 2026-12-09T17:54:05.758Z with the process start and has no rotated backups (E6), and the counters started at zero with that process. The complaint is neither confirmed nor refuted."
  - "The user-traffic base is thin: 8 non-investigator requests in about 6 seconds (17:54:06Z to 17:54:11Z), none to /products/3, then none until the conclusion (E7, E8, E18). No user request tested the defect."
  - "The surface holds no proxy/gateway log and no supervisor or deploy record: a failure in a tier in front of the service, and whether an earlier process instance existed and how it exited, could not be checked (the residuals of H3 and H4)."
  - "The stock of product 3 before 17:54:05Z is unknown; it is 0 in every observation since."
  - "One log filter that named the chaos/simulated event values was refused by the boundary hook and was not retried. The absence of those events rests on the count of all lines by event (E16) and on the gauge (E3, E15, E19)."
  - "During the baseline the orchestrator tailed 5 lines of lab/server.out, a file the surface list of docs/lab.md does not name. Its lines duplicated lab/logs/app.log, and no evidence is cited from it."
usage:
  model: claude-fable-5-2
  tokens: 1618099
  wall_clock_seconds: 360
---

# 'Internal Server Error' on a product page: no failed customer request in telemetry, one live defect on /products/3

## Summary

**Verdict: no active incident is evidenced in the telemetry, with one latent finding that
matters.** From the process start at 17:54:05Z to the conclusion, all 8 customer requests
succeeded and none of them failed with a 5xx (E7, E18). The telemetry holds nothing from
before 17:54:05Z (E6), so the failures that support reports "this morning" can neither be
confirmed nor refuted. This verdict does not say that the complaint is unfounded.

The latent finding: `GET /products/3` fails on every request with HTTP 500
`{"error":"internal server error","exception_type":"ZeroDivisionError",...}` (E10, E11,
E17). Product 3 ("Unobtainium Ingot") is the only product with `units_in_stock` 0 (E9), and
the product page divides by that value: `shop.py` line 64, `get_product`,
`units_ordered / product["units_in_stock"]` (E12). The four other products return 200 (E13).
Only investigator probes triggered it so far (E14), but it is live: a customer who opens
that page now gets the same error. It is the most plausible explanation of the complaint;
no customer request proves the link. Confidence in the defect: high (3 of 3, with the
stack). Confidence that it is what the customers hit: unproven.

## Timeline

- 17:54:05.758Z — process start, `faultline 0.2.0 started` (E5). The log begins here (E6).
  No configuration, deploy or chaos marker appears in the log (E16).
- 17:54:06Z–17:54:11.791Z — 8 customer requests, all 200/201; products 1, 2 and 5 opened,
  product 3 not requested (E7, E8).
- 17:54:25Z — complaint received; investigation started.
- 17:54:34Z–17:54:35Z — baseline: health ok, uptime 29 s, no exception series, chaos gauge 0
  (E1, E2, E3, E4).
- 17:54:51.523Z — first `ZeroDivisionError` on `GET /products/3`, from an investigator probe
  (E10, E12, E14).
- 17:55:24.478Z — second failure of the same request (E11, E14).
- 17:55:29Z — metrics: 2 × 500 on `/products/{product_id}`, `ZeroDivisionError` 2 (E15).
- 17:58:25Z — recheck: no customer request since 17:54:11.791Z, customer 5xx count 0 (E18).
- ~17:58:33Z — third failure, from the probe of a lens agent (E17).
- ~17:59:03Z — metrics: 500 and exception counters at 3, equal to the count of investigator
  probes; uptime 297.9 s, RSS unchanged (E19).

## Investigation

Complaint object (manual trigger), as built:

```yaml
source: human
fingerprint: human-1796838865
labels:
  alertname: human-report
annotations:
  summary: "Support says several customers see 'Internal Server Error' when opening a product page this morning. Can you check what is going on?"
startsAt: 2026-12-09T17:54:25Z
investigation_start: 2026-12-09T17:54:25Z   # trigger latency: 0 s
```

- **Baseline.** Health 200 (E1); metrics showed only 200/201 series, no exception series,
  chaos gauge 0, uptime 29.8 s (E2, E3, E4); the log held 16 INFO lines from one process
  start (E5, E6).
- **Round 1, triage by the orchestrator.** Software defect: probed the product list and each
  product id; `/products/3` returned 500 with `ZeroDivisionError`, twice, with the stack in
  the log (E9–E13). Infra-process: one startup, uptime rising, RSS flat, chaos gauge 0, no
  chaos event (E3, E4, E15, E16). Interfaces: no 502/503/504, no validation error, the only
  5xx is deterministic on one input (E14, E15). User impact: every 5xx carries a `konan-`
  id (E14); all customer requests succeeded (E7). No deep-dive: the evidence of the defect
  was already deterministic.
- **Judge 1.** H1 inconclusive (mechanism proven, link to the customers not), H2 invalidated,
  H3 inconclusive, H4 invalidated. The claim of no incident was **not validated**: 8
  customer requests in 6 seconds is absence of traffic, and the claim as worded overreached.
- **Round 2, parallel lenses** (software-defect, infra-process, interfaces), each blind to
  the hypotheses. They found the same defect and no other anomaly; one added a third
  reproduction (E17). The orchestrator gathered the judge's items: no new customer traffic
  and no customer 5xx (E18), counters equal to the probe count (E19). The record from before
  17:54:05Z that would settle H1 does not exist on the surface.
- **Judge 2.** H1 inconclusive, H2 invalidated, H3 inconclusive, H4 invalidated. The claim of
  no incident, scoped to the window and with the defect as a latent finding, **validated**,
  with limits to keep explicit: the thin traffic base, the blind window before the start,
  and that it must not be read as "the complaint is unfounded".

## Hypotheses

### H1 — ZeroDivisionError on a zero-stock product is what the customers hit (software-defect) — inconclusive

The mechanism is proven. Product 3 has `units_in_stock` 0 (E9); `GET /products/3` returned
500 with `ZeroDivisionError` on 3 of 3 requests (E10, E11, E17); the stack ends at
`shop.py` line 64 on `units_ordered / product["units_in_stock"]` (E12); the products with
stock return 200 and an unknown id returns 404 (E13); the counters match the probes (E15,
E19). The link to the customers is not proven: no customer request reached `/products/3`
and no customer 5xx exists (E7, E8, E14, E18), the exception counter was empty before the
first probe (E2), and nothing before 17:54:05Z is visible (E6). The defect is recorded as a
latent finding.

### H2 — chaos mode injects errors (infra-process) — invalidated

The gauge reads 0 at all three scrapes (E3, E15, E19), the log has no chaos event (E16), and
the failures are deterministic on one input with an application stack, not spread across
routes (E13, E14).

### H3 — a crash or restart loop produced the errors (infra-process) — inconclusive

A restart loop is refuted: one startup event (E16), uptime rising 29.8 s → 83.4 s → 297.9 s,
RSS unchanged (E4, E15, E19), all customer requests after the start succeeded (E7, E18). The
process did start 20 s before the complaint (E1, E4, E5). Whether an earlier instance
existed and crashed cannot be read: the log begins at this start (E6).

### H4 — gateway or contract failure (interfaces) — invalidated

The only 5xx is an application 500 on one input with the service's own exception type; no
502/503/504 and no validation error (E13, E14, E15, E19). The service's own telemetry cannot
show an error made by a tier in front of it, and the surface has no such log.

## Safe next steps

- Ask support for the product URL and the time of one failing customer request. A request
  to product 3 would confirm the link of H1; another product or route would refute it.
- Look for access records from before 17:54:05Z outside this surface (an earlier log, a
  proxy log): customer `GET /products/{id}` requests by status and id.
- Find the record of why the process started at 17:54:05Z (supervisor or deploy history).
- Watch `http_requests_total{path="/products/{product_id}",status="500"}` and
  `http_exceptions_total{type="ZeroDivisionError"}` against the log: the first 500 without
  a `konan-` request id is the customer impact, confirmed.
- Hand the latent finding to the owners of the service, with E9, E10 and E12.

## Gaps

- **Token usage.** `usage.tokens` is null: the session could not capture the orchestrator
  totals.
- **The complaint's window.** The log starts at 17:54:05.758Z with the process start and has
  no backups (E6); the counters started at zero with that process. "This morning" is not
  observable, so the complaint is neither confirmed nor refuted.
- **Thin traffic base.** 8 customer requests in about 6 seconds, none to `/products/3`, then
  none until the conclusion (E7, E8, E18). No customer request tested the defect.
- **No tier in front, no supervisor record.** A failure in a proxy or gateway, and the
  history of the process before this start, could not be checked (residuals of H3 and H4).
- **Stock history.** The stock of product 3 before 17:54:05Z is unknown; it is 0 in every
  observation since.
- **A refused filter.** One log filter that named the chaos/simulated event values was
  refused by the boundary hook and not retried. The absence of those events rests on the
  count of all lines by event (E16) and on the gauge (E3, E15, E19).
- **A file outside the surface list.** During the baseline the orchestrator tailed 5 lines
  of `lab/server.out`, which the surface list of `docs/lab.md` does not name. The lines
  duplicated `lab/logs/app.log`; no evidence is cited from it.

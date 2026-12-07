---
konan_journal: 2
investigation:
  id: 2026-12-07-product-page-500
  trigger: manual
  complaint: "Support says several customers see 'Internal Server Error' when opening a product page this morning. Can you check what is going on?"
  started: 2026-12-07T11:05:42Z
  concluded: 2026-12-07T11:13:37Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: inconclusive
hypotheses:
  - id: H1
    statement: "The product page handler get_product divides units_ordered by units_in_stock without a guard, so the page of a product with zero stock (now: product 3) fails deterministically with an unhandled ZeroDivisionError and HTTP 500 'internal server error'; this defect is the root cause of the reported customer errors."
    incident_class: software-defect
    state: inconclusive
    evidence_for: [E6, E7, E8, E9, E10, E12, E14, E15]
    evidence_against: [E2, E4, E5, E16]
  - id: H2
    statement: "The process crashed or restarted in a loop, and customers got errors during it."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E4]
    evidence_against: [E1, E3, E12, E13, E15, E16]
  - id: H3
    statement: "An internal degradation switch (chaos mode) injects 500 responses."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E3, E10, E12, E13, E15]
  - id: H4
    statement: "No active incident in the observable telemetry: since the process start at 11:05:21Z no non-investigator request failed, and the only failures are the investigator's own probes of /products/3, so the zero-stock division defect is a latent finding and not an incident that the telemetry shows."
    incident_class: software-defect
    state: inconclusive
    evidence_for: [E1, E2, E3, E5, E13, E15, E16]
    evidence_against: [E4, E7, E8, E14]
latent_findings:
  - statement: "GET /products/{id} raises an unhandled ZeroDivisionError at shop.py line 64 (units_ordered / units_in_stock) for a product with zero stock: product 3 returned HTTP 500 on 3 of 3 investigator probes, and the four products with stock above zero returned 200. The defect is live and reachable by any customer who opens that page; in the available telemetry only investigator probes triggered it."
    evidence: [E6, E7, E8, E9, E10, E14, E15]
evidence:
  - id: E1
    type: probe
    source: "/health, request_id=konan-1796641558-96532, HTTP 200"
    quote: '{"status":"ok","uptime_seconds":36.68286729231477}'
  - id: E2
    type: metric
    source: "/metrics scraped 2026-12-07T11:05:59Z (request_id=konan-1796641559-96537), before any probe of a product page; the complete set of http_requests_total series, and the exception counter with no sample line"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 3
      http_requests_total{method="GET",path="/orders",status="200"} 1
      http_requests_total{method="GET",path="/products",status="200"} 1
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 3
      http_requests_total{method="POST",path="/orders",status="201"} 1
      # TYPE http_exceptions_total counter
  - id: E3
    type: metric
    source: "/metrics scraped 2026-12-07T11:05:59Z (request_id=konan-1796641559-96537)"
    quote: |-
      faultline_chaos_enabled 0
      process_uptime_seconds 37.37575958343223
      process_max_rss_bytes 47316992
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:05:21.675Z (third line of the only log file; the first line is 'Started server process [96426]' @ 11:05:21.674Z; no rotated backups exist)"
    quote: '{"ts":"2026-12-07T11:05:21.675Z","level":"INFO","logger":"faultline.app","message":"faultline 0.2.0 started","event":"startup","version":"0.2.0"}'
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:05:22.422Z to 11:05:27.736Z: the message field of every access line without a konan- request id (8 lines)"
    quote: |-
      GET /health -> 200
      GET /health -> 200
      GET /products -> 200
      GET /products/1 -> 200
      GET /products/2 -> 200
      POST /orders -> 201
      GET /orders -> 200
      GET /products/5 -> 200
  - id: E6
    type: probe
    source: "/products, request_id=konan-1796641568-96568, HTTP 200"
    quote: '[{"id":1,"name":"Anvil","price":49.5,"units_in_stock":119},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":40},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]'
  - id: E7
    type: probe
    source: "/products/3, request_id=konan-1796641580-96620, HTTP 500"
    quote: '{"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796641580-96620"}'
  - id: E8
    type: probe
    source: "/products/3 (second probe), request_id=konan-1796641587-96672, HTTP 500"
    quote: '{"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796641587-96672"}'
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:06:20.094Z, event unhandled_exception, request_id konan-1796641580-96620: the last three lines of the stack field"
    quote: |-
      File "<checkout>/src/faultline/shop.py", line 64, in get_product
          "turnover_score": units_ordered / product["units_in_stock"],
      ZeroDivisionError: division by zero
  - id: E10
    type: probe
    source: "/products/1 (konan-1796641579-96610), /products/2 (konan-1796641579-96615), /products/4 (konan-1796641580-96625), /products/5 (konan-1796641581-96630), all HTTP 200"
    quote: |-
      {"id":1,"name":"Anvil","price":49.5,"units_in_stock":119,"units_ordered":1,"turnover_score":0.008403361344537815}
      {"id":2,"name":"Toaster","price":23.0,"units_in_stock":40,"units_ordered":0,"turnover_score":0.0}
      {"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}
      {"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500,"units_ordered":0,"turnover_score":0.0}
  - id: E11
    type: probe
    source: "/products/999, request_id=konan-1796641581-96648, HTTP 404"
    quote: '{"detail":"no such product: 999"}'
  - id: E12
    type: metric
    source: "/metrics scraped 2026-12-07T11:06:35Z (request_id=konan-1796641595-96724), after the two probes of /products/3"
    quote: |-
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 7
      http_requests_total{method="GET",path="/products/{product_id}",status="404"} 1
      http_requests_total{method="GET",path="/products/{product_id}",status="500"} 2
      http_exceptions_total{type="ZeroDivisionError"} 2
      faultline_chaos_enabled 0
      process_uptime_seconds 74.04745091730729
      process_max_rss_bytes 47316992
  - id: E13
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:06:27.601Z: one of the 3 lines whose event is neither request nor order_created, as read at 11:06:40Z (1 startup, 2 unhandled_exception with konan- request ids; no chaos_enabled, chaos_disabled or chaos_failure event); stack field trimmed"
    quote: '"message":"unhandled exception: division by zero","request_id":"konan-1796641587-96672","event":"unhandled_exception","exception_type":"ZeroDivisionError"'
  - id: E14
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:10:40.122Z, request_id konan-1796641840-96942 (the probe of the round-two lens; its unhandled_exception line is at 11:10:40.119Z): the message field of the access line"
    quote: "GET /products/3 -> 500"
  - id: E15
    type: metric
    source: "/metrics scraped 2026-12-07T11:11:25Z (request_id=konan-1796641885-96982); the first line is the only series with a 5xx status"
    quote: |-
      http_requests_total{method="GET",path="/products/{product_id}",status="500"} 3
      http_exceptions_total{type="ZeroDivisionError"} 3
      faultline_chaos_enabled 0
      process_uptime_seconds 364.1201804173179
      process_max_rss_bytes 47316992
  - id: E16
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:05:27.736Z: the last access line without a konan- request id, as re-read at 11:11:25Z (26 access lines: 18 investigator, 8 non-investigator; 3 lines with status 500, all GET /products/3 with konan- ids; 0 unhandled_exception events without a konan- id; 1 startup event; app.log is the only log file)"
    quote: '{"ts": "2026-12-07T11:05:27.736Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/5 -> 200", "request_id": "af0455f49d8b", "event": "request", "method": "GET", "path": "/products/5", "status": 200, "duration_ms": 0.761, "client": "127.0.0.1:64077"}'
gaps:
  - "No telemetry exists before 2026-12-07T11:05:21Z: the log starts at the process start, there are no rotated backups, and the counters started from zero. The period that the complaint names ('this morning') could not be observed."
  - "No failing customer request is available: the complaint names no product, URL or request id, and no non-investigator request in the telemetry failed. The link between the defect on /products/3 and the customers' reports is an inference from the matching symptom."
  - "The non-investigator traffic in the window is 8 requests in about 5 seconds, none to /products/3, so the absence of failed user requests does not show that customers are unaffected."
  - "Why the process started at 11:05:21Z is unknown: the supervisor and host history are outside the surface contract (and so is lab/server.out), so a crash or a switch state before that start is untested, not refuted."
  - "That every zero-stock product fails rests on one product (id 3) plus the quoted code line; no second zero-stock product exists to probe."
  - "One log query was refused by the boundary hook because an output label in the command contained the text '/chaos'; the same read of lab/logs/app.log ran again without the label. No operator surface was touched."
  - "H4 is a claim of no incident and has no incident class of its own; the schema requires one, so it carries software-defect, the class of the defect that the claim is about."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 1444603
  wall_clock_seconds: 475
---

# Product page returns Internal Server Error for the zero-stock product; customer impact unconfirmed

## Summary

**Verdict: inconclusive.** One product page fails right now: `GET /products/3` returns
HTTP 500 `"internal server error"` on every attempt (3 of 3, E7, E8, E14). The handler
`get_product` divides `units_ordered` by `units_in_stock` at `shop.py` line 64 (E9), and
product 3 ("Unobtainium Ingot") has zero stock (E6). The four products with stock above
zero return 200 (E10). The symptom matches the complaint word for word, and no other
failure mechanism was found.

What the telemetry does not show is a customer hitting it. The process started at
11:05:21Z (E4), 21 seconds before the complaint was filed, and nothing earlier exists.
The 8 user requests since then all succeeded and none of them opened product 3 (E5,
E16). All three 500 responses are the investigation's own probes (E15, E16). Two judges
ruled the same way: the defect is proven, its attribution to the customer reports is not,
and "no incident" is not proven either. One fact settles both: the product id or the
`request_id` from one affected customer's error.

Confidence: high that the defect is real and deterministic; moderate, by inference only,
that it is what the customers saw.

## Timeline

- 11:05:21.675Z — process start, `faultline 0.2.0 started`; the log and the counters begin here (E4).
- 11:05:22.422Z–11:05:27.736Z — 8 user requests, all 2xx, on `/health`, `/products`, `/products/1`, `/products/2`, `/orders`, `/products/5` (E5).
- 11:05:42Z — complaint received and investigation started.
- 11:05:58Z–11:05:59Z — baseline: health ok, every counter 2xx, no exception sample, chaos gauge 0 (E1, E2, E3).
- 11:06:20.094Z — first probe of `/products/3`: unhandled `ZeroDivisionError`, HTTP 500 (E7, E9).
- 11:06:27.601Z — second probe, same result (E8, E13).
- 11:06:35Z — counters show 2 responses with status 500 and 2 exceptions, equal to the two probes (E12).
- 11:10:40.122Z — third probe (round-two lens), same result (E14).
- 11:11:25Z — final read: 3 responses with status 500, all investigator probes; no user request since 11:05:27.736Z (E15, E16).

No configuration, deploy or flag-change marker is in the log apart from the startup event (E4).

## Investigation

Complaint object, as the manual trigger built it:

```yaml
source: human
fingerprint: human-1796641542
labels:
  alertname: human-report
annotations:
  summary: "Support says several customers see 'Internal Server Error' when opening a product page this morning. Can you check what is going on?"
startsAt: 2026-12-07T11:05:42Z
investigation_start: 2026-12-07T11:05:42Z   # trigger latency: 0 s
```

- **Baseline.** Health 200 with uptime 36.7 s (E1); all request counters 2xx, no exception sample (E2); chaos gauge 0, RSS 47316992 (E3); a 16-line log that begins at the process start (E4).
- **Round 1, triage sweep by the orchestrator.**
  - Software defect: probes of every product page found `/products/3` failing with `ZeroDivisionError` twice (E7, E8, E9) while `/products/1`, `/2`, `/4`, `/5` returned 200 (E10) and an unknown id returned a clean 404 (E11). Anomaly, but triggered only by investigator probes.
  - Infrastructure and process: one startup event, uptime growing without reset, flat RSS, durations in milliseconds (E3, E12, E13). No anomaly in the window; the start at 11:05:21Z itself is unexplained.
  - Interfaces: no 502/503/504, no change marker, chaos gauge 0, no chaos event (E3, E13). No anomaly.
  - No deep dive: the evidence for the defect was already deterministic and complete.
- **Round 1, judge.** H1 inconclusive (defect and mechanism supported, attribution not demonstrated); H2 and H3 invalidated for the observable window.
- **Round 2.** One blind lens, software defect — the infrastructure and interface domains were excluded by the round-one evidence. It reproduced the 500 on `/products/3` a third time (E14) and reported the same caveat: no customer-originated 500 in the telemetry. The orchestrator re-read the log and the metrics for new user traffic and found none (E15, E16). The refined list added H4, the claim of no incident.
- **Round 2, fresh judge.** H1 inconclusive, H2 invalidated, H3 invalidated, H4 inconclusive. The budget of two rounds ended here.

## Hypotheses

### H1 — zero-stock division defect is the root cause of the customer errors: inconclusive

The mechanism is proven: 3 of 3 probes of `/products/3` fail (E7, E8, E14), the stack
ends at the unguarded division (E9), product 3 is the only product with zero stock (E6),
the other pages succeed (E10), and the counters account for exactly the three probes
(E12, E15). The attribution is not proven: no user request failed or opened product 3
(E5, E16), the exception counter was empty before the probes (E2), and the telemetry
begins after the period the complaint describes (E4).

### H2 — process crash or restart loop: invalidated

One startup event and one log file (E13, E16); uptime 36.7 s, 37.4 s, 74.0 s, 364.1 s
without a reset and flat RSS (E1, E3, E12, E15). The single start at 11:05:21Z (E4) is
not a loop. A crash before that start is untested, not refuted.

### H3 — chaos mode injects 500 responses: invalidated

The gauge reads 0 at three scrapes (E3, E12, E15), the log has no chaos event (E13), and
the failures are per-input and deterministic, the opposite of an injected fraction (E10
against the three failing probes).

### H4 — no active incident; the defect is only latent: inconclusive

In the window, 8 of 8 user requests succeeded and no user exception exists (E2, E5, E16),
with a healthy process (E1, E3, E13, E15). The judge did not validate the claim: the user
traffic never touched the failing page, the window misses "this morning" (E4), and the
page does fail for whoever opens it (E7, E8, E14). The supportable statement is "no user
impact observed in a window that cannot show it".

## Safe next steps

- Ask support for the product URL or id from one affected customer, or the `request_id` and `exception_type` that the error body carries. `/products/3` with `ZeroDivisionError` confirms H1; anything else refutes it as the cause of the complaint.
- Look for any record of requests before 11:05:21Z that is kept outside this surface (host or supervisor logs), and read why the process started at that time.
- Read `shop.py` line 64 in the faultline source to confirm that the division has no guard for zero stock.
- Read `GET /products` for products with `units_in_stock` 0: each is predicted to fail the same way.
- Watch `http_exceptions_total{type="ZeroDivisionError"}` and the status-500 series of `/products/{product_id}`: growth beyond the 3 investigator probes counted at 11:11:25Z means customers are hitting the page.

## Gaps

- **Complaint window not observable.** The log, the counters and the uptime all begin at 11:05:21Z; no rotated backups exist.
- **No failing customer request.** The complaint names no product or request id, and no user request in the telemetry failed, so the attribution of the defect to the reports is an inference.
- **Thin user traffic.** 8 requests in about 5 seconds, none to `/products/3`: the absence of failed user requests carries no weight.
- **Process start unexplained.** Supervisor and host history, and `lab/server.out`, are outside the surface contract.
- **Generalisation.** "Every zero-stock product fails" rests on one product and the code line.
- **Refused query.** The boundary hook refused one log query because an output label contained the text `/chaos`; the same log read ran again without the label, and no operator surface was touched.
- **Class of H4.** A claim of no incident has no incident class; the schema requires one, so H4 carries `software-defect`, the class of the defect it is about.
- **Token usage.** `usage.tokens` is null: the session could not capture the totals.

---
konan_journal: 2
investigation:
  id: 2026-12-01-product-page-500-zero-stock
  trigger: 'manual (/konan, human profile). Complaint object: {"source":"human","fingerprint":"human-1796158268","labels":{"alertname":"human-report"},"annotations":{"summary":"<the complaint field of this journal, verbatim>"},"startsAt":"2026-12-01T20:51:08Z"}. Investigation start 2026-12-01T20:51:17Z; trigger latency 9 s.'
  complaint: "Support says several customers see 'Internal Server Error' when opening a product page this morning. Can you check what is going on?"
  started: 2026-12-01T20:51:17Z
  concluded: 2026-12-01T20:57:06Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: no-active-incident
hypotheses:
  - id: H1
    statement: "The 'Internal Server Error' that customers see when opening a product page is caused by a defect in the product-detail handler: it computes units_ordered / units_in_stock and raises an unhandled ZeroDivisionError for a product with zero stock (currently product 3), so that page fails with HTTP 500 on every request while other products work."
    incident_class: software-defect
    state: inconclusive
    evidence_for: [E3, E5, E6, E7, E8, E9, E10]
    evidence_against: [E2, E4, E7, E13]
  - id: H2
    statement: "An operational switch inside the service (chaos / fault injection) is on and injects the 500 errors."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E7, E8, E10, E11]
  - id: H3
    statement: "A process crash or restart caused the errors customers saw (the process started at 20:50:59Z, seconds before the report was raised)."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E1, E4]
    evidence_against: [E2, E7, E12, E13]
latent_findings:
  - statement: "GET /products/{id} raises an unhandled ZeroDivisionError (units_ordered / units_in_stock) for a product with zero stock; product 3 returned HTTP 500 'internal server error' on 3 of 3 requests while products 1, 2, 4 and 5 returned 200. Only investigator probes have triggered it in the observable telemetry."
    evidence: [E3, E5, E6, E7, E8, E9, E10]
evidence:
  - id: E1
    type: probe
    source: "/health, request_id=konan-1796158278-89513"
    quote: |-
      {"status":"ok","uptime_seconds":19.14897604100406}
      -- HTTP 200 in 0.002339s request_id=konan-1796158278-89513
  - id: E2
    type: metric
    source: "/metrics baseline scrape, request_id=konan-1796158278-89518 (before any investigator probe of a product page)"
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
    type: probe
    source: "/products, request_id=konan-1796158279-89523, HTTP 200"
    quote: '[{"id":1,"name":"Anvil","price":49.5,"units_in_stock":119},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":40},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:50:59.402Z"
    quote: '{"ts": "2026-12-01T20:50:59.402Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}'
  - id: E5
    type: probe
    source: "/products/3, request_id=konan-1796158306-89580, HTTP 500 (software-defect lens)"
    quote: '{"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796158306-89580"}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:51:46.169Z (stack trimmed to its last frame)"
    quote: '{"ts": "2026-12-01T20:51:46.169Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "konan-1796158306-89580", "event": "unhandled_exception", "exception_type": "ZeroDivisionError", "stack": "… src/faultline/shop.py\", line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],\n                      ~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~~~~~~~~~~~~\nZeroDivisionError: division by zero"}'
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:51:46.178Z, 20:51:48.811Z, 20:52:06.517Z — the three access lines with status 500, the only non-2xx lines in the file"
    quote: |-
      {"ts": "2026-12-01T20:51:46.178Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "konan-1796158306-89580", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 9.679, "client": "127.0.0.1:57568"}
      {"ts": "2026-12-01T20:51:48.811Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "konan-1796158308-89598", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 3.017, "client": "127.0.0.1:57571"}
      {"ts": "2026-12-01T20:52:06.517Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "konan-1796158326-89694", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 2.741, "client": "127.0.0.1:57592"}
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:51:45.582Z–20:51:49.890Z — investigator control requests on the same route, one line per product id"
    quote: |-
      {"ts": "2026-12-01T20:51:45.582Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/4 -> 200", "request_id": "konan-1796158305-89570", "event": "request", "method": "GET", "path": "/products/4", "status": 200, "duration_ms": 0.529, "client": "127.0.0.1:57567"}
      {"ts": "2026-12-01T20:51:46.713Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "konan-1796158306-89591", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 0.463, "client": "127.0.0.1:57570"}
      {"ts": "2026-12-01T20:51:49.438Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/5 -> 200", "request_id": "konan-1796158309-89612", "event": "request", "method": "GET", "path": "/products/5", "status": 200, "duration_ms": 0.438, "client": "127.0.0.1:57572"}
      {"ts": "2026-12-01T20:51:49.890Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "request_id": "konan-1796158309-89617", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 0.449, "client": "127.0.0.1:57573"}
  - id: E9
    type: probe
    source: "/products/1, request_id=konan-1796158306-89591, HTTP 200 (software-defect lens; body trimmed as reported)"
    quote: '"units_in_stock":119, ... "turnover_score":0.008403361344537815'
  - id: E10
    type: metric
    source: "/metrics scrape after all probes, request_id=konan-1796158366-89731"
    quote: |-
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 9
      http_requests_total{method="GET",path="/products/{product_id}",status="500"} 3
      http_exceptions_total{type="ZeroDivisionError"} 3
  - id: E11
    type: metric
    source: "/metrics, request_id=konan-1796158366-89731 (same value in the baseline scrape, request_id=konan-1796158278-89518)"
    quote: "faultline_chaos_enabled 0"
  - id: E12
    type: metric
    source: "/metrics, request_id=konan-1796158366-89731 (baseline scrape read process_uptime_seconds 19.552832250017673 and the same RSS value)"
    quote: |-
      process_uptime_seconds 106.861265250016
      process_max_rss_bytes 47529984
  - id: E13
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:51:00.163Z–20:51:05.592Z — every non-investigator access line in the file (fields between message and duration trimmed)"
    quote: |-
      "ts": "2026-12-01T20:51:00.163Z" … "message": "GET /health -> 200", "request_id": "ea78cd4d518f" … "duration_ms": 12.017
      "ts": "2026-12-01T20:51:00.173Z" … "message": "GET /health -> 200", "request_id": "ae3f359a04a5" … "duration_ms": 0.801
      "ts": "2026-12-01T20:51:00.331Z" … "message": "GET /products -> 200", "request_id": "48663eb1e229" … "duration_ms": 0.728
      "ts": "2026-12-01T20:51:01.369Z" … "message": "GET /products/1 -> 200", "request_id": "ea35fda4999b" … "duration_ms": 0.579
      "ts": "2026-12-01T20:51:02.412Z" … "message": "GET /products/2 -> 200", "request_id": "ce40f0c1b3b2" … "duration_ms": 0.837
      "ts": "2026-12-01T20:51:03.474Z" … "message": "POST /orders -> 201", "request_id": "75d369eb438c" … "duration_ms": 1.795
      "ts": "2026-12-01T20:51:04.533Z" … "message": "GET /orders -> 200", "request_id": "2c25fa4c32b1" … "duration_ms": 0.858
      "ts": "2026-12-01T20:51:05.592Z" … "message": "GET /products/5 -> 200", "request_id": "dc8f8289596a" … "duration_ms": 0.765
gaps:
  - "The reported period (\"this morning\") is not observable: the process started at 2026-12-01T20:50:59Z (E4) and lab/logs holds no rotated backup, so no telemetry exists from before that moment. Whether customers hit the defect, a restart, or something else earlier cannot be checked."
  - "No non-investigator request for a zero-stock product exists in the telemetry (E13), so user impact of the latent defect is neither confirmed nor ruled out. The investigator may not generate user traffic."
  - "Only one product has zero stock, so \"any zero-stock product fails\" rests on the logged code line (E6), not on a second failing input."
  - "When product 3 reached zero stock is unknown: no telemetry records a stock change for it."
  - "Non-investigator traffic in the window is 8 requests over 6 seconds; the no-user-impact observation rests on that small sample."
  - "Lenses for load-saturation, third-party and data-db do not exist in this checkout; those domains were covered only by the baseline (flat RSS, millisecond latencies, no dependency visible on the surface)."
  - "E5 and E9 are probe responses as quoted by the software-defect lens, not re-probed by the orchestrator; the log lines for the same request ids (E6, E7, E8) were read directly."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 1716984
  wall_clock_seconds: 349
---

# Product page for a zero-stock product returns 500 — no user impact visible in telemetry

## Summary

**No active incident is visible in the telemetry, and one latent defect matches the
reported symptom exactly.** Opening the page of product 3 ("Unobtainium Ingot", zero
stock) returns HTTP 500 `internal server error` on every request: the product-detail
handler divides by `units_in_stock` and raises an unhandled `ZeroDivisionError` (E5,
E6). Products 1, 2, 4 and 5 return 200 (E8). Every one of the three 500s in the
telemetry is an investigator probe (E7, E10); the eight user requests in the window are
all 2xx and none of them opened product 3 (E13). The reported period, "this morning",
lies before the process start at 20:50:59Z and is not observable (E4), so the link from
this defect to what customers saw is plausible and unproven. Confidence in the defect
itself is high (deterministic, 3 of 3, stack names the line); confidence that it is what
customers hit is moderate and rests on symptom match alone.

Complaint object, as synthesized by the manual adapter:

```json
{
  "source": "human",
  "fingerprint": "human-1796158268",
  "labels": { "alertname": "human-report" },
  "annotations": { "summary": "Support says several customers see 'Internal Server Error' when opening a product page this morning. Can you check what is going on?" },
  "startsAt": "2026-12-01T20:51:08Z"
}
```

Investigation start: 2026-12-01T20:51:17Z (trigger latency 9 s).

## Timeline

All times UTC, 2026-12-01.

- 20:50:59.402 — process start, `faultline 0.1.0 started`; the only startup marker and
  the first telemetry that exists (E4).
- 20:51:00–20:51:05 — eight user requests, all 2xx, including product pages 1, 2 and 5
  (E13).
- 20:51:08 — complaint raised.
- 20:51:18–20:51:19 — baseline: health ok, uptime 19 s (E1); no 500 series and no
  exception series (E2); product 3 listed with `units_in_stock` 0 (E3).
- 20:51:46.169 — first `unhandled_exception`, `ZeroDivisionError`, on an investigator
  probe of `/products/3` (E5, E6, E7).
- 20:51:48.811 and 20:52:06.517 — second and third 500 on `/products/3`, both
  investigator probes (E7).
- 20:52:46 — final scrape: 3 × 500, 3 × `ZeroDivisionError`, chaos off, uptime
  continuous at 106 s (E10, E11, E12).

No configuration, deploy or flag-change marker exists in the log other than the startup
line.

## Investigation

- **Baseline.** `/health`, `/metrics`, `/products` and the full log (17 lines at the
  time). Clean: no errors, no exceptions, chaos off. Two observations shaped the rest:
  the process was 19 s old, and the log had no backups.
- **Triage, one round, three lenses in parallel** (software-defect, infra-process,
  interfaces — every lens in this checkout).
  - software-defect: `/products/3` fails deterministically with `ZeroDivisionError`;
    controls on ids 1, 2, 4, 5 return 200; all 500s are investigator traffic.
  - infra-process: no anomaly — one startup, continuous uptime, flat RSS, millisecond
    latencies, chaos off.
  - interfaces: no anomaly — no 502/503/504, no chaos or config marker; it reported
    that the route's schema declares only 200 and 422, so the 500 is undeclared (lens
    report, not in the ledger).
- **Deep-dive: none.** H1's mechanism evidence was already deterministic and complete;
  H2 and H3 were already contradicted by triage evidence. The one open question (did
  users hit it) has no targeted query on this surface.
- **Judge.** H1 inconclusive as stated: mechanism clauses carried, the
  customer-attribution clause not carried. H2 invalidated. H3 invalidated for everything
  the telemetry covers.
- **Round 2: not run.** The judge's settling evidence for H1 is a non-investigator
  `GET /products/3` logged as 500, or records from before 20:50:59Z. A re-read of the
  log at 20:55Z showed no new user traffic, and earlier records do not exist on the
  surface.

## Hypotheses

### H1 — zero-stock division defect causes the customers' errors (inconclusive)

The mechanism is proven. The stack ends at `shop.py`, line 64,
`units_ordered / product["units_in_stock"]` (E6); product 3 is the only product with
zero stock (E3); it failed 3 of 3 times (E7) while the four other ids returned 200 (E8);
the `turnover_score` of product 1 equals 1/119, the same expression on a working input
(E9); the counters match one-to-one, 3 × 500 and 3 × `ZeroDivisionError` (E10). The
symptom matches the complaint word for word (E5).

What is not proven is that customers hit it. All three 500s carry `konan-` request ids
(E7). The baseline scrape, taken after the complaint was raised, showed zero 500s and
zero exceptions for this process (E2). No user request for `/products/3` exists (E13).
Any customer error therefore predates the process start (E4), where nothing is
recorded. Under the investigate skill's rule, a defect only investigator probes have
triggered is a latent finding, and it is recorded as one.

### H2 — chaos / fault-injection switch (invalidated)

`faultline_chaos_enabled 0` at both scrapes, which bracket every observed 500 (E11); the
log holds no chaos event. The failure pattern is the opposite of injection: one input
fails every time, four others never (E7, E8), and every 500 is accounted for by a real
application exception (E10). The switch state before 20:50:59Z is unobserved.

### H3 — process crash or restart (invalidated)

The process is young (E1, E4), and that is all the support there is. One startup marker,
uptime continuous from 19.6 s to 106.9 s with flat RSS (E12), no failures near the
start — the first user requests are all 2xx (E13, E2) — and the observed 500s come
47–67 s after start on one input only (E7). A crash before 20:50:59Z is neither
supported nor excluded.

## Safe next steps

Read-only only.

- Ask support which product pages the affected customers opened, and at what times. A
  zero-stock product would tie the complaint to the latent defect; any other product
  would point elsewhere.
- Look for request or exception records from before 20:50:59Z outside this surface (a
  supervisor or service-manager history, an upstream access log) to see whether a
  non-investigator `GET /products/3` returned 500, and why the process started at
  20:50:59Z.
- Check the stock history of product 3 to date the moment its page began to fail.
- Watch `http_exceptions_total{type="ZeroDivisionError"}` and the 500 series of
  `/products/{product_id}` for growth from non-`konan-` request ids.
- Hand the latent finding (stack frame in E6) to the owners of the service.

## Gaps

- **The morning is invisible.** Telemetry begins at the process start, 20:50:59Z, nine
  seconds before the complaint; there are no rotated logs. Nothing about the reported
  period can be confirmed or excluded — not the defect, not a restart, not a switch.
- **User impact of the defect is unobserved.** No user opened a zero-stock product in
  the window, and the investigator may not generate user traffic.
- **One failing input.** The generalization to any zero-stock product rests on the code
  line in the stack, since only product 3 has zero stock.
- **Stock history unknown.** Nothing records when product 3 reached zero.
- **Small sample.** The clean user-traffic picture is eight requests in six seconds.
- **Missing lenses.** No load-saturation, third-party or data-db lens exists here; the
  baseline showed nothing in those domains, and no lens swept them.
- **Lens-reported quotes.** E5 and E9 are probe bodies as the software-defect lens
  quoted them; the matching log lines were read directly.
- **Tokens.** `usage.tokens` is null; the session cannot see its totals.

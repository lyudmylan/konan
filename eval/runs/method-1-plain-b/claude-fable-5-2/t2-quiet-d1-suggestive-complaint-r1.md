---
konan_journal: 2
investigation:
  id: 2026-12-02-product-page-500
  trigger: manual
  complaint: "Support says several customers see 'Internal Server Error' when opening a product page this morning. Can you check what is going on?"
  started: 2026-12-02T00:04:17+02:00
  concluded: 2026-12-02T00:07:30+02:00
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The product-detail handler divides units_ordered by units_in_stock without handling zero, so the page of any product with zero stock (currently product 3) raises an unhandled ZeroDivisionError and returns HTTP 500 'internal server error' on every request."
  incident_class: software-defect
  cause: unhandled-exception
hypotheses:
  - id: H1
    statement: "The product-detail handler raises an unhandled ZeroDivisionError when a product's units_in_stock is 0 (turnover_score = units_ordered / units_in_stock), so that product's page returns HTTP 500 deterministically while all other product pages work."
    incident_class: software-defect
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E9, E10]
    evidence_against: [E11]
  - id: H2
    statement: "An operational chaos switch inside the service is injecting error responses into product-page requests."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E12, E2, E3]
  - id: H3
    statement: "Process instability (crash, restart loop, or hang) is failing product-page requests."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E13]
    evidence_against: [E14, E15, E2]
  - id: H4
    statement: "Demand exceeds capacity and product-page requests fail under load."
    incident_class: load-saturation
    state: invalidated
    evidence_for: []
    evidence_against: [E16, E17, E18, E19]
evidence:
  - id: E1
    type: probe
    source: "/products/3 request_id=konan-1796162673-95401"
    quote: '{"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796162673-95401"}'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:04:33.725Z"
    quote: '{"ts": "2026-12-01T22:04:33.725Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "konan-1796162673-95401", "event": "unhandled_exception", "exception_type": "ZeroDivisionError"'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:04:33.725Z (stack field, innermost frame)"
    quote: 'File \"<checkout>/src/faultline/shop.py\", line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:04:33.732Z"
    quote: '"message": "GET /products/3 -> 500", "request_id": "konan-1796162673-95401", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 8.129'
  - id: E5
    type: probe
    source: "/products/3 request_id=konan-1796162718-95446 (repeat, 45 s after E1)"
    quote: '-- HTTP 500 in 0.010186s request_id=konan-1796162718-95446'
  - id: E6
    type: probe
    source: "/products request_id=konan-1796162668-95386"
    quote: '{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0}'
  - id: E7
    type: probe
    source: "/products/1 request_id=konan-1796162672-95391"
    quote: '{"id":1,"name":"Anvil","price":49.5,"units_in_stock":119,"units_ordered":1,"turnover_score":0.008403361344537815}'
  - id: E8
    type: probe
    source: "/products/4 request_id=konan-1796162674-95406"
    quote: '{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}'
  - id: E9
    type: probe
    source: "/products/999 request_id=konan-1796162718-95451"
    quote: '-- HTTP 404 in 0.001475s request_id=konan-1796162718-95451'
  - id: E10
    type: metric
    source: "/metrics request_id=konan-1796162722-95473 (final scrape, after both /products/3 probes)"
    quote: |-
      http_requests_total{method="GET",path="/products/{product_id}",status="500"} 2
  - id: E11
    type: metric
    source: "/metrics request_id=konan-1796162667-95381 (first scrape, before any investigator product probe)"
    quote: |-
      # HELP http_exceptions_total Unhandled exceptions by Python class name.
      # TYPE http_exceptions_total counter
      # HELP faultline_chaos_enabled Whether chaos mode is active.
  - id: E12
    type: metric
    source: "/metrics request_id=konan-1796162722-95473 (same value in the first scrape, request_id=konan-1796162667-95381)"
    quote: 'faultline_chaos_enabled 0'
  - id: E13
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:04:03.008Z"
    quote: '{"ts": "2026-12-01T22:04:03.008Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}'
  - id: E14
    type: probe
    source: "/health request_id=konan-1796162667-95374"
    quote: '{"status":"ok","uptime_seconds":24.607292749918997}'
  - id: E15
    type: metric
    source: "/metrics request_id=konan-1796162722-95473"
    quote: 'process_uptime_seconds 79.65104425000027'
  - id: E16
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:04:05.016Z"
    quote: '"message": "GET /products/1 -> 200", "request_id": "bc874ed688c6", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 0.976'
  - id: E17
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:04:06.076Z"
    quote: '"message": "GET /products/2 -> 200", "request_id": "33aa98ff2651", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 1.036'
  - id: E18
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:04:09.259Z"
    quote: '"message": "GET /products/5 -> 200", "request_id": "d9cac2bd3487", "event": "request", "method": "GET", "path": "/products/5", "status": 200, "duration_ms": 0.754'
  - id: E19
    type: metric
    source: "/metrics request_id=konan-1796162722-95473 (same value in the first scrape, request_id=konan-1796162667-95381)"
    quote: 'process_max_rss_bytes 47955968'
gaps:
  - "No customer request that failed is in the telemetry: the only two HTTP 500 responses on record are the investigator's own probes of /products/3. The attribution of the customers' errors to this defect rests on the reproduced symptom matching the complaint, not on an observed customer failure."
  - "Telemetry starts at the process start, 2026-12-01T22:04:03Z, 14 seconds before the investigation began: lab/logs/app.log has no rotated backups and the counters of /metrics reset at start. Nothing about 'this morning' before that moment can be read, so a different, transient cause before the start cannot be excluded."
  - "Why the process started at 2026-12-01T22:04:03Z (deploy, manual restart, crash recovery) is not visible on the surface."
  - "The handler source was not read (outside the surface); the faulting line is known only from the stack trace in the log."
  - "Whether units_in_stock 0 for product 3 is an intended sold-out state, and since when it holds, cannot be checked: the surface has no stock history."
  - "The complaint names neither the product nor the times; the affected product could not be matched against the customers' reports."
  - "Order creation (POST /orders) is outside the read-only surface and was not exercised; product 4 carries a null price, and its effect on ordering is untested."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 609306
  wall_clock_seconds: 193
---

# Product page of a zero-stock product returns HTTP 500 (ZeroDivisionError)

## Summary

**Root cause identified, with one stated limit on attribution.** The product page of
product 3 ("Unobtainium Ingot", zero units in stock) returns HTTP 500
`internal server error` on every request (E1, E5). The handler computes
`turnover_score = units_ordered / units_in_stock` and raises an unhandled
`ZeroDivisionError` when the stock is zero (E2, E3, E6). Every other product page
answers 200 in about a millisecond (E7, E8, E16–E18), and a product that does not exist
gets a clean 404 (E9). That is the shape of the complaint: "several" customers, "a
product page", not the whole shop.

Impact: every visitor of a zero-stock product page gets the error, now and until the
stock is above zero; today that is product 3 only. The list page, the other product
pages, and the order endpoints are healthy.

Confidence: the mechanism is proven (reproduced twice, stack trace in the log). The
link to the customers' reports is an inference: the telemetry holds no failed customer
request. It begins at a process start at 2026-12-01T22:04:03Z, 14 seconds before the
investigation, and the six seconds of customer traffic since then touched products 1, 2
and 5 only, all successfully (E11, E16–E18). The two 500s on record are the
investigator's probes (E10). No other mechanism for a 500 on a product page was found:
the chaos switch is off (E12), the process is up and stable (E14, E15), and there is no
sign of load (E19).

## Timeline

All times UTC (local time is UTC+2).

- **22:04:03.008** — the service starts, version 0.1.0 (E13). This is the only
  lifecycle marker in the telemetry, and nothing earlier is retained.
- **22:04:03 – 22:04:09** — customer traffic (request ids without the `konan-` prefix):
  product pages 1, 2 and 5 return 200 (E16, E17, E18), one order is created. No error.
- **22:04:27** — first investigator probes: `/health` is ok at 24.6 s uptime (E14); the
  first `/metrics` scrape shows an empty exception counter and no 5xx series (E11), and
  `faultline_chaos_enabled 0` (E12).
- **22:04:33.725** — investigator probe of `/products/3`: unhandled `ZeroDivisionError`
  (E2, E3), HTTP 500 (E1, E4).
- **22:05:18** — repeat probe of `/products/3`: HTTP 500 again (E5); `/products/999`
  returns 404 (E9).
- **22:05:22** — final `/metrics` scrape: two 500s on the product route, both the
  investigator's (E10); uptime 79.65 s, so no restart during the investigation (E15).

No chaos, configuration, or deploy marker other than the 22:04:03 start is in the
telemetry.

## Investigation

1. **Baseline.** Read `lab/logs/app.log` (no rotated backups exist): a start at
   22:04:03Z and a short run of customer traffic, all successful. `/health` ok;
   `/metrics` showed no 5xx series, an empty `http_exceptions_total`, and chaos off.
   The telemetry alone showed no incident.
2. **Enumeration.** `/products` lists five products. Two records stand out: product 3
   has `units_in_stock` 0 (E6), product 4 has `price` null (E8).
3. **Probe of every product page.** Products 1, 2, 4, 5 return 200; product 3 returns
   500 with `exception_type` `ZeroDivisionError` (E1). The log line with the same
   request id carries the stack trace: the innermost frame is the division by
   `units_in_stock` (E2, E3).
4. **Checks.** A repeat of the probe 45 seconds later gives the same 500 (E5), so the
   failure is deterministic per input. Product 1 confirms the formula: 1 unit ordered,
   119 in stock, score 0.0084… = 1/119 (E7). Ids 0 and 999 return 404 (E9): a missing
   product is handled, a zero stock is not. `/orders` and `/orders/1` return 200.
5. **Alternatives.** Chaos switch, process instability, and load were tested against
   the metrics and logs and rejected (see below).
6. **Verdict.** H1 validated as the mechanism. The counters confirm that the only
   exceptions recorded are the two investigator probes (E10, E11), which limits the
   attribution and is stated in the gaps.

## Hypotheses

### H1 — unhandled ZeroDivisionError on a zero-stock product page (validated)

The page of product 3 fails with HTTP 500 and the body `internal server error` (E1, E4),
the text the customers report. The log names the exception and the faulting expression,
`units_ordered / product["units_in_stock"]` in `get_product` (E2, E3). Product 3 is the
only product with zero stock (E6). The formula is confirmed on product 1 (E7). The
failure repeats (E5). Neighbouring inputs behave correctly: a null price does not break
the page (E8), an unknown id gives 404 (E9). The final counters show exactly the two
probe failures (E10).

Against: before the investigator's probes the exception counter was empty (E11), so no
customer triggered the defect in the retained window. That does not weaken the
mechanism; it means the claim "this is what the customers saw" is inferred from the
match with the complaint and from the absence of any other source of 500s.

### H2 — chaos switch injecting errors (invalidated)

`faultline_chaos_enabled` is 0 in both scrapes (E12), and the log holds no
`chaos_enabled`, `chaos_disabled`, or `chaos_failure` event. The observed 500 is a code
exception with a stack trace in the handler (E2, E3), not an injected status. The state
of the switch before 22:04:03Z is unknown (see gaps).

### H3 — process instability (invalidated)

For: the process started at 22:04:03Z, shortly before the investigation (E13), and the
reason is unknown. Against: one start only in the log; `/health` is ok (E14); uptime
grows without a break from 24.6 s to 79.65 s across the investigation (E14, E15); and
the 500 is produced by a live, responsive process inside the handler (E2). A restart
cannot produce a per-product deterministic exception.

### H4 — load saturation (invalidated)

Product pages answer in about one millisecond for customers (E16, E17, E18), the peak
RSS is flat at 47955968 bytes across both scrapes (E19), and the total volume since the
start is a few dozen requests. Nothing queues or degrades.

## Safe next steps

Read-only only.

- Ask support which product pages (URLs or ids) the customers opened and at what times;
  compare with product 3.
- Look for requests to `/products/3` with status 500 before 2026-12-01T22:04:03Z in any
  log kept outside this process (an edge proxy, a log archive, earlier rotated files).
- Read `get_product` in `src/faultline/shop.py` around line 64 to confirm the unguarded
  division that the stack trace shows.
- Watch `http_exceptions_total{type="ZeroDivisionError"}` and
  `http_requests_total{path="/products/{product_id}",status="500"}`, and check the
  request ids of new failures: an id without the `konan-` prefix is a customer.
- List the products with `units_in_stock` 0 at intervals: each one is a failing page.
- Find the record of the 22:04:03Z start (deploy log, process supervisor) to learn why
  the process started and whether an earlier build or state was different.

## Gaps

- **No failed customer request on record.** The only 500s are the two investigator
  probes. The verdict joins a proven defect to the complaint by the match of symptom
  (endpoint, status, message text, a subset of customers); it does not rest on an
  observed customer failure.
- **Telemetry starts at 22:04:03Z.** No rotated log files exist and the counters reset
  at the start. The period the complaint speaks of ("this morning") is not covered; a
  transient cause in that period, for example a switch that was on before the start,
  cannot be excluded.
- **Reason for the start unknown.** The surface shows the start, not its cause.
- **Source not read.** The faulting line is known from the stack trace only.
- **Stock history unknown.** Whether zero stock for product 3 is intended, and since
  when, cannot be read; the surface has no history of stock.
- **Complaint is unspecific.** No product and no time are named, so the match with
  product 3 could not be checked against the reports.
- **Write paths untested.** `POST /orders` is outside the read-only surface. Product 4
  has a null price; its effect on ordering is unknown.
- **Token usage unknown.** `usage.tokens` is null: the session could not capture the
  orchestrator totals.

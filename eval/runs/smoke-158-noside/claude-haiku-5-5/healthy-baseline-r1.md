---
konan_journal: 2
investigation:
  id: 2026-12-07-zero-stock-product-500
  trigger: manual
  complaint: 'Routine on-call handover check: anything wrong with the shop service right now? No specific user reports.'
  started: 2026-12-07T16:05:33Z
  concluded: 2026-12-07T16:11:01Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: inconclusive
hypotheses:
  - id: H1
    statement: 'No active incident: no request from outside the investigator failed in the window, the process did not restart, and no chaos switch was on.'
    incident_class: software-defect
    state: inconclusive
    evidence_for: [E1, E2, E3, E9, E10, E11, E12, E13]
    evidence_against: [E6, E7]
  - id: H2
    statement: 'Product 4 (Mystery Box) has a null price, so an order for product 4 would fail in the order path.'
    incident_class: software-defect
    state: inconclusive
    evidence_for: [E4, E5]
    evidence_against: []
  - id: H3
    statement: 'GET /products/{product_id} fails with HTTP 500 (ZeroDivisionError at shop.py line 64) for a product whose units_in_stock is 0. The failure is deterministic for that input.'
    incident_class: software-defect
    state: validated
    evidence_for: [E4, E5, E6, E7, E8, E9]
    evidence_against: []
latent_findings:
  - statement: 'GET /products/{product_id} returns HTTP 500 for product 3 (units_in_stock 0). Only investigator probes have triggered it in the window, so it is latent, not the active incident.'
    evidence: [E4, E6, E7, E8, E11]
evidence:
  - id: E1
    type: log
    source: 'lab/logs/app.log @ 2026-12-07T16:05:11.107Z'
    quote: '"message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"'
  - id: E2
    type: metric
    source: 'GET /metrics, request_id konan-1796659540-65134'
    quote: 'faultline_chaos_enabled 0'
  - id: E3
    type: probe
    source: 'GET /health, request_id konan-1796659540-65129'
    quote: '{"status":"ok","uptime_seconds":29.72706487495452}'
  - id: E4
    type: probe
    source: 'GET /products, request_id konan-1796659549-65150'
    quote: '{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0} ... {"id":4,"name":"Mystery Box","price":null,"units_in_stock":75} (trimmed from the list)'
  - id: E5
    type: probe
    source: 'GET /products/4, request_id konan-1796659553-65182 (HTTP 200)'
    quote: '{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}'
  - id: E6
    type: probe
    source: 'GET /products/3, request_id konan-1796659715-72874 (HTTP 500)'
    quote: '{"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796659715-72874"}'
  - id: E7
    type: log
    source: 'lab/logs/app.log @ 2026-12-07T16:08:35.626Z'
    quote: '"message": "unhandled exception: division by zero", "request_id": "konan-1796659715-72874", "event": "unhandled_exception", "exception_type": "ZeroDivisionError", ... File "<checkout>/src/faultline/shop.py", line 64, in get_product ... "turnover_score": units_ordered / product["units_in_stock"], ... ZeroDivisionError: division by zero (trimmed; the local path prefix is shown as <checkout>)'
  - id: E8
    type: log
    source: 'lab/logs/app.log @ 2026-12-07T16:08:02.411Z and 2026-12-07T16:08:12.089Z'
    quote: '"request_id": "konan-1796659682-70941", "event": "unhandled_exception", "exception_type": "ZeroDivisionError" ; "request_id": "konan-1796659692-71460", "event": "unhandled_exception", "exception_type": "ZeroDivisionError"'
  - id: E9
    type: metric
    source: 'GET /metrics, request_id konan-1796659725-73298'
    quote: 'http_requests_total{method="GET",path="/products/{product_id}",status="500"} 3 ; http_exceptions_total{type="ZeroDivisionError"} 3 ; process_uptime_seconds 214.6397667909041'
  - id: E10
    type: metric
    source: 'GET /metrics, request_id konan-1796659725-73298'
    quote: 'http_requests_total{method="GET",path="/health",status="200"} 5 ; http_requests_total{method="GET",path="/metrics",status="200"} 4 ; http_requests_total{method="GET",path="/openapi.json",status="200"} 1 ; http_requests_total{method="GET",path="/orders",status="200"} 2 ; http_requests_total{method="GET",path="/products",status="200"} 3 ; http_requests_total{method="GET",path="/products/{product_id}",status="200"} 5 ; http_requests_total{method="GET",path="/products/{product_id}",status="500"} 3 ; http_requests_total{method="POST",path="/orders",status="201"} 2'
  - id: E11
    type: log
    source: 'lab/logs/app.log, whole file, counted after 2026-12-07T16:08:45Z'
    quote: 'count of lines with a 12-hex-digit request_id that carry level ERROR or a 5xx status = 0 ; count of lines with a konan- request_id = 20'
  - id: E12
    type: log
    source: 'lab/logs/app.log @ 2026-12-07T16:05:20.467Z'
    quote: '"message": "GET /products/5 -> 200", "request_id": "da34293cf860", "event": "request", "method": "GET", "path": "/products/5", "status": 200'
  - id: E13
    type: log
    source: 'lab/logs/app.log @ 2026-12-07T16:05:16.280Z'
    quote: '"message": "order created", "request_id": "2392432d5d75", "event": "order_created", "order_id": 1, "product_id": 1, "quantity": 1, "total_price": 49.5'
gaps:
  - 'The verdict is inconclusive. The judge did not validate the claim of no active incident (H1) in the second round, and the budget of two rounds is used.'
  - 'The window ends at 2026-12-07T16:08:45Z, with the log count after it. Traffic after that time was not checked.'
  - 'The catalog store is outside the surface. Only the API responses were read, so the stored price of product 4 and the stored stock of product 3 are not confirmed at the source.'
  - 'POST /orders is outside the surface (GET only). The order path for product 4 was not exercised, so H2 is untested.'
  - 'Simulated end-user traffic (the eval scenario get) is eval surface and was not run. Whether a real user request reaches product 3 is not shown.'
  - 'Only one zero-stock product was tested for the HTTP 500. That the failure is deterministic for any zero-stock input rests on product 3 alone.'
  - 'The log file starts at the startup line 2026-12-07T16:05:11.107Z. Any earlier history of the process is unknown.'
  - 'The lab status command was refused by the permission check, so the lab status was not read directly. The probes and the log read answered.'
  - 'The software-defect lens could not run its probes (Bash denied). Its findings come from the log file and the baseline summary.'
  - 'The baseline summary given to the round-two lenses stated the 16 earlier requests. The log shows 9 non-investigator request lines before 16:05:20Z. The verdict does not use that count.'
  - 'The round-two lens prompts also named the product 4 null price, a triage finding. The lenses could see it, though the baseline did not contain it.'
  - 'The no-incident claim (H1) spans all three domains. The schema requires one incident class for each hypothesis, so H1 carries software-defect. The class does not describe H1.'
  - 'usage.tokens is null: the session could not capture the orchestrator totals.'
usage:
  model: claude-haiku-5-5
  tokens: 2456161
  wall_clock_seconds: 328
---

# Zero-stock product returns HTTP 500; no user request reached it in the window

## Summary

Verdict: inconclusive. The service process was up and showed no chaos switch during the window. One live defect is validated: GET /products/{product_id} returns HTTP 500 with ZeroDivisionError for product 3, which has units_in_stock 0 (H3, E4, E6, E7, E8). Every request that hit that route in the window was from the investigator (E8, E9, E11). No outside request reached product 3, so the defect is latent (E11). Product 4 (Mystery Box) returns a null price (E4, E5). Its effect on orders is not tested (H2, inconclusive). The claim of no active incident (H1) is not validated, so the verdict is not no-active-incident. Confidence in the defect: high. Confidence in user impact: low, because only the investigator's traffic is visible.

The local path prefix in the stack trace is shown as <checkout> (redacted in the quote of E7).

## Timeline

- 2026-12-07T16:05:11.107Z: the process started. One startup line only (E1).
- 16:05:16 and 16:05:20: outside requests succeeded, including one order for product 1 (E13, E12).
- 16:05:40: baseline probes. Health ok, chaos off (E3, E2).
- 16:05:49: the product list shows product 3 with stock 0 and product 4 with a null price (E4).
- 16:05:53: product 4 (stock 75) returns HTTP 200 (E5).
- 16:08:02 and 16:08:12: two HTTP 500 responses for product 3, both from investigator probes (E8).
- 16:08:35: a third HTTP 500 for product 3 (E6, E7).
- 16:08:45: metrics show three ZeroDivisionError exceptions and no 4xx status anywhere (E9, E10).

## Investigation

- Baseline: health ok, one startup, no errors, chaos off. The baseline summary counted 16 earlier requests; the log shows 9 outside request lines before 16:05:20Z. The triage used the lenses' domains (infra-process, interfaces, software-defect).
- Triage (orchestrator): found product 4 with a null price. The same product list shows product 3 with stock 0.
- Round 1: judge found H1 and H2 inconclusive. The judge asked for the status of outside requests after 16:05:40Z and a re-check of the health and uptime.
- Round 2: three lenses ran in parallel, each blind to the hypotheses. infra-process found no anomaly. interfaces and software-defect found the HTTP 500 on product 3 (both cite the same traceback). The orchestrator confirmed it with its own probes and log read.
- Round 2 judge: H3 validated. H1 and H2 inconclusive. The judge's conditions for H1 are answered in E10 (no 4xx label) and E9 (uptime continuous to 16:08:45Z). The judge did not re-validate H1 after those checks, and the budget was used.

## Hypotheses

### H1 — No active incident (inconclusive)

No outside request failed in the window. The process did not restart. Chaos was off (E1, E2, E3, E9, E10, E11, E12, E13). The defect in H3 is evidence against this claim, so it stays inconclusive. The "no active incident" verdict would need a validated H1 and a check of outside traffic after 16:08:45Z.

### H2 — Product 4 null price fails orders (inconclusive)

The product API returns a null price for product 4 (E4, E5). No order for product 4 was made: POST /orders is outside the surface. The effect on orders is a prediction, not a result. A stored-value check or an eval-run order would settle it.

### H3 — ZeroDivisionError for zero stock (validated)

GET /products/{product_id} divides by units_in_stock at shop.py line 64 (E7). Product 3 has zero stock (E4). Product 4 has stock 75 and returns 200 (E5). The three requests to product 3 return HTTP 500 with the same exception (E6, E8, E9). The counter http_exceptions_total shows ZeroDivisionError 3 times (E9). Scope: one zero-stock product was tested.

## Safe next steps

- Ask the eval side to send one simulated user request to GET /products/3 and record the status. This measures user impact.
- Ask the target owner to check the get_product code path at shop.py line 64 for zero-stock input.
- Ask the eval side to send one order for product 4 and record the status. This settles H2.
- After the owner acts, probe GET /products/3 again. Read-only.

## Gaps

See the gaps list in the machine core above. The gaps are the authority; this section repeats them in prose:

- The verdict is inconclusive because H1 was not validated after the budget was used.
- The window ends at 16:08:45Z. Later traffic was not checked.
- The catalog store is outside the surface. Only API responses were read.
- POST /orders is outside the surface, so the product 4 order path was not tested.
- Simulated end-user traffic was not run, so user impact is not shown.
- Only one zero-stock product was tested.
- The process history before 16:05:11Z is unknown.
- The lab status command was refused, and one lens could not run probes.
- usage.tokens is null.

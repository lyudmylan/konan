---
konan_journal: 2
investigation:
  id: 2026-12-01-shop-product-detail-500
  trigger: manual
  complaint: "Routine on-call handover check: anything wrong with the shop service right now? No specific user reports."
  started: 2026-12-01T19:06:54Z
  concluded: 2026-12-01T19:07:51Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "GET /products/{product_id} computes turnover_score as units_ordered / units_in_stock with no zero guard (shop.py line 64), so every product with units_in_stock 0 raises ZeroDivisionError and is answered with HTTP 500."
  incident_class: software-defect
  cause: unhandled-exception
hypotheses:
  - id: H1
    statement: "The product detail handler divides by units_in_stock with no zero guard; an out-of-stock product raises ZeroDivisionError, which the middleware turns into HTTP 500."
    incident_class: software-defect
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E9, E15]
    evidence_against: []
  - id: H2
    statement: "An operational switch (chaos mode) is injecting errors into product responses."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E10, E6]
  - id: H3
    statement: "The process is crashing, hanging, or exhausting a resource, and the 500s are a symptom of that."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E11, E12, E14]
  - id: H4
    statement: "The stock record for product 3 is wrong in the data layer (a bad units_in_stock value), and the 500 is a symptom of that data rather than of the code."
    incident_class: data-db
    state: inconclusive
    evidence_for: [E8]
    evidence_against: []
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:07:22.223Z (stack field trimmed here; the cited frame is E2)"
    quote: '{"ts": "2026-12-01T19:07:22.223Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "konan-1796152042-55122", "event": "unhandled_exception", "exception_type": "ZeroDivisionError", "stack": "…"}'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:07:22.223Z (stack field, frame at shop.py)"
    quote: 'File \"<checkout>/src/faultline/shop.py\", line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:07:22.232Z"
    quote: '{"ts": "2026-12-01T19:07:22.232Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "konan-1796152042-55122", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 8.738, "client": "127.0.0.1:54582"}'
  - id: E4
    type: probe
    source: "/products/3, request_id konan-1796152042-55122"
    quote: '{"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796152042-55122"}'
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:07:25.299Z"
    quote: '{"ts": "2026-12-01T19:07:25.299Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "konan-1796152045-55129", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 2.836, "client": "127.0.0.1:54583"}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:07:25.520Z"
    quote: '{"ts": "2026-12-01T19:07:25.520Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "konan-1796152045-55134", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 0.458, "client": "127.0.0.1:54584"}'
  - id: E7
    type: probe
    source: "/products/4, request_id konan-1796152025-55086"
    quote: '{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}'
  - id: E8
    type: probe
    source: "/products (list), request_id konan-1796152022-55076"
    quote: '{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0}'
  - id: E9
    type: metric
    source: "/metrics, request_id konan-1796152057-55143"
    quote: 'http_exceptions_total{type="ZeroDivisionError"} 2'
  - id: E10
    type: metric
    source: "/metrics, request_id konan-1796152057-55143"
    quote: 'faultline_chaos_enabled 0'
  - id: E11
    type: metric
    source: "/metrics, request_id konan-1796152018-55062 (same value at request konan-1796152057-55143)"
    quote: 'process_max_rss_bytes 47136768'
  - id: E12
    type: metric
    source: "/metrics, request_id konan-1796152057-55143"
    quote: 'process_uptime_seconds 60.22334041632712'
  - id: E13
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:06:37.368Z"
    quote: '{"ts": "2026-12-01T19:06:37.368Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}'
  - id: E14
    type: probe
    source: "/health, request_id konan-1796152018-55057"
    quote: '{"status":"ok","uptime_seconds":21.113483833149076}'
  - id: E15
    type: metric
    source: "/metrics, request_id konan-1796152057-55143"
    quote: 'http_requests_total{method="GET",path="/products/{product_id}",status="500"} 2'
gaps:
  - "usage.tokens is null: the session could not capture the orchestrator totals."
  - "started is the shell clock reading taken at the first recorded lab command; the session's first steps (reading the docs) ran a little earlier."
  - "Surface used: the probe allowlist (scripts/probe.sh), lab/logs/app.log, and /metrics, as docs/lab.md defines. Not used, as outside the investigator surface: lab/server.out, the operator and eval controls (scripts/scenario.sh, /chaos, /simulate/*), and any POST. The lab was not started or stopped by this session."
  - "Order creation was not testable: POST /orders is outside the surface, so it is unknown whether out-of-stock products also fail on order creation."
  - "The log window begins at service startup (2026-12-01T19:06:37.368Z, E13) and no backup files (app.log.1 to .3) exist. The log shows no request to /products/3 from any non-investigator client, but customer traffic before the window, or in another instance, cannot be ruled out."
  - "The mechanism is read from the stack trace in the log (E2). The source file is outside the surface, so the code at shop.py line 64 and the deployed build were not inspected directly."
  - "Trigger scope: the only zero-stock product seen is product 3. Products 1 (stock 119) and 4 (stock 75) returned 200, and the log shows product 2 (stock 38) and product 5 (stock 500) returning 200. Other zero-stock inputs were not testable beyond the catalog listing (E8)."
  - "H4 (bad stock data) is inconclusive: the data layer is outside the surface. A zero stock count is a valid state, so the code path fails whether or not the record is correct."
  - "The adversarial judge step was performed by this session itself, not by a separate agent; the verdict is the session's own call on the evidence above."
  - "Product 4 (Mystery Box) is served with price null (E7). Whether that is intended, and whether it affects orders, is outside the surface and was not concluded as a defect."
  - "The process uptime (E12) and the single startup event (E13) show no restart during the probes. Earlier lifecycle events before the log window are unknown."
---

# Shop product detail returns HTTP 500 for out-of-stock products

## Summary

**Verdict: root cause identified, though with no user reports, the shop has an active defect.** `GET /products/{product_id}` returns HTTP 500 for any product whose `units_in_stock` is 0. The handler computes `turnover_score` as `units_ordered / units_in_stock` with no zero guard, so the request raises `ZeroDivisionError` at `shop.py` line 64 (E2). In the lab catalog, product 3 (Unobtainium Ingot, stock 0) is the only zero-stock product; it fails deterministically on repeated probes (E4, E5), while the in-stock products return 200 (E6, E7). The `/products` list still serves product 3 (E8), so the failure is limited to the single-product endpoint.

**Impact:** any product-detail page for an out-of-stock item fails. The service is otherwise healthy: `/health` is ok (E14), no chaos is active (E10), the process was not restarted during the probes (E12), and memory is flat (E11). The exception counter shows two `ZeroDivisionError` events, both from the investigator's own probes (E9, E15). The log window contains no customer request to `/products/3` (see Gaps), so whether customers have already hit this is not established.

**Confidence: high** on the mechanism: a stack trace names the line, the failure reproduces on repeat, and a control with non-zero stock succeeds. Not established: whether order creation for out-of-stock items shares the same division (`POST /orders` is outside the surface), and the customer-impact count before this log window.

## Timeline

- **2026-12-01 19:06:37.368Z** — faultline 0.1.0 starts; the only lifecycle event in the log (E13).
- **19:06:58** — Baseline probes: `/health` ok (E14), `/metrics` and `/openapi.json` and `/products` and `/orders` all 200. No errors in the log before the first 500.
- **19:07:05.297Z** — `/products/4` returns 200 with stock 75 and a null price (E7).
- **19:07:22.223Z** — first `unhandled_exception`, `ZeroDivisionError`, in `shop.py` line 64 (E1, E2). Request `konan-1796152042-55122` returns 500 at 19:07:22.232Z (E3, E4).
- **19:07:25.299Z** — repeat probe of `/products/3` returns 500 again (E5). Control `/products/1` returns 200 at 19:07:25.520Z (E6).
- **19:07:37.579Z** — metrics scrape (request `konan-1796152057-55143`): `http_exceptions_total{type="ZeroDivisionError"} 2` (E9), chaos gauge 0 (E10), `/products/{product_id}` 500 count 2 (E15), uptime 60.2 s (E12).
- **19:07:51Z** — investigation concluded.

No configuration, deploy, or flag-change markers appear in the telemetry read.

## Investigation

Run by one session, inline, not as parallel subagents.

1. **Baseline.** Probed `/health`, `/metrics`, `/openapi.json`, `/products`, `/orders`, `/products/{id}`, and `/orders/{id}` (the allowlist). Read `app.log` from startup. Found no ERROR lines and no 5xx before the first failure. One command was refused by the harness (a probe chained with a shell `echo`); it was re-run as a plain probe and nothing else was refused.
2. **Triage lenses, run in sequence.** Availability (health and status codes: mostly 200, with 404 and 422 for invalid ids, and 500 only for one product). Errors (exception counter and log: `ZeroDivisionError` only). Performance (durations are sub-millisecond on successful paths; RSS flat across scrapes).
3. **Deep-dive, hypothesis H1 (zero division on zero stock).** Read the stack trace from the log. Reproduced on two requests for product 3. Compared with products 1, 4 (in stock) and the catalog listing.
4. **Deep-dive, H2 (chaos switch) and H3 (crash/hang/resource).** Checked the chaos gauge, uptime, RSS, and health. Both are contradicted.
5. **H4 (bad stock data).** Consistent with the evidence but not distinguishable from H1 without the data layer; kept as inconclusive.
6. **Judge.** Done by this session, no separate adversarial agent (see Gaps).

## Hypotheses

### H1 — software-defect: unhandled exception on zero stock — **validated**

The product-detail handler divides `units_ordered` by `units_in_stock` with no zero guard (E2). When stock is 0, the request raises `ZeroDivisionError`, and the middleware returns HTTP 500 (E1, E3, E4). Repeat probe reproduces it (E5). The control with stock 119 returns 200 (E6), and the in-stock product 4 with stock 75 also returns 200 (E7). The only zero-stock product in the catalog (E8) is product 3, and the counters agree: two 500s and two `ZeroDivisionError` events (E9, E15). This is the `unhandled-exception` cause in `software-defect`.

### H2 — infra-process: chaos or degradation switch — **invalidated**

Chaos mode would inject errors into responses broadly, not one product's detail page. The chaos gauge is 0 (E10), and the control `/products/1` returned 200 (E6), so there is no sign of an injected degradation.

### H3 — infra-process: crash, hang, or resource exhaustion — **invalidated**

The uptime rises steadily from 21 s to 60 s with no restart (E14, E12), RSS is flat at 47,136,768 bytes across scrapes (E11), and `/health` returns ok (E14). The failure is confined to one input, which is not what a crash or saturation would produce.

### H4 — data-db: bad stock record for product 3 — **inconclusive**

Product 3 shows `units_in_stock` 0 (E8). That might be a wrong value in the data layer. But zero stock is a valid state for a catalog item, and the handler should answer correctly either way. The data layer is outside the surface, so this could not be settled. It does not change the code-side root cause.

## Safe next steps

Read-only suggestions only:

- In the production logs (if the owning team has them), count `unhandled_exception` events with `exception_type` `ZeroDivisionError` over a wider window to size the customer impact, and check whether any came from non-investigator clients.
- Use the catalog listing to find every product with `units_in_stock` 0, and check the product-detail endpoint for each.
- Have someone with access to the source confirm `shop.py` line 64 in the deployed build; the trace above comes from a local checkout path.
- Ask the catalog owners whether product 4 (Mystery Box) is meant to have a null price (E7).

## Gaps

- `usage.tokens` is null: the session could not capture the orchestrator totals.
- `started` is the shell clock at the first recorded lab command; the session's first steps ran slightly earlier.
- Surface used: probes through the allowlist (`scripts/probe.sh`), `lab/logs/app.log`, and `/metrics`. Not used, as outside the investigator's surface: `lab/server.out`, the operator and eval controls, and any `POST`.
- `POST /orders` is outside the surface, so whether out-of-stock products also fail on order creation is unknown.
- The log window starts at service startup (E13) and no rotated backups exist. The log shows no request to `/products/3` from non-investigator clients, but traffic before the window, or from another instance, cannot be ruled out.
- The mechanism is read from the stack trace (E2). The source and deployed build were not inspected directly.
- Trigger scope: product 3 is the only zero-stock product seen. Products 1, 2, 4, and 5 with non-zero stock returned 200; other zero-stock inputs were not testable beyond the listing.
- H4 is inconclusive because the data layer is outside the surface.
- The adversarial judge step was performed by this session, not a separate agent.
- Product 4 (Mystery Box) is served with a null price (E7). Whether this is intended, and whether it affects orders, is outside the surface and is not concluded as a defect.
- No restart is visible during the probes; lifecycle events before the log window are unknown.

---
konan_journal: 2
investigation:
  id: 2026-12-07-shop-product-3-zero-division
  trigger: manual
  complaint: "Routine on-call handover check: anything wrong with the shop service right now? No specific user reports."
  started: 2026-12-07T15:53:30Z
  concluded: 2026-12-07T15:55:08Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "GET /products/{product_id} divides units_ordered by units_in_stock with no guard, so product 3 (units_in_stock 0) raises ZeroDivisionError and the unhandled exception is returned as HTTP 500."
  incident_class: software-defect
  cause: unhandled-exception
hypotheses:
  - id: H1
    statement: "The shop's product detail handler raises ZeroDivisionError for product 3, whose units_in_stock is 0, when it computes turnover_score; the unhandled exception becomes HTTP 500."
    incident_class: software-defect
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7]
    evidence_against: []
  - id: H2
    statement: "An operational degradation switch (chaos mode) inside faultline is injecting the 500 responses."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E8, E2]
  - id: H3
    statement: "The faultline process is crashing, hanging, or hitting a platform limit, and the 500s are a symptom of that."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E9, E10, E11, E12, E13]
  - id: H4
    statement: "Demand exceeds capacity, so requests fail under load."
    incident_class: load-saturation
    state: invalidated
    evidence_for: []
    evidence_against: [E12, E13, E15]
  - id: H5
    statement: "The product record for product 4 (Mystery Box) is served with a wrong null price, a wrong-result defect in the shop's data or code."
    incident_class: software-defect
    state: inconclusive
    evidence_for: [E14]
    evidence_against: []
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:53:53.045Z"
    quote: '{"ts": "2026-12-07T15:53:53.045Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "konan-1796658833-49438", "event": "unhandled_exception", "exception_type": "ZeroDivisionError", ...}'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:53:53.045Z (stack field of E1)"
    quote: 'src/faultline/shop.py\", line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"], ... ZeroDivisionError: division by zero'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:53:53.053Z"
    quote: '{"ts": "2026-12-07T15:53:53.053Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "konan-1796658833-49438", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 7.855, ...}'
  - id: E4
    type: probe
    source: "scripts/probe.sh /products/3 @ konan-1796658833-49438"
    quote: '{"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796658833-49438"}'
  - id: E5
    type: probe
    source: "scripts/probe.sh /products/3 @ konan-1796658849-49467"
    quote: '{"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796658849-49467"}'
  - id: E6
    type: probe
    source: "scripts/probe.sh /products @ konan-1796658827-49418"
    quote: '{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0}'
  - id: E7
    type: metric
    source: "scripts/probe.sh /metrics @ konan-1796658849-49472"
    quote: 'http_exceptions_total{type="ZeroDivisionError"} 2'
  - id: E8
    type: metric
    source: "scripts/probe.sh /metrics @ konan-1796658849-49472"
    quote: 'faultline_chaos_enabled 0'
  - id: E9
    type: probe
    source: "scripts/probe.sh /health @ konan-1796658826-49408"
    quote: '{"status":"ok","uptime_seconds":24.44522066693753}'
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:53:21.997Z"
    quote: '{"ts": "2026-12-07T15:53:21.997Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"}'
  - id: E11
    type: metric
    source: "scripts/probe.sh /metrics @ konan-1796658849-49472"
    quote: 'process_uptime_seconds 47.98952362500131'
  - id: E12
    type: metric
    source: "scripts/probe.sh /metrics @ konan-1796658827-49413"
    quote: 'process_max_rss_bytes 47890432'
  - id: E13
    type: metric
    source: "scripts/probe.sh /metrics @ konan-1796658849-49472"
    quote: 'process_max_rss_bytes 47890432'
  - id: E14
    type: probe
    source: "scripts/probe.sh /products/4 @ konan-1796658832-49433"
    quote: '{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}'
  - id: E15
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:53:52.186Z"
    quote: '{"ts": "2026-12-07T15:53:52.186Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/4 -> 200", "request_id": "konan-1796658832-49433", "event": "request", "method": "GET", "path": "/products/4", "status": 200, "duration_ms": 0.442, ...}'
gaps:
  - "usage.tokens is null: the session could not capture the orchestrator totals."
  - "investigation.started is approximate (15:53:30Z, taken from the worktree and lab start times); it was not recorded at the first command. concluded is from the system clock."
  - "POST /orders was not probed: the investigator surface is GET-only, so whether order creation fails for product 3 is unknown."
  - "Organic traffic: every 500 in lab/logs/app.log carries a konan-* request id, so whether real users hit product 3 cannot be determined from this lab. No rotated log backups (app.log.1 to .3) exist."
  - "Coverage of the product ids: ids 3, 4, and 999 were probed directly; ids 1, 2, and 5 appear only in app.log from non-investigator traffic; ids 6 and up were not probed. The 'only product 3 fails' scope is limited to these ids."
  - "Not read, outside the investigator surface: faultline source (the stack's file line is quoted from the log only), lab/server.out, eval fixtures, and the operator surface (/simulate/*, /chaos*, scenario.sh). The openapi.json response lists the operator routes; none were probed."
  - "Product 4 (Mystery Box) has price null. It is not established whether this is intended seed data, so H5 is inconclusive."
  - "The chaos check rests on the faultline_chaos_enabled gauge (0) and a grep of app.log for chaos_* events, which returned none."
usage:
  model: claude-haiku-5-5
  tokens: 766396
  wall_clock_seconds: 98
---

# Shop: GET /products/3 returns 500 (ZeroDivisionError) for a zero-stock product

## Summary

**Verdict: root-cause-identified.** Yes, something is wrong with the shop service right now, though it is narrow. `GET /products/3` (Unobtainium Ingot) returns HTTP 500 with `exception_type: ZeroDivisionError`. Two of two investigator probes failed the same way. The mechanism is in the product detail handler: it computes `turnover_score` as `units_ordered / units_in_stock` with no guard, and product 3 has `units_in_stock` of 0, so the division raises and the unhandled exception becomes a 500 (E1, E2, E3, E4, E5, E6). Impact is limited to that one product's detail endpoint as far as the surface shows. The rest of what was probed is healthy: `/health` answers ok (E9), the product list serves normally (E6), and `/products/4` returns 200 (E14). Nothing points at a process problem, a chaos switch, or load. Confidence is high on the mechanism and the reproduction. Confidence is medium on scope: only the ids above were probed, and no organic (non-investigator) request to product 3 appears in the log, so real user impact is unknown. Order creation for product 3 was not probed, since POST is outside the surface.

## Timeline

- **15:53:21.997Z**: faultline 0.2.0 starts. This is the only startup event in the log; no restart appears afterwards (E10).
- **15:53:46Z**: baseline probe of `/health` returns ok (E9). The other baseline probes (`/metrics`, `/products`, `/orders`, `/openapi.json`) also returned 200, but their bodies are not in the evidence ledger, so they are not cited.
- **15:53:52.186Z**: `GET /products/4` returns 200 with `"price":null` (E14, E15).
- **15:53:53.045Z**: `ZeroDivisionError` raised in `shop.py` line 64, in `get_product`, on the request for product 3 (E1, E2).
- **15:53:53.053Z**: `GET /products/3 -> 500` (E3).
- **~15:54:09Z**: second probe of `/products/3` returns 500 with the same exception type (E5). The metrics read at that point shows `http_exceptions_total{type="ZeroDivisionError"} 2` (E7).
- **Configuration markers**: none. `faultline_chaos_enabled` is 0 (E8). Process uptime rises monotonically and RSS is unchanged between reads (E11, E12, E13).

## Investigation

Run sequentially by the one session, not by spawned agents.

1. **Baseline.** Probed `/health`, `/metrics`, `/products`, `/orders`, and `/openapi.json`. All returned 200. Metrics showed no exceptions yet.
2. **Error lens.** Searched `app.log` for ERROR lines, 5xx statuses, and "unhandled". The only hit was the `ZeroDivisionError` for product 3. That turned up the stack, which names `shop.py` line 64.
3. **Reproduction.** Probed `/products/3` again and got the same 500. Metrics then counted two `ZeroDivisionError` exceptions. Probed `/products/4` as a control (200). Also probed `/products/999`, which returned 404 (not cited in the ledger).
4. **Process lens.** Checked `/health`, the single startup event, and uptime and RSS across two metric reads. No restart or memory growth.
5. **Chaos lens.** Read `faultline_chaos_enabled`, which is 0. The log has no chaos events.
6. **Load lens.** Request durations are sub-millisecond on the successful paths (E15).
7. **Judge.** H1 validated. H2, H3, and H4 invalidated. H5 inconclusive.

## Hypotheses

### H1: ZeroDivisionError in the product detail handler for zero-stock product 3 (validated, software-defect)

The handler computes `turnover_score = units_ordered / units_in_stock` without a guard. Product 3 has `units_in_stock` 0 (E6), so the division raises (E2). FastAPI turns the unhandled exception into a 500 (E3, E4, E5), and the exception is counted (E7). The stack names `shop.py` line 64 in `get_product`, which is the mechanism. Nothing in the evidence contradicts it. This is the root cause.

### H2: Chaos mode injects the 500s (invalidated, infra-process)

Chaos mode would make the 500s an injected degradation switch rather than a code defect. The chaos gauge is 0 (E8), and the exception carries a genuine traceback through the shop code (E2) rather than an injected failure. Invalidated.

### H3: The process crashes, hangs, or hits a platform limit (invalidated, infra-process)

A process problem would show as restarts, a stalled `/health`, or resource growth. `/health` answers 200 with a 24-second uptime (E9), there is one startup event (E10), uptime is monotonic (E11), and RSS is flat across reads (E12, E13). Invalidated.

### H4: Demand exceeds capacity (invalidated, load-saturation)

The traffic here is a handful of requests, and successful requests finish in under a millisecond (E15). The failure is deterministic on one input, which load does not produce. RSS is flat (E12, E13). Invalidated.

### H5: Product 4 is served with a wrong null price (inconclusive, software-defect)

`/products/4` returns `"price":null` (E14). That could be a wrong-result defect in the product record, or it could be intended seed data. The surface offers no reference price to decide. It is not part of the incident and is recorded as inconclusive, not as a latent finding.

## Safe next steps

These are read-only suggestions for the people who own the system. They do not change anything.

- Ask the faultline owner whether a zero-stock product should be served on the detail endpoint at all, and whether the null price on product 4 is expected seed data.
- Check the production-side access and error logs, outside this lab, for `GET /products/{id}` 500s with `ZeroDivisionError`, to see whether real users have hit this.
- Have an operator with the write-capable surface check `POST /orders` for product 3, which this investigation could not observe, to learn whether order creation is also affected.

## Gaps

- `usage.tokens` is null: the session could not capture the orchestrator totals.
- `investigation.started` is approximate (15:53:30Z). It was not recorded at the first command.
- POST was not probed, so order creation for product 3 is unknown.
- No organic traffic to `/products/3` is in the log. Every 500 carries a `konan-*` request id. Whether real users are affected cannot be told from this lab.
- Product ids beyond 5 were not probed, so the scope of "only product 3 fails" is limited to the ids observed.
- Outside the investigator surface and not read or used: faultline source, `lab/server.out`, eval fixtures, and the operator routes (`/simulate/*`, `/chaos*`, `scenario.sh`). The operator routes appear in `openapi.json` and were not probed.
- The product 4 null price is not established as a defect; H5 is inconclusive.
- The chaos check rests on the gauge (0) and a grep of `app.log` that found no chaos events.

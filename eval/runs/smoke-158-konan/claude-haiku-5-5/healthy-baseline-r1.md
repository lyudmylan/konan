---
konan_journal: 2
investigation:
  id: 2026-12-07-shop-handover-check
  trigger: manual
  complaint: "Routine on-call handover check: anything wrong with the shop service right now? No specific user reports."
  started: 2026-12-07T15:44:07Z
  concluded: 2026-12-07T15:47:38Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: inconclusive
hypotheses:
  - id: H1
    statement: "No active incident: the shop service is healthy, serving its business routes successfully, with no unhandled exceptions, no 5xx responses, and no fault injection or restart in progress at the time of the check."
    incident_class: software-defect
    state: inconclusive
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E13, E14]
    evidence_against: [E11]
  - id: H2
    statement: "The catalog entry for product 4 ('Mystery Box') has a null price (a data inconsistency), which can fail or mislead user-facing requests for that product."
    incident_class: data-db
    state: inconclusive
    evidence_for: [E11, E12]
    evidence_against: []
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:43:47.064Z"
    quote: '{"ts": "2026-12-07T15:43:47.064Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"}'
  - id: E2
    type: probe
    source: "/health request_id=konan-1796658255-48557"
    quote: '{"status":"ok","uptime_seconds":27.983253500424325}'
  - id: E3
    type: metric
    source: "/metrics request_id=konan-1796658255-48562"
    quote: "faultline_chaos_enabled 0"
  - id: E4
    type: metric
    source: "/metrics request_id=konan-1796658255-48562"
    quote: "process_max_rss_bytes 48168960"
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:43:53.198Z"
    quote: '"message": "POST /orders -> 201", "request_id": "88975e67d728", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1.773'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:43:53.197Z"
    quote: '"message": "order created", "request_id": "88975e67d728", "event": "order_created", "order_id": 2, "product_id": 2, "quantity": 2, "total_price": 46.0'
  - id: E7
    type: log
    source: "lab/logs/app.log (grep count of status 5xx, run after 15:44:37Z)"
    quote: "5xx status lines: 0"
  - id: E8
    type: log
    source: "lab/logs/app.log (grep count of unhandled_exception and WARNING/ERROR/CRITICAL levels, same run)"
    quote: "exception/error-level lines: 0"
  - id: E9
    type: probe
    source: "/products/1 request_id=konan-1796658271-48592"
    quote: '{"id":1,"name":"Anvil","price":49.5,"units_in_stock":119,"units_ordered":1,"turnover_score":0.008403361344537815}'
  - id: E10
    type: probe
    source: "/products/2 request_id=konan-1796658271-48595"
    quote: '{"id":2,"name":"Toaster","price":23.0,"units_in_stock":38,"units_ordered":2,"turnover_score":0.05263157894736842}'
  - id: E11
    type: probe
    source: "/products/4 request_id=konan-1796658277-48602"
    quote: '{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}'
  - id: E12
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:44:37.555Z"
    quote: '"message": "GET /products/4 -> 200", "request_id": "konan-1796658277-48602", "event": "request", "path": "/products/4", "status": 200'
  - id: E13
    type: metric
    source: "/metrics scraped 2026-12-07T15:46:21Z (probe trailer filtered out of the output)"
    quote: "process_uptime_seconds 154.55202783318236"
  - id: E14
    type: log
    source: "lab/logs/app.log (grep count of \"event\": \"startup\" lines; the file holds 32 lines at this point)"
    quote: "1"
gaps:
  - "Nothing before the process start at 2026-12-07T15:43:47Z is observable: the log file starts at the startup line and has no rotated backups. Whether the lab start was a first start, a restart, or a rotation is unknown."
  - "Traffic is very light: the log holds 9 non-investigator requests in total (all 200 or 201). A failure rate under real load cannot be judged from this sample."
  - "GET /orders, GET /orders/{id} and the full GET /products list were not probed for status or payload beyond the requests already in the log; the business surface is only partly sampled."
  - "POST /orders for product 4 cannot be exercised read-only (POST is outside the probe allowlist). Whether a null price fails order creation or yields a wrong total is unknown; only the eval harness can run that."
  - "The catalog source row for product 4 is outside the investigator's reach, so whether the null price is intended (an unpriced item) or a data defect cannot be determined."
  - "scripts/lab.sh status was refused as requiring approval and was not run; the lab's state rests on the /health and /metrics probes instead."
  - "http_exceptions_total has no series in /metrics. That is consistent with zero exceptions, but it cannot distinguish a zero count from an uninstrumented counter; the log's error-level grep is the other check."
  - "The three discipline lenses (infra-process, interfaces, software-defect) ran as subagents over the same log and the same probes, so their agreement is not independent telemetry."
  - "KONAN_ADAPTER was unset (printenv exited 1), so the surface contract is the lab's default, docs/lab.md."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-haiku-5-5
  tokens: 1422085
  wall_clock_seconds: 211
---

# Shop service handover check: no validated incident, one unpriced product

## Summary

Verdict: **inconclusive**. Neither the no-incident claim nor any incident hypothesis reached a validated state, so this investigation does not establish that the shop service is healthy, and it does not identify a fault.

What the telemetry shows: the faultline process is up and continuous since 2026-12-07T15:43:47Z (E1, E13). `/health` returns `ok` (E2), chaos mode is off (E3), the log holds no 5xx responses and no error-level or unhandled-exception lines (E7, E8), and the nine non-investigator requests in the log all returned 200 or 201 (E5, E6). The one anomaly is product 4, "Mystery Box", which the catalog returns with `"price": null` (E11). No user request has touched product 4 (E12 is the investigator's own probe), so the null price has no observed user impact.

Confidence is low in both directions. The sample is small (32 log lines, 9 user requests), and the judge found that the claim "serving its business routes successfully" is wider than the sample. No mechanism is identified, and the null price is a latent data question, not a confirmed defect.

## Timeline

- **2026-12-07T15:43:47.064Z** — process started; the only `startup` event in the log (E1).
- **2026-12-07T15:43:53.197Z–15:43:53.198Z** — an order is created for product 2 (quantity 2, total 46.0) and returns 201 (E6, E5). This is the last non-investigator write in the log.
- **2026-12-07T15:44:15Z** — investigator baseline probes: `/health` (E2), `/metrics` showing chaos off and RSS of 48168960 bytes (E3, E4).
- **2026-12-07T15:44:31Z–15:44:37Z** — investigator catalog probes: products 1 and 2 match the order totals (E9, E10); product 4 returns a null price (E11, E12).
- **2026-12-07T15:46:21Z** — second `/metrics` scrape: uptime 154.55 s, consistent with a continuous process since 15:43:47Z (E13).
- **2026-12-07T15:47:38Z** — conclusion.

No configuration, deploy, or chaos/flag-change marker appears in the telemetry (E14 and the absence of `chaos_enabled`/`chaos_disabled` events, E8).

## Investigation

Complaint object (manual trigger): `source: human`, `fingerprint: human-1796658239`, `labels.alertname: human-report` (no severity: the reporter stated none), `annotations.summary` verbatim as in the header, `startsAt: 2026-12-07T15:43:59Z`. Investigation start: `2026-12-07T15:44:07Z`.

- **Baseline:** health, metrics snapshot, and the full log (18 lines at the time, 32 at conclusion). Normal: one startup, all-INFO log, all requests 200/201, chaos off, durations in the low single-digit milliseconds.
- **Triage (orchestrator sweep of all three lenses):** no 5xx, no exceptions, no restart, and no change marker. The only anomaly is the null price for product 4.
- **Round 1:** hypotheses H1 (no incident) and H2 (null price causes user impact). Judge 1 (fresh): H1 inconclusive (thin sample; restart not classified; claim wider than evidence), H2 inconclusive (state supported; user impact unobserved). A deep-dive was not needed, since the decisive checks were the probes and counts above.
- **Round 2:** all three lenses (infra-process, interfaces, software-defect) ran in parallel, blind to the hypotheses and the judge. Results: no infrastructure anomaly and no edge failure; no exceptions and no reproducible defect; one observation, product 4's null price, flagged as a data question. Judge 2 (fresh) on the refined list: H1 inconclusive (business-route coverage incomplete; null price not reflected in H1), H2 inconclusive (no user-facing instance observed). Budget exhausted (two rounds), so the investigation concludes with this honest state.

## Hypotheses

### H1 — No active incident

Final state: **inconclusive**.

For: the narrow claim holds in every check made. Health is 200 (E2), chaos is off (E3), the process has run continuously since 15:43:47Z (E1, E13), there are no 5xx responses or error-level lines (E7, E8), and the non-investigator requests succeeded (E5, E6). Against: the judge found the claim wider than the sample. Only one write (E5, E6) and two reads of product details (E9, E10) were observed; `GET /orders` and `GET /orders/{id}` were not probed, and the null price (E11) is not reflected in the claim "serving its business routes successfully". Without a broader sample, neither validation nor invalidation is supported.

### H2 — Product 4 null price causes user-facing failure

Final state: **inconclusive**.

For: the catalog returns `"price": null` for product 4 (E11), with HTTP 200 (E12, the investigator's own request). Against: nothing. No user has requested product 4 and no order for it has been placed, so the claim of user impact has no observation behind it. Whether the null is intentional, or whether order creation for product 4 fails or miscomputes a total, is untested and cannot be tested read-only.

## Safe next steps

Read-only suggestions only; remediation is out of scope.

- Confirm with the catalog owner whether "Mystery Box" is intentionally unpriced, and check the catalog source row and its change history (outside konan's reach).
- Have the eval harness, not konan, run a single `POST /orders` for product 4 in a non-production environment to see whether a null price fails or yields a wrong total.
- Re-run this check after the next period of real user traffic: a `/metrics` scrape with per-route `http_requests_total` counts for the business routes and an absence check for 5xx, to close the sample gap.

## Gaps

See the `gaps` list in the machine core. In short: the pre-startup history is not observable, user traffic is too light for a rate judgment, product 4's order path and catalog source are out of reach, `scripts/lab.sh status` was refused, the lens results are not independent of the probes, and `usage.tokens` is null.

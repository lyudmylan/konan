---
konan_journal: 2
investigation:
  id: 2026-12-01-product-page-zero-stock-500
  trigger: 'manual — /konan human report. Complaint object: {"source": "human", "fingerprint": "human-1796155360", "labels": {"alertname": "human-report"}, "annotations": {"summary": "<the complaint field, verbatim>"}, "startsAt": "2026-12-01T20:02:40Z"}. Investigation start 2026-12-01T20:02:47Z; trigger latency 7 s.'
  complaint: "Support reports: several customers say a product page errors out with 'Internal Server Error' when they open it — started within the last hour, still happening when they refresh. Other pages load fine for them. No deploys that we know of."
  started: 2026-12-01T20:02:47Z
  concluded: 2026-12-01T20:07:02Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The product-detail handler divides units_ordered by units_in_stock without guarding a zero denominator; product 3 has units_in_stock 0, so every GET /products/3 raises an unhandled ZeroDivisionError and returns HTTP 500 while all other product pages are served."
  incident_class: software-defect
  cause: unhandled-exception
hypotheses:
  - id: H1
    statement: "The product-detail handler computes turnover_score as units_ordered / units_in_stock with no zero guard; product 3 has units_in_stock 0, so every GET /products/3 raises an unhandled ZeroDivisionError and returns HTTP 500, while products with non-zero stock are served."
    incident_class: software-defect
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12, E13, E19, E20, E21]
    evidence_against: []
  - id: H2
    statement: "The 500s come from process instability (crash or restart loop, resource saturation) or from an internal degradation switch (chaos or error injection), not from a per-input code path."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E7, E12, E13, E14, E15, E16, E17, E22]
  - id: H3
    statement: "An unannounced restart or rollout at 2026-12-01T20:02:23Z introduced the failure: /products/3 was served correctly before that process start, and the change event caused the onset."
    incident_class: infra-process
    state: inconclusive
    evidence_for: [E15, E16]
    evidence_against: []
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:02:30.703Z"
    quote: '{"ts": "2026-12-01T20:02:30.703Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "7d4f348a0122", "event": "unhandled_exception", "exception_type": "ZeroDivisionError", "stack": "... faultline/shop.py\", line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],\n                      ~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~~~~~~~~~~~~\nZeroDivisionError: division by zero"}'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:02:30.711Z"
    quote: '{"ts": "2026-12-01T20:02:30.711Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "7d4f348a0122", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 8.284, "client": "127.0.0.1:56308"}'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:02:31.750Z"
    quote: '{"ts": "2026-12-01T20:02:31.750Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "426e419c71ad", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 2.63, "client": "127.0.0.1:56309"}'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:02:34.832Z"
    quote: '{"ts": "2026-12-01T20:02:34.832Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "113f2f09a416", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 2.45, "client": "127.0.0.1:56314"}'
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:02:36.911Z"
    quote: '{"ts": "2026-12-01T20:02:36.911Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "a1b82c214b93", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 2.646, "client": "127.0.0.1:56316"}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:02:25.595Z"
    quote: '{"ts": "2026-12-01T20:02:25.595Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "466ec1063833", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 0.586, "client": "127.0.0.1:56304"}'
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:02:33.791Z"
    quote: '{"ts": "2026-12-01T20:02:33.791Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "request_id": "27353e6b655f", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 0.468, "client": "127.0.0.1:56312"}'
  - id: E8
    type: probe
    source: "/products, request_id konan-1796155440-70446, HTTP 200"
    quote: '[{"id":1,"name":"Anvil","price":49.5,"units_in_stock":118},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":39},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]'
  - id: E9
    type: probe
    source: "/products/3, request_id konan-1796155441-70499"
    quote: '{"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796155441-70499"} -- HTTP 500 in 0.004975s request_id=konan-1796155441-70499'
  - id: E10
    type: probe
    source: "/products/4, request_id konan-1796155442-70546"
    quote: '{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0} -- HTTP 200 in 0.001649s request_id=konan-1796155442-70546'
  - id: E11
    type: probe
    source: "/products/5, request_id konan-1796155442-70599"
    quote: '{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500,"units_ordered":0,"turnover_score":0.0} -- HTTP 200 in 0.001356s request_id=konan-1796155442-70599'
  - id: E12
    type: metric
    source: "/metrics, request_id konan-1796155369-70235, logged 2026-12-01T20:02:49.043Z (complete http_requests_total and http_exceptions_total families)"
    quote: 'http_requests_total{method="GET",path="/health",status="200"} 3 / http_requests_total{method="GET",path="/products",status="200"} 1 / http_requests_total{method="GET",path="/products/{product_id}",status="200"} 3 / http_requests_total{method="GET",path="/products/{product_id}",status="500"} 4 / http_requests_total{method="POST",path="/orders",status="201"} 2 / http_exceptions_total{type="ZeroDivisionError"} 4'
  - id: E13
    type: metric
    source: "/metrics, request_id konan-1796155448-70901 (complete http_requests_total and http_exceptions_total families)"
    quote: 'http_requests_total{method="GET",path="/health",status="200"} 4 / http_requests_total{method="GET",path="/metrics",status="200"} 3 / http_requests_total{method="GET",path="/products",status="200"} 3 / http_requests_total{method="GET",path="/products/{product_id}",status="200"} 6 / http_requests_total{method="GET",path="/products/{product_id}",status="500"} 6 / http_requests_total{method="POST",path="/orders",status="201"} 2 / http_exceptions_total{type="ZeroDivisionError"} 6'
  - id: E14
    type: metric
    source: "/metrics, request_id konan-1796155448-70901 (same value in the scrape konan-1796155369-70235)"
    quote: "faultline_chaos_enabled 0"
  - id: E15
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:02:23.579Z"
    quote: '{"ts": "2026-12-01T20:02:23.579Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}'
  - id: E16
    type: probe
    source: "/health, request_id konan-1796155368-70230, logged 2026-12-01T20:02:48.712Z"
    quote: '{"status":"ok","uptime_seconds":25.140286166220903} -- HTTP 200 in 0.012462s request_id=konan-1796155368-70230'
  - id: E17
    type: metric
    source: "/metrics, request_id konan-1796155448-70901"
    quote: "process_uptime_seconds 104.45790404127911 / process_max_rss_bytes 48316416"
  - id: E18
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:02:28.664Z and 2026-12-01T20:02:35.868Z"
    quote: '{"ts": "2026-12-01T20:02:28.664Z", "level": "INFO", "logger": "faultline.shop", "message": "order created", "request_id": "aa965a73bedf", "event": "order_created", "order_id": 1, "product_id": 1, "quantity": 2, "total_price": 99.0} / {"ts": "2026-12-01T20:02:35.868Z", "level": "INFO", "logger": "faultline.shop", "message": "order created", "request_id": "4b1e80ea94f9", "event": "order_created", "order_id": 2, "product_id": 2, "quantity": 1, "total_price": 23.0}'
  - id: E19
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:02:26.623Z"
    quote: '{"ts": "2026-12-01T20:02:26.623Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "request_id": "144530548b5a", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 0.556, "client": "127.0.0.1:56306"}'
  - id: E20
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:03:22.867Z"
    quote: '{"ts": "2026-12-01T20:03:22.867Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "request_id": "konan-1796155402-70328", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 0.451, "client": "127.0.0.1:56354"}'
  - id: E21
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:03:22.837Z"
    quote: '{"ts": "2026-12-01T20:03:22.837Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "konan-1796155402-70322", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 7.44, "client": "127.0.0.1:56352"}'
  - id: E22
    type: metric
    source: "/metrics, request_id konan-1796155369-70235, logged 2026-12-01T20:02:49.043Z"
    quote: "process_uptime_seconds 25.47131900023669 / process_max_rss_bytes 48316416"
gaps:
  - "No telemetry predates 2026-12-01T20:02:23.578Z: one log file with no rotated backups, and all counters start with the current process. The reported onset ('within the last hour') can be neither confirmed nor refuted, and H3 stays inconclusive."
  - "When and why product 3 reached units_in_stock 0 is not observable: the surface carries no stock-change event, and the only orders in the log are for products 1 and 2 (E18)."
  - "The complaint does not name the product page. The match to /products/3 rests on it being the only failing page in telemetry."
  - "The interfaces lens was not spawned: the baseline showed only statuses 200/201/500, the chaos gauge at 0, and no change marker other than the single startup event, and the lab has no external dependency. This is an accepted blind spot."
  - "The target's source code is outside the surface contract. The mechanism rests on the stack frame the target logged (E1), not on a reading of the code."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 1316711
  wall_clock_seconds: 255
---

# Product page /products/3 returns 500: division by zero on a product with zero stock

## Summary

**Root cause identified (software defect, unhandled exception).** The product-detail
handler computes a `turnover_score` as `units_ordered / units_in_stock`. Product 3
("Unobtainium Ingot") has `units_in_stock: 0` (E8), so every request for
`/products/3` raises an unhandled `ZeroDivisionError` at `shop.py` line 64 (E1) and the
customer gets `Internal Server Error` (E9). The failure is deterministic per input: a
refresh fails again, exactly as reported.

**Impact.** All 4 user requests for `/products/3` in telemetry failed (E2–E5). Every
other user request succeeded: product pages 1 and 2 (E6, E7, E19), the product list,
health, and both orders (E12, E18). Products 4 and 5 also load (E10, E11). 2 further
500s are the investigator's own probes (E9, E21) and are not user impact.

**Confidence.** High on the mechanism: the stack frame, the zero denominator, the
controls on four other products, and the counters all agree, and an adversarial judge
validated it. **Not established: the onset.** The current process started at
20:02:23Z (E15) and no telemetry predates it, so this journal claims only "failing
since at least 20:02:30.703Z, the first `/products/3` request this process served".
Whether the page worked earlier, and whether that process start changed anything, is
unknown (H3, inconclusive).

Complaint block, as delivered by the manual trigger:

```json
{
  "source": "human",
  "fingerprint": "human-1796155360",
  "labels": { "alertname": "human-report" },
  "annotations": { "summary": "Support reports: several customers say a product page errors out with 'Internal Server Error' when they open it — started within the last hour, still happening when they refresh. Other pages load fine for them. No deploys that we know of." },
  "startsAt": "2026-12-01T20:02:40Z"
}
```

Investigation start: 2026-12-01T20:02:47Z (trigger latency 7 s). The reporter stated
no severity, so none is recorded.

## Timeline

All times UTC, 2026-12-01.

| Time | Event | Evidence |
| --- | --- | --- |
| 20:02:23.579 | `startup` event, faultline 0.1.0. The only lifecycle marker in the log, and the start of all available telemetry. | E15 |
| 20:02:25.595 – 20:02:26.623 | `/products/1` and `/products/2` return 200. | E6, E19 |
| 20:02:28.664 | Order 1 created for product 1. | E18 |
| 20:02:30.703 | First failure: `ZeroDivisionError` on the first `/products/3` request of this process, answered 500. | E1, E2 |
| 20:02:31.750 – 20:02:36.911 | Three more user requests for `/products/3`, all 500. `/products/2` returns 200 in between (20:02:33.791). | E3, E4, E5, E7 |
| 20:02:35.868 | Order 2 created for product 2. | E18 |
| 20:02:40 | Complaint raised (`startsAt` of the complaint object; not telemetry). | — |
| 20:02:48.712 | Baseline: `/health` 200, uptime 25.1 s. | E16 |
| 20:02:49.043 | Baseline metrics: 4 × 500 on the product route, 4 × `ZeroDivisionError`, chaos gauge 0. | E12, E14, E22 |
| 20:03:22.837 | Investigator probe of `/products/3` fails the same way. | E21 |
| 20:04:01 – 20:04:02 | Investigator probes: `/products/3` 500; `/products/4` and `/products/5` 200. | E9, E10, E11 |
| ~20:04:08 | Second metrics scrape: 6 × 500, 6 × `ZeroDivisionError`, uptime 104.5 s, RSS unchanged. | E13, E17 |

No configuration, deploy, flag, or chaos marker appears in the log other than the
single `startup` event.

## Investigation

- **Baseline.** `/health` green (E16) while the business surface failed: the
  healthy-monitoring trap. Metrics showed 500s only on the product-detail route and a
  single exception type (E12). The log was 25 lines, starting with the process start
  17 s before the complaint was raised.
- **Triage (one round, two lenses in parallel, each blind to the other).**
  - *software-defect*: `/products/3` fails deterministically with `ZeroDivisionError`
    at `shop.py` line 64; product 3 is the only product with zero stock; 5xx confined
    to that input.
  - *infra-process*: no anomaly in its domain. One startup, monotonic uptime, flat
    RSS, fast failures, chaos off. It flagged that telemetry cannot speak to the onset.
  - *interfaces*: not spawned (see Gaps).
- **Deep-dive.** Skipped: the triage evidence for H1 was already deterministic and
  complete. The orchestrator ran four targeted probes to hold verbatim evidence and to
  test the spread: `/products` (E8), `/products/3` (E9), and the two never-requested
  products 4 and 5 as disconfirming controls (E10, E11).
- **Judge (fresh agent, evidence only).** H1 validated, H2 invalidated, H3
  inconclusive. Its one caveat on H1, two unattributed 200s on the templated route
  label, was closed from the log: the 12 product-detail access lines are 6 × 500, all
  `/products/3` (E2–E5, E9, E21), and 6 × 200 for ids 1, 2, 2, 2, 4, 5 (E6, E19, E7,
  E20, E10, E11). No `/products/3 -> 200` line exists.
- **Conclusion.** H1 is validated and its prediction was confirmed by probing. H3's
  settling evidence lies outside the surface, so no second round could resolve it.

## Hypotheses

### H1 — unguarded division on zero stock (validated)

The logged stack ends in `get_product` at `shop.py` line 64,
`"turnover_score": units_ordered / product["units_in_stock"]`, raising
`ZeroDivisionError` (E1), on the same request id as the `/products/3` 500 (E2). The
product list shows product 3 with `units_in_stock: 0` and every other product with a
positive stock (E8). Predictions held:

- every `/products/3` request fails: 4 of 4 user requests (E2–E5) and 2 of 2
  investigator probes (E9, E21);
- every other product is served: ids 1, 2, 4, 5 return 200 (E6, E7, E19, E20, E10,
  E11). Product 4 has `price: null` and still loads, so the failure is not "any odd
  record";
- the exception counter moves one-for-one with `/products/3` requests: 4 and 4 at
  baseline (E12), 6 and 6 after exactly two investigator probes (E13).

No evidence against was found. The claim is scoped to the life of the current process
(about 105 s of telemetry).

### H2 — process instability or injected degradation (invalidated)

Every prediction failed. There is one `startup` event (E15), and uptime rises with the
wall clock, 25.1 s then 104.5 s, with no reset (E16, E22, E17). Peak RSS is identical
across scrapes (E22, E17). The chaos gauge reads 0 (E14) and the log holds no chaos or
simulated-exception event. The 500s sit on one route template only (E12, E13), and a
`/products/2` 200 lands between two `/products/3` failures (E7), so the process was
serving normally throughout.

### H3 — a restart or rollout at 20:02:23Z introduced the failure (inconclusive)

Support is temporal only: a process start (E15, E16) shortly before the complaint.
Nothing shows a predecessor process, a version change, or an earlier success for
`/products/3`; the first request for it in this process already failed (E1, E2), which
a long-standing defect predicts equally well. It cannot be invalidated either, because
no telemetry predates the start. H3 competes with H1 on the onset only, not on the
mechanism. The judge named what would settle it: one record from outside this process,
dated before 20:02:23Z, of a `GET /products/3` outcome.

## Safe next steps

Read-only suggestions; remediation is out of scope for this journal.

- Ask support which product page the customers opened, to confirm it is product 3.
- Look for any record of `GET /products/3` before 20:02:23Z outside this process
  (proxy, client, or monitoring logs). A 200 there would support H3; a 500 would
  rule it out.
- Check the process manager or host history for why the service started at 20:02:23Z,
  given "no deploys that we know of".
- Review the inventory history of product 3: when its stock reached 0 is the likely
  onset of customer impact, and it is not visible on this surface.
- Have the owning team read `get_product` at `shop.py` line 64 against zero-stock
  inputs, and check whether any other product can reach `units_in_stock: 0`. Each
  one would fail the same way.
- Watch `http_exceptions_total{type="ZeroDivisionError"}` and the 500 count on
  `/products/{product_id}` to track ongoing impact.

## Gaps

- **Onset.** Telemetry begins at 20:02:23.578Z with the current process: one log file,
  no rotated backups, counters starting from zero. "Started within the last hour"
  cannot be confirmed or refuted, and H3 stays open for the same reason.
- **Why the stock is zero.** No stock-change event exists on the surface. The two
  orders in the log are for products 1 and 2 (E18), so nothing in this window drove
  product 3 to zero.
- **Which page.** The complaint names no product. `/products/3` is the only failing
  page in telemetry, and the match rests on that.
- **Interfaces lens not spawned.** The baseline excluded its domain with evidence:
  statuses were 200/201/500 only, the chaos gauge was 0, the full 25-line log held no
  change marker besides the startup event, and the lab has no external dependency.
  It remains an accepted blind spot.
- **Source code.** Outside the surface contract. The mechanism is read from the stack
  frame the target logged, not from the code.
- **Token usage.** `usage.tokens` is null: the session cannot capture its own totals.

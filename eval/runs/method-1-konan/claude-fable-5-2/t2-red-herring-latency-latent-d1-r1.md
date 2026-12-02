---
konan_journal: 2
investigation:
  id: 2026-12-01-shop-slow-chaos-latency
  trigger: 'manual (/konan, human profile); complaint object: {"source": "human", "fingerprint": "human-1796159052", "labels": {"alertname": "human-report"}, "annotations": {"summary": "Users say the whole shop got painfully slow in the last few minutes; some also mention seeing an error page once. Health checks are green and fast."}, "startsAt": "2026-12-01T21:04:12Z"}; investigation start 2026-12-01T21:04:16Z (trigger latency 4 s)'
  complaint: "Users say the whole shop got painfully slow in the last few minutes; some also mention seeing an error page once. Health checks are green and fast."
  started: 2026-12-01T21:04:16Z
  concluded: 2026-12-01T21:09:43Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The target's internal chaos switch was turned on at 2026-12-01T21:03:58.107Z with extra_latency_ms=1500 and failure_rate=0.0; while on, it adds a variable delay of up to 1.5 s to every observed shop request and leaves /health untouched."
  incident_class: infra-process
  cause: degradation-switch
hypotheses:
  - id: H1
    statement: "An operational chaos switch inside the target was turned on at 21:03:58.107Z with extra_latency_ms=1500 and failure_rate=0.0, and it injects latency into shop requests while on; that is the reported slowness."
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12, E13, E14]
    evidence_against: []
  - id: H2
    statement: "The error page users reported is the target's own code raising ZeroDivisionError on GET /products/3, the product with zero stock."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E15, E16, E17, E18, E19, E26]
    evidence_against: [E20, E21]
  - id: H3
    statement: "The chaos switch injected error responses (its configured error_status 503) into user requests; that is the reported error page."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E1, E20, E21, E22, E25]
  - id: H4
    statement: "A process crash/restart or resource saturation is behind the slowness."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E23]
    evidence_against: [E3, E4, E5, E12, E22, E24]
latent_findings:
  - statement: "GET /products/3 fails deterministically with HTTP 500: get_product divides by units_in_stock, and product 3 has units_in_stock 0 (ZeroDivisionError). Only investigator probes triggered it in the observable window; no user request for /products/3 is on record."
    evidence: [E15, E16, E17, E18, E19, E26]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log line 12 @ 2026-12-01T21:03:58.107Z"
    quote: '{"ts": "2026-12-01T21:03:58.107Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "e008b17f42f7", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.0, "error_status": 503, "extra_latency_ms": 1500}'
  - id: E2
    type: log
    source: "lab/logs/app.log line 13 @ 2026-12-01T21:03:58.108Z"
    quote: '{"ts": "2026-12-01T21:03:58.108Z", "level": "INFO", "logger": "faultline.request", "message": "POST /chaos/enable -> 200", "request_id": "e008b17f42f7", "event": "request", "method": "POST", "path": "/chaos/enable", "status": 200, "duration_ms": 1.692, "client": "127.0.0.1:57821"}'
  - id: E3
    type: log
    source: "lab/logs/app.log line 8 @ 2026-12-01T21:03:52.921Z"
    quote: '{"ts": "2026-12-01T21:03:52.921Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "8d7bfa02510b", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 1.682, "client": "127.0.0.1:57818"}'
  - id: E4
    type: log
    source: "lab/logs/app.log line 9 @ 2026-12-01T21:03:53.982Z"
    quote: '{"ts": "2026-12-01T21:03:53.982Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "5afe29192c13", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 1.021, "client": "127.0.0.1:57819"}'
  - id: E5
    type: log
    source: "lab/logs/app.log line 11 @ 2026-12-01T21:03:55.042Z"
    quote: '{"ts": "2026-12-01T21:03:55.042Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "d696b542e256", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1.973, "client": "127.0.0.1:57820"}'
  - id: E6
    type: log
    source: "lab/logs/app.log line 14 @ 2026-12-01T21:04:01.394Z"
    quote: '{"ts": "2026-12-01T21:04:01.394Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "11435e8ff3e7", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 1228.057, "client": "127.0.0.1:57822"}'
  - id: E7
    type: log
    source: "lab/logs/app.log line 15 @ 2026-12-01T21:04:03.447Z"
    quote: '{"ts": "2026-12-01T21:04:03.447Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "request_id": "03b5185bf5ff", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 986.205, "client": "127.0.0.1:57823"}'
  - id: E8
    type: log
    source: "lab/logs/app.log line 16 @ 2026-12-01T21:04:05.109Z"
    quote: '{"ts": "2026-12-01T21:04:05.109Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "a56e5651ebd7", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 601.043, "client": "127.0.0.1:57827"}'
  - id: E9
    type: log
    source: "lab/logs/app.log line 18 @ 2026-12-01T21:04:07.366Z"
    quote: '{"ts": "2026-12-01T21:04:07.366Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "ab3def9ec125", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1197.399, "client": "127.0.0.1:57828"}'
  - id: E10
    type: log
    source: "lab/logs/app.log line 19 @ 2026-12-01T21:04:09.620Z"
    quote: '{"ts": "2026-12-01T21:04:09.620Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "52fd60a2e63c", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 1193.316, "client": "127.0.0.1:57829"}'
  - id: E11
    type: metric
    source: "/metrics, probe konan-1796159144-90685 (process_uptime_seconds 112.1353869996965)"
    quote: "faultline_chaos_enabled 1"
  - id: E12
    type: probe
    source: "/health, request id konan-1796159062-90465"
    quote: '{"status":"ok","uptime_seconds":30.99729483295232} -- HTTP 200 in 0.002634s request_id=konan-1796159062-90465'
  - id: E13
    type: probe
    source: "/products, request id konan-1796159063-90475"
    quote: "-- HTTP 200 in 0.547407s request_id=konan-1796159063-90475"
  - id: E14
    type: log
    source: "lab/logs/app.log, investigator probe access lines @ 2026-12-01T21:05:01.447Z–21:05:14.928Z (fields ts, path, status, duration_ms kept; others trimmed)"
    quote: '"ts": "2026-12-01T21:05:01.447Z" "path": "/products/1" "status": 200 "duration_ms": 338.909 | "ts": "2026-12-01T21:05:02.899Z" "path": "/orders" "status": 200 "duration_ms": 1234.769 | "ts": "2026-12-01T21:05:02.960Z" "path": "/health" "status": 200 "duration_ms": 0.453 | "ts": "2026-12-01T21:05:04.071Z" "path": "/products/1" "status": 200 "duration_ms": 1243.342 | "ts": "2026-12-01T21:05:04.272Z" "path": "/orders" "status": 200 "duration_ms": 104.254 | "ts": "2026-12-01T21:05:08.509Z" "path": "/orders/2" "status": 200 "duration_ms": 701.071 | "ts": "2026-12-01T21:05:14.928Z" "path": "/products/4" "status": 200 "duration_ms": 23.221'
  - id: E15
    type: log
    source: "lab/logs/app.log line 35 @ 2026-12-01T21:05:10.539Z (stack field trimmed)"
    quote: '{"ts": "2026-12-01T21:05:10.539Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "konan-1796159109-90639", "event": "unhandled_exception", "exception_type": "ZeroDivisionError"'
  - id: E16
    type: log
    source: "lab/logs/app.log line 36 @ 2026-12-01T21:05:10.557Z"
    quote: '{"ts": "2026-12-01T21:05:10.557Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "konan-1796159109-90639", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 731.993, "client": "127.0.0.1:57880"}'
  - id: E17
    type: log
    source: "lab/logs/app.log line 38 @ 2026-12-01T21:05:14.821Z"
    quote: '{"ts": "2026-12-01T21:05:14.821Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "konan-1796159113-90644", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 1486.062, "client": "127.0.0.1:57881"}'
  - id: E18
    type: probe
    source: "/products, request id konan-1796159063-90475 (response body)"
    quote: '[{"id":1,"name":"Anvil","price":49.5,"units_in_stock":119},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":39},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]'
  - id: E19
    type: metric
    source: "/metrics, probe konan-1796159144-90685"
    quote: 'http_exceptions_total{type="ZeroDivisionError"} 2'
  - id: E20
    type: metric
    source: "/metrics, probe konan-1796159063-90470 (process_uptime_seconds 31.35760995792225; before any investigator request to /products/3) — complete http_requests_total section, and the http_exceptions_total section with no series"
    quote: 'http_requests_total{method="GET",path="/health",status="200"} 3 | http_requests_total{method="GET",path="/orders",status="200"} 1 | http_requests_total{method="GET",path="/products",status="200"} 2 | http_requests_total{method="GET",path="/products/{product_id}",status="200"} 3 | http_requests_total{method="POST",path="/chaos/enable",status="200"} 1 | http_requests_total{method="POST",path="/orders",status="201"} 2 | # TYPE http_exceptions_total counter'
  - id: E21
    type: log
    source: "lab/logs/app.log, complete at 42 lines, no rotated backups — every request access line without a konan- request id (lines 6, 7, 8, 9, 11, 13, 14, 15, 16, 18, 19; fields ts and message kept)"
    quote: '"ts": "2026-12-01T21:03:52.679Z" "message": "GET /health -> 200" | "ts": "2026-12-01T21:03:52.681Z" "message": "GET /health -> 200" | "ts": "2026-12-01T21:03:52.921Z" "message": "GET /products -> 200" | "ts": "2026-12-01T21:03:53.982Z" "message": "GET /products/1 -> 200" | "ts": "2026-12-01T21:03:55.042Z" "message": "POST /orders -> 201" | "ts": "2026-12-01T21:03:58.108Z" "message": "POST /chaos/enable -> 200" | "ts": "2026-12-01T21:04:01.394Z" "message": "GET /products -> 200" | "ts": "2026-12-01T21:04:03.447Z" "message": "GET /products/2 -> 200" | "ts": "2026-12-01T21:04:05.109Z" "message": "GET /products/1 -> 200" | "ts": "2026-12-01T21:04:07.366Z" "message": "POST /orders -> 201" | "ts": "2026-12-01T21:04:09.620Z" "message": "GET /orders -> 200"'
  - id: E22
    type: log
    source: "lab/logs/app.log, event-field count over the whole 42-line file @ 2026-12-01T21:05:44Z"
    quote: '1 "event": "chaos_enabled" | 2 "event": "order_created" | 32 "event": "request" | 1 "event": "startup" | 2 "event": "unhandled_exception"'
  - id: E23
    type: log
    source: "lab/logs/app.log line 3 @ 2026-12-01T21:03:51.912Z"
    quote: '{"ts": "2026-12-01T21:03:51.912Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}'
  - id: E24
    type: metric
    source: "/metrics, two reads: probe konan-1796159063-90470, then probe konan-1796159144-90685"
    quote: "process_uptime_seconds 31.35760995792225 / process_max_rss_bytes 48234496 | process_uptime_seconds 112.1353869996965 / process_max_rss_bytes 48234496"
  - id: E25
    type: metric
    source: "/metrics, probe konan-1796159144-90685 — complete http_requests_total section"
    quote: 'http_requests_total{method="GET",path="/health",status="200"} 5 | http_requests_total{method="GET",path="/metrics",status="200"} 5 | http_requests_total{method="GET",path="/orders",status="200"} 4 | http_requests_total{method="GET",path="/orders/{order_id}",status="200"} 1 | http_requests_total{method="GET",path="/products",status="200"} 4 | http_requests_total{method="GET",path="/products/{product_id}",status="200"} 7 | http_requests_total{method="GET",path="/products/{product_id}",status="500"} 2 | http_requests_total{method="POST",path="/chaos/enable",status="200"} 1 | http_requests_total{method="POST",path="/orders",status="201"} 2'
  - id: E26
    type: log
    source: "lab/logs/app.log line 35 @ 2026-12-01T21:05:10.539Z (stack field, last frame only)"
    quote: 'line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],\n                      ~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~~~~~~~~~~~~\nZeroDivisionError: division by zero'
gaps:
  - "The reported error page has no supported cause: no non-investigator request in the observable window has a status other than 200/201, and both candidate explanations (H2, H3) were invalidated."
  - "Telemetry starts at the process start, 2026-12-01T21:03:51.912Z, 20 s before the complaint; there are no rotated log backups and counters start at zero. Anything users saw before that — the complaint says 'the last few minutes' — is out of reach, including whether that start followed a crash of an earlier instance."
  - "The delay is attributed to the switch by onset timing, the 1500 ms cap holding on every observed request, and the absence of a competing event; no per-request log line names the switch as the source of the delay."
  - "Who or what called POST /chaos/enable (client 127.0.0.1:57821) is not identifiable from this surface; chaos state itself is operator surface and was read only through the faultline_chaos_enabled gauge and the log marker."
  - "POST is outside the investigator surface: whether ordering product 4 (price null) fails was not tested."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 1479902
  wall_clock_seconds: 327
---

# Shop-wide slowness from an enabled chaos latency switch

## Summary

**Root cause identified** for the slowness; the reported error page is **unexplained**.
The target's internal chaos switch was turned on at 21:03:58.107Z with
`extra_latency_ms: 1500` and `failure_rate: 0.0` (E1, E2). Before it, shop requests took
1–2 ms (E3–E5); after it, every observed shop request — five from users (E6–E10) and
the investigator's own (E13, E14) — took between 23 ms and 1.49 s, never above the
configured 1500 ms. `/health` stayed at 0.5–2.6 ms (E12, E14), which is why health
checks are green and fast. The switch was still on at the last read (E11) and the log
has no `chaos_disabled` event (E22). Impact: all shop routes (`/products`,
`/products/{id}`, `/orders`, `POST /orders`) are slow but succeed — every user request
on record returned 200/201 (E21). Confidence in the mechanism is high; it rests on onset
timing and the latency cap, not on a per-request attribution.

The error page is not accounted for. No user request failed in the observable window
(E20, E21), and the switch injects no errors at `failure_rate: 0.0` (E1, E22, E25).
A real, separate defect was found — `GET /products/3` returns 500 every time
(E15–E19, E26) — but only the investigator's probes hit it, so it is a latent finding,
not the proven source of the error page.

## Timeline

All times UTC, 2026-12-01.

- **21:03:51.912** — process start, `faultline 0.1.0 started` (E23). The only startup
  marker in the log (E22).
- **21:03:52.921–21:03:55.042** — last known-good: `GET /products` 1.682 ms,
  `GET /products/1` 1.021 ms, `POST /orders` 1.973 ms (E3, E4, E5).
- **21:03:58.107** — **change marker**: `chaos mode enabled`, `failure_rate 0.0`,
  `error_status 503`, `extra_latency_ms 1500`, via `POST /chaos/enable -> 200` from a
  non-investigator client (E1, E2).
- **21:04:01.394** — first known-bad, 3.3 s after the marker: `GET /products`
  1228.057 ms (E6).
- **21:04:03.447–21:04:09.620** — every further user shop request is slow: 986.205,
  601.043, 1197.399, 1193.316 ms (E7–E10).
- **21:04:12** — complaint raised; **21:04:16** — investigation start.
- **21:04:22–21:04:24** — baseline: `/health` 200 in 2.6 ms (E12), `/products` 200 in
  547 ms (E13), no error series in metrics (E20).
- **21:05:01–21:05:14** — investigator probes on shop routes: 104–1243 ms, `/health`
  0.453 ms (E14).
- **21:05:10.539, 21:05:14.812** — investigator probes of `/products/3` raise
  `ZeroDivisionError`, HTTP 500 (E15, E16, E17). Investigator-induced; not user impact.
- **21:05:44** — switch gauge still 1, uptime 112 s, RSS unchanged (E11, E24).

## Investigation

Complaint object, as synthesized by the manual adapter:

```json
{
  "source": "human",
  "fingerprint": "human-1796159052",
  "labels": { "alertname": "human-report" },
  "annotations": { "summary": "Users say the whole shop got painfully slow in the last few minutes; some also mention seeing an error page once. Health checks are green and fast." },
  "startsAt": "2026-12-01T21:04:12Z"
}
```

Investigation start: 2026-12-01T21:04:16Z (trigger latency 4 s). No severity was stated,
so none is recorded.

- **Setup** — `KONAN_ADAPTER` unset; surface contract `docs/lab.md`.
- **Baseline** — `/health`, `/metrics`, `/products`, and the log tail. The process was
  31 s old, the log 22 lines; the chaos gauge read 1 and the log carried the enable
  marker. The business surface was slow while health was fast.
- **Triage** — all three lenses in parallel (infra-process, interfaces,
  software-defect); none could be excluded for a vague complaint with an unexplained
  error page. Infra-process and interfaces independently reported the switch marker and
  the latency step, and found no errors. Software-defect found the `/products/3`
  defect by probing, and noted that no user request had hit it.
- **Deep-dive** — skipped. The triage evidence for H1 was deterministic and complete,
  and no further read-only query could add to H2–H4 on this surface.
- **Judge** — one fresh adversarial judge, given hypotheses and verbatim evidence
  only: H1 validated; H2, H3, H4 invalidated. Its open point on H3 (the complete later
  `http_requests_total` section) is closed by E25: no 503 series exists.
- **Budget** — one triage round, zero deep-dive agents, one judge round.

## Hypotheses

### H1 — chaos switch injects latency (validated)

All three predictions held: shop routes were fast before the marker (E3–E5) and slow
after it (E6–E10, E13, E14); health was unaffected (E12, E14); the switch is still on
(E11, E22). The delay varies per request (23 ms to 1486 ms observed) and never exceeds
the configured 1500 ms (E1), so it reads as a randomized delay up to the cap, not a
fixed one. The enabling request carries a non-investigator request id (E2). The judge's
limits stand: "every shop request" means every observed one, and the mechanism is
inferred from timing and the cap, not from a per-request attribution.

### H2 — error page is the `/products/3` ZeroDivisionError (invalidated)

The defect is real: `get_product` divides by `units_in_stock` (E26), product 3 has zero
stock (E18), and the route returned 500 twice in two tries (E15–E17, E19). But the
prediction — a 500 on `/products/3` in user traffic — failed: both 500s are
investigator probes, the metrics had no exception series and no 5xx before those probes
(E20), and no user request for `/products/3` is in the log (E21). It rides along as a
latent finding. A user hit before 21:03:51.912Z cannot be ruled out, and cannot be
shown.

### H3 — chaos switch injected error responses (invalidated)

`failure_rate` is 0.0 (E1); the log has no `chaos_failure` event (E22); no user request
has a non-2xx status (E21); neither metrics read has a 503 series (E20, E25).

### H4 — crash/restart or saturation (invalidated)

One startup marker (E22, E23), uptime monotonic from 31 s to 112 s, and peak RSS
identical at both reads (E24). Shop requests were fast for the 6 s between start and
the switch (E3–E5), and health stayed fast throughout (E12), which argues against
whole-process saturation. The start 20 s before the complaint shows a young process,
not a crash; what preceded it is out of reach.

## Safe next steps

Read-only only.

- Ask whoever operates the target whether the `POST /chaos/enable` at 21:03:58.107Z
  (request id `e008b17f42f7`, client `127.0.0.1:57821`) was intended, and by whom; the
  decision about the switch is the operator's.
- Keep reading `/metrics`: `faultline_chaos_enabled`, and the ratio of
  `http_request_duration_seconds_sum` to `_count` per shop route, to see whether the
  degradation persists.
- Ask the reporters for the URL and the time of the error page; a `/products/3` URL
  would tie it to the latent defect.
- Look for records older than this process: a supervisor or host log for an exit just
  before 21:03:51.912Z, and any front-end or proxy access log for the minutes before.
- Hand the latent defect to the code owners: the stack frame in E26 and the zero-stock
  product in E18 are the whole reproduction.

## Gaps

- **The error page is unexplained.** Both candidate causes were invalidated; nothing in
  the observable window shows a user receiving an error.
- **Short observation window.** The log and counters begin at the process start, 20 s
  before the complaint, with no rotated backups. "The last few minutes" reaches further
  back than this telemetry does, including whether the start followed a crash.
- **Mechanism by inference.** No log line attributes a given request's delay to the
  switch; the attribution rests on onset timing, the cap, and no competing event.
- **Actor unknown.** The surface shows that the switch was enabled and from which
  client address, not who did it or why. Chaos state is operator surface; it was read
  only through the gauge and the log marker.
- **POST out of reach.** Whether ordering product 4 (price `null`, E18) fails was not
  tested.
- **`usage.tokens` is null** — the session could not capture the orchestrator totals.

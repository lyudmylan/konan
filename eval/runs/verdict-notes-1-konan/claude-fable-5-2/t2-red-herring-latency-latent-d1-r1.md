---
konan_journal: 2
investigation:
  id: 2026-12-09-chaos-latency-slow-shop
  trigger: manual
  complaint: "Users say the whole shop got painfully slow in the last few minutes; some also mention seeing an error page once. Health checks are green and fast."
  started: 2026-12-09T19:24:57Z
  concluded: 2026-12-09T19:27:36Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The target's internal chaos switch was enabled at 19:24:34.594Z with extra_latency_ms=1500 and failure_rate=0.0, and while it is on it adds up to 1.5 s of latency to every business route while /health stays exempt."
  incident_class: infra-process
  cause: degradation-switch
hypotheses:
  - id: H1
    statement: "An internal chaos/degradation switch was enabled at 19:24:34.594Z with extra_latency_ms=1500 and failure_rate=0.0; while on, it injects added latency into every business route (health exempt), which is the shop-wide slowness users report."
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E13]
    evidence_against: []
  - id: H2
    statement: "The error page users mention was an unhandled ZeroDivisionError in get_product (turnover_score divides by units_in_stock, which is 0 for product 3), hit by a user request."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E7, E8]
    evidence_against: [E3, E4, E9, E10]
  - id: H3
    statement: "The process was down or restarting before 19:24:28Z, and the error page was a connection failure during that downtime, or the restart itself caused the slowness."
    incident_class: infra-process
    state: inconclusive
    evidence_for: [E11, E12]
    evidence_against: [E3]
  - id: H4
    statement: "Demand exceeded capacity (CPU, memory or workers) and that produced the slowness."
    incident_class: load-saturation
    state: invalidated
    evidence_for: []
    evidence_against: [E3, E4, E6, E12, E13]
latent_findings:
  - statement: "GET /products/3 returns HTTP 500: get_product divides units_ordered by units_in_stock, which is 0 for product 3 (ZeroDivisionError at shop.py line 64). Only the investigator's probe has triggered it in this process's lifetime."
    evidence: [E7, E8, E9, E10]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:24:34.594Z"
    quote: '{"ts": "2026-12-09T19:24:34.594Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "cde99643fd33", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.0, "error_status": 503, "extra_latency_ms": 1500}'
  - id: E2
    type: metric
    source: "/metrics, scraped by konan-1796844310-45066 (19:25:10Z) and konan-1796844346-45154 (19:25:46Z), same value both times"
    quote: "faultline_chaos_enabled 1"
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:24:29.387Z to 19:24:31.527Z (every non-investigator business-route access line before E1)"
    quote: |-
      {"ts": "2026-12-09T19:24:29.387Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "137cd2d8e1a9", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 1.118, "client": "127.0.0.1:60994"}
      {"ts": "2026-12-09T19:24:30.457Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "7af0fa18cf6a", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 1.025, "client": "127.0.0.1:60997"}
      {"ts": "2026-12-09T19:24:31.527Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "53b5ac5d1008", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 2.003, "client": "127.0.0.1:60998"}
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:24:36.710Z to 19:24:44.891Z (every non-investigator business-route access line after E1)"
    quote: |-
      {"ts": "2026-12-09T19:24:36.710Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "b8c9c4f38e0d", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 48.71, "client": "127.0.0.1:61001"}
      {"ts": "2026-12-09T19:24:38.778Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "request_id": "86387a52e2a7", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 987.856, "client": "127.0.0.1:61002"}
      {"ts": "2026-12-09T19:24:40.805Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "8763827ded5f", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 948.046, "client": "127.0.0.1:61003"}
      {"ts": "2026-12-09T19:24:42.962Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "0dbd3f03829e", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1076.55, "client": "127.0.0.1:61005"}
      {"ts": "2026-12-09T19:24:44.891Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "903b16a96ecd", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 854.172, "client": "127.0.0.1:61006"}
  - id: E5
    type: probe
    source: "/products (konan-1796844326-45094), /orders (konan-1796844328-45100), /products/1 (konan-1796844329-45105), /orders/1 (konan-1796844330-45110), /products/5 (konan-1796844338-45140) — trailer lines, in that order"
    quote: |-
      -- HTTP 200 in 1.426680s request_id=konan-1796844326-45094
      -- HTTP 200 in 1.396675s request_id=konan-1796844328-45100
      -- HTTP 200 in 0.740985s request_id=konan-1796844329-45105
      -- HTTP 200 in 0.360553s request_id=konan-1796844330-45110
      -- HTTP 200 in 0.753311s request_id=konan-1796844338-45140
  - id: E6
    type: probe
    source: "/health (konan-1796844309-45061, then konan-1796844330-45115)"
    quote: |-
      {"status":"ok","uptime_seconds":40.910651500336826}
      -- HTTP 200 in 0.001454s request_id=konan-1796844309-45061
      {"status":"ok","uptime_seconds":62.18843095935881}
      -- HTTP 200 in 0.001329s request_id=konan-1796844330-45115
  - id: E7
    type: probe
    source: "/products/3 (konan-1796844337-45130)"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796844337-45130"}
      -- HTTP 500 in 0.441471s request_id=konan-1796844337-45130
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:25:38.064Z (the only unhandled_exception line; stack trimmed to its tail)"
    quote: |-
      {"ts": "2026-12-09T19:25:38.064Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "konan-1796844337-45130", "event": "unhandled_exception", "exception_type": "ZeroDivisionError"
      File "<checkout>/src/faultline/shop.py", line 64, in get_product
      "turnover_score": units_ordered / product["units_in_stock"],
      ZeroDivisionError: division by zero
  - id: E9
    type: metric
    source: "/metrics, scraped by konan-1796844310-45066 at 19:25:10Z, before the E7 probe (complete http_requests_total and http_exceptions_total sections)"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 3
      http_requests_total{method="GET",path="/orders",status="200"} 1
      http_requests_total{method="GET",path="/products",status="200"} 2
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 3
      http_requests_total{method="POST",path="/chaos/enable",status="200"} 1
      http_requests_total{method="POST",path="/orders",status="201"} 2
      # HELP http_exceptions_total Unhandled exceptions by Python class name.
      # TYPE http_exceptions_total counter
  - id: E10
    type: metric
    source: "/metrics, scraped by konan-1796844346-45154 at 19:25:46Z, after the E7 probe and the investigator's 404 probe of /products/999 (every 4xx/5xx and exception series)"
    quote: |-
      http_requests_total{method="GET",path="/products/{product_id}",status="404"} 1
      http_requests_total{method="GET",path="/products/{product_id}",status="500"} 1
      http_exceptions_total{type="ZeroDivisionError"} 1
  - id: E11
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:24:28.620Z (the only startup event; the file's first line has the same timestamp and no rotated backup exists)"
    quote: '{"ts": "2026-12-09T19:24:28.620Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"}'
  - id: E12
    type: metric
    source: "/metrics, scraped by konan-1796844310-45066 (19:25:10Z), then konan-1796844346-45154 (19:25:46Z)"
    quote: |-
      process_uptime_seconds 41.53440200025216
      process_max_rss_bytes 47775744
      process_uptime_seconds 77.8181196670048
      process_max_rss_bytes 47775744
  - id: E13
    type: log
    source: "lab/logs/app.log, whole file: event counts at 19:25:10Z, then the complete list of startup/chaos/simulated markers at 19:25:46Z"
    quote: |-
      1 chaos_enabled
      4 null
      2 order_created
      13 request
      1 startup
      ["2026-12-09T19:24:28.620Z","startup",null]
      ["2026-12-09T19:24:34.594Z","chaos_enabled","cde99643fd33"]
gaps:
  - "The error page that some users saw is unexplained: this process's telemetry holds no user request with an error status, and no client or proxy log is on the surface."
  - "Telemetry starts at 19:24:28.620Z, 29 s before the complaint, which speaks of the last few minutes: nothing before the startup line could be checked (no rotated log, no predecessor's counters)."
  - "Who or what enabled the chaos switch (request cde99643fd33) is unknown: the operator surface is out of bounds for the investigator."
  - "The injected latency varies (48.71 ms to 1.43 s observed, 1500 ms configured); that it is randomised up to the configured value is inferred, the code is not on the surface."
  - "CPU use has no metric on this surface; load-saturation was excluded from volume, RSS, onset shape and health latency only."
  - "One log tally (non-investigator requests by status) was refused by the boundary hook because its filter named the operator path; it was not retried, and the same facts were read from the access-line listing (E3, E4, E9)."
  - "POST routes cannot be probed (GET-only surface), so order creation was observed only through user traffic."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 735973
  wall_clock_seconds: 159
---

# Shop-wide slowness from an enabled chaos latency switch

## Summary

**Root cause identified.** The target's internal chaos switch was turned on at
19:24:34.594Z with `extra_latency_ms: 1500` and `failure_rate: 0.0` (E1), and it is still
on (E2, E13). Since that marker every business route answers in roughly 0.05–1.4 s
instead of 1–2 ms (E3 vs E4, E5), while `/health` still answers in about 1.4 ms (E6) —
which is why health checks stay green and fast. Impact: all five user business requests
after the marker were slowed, none failed (E4). Confidence in the slowness mechanism is
high: sharp onset at the marker, all routes, prediction confirmed by probes, and the
judge validated it.

The **error page is not explained**. No user request in this process's lifetime got an
error status (E3, E4, E9). A real defect exists that produces an error page —
`GET /products/3` raises `ZeroDivisionError` (E7, E8) — but only the investigator's probe
has hit it, so it is a latent finding, not the incident.

## Timeline

- 19:24:28.620Z — process starts, `faultline 0.2.0 started` (E11). No telemetry exists
  before this line.
- 19:24:29.387Z–19:24:31.527Z — user business requests take 1.0–2.0 ms, all 200/201 (E3).
- **19:24:34.594Z — change marker: `chaos mode enabled`, `failure_rate` 0.0,
  `extra_latency_ms` 1500, request `cde99643fd33` (E1).**
- 19:24:36.710Z–19:24:44.891Z — user business requests take 48.71–1076.55 ms, all
  200/201 (E4).
- 19:24:57Z — complaint received; investigation starts.
- 19:25:09Z–19:25:10Z — `/health` 200 in 1.5 ms (E6); `faultline_chaos_enabled 1` (E2);
  no error status and no exception series in the counters (E9).
- 19:25:26Z–19:25:38Z — investigator probes of five business routes take 0.36–1.43 s
  (E5); `/health` 200 in 1.3 ms (E6).
- 19:25:38.064Z — investigator probe of `/products/3` raises `ZeroDivisionError`, HTTP 500
  (E7, E8) — investigator-triggered, latent.
- 19:25:46Z — gauge still 1 (E2); no `chaos_disabled` marker in the log (E13); RSS
  unchanged (E12).

## Investigation

Complaint object, as built by the manual trigger:

```yaml
source: human
fingerprint: human-1796844297
labels:
  alertname: human-report
annotations:
  summary: "Users say the whole shop got painfully slow in the last few minutes; some also mention seeing an error page once. Health checks are green and fast."
startsAt: 2026-12-09T19:24:57Z
investigation_start: 2026-12-09T19:24:57Z   # trigger latency: 0 s
```

`KONAN_ADAPTER` was unset, so the surface contract is `docs/lab.md`.

**Baseline.** `/health` 200 in 1.5 ms, uptime 41 s (E6). Metrics: no error status, no
exception series, chaos gauge 1 (E2, E9). Log: 21 lines, one startup, one
`chaos_enabled` (E13). Normal, from the pre-marker requests: business routes in 1–2 ms
(E3).

**Triage (one sweep by the orchestrator).**

- *Infra and process:* one startup at 19:24:28.620Z, no restart loop (E11, E13); RSS
  flat at 47775744 (E12); the chaos switch is on (E1, E2); latency steps up at the
  marker (E3, E4). Anomaly: the switch.
- *Interfaces:* the change marker E1 sits between the last fast and the first slow
  request. No 502/503/504, no `chaos_failure` (E9, E13). The lab has no external party.
  No anomaly beyond the marker, which is an internal switch.
- *Software defect:* no exception before the investigator's probes (E9). Probes of the
  product ids from the list found one deterministic failure, `/products/3` → 500
  `ZeroDivisionError` (E7, E8); `/products/4`, `/products/5` answered 200 and
  `/products/999` 404. No user request hit the defect.

**Deep-dive.** None: the triage evidence for H1 was complete, and its prediction was
already confirmed by probes (E5, E6).

**Judge (round 1).** H1 validated (for the slowness only). H2 invalidated as the cause
of the error page; the defect itself is real. H3 inconclusive: restart-caused slowness
is refuted by E3, earlier downtime is untestable. H4 invalidated. The judge noted that
the error page is explained by no validated hypothesis. One round; no lenses were
started.

## Hypotheses

### H1 — chaos latency switch (validated, root cause)

The marker E1 gives the configuration; the gauge E2 and the absence of a
`chaos_disabled` marker (E13) show it is still on. Before the marker, business requests
took 1.0–2.0 ms (E3); after it, 48.71–1076.55 ms on `/products`, `/products/{id}`,
`GET /orders` and `POST /orders` (E4), and the investigator's probes took 0.36–1.43 s
(E5). `/health` is not slowed (E6). `failure_rate` 0.0 and zero `chaos_failure` events
match the absence of injected errors. No observed latency exceeds the configured
1500 ms. The sample is small (three requests before, five after), but the step is
roughly 500–1000 times.

### H2 — ZeroDivisionError seen by a user (invalidated)

The defect reproduces: `/products/3` has `units_in_stock` 0 and `get_product` divides by
it (E7, E8). But the exception counter had no series before the investigator's probe
(E9) and reads exactly 1 after it (E10), the only `unhandled_exception` line carries
the investigator's request id (E8), and every user request is 200/201 (E3, E4). The
complaint also arrived about 40 s before that probe. Recorded as a latent finding.

### H3 — downtime or restart before 19:24:28Z (inconclusive)

The process was 29 s old when the complaint arrived (E11, E12), while the complaint
speaks of minutes, so users may have met something before this process. The surface
holds nothing from that time. The half "the restart caused the slowness" is refuted:
requests right after startup took 1–2 ms (E3) and the step is at the chaos marker.
What would settle it: a supervisor, client or proxy record of the time before
19:24:28.620Z.

### H4 — load saturation (invalidated)

13 requests in about 41 s (E13), RSS identical across scrapes (E12), a sharp step at
the marker instead of gradual decay (E3, E4), and `/health` at 1.4 ms on the same
process (E6).

## Safe next steps

- Read the operator-side record of request `cde99643fd33` (`POST /chaos/enable` at
  19:24:34.595Z, client `127.0.0.1:61000`) to learn who enabled the switch and whether
  it was intended.
- Watch `faultline_chaos_enabled` and the log for a `chaos_disabled` marker, and compare
  `duration_ms` of business routes before and after it.
- Look in client- or proxy-side logs for the user-facing error page, with its timestamp
  and status: it decides between a client timeout on a slowed request, a failure before
  19:24:28Z, and something else.
- Read `shop.py` line 64 (`turnover_score`) against products with `units_in_stock` 0;
  check access logs over a longer window for `GET /products/3`.

## Gaps

- **The error page.** No user request with an error status exists in this process's
  telemetry, and the surface has no client or proxy log. Candidates, none evidenced: a
  client-side timeout page on a slowed request, a connection failure before startup, a
  500 from a predecessor process.
- **Before 19:24:28.620Z.** The log starts with the startup line, there is no rotated
  backup, and counters start at zero. The "last few minutes" of the complaint are
  mostly outside the telemetry.
- **Who enabled the switch.** The operator surface is out of bounds for the
  investigator; only the marker and its request id are visible.
- **Latency shape.** That the injected delay is randomised up to 1500 ms is inferred
  from the observed spread; the code is not on the surface.
- **CPU.** No metric; saturation was excluded indirectly.
- **A refused command.** One log tally was refused by the boundary hook because its
  filter text named the operator path. It was not retried; the access-line listing
  gave the same facts.
- **POST routes.** The surface is GET-only, so order creation was seen only through
  user traffic.
- **Tokens.** `usage.tokens` is null: the session could not capture the orchestrator
  totals.

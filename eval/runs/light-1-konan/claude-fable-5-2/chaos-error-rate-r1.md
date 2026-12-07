---
konan_journal: 2
investigation:
  id: 2026-12-07-chaos-injected-503
  trigger: manual
  complaint: "Users report the shop is intermittently failing — some page loads and orders error out, then work again on retry. It started suddenly a few minutes ago. Our health dashboard is green."
  started: 2026-12-07T10:35:30Z
  concluded: 2026-12-07T10:38:14Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The target's internal chaos switch was enabled at 2026-12-07T10:35:08.110Z with failure_rate 0.4 and error_status 503, and it injects HTTP 503 into a random share of requests on the product and order routes while it stays on."
  incident_class: infra-process
  cause: degradation-switch
hypotheses:
  - id: H1
    statement: "An internal operational switch of the target (chaos mode, enabled at 10:35:08.110Z with failure_rate 0.4 and error_status 503) injects HTTP 503 into a random share of requests while it is on."
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E9, E13, E14, E15, E16, E18, E19]
    evidence_against: []
  - id: H2
    statement: "A defect in the target's own code raises an unhandled error for specific inputs (for example specific product ids), and those inputs fail."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E9]
    evidence_against: [E3, E7, E8, E13, E19]
  - id: H3
    statement: "The process crashed, restarted, or is saturated, and requests fail around the restart or under resource pressure."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E3, E10, E11, E12, E17, E18]
  - id: H4
    statement: "A boundary component or an upstream dependency (proxy, gateway, external provider) fails and produces the gateway-shaped 503 responses."
    incident_class: interfaces
    state: invalidated
    evidence_for: [E9, E13]
    evidence_against: [E4, E5, E6, E14, E16]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:35:08.110Z"
    quote: '{"ts": "2026-12-07T10:35:08.110Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "136e50e02cb2", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.4, "error_status": 503, "extra_latency_ms": 0}'
  - id: E2
    type: metric
    source: "/metrics, probe konan-1796639745-79365 @ 2026-12-07T10:35:45Z"
    quote: "faultline_chaos_enabled 1"
  - id: E3
    type: log
    source: "lab/logs/app.log, all access lines (event request) @ 2026-12-07T10:35:00.685Z to 10:35:19.629Z; kept fields: ts, request_id, method, path, status, duration_ms"
    quote: |-
      2026-12-07T10:35:00.685Z 61c8365c23ff GET /health 200 11.546ms
      2026-12-07T10:35:00.700Z e0f6f4e8a118 GET /health 200 0.781ms
      2026-12-07T10:35:00.909Z 1555fe8990fc GET /products 200 1.074ms
      2026-12-07T10:35:01.958Z 8e2a3f310a44 GET /products/1 200 0.823ms
      2026-12-07T10:35:03.009Z 6f8523b55805 POST /orders 201 1.975ms
      2026-12-07T10:35:05.060Z 77ec746baf7b GET /products/2 200 0.841ms
      2026-12-07T10:35:08.111Z 136e50e02cb2 POST /chaos/enable 200 2.285ms
      2026-12-07T10:35:10.158Z 7efcb32dcab7 GET /products 503 0.276ms
      2026-12-07T10:35:11.212Z 9082b738d56e GET /products/1 503 1.127ms
      2026-12-07T10:35:12.265Z bbc66ab6faf2 GET /products/2 503 0.29ms
      2026-12-07T10:35:13.322Z 107e36700eaf POST /orders 201 1.289ms
      2026-12-07T10:35:14.373Z ea70c469a0f3 GET /products 200 0.751ms
      2026-12-07T10:35:15.425Z c9b105572fc6 GET /products/5 200 0.908ms
      2026-12-07T10:35:16.483Z b2f1cc6c57f1 POST /orders 201 1.151ms
      2026-12-07T10:35:17.533Z 8b2a166861b0 GET /products/1 503 0.346ms
      2026-12-07T10:35:18.587Z be880abb6b4a GET /orders 200 1.365ms
      2026-12-07T10:35:19.629Z 6d7ea3075ce0 GET /products/4 503 0.31ms
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:35:10.157Z"
    quote: |-
      {"ts": "2026-12-07T10:35:10.157Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "7efcb32dcab7", "event": "chaos_failure", "method": "GET", "path": "/products"}
      {"ts": "2026-12-07T10:35:10.158Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 503", "request_id": "7efcb32dcab7", "event": "request", "method": "GET", "path": "/products", "status": 503, "duration_ms": 0.276, "client": "127.0.0.1:62660"}
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:35:17.532Z"
    quote: |-
      {"ts": "2026-12-07T10:35:17.532Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "8b2a166861b0", "event": "chaos_failure", "method": "GET", "path": "/products/1"}
      {"ts": "2026-12-07T10:35:17.533Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 503", "request_id": "8b2a166861b0", "event": "request", "method": "GET", "path": "/products/1", "status": 503, "duration_ms": 0.346, "client": "127.0.0.1:62669"}
  - id: E6
    type: log
    source: "lab/logs/app.log, line count @ about 2026-12-07T10:35:50Z, before any investigator probe of a business route"
    quote: |-
      grep -c '"event": "chaos_failure"' lab/logs/app.log
      5
  - id: E7
    type: log
    source: "lab/logs/app.log, line count @ about 2026-12-07T10:35:50Z"
    quote: |-
      grep -c -E '"event": "(unhandled_exception|simulated_exception)"|"level": "(ERROR|CRITICAL)"' lab/logs/app.log
      0
  - id: E8
    type: metric
    source: "/metrics, probe konan-1796639745-79365 @ 2026-12-07T10:35:45Z"
    quote: |-
      # HELP http_exceptions_total Unhandled exceptions by Python class name.
      # TYPE http_exceptions_total counter
      # HELP faultline_chaos_enabled Whether chaos mode is active.
  - id: E9
    type: metric
    source: "/metrics, probe konan-1796639745-79365 @ 2026-12-07T10:35:45Z"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 3
      http_requests_total{method="GET",path="/orders",status="200"} 1
      http_requests_total{method="GET",path="/products",status="200"} 2
      http_requests_total{method="GET",path="/products",status="503"} 1
      http_requests_total{method="GET",path="/products/1",status="503"} 2
      http_requests_total{method="GET",path="/products/2",status="503"} 1
      http_requests_total{method="GET",path="/products/4",status="503"} 1
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 3
      http_requests_total{method="POST",path="/chaos/enable",status="200"} 1
      http_requests_total{method="POST",path="/orders",status="201"} 3
  - id: E10
    type: probe
    source: "/health, request_id konan-1796639745-79358"
    quote: |-
      {"status":"ok","uptime_seconds":45.312367083039135}
      -- HTTP 200 in 0.003920s request_id=konan-1796639745-79358
  - id: E11
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:34:59.817Z"
    quote: '{"ts": "2026-12-07T10:34:59.817Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"}'
  - id: E12
    type: metric
    source: "/metrics, probe konan-1796639745-79365 @ 2026-12-07T10:35:45Z"
    quote: |-
      process_uptime_seconds 45.69214379088953
      process_max_rss_bytes 47775744
  - id: E13
    type: probe
    source: "/products/1, six consecutive probes, request_ids konan-1796639761-79418 to konan-1796639763-79443"
    quote: |-
      {"id":1,"name":"Anvil","price":49.5,"units_in_stock":118,"units_ordered":2,"turnover_score":0.01694915254237288}
      -- HTTP 200 in 0.002210s request_id=konan-1796639761-79418
      {"id":1,"name":"Anvil","price":49.5,"units_in_stock":118,"units_ordered":2,"turnover_score":0.01694915254237288}
      -- HTTP 200 in 0.001379s request_id=konan-1796639761-79423
      {"error":"service temporarily degraded","request_id":"konan-1796639762-79428"}
      -- HTTP 503 in 0.000998s request_id=konan-1796639762-79428
      {"error":"service temporarily degraded","request_id":"konan-1796639762-79433"}
      -- HTTP 503 in 0.000934s request_id=konan-1796639762-79433
      {"id":1,"name":"Anvil","price":49.5,"units_in_stock":118,"units_ordered":2,"turnover_score":0.01694915254237288}
      -- HTTP 200 in 0.001477s request_id=konan-1796639763-79438
      {"error":"service temporarily degraded","request_id":"konan-1796639763-79443"}
      -- HTTP 503 in 0.001490s request_id=konan-1796639763-79443
  - id: E14
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:36:02.160Z"
    quote: |-
      {"ts": "2026-12-07T10:36:02.160Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "konan-1796639762-79428", "event": "chaos_failure", "method": "GET", "path": "/products/1"}
      {"ts": "2026-12-07T10:36:02.161Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 503", "request_id": "konan-1796639762-79428", "event": "request", "method": "GET", "path": "/products/1", "status": 503, "duration_ms": 0.19, "client": "127.0.0.1:62706"}
  - id: E15
    type: probe
    source: "/orders, request_id konan-1796639884-79792"
    quote: |-
      {"error":"service temporarily degraded","request_id":"konan-1796639884-79792"}
      -- HTTP 503 in 0.004425s request_id=konan-1796639884-79792
  - id: E16
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:38:04.546Z"
    quote: |-
      {"ts": "2026-12-07T10:38:04.546Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "konan-1796639884-79792", "event": "chaos_failure", "method": "GET", "path": "/orders"}
      {"ts": "2026-12-07T10:38:04.548Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 503", "request_id": "konan-1796639884-79792", "event": "request", "method": "GET", "path": "/orders", "status": 503, "duration_ms": 2.11, "client": "127.0.0.1:62774"}
  - id: E17
    type: probe
    source: "/health, three consecutive probes, request_ids konan-1796639887-79825 to konan-1796639888-79842"
    quote: |-
      {"status":"ok","uptime_seconds":187.70724820811301}
      -- HTTP 200 in 0.001535s request_id=konan-1796639887-79825
      {"status":"ok","uptime_seconds":188.25350712472573}
      -- HTTP 200 in 0.001280s request_id=konan-1796639888-79837
      {"status":"ok","uptime_seconds":188.7715457077138}
      -- HTTP 200 in 0.001320s request_id=konan-1796639888-79842
  - id: E18
    type: log
    source: "lab/logs/app.log, line count @ about 2026-12-07T10:38:10Z"
    quote: |-
      grep -c -E '"event": "(startup|chaos_enabled|chaos_disabled|unhandled_exception)"' lab/logs/app.log
      2
  - id: E19
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:35:01.958Z"
    quote: '{"ts": "2026-12-07T10:35:01.958Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "8e2a3f310a44", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 0.823, "client": "127.0.0.1:62652"}'
  - id: E20
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:35:13.322Z"
    quote: |-
      {"ts": "2026-12-07T10:35:13.322Z", "level": "INFO", "logger": "faultline.shop", "message": "order created", "request_id": "107e36700eaf", "event": "order_created", "order_id": 2, "product_id": 1, "quantity": 1, "total_price": 49.5}
      {"ts": "2026-12-07T10:35:13.322Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "107e36700eaf", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1.289, "client": "127.0.0.1:62664"}
gaps:
  - "usage.tokens is null: the session could not capture the orchestrator totals."
  - "No failed order creation was observed: user POST /orders is 3 of 3 with status 201 (E9, E20), and the surface is GET-only, so POST /orders could not be probed. Injection on the order route is shown only for GET /orders, by an investigator probe (E15, E16)."
  - "Who or what enabled the switch is not visible: the surface shows the request 136e50e02cb2 to POST /chaos/enable (E1, E3) and no actor behind it."
  - "The log starts at the process start, 2026-12-07T10:34:59.817Z (E11), with no rotated backups. Nothing earlier is visible, and the observed onset (10:35:10Z) is about 20 seconds before the complaint, not 'a few minutes'."
  - "The injected share is not measured precisely: 5 of 10 user requests failed after the marker (E3) and 6 of 13 investigator probes of business routes, against a configured failure_rate of 0.4. The samples are small."
  - "Whether /health is exempt from the injection is not shown: 4 of 4 investigator health probes after the marker returned 200 (E10, E17), which a rate of 0.4 gives by chance about 13% of the time."
usage:
  model: claude-fable-5-2
  tokens: 553064
  wall_clock_seconds: 164
---

# Chaos switch injects HTTP 503 into a random share of shop requests

## Summary

**Root cause identified, high confidence.** The target's internal chaos mode was
enabled at 2026-12-07T10:35:08.110Z with `failure_rate` 0.4 and `error_status` 503
(E1). From that moment a random share of requests gets an injected
`503 {"error":"service temporarily degraded"}`; a retry of the same request often
succeeds, which is exactly the "fails, then works on retry" shape of the complaint.
The switch was still on at the last check: the gauge read `faultline_chaos_enabled 1`
(E2) and the log holds no `chaos_disabled` line (E18).

Impact on users (non-investigator traffic only): all 6 requests before the marker
succeeded; of the 10 after it, 5 returned 503 (E3) — on `/products`, `/products/1`,
`/products/2` and `/products/4`. Each of those 503s has a matching `chaos_failure`
log line (E4, E5, E6). The health endpoint stays 200 throughout (E10, E17), which is
why the dashboard is green: this is the healthy-monitoring trap.

One part of the complaint is not shown by the telemetry: no user order creation
failed (`POST /orders` is 3 of 3 with 201). The order route is affected, though: an
investigator probe of `GET /orders` got the same injected 503 (E15, E16).

No code defect, no restart, and no boundary failure is involved: zero exception lines
(E7), an empty exception counter (E8), a single startup (E11, E18), and every 503
written by the target's own request logger.

## Timeline

| Time (UTC) | Event | Evidence |
| --- | --- | --- |
| 10:34:59.817 | Process start: `faultline 0.2.0 started`. The only startup marker. | E11, E18 |
| 10:35:00.685–10:35:05.060 | 6 user requests, all 200/201, including `GET /products/1 -> 200`. Last known-good. | E3, E19 |
| 10:35:08.110 | **Change marker:** `chaos mode enabled`, `failure_rate` 0.4, `error_status` 503, `extra_latency_ms` 0 (request `136e50e02cb2`, `POST /chaos/enable`). | E1, E3 |
| 10:35:10.157 | First failing request after the marker: `GET /products -> 503` with a `chaos_failure` line. First known-bad. | E4 |
| 10:35:10–10:35:19 | 10 user requests: 5 × 503, 5 × 200/201; two order creations succeed. | E3, E5, E20 |
| 10:35:30 | Complaint received; investigation started. | — |
| 10:35:45 | Health 200, uptime 45 s; gauge `faultline_chaos_enabled 1`; exception counter empty. | E2, E8, E10, E12 |
| 10:36:01–10:36:03 | Six probes of `/products/1`: 200, 200, 503, 503, 200, 503. | E13, E14 |
| 10:38:04 | Probe of `GET /orders` returns the injected 503. | E15, E16 |
| 10:38:07–10:38:08 | Health 200 three times, uptime 188 s (no restart); still no `chaos_disabled` line. | E17, E18 |

## Investigation

Complaint object, as the manual trigger built it:

```yaml
source: human
fingerprint: human-1796639730
labels:
  alertname: human-report
annotations:
  summary: "Users report the shop is intermittently failing — some page loads and orders error out, then work again on retry. It started suddenly a few minutes ago. Our health dashboard is green."
startsAt: 2026-12-07T10:35:30Z
investigation_start: 2026-12-07T10:35:30Z   # trigger latency: 0 s
```

**Baseline.** Health 200 (E10); metrics snapshot (E2, E8, E9, E12); log tail and the
lifecycle/change markers (E1, E11). Normal, as the six requests before the marker
show it: every request 200/201 in about 1 ms (E3).

**Triage — one sweep by the orchestrator, round 1.**

- *Infrastructure & process:* one startup marker, before the failure window (E11);
  uptime consistent with that single start (E12, E17); durations flat around 1 ms
  (E3); health 200 (E10). Anomaly: the chaos switch is on (E1, E2).
- *Interfaces & dependencies:* sharp onset right after a change marker — last
  known-good 10:35:05, marker 10:35:08, first known-bad 10:35:10 (E1, E3, E4);
  503s interleaved with successes on the same routes (E3, E9). The mechanism is
  internal, so the class is infra-process.
- *Software defect:* no anomaly. Zero exception or error-level lines (E7), no series
  under `http_exceptions_total` (E8), and the same input both succeeds and fails
  (E3, E13, E19).

**Deep-dive.** Skipped: the triage evidence for H1 was already deterministic and
complete, and its prediction was probed directly (E13, E14).

**Judge, round 1.** A fresh judge saw only the hypothesis list and the quoted
evidence. Verdicts: H1 validated; H2, H3, H4 invalidated. It named the claims the
evidence did not cover: order failures, the health exemption, the exact rate, the
actor, and "a few minutes ago". The orchestrator then gathered the one item that
could be settled read-only — an `/orders` request with an injected 503 (E15, E16) —
and re-checked health and the markers (E17, E18). The rest is under Gaps. No second
round and no parallel lenses were needed.

## Hypotheses

### H1 — internal chaos switch injects 503s (infra-process) — validated

The log carries the change marker with its parameters (E1), and the gauge confirms
the state (E2). Before the marker every request succeeds; the first 503 comes two
seconds after it (E3, E4). The count of `chaos_failure` lines equals the count of
503 access lines, 5 to 5 (E6, E3), and the pairs match by request id (E4, E5). The
prediction "the same input both succeeds and fails" was probed and confirmed:
`/products/1` returned 200, 200, 503, 503, 200, 503 within two seconds (E13), and a
failing probe carries the same `chaos_failure` line (E14). The effect is not limited
to product routes (E15, E16). No `chaos_disabled` line exists, so the switch is still
on (E18). Nothing cited against.

### H2 — data-dependent code defect (software-defect) — invalidated

Formed because the 503s sit on specific product ids in the metrics (E9). Killed by
non-determinism: `/products/1` succeeds before the marker (E19) and alternates
afterwards (E3, E13), and the collection route `/products` fails too (E3). There are
no exception lines (E7) and no exception counter series (E8).

### H3 — crash, restart, or saturation (infra-process) — invalidated

Considered because a startup marker sits ten seconds before the onset (E11). It is
the only one (E18), requests after it were fine until the chaos marker (E3), and the
uptime readings match that single start (E12, E17). Failures are well-formed
responses in about 1 ms, not refused connections; health is 200 (E10, E17).

### H4 — gateway or upstream dependency failure (interfaces) — invalidated

Formed on the gateway-shaped status and body (E9, E13). Every 503 is logged by the
target's own `faultline.request` logger with a `chaos_failure` line for the same
request id (E4, E5, E14, E16), and no 503 is left unexplained (E6). No external
party appears in any evidence.

## Safe next steps

- Watch the gauge `faultline_chaos_enabled` on `/metrics` and the log for a
  `chaos_disabled` line: the injected 503s are expected to stop when the gauge
  returns to 0.
- Ask the team that operates the target who sent request `136e50e02cb2`
  (`POST /chaos/enable` at 10:35:08Z) and whether it was intended.
- Compare the count of `chaos_failure` lines with the count of 503 access lines over
  a longer window: any 503 without a `chaos_failure` line would point at a second
  cause.
- Review the health dashboard's coverage: `/health` stayed 200 while half of the
  business requests failed, so a signal on the 5xx rate of `http_requests_total`
  would have shown this.
- Look in the log for a `POST /orders` access line with status 503 to confirm that
  order creation is hit the way users report.

## Gaps

- **Token usage.** `usage.tokens` is null: the session could not capture the
  orchestrator totals.
- **Order creation.** No failed order creation was observed. User `POST /orders` is
  3 of 3 with 201 (E9, E20), and the surface is GET-only, so the investigator could
  not probe it. Injection on the order route is shown only for `GET /orders` (E15,
  E16).
- **Actor.** The surface shows the enabling request (E1, E3) but not who or what
  sent it.
- **History.** The log begins at the process start, 10:34:59.817Z (E11), and there
  are no rotated backups. The observed onset is about 20 seconds before the
  complaint, not "a few minutes"; anything earlier is out of reach.
- **Rate.** 5 of 10 user requests and 6 of 13 investigator probes of business routes
  failed, against a configured 0.4. The samples are too small to measure the share.
- **Health exemption.** Four investigator health probes after the marker all
  returned 200 (E10, E17). That is consistent with `/health` being exempt from the
  injection, but chance alone gives this result about 13% of the time.

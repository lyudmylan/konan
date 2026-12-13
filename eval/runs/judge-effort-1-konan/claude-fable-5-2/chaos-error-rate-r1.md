---
konan_journal: 2
investigation:
  id: 2026-12-09-chaos-switch-503
  trigger: "manual (human report; fingerprint human-1796837337; labels.alertname human-report; no severity stated; startsAt 2026-12-09T17:28:57Z; investigation start 2026-12-09T17:28:58Z; trigger latency 1 s)"
  complaint: "Users report the shop is intermittently failing — some page loads and orders error out, then work again on retry. It started suddenly a few minutes ago. Our health dashboard is green."
  started: 2026-12-09T17:28:58Z
  concluded: 2026-12-09T17:31:52Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The target's internal chaos switch was turned on at 17:28:32.188Z with failure_rate 0.4 and error_status 503, and while it is on it injects 503 responses into a random share of business requests, while /health keeps answering 200."
  incident_class: infra-process
  cause: degradation-switch
hypotheses:
  - id: H1
    statement: "An internal chaos switch of the target was turned on at 17:28:32.188Z (failure_rate 0.4, error_status 503); while on, it injects 503 into a random share of business requests (product pages, order list, order creation), and the health endpoint keeps answering 200."
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E9, E10, E13, E14, E16, E17, E18, E20, E21, E22, E23, E25]
    evidence_against: []
  - id: H2
    statement: "The target's own code raises an unhandled exception for specific inputs (a specific product or order payload), and those requests fail."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E10]
    evidence_against: [E8, E9, E11, E12, E15, E16]
  - id: H3
    statement: "The process crashed or restarted, and requests fail around the restart."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E19]
    evidence_against: [E3, E7, E17, E18, E23, E24]
  - id: H4
    statement: "A proxy tier or an upstream dependency fails, and the target returns gateway-shaped 503."
    incident_class: interfaces
    state: invalidated
    evidence_for: [E10]
    evidence_against: [E1, E4, E6, E7, E14]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:28:32.188Z"
    quote: '{"ts": "2026-12-09T17:28:32.188Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "5e8b4ebe8287", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.4, "error_status": 503, "extra_latency_ms": 0}'
  - id: E2
    type: metric
    source: "/metrics, probe request_id=konan-1796837351-37251 (HTTP 200)"
    quote: "faultline_chaos_enabled 1"
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:28:29.130Z"
    quote: '{"ts": "2026-12-09T17:28:29.130Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "request_id": "b102faf629f0", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 0.672, "client": "127.0.0.1:57743"}'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:28:34.241Z"
    quote: '{"ts": "2026-12-09T17:28:34.241Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "add3ba77bf50", "event": "chaos_failure", "method": "GET", "path": "/products"}'
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:28:34.241Z"
    quote: '{"ts": "2026-12-09T17:28:34.241Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 503", "request_id": "add3ba77bf50", "event": "request", "method": "GET", "path": "/products", "status": 503, "duration_ms": 0.293, "client": "127.0.0.1:57747"}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:28:40.558Z"
    quote: '{"ts": "2026-12-09T17:28:40.558Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "4b3713a7aefe", "event": "chaos_failure", "method": "POST", "path": "/orders"}'
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:28:40.558Z"
    quote: '{"ts": "2026-12-09T17:28:40.558Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 503", "request_id": "4b3713a7aefe", "event": "request", "method": "POST", "path": "/orders", "status": 503, "duration_ms": 0.277, "client": "127.0.0.1:57754"}'
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:28:26.017Z"
    quote: '{"ts": "2026-12-09T17:28:26.017Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "34ad875e46fd", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 0.892, "client": "127.0.0.1:57740"}'
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:28:41.614Z"
    quote: '{"ts": "2026-12-09T17:28:41.614Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 503", "request_id": "c55e74f3b80e", "event": "request", "method": "GET", "path": "/products/1", "status": 503, "duration_ms": 0.272, "client": "127.0.0.1:57755"}'
  - id: E10
    type: metric
    source: "/metrics, probe request_id=konan-1796837351-37251 (HTTP 200)"
    quote: |-
      http_requests_total{method="GET",path="/products",status="503"} 1
      http_requests_total{method="GET",path="/products/1",status="503"} 2
      http_requests_total{method="GET",path="/products/2",status="503"} 1
      http_requests_total{method="POST",path="/orders",status="503"} 1
  - id: E11
    type: metric
    source: "/metrics, probe request_id=konan-1796837351-37251 (HTTP 200); the counter has no series"
    quote: |-
      # HELP http_exceptions_total Unhandled exceptions by Python class name.
      # TYPE http_exceptions_total counter
      # HELP faultline_chaos_enabled Whether chaos mode is active.
  - id: E12
    type: log
    source: "lab/logs/app.log, whole file @ about 2026-12-09T17:29:35Z; count of lines that match \"event\": \"unhandled_exception\", \"stack\" or \"level\": \"ERROR\" (grep -c -E)"
    quote: "0"
  - id: E13
    type: probe
    source: "/products, request_id=konan-1796837364-37278"
    quote: '{"error":"service temporarily degraded","request_id":"konan-1796837364-37278"} -- HTTP 503 in 0.001290s request_id=konan-1796837364-37278'
  - id: E14
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:29:24.565Z"
    quote: '{"ts": "2026-12-09T17:29:24.565Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "konan-1796837364-37278", "event": "chaos_failure", "method": "GET", "path": "/products"}'
  - id: E15
    type: probe
    source: "/products/1, request_id=konan-1796837366-37294"
    quote: '{"id":1,"name":"Anvil","price":49.5,"units_in_stock":118,"units_ordered":2,"turnover_score":0.01694915254237288} -- HTTP 200 in 0.001570s request_id=konan-1796837366-37294'
  - id: E16
    type: probe
    source: "/products/1, request_id=konan-1796837366-37299"
    quote: '{"error":"service temporarily degraded","request_id":"konan-1796837366-37299"} -- HTTP 503 in 0.000968s request_id=konan-1796837366-37299'
  - id: E17
    type: probe
    source: "/health, request_id=konan-1796837350-37246 (first of 10 health probes after the marker, all HTTP 200)"
    quote: '{"status":"ok","uptime_seconds":46.63969991682097} -- HTTP 200 in 0.010069s request_id=konan-1796837350-37246'
  - id: E18
    type: probe
    source: "/health, request_id=konan-1796837391-37387 (last of 10 health probes after the marker, all HTTP 200)"
    quote: '{"status":"ok","uptime_seconds":87.58229345874861} -- HTTP 200 in 0.001581s request_id=konan-1796837391-37387'
  - id: E19
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:28:24.190Z"
    quote: '{"ts": "2026-12-09T17:28:24.190Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"}'
  - id: E20
    type: log
    source: "lab/logs/app.log, whole file @ about 2026-12-09T17:30:55Z; count of lines with \"event\": \"chaos_failure\" (grep -c)"
    quote: "10"
  - id: E21
    type: log
    source: "lab/logs/app.log, whole file @ about 2026-12-09T17:30:55Z; count of lines with \"status\": 503 (grep -c)"
    quote: "10"
  - id: E22
    type: log
    source: "lab/logs/app.log, whole file @ about 2026-12-09T17:29:35Z; count of lines with \"status\": 503 whose request_id does not start with konan- (grep, then grep -c -v)"
    quote: "5"
  - id: E23
    type: log
    source: "lab/logs/app.log, whole file @ about 2026-12-09T17:30:55Z; count of lines with event chaos_disabled or startup (grep -c -E); the one match is the startup line of E19"
    quote: "1"
  - id: E24
    type: metric
    source: "/metrics, probe request_id=konan-1796837351-37251 (HTTP 200)"
    quote: |-
      process_uptime_seconds 46.899533833842725
      process_max_rss_bytes 47104000
  - id: E25
    type: probe
    source: "/orders, request_id=konan-1796837367-37304"
    quote: '{"error":"service temporarily degraded","request_id":"konan-1796837367-37304"} -- HTTP 503 in 0.000992s request_id=konan-1796837367-37304'
gaps:
  - "usage.tokens is null: the session could not capture the orchestrator totals."
  - "The log holds one process lifetime, from the startup line at 17:28:24.190Z, with no rotated backups. The complaint says 'a few minutes ago'; the telemetry shows the onset at 17:28:32Z, 25 s before the complaint was stamped. Failures before 17:28:24Z, if any, are out of reach."
  - "Who turned the switch on, and why, is not on the surface: the log gives the request id 5e8b4ebe8287 of POST /chaos/enable and no identity. The operator surface (/chaos) is out of bounds for the investigator."
  - "The failure rate 0.4 is the configured value of the marker, not a measured one: the observed samples are 5 of 10 user requests and 5 of 7 investigator probes on business routes."
  - "Order creation could not be probed (probes are GET-only): its failure rests on one user request in the log (E6, E7)."
  - "Of the five failed investigator probes, one had its log line read on its own (E14); the other four are covered by the counts only (10 chaos_failure lines for 10 lines with status 503, E20, E21)."
  - "No search for latent code defects on inputs that nobody exercised: no observed failure needed one."
usage:
  model: claude-fable-5-2
  tokens: 630556
  wall_clock_seconds: 174
---

# Chaos switch on: about half of shop requests answer 503 while health stays green

## Summary

**Root cause identified.** The target's internal chaos switch was turned on at
17:28:32.188Z with `failure_rate` 0.4 and `error_status` 503 (E1), and it is still on:
the gauge `faultline_chaos_enabled` reads 1 (E2) and the log holds no `chaos_disabled`
line (E23). While it is on, the service itself answers a random share of business
requests with 503 `service temporarily degraded` in under 1 ms (E5, E7, E13). The class
is `infra-process`, the cause `degradation-switch`.

Impact on users, investigator traffic excluded: 5 of the 10 user requests after the
marker failed (E22): four page loads and one order creation (E5, E7, E9, E10). No
request failed before the marker (E3, E8). The same request works on retry because the
failure is per request and random, not per input: `/products/1` answered 200 and 503
within one second (E15, E16).

The health dashboard is green because `/health` is not affected: 10 of 10 health probes
after the marker answered 200 (E17, E18). With a failure rate of 0.4 on health, that
result would have a chance of about 0.6 %.

Confidence is high. Every line with status 503 has a `chaos_failure` line (10 and 10,
E20, E21), the exception counter is empty (E11), and the judge validated this
hypothesis and invalidated the other three.

## Timeline

All times are UTC on 2026-12-09.

- 17:28:24.190 — the process starts, version 0.2.0 (E19). It is the only startup line of
  the log (E23).
- 17:28:24–17:28:29 — 6 user requests, all successful; the last one before the marker is
  `GET /products/2 -> 200` at 17:28:29.130 (E3, E8).
- **17:28:32.188 — flag-change marker: `chaos mode enabled`, `failure_rate` 0.4,
  `error_status` 503, `extra_latency_ms` 0, through `POST /chaos/enable` with the
  request id `5e8b4ebe8287` (E1).**
- 17:28:34.241 — first failure, 2 s after the marker: `GET /products -> 503` with a
  `chaos-injected failure` line of the same request id (E4, E5).
- 17:28:40.558 — an order creation fails: `POST /orders -> 503` (E6, E7).
- 17:28:41.614 — `GET /products/1 -> 503`; the same path answered 200 at 17:28:26.017
  (E8, E9).
- 17:28:57 — the complaint is stamped; 17:28:58 the investigation starts.
- 17:29:10–17:29:11 — baseline: health 200 (E17), gauge at 1 (E2), five 503 in the
  request counters (E10), no exception series (E11).
- 17:29:24–17:29:28 — 7 investigator probes on business routes: 5 answer 503 with the
  body of the chaos failure, 2 answer 200 (E13, E15, E16, E25).
- 17:29:47–17:29:51 — 8 more health probes, all 200; the uptime reads 87.6 s on the last
  (E18).

## Investigation

Complaint object, as the manual trigger built it:

```yaml
source: human
fingerprint: human-1796837337
labels:
  alertname: human-report
annotations:
  summary: "Users report the shop is intermittently failing — some page loads and orders error out, then work again on retry. It started suddenly a few minutes ago. Our health dashboard is green."
startsAt: 2026-12-09T17:28:57Z
investigation_start: 2026-12-09T17:28:58Z   # trigger latency: 1 s
```

**Baseline.** Health answered 200 with an uptime of 46.6 s (E17). The metrics showed
five 503 on product and order routes (E10), no exception series (E11), the chaos gauge
at 1 (E2), and a peak RSS of 47 MB (E24). The log held 32 lines: 1 startup, 1
`chaos_enabled`, 5 `chaos_failure`, 2 `order_created`, 19 request lines.

**Triage, one sweep by the orchestrator, round 1.**

- *Infra and process:* one startup line and a rising uptime, so no restart (E19, E23,
  E17, E18). No latency anomaly: the failed requests take about 0.3 ms (E5, E7). One
  anomaly: the chaos switch is on (E1, E2).
- *Interfaces:* the failures are 503 at a stable share, mixed with successes on the same
  route, with a sharp onset 2 s after a flag-change marker (E1, E3, E4, E5). The marker
  is inside the target, so the class is `infra-process`.
- *Software defect:* no anomaly. The exception counter has no series (E11), the log has
  no exception, stack or ERROR line (E12), and the failures do not follow the input
  (E8, E9, E15, E16).

**Probes of the prediction.** H1 predicts that business routes fail at random with the
chaos body while health passes. 5 of 7 business probes failed (E13, E16, E25) and 10 of
10 health probes passed (E17, E18). After the probes the log held 10 `chaos_failure`
lines for 10 lines with status 503 (E20, E21).

**Deep-dive.** None: the evidence of the triage was deterministic and complete.

**Judge, round 1.** H1 validated; H2, H3 and H4 invalidated. The judge set three limits
on the wording of H1, and all three are under Gaps: the rate 0.4 is configured and not
measured, one failed probe only had its log line shown, and the evidence covers this
process lifetime only. No second round and no parallel lens ran.

## Hypotheses

### H1 — internal chaos switch injects 503 (validated, root cause)

The marker states the mechanism in the target's own words: chaos mode on, rate 0.4,
status 503 (E1). The gauge confirms that it is still on (E2). No request failed before
the marker (E3), and the first failure comes 2 s after it (E4, E5). Each failure,
order creation included, has a `chaos-injected failure` line with the same request id
(E4, E5, E6, E7, E13, E14), and the totals agree: 10 chaos lines for 10 lines with
status 503 (E20, E21), 5 of them user traffic (E22). The failure is random per request:
the same path gives 200 and 503 (E9, E16). Health passes on 10 of 10 probes (E17, E18),
which explains the green dashboard. The switch was not turned off (E23). No evidence
against was found.

### H2 — unhandled exception on specific inputs (invalidated)

Its only support is the 5xx statuses (E10), and H1 explains each of them. Against it:
the exception counter has no series (E11), the log has no exception line (E12), and the
failures do not follow the input: `/products/1` answered 200 before the marker and 503
after it (E8, E9), then 200 and 503 within one second (E15, E16).

### H3 — process crash or restart (invalidated)

Its support is a startup line 8 s before the first failure (E19). Against it: it is the
only startup line (E23), the uptime rises from 46.6 s to 87.6 s with no reset (E17,
E18, E24), requests succeeded between the startup and the marker (E3), and the failures
are answers of the live process, not refused connections (E7).

### H4 — gateway or upstream dependency failure (invalidated)

Its support is the status 503, which is gateway-shaped (E10). Against it: the target's
own logger labels each failure `chaos-injected failure` (E4, E6, E14), the failed
requests take 0.28 ms, far from any timeout (E7), and the marker inside the target
names the status 503 (E1).

## Safe next steps

Read-only only.

- Find who sent `POST /chaos/enable` at 17:28:32.188Z (request id `5e8b4ebe8287`) in the
  records of the operator side, and ask whether a test or a drill was planned. Hand this
  finding to the owner of the operator surface.
- Watch `faultline_chaos_enabled` and the log for a `chaos_disabled` line: they show
  when the injection ends.
- Read `http_requests_total` by status on the business routes next to the health
  dashboard: health stays 200 under this switch, so it cannot show this incident.
- Count the `chaos_failure` lines without the prefix `konan-` to follow the user impact
  over time.

## Gaps

- **Token usage.** `usage.tokens` is null: the session could not capture the
  orchestrator totals.
- **History before the startup.** The log starts at 17:28:24.190Z and has no rotated
  backup. The complaint says "a few minutes ago", and the telemetry shows an onset 25 s
  before the complaint was stamped. If users saw failures before 17:28:24Z, this surface
  cannot show them.
- **The actor.** The log gives the request id of the call that turned the switch on, and
  no identity. The operator surface is out of bounds for the investigator.
- **The rate.** 0.4 is the configured value (E1). The samples are small: 5 of 10 user
  requests and 5 of 7 probes failed.
- **Order creation.** Probes are GET-only, so the failure of order creation rests on one
  user request (E6, E7).
- **Pairing of the probes.** One failed probe had its log line read on its own (E14);
  the other four are covered by the equal counts (E20, E21).
- **Latent defects.** No search was made for code defects on inputs that nobody
  exercised.

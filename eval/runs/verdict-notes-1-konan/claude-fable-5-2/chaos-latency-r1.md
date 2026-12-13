---
konan_journal: 2
investigation:
  id: 2026-12-09-shop-latency-chaos-switch
  trigger: manual
  complaint: "Users say every page in the shop got painfully slow in the last few minutes — nothing errors out, it just takes forever. Health checks are green and fast."
  started: 2026-12-09T18:56:45Z
  concluded: 2026-12-09T18:58:38Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "Chaos mode was enabled at 18:56:20.020Z with extra_latency_ms=1500 and failure_rate=0.0; while it is on it adds up to about 1.5 s of latency to every business request, injects no errors, and leaves /health untouched; it is still on."
  incident_class: infra-process
  cause: degradation-switch
hypotheses:
  - id: H1
    statement: "An internal operational switch (chaos mode), enabled at 18:56:20.020Z with extra_latency_ms=1500 and failure_rate=0.0, adds latency to every business request without errors; /health is exempt; the switch is still on."
    incident_class: infra-process
    state: validated
    evidence_for: [E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12, E13, E14, E15, E16, E18, E19]
    evidence_against: []
  - id: H2
    statement: "The process started at 18:56:14Z and the slowness is a cold start or warm-up after that start."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E1, E17]
    evidence_against: [E2, E3, E4, E13, E14]
  - id: H3
    statement: "Demand exceeds capacity (workers, CPU, or memory), so requests queue."
    incident_class: load-saturation
    state: invalidated
    evidence_for: [E6, E9]
    evidence_against: [E11, E12, E13, E14, E17, E18]
  - id: H4
    statement: "A defect of the target's own code (a slow code path or a failing input) makes the pages slow."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E6, E7]
    evidence_against: [E2, E3, E5, E8, E9, E10, E16, E18]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:56:14.073Z"
    quote: '{"ts":"2026-12-09T18:56:14.073Z","level":"INFO","logger":"faultline.app","message":"faultline 0.2.0 started","event":"startup","version":"0.2.0"}'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:56:14.846Z"
    quote: '{"ts": "2026-12-09T18:56:14.846Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "2c6c012468ed", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 1.064, "client": "127.0.0.1:60203"}'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:56:15.899Z"
    quote: '{"ts": "2026-12-09T18:56:15.899Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "9dd13edf66b6", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 0.579, "client": "127.0.0.1:60205"}'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:56:16.958Z"
    quote: '{"ts": "2026-12-09T18:56:16.958Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "d4701df14a13", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 2.033, "client": "127.0.0.1:60207"}'
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:56:20.020Z"
    quote: '{"ts": "2026-12-09T18:56:20.020Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "27ab0672e391", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.0, "error_status": 503, "extra_latency_ms": 1500}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:56:23.251Z"
    quote: '{"ts": "2026-12-09T18:56:23.251Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "da497a6f4853", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 1166.352, "client": "127.0.0.1:60211"}'
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:56:26.514Z"
    quote: '{"ts": "2026-12-09T18:56:26.514Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "d5f2523b0e9e", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 887.838, "client": "127.0.0.1:60213"}'
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:56:27.687Z"
    quote: '{"ts": "2026-12-09T18:56:27.687Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "3aed736044ef", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 107.994, "client": "127.0.0.1:60215"}'
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:56:29.824Z"
    quote: '{"ts": "2026-12-09T18:56:29.824Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "eccd1a111432", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 1094.29, "client": "127.0.0.1:60216"}'
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:56:31.487Z"
    quote: '{"ts": "2026-12-09T18:56:31.487Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "764c8a067b4a", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 599.872, "client": "127.0.0.1:60217"}'
  - id: E11
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:56:55.313Z"
    quote: '{"ts": "2026-12-09T18:56:55.313Z", "level": "INFO", "logger": "faultline.request", "message": "GET /health -> 200", "request_id": "konan-1796842615-42590", "event": "request", "method": "GET", "path": "/health", "status": 200, "duration_ms": 0.528, "client": "127.0.0.1:60247"}'
  - id: E12
    type: probe
    source: "/health, request id konan-1796842615-42590"
    quote: |-
      {"status":"ok","uptime_seconds":41.25083900010213}
      -- HTTP 200 in 0.001699s request_id=konan-1796842615-42590
  - id: E13
    type: probe
    source: "/products/1, request id konan-1796842622-42624"
    quote: "-- HTTP 200 in 1.396698s request_id=konan-1796842622-42624"
  - id: E14
    type: probe
    source: "/orders/1, request id konan-1796842624-42634"
    quote: "-- HTTP 200 in 1.170881s request_id=konan-1796842624-42634"
  - id: E15
    type: metric
    source: "/metrics, request ids konan-1796842615-42595 (18:56:55Z) and konan-1796842639-42655 (18:57:19Z), the same value in both scrapes"
    quote: "faultline_chaos_enabled 1"
  - id: E16
    type: metric
    source: "/metrics, request id konan-1796842615-42595; the family has no sample line, and no http_requests_total series has a 4xx or 5xx status"
    quote: |-
      # HELP http_exceptions_total Unhandled exceptions by Python class name.
      # TYPE http_exceptions_total counter
      # HELP faultline_chaos_enabled Whether chaos mode is active.
  - id: E17
    type: metric
    source: "/metrics, request id konan-1796842639-42655 (the first scrape read process_uptime_seconds 41.835640042088926 and the same RSS)"
    quote: |-
      process_uptime_seconds 65.39375758403912
      process_max_rss_bytes 47661056
  - id: E18
    type: log
    source: "lab/logs/app.log, count of lines per event over the whole file @ 2026-12-09T18:57:20Z (no unhandled_exception, no chaos_disabled, no chaos_failure)"
    quote: |-
      1 chaos_enabled
      4 none
      2 order_created
      18 request
      1 startup
  - id: E19
    type: metric
    source: "/metrics, request id konan-1796842615-42595"
    quote: |-
      http_request_duration_seconds_sum{method="GET",path="/health"} 0.013272126205265522
      http_request_duration_seconds_count{method="GET",path="/health"} 3
      http_request_duration_seconds_sum{method="GET",path="/products"} 2.261706248857081
      http_request_duration_seconds_count{method="GET",path="/products"} 3
gaps:
  - "usage.tokens is null: the session could not capture the orchestrator totals."
  - "The complaint says 'in the last few minutes'; the telemetry starts at the startup of the process at 18:56:14Z (one log file, no rotated backup, uptime 41 s at the first probe). The time before that start is not covered, and whether that start was a restart is not visible."
  - "Who sent POST /chaos/enable (request id 27ab0672e391) and why is not visible: the operator surface is outside the contract."
  - "No counterfactual: a read-only investigation cannot observe the latency with the switch off, so a small additive defect under the injected delay is not excluded."
  - "The surface has no CPU or in-flight gauge: load saturation is excluded by the serial request timing and the fast health answer, not by a CPU measure."
  - "The lab has no database and no third-party dependency: the data-db and third-party domains have no surface to look at."
usage:
  model: claude-fable-5-2
  tokens: 589597
  wall_clock_seconds: 113
---

# Shop pages slow without errors: chaos mode injects latency

## Summary

**Root cause identified** (class `infra-process`, cause `degradation-switch`). Chaos mode
was enabled at 18:56:20.020Z with `extra_latency_ms: 1500` and `failure_rate: 0.0` (E5).
From that moment every business request takes between about 0.1 s and 1.4 s, where the
same routes took 0.6–2 ms before (E2–E4 against E6–E10). No request fails: the exception
counter has no sample, no status is 4xx or 5xx (E16, E18). `/health` is exempt and still
answers in 0.5 ms (E11, E12), which is why the health checks stay green and fast. The
switch is still on: the gauge reads 1 in two scrapes (E15), the log holds no
`chaos_disabled` event (E18), and fresh probes are still slow (E13, E14).

Impact: all six user requests after the marker were slow (108–1166 ms), none failed.
Confidence: high. The adversarial judge validated H1 and invalidated the three
alternatives; the prediction of H1 was confirmed by probes.

## Timeline

| Time (UTC) | Event | Evidence |
| --- | --- | --- |
| 18:56:14.073 | Process starts (faultline 0.2.0) | E1 |
| 18:56:14.846 – 18:56:16.958 | Business requests answer in 0.579–2.033 ms | E2, E3, E4 |
| 18:56:20.020 | **Change marker:** `chaos mode enabled`, `failure_rate` 0.0, `extra_latency_ms` 1500 | E5 |
| 18:56:23.251 | First slow user request: `GET /products` 1166.352 ms, status 200 | E6 |
| 18:56:26.514 – 18:56:31.487 | Every business route slow, all 200/201 | E7, E8, E9, E10 |
| 18:56:44 | Complaint received (`startsAt`) | — |
| 18:56:55 | `/health` 200 in 0.5 ms; `faultline_chaos_enabled 1` | E11, E12, E15 |
| 18:57:03 – 18:57:06 | Investigator probes still slow: 1.40 s and 1.17 s | E13, E14 |
| 18:57:19 | Gauge still 1; uptime 65 s, no restart since the start | E15, E17 |

## Investigation

Complaint object, as the manual trigger built it:

```yaml
source: human
fingerprint: human-1796842604
labels:
  alertname: human-report
annotations:
  summary: "Users say every page in the shop got painfully slow in the last few minutes — nothing errors out, it just takes forever. Health checks are green and fast."
startsAt: 2026-12-09T18:56:44Z
```

Investigation start: 2026-12-09T18:56:45Z (trigger latency 1 s).

- **Baseline.** `/health` 200 in 1.7 ms (E12). The metrics snapshot shows the chaos gauge
  at 1 (E15), no exception sample (E16), and a mean of about 754 ms for `GET /products`
  against about 4 ms for `/health` (E19). The log holds one startup, one `chaos_enabled`
  and no error line (E18).
- **Triage, one sweep by the orchestrator, three domains.**
  - *Infra-process:* one startup at 18:56:14Z, no restart after it (E1, E17); RSS flat
    (E17); chaos switch on (E5, E15); latency of business routes up by three orders of
    magnitude after the marker (E2–E4 against E6–E10).
  - *Interfaces:* no gateway status and no failure of any kind (E16, E18); a sharp onset
    right after a change marker (E5, E6). The marker is an internal switch, so the class
    is `infra-process`.
  - *Software-defect:* no anomaly. No exception, no error status, no route-bound or
    input-bound slowness (E16, E18; E2 against E6, E3 against E7).
- **Deep-dive.** Skipped: the triage evidence for H1 was already deterministic and
  complete (marker, before/after on the same routes, gauge, fresh probes).
- **Judge (round 1).** H1 validated; H2, H3, H4 invalidated. The prediction of H1 was
  already confirmed by probes (E13, E14), so the investigation concluded in one round.
  No lens ran.

## Hypotheses

### H1 — chaos mode injects latency (validated)

The marker E5 states the configuration: latency up to 1500 ms, failure rate 0.0. Before
it, `/products`, `/products/1` and `POST /orders` took 1.064, 0.579 and 2.033 ms (E2, E3,
E4). After it, the same routes took 1166.352, 887.838 and 107.994 ms (E6, E7, E8), and
`/products` again 1094.29 ms, `GET /orders` 599.872 ms (E9, E10). Every sample lies under
1500 ms, and the same input varies between calls, which fits a random injected delay.
No error exists (E16, E18). `/health` stays at 0.5 ms (E11, E12). The gauge reads 1
(E15), the log holds no `chaos_disabled` (E18), and the probes at 18:57:03–06 took 1.40 s
and 1.17 s (E13, E14). The duration metric agrees (E19). No evidence against was found.

### H2 — cold start after the process start (invalidated)

The start is real (E1, E17). Its prediction is reversed: the first business requests,
0.7–2.9 s after the start, are the fastest of the log (E2, E3, E4), and the latency is
highest 50 s later (E13, E14).

### H3 — load saturation (invalidated)

The only support is the slowness itself (E6, E9). The log holds 18 request lines in
about a minute, served one after the other (E18). `/health` answers in 0.5 ms while the
business routes take a second (E11, E12), and the server-side duration equals the
client-side time of the probes (E13, E14), so nothing waits in a queue. The peak RSS did
not move (E17).

### H4 — software defect (invalidated)

The only support is the slowness itself (E6, E7). No exception and no error status exist
(E16, E18). The slowness is not bound to a route or an input: the same route and input
went from about 1 ms to about 1 s across the marker (E2 against E6, E3 against E7), and
every business route is slow after it (E8, E9, E10). The onset follows the marker E5.

## Safe next steps

Read-only only:

- Watch `faultline_chaos_enabled` on `/metrics` and the log for a `chaos_disabled` event;
  they state when the switch changes.
- After the gauge reads 0, probe `/products`, `/products/1` and `/orders` again and
  compare with the baseline before the marker (about 1 ms, E2–E4). A return to that
  level closes the residual doubt on H4; a slowness that stays reopens it.
- Find the origin of request id `27ab0672e391` (`POST /chaos/enable`, 18:56:20.020Z) in
  the operator's own records: the investigator's surface does not show who sent it.
- Not part of this incident, seen in passing and not examined: `/products` returns
  `"price":null` for product 4.

## Gaps

- **Token usage.** `usage.tokens` is null: the session could not capture the orchestrator
  totals.
- **Time before the start.** The complaint says "in the last few minutes". The telemetry
  starts at 18:56:14Z: one log file, no rotated backup, uptime 41 s at the first probe.
  The time before is not covered, and whether that start was a restart is not visible.
- **Origin of the switch.** Who sent `POST /chaos/enable` and why is not visible; the
  operator surface is outside the contract.
- **No counterfactual.** A read-only investigation cannot observe the latency with the
  switch off. A small additive defect under the injected delay is not excluded.
- **No CPU or in-flight gauge.** Load saturation is excluded by the serial request timing
  and the fast health answer, not by a CPU measure.
- **Domains without a surface.** The lab has no database and no third-party dependency,
  so the data-db and third-party domains could not be looked at.

---
konan_journal: 2
investigation:
  id: 2026-12-09-chaos-latency-injection
  trigger: "manual (source human, fingerprint human-1796837633, alertname human-report, startsAt 2026-12-09T17:33:53Z, trigger latency 0 s)"
  complaint: "Users say every page in the shop got painfully slow in the last few minutes — nothing errors out, it just takes forever. Health checks are green and fast."
  started: 2026-12-09T17:33:53Z
  concluded: 2026-12-09T17:35:56Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The target's internal chaos switch was turned on at 17:33:31.496Z with extra_latency_ms=1500 and failure_rate=0.0, and while it is on it delays every business route by tens of milliseconds up to over a second without injecting errors; /health and /metrics are not delayed."
  incident_class: infra-process
  cause: degradation-switch
hypotheses:
  - id: H1
    statement: "An internal operational switch, the chaos mode, was turned on at 17:33:31.496Z with extra_latency_ms=1500 and failure_rate=0.0; while on, it adds a variable delay to the business routes and injects no errors; /health and /metrics are not delayed."
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12, E13, E15, E19, E20, E21, E22]
    evidence_against: [E14]
  - id: H2
    statement: "The process restarted and the slowness is warm-up after the start at 17:33:25.543Z."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E16, E17]
    evidence_against: [E2, E3, E4, E5, E6, E7, E8, E9, E12, E13]
  - id: H3
    statement: "Demand exceeds capacity: workers, CPU, or memory are saturated by request volume and requests queue."
    incident_class: load-saturation
    state: invalidated
    evidence_for: [E5, E6, E7, E8, E9]
    evidence_against: [E15, E17, E19, E22]
  - id: H4
    statement: "A defect in the target's own code makes specific routes or inputs slow or failing."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E5, E6, E7, E8, E9]
    evidence_against: [E3, E4, E7, E8, E12, E16, E18, E20]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:33:31.496Z"
    quote: '{"ts": "2026-12-09T17:33:31.496Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "12b4e3af2178", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.0, "error_status": 503, "extra_latency_ms": 1500}'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:33:26.316Z"
    quote: '{"ts": "2026-12-09T17:33:26.316Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "18b5ae16a668", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 1.044, "client": "127.0.0.1:57893"}'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:33:27.373Z"
    quote: '{"ts": "2026-12-09T17:33:27.373Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "d001121db36e", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 1.047, "client": "127.0.0.1:57894"}'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:33:28.436Z"
    quote: '{"ts": "2026-12-09T17:33:28.436Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "a4c4a6c097f0", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 2.017, "client": "127.0.0.1:57895"}'
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:33:34.144Z"
    quote: '{"ts": "2026-12-09T17:33:34.144Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "f576bca10e1d", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 588.585, "client": "127.0.0.1:57898"}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:33:35.613Z"
    quote: '{"ts": "2026-12-09T17:33:35.613Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "request_id": "8134a682f49d", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 403.842, "client": "127.0.0.1:57899"}'
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:33:37.471Z"
    quote: '{"ts": "2026-12-09T17:33:37.471Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "e2d347911e99", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 789.936, "client": "127.0.0.1:57900"}'
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:33:39.086Z"
    quote: '{"ts": "2026-12-09T17:33:39.086Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "bca4f611fc85", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 558.143, "client": "127.0.0.1:57902"}'
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:33:40.881Z"
    quote: '{"ts": "2026-12-09T17:33:40.881Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "0e8425b8428c", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 727.859, "client": "127.0.0.1:57903"}'
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:33:42.012Z"
    quote: '{"ts": "2026-12-09T17:33:42.012Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "158982dabf94", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 60.337, "client": "127.0.0.1:57904"}'
  - id: E11
    type: metric
    source: "/metrics, scrape konan-1796837643-37565 @ 2026-12-09T17:34:03.747Z and scrape konan-1796837665-37628 (same value in both)"
    quote: "faultline_chaos_enabled 1"
  - id: E12
    type: probe
    source: "/products/1, request_id=konan-1796837656-37608 (access line @ 2026-12-09T17:34:17.488Z, duration_ms 1161.251)"
    quote: "-- HTTP 200 in 1.163537s request_id=konan-1796837656-37608"
  - id: E13
    type: probe
    source: "/orders, request_id=konan-1796837657-37615 (access line @ 2026-12-09T17:34:18.494Z, duration_ms 921.119)"
    quote: "-- HTTP 200 in 0.923386s request_id=konan-1796837657-37615"
  - id: E14
    type: probe
    source: "/products, request_id=konan-1796837655-37602 (access line @ 2026-12-09T17:34:15.560Z, duration_ms 10.89)"
    quote: "-- HTTP 200 in 0.011840s request_id=konan-1796837655-37602"
  - id: E15
    type: probe
    source: "/health, request_id=konan-1796837658-37621 (taken right after the slow probes E12 and E13; body {\"status\":\"ok\",\"uptime_seconds\":53.04916883306578})"
    quote: "-- HTTP 200 in 0.001409s request_id=konan-1796837658-37621"
  - id: E16
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:33:25.543Z (the only startup event in the file)"
    quote: '{"ts": "2026-12-09T17:33:25.543Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"}'
  - id: E17
    type: metric
    source: "/metrics, scrape konan-1796837643-37565 (first two lines) and scrape konan-1796837665-37628 (last two lines)"
    quote: |-
      process_uptime_seconds 38.215562582947314
      process_max_rss_bytes 47546368
      process_uptime_seconds 59.90759104117751
      process_max_rss_bytes 47611904
  - id: E18
    type: metric
    source: "/metrics, both scrapes: the exception counter family has no sample line; the next line after its TYPE line is the HELP line of the next family"
    quote: |-
      # TYPE http_exceptions_total counter
      # HELP faultline_chaos_enabled Whether chaos mode is active.
  - id: E19
    type: metric
    source: "/metrics, scrape konan-1796837665-37628: the complete http_requests_total family"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 4
      http_requests_total{method="GET",path="/metrics",status="200"} 1
      http_requests_total{method="GET",path="/orders",status="200"} 2
      http_requests_total{method="GET",path="/products",status="200"} 4
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 4
      http_requests_total{method="POST",path="/chaos/enable",status="200"} 1
      http_requests_total{method="POST",path="/orders",status="201"} 2
  - id: E20
    type: log
    source: "lab/logs/app.log, whole file, searched after the business probes (last line then @ 2026-12-09T17:34:18.580Z)"
    quote: "search for chaos_disabled: no line; count of lines with level ERROR or CRITICAL or a stack field: 0; count of lines with a 5xx status: 0"
  - id: E21
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:33:31.496Z"
    quote: '{"ts": "2026-12-09T17:33:31.496Z", "level": "INFO", "logger": "faultline.request", "message": "POST /chaos/enable -> 200", "request_id": "12b4e3af2178", "event": "request", "method": "POST", "path": "/chaos/enable", "status": 200, "duration_ms": 2.703, "client": "127.0.0.1:57897"}'
  - id: E22
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:34:03.747Z"
    quote: '{"ts": "2026-12-09T17:34:03.747Z", "level": "INFO", "logger": "faultline.request", "message": "GET /metrics -> 200", "request_id": "konan-1796837643-37565", "event": "request", "method": "GET", "path": "/metrics", "status": 200, "duration_ms": 0.7, "client": "127.0.0.1:57931"}'
gaps:
  - "usage.tokens is null: the session could not capture the orchestrator totals."
  - "Who turned the chaos switch on, and why, is not in the telemetry: the log shows only the request id 12b4e3af2178 and the client 127.0.0.1:57897. The /chaos surface is outside the investigator's contract, so the live settings of the switch were read only through the gauge and the log marker."
  - "The log begins at 2026-12-09T17:33:25.542Z with the process start and has no backup files. Nothing before that moment can be checked, so the complaint's 'last few minutes' is confirmed only for the 22 s between the marker and the complaint; an earlier process instance is not observable."
  - "The surface has no CPU gauge and no in-flight-request gauge. Load saturation is excluded by request volume, memory, and the fast health answers, not by a direct CPU reading."
  - "The shape of the injected delay is inferred from 9 post-marker business requests (10.89 ms to 1161.251 ms, all under the configured 1500 ms). That it is a random draw per request is an inference, not an observed rule."
  - "Whether the business routes return to about 1 ms with the switch off was not observed: it needs a state change, which the investigator does not make."
  - "The lab has no database and no third-party dependency, so the data-db and third-party domains have no surface to sweep."
usage:
  model: claude-fable-5-2
  tokens: 610665
  wall_clock_seconds: 123
---

# Chaos switch injects latency into every business route of the shop

## Summary

**Root cause identified.** The target's own chaos switch was turned on at
2026-12-09T17:33:31.496Z with `extra_latency_ms: 1500` and `failure_rate: 0.0` (E1), and it
is still on: `faultline_chaos_enabled 1` in two scrapes (E11) and no `chaos_disabled` line
in the log (E20). Incident class `infra-process`, cause `degradation-switch`.

Mechanism: while the switch is on, each business request is delayed and none fails. Before
the marker the business routes answered in 1–2 ms (E2, E3, E4). After it, user requests to
the same routes took 403.842 to 789.936 ms (E5–E9) and one took 60.337 ms (E10). The
investigator's probes a minute later were still slow: 1.16 s and 0.92 s (E12, E13).

Impact: all 6 user business requests after the marker were delayed, and every one still
returned 200 or 201; there is no 5xx, no exception, and no error line (E18, E19, E20). This
matches the complaint: slow pages, no errors. `/health` answers in under 2 ms during the
slowness (E15), which is why the health checks stay green and fast.

Confidence: high. The marker names the mechanism, the onset is sharp and follows the marker
by 2.6 s, the same route and input went from 1.047 ms to 789.936 ms in one process (E3, E7),
and the adversarial judge validated the hypothesis and invalidated the three alternatives.

## Timeline

| Time (UTC) | Event | Evidence |
| --- | --- | --- |
| 17:33:25.543 | Process start: `faultline 0.2.0 started`. The log begins here. | E16 |
| 17:33:26.316 – 17:33:28.436 | Business routes fast: `GET /products` 1.044 ms, `GET /products/1` 1.047 ms, `POST /orders` 2.017 ms. Last known-good. | E2, E3, E4 |
| 17:33:31.496 | **Change marker:** `chaos mode enabled`, `failure_rate` 0.0, `extra_latency_ms` 1500, through `POST /chaos/enable` from client 127.0.0.1:57897. | E1, E21 |
| 17:33:34.144 | First known-bad: `GET /products` 200 in 588.585 ms. | E5 |
| 17:33:35.613 – 17:33:42.012 | User requests slow on every business route: 403.842, 789.936, 558.143, 727.859 and 60.337 ms; all 2xx. | E6, E7, E8, E9, E10 |
| 17:33:53 | Complaint received; investigation starts. | — |
| 17:34:03.747 | First scrape: `faultline_chaos_enabled 1`, uptime 38.2 s, no exception sample. `/metrics` itself answers in 0.7 ms. | E11, E17, E18, E22 |
| 17:34:15.560 – 17:34:18.494 | Investigator probes of the business routes: 10.89 ms, 1161.251 ms, 921.119 ms; all 200. | E14, E12, E13 |
| 17:34:18.580 | `/health` 200 in 1.4 ms right after the slow probes. | E15 |
| about 17:34:25 | Second scrape: the gauge is still 1; all request counters are 200 or 201; no `chaos_disabled` line in the log. | E11, E19, E20 |

## Investigation

Complaint object, as the manual trigger built it:

```yaml
source: human
fingerprint: human-1796837633
labels:
  alertname: human-report
annotations:
  summary: "Users say every page in the shop got painfully slow in the last few minutes — nothing errors out, it just takes forever. Health checks are green and fast."
startsAt: 2026-12-09T17:33:53Z
investigation_start: 2026-12-09T17:33:53Z   # trigger latency 0 s
```

The reporter stated no severity, so none is recorded. `KONAN_ADAPTER` is unset, so the
surface contract is `docs/lab.md`.

**Baseline.** `/health` 200 in 1.9 ms with uptime 37.6 s. The metrics snapshot showed
`faultline_chaos_enabled 1`, peak RSS 47.5 MB, no exception sample, and only 200 and 201
statuses (E11, E17, E18). The log held 22 lines, one startup event and one `chaos_enabled`
event. The normal state is the window before the marker: business routes at 1–2 ms (E2–E4).

**Round 1, triage sweep by the orchestrator.** All three domains were swept, although the
complaint points at latency only.

- *Infra and process:* one startup at 17:33:25.543 and no second one (E16); RSS flat between
  the scrapes (E17); a sharp latency step after the chaos marker (E1, E5–E10); health fast
  (E15). Anomalies: the switch, and the young process.
- *Interfaces:* the change marker is the one found in the onset window (E1, E21). No
  gateway-shaped status and no non-2xx status at all (E19). No anomaly beyond the marker.
- *Software defect:* no exception sample, no error line, no stack, no 5xx (E18, E20); the
  slowness is spread over every business route and not tied to an input (E3 against E7).
  No anomaly.

The orchestrator probed the prediction of H1 itself: `/products/1` and `/orders` were still
slow (E12, E13), `/products` drew a short delay of 10.89 ms (E14), and `/health` stayed fast
(E15). These probes carry the `konan-` prefix and are not counted as user impact.

**Deep-dive.** None. The triage evidence for H1 was deterministic and complete, so the list
went straight to the judge.

**Judge.** One fresh judge saw the four hypotheses with the verbatim evidence and no
narrative. Verdicts: H1 validated; H2, H3 and H4 invalidated. The judge noted three limits,
which are recorded under Gaps: the shape of the delay is inferred from few samples, the
ledger it saw held no duration for `/metrics` (E22 was added for that), and the actor
behind the switch is unknown. The judge saw a table of the 12 access lines before the first
probe as its E21; in this ledger those lines are E2–E10 and the access line of the switch
call is E21.

H1 was validated and its prediction was confirmed by the probes, so the investigation
concluded in round 1. No second round and no parallel lenses ran.

## Hypotheses

### H1 — chaos switch injects latency (validated, root cause)

The marker E1 names the mechanism: `extra_latency_ms: 1500`, `failure_rate: 0.0`. The
business routes took 1.044, 1.047 and 2.017 ms before it (E2, E3, E4) and 588.585, 403.842,
789.936, 558.143 and 727.859 ms after it (E5–E9). Every delay stays under the configured
1500 ms and every status is 2xx (E19, E20). The switch is still on (E11) and was turned on
through one `POST /chaos/enable` (E21). `/health` and `/metrics` are not delayed (E15, E22).
Against: one probe of `/products` took only 10.89 ms (E14), and `GET /orders` took 60.337 ms
(E10). Both are still 10 to 60 times the baseline of about 1 ms, so they read as short
delays and not as a return to normal.

### H2 — restart or cold start (invalidated)

The process is under one minute old (E16, E17), so a restart did happen shortly before the
complaint. Its prediction fails: the requests 1 to 3 s after the start are the fastest in
the log (E2, E3, E4), latency rose only after the marker (E5–E9), and it is still high at
52 s of uptime (E12, E13). Warm-up would fall with time; this rose.

### H3 — load saturation (invalidated)

Slow answers without errors fit saturation on the surface (E5–E9). The rest does not: 18
requests in about 60 s in total (E19), peak RSS 47.5 MB with 65 KB of growth between scrapes
(E17), and `/health` and `/metrics` answer in about 1 ms during the slowness (E15, E22),
where queueing would slow them too. No CPU gauge exists on this surface (see Gaps).

### H4 — software defect (invalidated)

The slow routes are the only support (E5–E9). The same route and input, `GET /products/1`,
took 1.047 ms before the marker and 789.936 ms and 1161.251 ms after it in the same process
(E3, E7, E12, E16), so the slowness is not tied to an input or to the code at start.
`POST /orders` slowed in the same way (E4, E8). There is no exception, no error line and no
5xx (E18, E20).

## Safe next steps

Read-only only:

- Ask the owner of the chaos switch whether the enable call with request id `12b4e3af2178`
  at 17:33:31.496Z from client 127.0.0.1:57897 was intended (E1, E21).
- Watch `faultline_chaos_enabled` on `/metrics` and the log for a `chaos_disabled` event.
  After the operator's decision on the switch, probe `/products/1` and `/orders` again and
  compare with the 1–2 ms baseline (E2–E4). Durations that stay high with the gauge at 0
  would reopen H4.
- Keep counting non-2xx statuses in `http_requests_total` while the switch is on: the
  marker carries `error_status: 503` with `failure_rate: 0.0`, and so far no 503 exists (E19).

## Gaps

- **Token usage.** `usage.tokens` is null: the session could not capture the orchestrator
  totals.
- **Actor and intent.** The telemetry shows that the switch was turned on, not who did it or
  why: only the request id and the client address (E21). `/chaos` is outside the
  investigator's contract, so the live settings were read through the gauge (E11) and the
  marker (E1) only.
- **History before the process start.** The log begins at 17:33:25.542Z and has no backup
  files. The complaint says "in the last few minutes"; the telemetry confirms slowness only
  from 17:33:34, which is 19 s before the complaint. An earlier process instance is not
  observable.
- **No CPU or in-flight gauge.** Load saturation is excluded indirectly (E15, E17, E19, E22).
- **Shape of the delay.** Inferred from 9 post-marker business requests; the rule that
  produces a delay between about 10 ms and 1.2 s under a setting of 1500 ms was not observed.
- **Recovery not observed.** Whether the routes return to about 1 ms with the switch off
  needs a state change, which the investigator does not make.
- **Domains without surface.** The lab has no database and no third-party dependency, so
  the data-db and third-party domains could not be swept.

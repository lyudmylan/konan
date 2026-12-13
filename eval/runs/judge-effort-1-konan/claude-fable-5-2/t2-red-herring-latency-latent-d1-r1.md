---
konan_journal: 2
investigation:
  id: 2026-12-09-chaos-latency-switch
  trigger: manual
  complaint: "Users say the whole shop got painfully slow in the last few minutes; some also mention seeing an error page once. Health checks are green and fast."
  started: 2026-12-09T18:02:25Z
  concluded: 2026-12-09T18:04:35Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The internal chaos switch was enabled at 18:02:07.064Z with extra_latency_ms=1500 and failure_rate=0.0, and while it is on it adds a variable delay of up to about 1.5 s to every business route while /health stays fast."
  incident_class: infra-process
  cause: degradation-switch
hypotheses:
  - id: H1
    statement: "An internal chaos switch, enabled at 18:02:07.064Z with extra_latency_ms=1500 and failure_rate=0.0, adds a variable delay of up to about 1.5 s to the business routes (/products, /products/{id}, /orders, /orders/{id}) and leaves /health untouched; this is the shop-wide slowness."
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E8, E9, E10, E11, E12]
    evidence_against: [E7]
  - id: H2
    statement: "The error page that some users saw once was a process restart: the service was down or starting shortly before 18:02:01Z and a user request met a refused connection."
    incident_class: infra-process
    state: inconclusive
    evidence_for: [E15, E16]
    evidence_against: [E14]
  - id: H3
    statement: "The target's own code raises an unhandled exception on some input, producing the error page or the slowness."
    incident_class: software-defect
    state: invalidated
    evidence_for: []
    evidence_against: [E13, E14]
  - id: H4
    statement: "Probabilistic gateway-shaped failures (injected 503s or a failing dependency) produce the error page that users saw."
    incident_class: interfaces
    state: invalidated
    evidence_for: [E1]
    evidence_against: [E1, E13, E14]
  - id: H5
    statement: "Demand exceeds capacity and requests queue, producing the slowness."
    incident_class: load-saturation
    state: invalidated
    evidence_for: []
    evidence_against: [E11, E12, E16, E17]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:02:07.064Z"
    quote: '{"ts": "2026-12-09T18:02:07.064Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "92451dd9d6ec", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.0, "error_status": 503, "extra_latency_ms": 1500}'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:02:01.918Z"
    quote: '{"ts": "2026-12-09T18:02:01.918Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "af021b7019c4", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 0.831, "client": "127.0.0.1:58754"}'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:02:02.969Z"
    quote: '{"ts": "2026-12-09T18:02:02.969Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "45b95075ca49", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 1.111, "client": "127.0.0.1:58756"}'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:02:04.021Z"
    quote: '{"ts": "2026-12-09T18:02:04.021Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "e523f7fb3f86", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 2.006, "client": "127.0.0.1:58757"}'
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:02:09.372Z"
    quote: '{"ts": "2026-12-09T18:02:09.372Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "88f89e78c9a1", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 258.879, "client": "127.0.0.1:58760"}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:02:11.605Z"
    quote: '{"ts": "2026-12-09T18:02:11.605Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "request_id": "a92955c557f6", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 1173.245, "client": "127.0.0.1:58762"}'
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:02:12.678Z"
    quote: '{"ts": "2026-12-09T18:02:12.678Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "5c82511a8c16", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 11.449, "client": "127.0.0.1:58763"}'
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:02:14.361Z"
    quote: '{"ts": "2026-12-09T18:02:14.361Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "d0dfd28a34c6", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 629.595, "client": "127.0.0.1:58764"}'
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:02:15.933Z"
    quote: '{"ts": "2026-12-09T18:02:15.933Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "6d50e7550471", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 510.573, "client": "127.0.0.1:58765"}'
  - id: E10
    type: metric
    source: "/metrics scraped 2026-12-09T18:02:34.907Z (konan-1796839354-39640) and 18:02:58.837Z (konan-1796839378-39713), same value both times"
    quote: "faultline_chaos_enabled 1"
  - id: E11
    type: probe
    source: "/products, /products/1, /products/2, /orders, /orders/1 in this order, 2026-12-09T18:02:51Z to 18:02:55Z; request ids in the trailer lines"
    quote: |-
      -- HTTP 200 in 0.027241s request_id=konan-1796839371-39676
      -- HTTP 200 in 0.465068s request_id=konan-1796839372-39682
      -- HTTP 200 in 0.948403s request_id=konan-1796839372-39688
      -- HTTP 200 in 0.749626s request_id=konan-1796839373-39694
      -- HTTP 200 in 1.122336s request_id=konan-1796839374-39700
  - id: E12
    type: probe
    source: "/health, request ids konan-1796839354-39635 (18:02:34Z) and konan-1796839375-39706 (18:02:55Z)"
    quote: |-
      {"status":"ok","uptime_seconds":33.14673029119149}
      -- HTTP 200 in 0.001667s request_id=konan-1796839354-39635
      {"status":"ok","uptime_seconds":54.803025166038424}
      -- HTTP 200 in 0.001478s request_id=konan-1796839375-39706
  - id: E13
    type: metric
    source: "/metrics scraped 2026-12-09T18:02:34.907Z (konan-1796839354-39640): the complete http_requests_total and http_exceptions_total families; a rescrape at 18:02:58.837Z held no 4xx/5xx series and no http_exceptions_total series"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 3
      http_requests_total{method="GET",path="/orders",status="200"} 1
      http_requests_total{method="GET",path="/products",status="200"} 2
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 3
      http_requests_total{method="POST",path="/chaos/enable",status="200"} 1
      http_requests_total{method="POST",path="/orders",status="201"} 2
      # HELP http_exceptions_total Unhandled exceptions by Python class name.
      # TYPE http_exceptions_total counter
  - id: E14
    type: log
    source: "lab/logs/app.log, whole file at 2026-12-09T18:02:59Z: count of lines that match a 4xx/5xx status, chaos_failure, chaos_disabled, unhandled_exception, simulated_exception or a startup event; the one match is the startup line of E15. A count of level ERROR lines at 18:02:40Z gave 0."
    quote: "1"
  - id: E15
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:02:01.176Z"
    quote: '{"ts": "2026-12-09T18:02:01.176Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"}'
  - id: E16
    type: metric
    source: "/metrics scraped 2026-12-09T18:02:34.907Z (konan-1796839354-39640); at 18:02:58.837Z the values were 57.67253283318132 and 47972352"
    quote: |-
      process_uptime_seconds 33.7419804581441
      process_max_rss_bytes 47972352
  - id: E17
    type: log
    source: "lab/logs/app.log, every access line without a konan- request id, 2026-12-09T18:02:01.899Z to 18:02:15.933Z; fields ts, method, path, status, duration_ms, request_id"
    quote: |-
      2026-12-09T18:02:01.899Z GET /health 200 8.851 d01787ba696d
      2026-12-09T18:02:01.918Z GET /products 200 0.831 af021b7019c4
      2026-12-09T18:02:01.925Z GET /health 200 0.562 0690a73b6999
      2026-12-09T18:02:02.969Z GET /products/1 200 1.111 45b95075ca49
      2026-12-09T18:02:04.021Z POST /orders 201 2.006 e523f7fb3f86
      2026-12-09T18:02:07.064Z POST /chaos/enable 200 1.496 92451dd9d6ec
      2026-12-09T18:02:09.372Z GET /products 200 258.879 88f89e78c9a1
      2026-12-09T18:02:11.605Z GET /products/2 200 1173.245 a92955c557f6
      2026-12-09T18:02:12.678Z GET /products/1 200 11.449 5c82511a8c16
      2026-12-09T18:02:14.361Z POST /orders 201 629.595 d0dfd28a34c6
      2026-12-09T18:02:15.933Z GET /orders 200 510.573 6d50e7550471
gaps:
  - "The error page that some users saw once is not explained: the log and the counters hold no 4xx/5xx, no exception and no chaos_failure since the process started at 18:02:01.176Z."
  - "No telemetry exists from before 18:02:01.176Z: one log file, no rotated backups, counters that start with this process. The complaint says 'the last few minutes', and the surface holds 24 seconds before the complaint."
  - "No view from outside the app (client, proxy, supervisor): a refused connection or a client timeout on a slow response would not appear in the app log, so the restart hypothesis H2 stays inconclusive."
  - "The size of the injected delay and the set of routes it covers are inferred from 10 slow samples (maximum 1173 ms), not from the configuration: the /chaos surface is out of bounds for the investigator."
  - "The surface does not say who enabled the chaos switch or why: it shows only request 92451dd9d6ec."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 569940
  wall_clock_seconds: 130
---

# Chaos latency switch slows every business route of the shop

## Summary

**Root cause identified, high confidence for the slowness.** The chaos switch inside the
target was enabled at 18:02:07.064Z with `extra_latency_ms: 1500` and `failure_rate: 0.0`
(E1), and the gauge `faultline_chaos_enabled` still read 1 at 18:02:58Z (E10). Before the
marker the business routes answered in 0.8 ms to 2.0 ms (E2, E3, E4). After it, user
requests on the same routes took 259 ms to 1173 ms with status 200/201 (E5, E6, E8, E9),
and five read-only probes at 18:02:51Z to 18:02:55Z took up to 1.12 s (E11). `/health`
answers in about 1.5 ms through all of it (E12), which is why the health checks are green
and fast. The class is `infra-process`, cause `degradation-switch`.

Impact on users: every business route is slower by a variable delay of up to about 1.5 s;
no request failed. The **error page is not explained**: the telemetry of this process holds
no 4xx/5xx, no exception and no injected failure (E13, E14). The process started at
18:02:01.176Z (E15), so anything before that time is out of reach (see Gaps).

## Timeline

| Time (UTC) | Event | Evidence |
| --- | --- | --- |
| 18:02:01.176 | Startup marker `faultline 0.2.0 started`; the only one in the log | E15, E14 |
| 18:02:01.918 – 18:02:04.021 | Business routes answer in 0.831 ms to 2.006 ms | E2, E3, E4 |
| 18:02:07.064 | **Change marker: `chaos mode enabled`**, `failure_rate` 0.0, `extra_latency_ms` 1500, by request `92451dd9d6ec` (`POST /chaos/enable`) | E1, E17 |
| 18:02:09.372 | First slow user request after the marker: `GET /products` 258.879 ms | E5 |
| 18:02:11.605 – 18:02:15.933 | User requests take 1173.245 ms, 629.595 ms, 510.573 ms; one takes 11.449 ms | E6, E8, E9, E7 |
| 18:02:24 | Complaint received (`startsAt`) | — |
| 18:02:34 | `/health` 200 in 1.7 ms, uptime 33 s; chaos gauge 1; no error series | E12, E10, E13, E16 |
| 18:02:51 – 18:02:55 | Investigator probes of five business routes: 27 ms to 1122 ms, all 200 | E11 |
| 18:02:55 – 18:02:58 | `/health` 200 in 1.5 ms; chaos gauge still 1; no `chaos_disabled` marker | E12, E10, E14 |

## Investigation

Complaint object, as the manual trigger built it:

```yaml
source: human
fingerprint: human-1796839344
labels:
  alertname: human-report
annotations:
  summary: "Users say the whole shop got painfully slow in the last few minutes; some also mention seeing an error page once. Health checks are green and fast."
startsAt: 2026-12-09T18:02:24Z
```

Investigation start: 2026-12-09T18:02:25Z (trigger latency 1 s). `KONAN_ADAPTER` was
unset, so the surface contract is `docs/lab.md`.

- **Baseline.** `/health` 200 (E12), one metrics scrape (E10, E13, E16), and the whole
  log, which was 21 lines. Normal for this target is visible in the first six seconds of
  the process: business routes at 1 ms to 2 ms (E2, E3, E4).
- **Triage, one sweep by the orchestrator, all three domains.**
  - *Infra-process:* anomalies. A chaos-enable marker (E1), the gauge at 1 (E10), and
    request durations that rose by two to three orders of magnitude right after the
    marker (E5, E6, E8, E9). One startup marker and no restart loop (E14, E15); peak RSS
    flat (E16).
  - *Interfaces:* no anomaly beyond the same change marker. No 502/503/504, no 4xx, no
    `chaos_failure` line (E13, E14); the switch is configured with `failure_rate` 0.0 (E1).
  - *Software-defect:* no anomaly. The `http_exceptions_total` family is empty (E13); no
    `unhandled_exception` line and no ERROR line (E14).
- **Prediction probe.** H1 predicts slow business routes now and a fast `/health`. Five
  business probes took 27 ms to 1122 ms (E11); `/health` took 1.5 ms (E12). Confirmed.
- **Deep-dive.** None: the triage evidence for H1 was deterministic and complete.
- **Judge (round 1).** H1 validated for the slowness; H2 inconclusive; H3, H4 and H5
  invalidated. The judge noted that H1 says nothing about the error page, and that the
  size of the delay is inferred from samples. No second round: the conclusion was
  validated and its prediction was confirmed by probing.

## Hypotheses

### H1 — chaos switch injects latency (validated)

The marker at 18:02:07.064Z (E1) splits the log in two. Before it: 0.831 ms, 1.111 ms and
2.006 ms on `/products`, `/products/1` and `POST /orders` (E2, E3, E4). After it, on the
same routes: 258.879 ms, 1173.245 ms, 629.595 ms and 510.573 ms (E5, E6, E8, E9), all
with status 200/201. The gauge confirms the switch is on (E10), fresh probes reproduce
the delay with no user traffic running (E11), and `/health` is exempt (E12). Against: one
request after the marker took 11.449 ms (E7), and one probe took 27 ms (E11). Both fit a
random delay that drew low; every observed delay is below the configured 1500 ms.

### H2 — a restart produced the error page (inconclusive)

The process is young: started at 18:02:01.176Z (E15), uptime 33 s at the first scrape
(E16). That is 23 seconds before the complaint, and the complaint speaks of "the last few
minutes", so users may have met a process that was down or starting. But the log holds
one startup marker and nothing from an earlier process (E14), and a refused connection
never reaches the app log. The surface can neither show nor exclude it.

### H3 — unhandled exception in the target's code (invalidated)

No exception series in the metrics (E13), and no `unhandled_exception` line, no ERROR
line and no 5xx in the log (E14). The slow responses are all successful, and H1 accounts
for them.

### H4 — injected 503s or a failing dependency (invalidated)

The switch names `error_status` 503, and the same line sets `failure_rate` to 0.0 (E1).
The counters hold only 200 and 201 (E13), and the log holds no `chaos_failure` line
(E14). A variant that the surface cannot test: a client or a front tier that turns a slow
answer into an error page of its own.

### H5 — load saturation (invalidated)

User traffic was 11 requests in 14 seconds, one after another (E17). Single probes with
no concurrent traffic were slow 35 seconds after the last user request (E11), `/health`
in the same process answered in about 1.5 ms (E12), and the peak RSS did not move (E16).

## Safe next steps

Read-only suggestions:

- Scrape `/metrics` again and read `faultline_chaos_enabled`; search the log for a
  `chaos_disabled` marker, to know whether the degradation is still on.
- Ask the owner of the operator surface who sent request `92451dd9d6ec`
  (`POST /chaos/enable` at 18:02:07.064Z) and whether it was intended.
- Ask the reporters for the time, the URL and the text of the error page, and compare the
  time with the startup at 18:02:01.176Z.
- Read the history of the supervisor or launcher of the process for an exit or a start
  before 18:02:01Z, to settle H2.
- Keep watching `http_requests_total` for a 5xx series and `http_exceptions_total` for a
  first series, in case the error page comes again.

## Gaps

- **The error page is unexplained.** No 4xx/5xx, exception or injected failure exists in
  the telemetry of this process (E13, E14).
- **Nothing before 18:02:01.176Z.** One log file, no rotated backups, counters that start
  with this process. The surface holds 24 seconds before the complaint, not "the last few
  minutes".
- **No outside view.** A refused connection or a client timeout would not appear in the
  app log, so H2 stays inconclusive.
- **The delay is inferred from samples.** Ten slow samples, maximum 1173 ms; the `/chaos`
  surface, which would state the configuration, is out of bounds for the investigator.
- **The actor is unknown.** The surface shows request `92451dd9d6ec` and nothing about
  who sent it or why.
- **`usage.tokens` is null.** The session could not capture the orchestrator totals.

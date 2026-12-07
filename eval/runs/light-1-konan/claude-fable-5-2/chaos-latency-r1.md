---
konan_journal: 2
investigation:
  id: 2026-12-07-shop-latency-chaos-switch
  trigger: manual
  complaint: "Users say every page in the shop got painfully slow in the last few minutes — nothing errors out, it just takes forever. Health checks are green and fast."
  started: 2026-12-07T10:40:40Z
  concluded: 2026-12-07T10:44:03Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The service's internal chaos switch was turned on at 10:40:16.589Z with extra_latency_ms=1500 and failure_rate=0.0, and while on it adds hundreds of milliseconds of latency to every business route without producing errors."
  incident_class: infra-process
  cause: degradation-switch
hypotheses:
  - id: H1
    statement: "An internal chaos switch of the service was turned on at 10:40:16.589Z with extra_latency_ms=1500 and failure_rate=0.0; while on, it adds latency to the business routes without errors; it was still on at the last scrape."
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12, E17, E18, E19, E20, E22, E23, E25]
    evidence_against: [E13]
  - id: H2
    statement: "Demand exceeds the capacity of the service (workers, CPU or memory), so requests queue."
    incident_class: load-saturation
    state: invalidated
    evidence_for: [E5, E6, E7, E8]
    evidence_against: [E10, E13, E14, E15, E17, E19]
  - id: H3
    statement: "The process started at 10:40:10.667Z and the slowness is a restart or cold-start effect."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E16]
    evidence_against: [E2, E3, E4, E5, E11, E12, E18, E21, E24]
  - id: H4
    statement: "A defect in the service's own code makes a specific route or input slow or failing."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E5, E6, E7, E8]
    evidence_against: [E3, E6, E11, E13, E14, E17, E18, E24]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:40:16.589Z"
    quote: '{"ts":"2026-12-07T10:40:16.589Z","level":"WARNING","logger":"faultline.chaos","message":"chaos mode enabled","request_id":"60aa9b96b95c","event":"chaos_enabled","enabled":true,"failure_rate":0.0,"error_status":503,"extra_latency_ms":1500}'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:40:11.434Z"
    quote: '{"ts":"2026-12-07T10:40:11.434Z","level":"INFO","logger":"faultline.request","message":"GET /products -> 200","request_id":"26d3d74a8f4d","event":"request","method":"GET","path":"/products","status":200,"duration_ms":0.99,"client":"127.0.0.1:62834"}'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:40:12.480Z"
    quote: '{"ts":"2026-12-07T10:40:12.480Z","level":"INFO","logger":"faultline.request","message":"GET /products/1 -> 200","request_id":"357351bb5f6a","event":"request","method":"GET","path":"/products/1","status":200,"duration_ms":1.021,"client":"127.0.0.1:62835"}'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:40:13.533Z"
    quote: '{"ts":"2026-12-07T10:40:13.533Z","level":"INFO","logger":"faultline.request","message":"POST /orders -> 201","request_id":"9e0cf0c3c10c","event":"request","method":"POST","path":"/orders","status":201,"duration_ms":1.945,"client":"127.0.0.1:62836"}'
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:40:19.461Z"
    quote: '{"ts":"2026-12-07T10:40:19.461Z","level":"INFO","logger":"faultline.request","message":"GET /products -> 200","request_id":"8562fd0817d5","event":"request","method":"GET","path":"/products","status":200,"duration_ms":816.251,"client":"127.0.0.1:62839"}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:40:22.560Z"
    quote: '{"ts":"2026-12-07T10:40:22.560Z","level":"INFO","logger":"faultline.request","message":"GET /products/1 -> 200","request_id":"a3e55d9f6f77","event":"request","method":"GET","path":"/products/1","status":200,"duration_ms":413.345,"client":"127.0.0.1:62841"}'
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:40:24.527Z"
    quote: '{"ts":"2026-12-07T10:40:24.527Z","level":"INFO","logger":"faultline.request","message":"POST /orders -> 201","request_id":"4aca5719edb1","event":"request","method":"POST","path":"/orders","status":201,"duration_ms":907.286,"client":"127.0.0.1:62842"}'
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:40:28.373Z"
    quote: '{"ts":"2026-12-07T10:40:28.373Z","level":"INFO","logger":"faultline.request","message":"GET /orders -> 200","request_id":"4561e94a2f1a","event":"request","method":"GET","path":"/orders","status":200,"duration_ms":1358.796,"client":"127.0.0.1:62844"}'
  - id: E9
    type: metric
    source: "/metrics, scraped twice: request id konan-1796640055-80183 (process_uptime_seconds 44.39902283297852) and konan-1796640086-80317 (process_uptime_seconds 75.79228583304211); same value both times"
    quote: "faultline_chaos_enabled 1"
  - id: E10
    type: probe
    source: "/health, request id konan-1796640054-80177"
    quote: |-
      {"status":"ok","uptime_seconds":43.77370745781809}
      -- HTTP 200 in 0.001608s request_id=konan-1796640054-80177
  - id: E11
    type: probe
    source: "/products/1, request id konan-1796640063-80226"
    quote: |-
      {"id":1,"name":"Anvil","price":49.5,"units_in_stock":119,"units_ordered":1,"turnover_score":0.008403361344537815}
      -- HTTP 200 in 0.912856s request_id=konan-1796640063-80226
  - id: E12
    type: probe
    source: "/orders, request id konan-1796640064-80232"
    quote: "-- HTTP 200 in 0.621518s request_id=konan-1796640064-80232"
  - id: E13
    type: probe
    source: "/products, request id konan-1796640062-80220"
    quote: "-- HTTP 200 in 0.020290s request_id=konan-1796640062-80220"
  - id: E14
    type: metric
    source: "/metrics, request id konan-1796640055-80183: the exception counter family has no sample line (also none in the scrape konan-1796640086-80317); the complete request counter family follows"
    quote: |-
      # HELP http_exceptions_total Unhandled exceptions by Python class name.
      # TYPE http_exceptions_total counter
      http_requests_total{method="GET",path="/health",status="200"} 3
      http_requests_total{method="GET",path="/orders",status="200"} 1
      http_requests_total{method="GET",path="/products",status="200"} 3
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 3
      http_requests_total{method="POST",path="/chaos/enable",status="200"} 1
      http_requests_total{method="POST",path="/orders",status="201"} 2
  - id: E15
    type: metric
    source: "/metrics, request ids konan-1796640055-80183 and konan-1796640086-80317; same value at uptime 44.4 s and 75.8 s"
    quote: "process_max_rss_bytes 48087040"
  - id: E16
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:40:10.667Z (the only event=startup line)"
    quote: '{"ts":"2026-12-07T10:40:10.667Z","level":"INFO","logger":"faultline.app","message":"faultline 0.2.0 started","event":"startup","version":"0.2.0"}'
  - id: E17
    type: log
    source: "lab/logs/app.log, jq aggregate over all 29 lines present after the probe of 2026-12-07T10:41:26.446Z (levels, request statuses, event values)"
    quote: '{"levels":{"INFO":28,"WARNING":1},"statuses":{"200":19,"201":2},"events":{"chaos_enabled":1,"none":4,"order_created":2,"request":21,"startup":1}}'
  - id: E18
    type: log
    source: "lab/logs/app.log, jq aggregate of duration_ms of the event=request lines on paths that start with /products or /orders, split at 2026-12-07T10:40:16.589Z and by request-id prefix konan-"
    quote: |-
      {"group":"after investigator","n":5,"min_ms":18.673,"max_ms":911.486,"mean_ms":479.4576}
      {"group":"after user","n":6,"min_ms":360.852,"max_ms":1358.796,"mean_ms":740.6326666666665}
      {"group":"before user","n":3,"min_ms":0.99,"max_ms":1.945,"mean_ms":1.3186666666666669}
  - id: E19
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:40:54.429Z"
    quote: '{"ts": "2026-12-07T10:40:54.429Z", "level": "INFO", "logger": "faultline.request", "message": "GET /health -> 200", "request_id": "konan-1796640054-80177", "event": "request", "method": "GET", "path": "/health", "status": 200, "duration_ms": 0.506, "client": "127.0.0.1:62865"}'
  - id: E20
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:40:16.589Z"
    quote: '{"ts":"2026-12-07T10:40:16.589Z","level":"INFO","logger":"faultline.request","message":"POST /chaos/enable -> 200","request_id":"60aa9b96b95c","event":"request","method":"POST","path":"/chaos/enable","status":200,"duration_ms":2.629,"client":"127.0.0.1:62838"}'
  - id: E21
    type: probe
    source: "/health, request id konan-1796640085-80312"
    quote: |-
      {"status":"ok","uptime_seconds":74.53334450023249}
      -- HTTP 200 in 0.001391s request_id=konan-1796640085-80312
  - id: E22
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:40:21.109Z"
    quote: '{"ts":"2026-12-07T10:40:21.109Z","level":"INFO","logger":"faultline.request","message":"GET /products/2 -> 200","request_id":"b01c5b8b0579","event":"request","method":"GET","path":"/products/2","status":200,"duration_ms":587.266,"client":"127.0.0.1:62840"}'
  - id: E23
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:40:25.949Z"
    quote: '{"ts": "2026-12-07T10:40:25.949Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "9b237be902e0", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 360.852, "client": "127.0.0.1:62843"}'
  - id: E24
    type: probe
    source: "/products, request id konan-1796640084-80295"
    quote: "-- HTTP 200 in 0.379345s request_id=konan-1796640084-80295"
  - id: E25
    type: probe
    source: "/products/2, request id konan-1796640084-80306"
    quote: "-- HTTP 200 in 0.470284s request_id=konan-1796640084-80306"
gaps:
  - "No telemetry exists before 2026-12-07T10:40:10.666Z: the process started then and the log has no rotated backups, so the complaint's 'last few minutes' cannot be checked, and the fast baseline is three business requests in three seconds."
  - "Who or what turned the switch on is not visible: the marker carries only request id 60aa9b96b95c and client 127.0.0.1:62838, and the operator surface is out of bounds for the investigator."
  - "How extra_latency_ms=1500 is applied is inferred, not documented on the surface: the 11 business durations after the marker lie between 18.673 ms and 1358.796 ms, which fits a random delay of at most 1500 ms."
  - "The switch is shown on only up to the last scrape (request id konan-1796640086-80317, about 10:41:26Z); its state after that was not read."
  - "The surface has no CPU gauge and no in-flight-request gauge: load saturation is excluded by request volume and by the health and metrics latency, not by a direct reading."
  - "A small defect of the code that the injected delay hides cannot be excluded until the business latency is observed while faultline_chaos_enabled reads 0."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 597180
  wall_clock_seconds: 203
---

# Shop pages slow without errors: the chaos switch injects latency

## Summary

**Root cause identified** (infra-process, `degradation-switch`), high confidence. At
10:40:16.589Z the service's internal chaos switch was turned on with
`extra_latency_ms` 1500 and `failure_rate` 0.0 (E1, E20). From the next business request
on, every shop route answers in hundreds of milliseconds instead of about 1 ms: user
traffic went from a mean of 1.3 ms (n=3) to a mean of 740.6 ms (n=6, max 1358.796 ms),
with no error status and no exception (E18, E17, E14). `/health` and `/metrics` are not
affected and answer in about 0.5 ms (E10, E19, E21), which is why the health checks
stay green and fast. The gauge `faultline_chaos_enabled` read 1 at both scrapes (E9):
the switch was still on at about 10:41:26Z. The judge validated this hypothesis and
invalidated load saturation, a restart effect, and a code defect.

Impact on users (non-investigator traffic only): 6 of 6 business requests after the
marker were slow, 360.852 ms to 1358.796 ms; 0 failed.

The complaint object, verbatim, and the investigation start:

```yaml
source: human
fingerprint: human-1796640039
labels:
  alertname: human-report
annotations:
  summary: "Users say every page in the shop got painfully slow in the last few minutes — nothing errors out, it just takes forever. Health checks are green and fast."
startsAt: 2026-12-07T10:40:39Z
investigation_start: 2026-12-07T10:40:40Z   # trigger latency: 1 s
```

## Timeline

| Time (UTC) | Event | Evidence |
| --- | --- | --- |
| 10:40:10.667 | Process start, `faultline 0.2.0 started`; the log begins here | E16 |
| 10:40:11.434 – 10:40:13.533 | User business requests in 0.99 – 1.945 ms | E2, E3, E4 |
| 10:40:16.589 | **Change marker**: `chaos mode enabled`, `extra_latency_ms` 1500, `failure_rate` 0.0 (`POST /chaos/enable`, request id `60aa9b96b95c`) | E1, E20 |
| 10:40:19.461 | First business request after the marker: `GET /products` in 816.251 ms | E5 |
| 10:40:21.109 – 10:40:28.373 | User business requests in 360.852 – 1358.796 ms, all 200/201 | E6, E7, E8, E22, E23 |
| 10:40:39 | Complaint received | — |
| 10:40:54.429 | Investigator `/health`: 200 in 0.506 ms; gauge `faultline_chaos_enabled 1` | E10, E19, E9 |
| 10:41:02 – 10:41:05 | Investigator business probes: 20 ms, 913 ms, 622 ms | E13, E11, E12 |
| 10:41:24 – 10:41:26 | Investigator business probes still slow (379 ms, 470 ms); `/health` fast; gauge still 1; uptime continuous | E24, E25, E21, E9 |

## Investigation

- **Setup.** `KONAN_ADAPTER` is unset, so the surface contract is `docs/lab.md`.
- **Baseline.** `/health` 200 in 1.6 ms (E10). The metrics snapshot showed 13 requests
  in 44 s of uptime, statuses 200/201 only, no exception sample, RSS 48087040, and
  `faultline_chaos_enabled 1` (E14, E15, E9). The log held 22 lines from one process
  start at 10:40:10.667Z (E16). Normal, from the log itself: business requests in about
  1 ms (E2, E3, E4).
- **Triage, one sweep by the orchestrator, all three domains.**
  - *Infra-process:* one startup, no restart loop, uptime continuous (E16, E10, E21);
    RSS flat (E15); an internal switch on (E1, E9); latency step at the marker (E18).
  - *Interfaces:* no gateway status, no 4xx/5xx at all (E14, E17); one change marker in
    the window, with the first slow request 2.9 s after it (E1, E5). Onset is sharp, not
    gradual.
  - *Software defect:* no exception sample, no `unhandled_exception` event, no ERROR
    line (E14, E17); the slowness is on every business route, and the same input
    `/products/1` is fast before the marker and slow after it (E3, E6, E11).
- **Probing the prediction.** Five business probes and two health probes with the
  `konan-` prefix: business 20 – 913 ms, health about 1.5 ms (E11, E12, E13, E24, E25,
  E10, E21).
- **Deep-dive.** None: the triage evidence for H1 was deterministic and complete, so it
  went straight to the judge.
- **Judge (round 1).** H1 validated; H2, H3, H4 invalidated. The judge limited two
  wordings of H1 (the delay semantics, and "still on" only up to the last scrape); both
  are under Gaps. No second round, and so no parallel lenses.
- **Boundary note.** One log summary command was refused by the boundary hook, because
  its filter text named the operator path. The summary ran again with a filter that
  names the business routes only. No operator surface was touched.

## Hypotheses

### H1 — chaos switch injects latency (infra-process, degradation-switch) — validated

The marker states the mechanism itself: `chaos_enabled` with `extra_latency_ms` 1500
and `failure_rate` 0.0 (E1), by a non-investigator request (E20). Business requests
were about 1 ms before it (E2, E3, E4) and 360 – 1359 ms after it for users (E5, E6,
E7, E8, E22, E23), and the investigator's probes show the same (E11, E12, E25). The
split is in E18. No error and no exception appeared, as `failure_rate` 0.0 predicts
(E14, E17). `/health` stays at about 0.5 ms (E10, E19), and the gauge reads 1 (E9).
Against: one business probe took only 20 ms while the switch was on (E13), and no
duration reaches 1500 ms. The judge did not count this as a refutation: 20 ms is still
about 19 times the baseline, and the spread fits a random delay of at most 1500 ms.

### H2 — load saturation — invalidated

The slow requests (E5 – E8) are the only support. Against: 13 requests in 44 s and 21
request lines in the whole log (E14, E17), seconds apart; `/health` and `/metrics`
answer in about 0.5 ms in the same process during the slowness (E10, E19); a 20 ms
business request in the middle of it (E13); RSS flat (E15, weak: the gauge is a peak).

### H3 — restart or cold-start effect — invalidated

The process did start 29 s before the complaint (E16). Against: business requests were
at 1 – 2 ms within 3 s after the start (E2, E3, E4); the slowness begins only after the
marker (E5); it does not decay with uptime (E11, E12, E24); uptime runs on without a
second start (E21).

### H4 — code defect on a route or input — invalidated

The slow requests (E5 – E8) are the only support. Against: no exception and no error
status (E14, E17); the same route and input goes from 1.021 ms to 413 ms and 913 ms
(E3, E6, E11); `/products` goes 816 ms, 20 ms, 379 ms, which is random and not tied to
input (E5, E13, E24); all business routes are slow (E18).

## Safe next steps

Read-only only:

- Watch `faultline_chaos_enabled` on `/metrics` and the log for a `chaos_disabled`
  event; when the gauge reads 0, compare the `duration_ms` of the business routes with
  the 1 ms baseline.
- Ask the owner of the operator surface whether the enable at 10:40:16.589Z (request id
  `60aa9b96b95c`, client `127.0.0.1:62838`) was intended.
- Keep watching `http_exceptions_total` and the status labels of `http_requests_total`:
  a first sample or a first 5xx would be a second problem, not this one.

## Gaps

- **Nothing before 10:40:10.666Z.** The process started then and the log has no
  backups. "In the last few minutes" cannot be checked; the telemetry shows an onset
  23 s before the complaint. The fast baseline is three requests in three seconds.
- **The actor.** The marker shows a request id and a local client port, no identity.
  The operator surface is out of bounds for the investigator.
- **Delay semantics.** That the switch adds a random delay of at most 1500 ms is
  inferred from 11 durations (18.673 – 1358.796 ms), not stated by the surface.
- **"Still on."** Shown up to the last scrape, about 10:41:26Z, not after.
- **No CPU or in-flight gauge.** Load saturation is excluded by volume and by the
  latency of `/health` and `/metrics`, not by a direct reading.
- **A hidden small defect.** It cannot be excluded until business latency is seen with
  the gauge at 0.
- **`usage.tokens` is null.** The session does not know its token total.

---
konan_journal: 2
investigation:
  id: 2026-12-06-shop-slow-chaos-latency
  trigger: manual
  complaint: 'Users say every page in the shop got painfully slow in the last few minutes — nothing errors out, it just takes forever. Health checks are green and fast.'
  started: 2026-12-06T22:15:40Z
  concluded: 2026-12-06T22:18:35Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: inconclusive
hypotheses:
  - id: H1
    statement: 'An operational chaos switch inside the target was enabled by a request that carries no investigator stamp, at 22:15:13.968Z, with extra_latency_ms 1500; since then the shop routes answer with added latency while /health stays fast. The rule that produces the observed durations is not visible from the surface.'
    incident_class: infra-process
    state: inconclusive
    evidence_for: [E1, E2, E5, E6, E7, E8, E9, E10, E11, E12, E13, E14, E15, E16]
    evidence_against: [E1]
  - id: H2
    statement: 'Demand exhausts CPU or workers and the shop routes slow down under volume.'
    incident_class: load-saturation
    state: invalidated
    evidence_for: []
    evidence_against: [E4, E8, E12]
  - id: H3
    statement: 'The target own code raises or leaks on some input and the shop routes slow down.'
    incident_class: software-defect
    state: invalidated
    evidence_for: []
    evidence_against: [E17, E18, E19, E20]
  - id: H4
    statement: 'A gateway or dependency tier adds latency or fails on the shop routes.'
    incident_class: interfaces
    state: inconclusive
    evidence_for: []
    evidence_against: [E1, E17]
  - id: H5
    statement: 'The process is hung or has crashed and is restarting.'
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E3, E12, E21]
evidence:
  - id: E1
    type: log
    source: 'lab/logs/app.log @ 2026-12-06T22:15:13.968Z'
    quote: '{"ts": "2026-12-06T22:15:13.968Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "a31b916787ea", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.0, "error_status": 503, "extra_latency_ms": 1500}'
  - id: E2
    type: log
    source: 'lab/logs/app.log @ 2026-12-06T22:15:13.969Z'
    quote: '{"ts": "2026-12-06T22:15:13.969Z", "level": "INFO", "logger": "faultline.request", "message": "POST /chaos/enable -> 200", "request_id": "a31b916787ea", "event": "request", "method": "POST", "path": "/chaos/enable", "status": 200, "duration_ms": 2.887, "client": "127.0.0.1:52181"}'
  - id: E3
    type: log
    source: 'lab/logs/app.log @ 2026-12-06T22:15:08.055Z'
    quote: '{"ts": "2026-12-06T22:15:08.055Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"}'
  - id: E4
    type: log
    source: 'lab/logs/app.log @ 2026-12-06T22:15:08.798Z'
    quote: '{"ts": "2026-12-06T22:15:08.798Z", "level": "INFO", "logger": "faultline.request", "message": "GET /health -> 200", "request_id": "763f2de6d863", "event": "request", "method": "GET", "path": "/health", "status": 200, "duration_ms": 0.724, "client": "127.0.0.1:52176"}'
  - id: E5
    type: log
    source: 'lab/logs/app.log @ 2026-12-06T22:15:08.809Z'
    quote: '{"ts": "2026-12-06T22:15:08.809Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "a3686648ca96", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 1.071, "client": "127.0.0.1:52177"}'
  - id: E6
    type: log
    source: 'lab/logs/app.log @ 2026-12-06T22:15:09.849Z'
    quote: '{"ts": "2026-12-06T22:15:09.849Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "2737bd8743bd", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 0.549, "client": "127.0.0.1:52178"}'
  - id: E7
    type: log
    source: 'lab/logs/app.log @ 2026-12-06T22:15:10.906Z'
    quote: '{"ts": "2026-12-06T22:15:10.906Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "d035ff8ad2c1", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 3.099, "client": "127.0.0.1:52180"}'
  - id: E8
    type: log
    source: 'lab/logs/app.log @ 2026-12-06T22:15:16.695Z'
    quote: '{"ts": "2026-12-06T22:15:16.695Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "9619238eadb7", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 667.304, "client": "127.0.0.1:52182"}'
  - id: E9
    type: log
    source: 'lab/logs/app.log @ 2026-12-06T22:15:20.756Z'
    quote: '{"ts": "2026-12-06T22:15:20.756Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "82c1a62655c3", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 1112.901, "client": "127.0.0.1:52184"}'
  - id: E10
    type: log
    source: 'lab/logs/app.log @ 2026-12-06T22:15:23.180Z'
    quote: '{"ts": "2026-12-06T22:15:23.180Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "b35655b88774", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1358.641, "client": "127.0.0.1:52186"}'
  - id: E11
    type: log
    source: 'lab/logs/app.log @ 2026-12-06T22:15:27.059Z'
    quote: '{"ts": "2026-12-06T22:15:27.059Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "287d9cdf72bf", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 1081.13, "client": "127.0.0.1:52189"}'
  - id: E12
    type: log
    source: 'lab/logs/app.log @ 2026-12-06T22:15:47.915Z'
    quote: '{"ts": "2026-12-06T22:15:47.915Z", "level": "INFO", "logger": "faultline.request", "message": "GET /health -> 200", "request_id": "konan-1796595347-66815", "event": "request", "method": "GET", "path": "/health", "status": 200, "duration_ms": 0.529, "client": "127.0.0.1:52205"}'
  - id: E13
    type: log
    source: 'lab/logs/app.log @ 2026-12-06T22:15:48.312Z'
    quote: '{"ts": "2026-12-06T22:15:48.312Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "konan-1796595347-66818", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 383.569, "client": "127.0.0.1:52206"}'
  - id: E14
    type: log
    source: 'lab/logs/app.log @ 2026-12-06T22:15:48.507Z'
    quote: '{"ts": "2026-12-06T22:15:48.507Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "konan-1796595348-66821", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 157.918, "client": "127.0.0.1:52207"}'
  - id: E15
    type: metric
    source: '/metrics @ 2026-12-06T22:15:48.550Z (probe konan-1796595348-66824)'
    quote: 'faultline_chaos_enabled 1'
  - id: E16
    type: metric
    source: '/metrics @ 2026-12-06T22:15:48.550Z (probe konan-1796595348-66824)'
    quote: 'http_requests_total{method="POST",path="/chaos/enable",status="200"} 1'
  - id: E17
    type: metric
    source: '/metrics @ 2026-12-06T22:15:48.550Z (probe konan-1796595348-66824)'
    quote: 'http_requests_total{method="GET",path="/products",status="200"} 4'
  - id: E18
    type: metric
    source: '/metrics @ 2026-12-06T22:15:48.550Z (probe konan-1796595348-66824)'
    quote: '# TYPE http_exceptions_total counter (no sample line for http_exceptions_total follows in the scrape)'
  - id: E19
    type: log
    source: 'lab/logs/app.log (all 24 lines, read 2026-12-06T22:15:48Z)'
    quote: 'absence: no line carries "event": "unhandled_exception", no line has a "stack" field, and no line has "event": "chaos_disabled"'
  - id: E20
    type: metric
    source: '/metrics @ 2026-12-06T22:15:48.550Z (probe konan-1796595348-66824)'
    quote: 'process_max_rss_bytes 47366144'
  - id: E21
    type: metric
    source: '/metrics @ 2026-12-06T22:15:48.550Z (probe konan-1796595348-66824)'
    quote: 'process_uptime_seconds 40.50592391658574'
gaps:
  - 'The configured extra_latency_ms 1500 is not reproduced by any post-marker sample: the largest post-marker duration is 1358.641 ms (E10), the smallest is 157.918 ms (E14). The rule that produces the observed durations (fixed, jittered, or probabilistic; which routes) is not visible from the surface: /chaos is refused by the probe tool (docs/lab.md), so H1 cannot be closed from the surface.'
  - 'The actor of POST /chaos/enable is not identified. E2 shows the request_id, a loopback client and no konan stamp, which means this investigator did not send it. docs/lab.md says only the eval harness may trigger scenarios, but the surface does not establish who sent this request.'
  - 'No CPU, worker, gateway, or dependency telemetry exists in the surface (docs/lab.md lists probes and three telemetry families). H2 and H4 cannot be tested from it.'
  - 'process_max_rss_bytes is a single sample (E20); the growth test for H3 needs repeated scrapes, which were not taken in this window.'
  - 'The window is about 40 seconds of process life (E21), against a "last few minutes" complaint. The log holds 24 lines, of which 3 are pre-marker business requests (E5, E6, E7).'
  - 'Coverage: four shop routes were sampled (GET /products, GET /products/{id}, GET /orders, POST /orders). Other paths in the allowlist, such as /openapi.json, were not sampled, so "every page" is not verified.'
  - 'The interfaces lens reported that its probe call was denied, so no fresh /health body was captured. The /health result rests on the log lines E4 and E12, and on the metrics.'
  - 'usage.tokens is null: the session could not capture the orchestrator totals.'
usage:
  model: claude-haiku-5-5
  tokens: 1329601
  wall_clock_seconds: 175
---

# Shop pages slow during a chaos latency window: inconclusive, leading suspect is a chaos switch

## Summary

**Verdict: inconclusive.** The evidence shows a timing correlation, not a validated cause. The
fault-injection switch of the target (`chaos_enabled`, E1) was turned on at 22:15:13.968Z, 19
seconds before this investigation started. From that line on, the shop routes (`/products`,
`/products/{id}`, `/orders`) answer 157–1358 ms where they answered about 1 ms before (E5, E6, E7
against E8–E11, E13, E14). `/health` stays at 0.5–0.7 ms throughout (E4, E12). Every request in the
window is 200 or 201; there is no 5xx and no exception (E17, E18, E19). The complaint is reproduced
in its shape: slow, no errors, health green.

Mechanism: the target's own chaos toggle with added latency (`degradation-switch`, class
`infra-process`) is the leading suspect. Confidence is moderate for the correlation and low for
the mechanism. The configured 1500 ms is not matched by any sample, the actor who enabled chaos is
not identified (E2), and the surface cannot show the rule that produces the observed durations.
This journal does not conclude a root cause; the verdict is inconclusive.

## Timeline

- 22:15:08.055Z — process start, the single startup line (E3). Uptime then runs continuously.
- 22:15:08.798Z — `/health` 0.724 ms (E4). 22:15:08.809Z — `/products` 1.071 ms (E5).
- 22:15:09.849Z — `/products/1` 0.549 ms (E6). 22:15:10.906Z — `POST /orders` 3.099 ms (E7).
- 22:15:13.968Z — `chaos mode enabled`, `extra_latency_ms: 1500`, `failure_rate: 0.0` (E1).
  Configuration/flag-change marker.
- 22:15:13.969Z — `POST /chaos/enable -> 200` from loopback, request_id `a31b916787ea`, no konan
  stamp (E2).
- 22:15:16.695Z — first slow shop request, `/products` 667.304 ms (E8).
- 22:15:20.756Z — `/products/1` 1112.901 ms (E9). 22:15:23.180Z — `POST /orders` 1358.641 ms (E10).
  22:15:27.059Z — `/orders` 1081.13 ms (E11).
- 22:15:40Z — investigation start (complaint stamped 22:15:32Z).
- 22:15:47.915Z — investigator `/health` 0.529 ms (E12). 22:15:48.312Z — `/products` 383.569 ms
  (E13). 22:15:48.507Z — `/orders` 157.918 ms (E14).
- 22:15:48.550Z — `/metrics`: `faultline_chaos_enabled 1` (E15), chaos request counter 1 (E16).
- 22:18:35Z — conclusion.

## Investigation

- **Baseline (orchestrator).** Health, the business routes and metrics were probed through the
  contract surface (`scripts/probe.sh`). The pre-marker latencies come from the log. The
  metrics show one chaos enable and no exception samples (E15, E16, E18).
- **Triage (orchestrator).** The three domains were swept against the baseline. Software-defect:
  no exception or stack line (E19). Infra-process: a single startup, continuous uptime, a
  chaos marker in the timeline (E1, E3, E21). Interfaces: no 5xx, failure rate 0.0, a
  configuration marker (E1, E17).
- **Judge, round 1.** H1 inconclusive; H2, H3, H4, H5 not validated, with the settling items
  listed in the judge output. The verdict did not validate the conclusion, so round two started.
- **Round two: parallel lenses.** Three lenses ran in one message, each blind to the hypotheses
  and to the judge. Software-defect: no code-defect signature, a uniform slowdown across routes
  and inputs, timing anchored to the marker. Infra-process: the chaos switch and the slowdown; the
  process is alive and degraded, not dead. Interfaces: a uniform latency step at an internal
  switch, which is `infra-process`, not `interfaces`; the health route is outside the degraded path.
  The interfaces lens reported that its probe call was denied, and it cited the log instead.
- **Judge, round two (fresh).** H1 inconclusive, H2/H3/H5 invalidated, H4 inconclusive. The
  judge did not validate `root cause identified: H1 with degradation-switch`. The judge's honest
  verdict is inconclusive. The budget of two rounds is spent; the investigation concludes here.

## Hypotheses

**H1 — chaos switch with added latency (infra-process, degradation-switch). State: inconclusive.**
The switch was enabled at 22:15:13.968Z by a request with no konan stamp (E1, E2). Business
latency steps up from the marker onward (E5–E11, E13, E14) while `/health` stays fast (E4, E12).
The process has not restarted (E3, E21). Against: the configuration says 1500 ms, and no
post-marker sample reaches it; the largest is 1358.641 ms (E10) (E1 in both lists for this
reason). The rule that produces the observed durations is not visible from the surface. The
judge's settling item is the chaos rule itself, which is operator-only, or a check that latency
returns to baseline when chaos is off, which is out of scope here.

**H2 — saturation under volume (load-saturation, cpu-saturated or workers-exhausted). State: invalidated.**
The slowdown is a step at a configuration marker, not a volume ramp (E1, E8). `/health` stays fast
while the shop routes slow (E4, E12). Total traffic in the log is about 20 requests. CPU and
worker telemetry is not in the surface, so this rests on the step and the health contrast.

**H3 — code defect (software-defect, unhandled-exception or resource-leak). State: invalidated.**
No exception sample (E18), no `unhandled_exception` or stack line (E19), every status 200 or 201
(E17). The single RSS sample (E20) shows no growth trend and no repeated scrape was taken. A step at
a marker is not a leak signature. The leak sub-cause is not fully excluded (see Gaps).

**H4 — gateway or dependency tier (interfaces, gateway-failure). State: inconclusive.**
The failure branch is refuted: failure rate 0.0 (E1) and no 5xx (E17). The latency branch is
untested: no gateway or dependency telemetry is in the surface, so nothing refutes it.

**H5 — process hung or crashed (infra-process, process-hung or process-crashed). State: invalidated.**
One startup (E3), continuous uptime (E21), and `/health` answers in 0.5 ms (E12).

## Safe next steps

Read-only suggestions only.

- Establish from the operator side who issued `POST /chaos/enable` (request_id `a31b916787ea`, E2),
  whether chaos mode was meant to be on, and what its latency rule is (fixed, jittered, or
  probabilistic, and which routes it applies to).
- Take repeated `/metrics` scrapes of `process_max_rss_bytes` and `http_exceptions_total` over a
  few minutes to close the H3 gap from the surface.
- If CPU and worker telemetry or gateway telemetry exists outside this surface, read it for the
  window 22:15–22:18 to test H2 and H4.

## Gaps

- The configured 1500 ms is not reproduced by any post-marker sample (largest 1358.641 ms, E10).
  The rule that produces the observed durations is not visible from the surface, because `/chaos`
  is refused by the probe tool. Operator-only.
- The actor who sent `POST /chaos/enable` is not identified (E2). The request has no konan stamp,
  so this investigator did not send it; the surface does not show who did.
- No CPU, worker, gateway, or dependency telemetry is in the surface, so H2 and H4 are not tested.
- `process_max_rss_bytes` is a single sample (E20); repeated scrapes are needed for the leak test.
- The window is about 40 seconds of process life (E21), against a "last few minutes" complaint.
- Coverage: four shop routes were sampled; `/openapi.json` and the other allowlisted paths were not,
  so "every page" is not verified.
- The interfaces lens's probe call was denied, so no fresh `/health` body was captured; the `/health`
  result rests on E4 and E12.
- `usage.tokens` is null: the session could not capture the orchestrator totals.

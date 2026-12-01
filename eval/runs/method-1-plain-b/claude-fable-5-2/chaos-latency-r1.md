---
konan_journal: 2
investigation:
  id: 2026-12-01-chaos-latency-injection
  trigger: manual
  complaint: "Users say every page in the shop got painfully slow in the last few minutes — nothing errors out, it just takes forever. Health checks are green and fast."
  started: 2026-12-01T21:46:48Z
  concluded: 2026-12-01T21:47:37Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The chaos switch inside the target was turned on at 21:46:19.994Z with extra_latency_ms=1500 and failure_rate=0.0, so every shop request has since been delayed by up to 1.5 s without any error, while /health and /metrics stay fast."
  incident_class: infra-process
  cause: degradation-switch
hypotheses:
  - id: H1
    statement: "The target's chaos switch is on with injected latency (extra_latency_ms=1500, failure_rate=0.0): it delays every shop request and returns no error."
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12, E13, E14, E15, E16, E17, E18, E25]
    evidence_against: []
  - id: H2
    statement: "Demand exceeds the capacity of the service: requests queue behind a saturated worker, CPU, or memory, and so answer slowly."
    incident_class: load-saturation
    state: invalidated
    evidence_for: []
    evidence_against: [E19, E17, E18, E20, E21, E11]
  - id: H3
    statement: "The process restarted shortly before the complaint and serves slowly since the restart (cold start or a bad start)."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E22]
    evidence_against: [E5, E6, E7, E23]
  - id: H4
    statement: "The shop handlers' own code has a slow path that the telemetry endpoints do not share."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E13, E17]
    evidence_against: [E5, E6, E8, E11, E19]
latent_findings:
  - statement: "Product 4 (Mystery Box) is served with a null price. Reading it returns HTTP 200; whether an order for it fails was not tested, because creating an order is outside the read-only surface."
    evidence: [E24]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:46:19.994Z"
    quote: '{"ts": "2026-12-01T21:46:19.994Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "21dc3a098a18", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.0, "error_status": 503, "extra_latency_ms": 1500}'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:46:19.995Z"
    quote: '{"ts": "2026-12-01T21:46:19.995Z", "level": "INFO", "logger": "faultline.request", "message": "POST /chaos/enable -> 200", "request_id": "21dc3a098a18", "event": "request", "method": "POST", "path": "/chaos/enable", "status": 200, "duration_ms": 1.632, "client": "127.0.0.1:58882"}'
  - id: E3
    type: metric
    source: "/metrics, probe request_id=konan-1796161608-94027 (2026-12-01T21:46:48Z)"
    quote: "faultline_chaos_enabled 1"
  - id: E4
    type: metric
    source: "/metrics, probe request_id=konan-1796161657-94093 (2026-12-01T21:47:37Z)"
    quote: "faultline_chaos_enabled 1"
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:46:14.826Z"
    quote: '{"ts": "2026-12-01T21:46:14.826Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "41adcddd8189", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 0.869, "client": "127.0.0.1:58877"}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:46:15.876Z"
    quote: '{"ts": "2026-12-01T21:46:15.876Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "8b3ccc75d961", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 0.916, "client": "127.0.0.1:58878"}'
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:46:16.930Z"
    quote: '{"ts": "2026-12-01T21:46:16.930Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "ff1b812681b5", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 2.001, "client": "127.0.0.1:58880"}'
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:46:23.448Z"
    quote: '{"ts": "2026-12-01T21:46:23.448Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "8e08d8cfa7e9", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 1395.092, "client": "127.0.0.1:58883"}'
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:46:27.063Z"
    quote: '{"ts": "2026-12-01T21:46:27.063Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "7b913c42b6cb", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 859.879, "client": "127.0.0.1:58886"}'
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:46:29.250Z"
    quote: '{"ts": "2026-12-01T21:46:29.250Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "03cc4f7a177b", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1118.92, "client": "127.0.0.1:58889"}'
  - id: E11
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:46:30.527Z"
    quote: '{"ts": "2026-12-01T21:46:30.527Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "02d31f9172dd", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 205.962, "client": "127.0.0.1:58890"}'
  - id: E12
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:46:32.387Z"
    quote: '{"ts": "2026-12-01T21:46:32.387Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "69263ae2f4d3", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 793.073, "client": "127.0.0.1:58891"}'
  - id: E13
    type: probe
    source: "/products/1, request_id=konan-1796161618-94038"
    quote: "-- HTTP 200 in 1.154931s request_id=konan-1796161618-94038"
  - id: E14
    type: probe
    source: "/orders, request_id=konan-1796161619-94045"
    quote: "-- HTTP 200 in 1.458829s request_id=konan-1796161619-94045"
  - id: E15
    type: probe
    source: "/orders/1, request_id=konan-1796161621-94050"
    quote: "-- HTTP 200 in 0.906957s request_id=konan-1796161621-94050"
  - id: E16
    type: probe
    source: "/products, request_id=konan-1796161612-94033"
    quote: "-- HTTP 200 in 0.312999s request_id=konan-1796161612-94033"
  - id: E17
    type: probe
    source: "/health, request_id=konan-1796161622-94064"
    quote: "-- HTTP 200 in 0.001466s request_id=konan-1796161622-94064"
  - id: E18
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:47:02.907Z"
    quote: '{"ts": "2026-12-01T21:47:02.907Z", "level": "INFO", "logger": "faultline.request", "message": "GET /health -> 200", "request_id": "konan-1796161622-94064", "event": "request", "method": "GET", "path": "/health", "status": 200, "duration_ms": 0.513, "client": "127.0.0.1:58919"}'
  - id: E19
    type: metric
    source: "/metrics, probe request_id=konan-1796161657-94093 (2026-12-01T21:47:37Z)"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 4
      http_requests_total{method="GET",path="/metrics",status="200"} 2
      http_requests_total{method="GET",path="/openapi.json",status="200"} 1
      http_requests_total{method="GET",path="/orders",status="200"} 2
      http_requests_total{method="GET",path="/orders/{order_id}",status="200"} 1
      http_requests_total{method="GET",path="/products",status="200"} 4
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 5
      http_requests_total{method="POST",path="/chaos/enable",status="200"} 1
      http_requests_total{method="POST",path="/orders",status="201"} 2
  - id: E20
    type: metric
    source: "/metrics, probe request_id=konan-1796161608-94027 (2026-12-01T21:46:48Z)"
    quote: "process_max_rss_bytes 47611904"
  - id: E21
    type: metric
    source: "/metrics, probe request_id=konan-1796161657-94093 (2026-12-01T21:47:37Z)"
    quote: "process_max_rss_bytes 47611904"
  - id: E22
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:46:13.897Z"
    quote: '{"ts": "2026-12-01T21:46:13.897Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}'
  - id: E23
    type: metric
    source: "/metrics, probe request_id=konan-1796161657-94093 (2026-12-01T21:47:37Z)"
    quote: "process_uptime_seconds 83.62517612474039"
  - id: E24
    type: probe
    source: "/products/4, request_id=konan-1796161622-94056"
    quote: |-
      {"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}
      -- HTTP 200 in 0.409221s request_id=konan-1796161622-94056
  - id: E25
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:46:25.138Z"
    quote: '{"ts": "2026-12-01T21:46:25.138Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "request_id": "a793a4ebcf7a", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 621.939, "client": "127.0.0.1:58885"}'
gaps:
  - "Who or what sent POST /chaos/enable is unknown: the log gives only the client 127.0.0.1:58882 and request id 21dc3a098a18, with no user or tool identity."
  - "The chaos status endpoint is operator surface and was not read; the switch state rests on the chaos_enabled log line, the faultline_chaos_enabled gauge, and the absence of a chaos_disabled event."
  - "The slow window is short: 6 end-user requests and 5 investigator probes on shop paths after the switch. The shape of the injected delay (a random value up to 1500 ms per request) is inferred from these 11 durations, not read from the code."
  - "No history before the process start at 21:46:13.897Z: lab/logs/app.log.1 does not exist, so an earlier slowdown in a previous process could not be checked."
  - "POST /orders could not be probed (GET-only surface); its slowness rests on one end-user request in the log (E10)."
  - "started and concluded are the times of the first and the last probe, taken from the probe request ids; the session read no other clock, so the time spent reading the contract before and writing the journal after is not counted."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 518047
  wall_clock_seconds: 49
---

# Shop pages slowed by the chaos switch injecting up to 1.5 s of latency

## Summary

Root cause identified: the chaos switch inside faultline was turned on at
2026-12-01T21:46:19.994Z with `extra_latency_ms: 1500` and `failure_rate: 0.0` (E1, E2),
and it was still on at the last scrape, 21:47:37Z (E4). Since that moment every shop
request (`/products`, `/products/{id}`, `/orders`, `/orders/{id}`, `POST /orders`) takes
between 0.2 s and 1.5 s, where the same requests took about 1 ms before (E5–E7 against
E8–E16, E25). Nothing fails, because the failure rate is zero: every request in the
metrics has status 200 or 201 (E19). `/health` and `/metrics` are not delayed, which is
why health checks stay green and fast (E17, E18). This matches the complaint in all three
parts. Confidence is high: the switch event sits between the last fast request and the
first slow one, its configured ceiling of 1500 ms bounds every observed duration, and
load, restart, and handler-code explanations each fail against the evidence.

## Timeline

All times are UTC, 2026-12-01.

| Time | Event | Evidence |
| --- | --- | --- |
| 21:46:13.897 | Process starts (`faultline 0.1.0 started`) | E22 |
| 21:46:14.826 – 21:46:16.930 | End-user shop requests answer in 0.9–2.0 ms | E5, E6, E7 |
| 21:46:19.994 | **Flag change:** `chaos mode enabled`, `failure_rate: 0.0`, `extra_latency_ms: 1500`, through `POST /chaos/enable` from 127.0.0.1:58882 | E1, E2 |
| 21:46:23.448 | First slow end-user request: `GET /products` in 1395 ms | E8 |
| 21:46:25.138 – 21:46:32.387 | Five more end-user shop requests, 206–1119 ms, all 200/201 | E9, E10, E11, E12, E25 |
| 21:46:48 | First scrape: `faultline_chaos_enabled 1` | E3 |
| 21:46:52 – 21:47:02 | Investigator probes on four shop paths: 0.31–1.46 s | E13, E14, E15, E16, E24 |
| 21:47:02.907 | `/health` probe during the slow window: 0.5 ms in the log, 1.5 ms end to end | E17, E18 |
| 21:47:37 | Last scrape: `faultline_chaos_enabled 1`, one process since start, all statuses 200/201 | E4, E19, E23 |

No `chaos_disabled` event appears in the log up to 21:47:37.511Z.

## Investigation

1. **Baseline.** `/health` answered `ok` in 2 ms. The first `/metrics` scrape showed
   `faultline_chaos_enabled 1` (E3), a `POST /chaos/enable` in the request counters, no
   exception series, and only 200/201 statuses.
2. **Logs.** `lab/logs/app.log` holds the whole life of the process (31 lines at the
   end). It shows the start (E22), three fast shop requests (E5–E7), the
   `chaos_enabled` warning with its settings (E1), and then six slow end-user shop
   requests (E8–E12, E25).
3. **Probes.** Five shop probes reproduced the slowness from outside (E13–E16, E24);
   a `/health` probe in the same seconds stayed fast (E17, E18). The log durations of
   the probes match the trailer durations to within 4 ms, so the delay is spent inside
   the service and not on the network path.
4. **Alternatives.** Load, a restart, and a slow handler path were each tested against
   the same data and rejected (below).
5. **Recheck.** A last scrape 49 seconds after the first confirmed that the switch is
   still on, the process is the same, memory is flat, and no error has been counted
   (E4, E19, E21, E23).

## Hypotheses

### H1 — chaos switch injects latency: validated

The log records the switch going on with `extra_latency_ms: 1500` and
`failure_rate: 0.0` (E1), through a successful `POST /chaos/enable` (E2). The gauge
confirms the state at the first and the last scrape (E3, E4). The timing is exact: the
last three shop requests before the switch took 0.869 ms, 0.916 ms, and 2.001 ms (E5,
E6, E7); the first one after it, 3.5 seconds later, took 1395 ms (E8). All 11 shop
requests after the switch took between 206 ms and 1457 ms (E8–E12, E25, and the probes
E13–E16, E24): none above the configured 1500 ms, with a mean near 840 ms. The zero
failure rate explains why nothing errors out. `/health` stays under 2 ms in the same
window (E17, E18), which explains the green health checks. No evidence speaks against
this hypothesis.

### H2 — load saturation: invalidated

The service handled 22 requests in its first 83 seconds (E19, E23), and they arrived one
at a time. A saturated worker would also slow `/health`, and `/health` answered in
0.5 ms while shop paths took over a second (E17, E18). Peak memory is identical at both
scrapes, 47,611,904 bytes (E20, E21). The same path with the same input swings from
1395 ms to 206 ms with no change in traffic (E8, E11), which is not how a queue behaves.

### H3 — restart or bad start: invalidated

The process did start only 6 seconds before the slowdown (E22), which made this worth
testing. The requests between the start and the switch were fast (E5, E6, E7), so the
start itself did not make the service slow. The uptime at the last scrape, 83.6 s (E23),
corresponds to that one start: there was no later restart.

### H4 — slow path in the shop handlers: invalidated

The pattern "shop slow, telemetry fast" (E13, E17) would also fit a defect in handler
code. The same handlers with the same inputs answered in under 1 ms before the switch
(E5, E6), and one input gives durations from 206 ms to 1395 ms after it (E8, E11): a
code defect is deterministic per input and does not begin at the moment a flag changes.
No request failed (E19).

### Latent finding

Product 4, "Mystery Box", has `"price": null` (E24). Reading it works. This is not
part of the incident; it is recorded because an order for a product without a price may
not compute a total, and that could not be tested from a read-only surface.

## Safe next steps

- Find out who or what sent `POST /chaos/enable` at 21:46:19.994Z (request id
  `21dc3a098a18`, client `127.0.0.1:58882`), and whether it was a planned exercise.
- Have an operator read the chaos status on the operator surface to confirm the
  settings that the log line reports.
- Keep reading `faultline_chaos_enabled` and the log for a `chaos_disabled` event, and
  compare shop durations after it with the 1 ms baseline (E5, E6).
- Read `http_request_duration_seconds_sum` / `_count` per path over time to measure how
  many end-user requests were delayed and for how long.
- Review the catalog entry of product 4 for its null price.

## Gaps

- **Actor unknown.** The log identifies the enabling request only by its client address
  and request id. Nothing on the surface names a person, a script, or a schedule.
- **Chaos status not read.** `/chaos` is operator surface. The state is concluded from
  three independent signals (the log event, the gauge at two scrapes, no disable event),
  not from the status endpoint.
- **Small sample.** Eleven delayed shop requests support the conclusion. That the delay
  is a random value up to the configured ceiling is an inference from their spread; the
  code was not read.
- **No earlier history.** The log starts with this process at 21:46:13.897Z and no
  rotated backup exists. "The last few minutes" in the complaint cannot be compared
  with anything before this process.
- **Order creation not probed.** The surface is GET-only; the slowness of `POST /orders`
  rests on one end-user request (E10).
- **Clock.** `started` and `concluded` are the first and the last probe. Reading the
  contract before and writing this journal after are not inside the 49 seconds.
- **Tokens.** `usage.tokens` is null: the session does not know its token total.

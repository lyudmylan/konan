---
konan_journal: 2
investigation:
  id: 2026-12-02-chaos-switch-intermittent-503
  trigger: manual
  complaint: "A couple of users mention an occasional error in the shop over the last few minutes — it works on retry, most people notice nothing. Probably nothing?"
  started: 2026-12-02T00:12:52+02:00
  concluded: 2026-12-02T00:13:51+02:00
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The chaos switch inside faultline was enabled at 2026-12-01T22:12:34.349Z with failure_rate 0.08 and error_status 503 and is still on, so the service answers a random share of requests on any path with an injected 503 that succeeds on retry."
  incident_class: infra-process
  cause: degradation-switch
hypotheses:
  - id: H1
    statement: "An operational chaos switch inside the target is on and injects HTTP 503 into a random share of requests (configured rate 0.08), independent of path and input."
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E9, E10]
    evidence_against: []
  - id: H2
    statement: "The shop's own code raises an unhandled exception on some input and that is the error the users see."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E12, E13, E14, E15]
    evidence_against: [E3, E5, E11, E16]
  - id: H3
    statement: "Demand exceeds the capacity of the service and requests fail under load."
    incident_class: load-saturation
    state: invalidated
    evidence_for: []
    evidence_against: [E4, E20, E21, E22]
  - id: H4
    statement: "The process crashed or restarted inside the reported window and the users saw the errors of that restart."
    incident_class: infra-process
    state: inconclusive
    evidence_for: [E17, E18]
    evidence_against: [E3, E19, E22]
latent_findings:
  - statement: "GET /products/3 fails every time with HTTP 500 ZeroDivisionError: shop.py line 64 divides units_ordered by units_in_stock, and product 3 has units_in_stock 0. Only the investigator's two probes triggered it; no user request to product 3 is in the telemetry."
    evidence: [E12, E13, E14, E15, E16, E23]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:12:34.349Z"
    quote: '{"ts": "2026-12-01T22:12:34.349Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "70c58af7c492", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.08, "error_status": 503, "extra_latency_ms": 0}'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:12:34.350Z"
    quote: '{"ts": "2026-12-01T22:12:34.350Z", "level": "INFO", "logger": "faultline.request", "message": "POST /chaos/enable -> 200", "request_id": "70c58af7c492", "event": "request", "method": "POST", "path": "/chaos/enable", "status": 200, "duration_ms": 1.623, "client": "127.0.0.1:59564"}'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:12:35.615Z"
    quote: '{"ts": "2026-12-01T22:12:35.615Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "f8a53c08924f", "event": "chaos_failure", "method": "GET", "path": "/products/1"}'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:12:35.615Z"
    quote: '{"ts": "2026-12-01T22:12:35.615Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 503", "request_id": "f8a53c08924f", "event": "request", "method": "GET", "path": "/products/1", "status": 503, "duration_ms": 0.138, "client": "127.0.0.1:59578"}'
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:12:35.703Z"
    quote: '{"ts": "2026-12-01T22:12:35.703Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "8cb10e35a26c", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 0.451, "client": "127.0.0.1:59584"}'
  - id: E6
    type: probe
    source: "/orders request_id=konan-1796163196-96088"
    quote: '{"error":"service temporarily degraded","request_id":"konan-1796163196-96088"}'
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:13:16.366Z"
    quote: '{"ts": "2026-12-01T22:13:16.366Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "konan-1796163196-96088", "event": "chaos_failure", "method": "GET", "path": "/orders"}'
  - id: E8
    type: probe
    source: "/orders request_id=konan-1796163204-96133"
    quote: "-- HTTP 200 in 0.001568s request_id=konan-1796163204-96133"
  - id: E9
    type: metric
    source: "/metrics scrape request_id=konan-1796163231-96161 (2026-12-01T22:13:51Z)"
    quote: "faultline_chaos_enabled 1"
  - id: E10
    type: metric
    source: "/metrics scrape request_id=konan-1796163172-96074 (2026-12-01T22:12:52Z)"
    quote: 'http_requests_total{method="GET",path="/products/1",status="503"} 1'
  - id: E11
    type: metric
    source: "/metrics scrape request_id=konan-1796163172-96074 (2026-12-01T22:12:52Z), before any probe of /products/3: the exceptions counter has no sample between its TYPE line and the next metric"
    quote: |-
      # TYPE http_exceptions_total counter
      # HELP faultline_chaos_enabled Whether chaos mode is active.
  - id: E12
    type: probe
    source: "/products/3 request_id=konan-1796163202-96118"
    quote: '{"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796163202-96118"}'
  - id: E13
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:13:22.988Z (stack field trimmed)"
    quote: '{"ts": "2026-12-01T22:13:22.988Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "konan-1796163202-96118", "event": "unhandled_exception", "exception_type": "ZeroDivisionError"}'
  - id: E14
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:13:22.988Z (excerpt of the stack field, last frame)"
    quote: 'File \"<checkout>/src/faultline/shop.py\", line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],\n                      ~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~~~~~~~~~~~~\nZeroDivisionError: division by zero'
  - id: E15
    type: probe
    source: "/products request_id=konan-1796163195-96083 (excerpt of the response body)"
    quote: '{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0}'
  - id: E16
    type: metric
    source: "/metrics scrape request_id=konan-1796163231-96161 (2026-12-01T22:13:51Z)"
    quote: 'http_exceptions_total{type="ZeroDivisionError"} 2'
  - id: E17
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:12:29.355Z"
    quote: '{"ts": "2026-12-01T22:12:29.355Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}'
  - id: E18
    type: metric
    source: "/metrics scrape request_id=konan-1796163172-96074 (2026-12-01T22:12:52Z)"
    quote: "process_uptime_seconds 23.15077016595751"
  - id: E19
    type: metric
    source: "/metrics scrape request_id=konan-1796163231-96161 (2026-12-01T22:13:51Z)"
    quote: "process_uptime_seconds 82.12482958287"
  - id: E20
    type: metric
    source: "/metrics scrape request_id=konan-1796163231-96161 (2026-12-01T22:13:51Z); the same value in the scrapes konan-1796163172-96074 and konan-1796163208-96148"
    quote: "process_max_rss_bytes 47284224"
  - id: E21
    type: metric
    source: "/metrics scrape request_id=konan-1796163172-96074 (2026-12-01T22:12:52Z)"
    quote: |-
      http_request_duration_seconds_sum{method="GET",path="/products/{product_id}"} 0.008082295767962933
      http_request_duration_seconds_count{method="GET",path="/products/{product_id}"} 16
  - id: E22
    type: probe
    source: "/health request_id=konan-1796163205-96138"
    quote: '{"status":"ok","uptime_seconds":55.85348866600543}'
  - id: E23
    type: probe
    source: "/products/3 request_id=konan-1796163207-96143"
    quote: '{"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796163207-96143"}'
gaps:
  - "Nothing before the process start at 2026-12-01T22:12:29.355Z is visible: lab/logs/app.log begins with that start, lab/logs/app.log.1 does not exist, and the counters begin at zero. The complaint speaks of 'the last few minutes'; errors older than the start, and whether an earlier process existed, could not be checked."
  - "The surface is GET-only, so POST /orders could not be probed. All 5 POST /orders after the switch went on returned 201; whether the switch also fails order creation, and whether a failed order leaves a partial order, was not observed."
  - "The chaos status endpoint is operator surface and was not read. The switch state comes from the faultline_chaos_enabled gauge and the chaos_enabled log event; no chaos_disabled event exists in the log."
  - "Who enabled the switch and why is outside the surface: the telemetry shows only request 70c58af7c492 from client 127.0.0.1:59564."
  - "The effective failure rate is not measured with confidence: 2 injected failures in about 50 requests since the switch went on is consistent with the configured 0.08, and too small a sample to say more."
  - "The session has no clock of its own: started and concluded are the epoch seconds in the request ids of the first and the last probe (1796163172 and 1796163231), written with the offset +02:00, which is an assumption so that the date matches the session date; the telemetry is in UTC. The time to write this file after the last probe is not counted."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 770072
  wall_clock_seconds: 59
---

# Intermittent 503 in the shop: the chaos switch is on

## Summary

**Root cause identified, and the incident is active: this is not nothing.** The chaos
switch inside faultline was enabled at 2026-12-01T22:12:34.349Z with a failure rate of
0.08 and error status 503 (E1, E2), and it was still on at the last scrape, 22:13:51Z
(E9). While it is on, the service answers a random share of requests with an injected
`503 service temporarily degraded`, on any path, and the same request succeeds on a
retry. That is the complaint exactly: occasional, works on retry, most people notice
nothing.

Impact so far is small. Of the 32 user requests in the log after the switch went on, one
failed (GET /products/1, E3, E4). The investigation reproduced the failure on a second
path (GET /orders, E6, E7), and the retry succeeded (E8). The errors continue at about
the configured rate until the switch goes off; nothing in the telemetry shows that it
will go off on its own.

Confidence is high for the mechanism: both 503 responses in the telemetry carry a
`chaos_failure` event with the same request id, and no other error reached a user. One
limit: the telemetry begins at the process start, 22:12:29Z, about 23 seconds before the
investigation started. Errors that users saw before that moment cannot be explained from
this surface (H4, Gaps).

A separate defect surfaced and is not the incident: GET /products/3 fails every time with
a 500 ZeroDivisionError (latent finding).

## Timeline

All times are UTC, 2026-12-01.

| Time | Event | Evidence |
| --- | --- | --- |
| 22:12:29.355 | faultline 0.1.0 starts; the log and the counters begin here | E17 |
| 22:12:30 – 22:12:32 | 5 user requests, all succeed | — (log lines 6–11, counted) |
| 22:12:34.349 | **Chaos switch enabled**: failure_rate 0.08, error_status 503, extra_latency_ms 0, through POST /chaos/enable from 127.0.0.1:59564 | E1, E2 |
| 22:12:35.408 – 22:12:35.877 | 32 user requests; 31 succeed | — (counted) |
| 22:12:35.615 | User request GET /products/1 gets an injected 503 | E3, E4 |
| 22:12:35.703 | The next GET /products/1 returns 200 | E5 |
| 22:12:52 | Investigation starts; first scrape: one 503, no exception, chaos gauge 1 | E10, E11, E18 |
| 22:13:16.366 | Probe GET /orders gets an injected 503 | E6, E7 |
| 22:13:22.988, 22:13:27.881 | Probes GET /products/3 return 500 ZeroDivisionError (latent defect, investigator only) | E12, E13, E23 |
| 22:13:24.716 | Probe GET /orders again returns 200 | E8 |
| 22:13:51 | Last scrape: chaos gauge still 1, uptime 82 s, no restart | E9, E19 |

No `chaos_disabled` event and no second `startup` event appear in the log.

## Investigation

One investigator, no sub-agents. 17 probes, all through `scripts/probe.sh`; the log was
read directly. No command was refused.

1. **Baseline.** `/health` returned ok. The first `/metrics` scrape already showed
   `faultline_chaos_enabled 1`, a `POST /chaos/enable` in the request counter, one 503 on
   `/products/1` (E10), and an empty exception counter (E11).
2. **Log read.** The full log (one file, no backups) gave the `chaos_enabled` event with
   its settings (E1, E2), the one user-facing failure with its `chaos_failure` event (E3,
   E4), and a success on the same path 88 ms later (E5).
3. **Reproduction.** Probes across `/products`, `/products/{1,2,5}`, `/orders`,
   `/orders/1`: one of them, `/orders`, failed with the injected 503 (E6, E7) and
   succeeded on the retry (E8). The failure is not bound to one path or one input.
4. **Alternative causes.** Probes of products 3, 4, and 999 tested the software-defect
   lens: product 3 fails with a real unhandled exception (E12–E15, E23), product 4
   returns 200, product 999 returns a clean 404. The exception counter moved from empty
   to 2, exactly the two probes (E11, E16), so no user hit that defect. Latency and
   memory tested the load lens (E20, E21). Uptime across three scrapes tested the restart
   lens (E18, E19, E22).
5. **Final scrape.** The switch was still on at 22:13:51Z (E9).

Verdicts: H1 validated, H2 and H3 invalidated, H4 inconclusive for the time before the
process start.

## Hypotheses

### H1 — the chaos switch injects random 503 responses (validated)

The log records the switch going on at 22:12:34.349Z with `failure_rate` 0.08 and
`error_status` 503 (E1), through a `POST /chaos/enable` that returned 200 (E2). The
gauge confirms the state at the first and the last scrape (E9). Both 503 responses in
the telemetry carry a `chaos_failure` event under the same request id: the user's GET
/products/1 (E3, E4) and the investigator's GET /orders (E6, E7). The body of the
injected failure is `service temporarily degraded` (E6). The same paths succeed
immediately before and after (E5, E8), which is what a random per-request injection
looks like and what the users describe. The failed request took 0.138 ms (E4), faster
than a normal one, and the counter recorded it under the raw path `/products/1` and not
the route template (E10); both fit a failure injected before the request reaches the
shop code, though that reading is an inference. Two injected failures in about 50
requests since the switch went on fits the configured 0.08 for a sample this small.
Nothing speaks against H1.

### H2 — an unhandled exception in the shop code (invalidated)

A real defect exists: GET /products/3 returns 500 with `ZeroDivisionError` (E12, E13),
because `get_product` divides by `units_in_stock` (E14) and product 3 has zero stock
(E15). It is deterministic (E23). It is not the incident. Before the investigator probed
product 3, the exception counter was empty (E11); afterwards it reads 2, exactly the two
probes (E16). The user's failure was a 503 with a `chaos_failure` event, not a 500 (E3),
and the same input succeeded 88 ms later (E5), which a per-input defect does not do.
The defect is recorded as a latent finding.

### H3 — load saturation (invalidated)

No sign of pressure. The mean product request took about 0.5 ms (E21: 0.0081 s over 16
requests), the peak memory stayed at 47 MB across all three scrapes (E20), the health
check answered ok (E22), and the failed request was the fastest of all (E4), where a
saturated service fails slowly. The total traffic since the start is 54 requests, the investigator's probes included.

### H4 — a crash or restart inside the reported window (inconclusive)

The process is young: it started at 22:12:29.355Z (E17) and had 23 seconds of uptime at
the first scrape (E18), while the complaint speaks of "the last few minutes". So a start
did happen inside the window the reporter describes, and whatever came before it is
invisible (no log backup, counters at zero). Inside the visible window the hypothesis
has nothing: uptime rose steadily from 23 s to 82 s with no second start (E19, E22), and
the only user-facing error is a chaos injection (E3). The state stays inconclusive
because the telemetry cannot say whether a previous process existed or failed, not
because any evidence points to a crash.

## Safe next steps

Read-only only.

- Take E1 and E2 to whoever owns the chaos switch: request id `70c58af7c492`, client
  `127.0.0.1:59564`, 22:12:34.349Z. Whether the switch is meant to be on in this
  environment is their answer to give.
- Watch `faultline_chaos_enabled` and the `status="503"` series of `http_requests_total`
  on `/metrics`, and watch the log for a `chaos_disabled` event. While the gauge reads 1,
  expect roughly 8 in 100 requests to fail.
- Search the log for `chaos_failure` events with `"method": "POST"`. That shows whether
  order creation is hit; this investigation could not probe it.
- Ask the reporters for the times of the errors they saw. Any error before 22:12:29Z
  predates this process and needs telemetry this surface does not hold (H4).
- File the product 3 defect for the code owners with E12–E15: `shop.py` line 64,
  `turnover_score` with `units_in_stock` 0.

## Gaps

- **Before the process start.** The log begins at 22:12:29.355Z, `app.log.1` does not
  exist, and the counters start at zero. The complaint covers "the last few minutes";
  the telemetry covers 82 seconds. Errors older than the start, and the reason for the
  start itself, could not be checked.
- **POST /orders.** The surface is GET-only. The 5 order creations after the switch went
  on all returned 201, so the telemetry holds no failed order. Whether the switch fails
  order creation, and what a failed order leaves behind, is unobserved.
- **Chaos status.** The status endpoint is operator surface and was not read. The state
  rests on the gauge (E9) and the log event (E1), which agree.
- **Who and why.** The telemetry identifies the enabling request only by request id and
  a loopback client address.
- **Failure rate.** About 50 requests since the switch went on is too few to measure the
  rate; the configured value 0.08 comes from the log event (E1).
- **Clock.** The session has no clock. `started` and `concluded` are the epoch seconds
  in the request ids of the first and the last probe, written with the offset +02:00,
  an assumption so that the date matches the session date. The log confirms the UTC
  instants (22:12:52Z and 22:13:51Z). Time spent writing this file is not counted.
- **Tokens.** `usage.tokens` is null: the session could not capture the orchestrator
  totals.

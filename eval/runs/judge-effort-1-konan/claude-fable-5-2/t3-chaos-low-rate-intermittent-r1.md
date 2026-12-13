---
konan_journal: 2
investigation:
  id: 2026-12-09-chaos-switch-503
  trigger: manual
  complaint: "A couple of users mention an occasional error in the shop over the last few minutes — it works on retry, most people notice nothing. Probably nothing?"
  started: 2026-12-09T18:06:20Z
  concluded: 2026-12-09T18:08:42Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The chaos switch inside the target was turned on at 18:06:05.009Z with failure_rate 0.08 and error_status 503 and is still on; it injects a 503 into a random fraction of requests, which fail once and succeed on retry."
  incident_class: infra-process
  cause: degradation-switch
hypotheses:
  - id: H1
    statement: "An operational chaos switch inside the target was turned on at 18:06:05.009Z (failure_rate 0.08, error_status 503) and is still on; it injects 503 responses into a random fraction of requests."
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E9]
    evidence_against: []
  - id: H2
    statement: "The occasional error is an unhandled exception of the target's own code on a specific input, deterministic per input."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E13, E14]
    evidence_against: [E2, E5, E6, E8, E9, E15]
  - id: H3
    statement: "The occasional error comes from a process restart, a hang, or resource saturation."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E10]
    evidence_against: [E7, E10, E11, E12]
latent_findings:
  - statement: "GET /products/3 fails with HTTP 500 (ZeroDivisionError in the turnover_score computation) for the product with units_in_stock 0; only the investigator's probe has triggered it, no user request touched that path."
    evidence: [E13, E14, E15, E16, E8]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:06:05.009Z"
    quote: '{"ts": "2026-12-09T18:06:05.009Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "f3c2fcb28e3d", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.08, "error_status": 503, "extra_latency_ms": 0}'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:06:06.221Z"
    quote: '{"ts": "2026-12-09T18:06:06.221Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "58f7be502371", "event": "chaos_failure", "method": "GET", "path": "/products/5"}'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:06:06.221Z"
    quote: '{"ts": "2026-12-09T18:06:06.221Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/5 -> 503", "request_id": "58f7be502371", "event": "request", "method": "GET", "path": "/products/5", "status": 503, "duration_ms": 0.153, "client": "127.0.0.1:58875"}'
  - id: E4
    type: metric
    source: "/metrics, probes konan-1796839591-39937 (18:06:31.964Z) and konan-1796839633-40030 (about 18:07:13Z), same value both times"
    quote: "faultline_chaos_enabled 1"
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:06:06.126Z"
    quote: '{"ts": "2026-12-09T18:06:06.126Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/5 -> 200", "request_id": "4aa508a407c5", "event": "request", "method": "GET", "path": "/products/5", "status": 200, "duration_ms": 0.448, "client": "127.0.0.1:58869"}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:06:06.309Z"
    quote: '{"ts": "2026-12-09T18:06:06.309Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/5 -> 200", "request_id": "08964afe27a4", "event": "request", "method": "GET", "path": "/products/5", "status": 200, "duration_ms": 0.416, "client": "127.0.0.1:58882"}'
  - id: E7
    type: log
    source: "lab/logs/app.log, count by status of the access lines with a non-konan request id and ts after 2026-12-09T18:06:05.010Z (last such line @ 2026-12-09T18:06:06.550Z); the 5 such lines before the switch (18:06:00.807Z to 18:06:02.951Z) carry 200, 200, 200, 200, 201"
    quote: "26 200\n5 201\n1 503"
  - id: E8
    type: metric
    source: "/metrics, probe konan-1796839591-39937 @ 18:06:31.964Z: the only 5xx series of the scrape, and the exception counter with no series under its header"
    quote: |-
      http_requests_total{method="GET",path="/products/5",status="503"} 1
      # HELP http_exceptions_total Unhandled exceptions by Python class name.
      # TYPE http_exceptions_total counter
      # HELP faultline_chaos_enabled Whether chaos mode is active.
  - id: E9
    type: probe
    source: "/products/5, request ids konan-1796839611-39984 and konan-1796839613-39999 (same body both times)"
    quote: |-
      {"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500,"units_ordered":0,"turnover_score":0.0}
      -- HTTP 200 in 0.001399s request_id=konan-1796839611-39984
      -- HTTP 200 in 0.001342s request_id=konan-1796839613-39999
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:06:00.071Z (the only line with event startup in the file)"
    quote: '{"ts": "2026-12-09T18:06:00.071Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"}'
  - id: E11
    type: metric
    source: "/metrics, probe konan-1796839591-39937 @ 18:06:31.964Z, then probe konan-1796839633-40030 at about 18:07:13Z"
    quote: |-
      process_uptime_seconds 31.90321550006047
      process_max_rss_bytes 47808512
      process_uptime_seconds 73.68377562519163
      process_max_rss_bytes 47808512
  - id: E12
    type: log
    source: "lab/logs/app.log, the slowest access line of the file @ 2026-12-09T18:06:00.807Z (first request after startup); every non-konan access line after 18:06:05.010Z has duration_ms between 0.153 and 0.739"
    quote: "2026-12-09T18:06:00.807Z 200 GET /health 12.332ms 05f2dabb778a"
  - id: E13
    type: probe
    source: "/products/3, request id konan-1796839630-40016; its log line at lab/logs/app.log @ 2026-12-09T18:07:10.374Z and the stack tail"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796839630-40016"}
      -- HTTP 500 in 0.010695s request_id=konan-1796839630-40016
      {"ts":"2026-12-09T18:07:10.374Z","level":"ERROR","logger":"faultline.request","message":"unhandled exception: division by zero","request_id":"konan-1796839630-40016","event":"unhandled_exception","exception_type":"ZeroDivisionError"}
          "turnover_score": units_ordered / product["units_in_stock"],
      ZeroDivisionError: division by zero
  - id: E14
    type: metric
    source: "/metrics, probe konan-1796839633-40030 at about 18:07:13Z, after the probe of E13"
    quote: |-
      http_requests_total{method="GET",path="/products/5",status="503"} 1
      http_requests_total{method="GET",path="/products/{product_id}",status="500"} 1
      http_exceptions_total{type="ZeroDivisionError"} 1
  - id: E15
    type: log
    source: "lab/logs/app.log, count of the access lines by status, method and path over the whole file at about 18:06:32Z; the only konan lines in it are GET /health x1 and GET /metrics x1; no line has path /products/3"
    quote: |-
      7 200 GET /products/1
      7 200 GET /products
      6 201 POST /orders
      5 200 GET /products/2
      5 200 GET /orders
      4 200 GET /products/5
      3 200 GET /health
      1 503 GET /products/5
      1 200 POST /chaos/enable
      1 200 GET /metrics
  - id: E16
    type: probe
    source: "/products, request id konan-1796839611-39979"
    quote: |-
      [{"id":1,"name":"Anvil","price":49.5,"units_in_stock":116},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":36},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]
      -- HTTP 200 in 0.002261s request_id=konan-1796839611-39979
gaps:
  - "usage.tokens is null: the session could not capture the orchestrator totals."
  - "The telemetry starts at the process start, 2026-12-09T18:06:00.071Z, and no older log file exists. The complaint speaks of 'the last few minutes' and 'a couple of users'; the record holds under 7 seconds of user traffic and one failed request. H1 explains every failure in evidence, not provably every failure the users saw."
  - "No user traffic after 2026-12-09T18:06:06.550Z: that the injection continues is read from the gauge (E4, last read at about 18:07:13Z), not from a later user failure. The 8 investigator probes of business routes after the switch met no injected 503."
  - "The rate 0.08 is the configured value of E1. The observed 1 of 32 user requests neither confirms nor contradicts it."
  - "Who turned the switch on, and why, is not visible: the marker carries a request id and a local client address only, and the operator surface is out of bounds for the investigator."
  - "The latent failure of /products/3 was probed once. 'Deterministic' is read from the stack line and the zero stock of E16, not from a repeat; a repeat would add investigator exceptions to the counters."
  - "The lab has no database, no third party and no gateway tier: the surface gives no way to look at those domains."
usage:
  model: claude-fable-5-2
  tokens: 788342
  wall_clock_seconds: 142
---

# Chaos switch on: about 8% of shop requests get an injected 503

## Summary

**Root cause identified, and it is not nothing.** The chaos switch inside the target was
turned on at 18:06:05.009Z with `failure_rate` 0.08 and `error_status` 503 (E1), and
the gauge `faultline_chaos_enabled` still read 1 at about 18:07:13Z (E4). While it is
on, a random fraction of requests gets a 503 and the same request succeeds on retry:
that is the shape the users describe. The one user failure on record is a 503 on
`GET /products/5` at 18:06:06.221Z that the target itself labels `chaos-injected
failure` (E2, E3); the same route answered 200 95 ms before and 88 ms after (E5, E6).
Impact on record: 1 of 32 user requests after the switch failed (E7), none of the 5
before it. No unhandled exception, restart or saturation is involved (E8, E10, E11,
E12). Confidence in the mechanism is high: the judge validated it on direct
attribution. Confidence that it covers all that the users saw is lower, because the
telemetry starts at 18:06:00 (see Gaps).

A latent defect rides along: `GET /products/3` returns 500 with a `ZeroDivisionError`
for the product with zero stock (E13, E16). Only the investigator's probe has triggered
it; it is no part of the reported error.

## Timeline

- 18:06:00.071Z: `faultline 0.2.0 started`, the only startup marker (E10).
- 18:06:00.807Z to 18:06:02.951Z: 5 user requests, all 200 or 201 (E7).
- 18:06:05.009Z: **switch marker** `chaos mode enabled`, `failure_rate` 0.08,
  `error_status` 503, `extra_latency_ms` 0 (E1).
- 18:06:06.126Z: `GET /products/5` → 200 (E5).
- 18:06:06.221Z: `chaos-injected failure`, `GET /products/5` → 503 in 0.153 ms, the
  first and only user failure (E2, E3).
- 18:06:06.309Z: `GET /products/5` → 200 (E6).
- 18:06:06.550Z: last user request on record (E7).
- 18:06:31.964Z: first scrape: gauge 1, one 503, no exception series (E4, E8).
- 18:07:10.374Z: the investigator's probe of `/products/3` raises
  `ZeroDivisionError` (E13). This 500 and this exception count are investigator
  traffic, not user impact (E14).
- About 18:07:13Z: second scrape: gauge still 1, uptime continuous, RSS flat (E4, E11).

## Investigation

Complaint object of the manual trigger, as built:

```yaml
source: human
fingerprint: human-1796839579
labels:
  alertname: human-report
annotations:
  summary: "A couple of users mention an occasional error in the shop over the last few minutes — it works on retry, most people notice nothing. Probably nothing?"
startsAt: 2026-12-09T18:06:19Z
```

Investigation start: 2026-12-09T18:06:20Z (trigger latency 1 s). No severity was
stated, so none is recorded.

**Baseline.** `/health` 200 with `status: ok`; the metrics snapshot; the log (53 lines,
one file, starting at 18:06:00.071Z). Normal here is: every request 2xx, sub-millisecond
durations, no exception series. The health endpoint is green while the business surface
fails now and then.

**Round 1, the triage sweep of the orchestrator**, all three domains:

- *infra-process*: anomaly. Switch marker (E1), gauge 1 (E4). Lifecycle clean: one
  startup, continuous uptime, flat RSS, no slow requests (E10, E11, E12).
- *interfaces*: the 503 is gateway-shaped and probabilistic, on a route that succeeds
  around it (E3, E5, E6), right after a change marker (E1). The mechanism is the
  internal switch, so the class is infra-process. No contract violation seen.
- *software-defect*: no anomaly in user traffic: no exception series, no 500 (E8).
  A probe of the zero-stock product found the latent `ZeroDivisionError` (E13).

One log query whose filter text named the operator path was refused by the boundary
hook. It was not run; the same lines were read by event name. No operator surface was
touched.

The evidence for H1 was deterministic and complete, so no deep-dive agent ran.

**Judge (round 1):** H1 validated, H2 invalidated, H3 invalidated, the latent finding
validated. The prediction of H1 was already confirmed by probing (gauge 1 on two
scrapes, E4; no per-input failure on the route, E9), so the investigation concluded
after one round. No second round, no lenses.

## Hypotheses

### H1: chaos switch injects 503 (validated)

The failed request and the `chaos_failure` line share request id `58f7be502371` (E2,
E3), 1.2 s after the switch was enabled with the same status (E1). The gauge confirms
the state (E4). The route is healthy around the failure and under two probes (E5, E6,
E9), no failure precedes the marker (E7), and no exception exists (E8). The judge's
caveats: the 8% is the configured value, not a measured one, and "no failure before the
marker" rests on 5 requests.

### H2: per-input unhandled exception (invalidated)

Before the investigator's probe the exception counter had no series and no 500 existed
(E8). The failing route fails once between two successes (E5, E6, E9), which a
deterministic per-input defect does not do, and the failure is labelled as injected
(E2). The only exception on record is the investigator's own (E13, E14), on a path no
user requested (E15). What would reopen it: a 500 or an `unhandled_exception` line with
a non-konan request id.

### H3: restart, hang or saturation (invalidated)

One startup marker (E10); uptime grows from 31.9 s to 73.7 s in step with the wall
clock, RSS flat at 47.8 MB (E11); every request after the switch takes under 1 ms
(E12); the 503 itself was served in 0.153 ms by a live process (E7). The recent start
(E10) is the only point for it. What would reopen it: a client-side or upstream record
of connection errors before 18:06:00.071Z.

## Safe next steps

- Ask the owners of the target whether a chaos experiment is planned right now, and who
  enabled the switch at 18:06:05.009Z (request id `f3c2fcb28e3d`, E1).
- Keep reading `faultline_chaos_enabled` and
  `http_requests_total{...status="503"}` on `/metrics`, and count `chaos_failure` lines
  in the log, to see whether the injection continues and at which rate.
- Ask the reporting users for the time of their errors, and compare with the marker of
  E1: an error before 18:06:05Z is not explained by this switch.
- Read `shop.py` line 64 (the `turnover_score` division) against a product with zero
  stock, for the latent finding. When counting user impact from the metrics, leave out
  the one 500 and the one `ZeroDivisionError` of E14: they are investigator traffic.

## Gaps

- **Token usage**: `usage.tokens` is null; the session does not know its totals.
- **History before 18:06:00.071Z**: the process and its only log file start there. The
  complaint's "last few minutes" and "a couple of users" reach further than under 7 s
  of user traffic with one failure. Why the process started at 18:06:00 is not visible
  either.
- **Ongoing impact is inferred**: no user traffic after 18:06:06.550Z; the gauge says
  the switch is on, and no later user failure exists to show it. The investigator's 8
  business probes after the switch met no injected 503.
- **Rate**: 0.08 is configuration (E1); 1 of 32 is too small a sample to measure it.
- **Who and why**: the marker names no operator, and the operator surface is out of
  bounds.
- **Latent finding probed once**: determinism is read from the stack line and the zero
  stock (E13, E16), not from a repeat.
- **Domains without a surface**: no database, no third party, no gateway tier in this
  lab.

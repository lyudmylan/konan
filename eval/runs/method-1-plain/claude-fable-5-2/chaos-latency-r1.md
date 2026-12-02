---
konan_journal: 2
investigation:
  id: 2026-12-01-shop-latency-chaos-switch
  trigger: manual
  complaint: "Users say every page in the shop got painfully slow in the last few minutes — nothing errors out, it just takes forever. Health checks are green and fast."
  started: 2026-12-01T19:57:06Z
  concluded: 2026-12-01T20:02:00Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The service's internal chaos switch was enabled at 2026-12-01T19:56:44.880Z with extra_latency_ms=1500 and failure_rate=0.0, and while it is on it adds a variable delay of up to about 1.4 s to every shop endpoint without producing errors, leaving /health and /metrics fast."
  incident_class: infra-process
  cause: degradation-switch
hypotheses:
  - id: H1
    statement: "The internal chaos switch, enabled at 19:56:44.880Z with extra_latency_ms=1500 and failure_rate=0.0, injects a variable delay into every business endpoint (/products, /products/{id}, /orders, /orders/{id}, POST /orders) and exempts /health and /metrics."
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12, E13, E18, E19, E20, E21]
    evidence_against: []
  - id: H2
    statement: "Demand exceeds capacity: requests queue behind exhausted workers and every page waits its turn."
    incident_class: load-saturation
    state: invalidated
    evidence_for: [E6, E7]
    evidence_against: [E11, E12, E13, E15, E17, E21]
  - id: H3
    statement: "The process started at 19:56:38Z and the slowness is a cold-start effect after that start."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E14, E6]
    evidence_against: [E3, E4, E5, E18, E20]
  - id: H4
    statement: "The service's own code has a slow path that some inputs take."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E6, E7]
    evidence_against: [E3, E4, E16, E18, E19]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:56:44.880Z"
    quote: '{"ts": "2026-12-01T19:56:44.880Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "da0353d5d40a", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.0, "error_status": 503, "extra_latency_ms": 1500}'
  - id: E2
    type: metric
    source: "/metrics scraped at 2026-12-01T19:57:26Z (request konan-1796155046-59799)"
    quote: "faultline_chaos_enabled 1"
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:56:39.707Z"
    quote: '{"ts": "2026-12-01T19:56:39.707Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "c004b3544a6f", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 1.611, "client": "127.0.0.1:56165"}'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:56:40.763Z"
    quote: '{"ts": "2026-12-01T19:56:40.763Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "0f3c5e7aca89", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 1.126, "client": "127.0.0.1:56166"}'
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:56:41.823Z"
    quote: '{"ts": "2026-12-01T19:56:41.823Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "5b4c9d5bea8d", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1.887, "client": "127.0.0.1:56167"}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:56:47.832Z"
    quote: '{"ts": "2026-12-01T19:56:47.832Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "6260eb206638", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 892.269, "client": "127.0.0.1:56172"}'
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:56:51.833Z"
    quote: '{"ts": "2026-12-01T19:56:51.833Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "b8705abb65b0", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 1371.606, "client": "127.0.0.1:56175"}'
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:56:53.856Z"
    quote: '{"ts": "2026-12-01T19:56:53.856Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "250e31379b2f", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 967.957, "client": "127.0.0.1:56176"}'
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:56:57.842Z"
    quote: '{"ts": "2026-12-01T19:56:57.842Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "7afabc302da1", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 744.903, "client": "127.0.0.1:56179"}'
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:56:49.399Z"
    quote: '{"ts": "2026-12-01T19:56:49.399Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "request_id": "82a3b1cc8b61", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 508.312, "client": "127.0.0.1:56174"}'
  - id: E11
    type: probe
    source: "/products, request konan-1796155061-59809"
    quote: "-- HTTP 200 in 1.038489s request_id=konan-1796155061-59809"
  - id: E12
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:57:42.985Z"
    quote: '{"ts": "2026-12-01T19:57:42.985Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "konan-1796155061-59809", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 1036.242, "client": "127.0.0.1:56204"}'
  - id: E13
    type: probe
    source: "/health, request konan-1796155073-59854"
    quote: "-- HTTP 200 in 0.001356s request_id=konan-1796155073-59854"
  - id: E14
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:56:38.675Z"
    quote: '{"ts": "2026-12-01T19:56:38.675Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}'
  - id: E15
    type: metric
    source: "/metrics scraped at 2026-12-01T20:00:02Z (request konan-1796155202-65337)"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 5
      http_requests_total{method="GET",path="/metrics",status="200"} 2
      http_requests_total{method="GET",path="/orders",status="200"} 3
      http_requests_total{method="GET",path="/orders/{order_id}",status="200"} 2
      http_requests_total{method="GET",path="/products",status="200"} 6
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 7
      http_requests_total{method="POST",path="/chaos/enable",status="200"} 1
      http_requests_total{method="POST",path="/orders",status="201"} 2
  - id: E16
    type: metric
    source: "/metrics scraped at 2026-12-01T20:00:02Z (request konan-1796155202-65337)"
    quote: |-
      # TYPE http_exceptions_total counter
      # HELP faultline_chaos_enabled Whether chaos mode is active.
  - id: E17
    type: metric
    source: "/metrics scraped at 2026-12-01T19:57:26Z (request konan-1796155046-59799) and again at 2026-12-01T20:00:02Z (request konan-1796155202-65337), same value"
    quote: "process_max_rss_bytes 47579136"
  - id: E18
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:59:58.435Z"
    quote: '{"ts": "2026-12-01T19:59:58.435Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "konan-1796155197-65071", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 1245.063, "client": "127.0.0.1:56252"}'
  - id: E19
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:57:52.126Z"
    quote: '{"ts": "2026-12-01T19:57:52.126Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "konan-1796155071-59849", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 121.441, "client": "127.0.0.1:56213"}'
  - id: E20
    type: metric
    source: "/metrics scraped at 2026-12-01T20:00:02Z (request konan-1796155202-65337)"
    quote: |-
      faultline_chaos_enabled 1
      # HELP process_uptime_seconds Seconds since process start.
      # TYPE process_uptime_seconds gauge
      process_uptime_seconds 204.1802096250467
  - id: E21
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:00:01.497Z"
    quote: '{"ts": "2026-12-01T20:00:01.497Z", "level": "INFO", "logger": "faultline.request", "message": "GET /health -> 200", "request_id": "konan-1796155201-65274", "event": "request", "method": "GET", "path": "/health", "status": 200, "duration_ms": 0.734, "client": "127.0.0.1:56257"}'
gaps:
  - "usage.tokens is null: the session could not capture the orchestrator totals."
  - "No request line records that a chaos delay was applied: the causal link is the switch's logged parameters, the step change at the switch, and the 1500 ms bound that no request exceeded, not a per-request marker."
  - "The decisive test (switch off, then re-probe) changes the system and is outside a read-only investigation, so a state-dependent defect that began with the first order at 19:56:41.823Z, 3 s before the switch, is not excluded by timing alone."
  - "Who enabled the switch is unknown: the telemetry shows only request da0353d5d40a from client 127.0.0.1:56171, and it is not an investigator probe."
  - "Telemetry starts at the process start, 19:56:38.675Z; no rotated log backup exists (lab/logs/app.log.1 is absent). Anything before that start, and the reason for a process start 6 s before the switch, could not be seen."
  - "No user traffic appears in the log after 19:56:57.842Z: the continuing slowness after that moment rests on investigator probes only."
  - "The triage lenses did not run as separate parallel agents: the baseline already showed the switch marker and the step change, and the orchestrator ran the load, lifecycle, and defect checks itself. An independent judge reviewed the evidence."
  - "The lab has no database and no third-party dependency (docs/lab.md, known gaps), so the data-db, third-party, and interfaces classes could not be exercised or observed."
  - "The latency distribution rests on 17 slow requests; /metrics has a sum and a count and no histogram."
usage:
  model: claude-fable-5-2
  tokens: 1558377
  wall_clock_seconds: 294
---

# Shop pages slow: chaos switch injecting latency since 19:56:44Z

## Summary

**Root cause identified.** The service's internal chaos switch was turned on at
2026-12-01T19:56:44.880Z with `extra_latency_ms: 1500` and `failure_rate: 0.0` (E1), and it
was still on at the last scrape, 20:00:02Z (E20). Since that moment every shop request
has taken between 55 ms and 1372 ms, against under 2 ms before it (E3–E5 against
E6–E10). The 6 user requests after the switch averaged about 934 ms. No request failed:
every status is 200 or 201 and the exception counter has no samples (E15, E16). `/health`
and `/metrics` took under 5 ms on the server after the switch (E13, E21), which is why
the health checks look green and fast.

This matches the complaint in all three parts: all pages slow, no errors, health fine.

Confidence is high, and it is not complete. The link between the switch and the delay is
an inference from the logged parameters, the step change, and the 1500 ms bound; no
request line says a delay was injected, and the one test that would close the question
is not read-only (see Gaps).

Complaint object as received:

- `source`: `human`
- `fingerprint`: `human-1796155026`
- `labels.alertname`: `human-report` (the reporter stated no severity)
- `annotations.summary`: "Users say every page in the shop got painfully slow in the last few minutes — nothing errors out, it just takes forever. Health checks are green and fast."
- `startsAt`: `2026-12-01T19:57:06Z`
- Investigation start: `2026-12-01T19:57:06Z` (trigger latency 0 s)

## Timeline

All times UTC, 2026-12-01.

| Time | Event | Evidence |
| --- | --- | --- |
| 19:56:38.675 | Process starts (`faultline 0.1.0 started`) | E14 |
| 19:56:39.707 – 19:56:41.823 | Three business requests, each under 2 ms | E3, E4, E5 |
| 19:56:44.880 | **Switch marker:** `chaos mode enabled`, `extra_latency_ms: 1500`, `failure_rate: 0.0` | E1 |
| 19:56:47.832 | First business request after the switch: `GET /products` takes 892 ms | E6 |
| 19:56:49.399 – 19:56:57.842 | User requests take 508 ms to 1372 ms, all 200/201 | E7, E8, E9, E10 |
| 19:57:06 | Complaint received; investigation starts | — |
| 19:57:26 | First scrape: `faultline_chaos_enabled 1` | E2 |
| 19:57:42.985 | Investigator probe of `/products`: 1036 ms on the server, 1.038 s at the client | E11, E12 |
| 19:57:53 | `/health` answers in 1.4 ms between slow probes | E13 |
| 19:59:58.435 | Still slow 3 min 14 s after the switch: `GET /products` takes 1245 ms | E18 |
| 20:00:02 | Last scrape: switch still on, uptime 204 s (no restart since 19:56:38) | E20 |

## Investigation

**Setup.** `KONAN_ADAPTER` is unset, so the contract is `docs/lab.md`. Every command was
a `scripts/probe.sh` GET on the allowlist or a read of `lab/logs/app.log`.

**Baseline.** `/health` returned `ok` in 13 ms with an uptime of 47 s. The first
`/metrics` scrape showed `faultline_chaos_enabled 1` (E2), a `POST /chaos/enable` in the
request counters, and no exception samples. The log, complete since process start,
showed the `chaos_enabled` marker (E1) between a fast group of requests (E3–E5) and a
slow group (E6–E10).

**Triage.** I did not fan out the lenses as separate agents: the baseline already held a
config-change marker with a step change right behind it, so I ran the checks of the other
lenses myself and recorded that under Gaps.

- Load: 28 requests in 204 s of uptime (E15), about one every 7 s.
- Lifecycle: one start, no restart (E14, E20).
- Defect: no exceptions (E16), and the same inputs were both fast and slow (E4, E7, E19).

**Confirmation probes.** I sent 11 business probes one at a time, in two groups about two
minutes apart. All returned 200 and took 55 ms to 1245 ms on the server. For the one
probe compared, the server-side duration matches the client time to within 3 ms (E11,
E12), so the time is spent inside the handler and not in a queue. Four `/health` and
`/metrics` probes in between took under 2 ms at the client (E13, E21).

**Judge.** One fresh agent received the four hypotheses and the verbatim evidence, with
no narrative and no tools. Its verdicts: H1 validated, H2, H3, and H4 invalidated. It
named the weaknesses of H1 that are now listed under Gaps, and asked for later probes to
rule out a fading warm-up effect. The second probe group answered that: 1245 ms at
19:59:58 (E18).

No second round was needed.

## Hypotheses

### H1 — chaos switch injects latency (validated, root cause)

The switch marker carries the mechanism in its own fields: `extra_latency_ms: 1500` and
`failure_rate: 0.0` (E1). The gauge confirms it is on, at the first scrape and at the
last (E2, E20), and the log has no `chaos_disabled` event.

The prediction holds on every point checked:

- **Step change at the marker.** Business requests took under 2 ms before it (E3, E4,
  E5) and 508 ms to 1372 ms right after it (E6–E10).
- **Bounded by the setting.** None of the 17 slow requests exceeded 1500 ms; the slowest
  took 1372 ms (E7).
- **No errors.** `failure_rate: 0.0` predicts none, and none appear (E15, E16).
- **Health exempt.** `/health` stays at about 1 ms between slow requests (E13, E21).
- **Persistent.** Still 1245 ms more than three minutes after the switch (E18).

The delay varies per request: the same path took 1372 ms and 121 ms (E7, E19). That fits
a random delay up to the configured maximum, though the telemetry does not state how the
delay is drawn.

### H2 — load saturation (invalidated)

The slow requests (E6, E7) are the only support. Against it:

- The request volume is tiny: 28 requests in 204 s (E15).
- Probes sent one at a time, with nothing else in flight, were still slow, and the
  server-side duration equals the client time, so there was no queue wait (E11, E12).
- `/health` answered in about 1 ms in the middle of the slow probes (E13, E21).

Peak memory did not move between scrapes (E17); this is weak evidence, since a
high-water mark says little about workers.

### H3 — cold start after the process start (invalidated)

The process did start 6 s before the slowness (E14). But the coldest requests, 1 to 3 s
after the start, were the fastest (E3, E4, E5), and the slowness was still there 200 s
later with no restart in between (E18, E20). A cold-start effect runs the other way.

The start itself is unexplained, and it may share an actor with the switch; that matters
for attribution, not for the mechanism.

### H4 — slow path in the service's own code (invalidated as stated)

Input does not predict duration. `GET /products/1` took 1.1 ms (E4), then 1372 ms (E7),
then 121 ms (E19); `GET /products` took 1.6 ms (E3) and later 1245 ms (E18). No exception
was raised (E16).

One variant survives on timing alone: a defect that depends on state and began with the
first order, 3 s before the switch. Against it, the delay stays inside the 1500 ms the
switch was set to, and `/products` slowed down too. Only the test under Gaps would
settle it.

## Safe next steps

Read-only only; what to do about the switch is a decision for its owner.

1. Find who sent `POST /chaos/enable` at 19:56:44.880Z (request `da0353d5d40a`, client
   `127.0.0.1:56171`) in the operator's own records, and whether it was intended.
2. Watch `faultline_chaos_enabled` on `/metrics` and the log for a `chaos_disabled`
   event; those two mark the end of the incident window.
3. When the switch state changes, probe `/products`, `/products/1`, and `/orders` again
   and compare with the baseline of under 2 ms (E3, E4). Fast again confirms H1 and
   closes the H4 variant; still slow reopens the investigation.
4. Find out why the process started at 19:56:38Z, 6 s before the switch (E14).

## Gaps

- **Token usage.** `usage.tokens` is null: the session could not capture the
  orchestrator totals.
- **No per-request marker.** No request line says a chaos delay was applied. The causal
  link is the logged parameters (E1), the step change, and the bound.
- **The decisive test is not read-only.** Turning the switch off and probing again would
  settle H1 against the state-dependent variant of H4. That changes the system, so I did
  not do it.
- **Actor unknown.** The telemetry identifies the enabling request, not the person or
  the tool behind it.
- **History before 19:56:38Z.** The log starts at the process start and no rotated
  backup exists. The complaint says "the last few minutes"; the telemetry shows slowness
  from 19:56:44Z, about 21 s before the complaint arrived. Anything earlier is unseen.
- **User impact after 19:56:57Z.** The last user request in the log is at 19:56:57.842Z
  (E9). After that, the continuing slowness is shown by investigator probes only.
- **Lenses.** The triage lenses did not run as separate parallel agents; the
  orchestrator ran their checks, and an independent judge reviewed the result.
- **Classes this lab cannot show.** No database and no third party exist here, so
  data-db, third-party, and interfaces causes were not observable.
- **Sample size.** 17 slow requests and no latency histogram.

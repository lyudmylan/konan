---
konan_journal: 2
investigation:
  id: 2026-12-09-chaos-switch-503s
  trigger: manual
  complaint: "Users report the shop is intermittently failing — some page loads and orders error out, then work again on retry. It started suddenly a few minutes ago. Our health dashboard is green."
  started: 2026-12-09T18:52:35Z
  concluded: 2026-12-09T18:54:53Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The service's internal chaos switch was turned on at 18:52:14.988Z (failure_rate 0.4, error_status 503) and is still on; it injects a 503 into a random share of requests, which users see as intermittent failures."
  incident_class: infra-process
  cause: degradation-switch
hypotheses:
  - id: H1
    statement: "The internal chaos switch was turned on at 18:52:14.988Z with failure_rate 0.4 and error_status 503, and it is still on; it injects a 503 into a random share of requests (seen on GET /products, /products/{id} and /orders), so one same request fails and then passes."
    incident_class: infra-process
    state: validated
    evidence_for: [E2, E3, E4, E5, E6, E7, E8, E9, E10, E12, E13, E15, E16]
    evidence_against: []
  - id: H2
    statement: "The service's own code raises an unhandled exception for specific product ids (2, 4, 5), so those inputs fail."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E5]
    evidence_against: [E3, E7, E8, E9, E10, E11, E15, E16]
  - id: H3
    statement: "The process crashed or restarted, or it is saturated, and requests fail during the restart or under resource pressure."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E1]
    evidence_against: [E5, E14, E16, E17]
  - id: H4
    statement: "A gateway tier or an upstream dependency fails and returns 503."
    incident_class: interfaces
    state: invalidated
    evidence_for: [E15]
    evidence_against: [E4, E6, E8, E16]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:52:06.830Z"
    quote: '{"ts": "2026-12-09T18:52:06.830Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"}'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:52:14.988Z"
    quote: '{"ts": "2026-12-09T18:52:14.988Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "b7109198d40f", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.4, "error_status": 503, "extra_latency_ms": 0}'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:52:11.934Z"
    quote: '{"ts": "2026-12-09T18:52:11.934Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "request_id": "11012ff73e97", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 0.761, "client": "127.0.0.1:60079"}'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:52:19.143Z (two lines of request 1bd18c6b6c91, the first failing user request)"
    quote: |-
      {"ts": "2026-12-09T18:52:19.143Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "1bd18c6b6c91", "event": "chaos_failure", "method": "GET", "path": "/products/2"}
      {"ts": "2026-12-09T18:52:19.143Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 503", "request_id": "1bd18c6b6c91", "event": "request", "method": "GET", "path": "/products/2", "status": 503, "duration_ms": 0.366, "client": "127.0.0.1:60090"}
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:52:07.564Z–18:52:26.501Z — every access line of user traffic; the fields ts, request_id, method, path, status, duration_ms were extracted with sed, values unaltered"
    quote: |-
      2026-12-09T18:52:07.564Z 58f26b0bca3a GET /health 200 11.769ms
      2026-12-09T18:52:07.566Z 14ad8e53a2b1 GET /health 200 0.975ms
      2026-12-09T18:52:07.787Z 0891b4890df3 GET /products 200 1.04ms
      2026-12-09T18:52:08.839Z 801c6288cac9 GET /products/1 200 1.009ms
      2026-12-09T18:52:09.891Z 8895a09c9a19 POST /orders 201 2.204ms
      2026-12-09T18:52:11.934Z 11012ff73e97 GET /products/2 200 0.761ms
      2026-12-09T18:52:14.989Z b7109198d40f POST /chaos/enable 200 3.15ms
      2026-12-09T18:52:17.034Z 06eb7b7560e2 GET /products 200 0.68ms
      2026-12-09T18:52:18.088Z 7326fea7056b GET /products/1 200 0.801ms
      2026-12-09T18:52:19.143Z 1bd18c6b6c91 GET /products/2 503 0.366ms
      2026-12-09T18:52:20.199Z 2d1b0ae2d9e1 POST /orders 201 1.148ms
      2026-12-09T18:52:21.250Z 171e3c1b1d94 GET /products 200 0.747ms
      2026-12-09T18:52:22.289Z a119718b5f42 GET /products/5 503 0.202ms
      2026-12-09T18:52:23.343Z cadfd996dd5e POST /orders 201 1.954ms
      2026-12-09T18:52:24.396Z 112060069dea GET /products/1 200 1.03ms
      2026-12-09T18:52:25.448Z 55e70e082b38 GET /orders 200 0.846ms
      2026-12-09T18:52:26.501Z 05b648aa4f46 GET /products/4 503 0.294ms
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:52:22.289Z and 18:52:26.501Z"
    quote: |-
      {"ts": "2026-12-09T18:52:22.289Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "a119718b5f42", "event": "chaos_failure", "method": "GET", "path": "/products/5"}
      {"ts": "2026-12-09T18:52:26.501Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "05b648aa4f46", "event": "chaos_failure", "method": "GET", "path": "/products/4"}
  - id: E7
    type: probe
    source: "/products/2, request id konan-1796842380-42353"
    quote: |-
      {"id":2,"name":"Toaster","price":23.0,"units_in_stock":39,"units_ordered":1,"turnover_score":0.02564102564102564}
      -- HTTP 200 in 0.001624s request_id=konan-1796842380-42353
  - id: E8
    type: probe
    source: "/products/2, request id konan-1796842383-42388; its log line in lab/logs/app.log @ 2026-12-09T18:53:03.495Z"
    quote: |-
      {"error":"service temporarily degraded","request_id":"konan-1796842383-42388"}
      -- HTTP 503 in 0.000975s request_id=konan-1796842383-42388
      {"ts": "2026-12-09T18:53:03.495Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "konan-1796842383-42388", "event": "chaos_failure", "method": "GET", "path": "/products/2"}
  - id: E9
    type: probe
    source: "/products, request id konan-1796842379-42339"
    quote: |-
      {"error":"service temporarily degraded","request_id":"konan-1796842379-42339"}
      -- HTTP 503 in 0.001493s request_id=konan-1796842379-42339
  - id: E10
    type: probe
    source: "/orders, request id konan-1796842382-42374"
    quote: |-
      {"error":"service temporarily degraded","request_id":"konan-1796842382-42374"}
      -- HTTP 503 in 0.000938s request_id=konan-1796842382-42374
  - id: E11
    type: probe
    source: "/products/5, request id konan-1796842381-42367"
    quote: |-
      {"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500,"units_ordered":0,"turnover_score":0.0}
      -- HTTP 200 in 0.001368s request_id=konan-1796842381-42367
  - id: E12
    type: probe
    source: "trailer lines of the 8 business-route probes, in the order sent: /products, /products/2, /products/4, /products/5, /orders, /orders/1, /products/2, /products/1"
    quote: |-
      -- HTTP 503 in 0.001493s request_id=konan-1796842379-42339
      -- HTTP 200 in 0.001624s request_id=konan-1796842380-42353
      -- HTTP 503 in 0.000950s request_id=konan-1796842380-42360
      -- HTTP 200 in 0.001368s request_id=konan-1796842381-42367
      -- HTTP 503 in 0.000938s request_id=konan-1796842382-42374
      -- HTTP 200 in 0.001663s request_id=konan-1796842382-42381
      -- HTTP 503 in 0.000975s request_id=konan-1796842383-42388
      -- HTTP 200 in 0.001442s request_id=konan-1796842384-42395
  - id: E13
    type: metric
    source: "/metrics, request id konan-1796842396-42429 (the same value in the scrape konan-1796842366-42253)"
    quote: "faultline_chaos_enabled 1"
  - id: E14
    type: metric
    source: "/metrics, request ids konan-1796842366-42253 (first two lines) and konan-1796842396-42429 (last two lines)"
    quote: |-
      process_uptime_seconds 39.541198290884495
      process_max_rss_bytes 47169536
      process_uptime_seconds 69.98016633279622
      process_max_rss_bytes 47169536
  - id: E15
    type: metric
    source: "/metrics, request id konan-1796842396-42429 — every series with a 5xx status; the scrape holds no http_exceptions_total line"
    quote: |-
      http_requests_total{method="GET",path="/orders",status="503"} 1
      http_requests_total{method="GET",path="/products",status="503"} 1
      http_requests_total{method="GET",path="/products/2",status="503"} 2
      http_requests_total{method="GET",path="/products/4",status="503"} 2
      http_requests_total{method="GET",path="/products/5",status="503"} 1
  - id: E16
    type: log
    source: "lab/logs/app.log, the whole file (no rotated backups), read after the last probe @ 2026-12-09T18:53:03.495Z — output of grep -c for, in order: \"event\": \"chaos_failure\"; \"status\": 503; \"event\": \"startup\"; \"event\": \"chaos_disabled\"; unhandled_exception|\"stack\"|simulated_exception; level ERROR or CRITICAL"
    quote: |-
      7
      7
      1
      0
      0
      0
  - id: E17
    type: probe
    source: "/health, request id konan-1796842365-42241"
    quote: |-
      {"status":"ok","uptime_seconds":38.982155832927674}
      -- HTTP 200 in 0.002268s request_id=konan-1796842365-42241
gaps:
  - "The complaint says 'a few minutes ago'; the telemetry starts at the process start, 18:52:06.830Z, 28 s before the complaint, and there is no rotated log. A time before that is not covered."
  - "Who turned the switch on, and why, is not in the telemetry: the log holds only the request id b7109198d40f of POST /chaos/enable."
  - "No failed order creation was observed: the 3 user POST /orders requests returned 201, and the probe surface is GET-only, so POST /orders could not be probed. That the switch also fails POST /orders is an inference from its failure rate, not an observation."
  - "No 200 was observed on /products/4 while the switch is on (2 of 2 requests failed, each with a chaos_failure line), and /health was never seen to fail (3 of 3 requests 200): whether the switch exempts /health is unknown."
  - "A 503 made in front of the service (a proxy or a gateway) would not reach app.log or /metrics; the lab has no such tier and no client-side record to check."
  - "User traffic stopped at 18:52:26.501Z in the log; the user impact after that time is inferred from the switch state and the investigator's probes."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 585043
  wall_clock_seconds: 138
---

# Chaos switch on: about 40% of requests get an injected 503

## Summary

**Root cause identified** (infra-process / degradation-switch). The service's own chaos
switch was turned on at 18:52:14.988Z with `failure_rate` 0.4 and `error_status` 503
(E2), by a `POST /chaos/enable` that was not an investigator request (E5). It is still
on (E13; no `chaos_disabled` line, E16). Since then the service answers a random share
of requests with `503 {"error":"service temporarily degraded"}`: 3 of the 10 user
requests after the switch failed (E5), and 4 of the 8 investigator probes failed (E12),
7 of 18 together. Each of the 7 status-503 lines has its own `chaos_failure` log line
(E4, E6, E8, E16). The same input passes and fails: `/products/2` gave 200 and, 3 s
later, 503 (E7, E8). That is the "fails, then works on retry" of the complaint. The
health dashboard is green because `/health` answers 200 (E17) and the process is alive
and not restarted (E14, E16). Confidence is high: all 6 user requests before the switch
succeeded (E5), no 5xx exists without a chaos line, and there is no exception, no
restart, and no slowness. The complaint's "orders error out" was not observed for order
creation (see Gaps).

## Timeline

- 18:52:06.830Z — the process starts, `faultline 0.2.0 started` (E1). It is the only startup (E16).
- 18:52:07.564Z–18:52:11.934Z — 6 user requests, all 200/201, also `GET /products/2` (E3, E5). Last known-good.
- **18:52:14.988Z — change marker: `chaos mode enabled`, `failure_rate` 0.4, `error_status` 503, `extra_latency_ms` 0 (E2)**, through `POST /chaos/enable`, request id `b7109198d40f` (E5).
- 18:52:19.143Z — first known-bad: `GET /products/2 -> 503` with `chaos-injected failure` (E4), 4.2 s after the marker.
- 18:52:22.289Z, 18:52:26.501Z — user 503s on `/products/5` and `/products/4`, each with a chaos line (E5, E6).
- 18:52:35Z — the complaint arrives; the investigation starts in the same second.
- 18:52:45.802Z — `/health` 200, uptime 38.98 s (E17).
- 18:52:59Z–18:53:04Z — 8 investigator probes of the business routes: 4 return 503, on `/products`, `/products/4`, `/orders`, `/products/2` (E9, E10, E12); `/products/2` passes and then fails (E7, E8).
- 18:53:16Z — `faultline_chaos_enabled 1`, uptime 69.98 s (E13, E14): the cause is still in place.

## Investigation

Complaint object, as the manual trigger built it:

```yaml
source: human
fingerprint: human-1796842355
labels:
  alertname: human-report
annotations:
  summary: "Users report the shop is intermittently failing — some page loads and orders error out, then work again on retry. It started suddenly a few minutes ago. Our health dashboard is green."
startsAt: 2026-12-09T18:52:35Z
```

Investigation start: 2026-12-09T18:52:35Z (trigger latency 0 s). Surface contract:
`docs/lab.md` (`KONAN_ADAPTER` is unset).

- **Baseline.** `/health` 200 (E17). The metrics showed `faultline_chaos_enabled 1` and
  503 series on three product paths at the first scrape. The log is 31 lines since one
  startup: normal is the 6 successful user requests before 18:52:14.988Z, at about 1 ms
  each (E5).
- **Triage, one sweep by the orchestrator.**
  - *Infra & process:* one startup, uptime monotonic, RSS flat at 47169536 bytes,
    durations 0.2–3 ms (E1, E14, E16) — no lifecycle or saturation anomaly. Anomaly: the
    internal chaos switch is on (E2, E13).
  - *Interfaces:* sharp onset after a change marker (E2, E4); a 503 rate near a stable
    fraction, mixed with successes on the same route (E5, E12). No contract or
    validation error. The mechanism is an internal switch, so the class is
    infra-process.
  - *Software defect:* no `unhandled_exception`, no stack, no ERROR line, no
    `http_exceptions_total` series (E15, E16). The user failures sat on product ids 2,
    4, 5 (E5), but ids 2 and 5 also succeed (E3, E7, E11), and list routes fail too
    (E9, E10) — no per-input shape.
- **Deep-dive.** None: the triage evidence for H1 was deterministic and complete, and
  the 8 probes of the sweep already tested its prediction.
- **Judge (round 1).** H1 validated; H2, H3, H4 invalidated. The judge named two
  overstatements in the first wording of H1: "every business route" (failures were seen
  on `GET /products`, `/products/{2,4,5}` and `/orders` only) and "pass on retry"
  (inferred from one input that passes and fails, not from a user retry). The statement
  of H1 in this journal has the narrower wording. No second round: the conclusion was
  validated and its prediction was confirmed by probes.

## Hypotheses

### H1 — chaos switch injects 503s (validated)

The change marker E2 gives the mechanism and its parameters. Before it, 6 of 6 user
requests succeed (E3, E5). After it, 3 of 10 user requests and 4 of 8 probes return 503
(E5, E12), 0.39 together against the configured 0.4 — a small sample, consistent with
the rate and no proof of it. Every 503 has a `chaos_failure` line: 7 against 7 (E4, E6,
E8, E16), and the 5xx counters sum to 7 (E15). The failures are spread over `/products`,
`/products/{id}` and `/orders` (E9, E10, E15), and one input both passes and fails (E7,
E8). The gauge reads 1 and no `chaos_disabled` line exists (E13, E16). No evidence
against was found.

### H2 — unhandled exception for product ids 2, 4, 5 (invalidated)

For: the three user 503s are all on `/products/{2,4,5}` (E5). Against: id 2 returned 200
before the switch and on a probe, then 503 (E3, E7, E8); id 5 returned 200 (E11); the
list routes fail too (E9, E10); the log holds no exception, stack, or ERROR line (E16),
and the metrics hold no exception counter (E15). Residual: `/products/4` was never seen
to succeed while the switch is on, but both of its failures carry a chaos line.

### H3 — crash, restart, or saturation (invalidated)

For: a startup 8.2 s before the switch and 12.3 s before the first failure (E1).
Against: 6 successful requests follow that startup (E5); it is the only startup (E16);
uptime grows from 38.98 s to 69.98 s with no reset (E17, E14); RSS is flat (E14); the
503s are the fastest responses, 0.2–0.4 ms (E5).

### H4 — gateway or upstream dependency (invalidated)

For: the status is gateway-shaped, 503 (E15). Against: the application writes each 503
itself, with an access line and a `chaos_failure` line (E4, E6, E8), and its own
counters hold all 7; no log line names a dependency (E16); E2 sets `error_status` 503
explicitly. The lab has no gateway tier and no third party.

## Safe next steps

- Ask the owners of the service who sent `POST /chaos/enable` (request id
  `b7109198d40f`, 18:52:14.989Z) and whether the chaos mode is meant to be on.
- Keep reading `faultline_chaos_enabled` on `/metrics` and watch the log for a
  `chaos_disabled` line: they show when the cause ends.
- Compare the count of `chaos_failure` lines with the count of status-503 access lines
  as traffic goes on; a 503 without a chaos line would be a second cause.
- Look in the access log for a failed `POST /orders` of a user, to confirm or deny the
  "orders error out" part of the complaint.
- Note for the monitoring owners: the health check reads `/health` only, and it stayed
  200 through the incident; the status mix of the business routes in
  `http_requests_total` shows the failure.

## Gaps

- **Time before the telemetry.** The complaint says "a few minutes ago". The log starts
  at the process start, 18:52:06.830Z, 28 s before the complaint, and has no rotated
  backup. Nothing before that time could be checked.
- **Who and why.** The log holds the request id of `POST /chaos/enable` and nothing
  about its sender or reason.
- **Order creation.** The 3 user `POST /orders` requests returned 201, and the probe
  surface is GET-only. A failed order creation is expected from the switch and was not
  observed.
- **`/products/4` and `/health`.** `/products/4` failed 2 of 2 times, each with a chaos
  line; a 200 there was not observed. `/health` passed 3 of 3 times; whether the switch
  exempts it is unknown.
- **In front of the service.** A 503 from a proxy would not reach `app.log` or
  `/metrics`. The lab has no such tier and no client-side record.
- **User traffic after 18:52:26.501Z.** The log holds no user request after that time;
  the impact after it is inferred from the switch state and the probes.
- **Tokens.** `usage.tokens` is null: the session could not capture the orchestrator
  totals.

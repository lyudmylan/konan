---
konan_journal: 2
investigation:
  id: 2026-12-07-chaos-switch-503s
  trigger: manual
  complaint: "A couple of users mention an occasional error in the shop over the last few minutes — it works on retry, most people notice nothing. Probably nothing?"
  started: 2026-12-07T11:21:12Z
  concluded: 2026-12-07T11:24:27Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The chaos switch inside the target was enabled at 2026-12-07T11:20:57.261Z with failure_rate 0.08 and error_status 503, and it injects HTTP 503 into a random fraction of shop requests; the switch is still on."
  incident_class: infra-process
  cause: degradation-switch
hypotheses:
  - id: H1
    statement: "An operational chaos switch inside the target, enabled at 2026-12-07T11:20:57.261Z with failure_rate 0.08 and error_status 503, injects HTTP 503 into a random fraction of requests; these are the errors users see, and the switch is still on."
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E9, E11, E18, E20]
    evidence_against: []
  - id: H2
    statement: "The errors users see are unhandled exceptions of the target's own code on specific inputs, such as the division by zero on the product with zero stock."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E15, E16]
    evidence_against: [E4, E6, E8, E9, E11, E17]
  - id: H3
    statement: "The errors users see come from a process restart, a crash loop, or resource saturation and slowness."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E10]
    evidence_against: [E9, E11, E12, E13, E14, E18]
  - id: H4
    statement: "The 503s come from a failing upstream dependency or a gateway tier in front of the target."
    incident_class: interfaces
    state: invalidated
    evidence_for: [E4, E6]
    evidence_against: [E1, E3, E5]
latent_findings:
  - statement: "GET /products/3 returns HTTP 500 ZeroDivisionError: turnover_score divides by units_in_stock, which is 0 for product 3. Only the investigator's probe has triggered it; no user request reached that path in this process lifetime."
    evidence: [E8, E15, E16, E17, E19, E22]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:20:57.261Z"
    quote: '{"ts":"2026-12-07T11:20:57.261Z","level":"WARNING","logger":"faultline.chaos","message":"chaos mode enabled","request_id":"351d2fab1c80","event":"chaos_enabled","enabled":true,"failure_rate":0.08,"error_status":503,"extra_latency_ms":0}'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:20:57.262Z"
    quote: '{"ts":"2026-12-07T11:20:57.262Z","level":"INFO","logger":"faultline.request","message":"POST /chaos/enable -> 200","request_id":"351d2fab1c80","event":"request","method":"POST","path":"/chaos/enable","status":200,"duration_ms":1.774,"client":"127.0.0.1:64458"}'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:20:58.698Z"
    quote: '{"ts":"2026-12-07T11:20:58.698Z","level":"WARNING","logger":"faultline.request","message":"chaos-injected failure","request_id":"3dc0889d5130","event":"chaos_failure","method":"POST","path":"/orders"}'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:20:58.698Z"
    quote: '{"ts":"2026-12-07T11:20:58.698Z","level":"INFO","logger":"faultline.request","message":"POST /orders -> 503","request_id":"3dc0889d5130","event":"request","method":"POST","path":"/orders","status":503,"duration_ms":0.144,"client":"127.0.0.1:64483"}'
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:20:58.772Z"
    quote: '{"ts":"2026-12-07T11:20:58.772Z","level":"WARNING","logger":"faultline.request","message":"chaos-injected failure","request_id":"31707fc1b3f4","event":"chaos_failure","method":"GET","path":"/orders"}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:20:58.772Z"
    quote: '{"ts":"2026-12-07T11:20:58.772Z","level":"INFO","logger":"faultline.request","message":"GET /orders -> 503","request_id":"31707fc1b3f4","event":"request","method":"GET","path":"/orders","status":503,"duration_ms":0.165,"client":"127.0.0.1:64488"}'
  - id: E7
    type: metric
    source: "/metrics scrape, request_id=konan-1796642486-97975 (process uptime 34.6 s)"
    quote: "faultline_chaos_enabled 1"
  - id: E8
    type: metric
    source: "/metrics scrape, request_id=konan-1796642486-97975 (before the investigator probed /products/3); the exception counter family held no sample line"
    quote: |-
      # HELP http_exceptions_total Unhandled exceptions by Python class name.
      # TYPE http_exceptions_total counter
  - id: E9
    type: log
    source: "lab/logs/app.log, all access lines 2026-12-07T11:20:53.069Z to 2026-12-07T11:21:26.962Z, counted by position relative to the chaos_enabled marker, by origin (request id prefix konan- or not) and outcome (status >= 500 or not)"
    quote: |-
      2 after-marker konan ok
      2 after-marker user 5xx
      31 after-marker user ok
      5 before-marker user ok
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:20:52.337Z"
    quote: '{"ts":"2026-12-07T11:20:52.337Z","level":"INFO","logger":"faultline.app","message":"faultline 0.2.0 started","event":"startup","version":"0.2.0"}'
  - id: E11
    type: log
    source: "lab/logs/app.log, every line with event startup, chaos_enabled, chaos_disabled, chaos_failure or unhandled_exception in the whole file (no rotated backups exist), as ts, event, request id"
    quote: |-
      2026-12-07T11:20:52.337Z startup -
      2026-12-07T11:20:57.261Z chaos_enabled 351d2fab1c80
      2026-12-07T11:20:58.698Z chaos_failure 3dc0889d5130
      2026-12-07T11:20:58.772Z chaos_failure 31707fc1b3f4
      2026-12-07T11:22:12.024Z unhandled_exception konan-1796642532-98107
  - id: E12
    type: metric
    source: "/metrics scrape, request_id=konan-1796642486-97975"
    quote: |-
      process_uptime_seconds 34.635988750029355
      process_max_rss_bytes 47611904
  - id: E13
    type: probe
    source: "/health, request_id=konan-1796642486-97970"
    quote: |-
      {"status":"ok","uptime_seconds":34.00818875012919}
      -- HTTP 200 in 0.001552s request_id=konan-1796642486-97970
  - id: E14
    type: log
    source: "lab/logs/app.log, summary over all access lines up to 2026-12-07T11:21:26.962Z (count, first ts, last ts, largest duration_ms, count over 100 ms)"
    quote: '"n":40,"first":"2026-12-07T11:20:53.069Z","last":"2026-12-07T11:21:26.962Z","max_ms":12.538,"over_100ms":0'
  - id: E15
    type: probe
    source: "/products/3, request_id=konan-1796642532-98107"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796642532-98107"}
      -- HTTP 500 in 0.009768s request_id=konan-1796642532-98107
  - id: E16
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:22:12.024Z (stack field trimmed to its last lines)"
    quote: |-
      {"ts":"2026-12-07T11:22:12.024Z","level":"ERROR","logger":"faultline.request","message":"unhandled exception: division by zero","request_id":"konan-1796642532-98107","event":"unhandled_exception","exception_type":"ZeroDivisionError"}
          "turnover_score": units_ordered / product["units_in_stock"],
      ZeroDivisionError: division by zero
  - id: E17
    type: log
    source: "lab/logs/app.log, every access line with path /products/3 in the whole file, as request id and status"
    quote: "konan-1796642532-98107 500"
  - id: E18
    type: metric
    source: "/metrics scrape, request_id=konan-1796642541-98128"
    quote: |-
      http_requests_total{method="GET",path="/orders",status="503"} 1
      http_requests_total{method="POST",path="/orders",status="503"} 1
      http_exceptions_total{type="ZeroDivisionError"} 1
      faultline_chaos_enabled 1
      process_uptime_seconds 89.25790808303282
      process_max_rss_bytes 47611904
  - id: E19
    type: probe
    source: "/products, request_id=konan-1796642507-98045 (body trimmed to product 3)"
    quote: |-
      {"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0}
      -- HTTP 200 in 0.002289s request_id=konan-1796642507-98045
  - id: E20
    type: log
    source: "lab/logs/app.log, access lines after 2026-12-07T11:20:57.262Z whose request id does not start with konan-, counted by method, path and status"
    quote: |-
      4 GET /orders 200
      1 GET /orders 503
      6 GET /products 200
      6 GET /products/1 200
      5 GET /products/2 200
      5 GET /products/5 200
      4 POST /orders 201
      1 POST /orders 503
  - id: E21
    type: log
    source: "lab/logs/app.log, the last two access lines whose request id does not start with konan-, as ts, method, path, status"
    quote: |-
      2026-12-07T11:20:58.802Z GET /products 200
      2026-12-07T11:20:58.817Z GET /products/1 200
  - id: E22
    type: probe
    source: "/products/4, request_id=konan-1796642531-98102"
    quote: |-
      {"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}
      -- HTTP 200 in 0.001530s request_id=konan-1796642531-98102
gaps:
  - "usage.tokens is null: the session could not capture the orchestrator totals."
  - "The log begins at the startup line of 2026-12-07T11:20:52.337Z and has no rotated backups. The complaint says 'the last few minutes', and the telemetry covers 20 seconds before the complaint. What happened before that startup, and why the process started then, is out of reach."
  - "The surface has no client-side or proxy view. Errors that never reached the target (a refused connection during a start, a 503 of a tier in front) cannot be counted."
  - "Who enabled the switch is not visible: the enabling request carries an unstamped request id and a loopback client address. The operator surface is out of bounds, so the present rate of the switch was read from the enable log line and the gauge, not from the switch itself."
  - "User traffic ends in the log at 2026-12-07T11:20:58.817Z. After that the switch reads on, and no further injected failure was observed. The rate rests on 2 failures in 32 shop requests."
  - "Both injected failures are on /orders. That the switch hits every route is an inference from the enable line, which names no route: 22 product requests after the marker all succeeded, and at a rate of 0.08 that is not unusual."
  - "The latent defect on /products/3 rests on one probe, the stack line and the stock value. It was not repeated."
usage:
  model: claude-fable-5-2
  tokens: 635826
  wall_clock_seconds: 195
---

# Chaos switch on: about 6% of shop requests answered 503

## Summary

**Root cause identified — it is not nothing.** The chaos switch inside faultline was
enabled at 11:20:57.261Z with `failure_rate` 0.08 and `error_status` 503 (E1, E2). From
then on it injected HTTP 503 into a random fraction of requests: 2 of the 32 user shop
requests after the marker failed (6%), one `POST /orders` and one `GET /orders`, each with
a `chaos-injected failure` log line under the same request id (E3–E6, E20). That matches
the complaint: occasional, gone on retry, unnoticed by most. The gauge
`faultline_chaos_enabled` still reads 1 and no `chaos_disabled` event exists (E11, E18),
so every new request carries the same risk until someone turns the switch off. Note the
failed `POST /orders`: an order attempt was lost and the user had to repeat it.

Impact is small and the process is otherwise healthy: one startup, health 200, largest
request duration 12.5 ms, flat memory (E11–E14, E18). Confidence is high: the judge
validated the hypothesis and invalidated the three alternatives. The limits are the short
window (the log starts 20 seconds before the complaint) and the small sample.

One latent finding rides along: `GET /products/3` fails with HTTP 500
`ZeroDivisionError` (E15, E16). Only the investigator's probe triggered it. It is not the
incident.

## Timeline

- 11:20:52.337Z — process start, `faultline 0.2.0 started` (E10). The only startup in the log (E11).
- 11:20:53.069Z–11:20:55.212Z — 5 user requests, all succeed (E9).
- 11:20:57.261Z — **switch marker**: `chaos mode enabled`, `failure_rate` 0.08, `error_status` 503 (E1), through `POST /chaos/enable -> 200` from `127.0.0.1:64458` (E2).
- 11:20:58.698Z — first injected failure: `POST /orders -> 503` (E3, E4).
- 11:20:58.772Z — second injected failure: `GET /orders -> 503` (E5, E6).
- 11:20:58.817Z — last user request in the log (E21).
- 11:21:12Z — complaint received, investigation starts.
- ~11:21:27Z — first scrape: `faultline_chaos_enabled 1`, no exception samples (E7, E8, E12).
- 11:22:12.024Z — investigator probe of `/products/3` raises `ZeroDivisionError` (E15, E16). Investigator traffic, not user impact.
- ~11:22:21Z — second scrape: switch still on, 503 counters unchanged at 1 and 1 (E18).

## Investigation

Complaint object, as the manual trigger built it:

```yaml
source: human
fingerprint: human-1796642472
labels:
  alertname: human-report
annotations:
  summary: "A couple of users mention an occasional error in the shop over the last few minutes — it works on retry, most people notice nothing. Probably nothing?"
startsAt: 2026-12-07T11:21:12Z
```

Investigation start: 2026-12-07T11:21:12Z. Trigger latency: 0 seconds. `KONAN_ADAPTER` was
unset, so the surface contract is `docs/lab.md`.

**Baseline.** Health 200 (E13), a metrics scrape (E7, E8, E12), and the log by event and
by status. Normal is: every request 200 or 201, durations under 13 ms (E14), no exception
samples (E8). The deviations were two 503 access lines and a `chaos_enabled` event.

**Triage, one sweep by the orchestrator.**

- Infra-process: one startup, uptime growing between scrapes, flat peak memory, no slow
  request (E11, E12, E14, E18). Anomaly: the chaos switch is on (E1, E7).
- Interfaces: both 503s were served by the target itself in under 0.2 ms with a
  `chaos_failure` line (E3–E6). Sharp onset after a change marker (E1, E9). No contract
  violation, no 4xx.
- Software-defect: no exception line or counter sample from user traffic (E8, E11). The
  product list showed product 3 with zero stock (E19) and product 4 with a null price. One
  probe each: `/products/4` answers 200 (E22), `/products/3` answers 500 (E15). Recorded as
  latent.

A hook refused one log query because its filter named the operator path. The query was
sent again with a filter on the status only. No probe of the operator surface was made.

**Deep-dive.** None. The triage evidence for H1 was deterministic and complete, so it went
straight to the judge.

**Judge, round 1.** H1 validated; H2, H3 and H4 invalidated; the latent finding
validated. The judge marked two clauses of H1 as not shown: that the switch hits every
route, and that it still fails requests (it is on, with no user traffic to hit). The count
by route settled what the log can settle (E20, E21); the rest is under Gaps. No second
round and no lenses.

## Hypotheses

### H1 — chaos switch injects 503s (validated, root cause)

The enable marker carries the rate and the status (E1), and its access line shows the
request that set it (E2). Each of the two user 5xx is a 503 paired with a `chaos_failure`
line under the same request id (E3+E4, E5+E6). There is no 5xx among the 5 requests before
the marker (E9). Failures sit between successes on the same routes (E20). The observed
2 of 32 fits the configured 0.08. The gauge reads 1 at both scrapes and no
`chaos_disabled` event exists (E7, E11, E18). Nothing found against it.

### H2 — unhandled exception in the target's code (invalidated)

The defect on `/products/3` is real (E15, E16), but no user hit it: the only request to
that path is the investigator's (E17), the exception counter had no sample before that
probe (E8), and the only `unhandled_exception` line is the investigator's (E11). The user
errors are 503s with chaos labels, not 500s (E4, E6, E9).

### H3 — restart, crash loop or saturation (invalidated)

The process did start 20 seconds before the complaint (E10), which is why it was tested.
There is one startup only (E11), uptime grows from 34.6 s to 89.3 s between scrapes (E12,
E18), peak memory is flat, health is 200 (E13), and no request took over 100 ms (E14).
The 5 requests between the start and the marker all succeeded (E9). The time before the
start is a gap.

### H4 — failing dependency or gateway tier (invalidated)

Status 503 looks gateway-shaped (E4, E6), and that is its only support. The enable line
sets `error_status` to 503 (E1), and the target's own logger writes each failure as
`chaos-injected failure` (E3, E5), served in 0.144 ms and 0.165 ms, with no time for an
upstream call. The switch is internal, so the class is infra-process.

## Safe next steps

- Ask the owner of the service whether the chaos switch is on by intent (a test or a
  drill), and show them the marker E1 and the request E2.
- Keep watching `faultline_chaos_enabled` and the `status="503"` series of
  `http_requests_total` in `/metrics`; count `chaos_failure` lines in `lab/logs/app.log`
  as traffic returns.
- Check on the client side whether the user of the failed `POST /orders` (request id
  `3dc0889d5130`) repeated the order with success.
- Report the latent defect on `/products/3` (E15, E16, E19) to the owners of the code as
  a separate, lower-priority item.

## Gaps

- **Token usage.** `usage.tokens` is null: the session does not know its totals.
- **Short window.** The log begins at the startup of 11:20:52.337Z with no rotated
  backups. The complaint speaks of "the last few minutes", and the telemetry covers 20
  seconds before it. What happened before that startup, and why the process started then,
  could not be checked.
- **No client-side view.** Errors that never reached the target cannot be counted from
  this surface.
- **Who turned the switch on.** The enabling request has an unstamped request id and a
  loopback address (E2). The operator surface is out of bounds, so the rate comes from the
  enable line and the gauge, not from the switch itself.
- **No user traffic after 11:20:58.817Z** (E21). The switch reads on, and no later
  injected failure was observed. The rate rests on 2 failures in 32 requests.
- **Routes.** Both failures are on `/orders` (E20). That every route is exposed is an
  inference from the enable line.
- **Latent defect.** One probe, not repeated.

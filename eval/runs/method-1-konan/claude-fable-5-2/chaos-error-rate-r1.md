---
konan_journal: 2
investigation:
  id: 2026-12-01-intermittent-shop-503s
  trigger: "manual — /konan human profile; complaint fingerprint human-1796153885, alertname human-report, no severity stated, startsAt 2026-12-01T19:38:05Z; investigation start 2026-12-01T19:38:15Z (trigger latency 10 s)"
  complaint: "Users report the shop is intermittently failing — some page loads and orders error out, then work again on retry. It started suddenly a few minutes ago. Our health dashboard is green."
  started: 2026-12-01T19:38:15Z
  concluded: 2026-12-01T19:43:03Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The target's internal chaos switch was turned on at 19:37:51.094Z with failure_rate 0.4 and error_status 503; while on, it answers a random share of shop requests with an injected 503, and it was still on at the last scrape."
  incident_class: infra-process
  cause: degradation-switch
hypotheses:
  - id: H1
    statement: "An internal chaos/degradation switch in the target was turned on at 19:37:51.094Z (failure_rate 0.4, error_status 503); while on it injects 503 responses into a random fraction of shop requests, and it is still on."
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12, E13, E14, E19, E20, E23, E24]
    evidence_against: []
  - id: H2
    statement: "The target's own code raises an unhandled exception on specific inputs (a data-dependent defect), failing those requests."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E5, E7, E9, E11]
    evidence_against: [E3, E12, E13, E15, E19, E23]
  - id: H3
    statement: "The process is crashing/restarting or saturating its resources, and requests fail during those windows."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E16]
    evidence_against: [E16, E17, E18, E19]
  - id: H4
    statement: "A gateway/proxy tier or a downstream dependency is failing and returning 503."
    incident_class: interfaces
    state: invalidated
    evidence_for: [E5, E7, E9, E11]
    evidence_against: [E4, E6, E8, E10, E19]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:37:51.094Z"
    quote: '{"ts": "2026-12-01T19:37:51.094Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "6f53d37709f4", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.4, "error_status": 503, "extra_latency_ms": 0}'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:37:51.094Z"
    quote: '{"ts": "2026-12-01T19:37:51.094Z", "level": "INFO", "logger": "faultline.request", "message": "POST /chaos/enable -> 200", "request_id": "6f53d37709f4", "event": "request", "method": "POST", "path": "/chaos/enable", "status": 200, "duration_ms": 2.32, "client": "127.0.0.1:55667"}'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:37:48.043Z (last shop request before E1)"
    quote: '{"ts": "2026-12-01T19:37:48.043Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "request_id": "7268f06a2a62", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 0.9, "client": "127.0.0.1:55663"}'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:37:55.276Z"
    quote: '{"ts": "2026-12-01T19:37:55.276Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "60c77a13b802", "event": "chaos_failure", "method": "GET", "path": "/products/2"}'
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:37:55.277Z (first 503)"
    quote: '{"ts": "2026-12-01T19:37:55.277Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 503", "request_id": "60c77a13b802", "event": "request", "method": "GET", "path": "/products/2", "status": 503, "duration_ms": 0.244, "client": "127.0.0.1:55672"}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:37:57.383Z"
    quote: '{"ts": "2026-12-01T19:37:57.383Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "ca86938e800f", "event": "chaos_failure", "method": "GET", "path": "/products"}'
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:37:57.383Z"
    quote: '{"ts": "2026-12-01T19:37:57.383Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 503", "request_id": "ca86938e800f", "event": "request", "method": "GET", "path": "/products", "status": 503, "duration_ms": 0.477, "client": "127.0.0.1:55675"}'
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:37:59.491Z"
    quote: '{"ts": "2026-12-01T19:37:59.491Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "6245ac492d67", "event": "chaos_failure", "method": "POST", "path": "/orders"}'
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:37:59.492Z"
    quote: '{"ts": "2026-12-01T19:37:59.492Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 503", "request_id": "6245ac492d67", "event": "request", "method": "POST", "path": "/orders", "status": 503, "duration_ms": 0.275, "client": "127.0.0.1:55677"}'
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:38:00.545Z"
    quote: '{"ts": "2026-12-01T19:38:00.545Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "0b193c58af45", "event": "chaos_failure", "method": "GET", "path": "/products/1"}'
  - id: E11
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:38:00.546Z"
    quote: '{"ts": "2026-12-01T19:38:00.546Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 503", "request_id": "0b193c58af45", "event": "request", "method": "GET", "path": "/products/1", "status": 503, "duration_ms": 0.278, "client": "127.0.0.1:55678"}'
  - id: E12
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:37:54.216Z (same input as E11, after E1, succeeds)"
    quote: '{"ts": "2026-12-01T19:37:54.216Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "7e9b6c100d33", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 0.67, "client": "127.0.0.1:55671"}'
  - id: E13
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:37:56.330Z (same route as E9, after E1, succeeds)"
    quote: '{"ts": "2026-12-01T19:37:56.330Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "a2f8246cdc4f", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1.239, "client": "127.0.0.1:55673"}'
  - id: E14
    type: metric
    source: "/metrics, probe request_id konan-1796153957-58440, at process_uptime_seconds 94.479 (≈2026-12-01T19:39:17Z)"
    quote: "faultline_chaos_enabled 1"
  - id: E15
    type: metric
    source: "/metrics, probe request_id konan-1796153957-58440 — the two header lines are followed by no sample line"
    quote: "# HELP http_exceptions_total Unhandled exceptions by Python class name.\n# TYPE http_exceptions_total counter"
  - id: E16
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:37:42.990Z (the only line with event startup)"
    quote: '{"ts": "2026-12-01T19:37:42.990Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}'
  - id: E17
    type: metric
    source: "/metrics, probe request_id konan-1796153957-58440 (process_max_rss_bytes read 47857664 also in the scrape of probe konan-1796153896-58348 at uptime 33.61 s)"
    quote: "process_uptime_seconds 94.47920116689056\nprocess_max_rss_bytes 47857664"
  - id: E18
    type: probe
    source: "/health, request_id konan-1796153896-58343 (≈2026-12-01T19:38:16Z)"
    quote: '{"status":"ok","uptime_seconds":33.24021437484771} -- HTTP 200 in 0.006311s request_id=konan-1796153896-58343'
  - id: E19
    type: log
    source: "lab/logs/app.log, whole file (37 lines, no rotated backups), line counts by grep at ≈2026-12-01T19:39:17Z — a count, not a quoted line"
    quote: 'lines with "event": "chaos_failure": 4; lines with "status": 503: 4; lines matching chaos_disabled|unhandled_exception|"level": "ERROR": 0; lines with "event": "startup": 1'
  - id: E20
    type: metric
    source: "/metrics, probe request_id konan-1796153957-58440 — all non-2xx series of the scrape"
    quote: |-
      http_requests_total{method="GET",path="/products",status="503"} 1
      http_requests_total{method="GET",path="/products/1",status="503"} 1
      http_requests_total{method="GET",path="/products/2",status="503"} 1
      http_requests_total{method="POST",path="/orders",status="503"} 1
  - id: E21
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:38:02.657Z (last line not issued by a konan-* probe)"
    quote: '{"ts": "2026-12-01T19:38:02.657Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/4 -> 200", "request_id": "31df1d4ed7e1", "event": "request", "method": "GET", "path": "/products/4", "status": 200, "duration_ms": 0.821, "client": "127.0.0.1:55680"}'
  - id: E22
    type: metric
    source: "/metrics, probe request_id konan-1796153957-58440"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 4
      http_requests_total{method="GET",path="/metrics",status="200"} 4
  - id: E23
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:38:59.962Z (investigator probe of the input that failed in E5)"
    quote: '{"ts": "2026-12-01T19:38:59.962Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "request_id": "konan-1796153939-58428", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 0.593, "client": "127.0.0.1:55717"}'
  - id: E24
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:37:53.142Z–19:38:01.604Z (the three post-enable user successes not already quoted in E12, E13, E21; fields trimmed)"
    quote: |-
      {"ts": "2026-12-01T19:37:53.142Z", "message": "GET /products -> 200", "request_id": "5298321f6833"}
      {"ts": "2026-12-01T19:37:58.438Z", "message": "GET /products/5 -> 200", "request_id": "78a3691bca36"}
      {"ts": "2026-12-01T19:38:01.604Z", "message": "GET /orders -> 200", "request_id": "442732b2925a"}
gaps:
  - "The complaint says 'a few minutes ago', but the visible telemetry covers one process lifetime that began at 19:37:42.990Z, 22 s before the complaint was raised; the log has no rotated backups, so anything before that start — including an earlier process instance — is out of reach."
  - "Who or what turned the switch on, and why, is not established: the log shows only a loopback client (127.0.0.1:55667), and the chaos surface is operator surface outside the investigator's contract."
  - "No user traffic is logged after 19:38:02.657Z; that the injection continues is inferred from the gauge (last read ≈19:39:17Z), not observed on user requests."
  - "The 0.4 rate is consistent with, not proven by, 4 failures in 10 post-enable user requests."
  - "Whether /health and /metrics are exempt from injection is not proven: 6 of 6 post-enable requests to them returned 200 (2 to /health, 4 to /metrics), a small sample."
  - "All evidence is from the application's own vantage point; a failure produced in front of the application (client side, edge) would be invisible. docs/lab.md names no such tier."
  - "No lens exists for load-saturation, third-party, or data-db; the baseline showed flat latency and a flat RSS high-water mark, and the lab has no database or third-party dependency."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 1374775
  wall_clock_seconds: 288
---

# Intermittent 503s on shop routes — injected by the target's chaos switch

## Summary

**Root cause identified (high confidence).** The target's internal chaos switch was
turned on at 19:37:51.094Z with `failure_rate: 0.4`, `error_status: 503` (E1), through
`POST /chaos/enable` from a loopback client (E2). From then on the target answered a
random share of shop requests with an injected 503: 4 of the 10 user requests after the
switch failed — `GET /products`, `GET /products/1`, `GET /products/2`, `POST /orders`
(E5, E7, E9, E11; the six successes are E12, E13, E21, E24) — and each of the four
carries its own `chaos-injected failure` line with the same request id (E4, E6, E8,
E10). There are no other non-2xx responses and no exceptions (E15, E19, E20). The same
inputs succeed and fail (E11 vs E12; E5 vs E3 and E23), which is why a retry works. The
switch was still on at the last scrape, ≈19:39:17Z (E14), with no disable event in the
log (E19).

The health dashboard is green because `/health` kept returning 200 throughout (E18,
E22): it reports that the process is alive, and the process is alive — the failure is
on the business routes only.

Class `infra-process`, cause `degradation-switch`: an operational switch inside the
target, not a code defect, not a crash, not a dependency.

## Timeline

| Time (UTC) | Event | Evidence |
| --- | --- | --- |
| 19:37:42.990 | Process starts (`faultline 0.1.0 started`); the only startup in the log | E16, E19 |
| 19:37:43–19:37:48 | Shop requests succeed; last one before the change is `GET /products/2 -> 200` | E3 |
| **19:37:51.094** | **Change marker: `chaos mode enabled`, failure_rate 0.4, error_status 503, via `POST /chaos/enable` from 127.0.0.1:55667** | E1, E2 |
| 19:37:53–19:37:54 | First two requests after the change still succeed | E24, E12 |
| 19:37:55.277 | First failure: `GET /products/2 -> 503`, marked chaos-injected | E4, E5 |
| 19:37:57.383 | `GET /products -> 503`, marked | E6, E7 |
| 19:37:59.492 | `POST /orders -> 503`, marked | E8, E9 |
| 19:38:00.546 | `GET /products/1 -> 503`, marked | E10, E11 |
| 19:38:02.657 | Last user request in the log (`GET /products/4 -> 200`) | E21 |
| 19:38:05 | Complaint raised (`startsAt`) | — |
| 19:38:15 | Investigation starts | — |
| 19:38:16 | `/health` 200, uptime 33.2 s | E18 |
| 19:38:59.962 | Investigator probe `GET /products/2 -> 200` (the input of the first failure) | E23 |
| ≈19:39:17 | `faultline_chaos_enabled 1`; uptime 94.5 s, consistent with the single start | E14, E17 |

## Investigation

Complaint object, as synthesized by the `/konan` adapter:

```json
{
  "source": "human",
  "fingerprint": "human-1796153885",
  "labels": { "alertname": "human-report" },
  "annotations": { "summary": "Users report the shop is intermittently failing — some page loads and orders error out, then work again on retry. It started suddenly a few minutes ago. Our health dashboard is green." },
  "startsAt": "2026-12-01T19:38:05Z"
}
```

Investigation start: 2026-12-01T19:38:15Z (trigger latency 10 s). `KONAN_ADAPTER` was
unset, so the surface contract is `docs/lab.md`.

- **Baseline** (19:38:16Z): `/health` 200 (E18); `/metrics` showed four 503 series on
  shop routes, no exception series, `faultline_chaos_enabled 1`, uptime 33.6 s; the log
  had 31 lines from a single startup, with WARNING lines from 19:37:51Z.
- **Triage** — three lenses in parallel, blind to each other: infra-process, interfaces,
  software-defect. All three reported the same mechanism independently: the
  `chaos_enabled` marker, the one-to-one pairing of 503s with `chaos_failure` lines, no
  exceptions, a single startup. The software-defect lens reproduced a 200 on the input
  of the first failure (E23).
- **Deep-dive** — none. The triage evidence for H1 was deterministic and complete, so
  it went straight to the judge. Budget used: one triage round, zero deep-dive agents.
- **Judge** — one fresh agent, evidence and hypotheses only: H1 validated; H2, H3, H4
  invalidated. Its limits on H1 are recorded under Gaps.

## Hypotheses

### H1 — internal chaos switch injects 503s — validated

Each of its four predictions held. Every 503 has an injection marker with the same
request id, exhaustively: four 503 access lines, four `chaos_failure` lines, and four
503 metric series of count 1 as the only non-2xx series (E4–E11, E19, E20). None
precedes the enable event (E1; first 503 in E5). The same input both succeeds and
fails: `GET /products/1` after the switch (E12, E11), `GET /products/2` before, during,
and after (E3, E5, E23). The gauge, a channel separate from the log, reads 1 (E14), and
no `chaos_disabled` line exists (E19). The observed share, 4 of 10 post-enable user
requests (E5, E7, E9, E11 against E12, E13, E21, E24), is consistent with the
configured 0.4.

### H2 — data-dependent code defect — invalidated

The four 503s (E5, E7, E9, E11) are its only support, and all four are marked as
injected. Its own predictions fail: no exception series (E15), no
`unhandled_exception` or ERROR lines (E19), and the failing inputs do not fail
consistently (E3, E12, E13, E23).

### H3 — crash/restart or saturation — invalidated

One startup line (E16, E19) and two uptime readings that back-compute to that same
start (E17, E18): no restart inside the window. The failing requests were answered in
under half a millisecond by a live process. The RSS high-water mark stayed at 47.9 MB
(E17). E16 is cited for it only because the process is young; that says nothing about
the failures at 19:37:55 and later.

### H4 — gateway or dependency failure — invalidated

The 503s (E5, E7, E9, E11) were written by the application's own request logger, each
paired with an in-process injection marker (E4, E6, E8, E10); there are no unmarked
503s and no dependency or timeout errors (E19). Blind spot: a tier in front of the
application would not appear in this log.

## Safe next steps

Read-only suggestions; remediation is out of scope of this journal.

- Ask the operators who issued `POST /chaos/enable` at 19:37:51.094Z (request id
  `6f53d37709f4`, client 127.0.0.1:55667) and whether it was intended. The decision
  about the switch is theirs.
- Keep reading `faultline_chaos_enabled` and the `status="503"` series of
  `http_requests_total` on `/metrics`: the gauge at 0 and flat 503 counters under user
  traffic would show the end of the incident.
- Compare with a client-side or edge view of 19:37:51–19:38:02Z: exactly four 503s
  there closes the blind spot of H4.
- Note for the dashboard owners: the health signal covers process liveness only; the
  503 share on `/products` and `/orders` is the signal that saw this incident.

## Gaps

- **Time before the process start.** The complaint says "a few minutes ago". The
  telemetry in reach begins at 19:37:42.990Z (E16), 22 s before the complaint, with no
  rotated log backups. Failures users saw before that start, and any earlier process
  instance, are invisible here. The failures that are visible are fully explained.
- **Who and why.** The switch was turned on from a loopback client (E2). The chaos
  surface is operator surface, outside the investigator's contract, so the actor and
  the intent are not established.
- **Ongoing impact is inferred.** The last user request in the log is at 19:38:02.657Z
  (E21); after it only `konan-*` probes appear. The gauge says the switch is on (E14);
  no user request after that time shows it.
- **The rate.** 4 of 10 is consistent with 0.4; ten requests prove no rate.
- **Health exemption.** 6 of 6 post-enable `/health` and `/metrics` requests returned
  200 (E22; two of the four `/health` requests predate the switch). At a 0.4 rate that
  is unlikely by chance, but not proven as an exemption.
- **Vantage point.** All evidence is the application's own log and metrics.
- **Lenses.** No lens file exists for load-saturation, third-party, or data-db. The
  baseline showed flat latency and RSS, and the lab has no database or third party.
- **Tokens.** `usage.tokens` is null: the session does not know its token total.

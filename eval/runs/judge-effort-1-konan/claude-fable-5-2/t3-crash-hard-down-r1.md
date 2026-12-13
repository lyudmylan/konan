---
konan_journal: 2
investigation:
  id: 2026-12-09-shop-down-process-crashed
  trigger: manual
  complaint: "The shop is completely down for everyone — pages do not load at all, not even an error page. It was fine ten minutes ago."
  started: 2026-12-09T18:10:26Z
  concluded: 2026-12-09T18:11:58Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The service process announced an exit with code 1 at 2026-12-09T18:10:15.898Z, triggered by a request to /simulate/crash (request id 3981074a9b8a), and was not restarted up to the last probe, so nothing listens on port 8000 and every request is refused at connect."
  incident_class: infra-process
  cause: process-crashed
hypotheses:
  - id: H1
    statement: "The service process exited with code 1 at or immediately after 2026-12-09T18:10:15.898Z, after a request to /simulate/crash (request id 3981074a9b8a) triggered a deliberate exit, and it was not restarted; nothing listens on port 8000, so every request is refused at connect."
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E5, E8, E9, E10, E11, E12, E13]
    evidence_against: []
  - id: H2
    statement: "The process is alive and does not serve (hung, workers blocked)."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E1, E4, E8, E9, E10, E11, E12]
  - id: H3
    statement: "A defect in the code of the target raised an unhandled exception that took the service down."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E7]
    evidence_against: [E1, E5, E6]
  - id: H4
    statement: "An operational switch (chaos) or a gateway tier injects failures."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E5, E6, E8, E9, E10, E11, E12]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:10:15.898Z (last line of the file)"
    quote: '{"ts": "2026-12-09T18:10:15.898Z", "level": "CRITICAL", "logger": "faultline.simulate", "message": "crashing now: exiting with code 1", "request_id": "3981074a9b8a", "event": "crash", "delay": 0.5}'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:10:15.397Z"
    quote: '{"ts": "2026-12-09T18:10:15.397Z", "level": "INFO", "logger": "faultline.request", "message": "GET /simulate/crash -> 200", "request_id": "3981074a9b8a", "event": "request", "method": "GET", "path": "/simulate/crash", "status": 200, "duration_ms": 1.161, "client": "127.0.0.1:59126"}'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:10:09.404Z (third line of the file)"
    quote: '{"ts": "2026-12-09T18:10:09.404Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"}'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-09T18:10:13.337Z (last access line before E2)"
    quote: '{"ts": "2026-12-09T18:10:13.337Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "ccf4fd0ce719", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 0.849, "client": "127.0.0.1:59125"}'
  - id: E5
    type: log
    source: "lab/logs/app.log, whole file (14 lines, no rotated backups) — lines per event value, read after 2026-12-09T18:10:48Z"
    quote: |-
      1 "event": "crash"
      1 "event": "order_created"
      7 "event": "request"
      1 "event": "startup"
  - id: E6
    type: log
    source: "lab/logs/app.log, whole file — access lines per status, read after 2026-12-09T18:10:48Z"
    quote: |-
      6 "status": 200
      1 "status": 201
  - id: E7
    type: log
    source: "lab/logs/app.log, whole file — lines per level, read after 2026-12-09T18:10:48Z"
    quote: |-
      1 "level": "CRITICAL"
      13 "level": "INFO"
  - id: E8
    type: probe
    source: "/health, request id konan-1796839836-40194 (2026-12-09T18:10:36Z)"
    quote: |-
      curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server
      -- HTTP 000 in 0.000179s request_id=konan-1796839836-40194
  - id: E9
    type: probe
    source: "/metrics, request id konan-1796839836-40199 (2026-12-09T18:10:36Z)"
    quote: |-
      curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server
      -- HTTP 000 in 0.000191s request_id=konan-1796839836-40199
  - id: E10
    type: probe
    source: "/products, request id konan-1796839837-40204 (2026-12-09T18:10:37Z)"
    quote: |-
      curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server
      -- HTTP 000 in 0.000204s request_id=konan-1796839837-40204
  - id: E11
    type: probe
    source: "/health, request id konan-1796839847-40226 (2026-12-09T18:10:47Z)"
    quote: |-
      curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server
      -- HTTP 000 in 0.000206s request_id=konan-1796839847-40226
  - id: E12
    type: probe
    source: "/orders, request id konan-1796839848-40234 (2026-12-09T18:10:48Z)"
    quote: |-
      curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server
      -- HTTP 000 in 0.000193s request_id=konan-1796839848-40234
  - id: E13
    type: log
    source: "lab/logs/app.log, whole file — count of lines containing konan-, read after 2026-12-09T18:10:48Z"
    quote: "0"
gaps:
  - "Metrics could not be read: /metrics refuses the connection (E9), so no uptime, RSS, chaos gauge, request or exception counter exists for this investigation; the baseline and the sweep rest on the log and the probes only."
  - "The log starts at 2026-12-09T18:10:09.404Z and has no rotated backups, so the claim of the complaint that the shop was fine ten minutes ago could not be checked; the telemetry shows about 6.5 seconds of healthy service before the exit."
  - "Who or what sent GET /simulate/crash is unknown: the log gives only the client 127.0.0.1:59126 and the request id 3981074a9b8a."
  - "The exit itself is announced, not observed: the surface holds no process table and no supervisor output, so the exit code and the absence of a restart rest on the log line E1, the single startup marker (E5) and the refused probes up to 2026-12-09T18:10:48Z; a restart after that time is not excluded."
  - "During the baseline the orchestrator read the tail of lab/server.out, which the surface contract lists as a runtime artifact and not as investigator surface; its lines duplicated lab/logs/app.log and no evidence is cited from it."
  - "No lens and no deep-dive agent ran: the triage evidence was deterministic and the judge validated in the first round."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 512767
  wall_clock_seconds: 92
---

# Shop down: the service process exited after a request to /simulate/crash and was not restarted

## Summary

**Root cause identified** (infra-process, `process-crashed`). The faultline process
announced "crashing now: exiting with code 1" at 2026-12-09T18:10:15.898Z (E1), 501 ms
after it answered `GET /simulate/crash` with the same request id `3981074a9b8a` (E2).
Nothing restarted it: the log has one startup marker and ends at the crash line (E5, E1),
and five probes on four routes between 18:10:36Z and 18:10:48Z were all refused at
connect in about 0.2 ms with no HTTP status (E8–E12). That matches the complaint — no
page and no error page for everyone, because no listener exists on port 8000.

Impact: total outage of every route from the exit on, still in place at the last probe
(18:10:48Z). Before the exit the service was healthy: 7 access lines, all 200 or 201
(E6), one order created, durations near 1 ms (E4).

Confidence: high on the mechanism (the judge validated H1 and invalidated the three
rivals; the prediction of H1 was confirmed by probes). Not known: who sent the request to
`/simulate/crash`. The "fine ten minutes ago" of the complaint could not be checked: the
log covers only the 6.5 seconds before the exit.

### Complaint block

```yaml
source: human
fingerprint: human-1796839826
labels:
  alertname: human-report
annotations:
  summary: "The shop is completely down for everyone — pages do not load at all, not even an error page. It was fine ten minutes ago."
startsAt: 2026-12-09T18:10:26Z
investigation_start: 2026-12-09T18:10:26Z   # trigger latency: 0 s
```

## Timeline

| Time (UTC) | Event | Evidence |
| --- | --- | --- |
| 18:10:09.404 | Startup marker "faultline 0.2.0 started" — the only one in the log | E3, E5 |
| 18:10:13.337 | Last business request before the exit: `GET /orders -> 200`, 0.849 ms | E4 |
| 18:10:15.397 | `GET /simulate/crash -> 200`, request id `3981074a9b8a`, client 127.0.0.1:59126 | E2 |
| 18:10:15.898 | CRITICAL "crashing now: exiting with code 1", same request id, `delay: 0.5`; last line of the log | E1 |
| 18:10:26 | Complaint received; investigation started | — |
| 18:10:36–18:10:37 | Probes `/health`, `/metrics`, `/products`: connection refused, HTTP 000 | E8, E9, E10 |
| 18:10:47–18:10:48 | Probes `/health`, `/orders`: connection refused, HTTP 000 | E11, E12 |

No configuration, deploy or chaos marker exists in the log (E5).

## Investigation

- **Baseline.** Probes of `/health`, `/metrics` and `/products` were all refused at
  connect (E8–E10), so no live baseline existed. Normal was read from the log: one
  startup (E3), 7 access lines all 2xx (E6), durations near 1 ms (E4).
- **Triage, one sweep by the orchestrator, all three domains.**
  - infra-process: anomaly — a `crash` event as the last log line (E1), tied by request
    id to `GET /simulate/crash` (E2); one startup marker only (E5); refusal repeated 11 s
    later on `/health` and on `/orders` (E11, E12).
  - software-defect: no anomaly — no `unhandled_exception` event (E5), no 5xx (E6); the
    one CRITICAL line (E7) is the exit announcement E1.
  - interfaces: no anomaly — no `chaos_*` event and no change marker (E5), no
    gateway-shaped status (E6); the probes got no HTTP answer at all (E8–E12).
- **Deep-dive.** None: the triage evidence for H1 was deterministic and complete.
- **Judge, round 1.** H1 validated; H2, H3, H4 invalidated. The judge asked for three
  wording limits, which this journal keeps: the exit is announced and not observed, "not
  restarted" holds up to the last probe, and the sender of the request is unknown.
- **Conclusion.** The prediction of H1 (refusal on every route, no line after the crash
  line, no second startup, no investigator line in the log) was confirmed by E8–E13. No
  second round, no lens.

## Hypotheses

### H1 — the process exited and was not restarted (validated)

E2 and E1 carry the same request id and lie 501 ms apart, which matches `delay: 0.5` in
E1; the logger `faultline.simulate` and the path `/simulate/crash` show a deliberate
exit and not a defect. E1 is the last line of the log and E5 shows one startup, so no
restart happened in the log. E8–E12 show immediate refusals on four routes, which means
no listening socket. E13 shows that no investigator probe reached the process, and all
probes postdate E1, so the investigation did not cause the exit. Nothing speaks against
it.

### H2 — the process is alive and hung (invalidated)

A hung process keeps its listening socket: connections would be accepted or queued and
would time out. E8–E12 are refusals after 0 ms. E4 shows no slowdown before the stop,
and E1 announces an exit.

### H3 — an unhandled exception took the service down (invalidated)

Its only support is the CRITICAL line counted in E7, and that line is E1: an announced
exit, not an exception. E5 holds no `unhandled_exception` event and E6 no 5xx status.

### H4 — a degradation switch or a gateway tier injects failures (invalidated)

E5 holds no `chaos_enabled` or `chaos_failure` event, E6 no 502/503/504, and E8–E12 show
no HTTP answer at all, where an injected failure or a failing gateway still answers with
a status.

## Safe next steps

- Check, read-only, whether pid 40118 (named in the first log line) still exists and
  whether anything listens on port 8000 — that turns the announced exit into an observed
  one.
- Find out who or what sent `GET /simulate/crash` at 18:10:15.397Z (client
  127.0.0.1:59126, request id `3981074a9b8a`): an operator, a scheduled job, or a test.
- Check whether a supervisor is meant to restart this process, and read its output for
  the time after 18:10:15.898Z.
- Watch `lab/logs/app.log` for a second `startup` marker; while none appears, the outage
  continues.
- Ask the reporter what they saw ten minutes before the report: the log holds no line
  before 18:10:09.404Z.

## Gaps

- **Metrics unreadable.** `/metrics` refuses the connection (E9): no uptime, RSS, chaos
  gauge, request or exception counter. The sweep rests on the log and the probes.
- **"Fine ten minutes ago" not checked.** The log starts at 18:10:09.404Z and has no
  rotated backups; it shows about 6.5 seconds of healthy service before the exit.
- **Sender of the crash request unknown.** Only the client address and the request id
  are logged (E2).
- **Exit announced, not observed.** No process table and no supervisor output are on the
  surface; "not restarted" holds up to the last probe at 18:10:48Z.
- **`lab/server.out` was read.** The orchestrator read its tail during the baseline; the
  contract lists it as a runtime artifact, not as investigator surface. Its lines
  duplicated `app.log`, and no evidence is cited from it.
- **No lens, no deep-dive.** The judge validated in round 1 on deterministic evidence.
- **`usage.tokens` is null.** The session could not capture the orchestrator totals.

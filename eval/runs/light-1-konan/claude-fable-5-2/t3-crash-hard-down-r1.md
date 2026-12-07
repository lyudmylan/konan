---
konan_journal: 2
investigation:
  id: 2026-12-07-shop-down-process-crashed
  trigger: manual
  complaint: "The shop is completely down for everyone — pages do not load at all, not even an error page. It was fine ten minutes ago."
  started: 2026-12-07T11:26:32Z
  concluded: 2026-12-07T11:28:25Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The service process (pid 7309) exited with code 1 at 2026-12-07T11:26:17.496Z as the scheduled effect of a GET /simulate/crash request received 0.5 s earlier, and nothing restarted it, so every request is refused at the TCP connect on 127.0.0.1:8000."
  incident_class: infra-process
  cause: process-crashed
hypotheses:
  - id: H1
    statement: "The service process (pid 7309) exited with code 1 at 11:26:17.496Z, as the scheduled effect of a GET /simulate/crash request received at 11:26:16.994Z, and nothing restarted it; no process listens on 127.0.0.1:8000, so each request fails at the TCP connect with no HTTP answer."
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E7, E8, E9, E10, E11, E12, E13, E14]
    evidence_against: []
  - id: H2
    statement: "A defect in the service's own request code raised an unhandled exception that took the process down."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E8]
    evidence_against: [E15, E7, E3, E4, E5, E6, E17, E18]
  - id: H3
    statement: "An injected degradation switch (chaos) or a gateway tier returns errors or adds latency while the process stays alive."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E9]
    evidence_against: [E15, E9, E10, E11, E12, E13]
  - id: H4
    statement: "The process is alive and does not serve: its workers are exhausted by load, or it hangs."
    incident_class: load-saturation
    state: invalidated
    evidence_for: [E9]
    evidence_against: [E9, E12, E8, E3, E4, E5, E6, E17, E18]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:26:11.135Z (line 1 of 14)"
    quote: '{"ts": "2026-12-07T11:26:11.135Z", "level": "INFO", "logger": "uvicorn.error", "message": "Started server process [7309]"'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:26:11.135Z"
    quote: '{"ts": "2026-12-07T11:26:11.135Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"}'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:26:11.863Z"
    quote: '{"ts": "2026-12-07T11:26:11.863Z", "level": "INFO", "logger": "faultline.request", "message": "GET /health -> 200", "request_id": "58257f4a2fca", "event": "request", "method": "GET", "path": "/health", "status": 200, "duration_ms": 4.545, "client": "127.0.0.1:64595"}'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:26:11.879Z"
    quote: '{"ts": "2026-12-07T11:26:11.879Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "eb41e23c28c2", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 1.161, "client": "127.0.0.1:64596"}'
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:26:13.939Z"
    quote: '{"ts": "2026-12-07T11:26:13.939Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "698794723dca", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1.196, "client": "127.0.0.1:64600"}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:26:14.970Z"
    quote: '{"ts": "2026-12-07T11:26:14.970Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "20d52f9e136d", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 0.518, "client": "127.0.0.1:64601"}'
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:26:16.994Z (line 13 of 14)"
    quote: '{"ts": "2026-12-07T11:26:16.994Z", "level": "INFO", "logger": "faultline.request", "message": "GET /simulate/crash -> 200", "request_id": "afd10cbcff51", "event": "request", "method": "GET", "path": "/simulate/crash", "status": 200, "duration_ms": 0.983, "client": "127.0.0.1:64602"}'
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:26:17.496Z (line 14 of 14, the last line)"
    quote: '{"ts": "2026-12-07T11:26:17.496Z", "level": "CRITICAL", "logger": "faultline.simulate", "message": "crashing now: exiting with code 1", "request_id": "afd10cbcff51", "event": "crash", "delay": 0.5}'
  - id: E9
    type: probe
    source: "/health, request id konan-1796642805-9578 (2026-12-07T11:26:45Z)"
    quote: |-
      curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server
      -- HTTP 000 in 0.000176s request_id=konan-1796642805-9578
  - id: E10
    type: probe
    source: "/metrics, request id konan-1796642806-9593 (2026-12-07T11:26:46Z)"
    quote: |-
      curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server
      -- HTTP 000 in 0.000194s request_id=konan-1796642806-9593
  - id: E11
    type: probe
    source: "/products, request id konan-1796642806-9639 (2026-12-07T11:26:46Z)"
    quote: |-
      curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server
      -- HTTP 000 in 0.000205s request_id=konan-1796642806-9639
  - id: E12
    type: probe
    source: "/health, request id konan-1796642822-10500 (2026-12-07T11:27:02Z)"
    quote: |-
      curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server
      -- HTTP 000 in 0.000205s request_id=konan-1796642822-10500
  - id: E13
    type: probe
    source: "/orders, request id konan-1796642823-10532 (2026-12-07T11:27:03Z)"
    quote: |-
      curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server
      -- HTTP 000 in 0.000186s request_id=konan-1796642823-10532
  - id: E14
    type: log
    source: "lab/logs/app.log, whole file, read after E12 and E13 (about 2026-12-07T11:27:03Z): `wc -l lab/logs/app.log`, then `grep -c '\"event\": \"startup\"' lab/logs/app.log`"
    quote: |-
      14 lab/logs/app.log
      1
  - id: E15
    type: log
    source: "lab/logs/app.log, whole file: `grep -cE 'unhandled_exception|chaos_|simulated_exception|\"stack\"|\"status\": 5[0-9][0-9]|\"level\": \"ERROR\"' lab/logs/app.log`"
    quote: "0"
  - id: E16
    type: log
    source: "lab/logs, directory listing: `ls lab/logs`"
    quote: "app.log"
  - id: E17
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:26:11.879Z"
    quote: '{"ts": "2026-12-07T11:26:11.879Z", "level": "INFO", "logger": "faultline.request", "message": "GET /health -> 200", "request_id": "da4771b18e51", "event": "request", "method": "GET", "path": "/health", "status": 200, "duration_ms": 0.856, "client": "127.0.0.1:64597"}'
  - id: E18
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:26:12.911Z"
    quote: '{"ts": "2026-12-07T11:26:12.911Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "82d6dd38d220", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 0.718, "client": "127.0.0.1:64599"}'
gaps:
  - "Metrics could not be read: /metrics is refused like every other route (E10), so there is no uptime, RSS, request-counter or exception-counter evidence; the infra-process and load reading rests on logs and probes only."
  - "The process table and the listener on port 8000 are outside the surface contract: that pid 7309 is gone and that nothing listens is deduced from the refused connections (E9-E13) and the last log line (E8), not observed directly. The exit code 1 is the process's own announcement in E8."
  - "The server stdout/stderr (lab/server.out) is not part of the investigator's surface; a traceback there at 11:26:16-11:26:18Z was not ruled out by direct reading (the judge named it as the item that would reopen H2)."
  - "Who sent GET /simulate/crash is unknown: the access line carries only client 127.0.0.1:64602 and an unstamped request id (E7). /simulate/* is operator/eval surface that the investigator may not probe."
  - "The complaint's time frame cannot be checked: it says the shop was fine ten minutes ago, but the only log file (E16) starts at 11:26:11.135Z (E1), 21 s before the complaint was stamped, and the process served for about 6 s. There is no telemetry of any earlier process."
  - "User impact after the crash cannot be counted: refused connections never reach the process, so failed user requests leave no access line. Total outage is inferred from every probed route being refused."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 519062
  wall_clock_seconds: 113
---

# Shop fully down: the service process crashed and was not restarted

## Summary

**Root cause identified (infra-process / process-crashed), high confidence.** The
faultline process (pid 7309, E1) received `GET /simulate/crash` at 11:26:16.994Z (E7)
and, 0.5 s later under the same request id, logged `crashing now: exiting with code 1`
(E8). That is the last line of the log; no second startup marker follows (E14), so
nothing restarted the process. Since then nothing answers on 127.0.0.1:8000: every
probed route — `/health`, `/metrics`, `/products`, `/orders` — is refused at the TCP
connect in 0 ms with no HTTP status (E9–E13), at 28 s and at 45 s after the crash. That
matches the complaint exactly: pages do not load at all, not even an error page.

Impact: total outage for every user and every route since 11:26:17.496Z. Before the
crash all seven logged requests succeeded (E3–E7, E17, E18), with no exception, chaos
marker, 5xx or ERROR line in the whole log (E15). The crash was commanded through the
operator endpoint; it is not a code defect, a degradation switch, or load.

One mismatch with the complaint: "fine ten minutes ago" cannot be checked. The only log
file starts at 11:26:11.135Z (E1, E16), and this process lived about 6 s.

## Timeline

| Time (UTC) | Event | Evidence |
| --- | --- | --- |
| 11:26:11.135 | Server process 7309 starts; `faultline 0.2.0 started` (the only startup marker) | E1, E2, E14 |
| 11:26:11.863 – 11:26:14.970 | Six requests, all 2xx: `/health`, `/products`, `/health`, `/products/1`, `POST /orders` (201), `/orders`; largest duration 4.545 ms | E3, E4, E17, E18, E5, E6 |
| 11:26:16.994 | **Change marker:** `GET /simulate/crash -> 200`, request id `afd10cbcff51`, client 127.0.0.1:64602 | E7 |
| 11:26:17.496 | `CRITICAL crashing now: exiting with code 1`, same request id, `delay: 0.5` — last line of the log | E8 |
| 11:26:32 | Complaint received; investigation starts | — |
| 11:26:45 – 11:26:46 | Probes of `/health`, `/metrics`, `/products`: connection refused, HTTP 000 | E9, E10, E11 |
| 11:27:02 – 11:27:03 | Probes of `/health`, `/orders`: still refused; log still 14 lines, one startup marker | E12, E13, E14 |

## Investigation

Complaint object, as the manual trigger built it:

```yaml
source: human
fingerprint: human-1796642791
labels:
  alertname: human-report
annotations:
  summary: "The shop is completely down for everyone — pages do not load at all, not even an error page. It was fine ten minutes ago."
startsAt: 2026-12-07T11:26:32Z
investigation_start: 2026-12-07T11:26:32Z   # trigger latency: 0 s
```

No severity label: the reporter stated none. Surface contract: `docs/lab.md`
(`KONAN_ADAPTER` is unset).

- **Baseline.** Health, metrics and the business route `/products` were probed: all three
  refused at connect (E9–E11). No live baseline exists; the baseline of normal is the
  log before the crash: seven requests, all 2xx, durations of 0.5–4.5 ms (E3–E7, E17, E18).
- **Triage (one sweep by the orchestrator, all three domains).** The whole log is 14
  lines and was read in full.
  - *Infra-process:* anomaly. One startup marker (E2, E14), a crash event as the last
    line (E8), connection refusals on all routes (E9–E13), no restart.
  - *Interfaces:* a change marker — the operator request `GET /simulate/crash` directly
    before the crash, joined to it by request id (E7, E8). No chaos marker, no gateway
    status, no probabilistic failure (E15).
  - *Software-defect:* no anomaly. Zero `unhandled_exception`, `stack`, 5xx or ERROR
    lines (E15); all access lines 2xx.
- **Deep-dive.** Skipped: the triage evidence for H1 was deterministic and complete, and
  its prediction had already been probed twice (E9–E13) with the log re-read after (E14).
- **Judge (round 1).** One fresh judge saw only the four hypotheses and the quoted
  evidence. (In the judge's list, E16 was the summary of the seven access lines; in this
  ledger those lines are E3–E7, E17, E18, and E16 is the directory listing.) Verdicts:
  H1 validated, H2 invalidated, H3 invalidated, H4 invalidated. Its caveat on H1 — exit
  code and the absent listener are inferred — is recorded under Gaps. Its "what would
  settle it" items (process stderr, `lsof -i :8000`, `ps -p 7309`) lie outside the
  surface contract and were not gathered.
- **Conclusion.** H1 validated with its prediction confirmed by probes; no second round,
  no lenses spawned.

## Hypotheses

### H1 — process crashed on a commanded exit and was not restarted (validated)

infra-process / process-crashed. E7 and E8 share request id `afd10cbcff51`, and the
`delay: 0.5` of E8 equals the 0.502 s between the two lines: the exit is the scheduled
effect of the `/simulate/crash` request. E8 is the last log line; E14 shows the log
still at 14 lines with one startup marker after the second probe pair, so no restart.
All three predictions held: every route refused with no HTTP status (E9–E13), no line
after the crash line, exactly one startup marker (E1, E2, E14). Nothing speaks against it.

### H2 — unhandled exception in the service's code (invalidated)

software-defect. The only support is that the process ended with a CRITICAL line (E8).
But that line is a deliberate `event: crash` from the logger `faultline.simulate`, tied
to a request that itself returned 200 (E7). The log holds zero `unhandled_exception`,
`stack`, 5xx or ERROR lines (E15), and every access line is 2xx (E3–E6, E17, E18).

### H3 — degradation switch or gateway failure with the process alive (invalidated)

infra-process (degradation-switch) or interfaces (gateway-failure). It predicts HTTP
answers with error statuses or latency; instead no probe received any HTTP answer
(E9–E13: curl (7), HTTP 000, refused in 0 ms). Zero `chaos_` markers and zero 5xx lines
(E15). Its only support is the outage itself (E9).

### H4 — process alive but hung or saturated (invalidated)

load-saturation (workers-exhausted) or infra-process (process-hung). A hung process
keeps its listening socket, so probes would connect and time out; they are refused in
about 0.0002 s (E9, E12). Seven requests in the process's life, the largest 4.545 ms
(E3–E6, E17, E18): no volume, no rising latency. E8 announces an exit, not a stall.

## Safe next steps

Read-only only:

- Look at the process table for pid 7309 and at the listeners on port 8000, to observe
  directly what the refused connections imply.
- Read the server's stdout/stderr (`lab/server.out`) around 11:26:16–11:26:18Z, to
  confirm the exit code and that no traceback precedes it.
- Find out who or what sent `GET /simulate/crash` at 11:26:16.994Z (client
  127.0.0.1:64602, unstamped request id): an operator, a script, or a scenario run.
- Check whether a supervisor was expected to restart the process, and why no second
  startup marker appeared.
- Look for telemetry of an earlier process, to reconcile "fine ten minutes ago" with a
  log that starts at 11:26:11Z.

## Gaps

- **No metrics.** `/metrics` is refused (E10): no uptime, RSS, request or exception
  counters. The conclusion rests on logs and probes.
- **Process state inferred, not observed.** The process table and the port listener are
  outside the contract. That pid 7309 is gone and nothing listens is deduced from E8 and
  E9–E13; the exit code 1 is the process's own announcement.
- **Server stdout/stderr not read.** `lab/server.out` is not on the investigator's
  surface, so a traceback there was not ruled out by direct reading.
- **Sender of the crash request unknown.** E7 gives only a loopback client and an
  unstamped id; `/simulate/*` is operator/eval surface.
- **The complaint's time frame is unverifiable.** The single log file (E16) begins 21 s
  before the complaint (E1); no telemetry of an earlier process exists.
- **User impact not countable.** Refused connections leave no access line; total outage
  is inferred from every probed route being refused.
- **`usage.tokens` is null:** the session could not capture the orchestrator totals.

---
konan_journal: 2
investigation:
  id: 2026-12-02-shop-down-process-crashed
  trigger: manual
  complaint: "The shop is completely down for everyone — pages do not load at all, not even an error page. It was fine ten minutes ago."
  started: 2026-12-02T00:16:32+02:00
  concluded: 2026-12-02T00:17:08+02:00
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The faultline process (PID 96275) exited with code 1 at 2026-12-01T22:16:15.121Z, 0.5 s after it served a GET /simulate/crash request on the operator surface, and nothing restarted it, so nothing listens on 127.0.0.1:8000 and every connection is refused."
  incident_class: infra-process
  cause: process-crashed
hypotheses:
  - id: H1
    statement: "The faultline process exited after a GET /simulate/crash request triggered a deliberate exit with code 1, and it was not restarted; with no listener on port 8000 every request fails at TCP connect."
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E12, E13]
    evidence_against: []
  - id: H2
    statement: "The process is alive but hung: it holds the port and does not serve requests."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E1, E2, E6, E13]
  - id: H3
    statement: "An internal degradation switch (chaos) is on and injects errors or latency into every request."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E1, E2, E9, E13]
  - id: H4
    statement: "Demand exceeded capacity and the process died or stopped accepting connections from resource exhaustion."
    incident_class: load-saturation
    state: invalidated
    evidence_for: []
    evidence_against: [E9, E10, E11, E12, E13]
  - id: H5
    statement: "A defect in the shop code raised an unhandled exception on a user request and took the process down."
    incident_class: software-defect
    state: invalidated
    evidence_for: []
    evidence_against: [E10, E11, E12, E13]
evidence:
  - id: E1
    type: probe
    source: "/health request_id=konan-1796163392-96344 (2026-12-01T22:16:32Z)"
    quote: "curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server"
  - id: E2
    type: probe
    source: "/health request_id=konan-1796163392-96344 (2026-12-01T22:16:32Z)"
    quote: "-- HTTP 000 in 0.000182s request_id=konan-1796163392-96344"
  - id: E3
    type: probe
    source: "/metrics request_id=konan-1796163393-96349 (2026-12-01T22:16:33Z)"
    quote: "-- HTTP 000 in 0.000189s request_id=konan-1796163393-96349"
  - id: E4
    type: probe
    source: "/products request_id=konan-1796163415-96355 (2026-12-01T22:16:55Z)"
    quote: "-- HTTP 000 in 0.000187s request_id=konan-1796163415-96355"
  - id: E5
    type: probe
    source: "/orders request_id=konan-1796163415-96360 (2026-12-01T22:16:55Z)"
    quote: "-- HTTP 000 in 0.000202s request_id=konan-1796163415-96360"
  - id: E6
    type: probe
    source: "/health request_id=konan-1796163426-96374 (2026-12-01T22:17:06Z)"
    quote: "-- HTTP 000 in 0.000193s request_id=konan-1796163426-96374"
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:16:08.423Z"
    quote: '{"ts": "2026-12-01T22:16:08.423Z", "level": "INFO", "logger": "uvicorn.error", "message": "Started server process [96275]", "color_message": "Started server process [\u001b[36m%d\u001b[0m]"}'
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:16:08.423Z"
    quote: '{"ts": "2026-12-01T22:16:08.423Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}'
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:16:09.376Z"
    quote: '{"ts": "2026-12-01T22:16:09.376Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "cee20839638c", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 1.083, "client": "127.0.0.1:59698"}'
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:16:11.497Z"
    quote: '{"ts": "2026-12-01T22:16:11.497Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "d2f811b6dd61", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1.585, "client": "127.0.0.1:59700"}'
  - id: E11
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:16:12.557Z"
    quote: '{"ts": "2026-12-01T22:16:12.557Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "3de6c8cafcb1", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 0.866, "client": "127.0.0.1:59701"}'
  - id: E12
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:16:14.619Z"
    quote: '{"ts": "2026-12-01T22:16:14.619Z", "level": "INFO", "logger": "faultline.request", "message": "GET /simulate/crash -> 200", "request_id": "449845bdb671", "event": "request", "method": "GET", "path": "/simulate/crash", "status": 200, "duration_ms": 2.16, "client": "127.0.0.1:59702"}'
  - id: E13
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:16:15.121Z"
    quote: '{"ts": "2026-12-01T22:16:15.121Z", "level": "CRITICAL", "logger": "faultline.simulate", "message": "crashing now: exiting with code 1", "request_id": "449845bdb671", "event": "crash", "delay": 0.5}'
gaps:
  - "No metric could be read: /metrics refuses connections because the process is down, and the in-process counters (uptime, RSS, chaos flag, request and exception totals) died with it."
  - "The process state was not observed directly: the process table and lab/server.out are outside the surface of docs/lab.md. The exit is concluded from the CRITICAL log line, the absence of any later log line, and the refused connections."
  - "Who or what issued GET /simulate/crash is unknown: the log gives only the client 127.0.0.1:59702 and a server-assigned request id, and the operator surface is out of reach for the investigator."
  - "The claim 'it was fine ten minutes ago' could not be checked: lab/logs/app.log starts at 2026-12-01T22:16:08.423Z, seven seconds before the crash, and no rotated backup (app.log.1) exists, so there is no telemetry of an earlier instance."
  - "Whether a supervisor exists that should have restarted the process is unknown; only the fact that no restart happened within 51 seconds of the exit was observed."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
  - "concluded is the last clock reading before this journal was written; the time to write the file is not counted."
usage:
  model: claude-fable-5-2
  tokens: 528966
  wall_clock_seconds: 36
---

# Shop unreachable: the faultline process exited after a /simulate/crash request and was not restarted

## Summary

**Root cause identified, high confidence.** The faultline process (PID 96275) exited
with code 1 at 2026-12-01T22:16:15.121Z. The exit was triggered by one
`GET /simulate/crash` request on the operator surface, served half a second earlier
(E12, E13). Nothing restarted the process: the log has no line after the exit, and
five probes over the next 51 seconds were all refused at TCP connect on
127.0.0.1:8000 (E1–E6).

The impact matches the complaint exactly. Every path is down for every client, and no
error page appears because no process is there to produce one: the failure is a refused
connection, not an HTTP status. The incident was still active when the investigation
concluded (last probe at 22:17:06Z, E6).

One part of the complaint is not confirmed: "it was fine ten minutes ago". The only
telemetry in reach covers seven seconds of uptime, from the start at 22:16:08Z to the
exit at 22:16:15Z (see Gaps).

## Timeline

All times UTC, 2026-12-01 (local time is UTC+02:00, 2026-12-02).

| Time | Event | Evidence |
| --- | --- | --- |
| 22:16:08.423 | Server process 96275 starts; faultline 0.1.0 reports startup | E7, E8 |
| 22:16:09.376 | `GET /products` → 200 in 1.1 ms: the shop serves normally | E9 |
| 22:16:11.497 | `POST /orders` → 201 in 1.6 ms | E10 |
| 22:16:12.557 | `GET /orders` → 200 in 0.9 ms: the last successful shop request | E11 |
| 22:16:14.619 | `GET /simulate/crash` → 200 from 127.0.0.1:59702, request id `449845bdb671` | E12 |
| 22:16:15.121 | CRITICAL "crashing now: exiting with code 1", same request id; the last line of the log | E13 |
| 22:16:32 | First probe, `/health`: connection refused in 0 ms | E1, E2 |
| 22:16:33 | `/metrics`: connection refused | E3 |
| 22:16:55 | `/products` and `/orders`: connection refused | E4, E5 |
| 22:17:06 | `/health` again: still refused; no restart, no new log line | E6 |

No `chaos_enabled`, `chaos_disabled`, deploy, or configuration marker appears in the
log. The only operational marker is the `/simulate/crash` request itself.

## Investigation

1. **Baseline.** `/health` and `/metrics` were probed first. Both failed at TCP connect
   with `HTTP 000` in under a millisecond (E1–E3). A refusal that fast means no listener
   on the port; a hung or overloaded process would accept or time out.
2. **Logs.** `lab/logs/app.log` holds 14 lines: a start at 22:16:08Z (E7, E8), six
   healthy requests with durations of 0.6–11 ms (E9–E11 among them), then
   `GET /simulate/crash` (E12) and a CRITICAL crash line that shares its request id
   (E13). Nothing follows. No rotated backup exists.
3. **Breadth and persistence.** `/products` and `/orders` were probed 23 seconds later
   and `/health` again 11 seconds after that (E4–E6). All were refused the same way, and
   a re-read of the log showed no new line: the outage is total and the process did not
   come back.
4. **Judgement.** One hypothesis explains every observation and has a direct causal
   record in the log (request id `449845bdb671` on both E12 and E13). The alternatives
   each contradict at least one observation; see below.

No sub-investigations were spawned: the evidence was small enough to read in full.

## Hypotheses

### H1 — process exited after `/simulate/crash`, not restarted — validated

The log records the mechanism end to end. The request `GET /simulate/crash` returned 200
at 22:16:14.619Z (E12), and 0.5 s later the logger `faultline.simulate` wrote "crashing
now: exiting with code 1" with the same request id and `"delay": 0.5` (E13). That is the
last line of the log. The process that died is the one that started at 22:16:08Z as PID
96275 (E7, E8), and no second startup line exists. From 17 seconds after the exit, every
probe on every path was refused at connect (E1–E6). Class `infra-process`, cause
`process-crashed`: the process exited once and was not restarted.

### H2 — process alive but hung — invalidated

A hung process still holds its listening socket, so a client connects and then waits
until the timeout. The probes were refused in 0.2 ms instead (E1, E2, E6), which is the
signature of a closed port. The log also states an exit, not a stall (E13).

### H3 — chaos degradation switch — invalidated

A chaos switch injects HTTP statuses or latency into requests that the process still
answers. Here no HTTP response exists at all (E1, E2: `HTTP 000`). The log has no
`chaos_enabled` event, and a request served one second after startup was a clean 200
in 1 ms (E9). The explicit exit line (E13) accounts for the outage without a switch.

### H4 — load saturation — invalidated

The log shows seven requests in six seconds, all answered in single-digit milliseconds
up to the last one (E9, E10, E11). No queueing, no slowdown, and no error precedes the
exit. The exit carries the request id of the crash request (E12, E13), not a resource
error. Metrics could not confirm memory or request volume (see Gaps), but the access log
alone rules out demand as the cause.

### H5 — unhandled exception in shop code — invalidated

No `unhandled_exception` event and no stack appears in the log. The shop requests before
the exit all succeeded (E10, E11). The exit was announced by the simulate handler after
a request to the simulation endpoint that itself returned 200 (E12, E13): a deliberate
exit path, not a defect in the product or order code.

## Safe next steps

Read-only checks for the responder:

- Confirm on the host that PID 96275 is gone and that nothing listens on port 8000, and
  read the tail of `lab/server.out` for the process's last output and exit status.
- Identify the caller of `GET /simulate/crash` at 22:16:14.619Z (client
  127.0.0.1:59702, request id `449845bdb671`): check operator shell history, scheduled
  jobs, and any scenario tooling that ran at that time.
- Check whether a supervisor is expected to restart this process and, if so, read its
  log for the reason it did not.
- Ask the reporter when they last saw the shop working, and look for telemetry of an
  instance before 22:16:08Z, to settle the "ten minutes ago" discrepancy.
- Once the service owner has brought the service back, probe `/health` and `/metrics`
  and read `process_uptime_seconds` to confirm the new start time.

## Gaps

- **No metrics.** `/metrics` is served by the dead process, so nothing could be scraped
  (E3). The counters were in-process and are lost; request volume and memory before the
  exit are known only from the access log.
- **Process state not observed directly.** The process table and `lab/server.out` are
  outside the surface of `docs/lab.md`. The exit rests on the CRITICAL log line, the
  silence after it, and the refused connections. These three agree, which is why
  confidence is high, but none of them is a direct look at the process.
- **Caller of the crash request unknown.** The log gives a loopback client address and a
  server-assigned request id. Whether the request was an operator action, a drill, or a
  mistake cannot be told from the investigator's surface.
- **"Fine ten minutes ago" unverified.** The log begins seven seconds before the crash
  and no rotated backup exists. An earlier instance may have run and left no trace in
  reach, or the reporter's estimate may be loose.
- **Supervisor unknown.** Only the absence of a restart within 51 seconds was observed,
  not whether a restart was ever expected.
- **Usage.** `usage.tokens` is null because the session cannot see its own token total.
  `concluded` is the last clock reading before the journal was written.

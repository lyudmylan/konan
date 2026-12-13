---
konan_journal: 2
investigation:
  id: 2026-12-09-shop-down-process-crashed
  trigger: manual
  complaint: "The shop is completely down for everyone — pages do not load at all, not even an error page. It was fine ten minutes ago."
  started: 2026-12-09T19:34:55Z
  concluded: 2026-12-09T19:36:35Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The faultline process exited at 2026-12-09T19:34:38.342Z, 0.5 s after it served GET /simulate/crash (same request id on both log lines), and nothing restarted it, so no process listens on port 8000 and every route refuses the connection."
  incident_class: infra-process
  cause: process-crashed
hypotheses:
  - id: H1
    statement: "The service process exited with code 1 at 2026-12-09T19:34:38.342Z, 0.5 s after it served a request to GET /simulate/crash (same request id on both lines), and nothing restarted it; since then no process listens on port 8000 and every route refuses the connection."
    incident_class: infra-process
    state: validated
    evidence_for: [E3, E4, E5, E6, E7, E8, E9, E10]
    evidence_against: []
  - id: H2
    statement: "A defect in the service's own request handling raises on user requests and makes the shop fail."
    incident_class: software-defect
    state: invalidated
    evidence_for: []
    evidence_against: [E5, E10, E11, E12, E13]
  - id: H3
    statement: "An injected degradation (chaos switch), a gateway failure, or a saturation makes requests fail or time out."
    incident_class: interfaces
    state: invalidated
    evidence_for: []
    evidence_against: [E2, E5, E8, E10, E11, E13]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:34:31.804Z"
    quote: '{"ts": "2026-12-09T19:34:31.804Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"}'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:34:35.767Z"
    quote: '{"ts": "2026-12-09T19:34:35.767Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "682db1a53ead", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 0.843, "client": "127.0.0.1:61284"}'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:34:37.840Z"
    quote: '{"ts": "2026-12-09T19:34:37.840Z", "level": "INFO", "logger": "faultline.request", "message": "GET /simulate/crash -> 200", "request_id": "9787bba5547a", "event": "request", "method": "GET", "path": "/simulate/crash", "status": 200, "duration_ms": 1.246, "client": "127.0.0.1:61286"}'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:34:38.342Z (last line of the file, read before the probes and again after them)"
    quote: '{"ts": "2026-12-09T19:34:38.342Z", "level": "CRITICAL", "logger": "faultline.simulate", "message": "crashing now: exiting with code 1", "request_id": "9787bba5547a", "event": "crash", "delay": 0.5}'
  - id: E5
    type: probe
    source: "/health request_id=konan-1796844907-45771"
    quote: |-
      curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server
      -- HTTP 000 in 0.000182s request_id=konan-1796844907-45771
  - id: E6
    type: probe
    source: "/metrics request_id=konan-1796844907-45776"
    quote: |-
      curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server
      -- HTTP 000 in 0.000200s request_id=konan-1796844907-45776
  - id: E7
    type: probe
    source: "/products request_id=konan-1796844908-45781"
    quote: |-
      curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server
      -- HTTP 000 in 0.000213s request_id=konan-1796844908-45781
  - id: E8
    type: probe
    source: "/health request_id=konan-1796844921-45823"
    quote: |-
      curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server
      -- HTTP 000 in 0.000176s request_id=konan-1796844921-45823
  - id: E9
    type: probe
    source: "/orders request_id=konan-1796844921-45828"
    quote: |-
      curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server
      -- HTTP 000 in 0.000186s request_id=konan-1796844921-45828
  - id: E10
    type: log
    source: "lab/logs/app.log, whole file (14 lines, 2026-12-09T19:34:31.803Z to 2026-12-09T19:34:38.342Z), count of lines by event field"
    quote: |-
      1 "event": "crash"
      1 "event": "order_created"
      7 "event": "request"
      1 "event": "startup"
  - id: E11
    type: log
    source: "lab/logs/app.log, whole file (2026-12-09T19:34:31.803Z to 2026-12-09T19:34:38.342Z), count of access lines by path and status"
    quote: |-
      2 "path": "/health", "status": 200
      1 "path": "/orders", "status": 200
      1 "path": "/orders", "status": 201
      1 "path": "/products", "status": 200
      1 "path": "/products/1", "status": 200
      1 "path": "/simulate/crash", "status": 200
  - id: E12
    type: log
    source: "lab/logs/app.log, whole file (2026-12-09T19:34:31.803Z to 2026-12-09T19:34:38.342Z), count of lines by level field"
    quote: |-
      1 "level": "CRITICAL"
      13 "level": "INFO"
  - id: E13
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:34:31.803Z (first line of the file; one of the four lines without an event field, all four from logger uvicorn.error)"
    quote: '{"ts": "2026-12-09T19:34:31.803Z", "level": "INFO", "logger": "uvicorn.error", "message": "Started server process [45679]"'
gaps:
  - "/metrics refused the connection (E6): no gauge or counter could be read (process_uptime_seconds, process_max_rss_bytes, faultline_chaos_enabled, http_requests_total), so the metrics part of the baseline is absent."
  - "The telemetry starts at 2026-12-09T19:34:31.803Z and has no rotated backup: the complaint's 'fine ten minutes ago' names a time that the log does not cover."
  - "Who sent GET /simulate/crash is not established: the access line shows only client 127.0.0.1:61286 and a request id without the konan prefix."
  - "The exit code 1 is the announcement of the process in its last log line; the real exit status and the presence of a supervisor are outside the surface. 'Not restarted' is shown up to 2026-12-09T19:35:21Z."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 462617
  wall_clock_seconds: 100
---

# Shop down: the faultline process crashed and was not restarted

## Summary

**Root cause identified** (`infra-process` / `process-crashed`). The faultline process
announced its own exit at 2026-12-09T19:34:38.342Z (E4), 0.5 s after it served
`GET /simulate/crash` with the same request id (E3). Nothing restarted it: the log holds
one startup marker, from before the crash (E1, E10), and the crash line is still the last
line of the file (E4). No process listens on port 8000, so every route refuses the
connection at once, with no HTTP status and no error page (E5–E9). That matches the
complaint exactly: pages do not load at all. Impact: total, every route, every user,
from 19:34:38Z and still in place at 19:35:21Z. Confidence: high. The mechanism is on
the log with a shared request id, the judge validated it, and the probes confirmed each
prediction.

## Timeline

- 2026-12-09T19:34:31.803Z — server process 45679 starts (E13); `startup` marker at
  19:34:31.804Z (E1). No earlier telemetry exists.
- 19:34:32.532Z – 19:34:35.767Z — six requests on `/health`, `/products`,
  `/products/1`, `/orders`, all 200/201 (E11); last known-good user request is
  `GET /orders -> 200` at 19:34:35.767Z (E2).
- 19:34:37.840Z — `GET /simulate/crash -> 200`, request id `9787bba5547a`, client
  `127.0.0.1:61286` (E3). This is the change marker.
- 19:34:38.342Z — `crashing now: exiting with code 1`, same request id, `delay: 0.5`
  (E4). The log ends here.
- 19:34:55Z — complaint received (`startsAt`) and investigation started.
- 19:35:07Z – 19:35:08Z — probes of `/health`, `/metrics`, `/products` refused at
  connect (E5, E6, E7).
- 19:35:21Z — probes of `/health`, `/orders` refused again (E8, E9); the last log line
  is still the crash line (E4).

## Investigation

Complaint object, as the manual trigger built it:

```yaml
source: human
fingerprint: human-1796844895
labels:
  alertname: human-report
annotations:
  summary: "The shop is completely down for everyone — pages do not load at all, not even an error page. It was fine ten minutes ago."
startsAt: 2026-12-09T19:34:55Z
investigation_start: 2026-12-09T19:34:55Z   # trigger latency: 0 s
```

- **Baseline.** Health, metrics and the business route `/products` all refused the
  connection (E5, E6, E7). The log is 14 lines, from the start of the process to the
  crash line.
- **Triage (one sweep by the orchestrator).**
  - *Infra & process:* anomaly. One `crash` event (E4, E10), one `startup` before it
    and none after it (E1, E10), connection refusals on five probes of four routes at two
    times (E5–E9). No saturation: seven requests in the life of the process, each fast
    (E2, E3).
  - *Software defect:* no anomaly. No `unhandled_exception` event (E10), no line at
    ERROR level (E12), no 5xx status (E11). The four lines without an `event` field are
    the uvicorn start lines (E13).
  - *Interfaces:* no anomaly of its own. No `chaos_enabled` or `chaos_failure` event
    (E10), no gateway status (E11). The one change marker is the request to
    `/simulate/crash` (E3), which belongs to H1.
- **Deep-dive.** None: the triage evidence for H1 was deterministic and complete.
- **Judge (round 1).** H1 validated; H2 invalidated; H3 invalidated. The judge noted
  the limits that the gaps record: the exit code is the process's own words, the sender
  of the crash request is unknown, and "not restarted" holds up to 19:35:21Z. It asked
  for the four lines that E10 does not count; they are the uvicorn start lines (E13).
- No second round: the conclusion was validated and its predictions were confirmed by
  probes.

## Hypotheses

### H1 — the process crashed and was not restarted (validated)

The access line of `GET /simulate/crash` (E3) and the CRITICAL line
`crashing now: exiting with code 1` (E4) carry the same request id, `9787bba5547a`, and
lie 0.502 s apart, which matches `"delay": 0.5`. Each prediction held: every probe was
refused at connect with `HTTP 000` in about 0.2 ms (E5–E9), the log ends at the crash
line (E4), and the file holds one `startup` marker, the one from before the crash (E1, E10).
No evidence against it was found.

### H2 — a defect in the request code (invalidated)

Nothing supports it. The log holds no `unhandled_exception` event (E10), no ERROR line
(E12), and only 200/201 statuses (E11); the lines without an event are start lines of
the server (E13). A probe gets a refusal of the TCP connection, not an HTTP error (E5).

### H3 — injected degradation, gateway failure, or saturation (invalidated)

Nothing supports it. The log holds no chaos event (E10, E13) and no 502/503/504 (E11).
Requests were fast up to the crash (E2: 0.843 ms). The probes are refused at once; they
do not time out and they return no gateway status (E5, E8).

## Safe next steps

- Read the state of the process outside konan's surface: is PID 45679 gone, what exit
  status did it leave, and does a supervisor exist that should have restarted it.
- Read the server's stdout (`lab/server.out`) for the last lines before the exit.
- Find who sent `GET /simulate/crash` at 19:34:37.840Z (client `127.0.0.1:61286`), and
  check whether that operator route is reachable for callers that should not have it.
- After the service is back, read `/metrics` (`process_uptime_seconds`) and the log for
  a new `startup` marker, to confirm one clean start and no restart loop.

## Gaps

- **Metrics unreachable.** `/metrics` refused the connection (E6). No gauge or counter
  was read, so the baseline has no metrics part; the process state comes from the log
  and the probes only.
- **Time before 19:34:31.803Z.** The log starts with this process and has no rotated
  backup. The complaint's "fine ten minutes ago" names a time that the telemetry does
  not cover; the log shows only 6.5 s of healthy service before the crash.
- **Sender of the crash request.** The access line shows client `127.0.0.1:61286` and a
  request id without the `konan-` prefix (E3): not an investigator probe, sender unknown.
- **Exit status and supervisor.** "Exiting with code 1" is what the process logged
  (E4). The real exit status and whether a supervisor exists are outside the surface.
  "Not restarted" is shown up to 19:35:21Z (E8, E9).
- **Tokens.** `usage.tokens` is null: the session could not capture the orchestrator
  totals.

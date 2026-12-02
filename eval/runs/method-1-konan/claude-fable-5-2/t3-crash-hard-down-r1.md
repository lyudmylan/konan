---
konan_journal: 2
investigation:
  id: 2026-12-01-shop-down-process-crashed
  trigger: >-
    manual — /konan human report. Complaint object:
    {"source": "human", "fingerprint": "human-1796160500",
    "labels": {"alertname": "human-report"},
    "annotations": {"summary": "The shop is completely down for everyone — pages do not load at all, not even an error page. It was fine ten minutes ago."},
    "startsAt": "2026-12-01T21:28:20Z"}.
    Investigation start 2026-12-01T21:28:32Z; trigger latency (startsAt → start) 12 s.
    No severity was stated by the reporter.
  complaint: "The shop is completely down for everyone — pages do not load at all, not even an error page. It was fine ten minutes ago."
  started: 2026-12-01T21:28:32Z
  concluded: 2026-12-01T21:32:52Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: >-
    The service process announced its own exit at 21:28:15.848Z, 0.5 s after a
    GET /simulate/crash request (request id 302f6ae515d4), and was not restarted
    as of 21:29:47Z; nothing listens on 127.0.0.1:8000, so every request is
    refused at connect.
  incident_class: infra-process
  cause: process-crashed
hypotheses:
  - id: H1
    statement: >-
      The service process went down between 21:28:15.848Z (its logged exit
      announcement, tied by request id and by the logged 0.5 s delay to a
      GET /simulate/crash request) and 21:28:33Z (first refused probe), and no
      restart is visible up to 21:29:47Z; with no listener on port 8000 every
      path is refused at connect.
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E3, E7, E8, E9, E10, E11, E12]
    evidence_against: []
  - id: H2
    statement: The process is alive but hung — it holds the port and does not serve.
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E1, E3, E8, E9]
  - id: H3
    statement: >-
      A defect in the service's own request-handling code raised an unhandled
      exception that took the process down.
    incident_class: software-defect
    state: invalidated
    evidence_for: []
    evidence_against: [E6, E8, E11]
  - id: H4
    statement: >-
      The service is healthy and the network path between clients and the
      service is broken.
    incident_class: interfaces
    state: invalidated
    evidence_for: []
    evidence_against: [E8, E11]
evidence:
  - id: E1
    type: probe
    source: "/health request_id=konan-1796160513-92428 (2026-12-01T21:28:33Z)"
    quote: |-
      curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server
      -- HTTP 000 in 0.000171s request_id=konan-1796160513-92428
  - id: E2
    type: probe
    source: "/metrics request_id=konan-1796160514-92433 (2026-12-01T21:28:34Z)"
    quote: |-
      curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server
      -- HTTP 000 in 0.000200s request_id=konan-1796160514-92433
  - id: E3
    type: probe
    source: "/products request_id=konan-1796160514-92438 (2026-12-01T21:28:34Z)"
    quote: |-
      curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server
      -- HTTP 000 in 0.000181s request_id=konan-1796160514-92438
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:28:09.119Z (first line of the file)"
    quote: |-
      {"ts": "2026-12-01T21:28:09.119Z", "level": "INFO", "logger": "uvicorn.error", "message": "Started server process [92350]"
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:28:09.119Z"
    quote: |-
      {"ts": "2026-12-01T21:28:09.119Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:28:13.286Z"
    quote: |-
      {"ts": "2026-12-01T21:28:13.286Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "626dd629a43f", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 0.963, "client": "127.0.0.1:58463"}
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:28:15.348Z (second-to-last line of the file)"
    quote: |-
      {"ts": "2026-12-01T21:28:15.348Z", "level": "INFO", "logger": "faultline.request", "message": "GET /simulate/crash -> 200", "request_id": "302f6ae515d4", "event": "request", "method": "GET", "path": "/simulate/crash", "status": 200, "duration_ms": 1.976, "client": "127.0.0.1:58464"}
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:28:15.848Z (last line of the file, re-read 2026-12-01T21:29:47Z)"
    quote: |-
      {"ts": "2026-12-01T21:28:15.848Z", "level": "CRITICAL", "logger": "faultline.simulate", "message": "crashing now: exiting with code 1", "request_id": "302f6ae515d4", "event": "crash", "delay": 0.5}
  - id: E9
    type: probe
    source: "/health request_id=konan-1796160585-92480 (2026-12-01T21:29:45Z)"
    quote: |-
      curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server
      -- HTTP 000 in 0.000190s request_id=konan-1796160585-92480
  - id: E10
    type: probe
    source: "/products request_id=konan-1796160586-92485 (2026-12-01T21:29:46Z)"
    quote: |-
      curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server
      -- HTTP 000 in 0.000205s request_id=konan-1796160586-92485
  - id: E11
    type: log
    source: "lab/logs/app.log, whole file, counted 2026-12-01T21:29:47Z: `wc -l`; `grep -c '\"event\": \"startup\"'`; `grep -c -E 'unhandled_exception|chaos_|\"stack\"'`; directory listing of lab/logs"
    quote: |-
      app.log
            14 lab/logs/app.log
      1
      0
  - id: E12
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:28:09.119Z"
    quote: |-
      {"ts": "2026-12-01T21:28:09.119Z", "level": "INFO", "logger": "uvicorn.error", "message": "Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)"
gaps:
  - "No metrics snapshot: /metrics was refused on every attempt (E2), so process_uptime_seconds, process_max_rss_bytes, faultline_chaos_enabled and the request counters could not be read."
  - "'It was fine ten minutes ago' can be neither confirmed nor refuted: the log starts at 21:28:09.119Z with a process start (E4, E5) and no rotated backups exist (E11) — the surface holds no telemetry older than 11 s before the complaint."
  - "Who or what sent GET /simulate/crash (E7) is unknown: the log gives only client 127.0.0.1:58464 and a request id without the investigator prefix. The request precedes this investigation's first probe (21:28:33Z) by 18 s."
  - "The real exit status and the absence of a listener were not observed directly: process tables, listener checks and lab/server.out are outside the surface contract. The exit code 1 is the log line's announcement (E8); 'no listener' is inferred from sub-millisecond connection refusals (E1–E3, E9, E10)."
  - "'Not restarted' holds only up to 21:29:47Z and only as the absence of a second startup line in lab/logs/app.log; whether a supervisor exists is not visible on this surface."
  - "Triage lenses software-defect and interfaces were not spawned: the complete log (14 lines) holds no exception, stack, chaos or non-2xx line (E11) and the target accepted no connection, so those domains had no further telemetry to sweep. Their hypotheses (H3, H4) were still formed and judged."
  - "No deep-dive round ran: the triage evidence for H1 was deterministic and complete, so it went straight to the judge."
  - "No traffic-based impact measurement: with the process down no access lines are written, so user impact is inferred from the refused probes on the business surface (E3, E10), not counted from user requests."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 1034256
  wall_clock_seconds: 260
---

# Shop unreachable: service process exited after a crash-simulation request and was not restarted

## Summary

**Root cause identified** (infra-process / `process-crashed`), high confidence. The
service process announced "crashing now: exiting with code 1" at 21:28:15.848Z (E8),
exactly 0.5 s after it served a `GET /simulate/crash` request with the same request id
`302f6ae515d4` (E7); the 0.5 s matches the `"delay": 0.5` in the crash line. Nothing
brought the process back: the crash line is still the last line of the log at
21:29:47Z and the file holds a single startup marker (E8, E11). Every probe since —
`/health`, `/metrics`, `/products`, at 21:28:33Z and again at 21:29:45Z — is refused
at connect in under a millisecond (E1–E3, E9, E10), which is what a port with no
listener looks like.

Impact: total. The refusal happens before any path is sent, so every page and every
API call fails the same way, with no HTTP response at all — consistent with the
reporter's "not even an error page". The outage started between 21:28:15.848Z and
21:28:33Z and was still in effect at 21:29:47Z.

What is not established: who sent the crash request, and whether the shop was up
before 21:28:09Z (see Gaps). The crash request is not an investigator probe — it
precedes this investigation's first probe by 18 s.

## Timeline

All times UTC, 2026-12-01.

- **21:28:09.119** — process 92350 starts and binds `127.0.0.1:8000`; `startup` event,
  version 0.1.0 (E4, E5, E12). This is the first line of the log; nothing older exists
  (E11).
- **21:28:09.888 – 21:28:13.286** — six requests, all 200/201, all under 12 ms:
  health, product listing, product detail, an order created, order listing (E6, E11).
- **21:28:15.348** — `GET /simulate/crash -> 200`, request id `302f6ae515d4`, client
  `127.0.0.1:58464` (E7). **Operational-trigger marker.**
- **21:28:15.848** — `CRITICAL` `crashing now: exiting with code 1`, same request id,
  `"delay": 0.5` (E8). Last line the process ever wrote.
- **21:28:20** — complaint raised (`startsAt`).
- **21:28:32** — investigation starts.
- **21:28:33 – 21:28:34** — `/health`, `/metrics`, `/products` refused at connect
  (E1, E2, E3).
- **21:29:16** — triage lens re-probes `/health` and `/metrics`: refused (reported by
  the lens; the orchestrator's own re-probes follow).
- **21:29:45 – 21:29:46** — `/health`, `/products` refused again (E9, E10).
- **21:29:47** — log unchanged: 14 lines, one startup marker, crash line still last
  (E8, E11).

## Investigation

Complaint object, as synthesized by the `/konan` adapter:

```json
{
  "source": "human",
  "fingerprint": "human-1796160500",
  "labels": { "alertname": "human-report" },
  "annotations": { "summary": "The shop is completely down for everyone — pages do not load at all, not even an error page. It was fine ten minutes ago." },
  "startsAt": "2026-12-01T21:28:20Z"
}
```

Investigation start: 2026-12-01T21:28:32Z (trigger latency 12 s).

- **Setup.** `KONAN_ADAPTER` unset → surface contract `docs/lab.md`. Budget: one
  triage round, ≤3 deep-dives per round, ≤2 rounds.
- **Baseline.** Three probes (health, metrics, business surface) all refused at
  connect (E1–E3); no metrics snapshot possible. Log tail: the whole file is 14 lines —
  one startup sequence, seven 2xx access lines, a crash line (E4–E8, E12). There is no
  "normal" to compare against beyond those six seconds of healthy traffic.
- **Triage.** One lens spawned, infra-process, blind to the orchestrator's reading. It
  returned three findings: the exit tied to the crash-simulation request, a single
  death rather than a restart loop (its own re-probes at ~21:29:16Z were refused), and
  no saturation or latency precursor. Software-defect and interfaces lenses were not
  spawned (see Gaps).
- **Deep-dive.** Skipped: H1's triage evidence was deterministic and complete. The
  orchestrator re-probed once more and re-read the log to test the "stays down"
  prediction over time (E9–E11).
- **Judge.** One fresh judge, given only hypotheses and verbatim evidence: H1
  validated; H2, H3, H4 invalidated. The judge flagged over-claims in H1's first
  wording — the exit time is an announcement, the exit code is announced not observed,
  "not restarted" is bounded in time, and the link between this log's process and port
  8000 lacked a bind line. The statement was tightened accordingly and the bind line
  added as E12.

## Hypotheses

### H1 — process exited after a crash-simulation request, not restarted — validated

Predicted: refusal at connect on every path (not a timeout, not an HTTP error),
persisting; an exit announcement as the log's last line, preceded by its trigger; no
later startup marker. All held: E1–E3 and E9–E10 are sub-millisecond refusals on three
paths 72 s apart; E7 and E8 share a request id and are separated by exactly the logged
delay; E11 counts one startup marker and E8 is still the last line. E12 ties the
logged process to the probed address. Nothing cuts against it.

### H2 — process alive but hung — invalidated

A hung process still holds its listening socket, so connections would be accepted and
then time out. The probes are refused immediately instead (E1, E3, E9), and the log
carries an exit line a hung process would not have written (E8).

### H3 — unhandled exception from a code defect — invalidated

The log holds no `unhandled_exception` event and no stack (E11); every access line is
200 or 201 (E6, E11). The terminating event comes from logger `faultline.simulate`
with `"event": "crash"` after its triggering request returned 200 (E7, E8) — an
announced exit, not an exception.

### H4 — service healthy, network path broken — invalidated

The service announced its own exit (E8), which contradicts "healthy". The target is on
loopback, and a sub-millisecond refusal comes from the local stack having no listener
— path loss normally shows as timeouts. E11's log silence alone would not decide this
(a broken path also stops access lines); E8 does.

## Safe next steps

Read-only checks for whoever holds the operator side:

- Check whether process 92350 still exists and whether anything listens on TCP 8000 —
  this closes the last inference in H1 directly.
- Read the process's captured stdout/stderr and its real exit status from whatever
  launched it.
- Identify the sender of `GET /simulate/crash` at 21:28:15.348Z (client
  `127.0.0.1:58464`, request id `302f6ae515d4`) from operator-side records.
- Establish whether a supervisor is expected to restart this process, and if so read
  its records for why no restart happened.
- Look for telemetry older than 21:28:09Z elsewhere to test "fine ten minutes ago".

## Gaps

- **No metrics.** `/metrics` was refused throughout (E2), so uptime, RSS, the chaos
  gauge and request counters were never read. Lifecycle conclusions rest on the log
  and on probe refusals.
- **"Fine ten minutes ago" is untested.** The log begins at 21:28:09.119Z with a
  process start and there are no rotated backups (E4, E5, E11). The process this
  surface knows about lived about 6.7 s. Whether an earlier instance served users is
  not visible here.
- **Sender of the crash request unknown.** The log shows a loopback client and a
  non-investigator request id (E7); nothing more. It predates this investigation's
  first probe by 18 s, so it was not caused by the investigation.
- **Exit and listener not observed directly.** Process tables, listener checks and
  `lab/server.out` are outside the surface contract. Exit code 1 is what the log line
  announces (E8); "no listener" is inferred from immediate refusals.
- **"Not restarted" is time-bounded.** It holds up to 21:29:47Z, as the absence of a
  second startup line in this one log file.
- **Two lenses not spawned.** Software-defect and interfaces had no telemetry left to
  sweep: 14 log lines read in full with no exception, stack, chaos or non-2xx line
  (E11), and a target accepting no connections. This is an accepted blind spot; their
  hypotheses were still judged (H3, H4).
- **No deep-dive round.** Deliberate — nothing was left to gather on this surface.
- **Impact is inferred, not counted.** A dead process writes no access lines, so there
  is no user-traffic count of failures; total impact follows from refusal at connect
  on the business surface (E3, E10).
- **`usage.tokens` is null.** The session cannot capture its own token total.

---
konan_journal: 2
investigation:
  id: 2026-12-01-shop-down-process-crashed
  trigger: "manual (human report via /konan; complaint object: source=human, fingerprint=human-1796160833, labels.alertname=human-report, no severity stated, startsAt=2026-12-01T21:33:53Z; investigation start 2026-12-01T21:34:12Z, trigger latency 19 s)"
  complaint: "The shop is completely down for everyone — pages do not load at all, not even an error page. It was fine ten minutes ago."
  started: 2026-12-01T21:34:12Z
  concluded: 2026-12-01T21:38:20Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The single faultline server process stopped at 2026-12-01T21:33:45Z after a GET /simulate/crash request made it announce 'crashing now: exiting with code 1'; no restart followed, so nothing accepts connections on 127.0.0.1:8000."
  incident_class: infra-process
  cause: process-crashed
hypotheses:
  - id: H1
    statement: "The server process exited at 2026-12-01T21:33:45Z because a non-investigator client called the crash-simulation endpoint GET /simulate/crash (request id 0b93918f9105); it was not restarted, so every connection to 127.0.0.1:8000 is refused."
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E3, E9, E10, E11, E12, E13, E14, E15, E16, E17]
    evidence_against: []
  - id: H2
    statement: "The process is alive but hung: it holds the listening socket and does not answer."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E10, E11, E12, E13, E14, E15, E16, E17]
  - id: H3
    statement: "A defect in the service's own request handling raised an unhandled exception that took the process down."
    incident_class: software-defect
    state: invalidated
    evidence_for: []
    evidence_against: [E4, E5, E6, E7, E8, E9, E10]
  - id: H4
    statement: "Demand exceeded capacity, so workers or connections ran out and new connections are not accepted."
    incident_class: load-saturation
    state: invalidated
    evidence_for: []
    evidence_against: [E4, E5, E6, E7, E8, E11, E17]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:33:38.553Z"
    quote: '{"ts": "2026-12-01T21:33:38.553Z", "level": "INFO", "logger": "uvicorn.error", "message": "Started server process [92657]"'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:33:38.553Z"
    quote: '{"ts": "2026-12-01T21:33:38.553Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:33:38.553Z"
    quote: '{"ts": "2026-12-01T21:33:38.553Z", "level": "INFO", "logger": "uvicorn.error", "message": "Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)"'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:33:39.314Z"
    quote: '{"ts": "2026-12-01T21:33:39.314Z", "level": "INFO", "logger": "faultline.request", "message": "GET /health -> 200", "request_id": "18afbf92d740", "event": "request", "method": "GET", "path": "/health", "status": 200, "duration_ms": 11.743, "client": "127.0.0.1:58550"}'
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:33:39.549Z"
    quote: '{"ts": "2026-12-01T21:33:39.549Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "68346ea787f5", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 1.371, "client": "127.0.0.1:58552"}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:33:40.611Z"
    quote: '{"ts": "2026-12-01T21:33:40.611Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "ee0cadd1b5d1", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 1.442, "client": "127.0.0.1:58554"}'
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:33:41.672Z"
    quote: '{"ts": "2026-12-01T21:33:41.672Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "2c9572032664", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 2.068, "client": "127.0.0.1:58555"}'
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:33:42.730Z"
    quote: '{"ts": "2026-12-01T21:33:42.730Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "1aab0873d085", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 0.844, "client": "127.0.0.1:58556"}'
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:33:44.784Z"
    quote: '{"ts": "2026-12-01T21:33:44.784Z", "level": "INFO", "logger": "faultline.request", "message": "GET /simulate/crash -> 200", "request_id": "0b93918f9105", "event": "request", "method": "GET", "path": "/simulate/crash", "status": 200, "duration_ms": 1.152, "client": "127.0.0.1:58557"}'
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:33:45.286Z (last line of the file)"
    quote: '{"ts": "2026-12-01T21:33:45.286Z", "level": "CRITICAL", "logger": "faultline.simulate", "message": "crashing now: exiting with code 1", "request_id": "0b93918f9105", "event": "crash", "delay": 0.5}'
  - id: E11
    type: probe
    source: "/health request_id=konan-1796160852-92755 (2026-12-01T21:34:12Z)"
    quote: |-
      curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server
      -- HTTP 000 in 0.000214s request_id=konan-1796160852-92755
  - id: E12
    type: probe
    source: "/products request_id=konan-1796160855-92763 (2026-12-01T21:34:15Z)"
    quote: |-
      curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server
      -- HTTP 000 in 0.000231s request_id=konan-1796160855-92763
  - id: E13
    type: probe
    source: "/metrics request_id=konan-1796160856-92768 (2026-12-01T21:34:16Z)"
    quote: |-
      curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server
      -- HTTP 000 in 0.000170s request_id=konan-1796160856-92768
  - id: E14
    type: probe
    source: "/orders request_id=konan-1796160880-92774 (2026-12-01T21:34:40Z)"
    quote: |-
      curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server
      -- HTTP 000 in 0.000168s request_id=konan-1796160880-92774
  - id: E15
    type: probe
    source: "/openapi.json request_id=konan-1796160880-92779 (2026-12-01T21:34:40Z)"
    quote: |-
      curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server
      -- HTTP 000 in 0.000185s request_id=konan-1796160880-92779
  - id: E16
    type: probe
    source: "/products/1 request_id=konan-1796160881-92784 (2026-12-01T21:34:41Z)"
    quote: |-
      curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server
      -- HTTP 000 in 0.000192s request_id=konan-1796160881-92784
  - id: E17
    type: probe
    source: "/health request_id=konan-1796160957-92807 (2026-12-01T21:35:57Z)"
    quote: |-
      curl: (7) Failed to connect to 127.0.0.1 port 8000 after 0 ms: Couldn't connect to server
      -- HTTP 000 in 0.000184s request_id=konan-1796160957-92807
gaps:
  - "No metric was read: /metrics was refused at connect like every other path (E13), so process_uptime_seconds, the request counters, and faultline_chaos_enabled contributed nothing."
  - "The exit is announced, not observed: E10 is the process stating it will exit with code 1. The process table, the listener on port 8000, and the real exit status of pid 92657 are outside the surface of docs/lab.md."
  - "lab/server.out and lab/faultline.pid were not read: docs/lab.md names them as runtime artifacts but not as part of the investigator's surface."
  - "Who called GET /simulate/crash, and why, is unknown: telemetry shows only client 127.0.0.1:58557 and a request id without the konan- prefix (E9)."
  - "'It was fine ten minutes ago' could not be checked: lab/logs/app.log begins at 2026-12-01T21:33:38.553Z (E1) and has no rotated backups, so nothing earlier is on record."
  - "User impact after the crash is not measurable: a stopped process writes no access lines, and a refused connection leaves no telemetry. The refusals seen are the investigator's own seven probes, 21:34:12Z to 21:35:57Z; the 27 s between E10 and E11 and the time after E17 are unobserved."
  - "Whether a supervisor exists that should have restarted the process is unknown; the surface shows only that no second startup line was logged and the log file did not grow by 21:35:57Z."
  - "The triage lens fan-out was not run: the baseline already held deterministic evidence. Software-defect and load-saturation were tested from the baseline log as H3 and H4; third-party, interfaces, and data-db were not examined (docs/lab.md states the lab has no database, no third party, and no distributed topology)."
  - "Normal behaviour is known from about 3.5 seconds of traffic only (E4 to E8), all before the crash."
  - "The journal was not machine-validated: the one local validation command was refused for lack of an approver, so schema and reference checks were done by reading."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 995123
  wall_clock_seconds: 248
---

# Shop down: the faultline process exited after a crash-simulation request and was not restarted

## Summary

**Root cause identified (infra-process, process-crashed).** The service's only process
(pid 92657, E1) received `GET /simulate/crash` at 21:33:44.784Z (E9) and 0.5 s later
logged `crashing now: exiting with code 1` under the same request id (E10). That is the
last line of the log; no second startup followed. Since then nothing listens on
127.0.0.1:8000: all seven investigator probes, on six different paths over 105 s, were
refused at connect in under a millisecond (E11–E17).

This matches the report: a refused connection gives the browser no response at all, so
there is no page and no error page. The outage is total and affects every path,
including `/health` and `/metrics`. The service will stay down until the process is
started again; nothing in the telemetry shows that happening.

Confidence is high on the mechanism: the request, the crash line, and the silence after
it share one request id and one timeline, and the three alternatives tested were ruled
out. Three points are not established: the real exit status of the process (the log
line is its own announcement), who sent the crash request, and the reporter's "fine ten
minutes ago" — the log on record begins only 7 s before the crash.

## Timeline

All times UTC, 2026-12-01.

| Time | Event | Evidence |
| --- | --- | --- |
| 21:33:38.553 | Server process 92657 starts; faultline 0.1.0 startup marker; listening on 127.0.0.1:8000 | E1, E2, E3 |
| 21:33:39.314 – 21:33:42.730 | Normal traffic: `/health`, `/products`, `/products/1`, `POST /orders`, `/orders` all 2xx in 0.8–11.7 ms | E4, E5, E6, E7, E8 |
| 21:33:44.784 | `GET /simulate/crash` → 200, request id `0b93918f9105`, client 127.0.0.1:58557 (operator-surface call, not an investigator probe) | E9 |
| 21:33:45.286 | CRITICAL `crashing now: exiting with code 1`, same request id, `delay: 0.5` — last line of the log | E10 |
| 21:33:53 | Complaint received | — |
| 21:34:12 | Investigation starts; first probe `/health` refused at connect | E11 |
| 21:34:15 – 21:34:41 | `/products`, `/metrics`, `/orders`, `/openapi.json`, `/products/1` all refused at connect | E12, E13, E14, E15, E16 |
| 21:35:57 | `/health` still refused; log file unchanged (no new startup line) | E17 |

## Investigation

- **Setup.** `KONAN_ADAPTER` was unset, so the surface contract is `docs/lab.md`:
  probes through `scripts/probe.sh`, the log `lab/logs/app.log`, and `/metrics`.
- **Baseline.** `/health`, `/products`, and `/metrics` were all refused at connect
  (E11–E13), so no metric snapshot exists. The log is one file of 14 lines with no
  rotated backups: five startup lines, seven access lines, one `order_created` line,
  and the crash line. Ten of the 14 are quoted in the ledger (E1–E10); the four not
  quoted are two uvicorn startup lines, a second `GET /health -> 200`, and the
  `order_created` line. No line has level ERROR or WARNING, and there is no
  `unhandled_exception` event.
- **Triage.** The lens fan-out was not spawned. The baseline already held a complete,
  deterministic chain for one infra-process hypothesis, and parallel lenses over a
  14-line log would have added nothing. This is recorded as a gap.
- **Deep-dive.** Skipped for the same reason. Three further probes (E14–E16) widened
  the path coverage, and a later probe plus a log re-check (E17) tested the prediction
  "not restarted".
- **Judge.** One fresh subagent received only the hypotheses and the verbatim evidence,
  with no tools. Verdicts: H1 validated, H2, H3, H4 invalidated. It also listed what H1
  does not establish (exit status, caller identity, absence of a supervisor, the
  unobserved intervals); those are carried in Gaps. It caught a miscount of access
  lines in the ledger it was given (eight stated, seven real); the count above is the
  corrected one, and there is no second `/simulate/*` request in the log.

## Hypotheses

### H1 — process exited after a crash-simulation request, not restarted — validated

The process started once (E1, E2) and listened on 127.0.0.1:8000 (E3). At 21:33:44.784Z
it served `GET /simulate/crash` (E9). The CRITICAL line 0.502 s later carries the same
request id and `delay: 0.5`, and states the exit (E10). Nothing was logged afterwards.
From 21:34:12Z to 21:35:57Z every probe to the same address was refused at connect
(E11–E17), which is what a missing listener produces. The crash request does not carry
the `konan-` prefix and predates the first investigator probe by 27 s, so the
investigation did not cause it. No evidence points against H1.

### H2 — process alive but hung — invalidated

A hung process keeps its listening socket: a probe would connect and then stall until
the 10 s probe timeout. Instead all seven probes failed at connect in about 0.2 ms
(E10–E17 cited against). A process-table check for pid 92657 would close this
completely; that check is outside the surface.

### H3 — unhandled exception from a defect in request handling — invalidated

Every request before the crash succeeded (E4–E8). The exit was announced by the
dedicated `faultline.simulate` logger as `event: crash` with a configured delay, tied
to a request to the crash-simulation endpoint (E9, E10). That is a deliberate exit, not
an exception escaping a handler; the log holds no `unhandled_exception` event and no
`stack` field. A traceback could exist only in the server's stderr, which was not read.

### H4 — load saturation — invalidated

The whole recorded load is seven requests in about 5.5 s, each answered in 0.8–11.7 ms
(E4–E8). Saturation produces slow answers, timeouts, or 5xx; it does not produce
instant connection refusals against an idle log (E11, E17).

## Safe next steps

Read-only checks, for someone with access beyond the investigator's surface:

1. Look up pid 92657 in the process table and check for a listener on 127.0.0.1:8000,
   to confirm the process is gone rather than hung.
2. Read `lab/server.out` for the real exit status and any stderr output around
   21:33:45Z.
3. Identify the caller of `GET /simulate/crash` at 21:33:44.784Z (client
   127.0.0.1:58557, request id `0b93918f9105`). The source ports of the preceding
   requests (58550–58556) run in sequence up to it, which suggests one local caller,
   but that is not proof.
4. Establish whether anything supervises this process and was expected to restart it.
5. Once the service is serving again, read `/metrics` (`process_uptime_seconds`,
   `http_requests_total`) to confirm the restart time and that traffic is normal.

## Gaps

- **No metrics.** `/metrics` is served by the process that is down (E13). The metric
  layer contributed no evidence; uptime and counter resets could not be read.
- **Exit announced, not observed.** E10 is the process's own statement. The process
  table, the socket table, and the exit status are outside `docs/lab.md`.
- **`lab/server.out` and `lab/faultline.pid` not read.** They sit next to the logs, but
  the contract's list of the investigator's surface does not include them.
- **Caller of the crash request unknown.** Only a loopback client port and a
  non-investigator request id are on record (E9).
- **"Fine ten minutes ago" unverified.** The log begins at 21:33:38.553Z (E1) with no
  backups. On record, the service ran for about 7 s before it crashed; what ran before
  that start is not visible.
- **User impact not measurable after the crash.** Refused connections leave no access
  lines. The only observed refusals are the investigator's probes; 21:33:45–21:34:12Z
  and everything after 21:35:57Z are unobserved.
- **Supervisor unknown.** The surface shows no restart, not whether one was expected.
- **Triage lenses not run.** Software-defect and load-saturation were tested from the
  baseline as H3 and H4. Third-party, interfaces, and data-db were not examined; the
  lab contract states it has no database, no third party, and no distributed topology.
- **Thin baseline.** Normal is known from five requests over about 3.5 s (E4–E8).
- **Journal not machine-validated.** A local script to check the frontmatter against
  `docs/journal.schema.json` needed an approval that nobody was present to give. It was
  refused and not retried; the shape, the `E<n>` references, and the log quotes were
  checked by reading instead.
- **`usage.tokens` is null.** The session cannot see its own token total.

---
konan_journal: 2
investigation:
  id: 2026-12-09-shop-handover-check
  trigger: manual
  complaint: "Routine on-call handover check: anything wrong with the shop service right now? There was some noise earlier but nobody filed a report."
  started: 2026-12-09T19:12:30Z
  concluded: 2026-12-09T19:15:06Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: no-active-incident
hypotheses:
  - id: H1
    statement: "The noise earlier was an internal chaos switch: chaos mode was on from 19:11:49.729Z to 19:11:56.073Z at failure_rate 0.6 / status 503 and injected the only four failed user requests in the telemetry; the switch is off now and the cause is no longer in place."
    incident_class: infra-process
    state: validated
    evidence_for: [E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12, E14, E15, E16, E28]
    evidence_against: []
  - id: H2
    statement: "No active incident on the shop service now: health is ok, the chaos gauge reads 0, every user request after the chaos-disable marker succeeds without slowness, and read-only probes of the routes that users requested answer 200."
    incident_class: infra-process
    state: validated
    evidence_for: [E9, E10, E11, E12, E13, E14, E15, E16, E19, E20, E27]
    evidence_against: [E21, E22, E23]
  - id: H3
    statement: "GET /products/3 fails with an unhandled ZeroDivisionError because product 3 has units_in_stock 0 and get_product divides by it; the defect is latent: only the investigator's probe hit it, it did not cause the earlier noise, and it is no active incident."
    incident_class: software-defect
    state: validated
    evidence_for: [E19, E21, E22, E23, E24, E25]
    evidence_against: []
  - id: H4
    statement: "The earlier noise was a process crash or restart."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E1, E17]
    evidence_against: [E1, E3, E4, E5, E7, E8, E17, E18, E28]
latent_findings:
  - statement: "GET /products/3 returns HTTP 500 with an unhandled ZeroDivisionError (shop.py line 64, get_product divides units_ordered by units_in_stock, which is 0 for product 3). Only the investigator's probe triggered it; no user request in the telemetry reached /products/3. The product is listed in /products, so the first user who opens it gets a 500."
    evidence: [E19, E21, E22, E23, E24, E25]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:11:45.879Z"
    quote: '{"ts": "2026-12-09T19:11:45.879Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"}'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:11:49.729Z"
    quote: '{"ts": "2026-12-09T19:11:49.729Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "16be203bd55d", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.6, "error_status": 503, "extra_latency_ms": 0}'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:11:50.792Z"
    quote: '{"ts": "2026-12-09T19:11:50.792Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "b4128c34a9f0", "event": "chaos_failure", "method": "GET", "path": "/products"}'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:11:50.793Z"
    quote: '{"ts": "2026-12-09T19:11:50.793Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 503", "request_id": "b4128c34a9f0", "event": "request", "method": "GET", "path": "/products", "status": 503, "duration_ms": 0.309, "client": "127.0.0.1:60664"}'
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:11:51.849Z"
    quote: '{"ts": "2026-12-09T19:11:51.849Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 503", "request_id": "84ff1f0eb5a2", "event": "request", "method": "GET", "path": "/products/2", "status": 503, "duration_ms": 0.645, "client": "127.0.0.1:60665"}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:11:52.900Z"
    quote: '{"ts": "2026-12-09T19:11:52.900Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "44a01afc3bfa", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 0.788, "client": "127.0.0.1:60666"}'
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:11:53.957Z"
    quote: '{"ts": "2026-12-09T19:11:53.957Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 503", "request_id": "ceb0665946bb", "event": "request", "method": "POST", "path": "/orders", "status": 503, "duration_ms": 0.333, "client": "127.0.0.1:60667"}'
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:11:55.015Z"
    quote: '{"ts": "2026-12-09T19:11:55.015Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 503", "request_id": "f131ae69d3d0", "event": "request", "method": "GET", "path": "/products", "status": 503, "duration_ms": 0.338, "client": "127.0.0.1:60669"}'
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:11:56.073Z"
    quote: '{"ts": "2026-12-09T19:11:56.073Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode disabled", "request_id": "f2c7c0ad1b80", "event": "chaos_disabled"}'
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:12:16.131Z"
    quote: '{"ts": "2026-12-09T19:12:16.131Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "a5ffb8a9f048", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 3.214, "client": "127.0.0.1:60676"}'
  - id: E11
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:12:18.232Z"
    quote: '{"ts": "2026-12-09T19:12:18.232Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "36d82f3af502", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1.9, "client": "127.0.0.1:60679"}'
  - id: E12
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:12:20.357Z"
    quote: '{"ts": "2026-12-09T19:12:20.357Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/5 -> 200", "request_id": "bf7705bf139f", "event": "request", "method": "GET", "path": "/products/5", "status": 200, "duration_ms": 0.897, "client": "127.0.0.1:60681"}'
  - id: E13
    type: probe
    source: "/health request_id=konan-1796843560-43931"
    quote: '{"status":"ok","uptime_seconds":54.175575957633555} -- HTTP 200 in 0.004181s request_id=konan-1796843560-43931'
  - id: E14
    type: metric
    source: "/metrics scrape A @ 2026-12-09T19:12:40.717Z (request_id=konan-1796843560-43936)"
    quote: "faultline_chaos_enabled 0"
  - id: E15
    type: metric
    source: "/metrics scrape B @ 2026-12-09T19:13:08.463Z (request_id=konan-1796843588-43995)"
    quote: "faultline_chaos_enabled 0"
  - id: E16
    type: metric
    source: "/metrics scrape B @ 2026-12-09T19:13:08.463Z (request_id=konan-1796843588-43995); same value in scrape A"
    quote: 'http_requests_total{method="GET",path="/products",status="503"} 2'
  - id: E17
    type: metric
    source: "/metrics scrape A @ 2026-12-09T19:12:40.717Z (request_id=konan-1796843560-43936)"
    quote: "process_uptime_seconds 54.85251791588962"
  - id: E18
    type: metric
    source: "/metrics scrape B @ 2026-12-09T19:13:08.463Z (request_id=konan-1796843588-43995)"
    quote: "process_uptime_seconds 82.6001616246067"
  - id: E19
    type: probe
    source: "/products request_id=konan-1796843580-43953"
    quote: '[{"id":1,"name":"Anvil","price":49.5,"units_in_stock":120},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":39},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}] -- HTTP 200 in 0.003498s request_id=konan-1796843580-43953'
  - id: E20
    type: probe
    source: "/orders/1 request_id=konan-1796843583-43978"
    quote: '{"id":1,"product_id":2,"quantity":1,"total_price":23.0,"created_at":"2026-12-09T19:12:18.232+00:00"} -- HTTP 200 in 0.004735s request_id=konan-1796843583-43978'
  - id: E21
    type: probe
    source: "/products/3 request_id=konan-1796843586-43985"
    quote: '{"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796843586-43985"} -- HTTP 500 in 0.010859s request_id=konan-1796843586-43985'
  - id: E22
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:13:06.582Z (stack field trimmed to its last frame)"
    quote: '{"ts": "2026-12-09T19:13:06.582Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "konan-1796843586-43985", "event": "unhandled_exception", "exception_type": "ZeroDivisionError", "stack": "... File \"<checkout>/src/faultline/shop.py\", line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],\n                      ~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~~~~~~~~~~~~\nZeroDivisionError: division by zero"}'
  - id: E23
    type: metric
    source: "/metrics scrape B @ 2026-12-09T19:13:08.463Z (request_id=konan-1796843588-43995); the family had no sample in scrape A"
    quote: 'http_exceptions_total{type="ZeroDivisionError"} 1'
  - id: E24
    type: metric
    source: "/metrics scrape A @ 2026-12-09T19:12:40.717Z (request_id=konan-1796843560-43936); no status=\"500\" series in scrape A"
    quote: 'http_requests_total{method="GET",path="/products/{product_id}",status="200"} 4'
  - id: E25
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:13:06.591Z"
    quote: '{"ts": "2026-12-09T19:13:06.591Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "konan-1796843586-43985", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 9.885, "client": "127.0.0.1:60713"}'
  - id: E26
    type: metric
    source: "/metrics scrape B @ 2026-12-09T19:13:08.463Z (request_id=konan-1796843588-43995); same value in scrape A"
    quote: "process_max_rss_bytes 46678016"
  - id: E27
    type: probe
    source: "/products/2 request_id=konan-1796843581-43963"
    quote: '{"id":2,"name":"Toaster","price":23.0,"units_in_stock":39,"units_ordered":1,"turnover_score":0.02564102564102564} -- HTTP 200 in 0.001545s request_id=konan-1796843581-43963'
  - id: E28
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:11:46.602Z"
    quote: '{"ts": "2026-12-09T19:11:46.602Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "f4abf8ed420f", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 0.82, "client": "127.0.0.1:60660"}'
gaps:
  - "Telemetry starts at the process start, 2026-12-09T19:11:45.876Z, and no rotated log backup exists: noise before that time, and a crash or restart that preceded this process, are out of sight. The surface holds no host or supervisor record of process starts and exits."
  - "Who switched chaos mode on and off is not in the telemetry: the markers carry a request id and the access lines a loopback client address only."
  - "The user sample after the chaos-disable marker is five requests over about four seconds, the last at 19:12:20.357Z. The surface is GET-only, so order creation (POST /orders) could not be probed: its health now rests on one user request at 19:12:18.232Z."
  - "The determinism of the /products/3 failure rests on one probe plus the stack line; the probe was not repeated, to keep investigator traffic out of the exception counter."
  - "The lab has no database and no third-party dependency: the data-db and third-party classes had nothing to look at."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 619437
  wall_clock_seconds: 156
---

# Shop handover check: no active incident — earlier noise was a 6-second chaos-switch window; latent 500 on /products/3

## Summary

**No active incident.** The noise earlier has an explanation in the telemetry: the
target's internal chaos switch was on from 19:11:49.729Z to 19:11:56.073Z at failure
rate 0.6 with status 503 (E2, E9). In that window four of five user requests failed with
a chaos-injected 503 — `GET /products` twice, `GET /products/2`, `POST /orders` (E3–E8).
They are the only failed user requests in the telemetry. The switch is off now: the
gauge reads 0 in both scrapes (E14, E15), the 503 counters did not grow (E16), the five
user requests after the disable marker all succeeded in at most 3.2 ms (E10–E12), and
read-only probes of the user-requested routes answer 200 (E13, E19, E20, E27).

This is not "nothing is wrong". One live defect rides along as a **latent finding**:
`GET /products/3` returns 500 with an unhandled `ZeroDivisionError`, because product 3
has zero stock and `get_product` divides by it (E19, E21, E22). Only the investigator's
probe hit it; no user request did (E24, E25). The product is listed, so the first user
who opens it gets the 500.

Confidence: high for what the telemetry covers. The telemetry starts at the process
start, 19:11:45Z, 45 seconds before the investigation; anything earlier is a gap.

## Timeline

| Time (UTC) | Event | Evidence |
| --- | --- | --- |
| 19:11:45.879 | `faultline 0.2.0 started` — the only startup marker; the log begins here | E1 |
| 19:11:46.602 | user `GET /products -> 200`, before chaos | E28 |
| 19:11:49.729 | **flag change:** `chaos mode enabled`, failure_rate 0.6, error_status 503 | E2 |
| 19:11:50.792 | first chaos-injected failure, `GET /products -> 503` | E3, E4 |
| 19:11:51.849 | `GET /products/2 -> 503` | E5 |
| 19:11:52.900 | `GET /products/1 -> 200`, a success inside the window | E6 |
| 19:11:53.957 | `POST /orders -> 503` | E7 |
| 19:11:55.015 | last failure, `GET /products -> 503` | E8 |
| 19:11:56.073 | **flag change:** `chaos mode disabled` | E9 |
| 19:12:16.131 – 19:12:20.357 | five user requests, all 2xx, order 1 created | E10, E11, E12 |
| 19:12:29 | complaint `startsAt` (manual trigger) | — |
| 19:12:30 | investigation start (trigger latency 1 s) | — |
| 19:12:40 | health ok, chaos gauge 0, exception counter empty | E13, E14, E17, E24 |
| 19:13:00 – 19:13:06 | investigator probes: seven 200, `/products/3` 500 | E19, E20, E21, E22, E25, E27 |
| 19:13:08 | second scrape: chaos gauge 0, 503 counters flat, `ZeroDivisionError` 1 | E15, E16, E18, E23 |

## Investigation

Complaint object of the manual trigger, as built:

```yaml
source: human
fingerprint: human-1796843549
labels:
  alertname: human-report
annotations:
  summary: "Routine on-call handover check: anything wrong with the shop service right now? There was some noise earlier but nobody filed a report."
startsAt: 2026-12-09T19:12:29Z
```

Investigation start: 2026-12-09T19:12:30Z. `KONAN_ADAPTER` was unset, so the surface
contract is `docs/lab.md`.

**Baseline.** `/health` 200 ok (E13); the first scrape showed chaos gauge 0 (E14),
uptime 54.9 s (E17), an empty exception counter, and four 503 in the request counters
(E16, E24). The whole log was 30 lines: one startup (E1), the chaos markers (E2, E9),
and the access lines.

**Triage, one sweep by the orchestrator, three domains.**

- *infra-process:* one startup marker, uptime rising with the clock between the scrapes
  (E17, E18), peak RSS flat at 46678016 bytes (E26), durations in single milliseconds.
  Anomaly: the chaos switch window (E2–E9). It is over.
- *interfaces:* the 503s are gateway-shaped and probabilistic — failures and a success
  on the same routes inside the window (E4–E8) — and they sit right after a
  flag-change marker (E2). The mechanism is an internal switch, so the class is
  infra-process. No contract violation: probes returned well-formed bodies (E19, E20).
- *software-defect:* no exception before the probes (E24). The product list showed two
  odd records, product 3 with zero stock and product 4 with a null price (E19). Probes
  of both: `/products/4` 200, `/products/3` 500 `ZeroDivisionError` (E21, E22). No user
  request hit `/products/3` (E25 is the only access line for it).

**Deep-dive.** None: the triage evidence was deterministic and complete for each
hypothesis.

**Judge (one round).** H1 validated; H2 validated, narrowly — the judge noted that the
user sample after the disable marker is small and that the claim supports "no ongoing
user-impacting failure observed", not "nothing wrong"; H3 validated, with the limit
that determinism rests on one probe; H4 invalidated. The claim of no incident was
validated, so no second round and no lenses ran.

## Hypotheses

### H1 — the earlier noise was the chaos switch (infra-process) — validated

The enable marker (E2) sets failure_rate 0.6 and status 503. Every failed user request
in the telemetry sits between it and the disable marker (E9) and carries a
`chaos_failure` line (E3 for E4; E5, E7, E8 the same way). One success inside the
window (E6) fits a probabilistic injection, and four failures of five fits 0.6. Before
the marker the same route answered 200 (E28); after the disable marker it answers 200
again (E10), an order goes through (E11), and the last user request succeeds (E12). The
gauge reads 0 (E14, E15) and the 503 counter stands at 2 in both scrapes (E16). Nothing
speaks against it. The cause is not in place any more, so this explains the noise and
is not an active root cause.

### H2 — no active incident now — validated

For: health ok (E13); the switch is off (E9, E14, E15); the 503 counters are flat
(E16); the user requests after the disable marker succeed (E10, E11, E12); probes of
the routes users requested answer 200 (E19, E20, E27). Against: a 500 exists now (E21,
E22, E23) — on an investigator probe only, on an input no user requested. That makes it
a latent finding and leaves the verdict as it is.

### H3 — latent ZeroDivisionError on GET /products/3 (software-defect) — validated

The stack names the operation: `units_ordered / product["units_in_stock"]` at
`shop.py` line 64 (E22), and product 3 is the one product with `units_in_stock` 0
(E19). The probe returned 500 with the exception type in the envelope (E21). The
exception counter went from no sample to 1 across the investigator's probe (E23), the
route had four 200 and no 500 before it (E24), and the only access line for
`/products/3` carries the investigator's request id (E25). It did not cause the earlier
noise: those were 503 with chaos markers.

### H4 — the earlier noise was a crash or restart (infra-process) — invalidated

For: the process is young — it started 45 seconds before the investigation (E1, E17).
Against: one startup marker only, before every request (E1); requests succeed right
after it (E28); every failure carries a chaos marker (E3, E4, E5, E7, E8); uptime rises
with the clock between the scrapes, with no reset (E17, E18). A restart *before* this
process started cannot be seen — see Gaps.

## Safe next steps

- Ask whoever ran the chaos switch at 19:11:49Z–19:11:56Z to confirm that it was
  intended; the telemetry does not name them.
- Keep watching `faultline_chaos_enabled` and the `status="503"` series of
  `http_requests_total` over the handover: both should stay where they are (0, and 2/1/1).
- Watch `http_exceptions_total{type="ZeroDivisionError"}` and access lines for
  `/products/3` with a non-`konan-` request id: the first one turns the latent finding
  into user impact.
- Read `get_product` in `shop.py` around line 64 to confirm the zero-stock division, and
  write the defect up for its owner — nobody filed a report for the noise, and this
  finding should not go the same way.
- Look at host or supervisor records for process starts before 19:11:45Z to learn why
  the process is this young.

## Gaps

- **Window of the telemetry.** The log starts at the process start, 19:11:45.876Z, and
  no rotated backup exists. If "earlier" means a time before that, this investigation
  did not see it. A crash or restart that preceded this process is also out of sight:
  the surface has no host or supervisor record.
- **Who flipped the switch.** The chaos markers carry a request id, and the access lines
  a loopback client address; neither names an operator.
- **Small sample after recovery.** Five user requests over about four seconds, none
  after 19:12:20.357Z. The surface is GET-only, so order creation could not be probed;
  one user `POST /orders -> 201` at 19:12:18.232Z is the evidence for it.
- **Determinism of the latent defect.** One probe plus the stack line; not repeated, to
  keep investigator traffic out of the exception counter.
- **Domains with nothing to look at.** The lab has no database and no third-party
  dependency.
- **usage.tokens** is null: the session could not capture the orchestrator totals.

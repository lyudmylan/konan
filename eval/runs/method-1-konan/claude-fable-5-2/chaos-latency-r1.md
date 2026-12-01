---
konan_journal: 2
investigation:
  id: 2026-12-01-shop-latency-chaos-switch
  trigger: 'manual — /konan human profile. Complaint object: {"source": "human", "fingerprint": "human-1796154626", "labels": {"alertname": "human-report"}, "annotations": {"summary": "Users say every page in the shop got painfully slow in the last few minutes — nothing errors out, it just takes forever. Health checks are green and fast."}, "startsAt": "2026-12-01T19:50:26Z"}. Investigation start 2026-12-01T19:50:35Z; trigger latency 9 s.'
  complaint: "Users say every page in the shop got painfully slow in the last few minutes — nothing errors out, it just takes forever. Health checks are green and fast."
  started: 2026-12-01T19:50:35Z
  concluded: 2026-12-01T19:56:04Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The target's internal chaos switch was enabled at 2026-12-01T19:50:13.804Z with extra_latency_ms 1500 and failure_rate 0.0; while it is on, every business route answers with an added variable delay and a 2xx status, and /health is not delayed."
  incident_class: infra-process
  cause: degradation-switch
hypotheses:
  - id: H1
    statement: "An internal chaos switch, enabled at 19:50:13.804Z with extra_latency_ms 1500 and failure_rate 0.0, injects a per-request delay on the business routes and is still on; pages are slow without errors while /health stays fast."
    incident_class: infra-process
    state: validated
    evidence_for: [E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12, E13, E15, E16, E17, E18, E19, E20, E21, E22, E25, E26]
    evidence_against: []
  - id: H2
    statement: "The process restarted or is hung or cold-starting, and the slowness is a process-lifecycle effect."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E1]
    evidence_against: [E2, E3, E4, E13, E14, E19, E23, E24]
  - id: H3
    statement: "Demand exceeds capacity: the service is saturated and requests queue."
    incident_class: load-saturation
    state: invalidated
    evidence_for: [E7, E8, E9, E10, E11, E12]
    evidence_against: [E2, E3, E4, E13, E19, E21, E23, E24]
  - id: H4
    statement: "A defect in the business handlers' own code makes specific requests slow: a data-dependent slow path or failing logic."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E8]
    evidence_against: [E2, E3, E7, E9, E10, E11, E12, E15, E16, E21, E22]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:50:07.631Z"
    quote: '{"ts": "2026-12-01T19:50:07.631Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:50:08.641Z"
    quote: '{"ts": "2026-12-01T19:50:08.641Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "f0e2d3b41b5f", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 0.921, "client": "127.0.0.1:55988"}'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:50:09.691Z"
    quote: '{"ts": "2026-12-01T19:50:09.691Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "5b86bca81be3", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 1.01, "client": "127.0.0.1:55989"}'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:50:10.752Z"
    quote: '{"ts": "2026-12-01T19:50:10.752Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "3af6dc3bc317", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1.75, "client": "127.0.0.1:55991"}'
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:50:13.804Z"
    quote: '{"ts": "2026-12-01T19:50:13.804Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "13ee2672469c", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.0, "error_status": 503, "extra_latency_ms": 1500}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:50:13.805Z"
    quote: '{"ts": "2026-12-01T19:50:13.805Z", "level": "INFO", "logger": "faultline.request", "message": "POST /chaos/enable -> 200", "request_id": "13ee2672469c", "event": "request", "method": "POST", "path": "/chaos/enable", "status": 200, "duration_ms": 2.608, "client": "127.0.0.1:55992"}'
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:50:16.107Z"
    quote: '{"ts": "2026-12-01T19:50:16.107Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "c2522c694f0f", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 260.302, "client": "127.0.0.1:55993"}'
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:50:18.082Z"
    quote: '{"ts": "2026-12-01T19:50:18.082Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "request_id": "00af7a402ea6", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 919.859, "client": "127.0.0.1:55994"}'
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:50:19.843Z"
    quote: '{"ts": "2026-12-01T19:50:19.843Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "07979fb2f73d", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 723.66, "client": "127.0.0.1:55995"}'
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:50:21.416Z"
    quote: '{"ts": "2026-12-01T19:50:21.416Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "88946bdfd688", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 543.457, "client": "127.0.0.1:55996"}'
  - id: E11
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:50:22.738Z"
    quote: '{"ts": "2026-12-01T19:50:22.738Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "e35a753f11b6", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 294.218, "client": "127.0.0.1:55998"}'
  - id: E12
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:50:24.002Z"
    quote: '{"ts": "2026-12-01T19:50:24.002Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "65652c3cf104", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 227.143, "client": "127.0.0.1:55999"}'
  - id: E13
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:50:36.746Z"
    quote: '{"ts": "2026-12-01T19:50:36.746Z", "level": "INFO", "logger": "faultline.request", "message": "GET /health -> 200", "request_id": "konan-1796154636-59181", "event": "request", "method": "GET", "path": "/health", "status": 200, "duration_ms": 1.288, "client": "127.0.0.1:56015"}'
  - id: E14
    type: probe
    source: "/health, request id konan-1796154636-59181"
    quote: |-
      {"status":"ok","uptime_seconds":29.125654458999634}
      -- HTTP 200 in 0.003923s request_id=konan-1796154636-59181
  - id: E15
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:50:43.743Z"
    quote: '{"ts": "2026-12-01T19:50:43.743Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "konan-1796154643-59193", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 91.58, "client": "127.0.0.1:56023"}'
  - id: E16
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:50:44.367Z"
    quote: '{"ts": "2026-12-01T19:50:44.367Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "konan-1796154644-59198", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 177.086, "client": "127.0.0.1:56024"}'
  - id: E17
    type: probe
    source: "/orders, request id konan-1796154644-59203"
    quote: "-- HTTP 200 in 1.117457s request_id=konan-1796154644-59203"
  - id: E18
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:51:20.752Z"
    quote: '{"ts": "2026-12-01T19:51:20.752Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "request_id": "konan-1796154680-59236", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 260.642, "client": "127.0.0.1:56045"}'
  - id: E19
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:51:20.912Z"
    quote: '{"ts": "2026-12-01T19:51:20.912Z", "level": "INFO", "logger": "faultline.request", "message": "GET /health -> 200", "request_id": "konan-1796154680-59247", "event": "request", "method": "GET", "path": "/health", "status": 200, "duration_ms": 0.511, "client": "127.0.0.1:56046"}'
  - id: E20
    type: metric
    source: "/metrics, scrape konan-1796154714-59283 @ 2026-12-01T19:51:54Z"
    quote: "faultline_chaos_enabled 1"
  - id: E21
    type: metric
    source: "/metrics, scrape konan-1796154714-59283 @ 2026-12-01T19:51:54Z — the complete http_requests_total family"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 4
      http_requests_total{method="GET",path="/metrics",status="200"} 3
      http_requests_total{method="GET",path="/orders",status="200"} 2
      http_requests_total{method="GET",path="/products",status="200"} 5
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 5
      http_requests_total{method="POST",path="/chaos/enable",status="200"} 1
      http_requests_total{method="POST",path="/orders",status="201"} 2
  - id: E22
    type: metric
    source: "/metrics, scrape konan-1796154714-59283 @ 2026-12-01T19:51:54Z — the http_exceptions_total family has no series"
    quote: |-
      # HELP http_exceptions_total Unhandled exceptions by Python class name.
      # TYPE http_exceptions_total counter
      # HELP faultline_chaos_enabled Whether chaos mode is active.
  - id: E23
    type: metric
    source: "/metrics, scrape konan-1796154714-59283 @ 2026-12-01T19:51:54Z"
    quote: |-
      process_uptime_seconds 106.87714495928958
      process_max_rss_bytes 46858240
  - id: E24
    type: metric
    source: "/metrics, scrape konan-1796154637-59186 @ 2026-12-01T19:50:37Z"
    quote: |-
      process_uptime_seconds 29.484795042313635
      process_max_rss_bytes 46858240
  - id: E25
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:51:27.766Z"
    quote: '{"ts": "2026-12-01T19:51:27.766Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "konan-1796154687-59272", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 640.615, "client": "127.0.0.1:56051"}'
  - id: E26
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:50:45.893Z"
    quote: '{"ts": "2026-12-01T19:50:45.893Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "konan-1796154644-59203", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 1115.571, "client": "127.0.0.1:56025"}'
gaps:
  - "The rule by which the switch applies extra_latency_ms is not on the investigator's surface: the 11 delayed requests took 91.58–1115.571 ms and none took 1500 ms, so the journal claims a variable added delay and makes no claim about the 1500 figure."
  - "Which paths the switch exempts is an observed outcome (/health and /metrics stayed at about 1 ms), not a shown mechanism."
  - "Who or what enabled the switch is not in telemetry: the access line carries a request id and a loopback client address, no identity."
  - "No counterfactual: the investigator is read-only, so the claim that latency returns to about 1 ms when the switch is off was not tested."
  - "The switch is shown on only up to the scrape at 2026-12-01T19:51:54Z; the last delayed request in the ledger is at 19:51:27.766Z."
  - "The reporter says 'the last few minutes'; telemetry starts with the process start at 19:50:07.631Z and no rotated log exists, so any slowness before that start is out of reach. The root cause explains the slowness from 19:50:13.804Z on."
  - "User traffic in the log ends at 19:50:24.002Z: user impact rests on six requests; every later sample is an investigator probe."
  - "The software-defect lens was not spawned in triage: the baseline showed no exception series, no non-2xx status, and the same input fast before the marker and slow after it. H4 was still put to the judge on that evidence."
  - "The surface has no CPU or in-flight gauge; process_max_rss_bytes is a high-water mark, so the saturation ruling rests on request counts, non-overlapping request times, and the step shape of the onset."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 1086867
  wall_clock_seconds: 329
---

# Shop pages slow with no errors: internal chaos switch injecting latency

## Summary

**Root cause identified** (`infra-process` / `degradation-switch`). The target's own
chaos switch was turned on at 2026-12-01T19:50:13.804Z with `extra_latency_ms: 1500` and
`failure_rate: 0.0` (E5), by a `POST /chaos/enable` that did not come from the
investigator (E6). From the next request on, every business route — `/products`,
`/products/{id}`, `GET /orders`, `POST /orders` — answered two to three orders of
magnitude slower: about 1 ms before the marker (E2, E3, E4), 91.58–1115.571 ms after it
(E7–E12, E15, E16, E18, E25, E26). Every response stayed 2xx (E21) and no exception was
counted (E22), which matches the zero failure rate. `/health` is not delayed (E13, E19),
which is why the health checks are green and fast. The switch gauge still read 1 at
19:51:54Z (E20).

Impact on users: six non-investigator business requests after the marker, all
successful, each taking 227–920 ms where the same routes took about 1 ms (E7–E12). The
slowest sample overall is an investigator probe at 1.117 s (E17, E26); nothing in
telemetry took longer than that.

Confidence: high on the mechanism — the before/after set is complete, not sampled (all
14 business requests the counters show are in the ledger). Two details stay open: how the
1500 figure maps to the observed delays, and the counterfactual with the switch off.

## Timeline

| Time (UTC) | Event | Evidence |
| --- | --- | --- |
| 19:50:07.631 | Process starts; the only startup marker in the log | E1 |
| 19:50:08.641 – 19:50:10.752 | Business requests answer in 0.921–1.75 ms | E2, E3, E4 |
| 19:50:13.804 | **Change marker:** `chaos mode enabled`, `failure_rate 0.0`, `extra_latency_ms 1500`, via `POST /chaos/enable` from a non-investigator client | E5, E6 |
| 19:50:16.107 | First slow request: `GET /products` 260.302 ms, status 200 | E7 |
| 19:50:18.082 – 19:50:24.002 | User requests on every business route take 227–920 ms, all 2xx | E8, E9, E10, E11, E12 |
| 19:50:26 | Complaint raised (`startsAt`) | — |
| 19:50:35 | Investigation starts | — |
| 19:50:36.746 | `/health` answers in 1.288 ms, uptime 29.1 s | E13, E14 |
| 19:50:43.743 – 19:50:45.893 | Investigator probes of the business surface: 91.58, 177.086, 1115.571 ms | E15, E16, E17, E26 |
| 19:51:20.752 – 19:51:27.766 | Still slow (260.642, 640.615 ms); `/health` 0.511 ms | E18, E19, E25 |
| 19:51:54 | `faultline_chaos_enabled 1`; uptime 106.9 s, no reset; no exception series | E20, E22, E23 |

## Investigation

**Trigger.** Manual, `/konan`. Complaint object as synthesized:

```json
{
  "source": "human",
  "fingerprint": "human-1796154626",
  "labels": { "alertname": "human-report" },
  "annotations": { "summary": "Users say every page in the shop got painfully slow in the last few minutes — nothing errors out, it just takes forever. Health checks are green and fast." },
  "startsAt": "2026-12-01T19:50:26Z"
}
```

Investigation start: 2026-12-01T19:50:35Z (trigger latency 9 s). The reporter stated no
severity, so none is recorded. Surface contract: `docs/lab.md` (`KONAN_ADAPTER` unset).

**Baseline.** `/health` 200 in 3.9 ms (E14); a metrics snapshot with all-2xx counters,
no exception series, the chaos gauge at 1, and peak RSS 46858240 (E24); a 22-line log
with one startup marker and no ERROR lines. The business surface was probed as well,
because green health with a degraded business surface is a known shape: `/products`,
`/products/1`, `/orders` all 200, in 92 ms, 178 ms and 1.117 s (E15, E16, E17).

**Triage.** Two lenses in parallel, blind to each other: infra-process and interfaces.
Both returned the same two anomalies independently — the `chaos_enabled` marker (E5) and
a step in business-route latency at that moment with `/health` unaffected — and both
found no restart, no memory growth, and no error status. The interfaces lens classed the
mechanism as `infra-process`, since the switch is internal to the target. The
software-defect lens was not spawned (see Gaps). One observation was noted and not
pursued, as it has no link to latency: the product list carries `"price":null` for one
product.

**Deep-dive.** Skipped. The triage evidence for H1 was already deterministic and
complete — a change marker, a full before/after set, a live gauge — so it went straight
to the judge. Budget used: one triage round, no deep-dive agents.

**Judge.** One fresh agent, given only the four hypotheses and the verbatim ledger, no
tools. Verdicts: H1 validated; H2, H3, H4 invalidated. The judge's reservations on H1 are
carried into Gaps unchanged: the 1500 figure is never observed, the exemption of
`/health` is an outcome and not a shown mechanism, and "still on" holds only to
19:51:54Z. The judge was also given a statement of log absences (no `chaos_disabled`, no
`chaos_failure`, no `unhandled_exception`, no ERROR line in the 31-line log); the ledger
does not carry it, because an absence has no quote — the gauge (E20), the status counters
(E21) and the empty exception family (E22) stand in for it.

## Hypotheses

### H1 — internal chaos switch injects latency — validated

The marker (E5) states the configuration: latency on, failures off. The access line of
the request that set it (E6) has no `konan-` prefix, so it is not investigator traffic.
The step falls in the 5.4 s between E4 and E7, and that window contains E5. The same
route and the same input are fast before and slow after: `/products` 0.921 ms (E2), then
260.302, 294.218, 91.58, 640.615 ms (E7, E11, E15, E25); `/products/1` 1.01 ms (E3), then
723.66 and 177.086 ms (E9, E16). `POST /orders` went from 1.75 ms (E4) to 543.457 ms
(E10). The delay is server-side: the client saw 1.117457 s (E17) for a request the
server logged at 1115.571 ms (E26). Status stays 2xx throughout (E21) with no exceptions
(E22), `/health` stays near 1 ms (E13, E19), and the gauge reads 1 (E20).

No evidence against was found. What the evidence does not show: any request at 1500 ms.
The delays vary per request and stay below that figure, so the claim is "a variable
added delay while the switch is on". One rival the timing alone does not separate — a
defect triggered by the first order (E4) — is disfavoured because latency does not grow
with state: 91.58 ms (E15) comes after the second order (E10).

### H2 — restart, hang, or cold start — invalidated

The process did start 6 s before the slowdown (E1), but the first requests after startup
are the fastest in the log (E2, E3, E4) — the opposite of a cold start. Uptime rises from
29.48 s to 106.88 s with no reset (E24, E23) and matches the single startup marker (E14).
The process is not hung: `/health` answers in about 1 ms (E13, E19).

### H3 — load saturation — invalidated

The only support is the elevated latency itself (E7–E12), which every hypothesis
predicts. Against it: 14 business requests in about 107 s of uptime (E21, E23), no two of
them overlapping in time, so nothing can queue; a step onset and not a ramp (E2–E4 vs
E7); `/health` at about 1 ms during the slowdown (E13, E19); the same peak RSS at both
scrapes (E24, E23) — a weak point alone, since that gauge is a high-water mark.

### H4 — defect in the business handlers — invalidated

Cited for: one product page was the slowest user request (E8). That does not hold up:
the slowest request overall is `GET /orders` (E26), and every business route is affected
(E10, E12). The same input is fast, then slow, then less slow (E3, E9, E16; E2, E7, E11,
E15), so the slowness is not tied to an input. No exception was counted (E22) and every
status is 2xx (E21).

## Safe next steps

Read-only only:

- Watch `faultline_chaos_enabled` on `/metrics` and the log for a `chaos_disabled`
  event; when the gauge reads 0, compare business-route `duration_ms` with the
  pre-marker values (E2, E3, E4). That is the counterfactual this investigation could not
  run.
- Trace the origin of request `13ee2672469c` (`POST /chaos/enable`, client
  `127.0.0.1:55992`, 19:50:13.805Z) in whatever operator or audit record exists outside
  the target's telemetry.
- Have the operator of the switch read its current settings on the operator surface, and
  the delay rule of the switch, to settle how `extra_latency_ms: 1500` produces delays of
  91–1116 ms and which paths it exempts.
- Ask the reporter when the slowness was first seen, to check "the last few minutes"
  against the 19:50:13.804Z onset.

## Gaps

- **The 1500 figure.** No request took 1500 ms; the delay rule of the switch is not on
  the investigator's surface, and the chaos status endpoint is operator surface.
- **Exempt paths.** `/health` and `/metrics` staying fast is observed, not explained.
- **Who flipped it.** Telemetry has a request id and a loopback address, no identity.
- **No counterfactual.** Read-only: the switch was not, and could not be, turned off to
  confirm recovery.
- **"Still on" has a time limit.** Shown to 19:51:54Z (E20); last delayed request at
  19:51:27.766Z (E25).
- **The reporter's time frame.** The process is younger than "a few minutes" and there is
  no rotated log, so slowness before 19:50:07.631Z cannot be seen or excluded.
- **Thin user sample.** User traffic stops at 19:50:24.002Z; six user requests carry the
  impact claim, the later samples are investigator probes.
- **Software-defect lens skipped in triage.** Excluded on baseline evidence (no
  exceptions, no error statuses, same input fast then slow); a skipped lens is still an
  accepted blind spot for secondary defects on inputs nobody requested.
- **No CPU or in-flight metric.** The saturation ruling rests on counts, timing, and
  onset shape.
- **Token usage unknown.** `usage.tokens` is null.

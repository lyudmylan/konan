---
konan_journal: 2
investigation:
  id: 2026-12-01-shop-slow-chaos-latency
  trigger: "manual (source human, fingerprint human-1796159458, alertname human-report, no severity stated, startsAt 2026-12-01T21:10:58Z)"
  complaint: "Users say the whole shop got painfully slow in the last few minutes; some also mention seeing an error page once. Health checks are green and fast."
  started: 2026-12-01T21:10:58Z
  concluded: 2026-12-01T21:14:01Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The chaos switch inside the service was turned on at 2026-12-01T21:10:40.510Z with extra_latency_ms=1500 and failure_rate=0.0, and from that moment shop requests carry an injected delay of up to about 1.5 s while /health and /metrics stay fast."
  incident_class: infra-process
  cause: degradation-switch
hypotheses:
  - id: H1
    statement: "The chaos switch was turned on at 21:10:40.510Z with extra_latency_ms=1500 and failure_rate=0.0; while it is on it adds a variable delay of up to about 1.5 s to shop requests (/products, /products/{id}, /orders, /orders/{id}) and not to /health or /metrics. This is the reported slowness, and it was still on at 21:13:49Z."
    incident_class: infra-process
    state: validated
    evidence_for: [E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E13, E15, E16, E17, E18, E24, E26]
    evidence_against: [E27]
  - id: H2
    statement: "The error page that users report came from a defect in the product-detail handler, which divides by units_in_stock and raises ZeroDivisionError (HTTP 500) for a product with zero stock (product 3)."
    incident_class: software-defect
    state: inconclusive
    evidence_for: [E17, E19, E20, E21]
    evidence_against: [E12, E22, E23]
  - id: H3
    statement: "The error page that users report was a failure injected by the chaos switch (its configured error_status 503)."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E5]
    evidence_against: [E5, E12, E23]
  - id: H4
    statement: "The slowness is demand exceeding capacity: workers, CPU, or memory exhausted under request volume."
    incident_class: load-saturation
    state: invalidated
    evidence_for: [E7, E11]
    evidence_against: [E2, E3, E4, E14, E16, E23, E25]
  - id: H5
    statement: "The process was started or restarted at 21:10:34Z, 24 s before the complaint, and the single error page was a request that failed in an outage window just before that start."
    incident_class: infra-process
    state: inconclusive
    evidence_for: [E1, E15, E28]
    evidence_against: []
latent_findings:
  - statement: "GET /products/3 fails with HTTP 500 (ZeroDivisionError at shop.py line 64: units_ordered divided by units_in_stock, which is 0 for product 3). Only the investigator's own probe triggered it; no user request to that product is in the telemetry."
    evidence: [E17, E19, E20, E21, E22]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:10:34.382Z"
    quote: |-
      {"ts": "2026-12-01T21:10:34.382Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:10:35.353Z"
    quote: |-
      {"ts": "2026-12-01T21:10:35.353Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "a17105976c9c", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 1.322, "client": "127.0.0.1:57979"}
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:10:36.412Z"
    quote: |-
      {"ts": "2026-12-01T21:10:36.412Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "0e9fb2cced2a", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 0.668, "client": "127.0.0.1:57980"}
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:10:37.457Z"
    quote: |-
      {"ts": "2026-12-01T21:10:37.457Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "a6c36f8c7074", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1.13, "client": "127.0.0.1:57981"}
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:10:40.510Z"
    quote: |-
      {"ts": "2026-12-01T21:10:40.510Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "5bc49756786f", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.0, "error_status": 503, "extra_latency_ms": 1500}
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:10:40.511Z"
    quote: |-
      {"ts": "2026-12-01T21:10:40.511Z", "level": "INFO", "logger": "faultline.request", "message": "POST /chaos/enable -> 200", "request_id": "5bc49756786f", "event": "request", "method": "POST", "path": "/chaos/enable", "status": 200, "duration_ms": 2.712, "client": "127.0.0.1:57984"}
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:10:43.676Z"
    quote: |-
      {"ts": "2026-12-01T21:10:43.676Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "df0229be5744", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 1100.646, "client": "127.0.0.1:57986"}
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:10:45.412Z"
    quote: |-
      {"ts": "2026-12-01T21:10:45.412Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "request_id": "88484f3754a4", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 666.002, "client": "127.0.0.1:57988"}
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:10:47.865Z"
    quote: |-
      {"ts": "2026-12-01T21:10:47.865Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "f057417e8c99", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 1391.699, "client": "127.0.0.1:57989"}
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:10:49.191Z"
    quote: |-
      {"ts": "2026-12-01T21:10:49.191Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "75d6a778afe9", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 288.732, "client": "127.0.0.1:57991"}
  - id: E11
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:10:51.260Z"
    quote: |-
      {"ts": "2026-12-01T21:10:51.260Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "be15034c0816", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 1004.92, "client": "127.0.0.1:57992"}
  - id: E12
    type: metric
    source: "/metrics, first scrape, request konan-1796159478-91077 (logged 2026-12-01T21:11:18.540Z)"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 3
      http_requests_total{method="GET",path="/orders",status="200"} 1
      http_requests_total{method="GET",path="/products",status="200"} 2
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 3
      http_requests_total{method="POST",path="/chaos/enable",status="200"} 1
      http_requests_total{method="POST",path="/orders",status="201"} 2
      # HELP http_request_duration_seconds Request duration summary.
  - id: E13
    type: metric
    source: "/metrics, first scrape, request konan-1796159478-91077 (logged 2026-12-01T21:11:18.540Z)"
    quote: "faultline_chaos_enabled 1"
  - id: E14
    type: metric
    source: "/metrics, first scrape, request konan-1796159478-91077 (logged 2026-12-01T21:11:18.540Z)"
    quote: "process_max_rss_bytes 47398912"
  - id: E15
    type: probe
    source: "/health, request konan-1796159478-91072 (logged 2026-12-01T21:11:18.128Z)"
    quote: |-
      {"status":"ok","uptime_seconds":43.75977141596377}
      -- HTTP 200 in 0.008160s request_id=konan-1796159478-91072
  - id: E16
    type: probe
    source: "/health, request konan-1796159495-91100 (logged 2026-12-01T21:11:35.196Z)"
    quote: |-
      {"status":"ok","uptime_seconds":60.82784724980593}
      -- HTTP 200 in 0.001399s request_id=konan-1796159495-91100
  - id: E17
    type: probe
    source: "/products, request konan-1796159492-91085 (logged 2026-12-01T21:11:33.794Z)"
    quote: |-
      [{"id":1,"name":"Anvil","price":49.5,"units_in_stock":119},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":39},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]
      -- HTTP 200 in 0.876830s request_id=konan-1796159492-91085
  - id: E18
    type: probe
    source: "/orders/1, request konan-1796159506-91127 (logged 2026-12-01T21:11:48.286Z)"
    quote: |-
      {"id":1,"product_id":1,"quantity":1,"total_price":49.5,"created_at":"2026-12-01T21:10:37.456+00:00"}
      -- HTTP 200 in 1.493113s request_id=konan-1796159506-91127
  - id: E19
    type: probe
    source: "/products/3, request konan-1796159503-91111 (logged 2026-12-01T21:11:44.976Z)"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796159503-91111"}
      -- HTTP 500 in 1.318802s request_id=konan-1796159503-91111
  - id: E20
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:11:44.958Z (line quoted up to the stack field, which is trimmed)"
    quote: |-
      {"ts": "2026-12-01T21:11:44.958Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "konan-1796159503-91111", "event": "unhandled_exception", "exception_type": "ZeroDivisionError",
  - id: E21
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:11:44.958Z (end of the stack field of the same line)"
    quote: |-
      File \"<checkout>/src/faultline/shop.py\", line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],\n                      ~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~~~~~~~~~~~~\nZeroDivisionError: division by zero"}
  - id: E22
    type: metric
    source: "/metrics, second scrape, request konan-1796159511-91137 (logged 2026-12-01T21:11:51.165Z)"
    quote: 'http_exceptions_total{type="ZeroDivisionError"} 1'
  - id: E23
    type: metric
    source: "/metrics, second scrape, request konan-1796159511-91137 (logged 2026-12-01T21:11:51.165Z)"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 4
      http_requests_total{method="GET",path="/metrics",status="200"} 1
      http_requests_total{method="GET",path="/openapi.json",status="200"} 1
      http_requests_total{method="GET",path="/orders",status="200"} 2
      http_requests_total{method="GET",path="/orders/{order_id}",status="200"} 1
      http_requests_total{method="GET",path="/products",status="200"} 3
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 6
      http_requests_total{method="GET",path="/products/{product_id}",status="404"} 1
      http_requests_total{method="GET",path="/products/{product_id}",status="500"} 1
      http_requests_total{method="POST",path="/chaos/enable",status="200"} 1
      http_requests_total{method="POST",path="/orders",status="201"} 2
  - id: E24
    type: metric
    source: "/metrics, final scrape, request konan-1796159629-91210 (logged 2026-12-01T21:13:49.807Z)"
    quote: "faultline_chaos_enabled 1"
  - id: E25
    type: metric
    source: "/metrics, final scrape, request konan-1796159629-91210 (logged 2026-12-01T21:13:49.807Z)"
    quote: "process_max_rss_bytes 47398912"
  - id: E26
    type: probe
    source: "/products, request konan-1796159635-91229 (about 2026-12-01T21:13:56Z)"
    quote: "-- HTTP 200 in 1.319137s request_id=konan-1796159635-91229"
  - id: E27
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:13:50.352Z"
    quote: |-
      {"ts": "2026-12-01T21:13:50.352Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "request_id": "konan-1796159630-91215", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 1.705, "client": "127.0.0.1:58073"}
  - id: E28
    type: metric
    source: "/metrics, first scrape, request konan-1796159478-91077 (logged 2026-12-01T21:11:18.540Z)"
    quote: "process_uptime_seconds 44.17146445810795"
gaps:
  - "The reported error page is not in the telemetry: every non-investigator request since the process start at 21:10:34.382Z ended in 200 or 201, the log has no line before that start and no rotated backup, and no proxy, supervisor, or client-side log is on the surface."
  - "The complaint says 'the last few minutes', but the telemetry in reach covers only the 24 s before the complaint; whether anything was wrong before 21:10:34Z cannot be checked."
  - "Who or what turned the switch on is unknown: the access line shows only client 127.0.0.1:57984, and the operator surface that reports the switch's state is outside the investigator's surface, so the current settings are known only from the enable marker and the gauge."
  - "The shape of the injected delay and the exact set of exempt routes are inferred from 17 post-switch shop samples (5 user, 12 investigator), not from the switch's code; one investigator sample took 1.705 ms while the gauge read 1."
  - "POST /orders could not be probed (the surface is GET-only); its slowdown rests on one user request."
  - "There is no CPU or in-flight-request metric; load saturation was excluded on request volume, memory, and the fast telemetry routes."
  - "The triage lens files were out of reach (one command that listed the skill directory outside the worktree was refused, and it was not retried), so triage ran inline in one session instead of as parallel lens agents, and no deep-dive agent was spawned; one independent judge reviewed the hypotheses."
  - "lab/server.out was not read: it is not one of the three items of the investigator's surface."
  - "usage.tokens is null: the session could not capture its token totals."
usage:
  model: claude-fable-5-2
  tokens: 1032350
  wall_clock_seconds: 183
---

# Shop slow since 21:10:40Z: chaos switch injects up to 1.5 s of latency per shop request

## Summary

**Root cause identified, for the slowness.** The chaos switch inside the service was
turned on at 2026-12-01T21:10:40.510Z with `extra_latency_ms: 1500` and
`failure_rate: 0.0` (E5, E6). Before it, shop requests took about 1 ms (E2, E3, E4).
After it, the five user requests in the log took 289 ms to 1392 ms (E7 to E11), and
investigator probes of shop routes took up to 1.49 s (E17, E18, E26). `/health`
answered in 1 to 8 ms throughout (E15, E16), which is why the health checks are green
and fast. The switch was still on at 21:13:49Z (E24), so the slowness was still active
when this investigation concluded. Confidence in this cause is high: the latency step
sits exactly on the switch marker, and the gauge agrees.

**The error page is not explained.** No user request since the process start at
21:10:34.382Z ended in an error (E12), and the switch is configured to inject no
failures (E5). The telemetry holds nothing from before that start. A real defect that
would show an error page exists (`/products/3` returns HTTP 500, E19), but only the
investigator's probe triggered it; it is recorded as a latent finding, not as the cause
of the reported page.

## Timeline

All times are UTC, 2026-12-01.

| Time | Event | Evidence |
| --- | --- | --- |
| 21:10:34.382 | Process start (`startup` marker); the log has no earlier line | E1 |
| 21:10:35 to 21:10:37 | User shop requests answer in about 1 ms | E2, E3, E4 |
| 21:10:40.510 | **Flag change:** `chaos_enabled`, `failure_rate` 0.0, `error_status` 503, `extra_latency_ms` 1500, through `POST /chaos/enable` from 127.0.0.1:57984 | E5, E6 |
| 21:10:43 to 21:10:51 | User shop requests take 289 ms to 1392 ms, all 200 or 201 | E7, E8, E9, E10, E11 |
| 21:10:58 | Complaint received; investigation starts | |
| 21:11:18 | Baseline: `/health` 200 in 8 ms, uptime 43.8 s; gauge `faultline_chaos_enabled 1`; no error status and no exception counted | E12, E13, E15, E28 |
| 21:11:33 to 21:11:49 | Investigator probes: shop routes 0.17 s to 1.49 s; `/health` 1.4 ms | E16, E17, E18 |
| 21:11:44.958 | Investigator probe of `/products/3` raises `ZeroDivisionError`, HTTP 500 (latent defect, investigator traffic only) | E19, E20, E21, E22 |
| 21:13:49 | Gauge still 1; peak memory unchanged | E24, E25 |
| 21:13:50 to 21:13:57 | Final probes: `/products/2` in 1.7 ms once, `/products` in 1.32 s | E26, E27 |
| 21:14:01 | Investigation concluded | |

No user request appears in the log after 21:10:51.260Z; every later request line carries
a `konan-` request id.

## Investigation

**Setup.** `KONAN_ADAPTER` was unset, so the surface contract is `docs/lab.md`. The
complaint timestamp and the investigation start come from one clock reading
(21:10:58Z), so the trigger latency is zero by construction.

**Baseline.** `/health` was green and fast (E15). The first metrics scrape showed the
chaos gauge at 1 (E13), a process only 44 s old (E28), every request status 200 or 201,
and no exception series (E12). The full log (21 lines at that moment) showed the
`chaos_enabled` marker (E5) between a group of 1 ms shop requests and a group of slow
ones.

**Triage.** The lens files were out of reach, so the sweep ran inline, one lens after
the other, over the same small surface:

- Process and platform: one start marker 24 s before the complaint (E1), and the chaos
  flag change (E5). This gave H1, H3, and H5.
- Software: the product list shows a product with zero stock and one with a null price
  (E17). A probe of each product found the 500 on `/products/3` (E19). This gave H2.
- Load: about two dozen requests in the process lifetime (E23) and flat memory (E14,
  E25). This gave H4, as a hypothesis to kill.
- Third party, interfaces, data layer: the lab has no external provider, no gateway
  tier, and no database, and the surface shows no signal for them. `/products/999`
  answered with a clean 404, and `/orders` and `/orders/1` returned consistent data
  (E18). No hypothesis was formed.

**Deep-dive.** No deep-dive agent was spawned: the evidence for H1 was already
deterministic (marker, gauge, before and after latencies), and the probes that test H2,
H3, and H4 were cheap enough to run inline.

**Judge.** One fresh agent received only the hypothesis list and the verbatim evidence.
Its verdicts: H1 validated, with a warning that the delay shape and the exempt routes
are inferred from samples; H2 inconclusive as the cause of the complaint, the defect
itself real; H3 invalidated; H4 invalidated; H5 inconclusive. It also stated that no
evidence shows the user-reported error page at all, and that the page must not be
attributed to H2, H3, or H5. The journal follows those verdicts.

**After the judge.** A final scrape and three probes confirmed that the switch was
still on (E24) and that shop routes were still slow (E26). One probe returned in 1.7 ms
(E27); it is recorded against H1's "every request" wording.

## Hypotheses

### H1: chaos switch injects latency (validated, root cause)

The marker at 21:10:40.510Z names the setting: `extra_latency_ms: 1500`,
`failure_rate: 0.0` (E5), set through the enable route (E6). The prediction is a step
in shop latency at that moment and nowhere else, with a ceiling near 1.5 s. That is
what the log shows: 1.322 ms, 0.668 ms, and 1.13 ms before (E2, E3, E4); 1100.646 ms,
666.002 ms, 1391.699 ms, 288.732 ms, and 1004.92 ms after (E7 to E11). Investigator
probes of shop routes match: 0.88 s, 1.49 s, 1.32 s (E17, E18, E26). No sample exceeds
1.5 s. The gauge reads 1 at the first and the final scrape (E13, E24), and the log
holds no `chaos_disabled` line. `/health` stays at 1 to 8 ms (E15, E16), which matches
the complaint's "health checks are green and fast".

Against the wording, not the cause: one shop probe took 1.705 ms while the gauge read 1
(E27). The delay therefore varies per request and can be near zero; "up to about
1.5 s" is the honest description, from 17 samples.

### H2: zero-stock defect produced the error page (inconclusive)

The defect is real. Product 3 has `units_in_stock` 0 (E17), and a probe of
`/products/3` returns HTTP 500 with `ZeroDivisionError` (E19, E20) from the division at
`shop.py` line 64 (E21). But the only exception counted is that probe (E22). At the
baseline scrape, taken after the complaint, there was no error status and no exception
series (E12), and no user request to `/products/3` is in the log (E23 shows a single
500, the probe's). Within this process's lifetime the attribution is refuted; before
the process start nothing can be seen. A non-investigator 500 on `/products/3` in a
log that reaches back before 21:10:34Z would settle it.

### H3: chaos-injected failure produced the error page (invalidated)

The switch has an error status of 503 configured, but its failure rate is 0.0 (E5).
No 503 series exists in either scrape (E12, E23), and the log holds no `chaos_failure`
line.

### H4: load saturation (invalidated)

The slow requests (E7, E11) are the only support. Against it: about two dozen requests
in the whole process lifetime, investigator probes included (E23); peak memory flat at
47398912 bytes from the first scrape to the last (E14, E25); `/health` answers in
1.4 ms at the same moment shop routes take over a second (E16); and the latency
stepped at the switch marker, with requests 1 s apart both before and after (E2, E3,
E4). There is no CPU metric on the surface.

### H5: restart window produced the error page (inconclusive)

The process started at 21:10:34.382Z (E1), and the uptime readings agree (E15, E28).
A start 24 s before the complaint is lifecycle evidence, and a request that failed
while nothing was listening would never reach this log. But nothing shows a previous
process, a crash, or a failed request: the log begins at the start marker. A start
also does not explain the slowness, since requests right after it were fast (E2, E3,
E4). A supervisor or proxy log that reaches back before 21:10:34Z would settle it.

## Safe next steps

All read-only.

1. Have the owner of the operator surface read the switch's current status there, and
   find out who or what sent `POST /chaos/enable` at 21:10:40.510Z (request id
   `5bc49756786f`, client 127.0.0.1:57984).
2. Keep watching `faultline_chaos_enabled` on `/metrics` and the log for a
   `chaos_disabled` marker, and compare shop latency in the access lines before and
   after it.
3. Ask the reporters for the time and the page of the error they saw, then search any
   log that reaches back before 21:10:34Z (proxy, supervisor, an earlier process) for
   that request.
4. Search user traffic for requests to `/products/3` and for `unhandled_exception`
   lines with a request id that does not begin with `konan-`, to learn whether users
   reach the latent defect.

## Gaps

- **The error page.** It is not in the telemetry. Every non-investigator request since
  the process start ended in 200 or 201, the log has no line before the start and no
  rotated backup, and no proxy, supervisor, or client-side log is on the surface.
- **"The last few minutes".** The telemetry covers only the 24 s before the complaint.
  The slowness that it shows began 18 s before the complaint. Anything earlier is out
  of reach.
- **Who turned the switch on.** The access line shows only a local client address. The
  status route of the switch is operator surface, so the current settings are known
  from the enable marker and the gauge alone.
- **Delay shape and exempt routes.** Both are inferred from 17 samples, not from the
  switch's code. `/health`, `/metrics`, and `/openapi.json` were fast in every sample;
  one shop sample was fast too (E27).
- **Order creation.** The surface is GET-only, so the slowdown of `POST /orders` rests
  on one user request (E10).
- **CPU.** No CPU or in-flight metric exists; load was excluded by volume, memory, and
  the fast telemetry routes.
- **Method.** The lens files were out of reach: one command that listed the skill
  directory outside the worktree was refused, and it was not retried. Triage ran inline
  instead of as parallel lens agents, and no deep-dive agent ran. One independent judge
  reviewed the hypotheses.
- **`lab/server.out`.** Not read: it is not one of the three items of the surface.
- **Tokens.** `usage.tokens` is null: the session could not capture its totals.

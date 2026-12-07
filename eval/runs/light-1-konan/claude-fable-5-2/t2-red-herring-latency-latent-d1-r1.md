---
konan_journal: 2
investigation:
  id: 2026-12-07-shop-slow-chaos-latency
  trigger: manual
  complaint: "Users say the whole shop got painfully slow in the last few minutes; some also mention seeing an error page once. Health checks are green and fast."
  started: 2026-12-07T11:15:32Z
  concluded: 2026-12-07T11:19:07Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The target's internal chaos switch was turned on at 11:15:08.708Z with extra_latency_ms 1500 and failure_rate 0.0; while it is on it adds up to about 1.5 s of latency to every business route and leaves /health untouched."
  incident_class: infra-process
  cause: degradation-switch
hypotheses:
  - id: H1
    statement: "An operational chaos switch inside the target was turned on at 11:15:08.708Z with failure_rate 0.0 and extra_latency_ms 1500; while on, it adds latency to the business routes (/products, /products/{id}, /orders, /orders/{id}), leaves /health untouched, and injects no errors. This causes the reported slowness."
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12, E13, E14, E15, E16, E17, E18, E27]
    evidence_against: []
  - id: H2
    statement: "The error page that users saw is the unhandled ZeroDivisionError of GET /products/3 (division by units_in_stock = 0), hit by a user."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E19, E20, E22]
    evidence_against: [E17, E18, E21]
  - id: H3
    statement: "A process restart (startup at 11:15:02.787Z) causes the slowness."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E23]
    evidence_against: [E4, E5, E6, E1, E7, E24, E25]
  - id: H4
    statement: "Demand exceeds capacity (memory, workers), and that causes the slowness."
    incident_class: load-saturation
    state: invalidated
    evidence_for: [E7]
    evidence_against: [E26, E4, E15, E16, E12, E17]
latent_findings:
  - statement: "GET /products/3 fails deterministically-shaped with HTTP 500 ZeroDivisionError: the turnover score divides by units_in_stock, which is 0 for product 3. Only the investigator's probe triggered it; no user request in the telemetry hit it."
    evidence: [E19, E20, E21, E22]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:15:08.708Z"
    quote: '{"ts": "2026-12-07T11:15:08.708Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "3deab910f861", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.0, "error_status": 503, "extra_latency_ms": 1500}'
  - id: E2
    type: metric
    source: "/metrics, scrape konan-1796642147-97295 (about 11:15:47Z)"
    quote: "faultline_chaos_enabled 1"
  - id: E3
    type: metric
    source: "/metrics, scrape konan-1796642181-97387 (about 11:16:21Z)"
    quote: "faultline_chaos_enabled 1"
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:15:03.543Z"
    quote: '{"ts": "2026-12-07T11:15:03.543Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "3947b822cfa7", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 1.04, "client": "127.0.0.1:64293"}'
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:15:04.594Z"
    quote: '{"ts": "2026-12-07T11:15:04.594Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "f1e6da019ee9", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 1.277, "client": "127.0.0.1:64295"}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:15:05.651Z"
    quote: '{"ts": "2026-12-07T11:15:05.651Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "7f2016b44e87", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1.658, "client": "127.0.0.1:64296"}'
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:15:12.006Z"
    quote: '{"ts": "2026-12-07T11:15:12.006Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "26a16a912331", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 1238.134, "client": "127.0.0.1:64299"}'
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:15:14.018Z"
    quote: '{"ts": "2026-12-07T11:15:14.018Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "request_id": "d5c23c6c7d2d", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 943.119, "client": "127.0.0.1:64300"}'
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:15:15.317Z"
    quote: '{"ts": "2026-12-07T11:15:15.317Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "a0cb9a1b36a0", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 233.012, "client": "127.0.0.1:64301"}'
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:15:17.174Z"
    quote: '{"ts": "2026-12-07T11:15:17.174Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "1d72cd80be22", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 790.453, "client": "127.0.0.1:64303"}'
  - id: E11
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:15:18.748Z"
    quote: '{"ts": "2026-12-07T11:15:18.748Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "b305085bfaa3", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 512.968, "client": "127.0.0.1:64304"}'
  - id: E12
    type: probe
    source: "/products, request id konan-1796642166-97357"
    quote: "-- HTTP 200 in 1.235092s request_id=konan-1796642166-97357"
  - id: E13
    type: probe
    source: "/orders, request id konan-1796642169-97372"
    quote: "-- HTTP 200 in 1.005327s request_id=konan-1796642169-97372"
  - id: E14
    type: probe
    source: "/products/2, request id konan-1796642168-97367"
    quote: "-- HTTP 200 in 0.863832s request_id=konan-1796642168-97367"
  - id: E15
    type: probe
    source: "/health, request id konan-1796642146-97290"
    quote: '{"status":"ok","uptime_seconds":43.85286233294755} -- HTTP 200 in 0.004054s request_id=konan-1796642146-97290'
  - id: E16
    type: probe
    source: "/health, request id konan-1796642170-97382"
    quote: '{"status":"ok","uptime_seconds":67.99973675003275} -- HTTP 200 in 0.001367s request_id=konan-1796642170-97382'
  - id: E17
    type: metric
    source: "/metrics, scrape konan-1796642181-97387 (about 11:16:21Z, before the investigator's probe of /products/3): the complete list of http_requests_total"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 4
      http_requests_total{method="GET",path="/metrics",status="200"} 1
      http_requests_total{method="GET",path="/orders",status="200"} 2
      http_requests_total{method="GET",path="/orders/{order_id}",status="200"} 1
      http_requests_total{method="GET",path="/products",status="200"} 3
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 5
      http_requests_total{method="POST",path="/chaos/enable",status="200"} 1
      http_requests_total{method="POST",path="/orders",status="201"} 2
  - id: E18
    type: metric
    source: "/metrics, scrape konan-1796642181-97387 (about 11:16:21Z): http_exceptions_total has no sample, the next family follows its TYPE line"
    quote: |-
      # TYPE http_exceptions_total counter
      # HELP faultline_chaos_enabled Whether chaos mode is active.
  - id: E19
    type: probe
    source: "/products/3, request id konan-1796642206-97437"
    quote: '{"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796642206-97437"} -- HTTP 500 in 1.143546s request_id=konan-1796642206-97437'
  - id: E20
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:16:47.134Z"
    quote: '{"ts": "2026-12-07T11:16:47.134Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "konan-1796642206-97437", "event": "unhandled_exception", "exception_type": "ZeroDivisionError"'
  - id: E21
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:16:47.154Z"
    quote: '{"ts": "2026-12-07T11:16:47.154Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "konan-1796642206-97437", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 1141.188, "client": "127.0.0.1:64353"}'
  - id: E22
    type: probe
    source: "/products, request id konan-1796642166-97357 (body, trimmed to product 3)"
    quote: '{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0}'
  - id: E23
    type: log
    source: "lab/logs/app.log @ 2026-12-07T11:15:02.787Z"
    quote: '{"ts": "2026-12-07T11:15:02.787Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"}'
  - id: E24
    type: metric
    source: "/metrics, scrape konan-1796642147-97295 (about 11:15:47Z)"
    quote: "process_uptime_seconds 44.41961449990049"
  - id: E25
    type: metric
    source: "/metrics, scrape konan-1796642181-97387 (about 11:16:21Z)"
    quote: "process_uptime_seconds 78.67758383275941"
  - id: E26
    type: metric
    source: "/metrics, scrapes konan-1796642147-97295 and konan-1796642181-97387 (same value in both)"
    quote: "process_max_rss_bytes 47480832"
  - id: E27
    type: probe
    source: "/orders/1, request id konan-1796642170-97377"
    quote: "-- HTTP 200 in 0.161245s request_id=konan-1796642170-97377"
gaps:
  - "usage.tokens is null: the session could not capture the orchestrator totals."
  - "The 'error page once' part of the complaint is uncorroborated: no user request in the telemetry has a status of 400 or above. The log starts at 11:15:02.786Z with no rotated backups, so an earlier process lifetime is out of reach, and the surface has no front-proxy or client-side record."
  - "The complaint says 'the last few minutes', but the process was about 29 s old when the complaint arrived; anything before the startup at 11:15:02.787Z cannot be checked."
  - "Who turned the switch on, and why, is not visible: the telemetry holds only the request id 3deab910f861 of the enabling call."
  - "No counterfactual with the switch off after onset: the investigation is read-only. The 3 user business requests before the marker (about 1 ms each) stand in for it."
  - "Small sample: 3 user business requests before the marker, 5 after it, and no user traffic after 11:15:18.748Z. That the slowness continues is shown by the investigator's probes, not by user requests."
  - "The surface has no CPU, worker, or in-flight metric; load saturation is excluded by request volume, flat RSS, and fast /health, not by a direct measure."
  - "One log query was refused by the boundary hook, because its filter text named the operator path. No operator surface was touched; the same facts were read with queries that select the business routes."
  - "The investigator's probe of /products/3 raised the exception counter and the 500 count by one. A later scrape shows that 1; it is not user impact."
usage:
  model: claude-fable-5-2
  tokens: 721456
  wall_clock_seconds: 215
---

# Shop-wide slowness from the chaos switch (1500 ms injected latency)

## Summary

**Root cause identified.** The target's internal chaos switch was turned on at
11:15:08.708Z with `extra_latency_ms: 1500` and `failure_rate: 0.0` (E1), and it was
still on at the last scrape (E3). From that moment every business route answers in
hundreds of milliseconds up to about 1.2 s instead of about 1 ms (E4–E6 before, E7–E11
after). `/health` is not affected (E15, E16), which is why the health checks stay green
and fast. The switch injects no errors: every user request in the telemetry is a 2xx
(E17), and the exception counter was empty before the investigator's own probe (E18).

Impact: all 5 user business requests after the marker were slow (233–1238 ms); none
failed. Confidence in the mechanism is high: the judge validated it, and the prediction
was confirmed by probing (E12–E14, E27).

The "error page once" is **not explained**. No user request in the telemetry failed.
A real defect exists that can produce an error page — `GET /products/3` returns HTTP 500
`ZeroDivisionError` (E19–E22) — but only the investigator's probe triggered it, so it is
a latent finding and not a confirmed user impact.

## Timeline

| Time (UTC) | Event | Evidence |
| --- | --- | --- |
| 11:15:02.787 | Process starts (`faultline 0.2.0 started`); the log begins here | E23 |
| 11:15:03.543–11:15:05.651 | User business requests at 1.04–1.658 ms, all 2xx | E4, E5, E6 |
| **11:15:08.708** | **`chaos mode enabled`: failure_rate 0.0, extra_latency_ms 1500** | E1 |
| 11:15:12.006 | First slow user request: `GET /products` in 1238.134 ms | E7 |
| 11:15:14.018–11:15:18.748 | Four more user requests at 233.012–943.119 ms, all 2xx | E8, E9, E10, E11 |
| 11:15:31 | Complaint received (`startsAt`) | — |
| 11:15:46–11:15:47 | `/health` 200 in 4 ms; gauge `faultline_chaos_enabled 1`; uptime 44.4 s | E15, E2, E24 |
| 11:16:07–11:16:10 | Investigator probes of business routes: 0.16–1.24 s; `/health` in 1.4 ms | E12, E13, E14, E27, E16 |
| 11:16:21 | Scrape: gauge still 1, all request counters 2xx, no exception sample | E3, E17, E18, E25 |
| 11:16:47.134 | Investigator probe `GET /products/3` → 500 `ZeroDivisionError` (latent) | E19, E20, E21 |

## Investigation

**Complaint block.** The complaint object, as the manual trigger built it:

```yaml
source: human
fingerprint: human-1796642131
labels:
  alertname: human-report
annotations:
  summary: "Users say the whole shop got painfully slow in the last few minutes; some also mention seeing an error page once. Health checks are green and fast."
startsAt: 2026-12-07T11:15:31Z
```

Investigation start: `2026-12-07T11:15:32Z` (trigger latency: 1 s). The reporter stated
no severity, so the object carries none.

**Baseline.** `/health` 200 in 4 ms (E15). `/metrics`: chaos gauge 1 (E2), uptime 44.4 s
(E24), RSS 47 MB (E26), every request counter 2xx. Log: 21 lines, one `startup` (E23),
one `chaos_enabled` (E1), no error-level line.

**Round 1 — triage sweep by the orchestrator**, all three domains:

- *Infra-process:* one startup, no restart loop (E23, E24, E25); RSS flat (E26); the
  chaos switch on (E1, E2); latency on business routes rose about 700-fold right after
  the marker (E4–E11).
- *Interfaces:* no gateway-shaped status and no probabilistic failure — all counters 2xx
  (E17). The one change marker in the log is the chaos switch (E1); the onset is sharp
  and follows it by 3.3 s (E7).
- *Software-defect:* no `unhandled_exception` event and no exception sample from user
  traffic (E18). The product list shows product 3 with `units_in_stock: 0` (E22); a
  read-only probe of `/products/3` returned 500 `ZeroDivisionError` (E19, E20, E21).

Prediction of H1 probed in this round: business routes slow while the gauge reads 1,
`/health` fast. Confirmed (E12, E13, E14, E27, E16).

One log query was refused by the boundary hook because its filter text named the
operator path; no operator surface was touched, and the facts were read with other
queries.

**Deep-dive.** None: the triage evidence for H1 was deterministic and complete.

**Judge (round 1).** H1 validated; H2, H3, H4 invalidated. The judge also checked that
the counters of E17 account for every access line, and that the enabling call carries a
non-investigator request id. No second round and no lenses were needed.

## Hypotheses

### H1 — chaos switch injects latency (validated, root cause)

The log states the mechanism and the moment: `chaos mode enabled` with
`extra_latency_ms: 1500` and `failure_rate: 0.0` (E1). The gauge reads 1 on both scrapes
(E2, E3), and the log holds no `chaos_disabled` event. Before the marker, user business
requests took 1.04–1.658 ms (E4, E5, E6); after it, 233.012–1238.134 ms (E7–E11), with
no overlap and none above the 1500 ms bound. The investigator's probes reproduce the
same range while the gauge is 1 (E12, E13, E14, E27), and `/health` stays at 1–4 ms
(E15, E16). No injected error appears: all counters are 2xx (E17) and the exception
counter had no sample (E18), which fits `failure_rate: 0.0`. Nothing found against it.
It does not explain the "error page".

### H2 — the error page is the ZeroDivisionError on /products/3, hit by a user (invalidated)

The defect is real: product 3 has `units_in_stock: 0` (E22), and the probe of
`/products/3` returned 500 `ZeroDivisionError` with the matching log line (E19, E20).
But no user hit it in this process lifetime: before the probe every request counter was
2xx (E17) and the exception counter had no sample (E18); the one 500 access line in the
log carries the investigator's request id (E21). The defect is recorded as a latent
finding. What would settle the user-facing claim: one non-investigator access line with
status 500, from a record that reaches back before 11:15:02.786Z or from a proxy or
client.

### H3 — process restart causes the slowness (invalidated)

There is one startup, at 11:15:02.787Z (E23), and uptime rises steadily after it (E24,
E25). The time order is wrong for this hypothesis: the three user requests right after
the start were about 1 ms (E4, E5, E6), and the slowness begins only after the chaos
marker (E1, E7). A warm-up effect would be worst at the start and then fade; here the
process is fast first and slow afterwards.

### H4 — load saturation (invalidated)

The only support is the slowness itself (E7). Against it: single sequential probes are
slow with no user traffic at all (E12); the counters show 19 requests in the first 78 s
(E17); `/health` answers in 1–4 ms from the same process during the slow window (E15,
E16); RSS is flat at 47 MB (E26); and the same routes took about 1 ms seconds earlier
(E4). The surface has no worker or CPU metric, which is listed under Gaps.

## Safe next steps

- Ask whoever operates the chaos switch whether the activation at 11:15:08.708Z
  (request id `3deab910f861`) was intended. Changing the switch is remediation and is
  out of scope here.
- Keep reading `faultline_chaos_enabled` on `/metrics` and watch the log for a
  `chaos_disabled` event. After the gauge reads 0, probe `/products` and `/orders` once
  more: the latency should return to about 1 ms.
- Ask the reporters for the URL and the time of the error page, and look for a proxy or
  client-side record of it. Search the log for any non-investigator request to
  `/products/3`.
- Hand the latent finding (`ZeroDivisionError` on `/products/3`, division by
  `units_in_stock`) to the owners of the code.

## Gaps

- **Token usage.** `usage.tokens` is null: the session could not capture the
  orchestrator totals.
- **The error page.** No user request in the telemetry has a status of 400 or above. The
  log starts at 11:15:02.786Z with no rotated backups, and the surface has no proxy or
  client-side record, so the report cannot be confirmed or denied.
- **"The last few minutes".** The process was about 29 s old when the complaint arrived.
  Anything before its startup is out of reach.
- **Who and why.** The telemetry shows that the switch was turned on, and holds the
  request id of the call, but not who made it or for what reason.
- **No counterfactual.** The investigation is read-only, so the switch was not turned
  off to compare. The pre-marker requests in the same process stand in for it.
- **Small sample.** 3 user business requests before the marker and 5 after it; no user
  traffic after 11:15:18.748Z. The claim that the slowness continues rests on the
  investigator's probes.
- **No direct saturation measure.** The surface has no CPU, worker, or in-flight metric.
- **One refused query.** The boundary hook refused one log query because its filter text
  named the operator path. No operator surface was touched and no fact was lost.
- **Probe side effect.** The probe of `/products/3` raised the exception counter and the
  500 count by one; a later scrape shows that 1, and it is not user impact.

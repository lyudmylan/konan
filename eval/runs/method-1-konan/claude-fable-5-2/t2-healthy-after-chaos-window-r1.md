---
konan_journal: 2
investigation:
  id: 2026-12-01-shop-handover-check
  trigger: >-
    manual — /konan human profile. Complaint object:
    {"source": "human", "fingerprint": "human-1796157577",
    "labels": {"alertname": "human-report"},
    "annotations": {"summary": "Routine on-call handover check: anything wrong with the shop service right now? There was some noise earlier but nobody filed a report."},
    "startsAt": "2026-12-01T20:39:37Z"}.
    Investigation start 2026-12-01T20:39:46Z; trigger latency 9 s. No severity stated by the reporter.
  complaint: "Routine on-call handover check: anything wrong with the shop service right now? There was some noise earlier but nobody filed a report."
  started: 2026-12-01T20:39:46Z
  concluded: 2026-12-01T20:45:34Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: no-active-incident
hypotheses:
  - id: H1
    statement: >-
      An operational chaos switch inside the service was on from 20:39:03.438Z to
      20:39:09.781Z and injected the 503 responses that non-investigator traffic received
      in that window (5 of 5 requests); the switch is off now and no non-investigator
      request has failed since.
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12, E16, E22, E23, E25, E26, E27]
    evidence_against: []
  - id: H2
    statement: >-
      A crash or restart of the service process produced the failed requests.
    incident_class: infra-process
    state: invalidated
    evidence_for: [E13, E14]
    evidence_against: [E10, E2, E8, E15, E23]
  - id: H3
    statement: >-
      An unhandled exception in the service's own code (ZeroDivisionError on
      GET /products/3) produced the failed requests seen by non-investigator traffic, or
      is failing non-investigator traffic now.
    incident_class: software-defect
    state: invalidated
    evidence_for: [E18, E19, E20, E24]
    evidence_against: [E17, E2, E5, E8, E12]
latent_findings:
  - statement: >-
      GET /products/3 fails deterministically with HTTP 500 (unhandled ZeroDivisionError
      in get_product, dividing by units_in_stock, which is 0 for product 3 only). Only
      investigator probes have triggered it (2 of 2 attempts); no non-investigator
      request to /products/3 exists in the log. Other product ids on the same route
      return 200.
    evidence: [E18, E24, E19, E20, E16, E21]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:39:03.438Z"
    quote: |-
      {"ts": "2026-12-01T20:39:03.438Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "58e03bca8527", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.6, "error_status": 503, "extra_latency_ms": 0}
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:39:04.490Z (request 3a056e2d0224, both of its lines)"
    quote: |-
      {"ts": "2026-12-01T20:39:04.490Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "3a056e2d0224", "event": "chaos_failure", "method": "GET", "path": "/products"}
      {"ts": "2026-12-01T20:39:04.490Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 503", "request_id": "3a056e2d0224", "event": "request", "method": "GET", "path": "/products", "status": 503, "duration_ms": 0.827, "client": "127.0.0.1:57193"}
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:39:05.549Z (request 2d0758f0b8eb, both of its lines)"
    quote: |-
      {"ts": "2026-12-01T20:39:05.549Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "2d0758f0b8eb", "event": "chaos_failure", "method": "GET", "path": "/products/2"}
      {"ts": "2026-12-01T20:39:05.549Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 503", "request_id": "2d0758f0b8eb", "event": "request", "method": "GET", "path": "/products/2", "status": 503, "duration_ms": 0.38, "client": "127.0.0.1:57194"}
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:39:06.610Z (request 5d1f15f7b6e6, both of its lines)"
    quote: |-
      {"ts": "2026-12-01T20:39:06.610Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "5d1f15f7b6e6", "event": "chaos_failure", "method": "GET", "path": "/products/1"}
      {"ts": "2026-12-01T20:39:06.610Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 503", "request_id": "5d1f15f7b6e6", "event": "request", "method": "GET", "path": "/products/1", "status": 503, "duration_ms": 0.268, "client": "127.0.0.1:57196"}
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:39:07.669Z (request f37cc2eb1af2, both of its lines)"
    quote: |-
      {"ts": "2026-12-01T20:39:07.669Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "f37cc2eb1af2", "event": "chaos_failure", "method": "POST", "path": "/orders"}
      {"ts": "2026-12-01T20:39:07.669Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 503", "request_id": "f37cc2eb1af2", "event": "request", "method": "POST", "path": "/orders", "status": 503, "duration_ms": 0.31, "client": "127.0.0.1:57197"}
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:39:08.723Z (request 52cb5bdffeb9, both of its lines)"
    quote: |-
      {"ts": "2026-12-01T20:39:08.723Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "52cb5bdffeb9", "event": "chaos_failure", "method": "GET", "path": "/products"}
      {"ts": "2026-12-01T20:39:08.723Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 503", "request_id": "52cb5bdffeb9", "event": "request", "method": "GET", "path": "/products", "status": 503, "duration_ms": 0.261, "client": "127.0.0.1:57198"}
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:39:09.781Z"
    quote: |-
      {"ts": "2026-12-01T20:39:09.781Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode disabled", "request_id": "2b3c5c5e0fb7", "event": "chaos_disabled"}
  - id: E8
    type: metric
    source: "/metrics, probe request konan-1796157681-81134 (logged 2026-12-01T20:41:21.188Z) — the complete http_requests_total family"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 5
      http_requests_total{method="GET",path="/metrics",status="200"} 5
      http_requests_total{method="GET",path="/openapi.json",status="200"} 1
      http_requests_total{method="GET",path="/orders",status="200"} 3
      http_requests_total{method="GET",path="/orders/{order_id}",status="200"} 1
      http_requests_total{method="GET",path="/products",status="200"} 5
      http_requests_total{method="GET",path="/products",status="503"} 2
      http_requests_total{method="GET",path="/products/1",status="503"} 1
      http_requests_total{method="GET",path="/products/2",status="503"} 1
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 9
      http_requests_total{method="GET",path="/products/{product_id}",status="500"} 2
      http_requests_total{method="POST",path="/chaos/disable",status="200"} 1
      http_requests_total{method="POST",path="/chaos/enable",status="200"} 1
      http_requests_total{method="POST",path="/orders",status="201"} 1
      http_requests_total{method="POST",path="/orders",status="503"} 1
  - id: E9
    type: metric
    source: "/metrics, probe request konan-1796157681-81134 (logged 2026-12-01T20:41:21.188Z)"
    quote: "faultline_chaos_enabled 0"
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:39:01.373Z (last request before the switch)"
    quote: |-
      {"ts": "2026-12-01T20:39:01.373Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "7fb81c77bc13", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 1.008, "client": "127.0.0.1:57189"}
  - id: E11
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:39:31.968Z"
    quote: |-
      {"ts": "2026-12-01T20:39:31.968Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "32ad88f4aef7", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1.767, "client": "127.0.0.1:57207"}
  - id: E12
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:39:34.078Z (last non-investigator line in the log as read through 20:41:21.188Z)"
    quote: |-
      {"ts": "2026-12-01T20:39:34.078Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/5 -> 200", "request_id": "ffbbb31e4dad", "event": "request", "method": "GET", "path": "/products/5", "status": 200, "duration_ms": 0.79, "client": "127.0.0.1:57209"}
  - id: E13
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:38:59.305Z (the only startup event; no rotated backups exist)"
    quote: |-
      {"ts": "2026-12-01T20:38:59.305Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}
  - id: E14
    type: probe
    source: "/health, request konan-1796157587-80954 (logged 2026-12-01T20:39:47.421Z)"
    quote: |-
      {"status":"ok","uptime_seconds":48.12682170793414}
      -- HTTP 200 in 0.002743s request_id=konan-1796157587-80954
  - id: E15
    type: metric
    source: "/metrics, probe request konan-1796157681-81134 (logged 2026-12-01T20:41:21.188Z)"
    quote: "process_uptime_seconds 141.89677345799282"
  - id: E16
    type: probe
    source: "/products, request konan-1796157592-80976 (logged 2026-12-01T20:39:52.151Z)"
    quote: |-
      [{"id":1,"name":"Anvil","price":49.5,"units_in_stock":120},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":39},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]
      -- HTTP 200 in 0.002014s request_id=konan-1796157592-80976
  - id: E17
    type: metric
    source: "/metrics, probe request konan-1796157587-80959 (logged 2026-12-01T20:39:47.844Z) — the exceptions family had no series; the two lines are adjacent in the scrape"
    quote: |-
      # TYPE http_exceptions_total counter
      # HELP faultline_chaos_enabled Whether chaos mode is active.
  - id: E18
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:40:50.022Z (stack field trimmed to its last frame; […] marks the cut)"
    quote: |-
      {"ts": "2026-12-01T20:40:50.022Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "konan-1796157650-81102", "event": "unhandled_exception", "exception_type": "ZeroDivisionError", "stack": "[…] line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],\n                      ~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~~~~~~~~~~~~\nZeroDivisionError: division by zero"}
  - id: E19
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:40:53.057Z (second attempt)"
    quote: |-
      {"ts": "2026-12-01T20:40:53.057Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "konan-1796157653-81119", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 2.818, "client": "127.0.0.1:57268"}
  - id: E20
    type: metric
    source: "/metrics, probe request konan-1796157681-81134 (logged 2026-12-01T20:41:21.188Z)"
    quote: 'http_exceptions_total{type="ZeroDivisionError"} 2'
  - id: E21
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:40:44.779Z (same route, another id)"
    quote: |-
      {"ts": "2026-12-01T20:40:44.779Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "request_id": "konan-1796157644-81087", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 0.45, "client": "127.0.0.1:57260"}
  - id: E22
    type: probe
    source: "/orders, request konan-1796157592-80981 (logged 2026-12-01T20:39:52.687Z)"
    quote: |-
      [{"id":1,"product_id":2,"quantity":1,"total_price":23.0,"created_at":"2026-12-01T20:39:31.968+00:00"}]
      -- HTTP 200 in 0.001352s request_id=konan-1796157592-80981
  - id: E23
    type: probe
    source: "/health, request konan-1796157820-81225 (final check, about 2026-12-01T20:43:40Z)"
    quote: |-
      {"status":"ok","uptime_seconds":281.3648206247017}
      -- HTTP 200 in 0.003711s request_id=konan-1796157820-81225
  - id: E24
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:40:50.031Z (first attempt, access line of the request in E18)"
    quote: |-
      {"ts": "2026-12-01T20:40:50.031Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "konan-1796157650-81102", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 9.401, "client": "127.0.0.1:57264"}
  - id: E25
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:39:29.845Z (first request after the switch went off)"
    quote: |-
      {"ts": "2026-12-01T20:39:29.845Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "8042aaeb6ffc", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 0.648, "client": "127.0.0.1:57205"}
  - id: E26
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:39:30.905Z"
    quote: |-
      {"ts": "2026-12-01T20:39:30.905Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "39f8f84ca46d", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 0.803, "client": "127.0.0.1:57206"}
  - id: E27
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:39:33.027Z"
    quote: |-
      {"ts": "2026-12-01T20:39:33.027Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "b42f5743bb9d", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 0.861, "client": "127.0.0.1:57208"}
gaps:
  - "No non-investigator traffic after 20:39:34.078Z: 'right now' rests on the five successful user requests after the switch went off and on investigator read probes."
  - "The write path (POST /orders) is outside the probe surface; its last evidence is the 201 at 20:39:31.968Z."
  - "Telemetry begins at the process start, 20:38:59.305Z, and there are no rotated log backups: noise before that moment, and the reason the process started then, are not visible."
  - "Who turned the chaos switch on and off, and why, is not in telemetry; the operator surface that holds chaos state is out of bounds, so 'off' rests on the gauge faultline_chaos_enabled and on the chaos_disabled log line."
  - "Whether the failed order attempt (request f37cc2eb1af2) was retried: the order created at 20:39:31.968Z cannot be linked to it."
  - "Product 4 has price null; whether an order for it fails could not be tested (POST is outside the surface), and no request for it other than investigator reads exists."
  - "No CPU or worker metric exists on the surface, and process_max_rss_bytes is a peak gauge: saturation was judged from request durations only."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 1488084
  wall_clock_seconds: 348
---

# Shop service handover check: no active incident; earlier noise was a 6-second chaos window

## Summary

**No active incident.** The shop service is healthy now: health, product listing, and
order listing all answer 200 (E14, E16, E22, E23), the chaos gauge reads 0 (E9), and the
last five user requests all succeeded (E25, E26, E11, E27, E12).

The earlier noise has one explanation, and it is over. The service's internal chaos
switch was turned on at 20:39:03.438Z with a 60% failure rate and status 503 (E1), and
turned off at 20:39:09.781Z (E7). All five user requests in those six seconds got a 503,
each logged as a chaos-injected failure (E2–E6). One of them was an order attempt (E5).
Confidence is high: every 503 in the metrics (E8) is one of those five requests.

One latent defect rides along: `GET /products/3` returns 500 every time (E18, E19, E24).
Only this investigation's probes have hit it, so it is not user impact — but the two
500s and the exception count of 2 now in the metrics (E8, E20) are ours, not users'.

## Timeline

| Time (UTC) | Event | Evidence |
| --- | --- | --- |
| 20:38:59.305 | Service process starts (the only startup in the log) | E13 |
| 20:39:01.373 | Last request before the switch: `GET /products/1` → 200 | E10 |
| 20:39:03.438 | **Chaos switch on**: failure_rate 0.6, error_status 503 | E1 |
| 20:39:04.490 – 20:39:08.723 | Five user requests, all 503, all chaos-injected (`/products` ×2, `/products/1`, `/products/2`, `POST /orders`) | E2–E6 |
| 20:39:09.781 | **Chaos switch off** | E7 |
| 20:39:29.845 – 20:39:34.078 | Five user requests, all 2xx, including one order created | E25, E26, E11, E27, E12 |
| 20:39:37 | Complaint raised | — |
| 20:39:46 | Investigation starts; baseline health 200, exceptions counter empty | E14, E17 |
| 20:40:50.022, 20:40:53.055 | Investigator probes of `/products/3` → 500, ZeroDivisionError | E18, E24, E19 |
| 20:41:21.188 | Metrics: chaos gauge 0, uptime 141.9 s, no new 503s | E8, E9, E15 |
| ~20:43:40 | Final health probe 200, uptime 281.4 s | E23 |

## Investigation

Complaint object as delivered by the `/konan` adapter:

```json
{
  "source": "human",
  "fingerprint": "human-1796157577",
  "labels": { "alertname": "human-report" },
  "annotations": { "summary": "Routine on-call handover check: anything wrong with the shop service right now? There was some noise earlier but nobody filed a report." },
  "startsAt": "2026-12-01T20:39:37Z"
}
```

Investigation start: 2026-12-01T20:39:46Z (trigger latency 9 s). Surface contract:
`docs/lab.md` (`KONAN_ADAPTER` unset).

- **Baseline.** Health 200 with uptime 48 s (E14); metrics showed five 503s, an empty
  exceptions counter, and the chaos gauge at 0 (E17); the 31-line log held the whole
  process lifetime, including the chaos on/off markers. Product and order listings
  answered 200 (E16, E22).
- **Triage.** The complaint is vague, so all three lenses ran in parallel, blind to each
  other: infra-process, interfaces, software-defect. The first two independently found
  the chaos window and nothing else active. The software-defect lens swept
  `/products/1`–`/products/5` and `/orders/1` and found the `/products/3` failure. The
  interfaces lens also noted that product 4 has a null price and that the 503s are
  counted under raw paths (see Safe next steps).
- **Deep-dive.** None ran. The triage evidence for every hypothesis was already
  deterministic and complete, so the list went straight to the judge.
- **Judge.** H1 validated, H2 invalidated, H3 invalidated. The judge saw a subset of
  the ledger and named three claims in H1 that it did not cover: that all five 503s
  were injected, that none fell outside the window, and that no 4xx occurred. The
  ledger closes all three from lines already read: the five matched pairs (E2–E6), and
  the full request counter family, which holds no 4xx series (E8).

## Hypotheses

### H1 — chaos switch injected the 503s; off now — validated

The switch-on marker sets status 503 at a 60% rate (E1). The five requests that followed
each carry a `chaos_failure` line and a 503 access line under the same request id
(E2–E6), and none of the ids is an investigator id. The switch-off marker follows at
20:39:09.781Z (E7). After it, five user requests all succeed (E25, E26, E11, E27, E12),
the chaos gauge reads 0 (E9), and the 503 counters stay at the same five (E8). Reads
still work under investigator probes (E16, E22, E23). All five requests failed although
the rate was 0.6; with five requests that is an unremarkable draw.

This is a past event, not a root cause of an active incident, so the verdict stays
`no-active-incident`. Its class would be `infra-process`, mechanism degradation switch.

### H2 — crash or restart — invalidated

The process was young at baseline (E14) and the log starts with a startup (E13), which
is what raised the question. But the startup precedes the failures by five seconds with
a healthy request in between (E10), the failures are responses logged by the live
process and labelled as injected (E2), uptime rose steadily from 48 s to 141.9 s to
281.4 s (E14, E15, E23), and the 503 counters survived (E8) — a restart would have
zeroed them.

### H3 — code defect caused or is causing user failures — invalidated

The defect exists (E18, E19, E24, E20). It did not touch users: the exceptions counter
was empty at baseline (E17), after the last user request (E12); the user failures were
503s labelled chaos-injected (E2, E5), not 500s; and the only 500 series counts 2,
exactly the two investigator probes (E8). It is recorded as a latent finding.

## Safe next steps

- Ask the outgoing on-call who ran the chaos toggle at 20:39:03Z–20:39:09Z and whether
  it was a planned test; telemetry cannot answer that.
- Keep watching `faultline_chaos_enabled` and the 503 series of `http_requests_total`;
  any 503 beyond the five in E8 is new.
- Read the log for a retry of the failed order attempt (request `f37cc2eb1af2`) if the
  lost order matters to anyone.
- Report the `/products/3` failure to the service owners, with E18 as the pointer
  (`get_product`, division by `units_in_stock`).
- When reading error rates, note that the injected 503s are counted under raw paths
  (`/products/1`), not the route template (`/products/{product_id}`) (E8); a rate
  computed on the template alone misses them.
- Discount `http_exceptions_total{type="ZeroDivisionError"} 2` and the two 500s on
  `/products/{product_id}`: they are this investigation's probes.

## Gaps

- **No fresh user traffic.** Nothing but investigator probes has hit the service since
  20:39:34.078Z (E12). "Healthy now" means: the last five user requests succeeded, and
  read probes succeed.
- **Write path unprobed.** `POST /orders` is outside the read-only surface. The last
  evidence that ordering works is the 201 at 20:39:31.968Z (E11).
- **Nothing before 20:38:59.305Z.** The log starts at the process start and has no
  backups. If the "noise earlier" was before that, this investigation did not see it.
  Why the process started at that moment is also unknown.
- **Chaos toggle origin.** Both toggle requests came from 127.0.0.1 with non-investigator
  ids; who sent them is not on the surface. The switch's state is read from the gauge
  and the log marker only.
- **Failed order.** The order attempt that got a 503 (E5) cannot be linked to the order
  created 24 s later (E11).
- **Product 4, null price.** Present in the catalogue (E16); reads return 200. Whether
  ordering it fails is untested.
- **Saturation.** No CPU or worker metric exists; peak RSS was flat at 47022080 bytes
  across scrapes and durations stayed in low milliseconds.
- **Token usage.** `usage.tokens` is null: the session cannot see its own totals.

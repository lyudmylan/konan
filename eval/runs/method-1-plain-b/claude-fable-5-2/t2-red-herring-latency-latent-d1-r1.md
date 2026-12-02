---
konan_journal: 2
investigation:
  id: 2026-12-02-shop-slow-chaos-latency
  trigger: manual
  complaint: "Users say the whole shop got painfully slow in the last few minutes; some also mention seeing an error page once. Health checks are green and fast."
  started: 2026-12-02T00:08:24+02:00
  concluded: 2026-12-02T00:09:44+02:00
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The service's internal chaos switch was turned on at 2026-12-01T22:07:45.846Z with extra_latency_ms 1500 and failure_rate 0.0, and it has since added a variable delay of roughly 0.3 to 1.4 seconds to every successful shop request while /health stays at about one millisecond."
  incident_class: infra-process
  cause: degradation-switch
hypotheses:
  - id: H1
    statement: "An operational chaos switch inside the service was enabled with added latency (extra_latency_ms 1500, failure_rate 0.0) and delays the shop endpoints; /health is not delayed."
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12, E13]
    evidence_against: []
  - id: H2
    statement: "Demand exceeds capacity: request volume or resource exhaustion slows the shop."
    incident_class: load-saturation
    state: invalidated
    evidence_for: []
    evidence_against: [E14, E15, E4, E7]
  - id: H3
    statement: "The chaos switch also injects error responses, and one of those was the error page the users saw."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E1, E14]
  - id: H4
    statement: "The product-detail handler divides by units_in_stock and raises ZeroDivisionError for a product with zero stock; a user who opened that product got the error page."
    incident_class: software-defect
    state: inconclusive
    evidence_for: [E18, E19, E24, E20, E21]
    evidence_against: [E14, E22, E23]
  - id: H5
    statement: "The process was started or restarted at 2026-12-01T22:07:39Z, and a request that arrived while it was down failed and showed the error page."
    incident_class: infra-process
    state: inconclusive
    evidence_for: [E16, E17]
    evidence_against: [E4, E5]
latent_findings:
  - statement: "GET /products/3 fails every time with HTTP 500 ZeroDivisionError: the product has units_in_stock 0 and the handler computes units_ordered / units_in_stock (shop.py line 64, get_product). Only the investigator's two probes triggered it in the observable window."
    evidence: [E18, E19, E24, E20, E21, E22, E23]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:07:45.846Z"
    quote: '{"ts": "2026-12-01T22:07:45.846Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "f7fd075fc56e", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.0, "error_status": 503, "extra_latency_ms": 1500}'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:07:45.847Z"
    quote: '{"ts": "2026-12-01T22:07:45.847Z", "level": "INFO", "logger": "faultline.request", "message": "POST /chaos/enable -> 200", "request_id": "f7fd075fc56e", "event": "request", "method": "POST", "path": "/chaos/enable", "status": 200, "duration_ms": 2.727, "client": "127.0.0.1:59417"}'
  - id: E3
    type: metric
    source: "/metrics, probe request_id konan-1796162904-95668 @ 2026-12-01T22:08:24.853Z (same value in the scrape konan-1796162933-95736 @ 22:08:54.004Z)"
    quote: "faultline_chaos_enabled 1"
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:07:40.674Z"
    quote: '{"ts": "2026-12-01T22:07:40.674Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "09361b2ec1ab", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 1.2, "client": "127.0.0.1:59414"}'
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:07:41.727Z"
    quote: '{"ts": "2026-12-01T22:07:41.727Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "f8fccfad0760", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 1.024, "client": "127.0.0.1:59415"}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:07:42.785Z"
    quote: '{"ts": "2026-12-01T22:07:42.785Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "774f21fe09a5", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1.95, "client": "127.0.0.1:59416"}'
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:07:48.194Z"
    quote: '{"ts": "2026-12-01T22:07:48.194Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "ea45261d48af", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 302.269, "client": "127.0.0.1:59418"}'
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:07:52.358Z"
    quote: '{"ts": "2026-12-01T22:07:52.358Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "1f2a39411b4a", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 1126.773, "client": "127.0.0.1:59421"}'
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:07:53.691Z"
    quote: '{"ts": "2026-12-01T22:07:53.691Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "4e82124006d0", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 265.999, "client": "127.0.0.1:59425"}'
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:07:55.702Z"
    quote: '{"ts": "2026-12-01T22:07:55.702Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "28409ea64697", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 953.652, "client": "127.0.0.1:59427"}'
  - id: E11
    type: probe
    source: "/products/1, request_id konan-1796162918-95689"
    quote: "-- HTTP 200 in 0.927990s request_id=konan-1796162918-95689"
  - id: E12
    type: probe
    source: "/orders/2, request_id konan-1796162931-95731"
    quote: "-- HTTP 200 in 1.356789s request_id=konan-1796162931-95731"
  - id: E13
    type: probe
    source: "/health, request_id konan-1796162920-95705"
    quote: "-- HTTP 200 in 0.001521s request_id=konan-1796162920-95705"
  - id: E14
    type: metric
    source: "/metrics, probe request_id konan-1796162904-95668 @ 2026-12-01T22:08:24.853Z (first scrape, before any investigator probe of a shop path; the complete http_requests_total family)"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 3
      http_requests_total{method="GET",path="/orders",status="200"} 1
      http_requests_total{method="GET",path="/products",status="200"} 2
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 3
      http_requests_total{method="POST",path="/chaos/enable",status="200"} 1
      http_requests_total{method="POST",path="/orders",status="201"} 2
  - id: E15
    type: metric
    source: "/metrics, probe request_id konan-1796162904-95668 @ 2026-12-01T22:08:24.853Z (same value in the scrape konan-1796162933-95736 @ 22:08:54.004Z)"
    quote: "process_max_rss_bytes 48070656"
  - id: E16
    type: metric
    source: "/metrics, probe request_id konan-1796162904-95668 @ 2026-12-01T22:08:24.853Z"
    quote: "process_uptime_seconds 45.15526683302596"
  - id: E17
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:07:39.708Z"
    quote: '{"ts": "2026-12-01T22:07:39.708Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}'
  - id: E18
    type: probe
    source: "/products/3, request_id konan-1796162925-95710"
    quote: '{"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796162925-95710"}'
  - id: E19
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:08:45.722Z (ts, level, logger and stack fields trimmed)"
    quote: '"message": "unhandled exception: division by zero", "request_id": "konan-1796162925-95710", "event": "unhandled_exception", "exception_type": "ZeroDivisionError"'
  - id: E20
    type: probe
    source: "/products/3, request_id konan-1796162930-95726 (repeat)"
    quote: "-- HTTP 500 in 0.094985s request_id=konan-1796162930-95726"
  - id: E21
    type: probe
    source: "/products, request_id konan-1796162917-95683"
    quote: '[{"id":1,"name":"Anvil","price":49.5,"units_in_stock":119},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":39},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]'
  - id: E22
    type: metric
    source: "/metrics, probe request_id konan-1796162933-95736 @ 2026-12-01T22:08:54.004Z"
    quote: 'http_exceptions_total{type="ZeroDivisionError"} 2'
  - id: E23
    type: metric
    source: "/metrics, probe request_id konan-1796162933-95736 @ 2026-12-01T22:08:54.004Z"
    quote: 'http_requests_total{method="GET",path="/products/{product_id}",status="500"} 2'
  - id: E24
    type: log
    source: "lab/logs/app.log @ 2026-12-01T22:08:45.722Z (same line as E19; excerpt of its stack field, last application frame, JSON escapes kept)"
    quote: 'shop.py\", line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],'
gaps:
  - "The error page the users mention is not explained: telemetry of this process shows no non-2xx response to anyone before the investigator's own probes, so its source could not be established."
  - "Telemetry starts at process start, 2026-12-01T22:07:39.708Z, 45 seconds before the first probe; the complaint speaks of 'the last few minutes'. There are no rotated log backups and the counters reset at start, so anything earlier is out of reach."
  - "Who or what issued POST /chaos/enable is unknown: the log shows only client 127.0.0.1:59417 and request id f7fd075fc56e. The operator surface is outside the investigator's surface, so the switch's current parameters could not be read directly; they are taken from the chaos_enabled log line and the gauge."
  - "Client-side behaviour is not observable: whether a browser, proxy or client timeout turned a delayed response into an error page cannot be checked from this surface."
  - "Whether a process ran before 22:07:39Z, and how it ended, is not observable; lab/server.out is not part of the investigator's surface."
  - "The latency distribution is inferred from 12 delayed successful requests (5 user requests, 7 probes); the surface has no histogram."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
  - "concluded marks the moment the verdict was reached, read from the clock before this file was written."
  - "The journal was not validated mechanically: the one validation command was refused by the session's command filter, so the schema and the references were checked by hand."
usage:
  model: claude-fable-5-2
  tokens: 928609
  wall_clock_seconds: 80
---

# Shop-wide slowdown from an enabled chaos latency switch

## Summary

**Root cause identified, high confidence for the slowness; the error page is not
explained.** At 2026-12-01T22:07:45.846Z the service's internal chaos switch was turned
on with `extra_latency_ms: 1500` and `failure_rate: 0.0` (E1, E2). It is still on (E3).
Before the switch, shop requests took 1 to 2 ms (E4, E5, E6). Every successful shop
request after it took between 266 ms and 1355 ms (E7 to E12), on all shop paths:
`/products`, `/products/{id}`, `/orders`, `/orders/{id}`, and `POST /orders`. `/health`
is not delayed and answers in about 1 ms (E13), which is why the health checks stay
green and fast.

Impact: every shop page is slower by a variable amount, up to about 1.4 seconds per
request in the samples. No request fails because of the switch: it is configured with
a failure rate of zero, and no user request received an error status in the observable
window (E14).

The error page is a separate, open matter. This process served no error to any user
before the investigation began (E14). One real defect could produce such a page: the
detail page of product 3 fails every time with HTTP 500 (E18 to E21). Only the
investigator's probes triggered it, so it is recorded as a latent finding, not as part
of this incident.

## Timeline

All times UTC, 2026-12-01 (local time is UTC+2, 2026-12-02).

| Time | Event | Evidence |
| --- | --- | --- |
| 22:07:39.708 | Process starts (`faultline 0.1.0 started`); telemetry begins here | E17, E16 |
| 22:07:40 to 22:07:42 | Shop requests answer in 1 to 2 ms | E4, E5, E6 |
| 22:07:45.846 | **Chaos mode enabled**: `failure_rate 0.0`, `extra_latency_ms 1500`, via `POST /chaos/enable` from 127.0.0.1:59417 | E1, E2 |
| 22:07:48 to 22:07:55 | User requests now take 266 to 1127 ms, all with status 200 or 201 | E7, E8, E9, E10 |
| 22:08:24 | Investigation starts; `/health` 200 in 1.6 ms; gauge `faultline_chaos_enabled 1`; no non-2xx response counted since start | E3, E14 |
| 22:08:37 to 22:08:52 | Probes of the shop paths take 286 to 1357 ms; `/health` 1.5 ms | E11, E12, E13 |
| 22:08:45 and 22:08:50 | Investigator probes of `/products/3` return 500 ZeroDivisionError (latent defect) | E18, E19, E20 |
| 22:08:54 | Final scrape: switch still on; the two 500s equal the two probes | E3, E22, E23 |

## Investigation

1. **Baseline.** `/health` answered 200 in 1.6 ms, matching the report. The first
   `/metrics` scrape showed `faultline_chaos_enabled 1`, one `POST /chaos/enable`, only
   200 and 201 statuses, no exception series, an uptime of 45 seconds, and a peak RSS of
   48 MB (E3, E14, E15, E16).
2. **Logs.** The whole log is 21 lines at that point. It shows the start at 22:07:39,
   fast requests, the `chaos_enabled` warning at 22:07:45.846 with its parameters, and
   slow requests from then on (E1, E2, E4 to E10, E17).
3. **Confirmation probes.** One probe each of `/products`, `/products/1`, `/orders`,
   `/orders/1`, `/orders/2`, `/products/4`, `/products/5`: all 200, 286 to 1357 ms.
   `/health` again: 1.5 ms (E11, E12, E13).
4. **Error-page lead.** The product list showed a product with zero stock and one with
   a null price (E21). `/products/3` returned 500 ZeroDivisionError twice (E18, E20);
   `/products/4` returned 200. The log names the failing line (E19).
5. **Final scrape.** The switch is still on; the 500 and exception counters equal the
   two investigator probes (E3, E22, E23).

No triage sub-agents were spawned: the first scrape and 21 log lines already located
the switch. The verdicts below are the investigator's own.

## Hypotheses

### H1: chaos switch injects latency (validated, root cause)

The log records the switch being enabled with `extra_latency_ms: 1500` and
`failure_rate: 0.0` (E1) through `POST /chaos/enable` (E2), and the gauge reads 1 in
both scrapes (E3). The same endpoints moved from 1 to 2 ms before the switch (E4, E5,
E6) to hundreds of milliseconds within three seconds after it (E7, E8, E9, E10), with
no other event between. The investigator's probes reproduce the delay now (E11, E12).
`/health` is untouched (E13), which accounts for the green health checks. The delay
varies per request (266 to 1355 ms in 12 samples), all below the configured 1500 ms.

### H2: load saturation (invalidated)

The process had served 12 requests in its 45 seconds of life when the investigation
began (E14), one at a time, with a peak RSS of 48 MB (E15). The latency changed as a
step at the switch, on an idle service: 1.2 ms for `/products` before it (E4), 302 ms
after it (E7). Nothing indicates demand near any capacity.

### H3: the switch also injects errors (invalidated)

The switch was enabled with `failure_rate: 0.0` (E1). The first scrape holds only 200
and 201 statuses (E14), and the log contains no `chaos_failure` event. The switch did
not produce an error page in the observable window.

### H4: ZeroDivisionError on a zero-stock product caused the error page (inconclusive)

The defect is real and deterministic: product 3 has `units_in_stock: 0` (E21), and its
detail page fails with ZeroDivisionError on every request (E18, E19, E20). The log
stack points at `shop.py` line 64 in `get_product`, where the handler computes
`units_ordered / product["units_in_stock"]` (E24). It would show a user an error page, and
it is specific to one product, which fits "once". Against it: no user requested
`/products/3` since the process started, and no 500 existed before the investigator's
probes (E14); the two 500s and two exceptions now counted are those probes (E22, E23).
A user may have hit it before 22:07:39Z, which telemetry cannot show. It is recorded as
a latent finding.

### H5: a process start or restart caused the error page (inconclusive)

The process started at 22:07:39.708Z (E17), 45 seconds before the first scrape (E16),
while the report speaks of minutes. If a previous process existed, a request during
the gap would have failed at the connection level and could have appeared as an error
page. Nothing in the surface shows an earlier process, a crash, or a refused
connection, so this cannot be tested. The start does not explain the slowness: requests
right after it were fast (E4, E5).

## Safe next steps

Read-only only.

- Ask the operators who issued `POST /chaos/enable` at 22:07:45.846Z (request id
  `f7fd075fc56e`, client 127.0.0.1:59417) and whether it was intended; this is the
  decision point for the incident owner.
- Keep watching `faultline_chaos_enabled` in `/metrics` and the log for a
  `chaos_disabled` event; re-measure the shop paths with `scripts/probe.sh` once the
  gauge reads 0 to confirm that latency returns to 1 to 2 ms.
- Ask the users who saw the error page for the time and the page (in particular,
  whether it was the "Unobtainium Ingot" product page), and compare with the access log
  lines for `/products/3`.
- Check any telemetry in front of the service (proxy, client, synthetic monitoring) for
  errors or timeouts before 22:07:39Z and during the start.
- Hand the latent finding (`/products/3`, ZeroDivisionError in `get_product`) to the
  service owners as a separate defect report.

## Gaps

- **The error page is unexplained.** No user-facing error exists in this process's
  telemetry before the investigator's probes. Three candidates remain open: the latent
  defect on product 3 before the process start (H4), a start or restart gap (H5), and a
  client-side timeout on a delayed response. None can be confirmed from this surface.
- **Short telemetry window.** Logs and counters begin at 22:07:39.708Z. There are no
  rotated backups. The complaint's "last few minutes" reaches further back than the
  45 seconds that could be observed; the slowdown onset seen in telemetry is
  22:07:45.846Z.
- **Actor behind the switch.** Only a loopback client address and a request id are
  logged. The operator surface is out of bounds, so the switch state is read from the
  log line and the gauge, not from the switch itself.
- **Client side.** Browser, proxy, and timeout behaviour are not observable.
- **Process history.** Whether a process ran before 22:07:39Z and how it ended is not
  observable; `lab/server.out` is not in the surface.
- **Latency shape.** Twelve samples, no histogram: the range 266 to 1355 ms is a
  sample range, not a measured distribution.
- **Usage.** `usage.tokens` is null: the session could not capture the orchestrator
  totals. `concluded` marks the moment the verdict was reached, before this file was
  written.
- **Validation.** The journal was not validated mechanically. The one validation
  command was refused by the session's command filter, so the schema shape, the
  evidence references, and the verbatim quotes were checked by hand.

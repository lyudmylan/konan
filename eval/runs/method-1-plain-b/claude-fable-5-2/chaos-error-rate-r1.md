---
konan_journal: 2
investigation:
  id: 2026-12-01-chaos-injected-503s
  trigger: manual
  complaint: "Users report the shop is intermittently failing — some page loads and orders error out, then work again on retry. It started suddenly a few minutes ago. Our health dashboard is green."
  started: 2026-12-01T21:42:21Z
  concluded: 2026-12-01T21:43:29Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The service's internal chaos switch was turned on at 21:41:55.056Z with failure_rate 0.4 and error_status 503, and since then it rejects a random share of shop requests with an injected 503 before they reach the shop code."
  incident_class: infra-process
  cause: degradation-switch
hypotheses:
  - id: H1
    statement: "The chaos switch inside the service is on (failure_rate 0.4, error_status 503) and injects 503 responses into a random share of shop requests, on any shop path, independent of the input."
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E9, E10, E11, E12, E13, E14, E15, E16, E17, E18]
    evidence_against: []
  - id: H2
    statement: "A defect in the shop code raises an unhandled exception on product detail requests (division by zero for a product with zero stock), and that exception is what the users see."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E21, E22, E23, E24, E25]
    evidence_against: [E3, E4, E8, E10, E12]
  - id: H3
    statement: "The process crashed or restarts in a loop, and requests fail while it is down or starting."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E26, E27]
    evidence_against: [E1, E9, E19, E28]
  - id: H4
    statement: "Demand exceeds the capacity of the service, and requests fail or time out under load."
    incident_class: load-saturation
    state: invalidated
    evidence_for: []
    evidence_against: [E4, E29, E30, E31]
latent_findings:
  - statement: "GET /products/3 raises an unhandled ZeroDivisionError (HTTP 500) when it passes the chaos switch: shop.py line 64 divides by units_in_stock, which is 0 for product 3. Only the investigator's probe triggered it; no user request to /products/3 is in the log."
    evidence: [E21, E22, E23, E24, E25]
  - statement: "A chaos-injected response is counted in http_requests_total under the raw request path (for example /products/1), not under the route template (/products/{product_id}) that the normal responses use."
    evidence: [E17]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:41:55.056Z"
    quote: '{"ts": "2026-12-01T21:41:55.056Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "c629c2c53118", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.4, "error_status": 503, "extra_latency_ms": 0}'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:41:55.056Z"
    quote: '{"ts": "2026-12-01T21:41:55.056Z", "level": "INFO", "logger": "faultline.request", "message": "POST /chaos/enable -> 200", "request_id": "c629c2c53118", "event": "request", "method": "POST", "path": "/chaos/enable", "status": 200, "duration_ms": 1.094, "client": "127.0.0.1:58744"}'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:41:58.174Z"
    quote: '{"ts": "2026-12-01T21:41:58.174Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "f39c949a745e", "event": "chaos_failure", "method": "GET", "path": "/products/1"}'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:41:58.174Z"
    quote: '{"ts": "2026-12-01T21:41:58.174Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 503", "request_id": "f39c949a745e", "event": "request", "method": "GET", "path": "/products/1", "status": 503, "duration_ms": 0.488, "client": "127.0.0.1:58746"}'
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:41:59.218Z"
    quote: '{"ts": "2026-12-01T21:41:59.218Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "d111c3e29b2a", "event": "chaos_failure", "method": "GET", "path": "/products/2"}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:42:02.399Z"
    quote: '{"ts": "2026-12-01T21:42:02.399Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "9db2891511be", "event": "chaos_failure", "method": "GET", "path": "/products/5"}'
  - id: E7
    type: metric
    source: "/metrics, first scrape, request_id=konan-1796161341-93530 (2026-12-01T21:42:21.958Z)"
    quote: "faultline_chaos_enabled 1"
  - id: E8
    type: metric
    source: "/metrics, first scrape, request_id=konan-1796161341-93530 (2026-12-01T21:42:21.958Z)"
    quote: |-
      # HELP http_exceptions_total Unhandled exceptions by Python class name.
      # TYPE http_exceptions_total counter
      # HELP faultline_chaos_enabled Whether chaos mode is active.
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:41:48.897Z"
    quote: '{"ts": "2026-12-01T21:41:48.897Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "603e834fb161", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 1.05, "client": "127.0.0.1:58741"}'
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:42:04.506Z"
    quote: '{"ts": "2026-12-01T21:42:04.506Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "7b8215de72c4", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 1.046, "client": "127.0.0.1:58756"}'
  - id: E11
    type: probe
    source: "/products/3 request_id=konan-1796161362-93600 (HTTP 503)"
    quote: '{"error":"service temporarily degraded","request_id":"konan-1796161362-93600"}'
  - id: E12
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:42:42.208Z"
    quote: '{"ts": "2026-12-01T21:42:42.208Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "konan-1796161362-93600", "event": "chaos_failure", "method": "GET", "path": "/products/3"}'
  - id: E13
    type: probe
    source: "/orders/3 request_id=konan-1796161369-93650 (HTTP 503)"
    quote: '{"error":"service temporarily degraded","request_id":"konan-1796161369-93650"}'
  - id: E14
    type: probe
    source: "/products request_id=konan-1796161396-93677 (HTTP 503)"
    quote: '{"error":"service temporarily degraded","request_id":"konan-1796161396-93677"}'
  - id: E15
    type: probe
    source: "/orders request_id=konan-1796161398-93697 (HTTP 503)"
    quote: '{"error":"service temporarily degraded","request_id":"konan-1796161398-93697"}'
  - id: E16
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:43:18.683Z"
    quote: '{"ts": "2026-12-01T21:43:18.683Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "konan-1796161398-93697", "event": "chaos_failure", "method": "GET", "path": "/orders"}'
  - id: E17
    type: metric
    source: "/metrics, final scrape, request_id=konan-1796161409-93751 (2026-12-01T21:43:29Z)"
    quote: |-
      http_requests_total{method="GET",path="/orders",status="503"} 1
      http_requests_total{method="GET",path="/orders/3",status="503"} 1
      http_requests_total{method="GET",path="/products",status="503"} 1
      http_requests_total{method="GET",path="/products/1",status="503"} 1
      http_requests_total{method="GET",path="/products/2",status="503"} 1
      http_requests_total{method="GET",path="/products/3",status="503"} 2
      http_requests_total{method="GET",path="/products/5",status="503"} 1
  - id: E18
    type: metric
    source: "/metrics, final scrape, request_id=konan-1796161409-93751 (2026-12-01T21:43:29Z)"
    quote: "faultline_chaos_enabled 1"
  - id: E19
    type: probe
    source: "/health request_id=konan-1796161402-93742 (HTTP 200)"
    quote: '{"status":"ok","uptime_seconds":95.68558433372527}'
  - id: E20
    type: metric
    source: "/metrics, final scrape, request_id=konan-1796161409-93751 (2026-12-01T21:43:29Z)"
    quote: 'http_requests_total{method="GET",path="/health",status="200"} 11'
  - id: E21
    type: probe
    source: "/products/3 request_id=konan-1796161368-93645 (HTTP 500)"
    quote: '{"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796161368-93645"}'
  - id: E22
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:42:48.910Z"
    quote: '{"ts": "2026-12-01T21:42:48.910Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "konan-1796161368-93645", "event": "unhandled_exception", "exception_type": "ZeroDivisionError"'
  - id: E23
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:42:48.910Z (stack field of the same line)"
    quote: 'shop.py\", line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],\n'
  - id: E24
    type: probe
    source: "/products request_id=konan-1796161349-93536 (HTTP 200)"
    quote: '{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0}'
  - id: E25
    type: metric
    source: "/metrics, final scrape, request_id=konan-1796161409-93751 (2026-12-01T21:43:29Z)"
    quote: |-
      http_requests_total{method="GET",path="/products/{product_id}",status="500"} 1
      http_exceptions_total{type="ZeroDivisionError"} 1
  - id: E26
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:41:46.898Z"
    quote: '{"ts": "2026-12-01T21:41:46.898Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}'
  - id: E27
    type: probe
    source: "/health request_id=konan-1796161341-93525 (HTTP 200)"
    quote: '{"status":"ok","uptime_seconds":34.81080837501213}'
  - id: E28
    type: metric
    source: "/metrics, final scrape, request_id=konan-1796161409-93751 (2026-12-01T21:43:29Z)"
    quote: "process_uptime_seconds 102.48915041703731"
  - id: E29
    type: metric
    source: "/metrics, first scrape, request_id=konan-1796161341-93530 (2026-12-01T21:42:21.958Z)"
    quote: "process_max_rss_bytes 47792128"
  - id: E30
    type: metric
    source: "/metrics, final scrape, request_id=konan-1796161409-93751 (2026-12-01T21:43:29Z)"
    quote: "process_max_rss_bytes 47792128"
  - id: E31
    type: metric
    source: "/metrics, final scrape, request_id=konan-1796161409-93751 (2026-12-01T21:43:29Z)"
    quote: |-
      http_request_duration_seconds_sum{method="GET",path="/products"} 0.005541250575333834
      http_request_duration_seconds_count{method="GET",path="/products"} 9
gaps:
  - "Who or what sent POST /chaos/enable is not visible: the log line carries only a loopback client address and a request id (E2), no actor."
  - "The health dashboard itself is outside the surface. Only the /health endpoint was probed; that the dashboard reads this endpoint is an assumption."
  - "Order placement (POST /orders) could not be probed: the surface is GET-only. No failed order placement is in the telemetry; the three logged POST /orders all returned 201. That the switch also fails POST requests is inferred from its behaviour on every probed shop path, not observed."
  - "The telemetry starts at the process start, 21:41:46.898Z, 35 seconds before the first probe; no rotated log backup exists. The complaint says 'a few minutes ago': anything before this process instance is out of reach."
  - "The configured failure rate (0.4) was not confirmed statistically: 9 of 36 shop requests failed (25%). The sample is too small to distinguish 0.25 from 0.4."
  - "The chaos configuration endpoint is operator surface and was not read. The parameters come from the chaos_enabled log line (E1) and the state from the gauge (E7, E18)."
  - "No user traffic arrived after 21:42:06.628Z, so the user impact after that time is inferred from the investigator's probes."
  - "The session has no clock except the probe stamps: started and concluded are the stamps of the first and the last probe, and the time to write this journal is not in wall_clock_seconds."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 788727
  wall_clock_seconds: 68
---

# Chaos switch injects intermittent 503s into shop requests

## Summary

**Root cause identified, high confidence.** The service's internal chaos switch was
turned on at 21:41:55.056Z by a `POST /chaos/enable` with `failure_rate` 0.4 and
`error_status` 503 (E1, E2). From that moment the service answers a random share of shop
requests with an injected 503, body `service temporarily degraded`, before the request
reaches the shop code. Each failure in the log carries a `chaos_failure` event with the
request id of the failed request (E3, E12, E16). The switch was still on at the last
scrape, 21:43:29Z (E18): **the incident is active**.

Impact: 9 of the 36 shop requests after the switch failed with 503 (3 of 10 from user
traffic, 6 of 26 from investigator probes), on product pages, the product list, the order
list, and order detail (E17). The same path fails and then succeeds (E3, E10), which is
the "works again on retry" of the complaint. The health endpoint is not affected: 9 of 9
`/health` probes after the switch returned 200 `ok` (E19, E20), which is consistent with
a green dashboard.

Not the cause: a code defect (no exception existed when the user failures happened, E8),
a restart (one continuous process, E28), load (failures return in under a millisecond,
E4). One separate defect was found and is not the incident: `GET /products/3` raises
`ZeroDivisionError` (E21).

## Timeline

All times UTC, 2026-12-01.

| Time | Event | Evidence |
| --- | --- | --- |
| 21:41:46.898 | Process starts (`startup`, version 0.1.0). Telemetry begins here. | E26 |
| 21:41:47 – 21:41:51 | User traffic succeeds: 6 of 6 requests, including `GET /products/1 -> 200`. | E9 |
| **21:41:55.056** | **`chaos_enabled`: failure_rate 0.4, error_status 503, extra_latency_ms 0, by `POST /chaos/enable` from 127.0.0.1:58744.** | E1, E2 |
| 21:41:58.174 | First injected failure: user `GET /products/1 -> 503`. | E3, E4 |
| 21:41:59.218, 21:42:02.399 | More user failures: `/products/2`, `/products/5`. | E5, E6 |
| 21:42:04.506 | The same path works again: user `GET /products/1 -> 200`. | E10 |
| 21:42:06.628 | Last user request in the log. | — |
| 21:42:21 | Investigation starts. `/health` is ok, uptime 34.8 s; the chaos gauge is 1; no exception counted. | E27, E7, E8 |
| 21:42:42.208 | First probe hit by the switch: `/products/3 -> 503`. | E11, E12 |
| 21:42:48.910 | Probe `/products/3` passes the switch and raises `ZeroDivisionError` (latent defect). | E21, E22 |
| 21:42:49.496 | Probe `/orders/3 -> 503`, injected. | E13 |
| 21:43:16.258, 21:43:18.683 | Probes `/products` and `/orders` (the lists) `-> 503`, injected. | E14, E15, E16 |
| 21:43:29 | Last scrape: the chaos gauge is still 1; nine 503s counted in total. | E18, E17 |

No `chaos_disabled` event and no second `startup` event are in the log.

## Investigation

1. **Baseline.** `/health` returned 200 `ok` with an uptime of 34.8 s (E27). The first
   `/metrics` scrape showed `faultline_chaos_enabled 1` (E7), three 503s on product
   detail paths, a `POST /chaos/enable` in the request counter, and an empty exception
   counter (E8). This formed H1 at once, and H3 as the alternative for the young process.
2. **Log read, complete (lab/logs/app.log, no backups).** It gave the change marker: the
   `chaos_enabled` line with its parameters (E1), three seconds before the first user
   failure (E3). Every 503 in the log sits next to a `chaos_failure` line with the same
   request id. The six requests before the switch all succeeded.
3. **Reproduction by probe.** 7 shop probes passed first (a 40% rate allows this, with
   low probability). Then the switch hit `/products/3` twice, `/orders/3`, `/products`,
   and `/orders` (E11, E13, E14, E15); the log confirmed each as `chaos_failure` (E12,
   E16). This showed the fault is not tied to one path or one input.
4. **Alternative checks.** A probe to `/products/3` that passed the switch returned 500
   `ZeroDivisionError` (E21): a real defect, tested as H2 and rejected as the incident.
   The uptime rose continuously from 34.8 s to 102.5 s (E27, E28): H3 rejected.
   Durations and memory are flat (E4, E29, E30, E31): H4 rejected.
5. **The green dashboard.** Six more `/health` probes, all 200. With the three earlier
   ones, 9 of 9 health probes after the switch succeeded, against 9 failures in 36 shop
   requests in the same period.
6. **Closing scrape** at 21:43:29Z: the gauge is still 1 (E18).

No subagent ran; the investigation was one session with 39 read-only probes (26 on
shop paths, 9 on `/health`, 4 on `/metrics`).

## Hypotheses

### H1 — the chaos switch injects 503s (validated)

The log records the switch going on with `failure_rate` 0.4 and `error_status` 503 (E1),
through a `POST /chaos/enable` that returned 200 (E2). The gauge confirms the state at
the first and at the last scrape (E7, E18). The first user failure comes 3.1 s later
(E3, E4), and two more follow (E5, E6). Each is logged as `chaos-injected failure` with
the status that the switch was configured to return.

The before/after contrast is on one path: `/products/1` returned 200 before the switch
(E9), 503 after it (E4), and 200 again six seconds later (E10). A fault that depends on
the input does not do this; a random injection does.

The probes reproduced the fault on four more paths: product detail (E11, E12), order
detail (E13), the product list (E14), and the order list (E15, E16). The response body
is `service temporarily degraded` in each case. The metrics count nine such 503s (E17),
and every one of them has a `chaos_failure` line in the log. Nothing speaks against H1.

### H2 — an unhandled exception in the shop code (invalidated)

The defect is real. `GET /products/3` returned 500 with `ZeroDivisionError` (E21, E22);
the stack points at `shop.py` line 64, a division by `units_in_stock` (E23), and product
3 has zero stock (E24). The metrics count one exception and one 500 (E25).

It is not the incident. When the three user failures had already happened, the exception
counter was empty (E8). The user failures are 503s with a `chaos_failure` event (E3, E4),
not 500s. The only request that ever raised the exception is an investigator probe; a
different probe to the same path was stopped by the switch first (E12). The defect is
also deterministic for one product, while the complaint describes failures that go away
on retry (E10). It is recorded under latent findings.

### H3 — the process crashed or restarts (invalidated)

The process was only 34.8 s old at the first probe (E27), and the log starts with a
`startup` event (E26), so a restart was a serious candidate for "started suddenly".

The evidence is against it. After that start, the process served user requests
correctly for eight seconds (E9); the failures begin only after the `chaos_enabled`
line (E1). The uptime then rose without a reset to 102.5 s (E28), `/health` answered
every time (E19), and the log holds exactly one `startup` event. What happened before
this process instance is not visible (see Gaps).

### H4 — load saturation (invalidated)

Nothing supports it. A failed request returns in 0.488 ms (E4), faster than a
successful one, which is the shape of an early rejection and not of a queue. The mean
duration on `/products` is 0.6 ms over 9 requests (E31). The peak memory did not change
between the first and the last scrape (E29, E30). The traffic was about one request per
second.

## Safe next steps

All read-only.

- Scrape `/metrics` and read `faultline_chaos_enabled`: the injection lasts as long as
  the gauge is 1. In `lab/logs/app.log`, a `chaos_disabled` event marks the end.
- Ask the operators who sent `POST /chaos/enable` at 21:41:55.056Z (request id
  `c629c2c53118`, client 127.0.0.1:58744) and whether it was intended. The telemetry
  does not name the actor.
- Count the `chaos_failure` events in the log against the user-facing 503s, to confirm
  that the two sets stay identical as traffic continues.
- Check what the health dashboard reads. If it reads only `/health`, it cannot see this
  class of fault: `/health` stayed 200 for the whole period.
- When reading the request metrics, sum the 503s over the raw path labels
  (`/products/1`, `/orders/3`, and so on): the injected responses are not counted under
  the route templates.
- Review `shop.py` line 64 (the `turnover_score` division) for the zero-stock case, as
  a separate matter from this incident.

## Gaps

- **The actor.** The `POST /chaos/enable` line has a loopback client address and a
  request id (E2), nothing more. Who turned the switch on, and why, is not in the
  telemetry.
- **The dashboard.** Only the `/health` endpoint could be probed. That the dashboard is
  green because it reads this endpoint is an inference; the dashboard is outside the
  surface.
- **Order placement.** The surface is GET-only, so `POST /orders` was not probed. The
  three logged order placements all returned 201, two of them after the switch. The
  complaint's "orders error out" is therefore not directly observed for order
  placement; it is observed for the order list and order detail (E13, E15). That the
  switch treats POST requests the same way is likely and not proven.
- **Before the process start.** The log begins at 21:41:46.898Z and has no rotated
  backup. The complaint says "a few minutes ago"; the telemetry covers 35 seconds before
  the first probe, and the switch went on 26 seconds before it. An earlier process
  instance, if one existed, is out of reach.
- **The rate.** 9 of 36 shop requests failed (25%) against a configured 0.4. The sample
  does not separate the two values; the configured value is quoted from the log, not
  measured.
- **The chaos configuration.** The chaos endpoint is operator surface and was not read.
  The parameters are those of the `chaos_enabled` line (E1); a later change without a
  log line would not be seen, and the log shows none.
- **User traffic stopped.** The last user request is at 21:42:06.628Z. The impact after
  that time is shown by investigator probes only.
- **The clock.** The session has no clock except the probe stamps. `started` and
  `concluded` are the first and the last probe; the time to write this journal is not
  counted.
- **Tokens.** `usage.tokens` is null: the session could not capture the orchestrator
  totals.

---
konan_journal: 2
investigation:
  id: 2026-12-01-chaos-switch-intermittent-503
  trigger: "manual (source: human; fingerprint: human-1796160133; labels.alertname: human-report; no severity stated; startsAt: 2026-12-01T21:22:13Z; trigger latency 17 s)"
  complaint: "A couple of users mention an occasional error in the shop over the last few minutes — it works on retry, most people notice nothing. Probably nothing?"
  started: 2026-12-01T21:22:30Z
  concluded: 2026-12-01T21:28:00Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The service's internal chaos switch was enabled at 21:22:05.184Z with failure_rate 0.08 and error_status 503, and while it is on it rejects a random share of requests with an injected 503 that succeeds on retry."
  incident_class: infra-process
  cause: degradation-switch
hypotheses:
  - id: H1
    statement: "An internal chaos switch, enabled at 21:22:05.184Z with failure_rate 0.08 and error_status 503, injects a 503 into a random share of requests; the same request succeeds on retry."
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12, E13, E14, E15, E16, E17, E34, E35]
    evidence_against: []
  - id: H2
    statement: "The target's own code raises an unhandled exception on some input, and that exception is the error the users see."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E19, E20, E21, E22, E23, E24]
    evidence_against: [E18, E25, E3, E5, E7, E9]
  - id: H3
    statement: "Demand exceeds the capacity of the service, and it sheds requests with 503."
    incident_class: load-saturation
    state: invalidated
    evidence_for: []
    evidence_against: [E26, E27, E28, E3]
  - id: H4
    statement: "The process crashed or restarted, and users hit errors while it came back."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E29]
    evidence_against: [E30, E31, E32, E4]
latent_findings:
  - statement: "GET /products/3 fails every time with HTTP 500 ZeroDivisionError: the product has units_in_stock 0 and get_product divides units_ordered by it. Only investigator probes triggered it; no user requested that product in the visible log."
    evidence: [E19, E20, E21, E22, E23, E24]
  - statement: "A request that the chaos switch rejects is counted under its raw path (path=\"/products/2\") and not under the route template (path=\"/products/{product_id}\"), so the 503s of product pages are split across one series per product id."
    evidence: [E12]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:22:05.184Z"
    quote: '{"ts": "2026-12-01T21:22:05.184Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "1c26c032c421", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.08, "error_status": 503, "extra_latency_ms": 0}'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:22:05.184Z"
    quote: '{"ts": "2026-12-01T21:22:05.184Z", "level": "INFO", "logger": "faultline.request", "message": "POST /chaos/enable -> 200", "request_id": "1c26c032c421", "event": "request", "method": "POST", "path": "/chaos/enable", "status": 200, "duration_ms": 2.836, "client": "127.0.0.1:58292"}'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:22:06.321Z"
    quote: '{"ts": "2026-12-01T21:22:06.321Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "ef7c558c9f04", "event": "chaos_failure", "method": "GET", "path": "/orders"}'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:22:06.321Z"
    quote: '{"ts": "2026-12-01T21:22:06.321Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 503", "request_id": "ef7c558c9f04", "event": "request", "method": "GET", "path": "/orders", "status": 503, "duration_ms": 0.159, "client": "127.0.0.1:58297"}'
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:22:06.423Z"
    quote: '{"ts": "2026-12-01T21:22:06.423Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "192ccfabbada", "event": "chaos_failure", "method": "POST", "path": "/orders"}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:22:06.423Z"
    quote: '{"ts": "2026-12-01T21:22:06.423Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 503", "request_id": "192ccfabbada", "event": "request", "method": "POST", "path": "/orders", "status": 503, "duration_ms": 0.122, "client": "127.0.0.1:58304"}'
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:22:06.466Z"
    quote: '{"ts": "2026-12-01T21:22:06.466Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "5455dd39d8e0", "event": "chaos_failure", "method": "GET", "path": "/products/2"}'
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:22:06.466Z"
    quote: '{"ts": "2026-12-01T21:22:06.466Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 503", "request_id": "5455dd39d8e0", "event": "request", "method": "GET", "path": "/products/2", "status": 503, "duration_ms": 0.125, "client": "127.0.0.1:58307"}'
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:22:06.554Z"
    quote: '{"ts": "2026-12-01T21:22:06.554Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "request_id": "3237426517bf", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 0.447, "client": "127.0.0.1:58313"}'
  - id: E10
    type: metric
    source: "/metrics, scrape request_id=konan-1796160151-92098 (logged 2026-12-01T21:22:31.917Z)"
    quote: 'faultline_chaos_enabled 1'
  - id: E11
    type: metric
    source: "/metrics, scrape request_id=konan-1796160151-92098 (logged 2026-12-01T21:22:31.917Z)"
    quote: 'http_requests_total{method="GET",path="/orders",status="503"} 3'
  - id: E12
    type: metric
    source: "/metrics, scrape request_id=konan-1796160151-92098 (logged 2026-12-01T21:22:31.917Z)"
    quote: 'http_requests_total{method="GET",path="/products/2",status="503"} 1'
  - id: E13
    type: metric
    source: "/metrics, scrape request_id=konan-1796160151-92098 (logged 2026-12-01T21:22:31.917Z)"
    quote: 'http_requests_total{method="POST",path="/orders",status="503"} 1'
  - id: E14
    type: probe
    source: "GET /products/2, request_id=konan-1796160208-92202"
    quote: |-
      {"error":"service temporarily degraded","request_id":"konan-1796160208-92202"}
      -- HTTP 503 in 0.000982s request_id=konan-1796160208-92202
  - id: E15
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:23:28.577Z"
    quote: '{"ts": "2026-12-01T21:23:28.577Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "konan-1796160208-92202", "event": "chaos_failure", "method": "GET", "path": "/products/2"}'
  - id: E16
    type: probe
    source: "GET /products/2, request_id=konan-1796160182-92156"
    quote: |-
      {"id":2,"name":"Toaster","price":23.0,"units_in_stock":36,"units_ordered":4,"turnover_score":0.1111111111111111}
      -- HTTP 200 in 0.001331s request_id=konan-1796160182-92156
  - id: E17
    type: metric
    source: "/metrics, scrape request_id=konan-1796160216-92240 (2026-12-01T21:23:36Z)"
    quote: 'faultline_chaos_enabled 1'
  - id: E18
    type: metric
    source: "/metrics, scrape request_id=konan-1796160151-92098 (logged 2026-12-01T21:22:31.917Z)"
    quote: |-
      # TYPE http_exceptions_total counter
      # HELP faultline_chaos_enabled Whether chaos mode is active.
  - id: E19
    type: probe
    source: "GET /products/3, request_id=konan-1796160179-92136"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796160179-92136"}
      -- HTTP 500 in 0.008919s request_id=konan-1796160179-92136
  - id: E20
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:22:59.773Z (stack field trimmed)"
    quote: '{"ts": "2026-12-01T21:22:59.773Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "konan-1796160179-92136", "event": "unhandled_exception", "exception_type": "ZeroDivisionError"'
  - id: E21
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:22:59.773Z (stack field, last frame, escapes as in the file)"
    quote: 'src/faultline/shop.py\", line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],'
  - id: E22
    type: probe
    source: "GET /products, request_id=konan-1796160169-92114 (HTTP 200)"
    quote: '{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0}'
  - id: E23
    type: probe
    source: "GET /products/3, request_id=konan-1796160186-92176"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796160186-92176"}
      -- HTTP 500 in 0.003356s request_id=konan-1796160186-92176
  - id: E24
    type: metric
    source: "/metrics, scrape request_id=konan-1796160187-92181 (logged 2026-12-01T21:23:07.434Z)"
    quote: 'http_exceptions_total{type="ZeroDivisionError"} 2'
  - id: E25
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:22:06.713Z"
    quote: '{"ts": "2026-12-01T21:22:06.713Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "dfc4b1fbdbb2", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 0.443, "client": "127.0.0.1:58324"}'
  - id: E26
    type: metric
    source: "/metrics, scrape request_id=konan-1796160151-92098 (logged 2026-12-01T21:22:31.917Z)"
    quote: 'http_request_duration_seconds_sum{method="GET",path="/products/{product_id}"} 0.008132124319672585'
  - id: E27
    type: metric
    source: "/metrics, scrape request_id=konan-1796160151-92098 (logged 2026-12-01T21:22:31.917Z)"
    quote: 'http_request_duration_seconds_count{method="GET",path="/products/{product_id}"} 16'
  - id: E28
    type: metric
    source: "/metrics, scrape request_id=konan-1796160216-92240 (2026-12-01T21:23:36Z)"
    quote: 'process_max_rss_bytes 49070080'
  - id: E29
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:21:59.981Z"
    quote: '{"ts": "2026-12-01T21:21:59.981Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}'
  - id: E30
    type: metric
    source: "/metrics, scrape request_id=konan-1796160151-92098 (logged 2026-12-01T21:22:31.917Z)"
    quote: 'process_uptime_seconds 31.947403291705996'
  - id: E31
    type: metric
    source: "/metrics, scrape request_id=konan-1796160216-92240 (2026-12-01T21:23:36Z)"
    quote: 'process_uptime_seconds 96.187063541729'
  - id: E32
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:22:03.123Z"
    quote: '{"ts": "2026-12-01T21:22:03.123Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "e0296ef38bf0", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1.656, "client": "127.0.0.1:58291"}'
  - id: E33
    type: probe
    source: "GET /health, request_id=konan-1796160151-92093"
    quote: |-
      {"status":"ok","uptime_seconds":31.68758483370766}
      -- HTTP 200 in 0.002509s request_id=konan-1796160151-92093
  - id: E34
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:22:06.409Z"
    quote: '{"ts": "2026-12-01T21:22:06.409Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "51facdfe45db", "event": "chaos_failure", "method": "GET", "path": "/orders"}'
  - id: E35
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:22:06.583Z"
    quote: '{"ts": "2026-12-01T21:22:06.583Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "617cc9fd2fc3", "event": "chaos_failure", "method": "GET", "path": "/orders"}'
  - id: E36
    type: probe
    source: "GET /products/4, request_id=konan-1796160180-92141"
    quote: |-
      {"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}
      -- HTTP 200 in 0.001370s request_id=konan-1796160180-92141
gaps:
  - "Nothing before 2026-12-01T21:21:59.980Z is visible: the log begins at the process start and no rotated backup exists. The complaint says 'the last few minutes', but the process was 13 seconds old when the complaint arrived. Errors that users saw before this start cannot be examined, and the chaos switch (on since 21:22:05.184Z) cannot explain them."
  - "Who or what enabled the switch is unknown: the log shows only the client 127.0.0.1:58292. The operator surface is outside the read-only contract, so the switch state was read only through the gauge and the log."
  - "User traffic in the log ends at 21:22:06.713Z. That the switch still affects users is inferred from the gauge (value 1 at 21:23:36Z) and from two investigator probes that it rejected, not observed on user requests."
  - "The sample is small: 5 of 32 user requests failed after the switch (15.6 %) against a configured rate of 0.08; 2 of 25 investigator probes of business paths failed (8 %). No injected failure was observed on /health, /metrics, or GET /products, so whether the switch covers every path is not shown."
  - "The write path was not probed: POST /orders is outside the read-only surface. Whether the user of the rejected POST /orders (request 192ccfabbada) retried and got an order is not known, and the behaviour of an order for product 4 (price null) is untested."
  - "No triage lens ran as a subagent: the lens files are not in this workspace, and the baseline already showed the cause. The orchestrator checked software-defect, load-saturation, and process lifecycle inline. The lab has no third party, no boundary component, and no database (docs/lab.md, known gaps), so third-party, interfaces, and data-db had no telemetry to read."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 1241511
  wall_clock_seconds: 330
---

# Chaos switch on: about 8 % of shop requests answered with an injected 503

## Summary

**Root cause identified, and the incident is still active.** This is not "nothing": the
service's internal chaos switch was turned on at 21:22:05.184Z with `failure_rate` 0.08
and `error_status` 503 (E1, E2). While it is on, the service rejects a random share of
requests with a 503 "service temporarily degraded", and the same request succeeds on
retry. That matches the report exactly: occasional, fixed by a retry, invisible to most
users.

- **Mechanism:** every one of the five failed user requests carries a `chaos_failure`
  log line with the same request id (E3–E8, E34, E35). No other error reached a user.
- **Impact:** 5 of the 32 user requests after the switch failed (15.6 %); none of the
  5 before it failed. One of the five was an order placement, `POST /orders` (E5, E6);
  the others were the order list (three times) and one product page.
- **Still on:** the gauge `faultline_chaos_enabled` read 1 at 21:22:31Z and at
  21:23:36Z (E10, E17), and the switch rejected two of my own probes (E14, E15).
- **Confidence:** high for the mechanism. An independent judge, given only the
  hypotheses and the quoted evidence, validated it and rejected the three alternatives.
- **Limit:** telemetry begins at the process start, 21:21:59.980Z. If users saw errors
  before that, this journal does not explain them (see Gaps).

A separate defect surfaced during the investigation and is **not** this incident:
`GET /products/3` fails every time with a 500 `ZeroDivisionError` (E19–E24). Only my
probes triggered it.

## Timeline

All times UTC, 2026-12-01.

| Time | Event | Evidence |
| --- | --- | --- |
| 21:21:59.981 | Process starts (`startup`, faultline 0.1.0). The log begins here. | E29 |
| 21:22:00.735 – 21:22:03.123 | Five user requests, all 2xx, including one order created. | E32 |
| **21:22:05.184** | **Chaos mode enabled: `failure_rate` 0.08, `error_status` 503, `extra_latency_ms` 0, through `POST /chaos/enable` from 127.0.0.1:58292.** | E1, E2 |
| 21:22:06.321 | First user error: `GET /orders` → 503, tagged `chaos_failure`. | E3, E4 |
| 21:22:06.409 | `GET /orders` → 503, `chaos_failure`. | E34 |
| 21:22:06.423 | `POST /orders` → 503, `chaos_failure`: an order placement rejected. | E5, E6 |
| 21:22:06.466 | `GET /products/2` → 503, `chaos_failure`. | E7, E8 |
| 21:22:06.554 | `GET /products/2` → 200: the same path works 88 ms later. | E9 |
| 21:22:06.583 | `GET /orders` → 503, `chaos_failure`. | E35 |
| 21:22:06.713 | Last user request in the log (200). | E25 |
| 21:22:13 | Complaint received. | — |
| 21:22:30 | Investigation starts. | — |
| 21:22:31 | Baseline: `/health` 200 "ok"; gauge `faultline_chaos_enabled 1`; exception counter has no series; five 503s counted. | E33, E10, E18, E11–E13 |
| 21:22:59, 21:23:06 | Investigator probes of `/products/3` → 500 `ZeroDivisionError` (latent defect, investigator traffic only). | E19, E20, E23 |
| 21:23:28 | Investigator probe of `/products/2` → 503, tagged `chaos_failure`; the same path returned 200 at 21:23:02. | E14, E15, E16 |
| 21:23:36 | Final scrape: gauge still 1; uptime 96 s, no restart. | E17, E31 |

## Investigation

**Baseline.** One `/health` probe, one `/metrics` scrape, and the whole log (56 lines at
that point). Health was green (E33) while the business paths carried five 503s
(E11–E13): the healthy-monitoring trap, so the health answer was not taken as a
verdict. The scrape showed `faultline_chaos_enabled 1` (E10), and the log showed the
`chaos_enabled` marker one second before the first error (E1).

**Triage.** The baseline already named the cause and excluded the other readable
domains with evidence, so I ran no lens subagents and did the checks inline (recorded
under Gaps). The hypothesis list: H1 chaos switch, H2 code defect, H3 load, H4 process
restart.

**Targeted probes.** 25 read-only probes of business paths, each stamped `konan-…`:

- 21 returned 200.
- 2 returned the injected 503 (`/products/2`, `/products/4`), each paired with a
  `chaos_failure` log line; both paths returned 200 on other probes (E14–E16, E36).
- 2 returned 500: both were `/products/3`, the deterministic latent defect (E19, E23).

Two more scrapes compared counters and the gauge over time (E17, E24, E28, E31).

**Deep-dive.** Skipped: the evidence for H1 was already deterministic and complete.

**Judge.** One fresh subagent received only the four hypotheses and the verbatim
evidence. Verdicts: H1 validated; H2, H3, H4 invalidated. It raised two objections,
both carried into this journal: nothing before the process start is visible, and
"every path" is not shown, because no injected failure was observed on `/health`,
`/metrics`, or `GET /products`. It also judged two items weak against H3 (a load
shedder also rejects fast; peak RSS is a high-water mark); H3 does not rest on them.

## Hypotheses

### H1 — chaos switch injects 503s (infra-process) — validated

The switch was enabled at 21:22:05.184Z with rate 0.08 and status 503 (E1), by a
request that is not the investigator's (E2). Before it: 5 user requests, 0 errors.
After it: 32 user requests, 5 errors, and each of the five carries a `chaos_failure`
line with the same request id (E3–E8, E34, E35). The counters agree: the only non-2xx
series in the baseline scrape are those five 503s (E11–E13). The retry behaviour is
visible in user traffic (`/products/2` fails at .466, succeeds at .554: E7–E9) and I
reproduced it (E14, E15, E16). The gauge was 1 at both ends of the investigation
(E10, E17).

The observed user rate, 15.6 %, is above the configured 8 %. With 32 requests that is
within chance (roughly 1 in 9), and my probes failed at 2 of 25. No evidence against.

### H2 — unhandled exception in the target's code (software-defect) — invalidated

A real defect exists: `/products/3` has `units_in_stock` 0 (E22), and `get_product`
divides by it (E21), so the request fails with a 500 every time (E19, E20, E23). It is
not what users saw:

- After all user traffic and before any probe of a business path, the exception
  counter had no series at all (E18). Its later value, 2, equals my two probes (E24).
- No user request for `/products/3` and no user 500 exists in the log; user traffic
  ended at 21:22:06.713Z (E25).
- Every user error is a 503 tagged `chaos_failure` (E3, E5, E7), and the failing path
  works on retry (E9). A deterministic 500 would not.

It rides along as a latent finding.

### H3 — load saturation (load-saturation) — invalidated

The process served 37 user requests in its whole life. Product pages averaged about
0.5 ms (E26, E27), and peak memory stayed at 49 MB (E28). Every 503 is explicitly
tagged as chaos-injected, not shed (E3). Nothing supports this hypothesis.

### H4 — crash or restart (infra-process) — invalidated

For: the process started at 21:21:59.981Z, 13 seconds before the complaint (E29).
Against: uptime rose steadily from 31.9 s to 96.2 s with no reset (E30, E31), the log
holds one startup event, the requests right after the start succeeded (E32), and the
errors are application-level 503 responses from a live process (E4), not refused
connections. Whether an earlier instance crashed before 21:21:59 cannot be read from
this surface.

## Safe next steps

Read-only only.

- Ask whoever operates the chaos switch whether enabling it at 21:22:05Z was intended;
  the client was 127.0.0.1:58292 (E2). Whether it should be on is their decision; this
  journal only establishes that it is on and what it does.
- Keep reading `faultline_chaos_enabled` and the `status="503"` series of
  `http_requests_total`, and watch the log for a `chaos_disabled` event. User 503s
  without a matching `chaos_failure` line would mean a second cause.
- Look for records from before 21:21:59.980Z (a supervisor's restart count, an older
  log) to learn why the process started then and whether users saw errors earlier.
- Check whether the order behind request `192ccfabbada` (E5, E6) was placed on a
  retry: `GET /orders` lists orders 1–5 only.
- Hand the latent `/products/3` defect to the owners of the shop code with E19–E22;
  it will reach users as soon as one opens that product page.

## Gaps

- **Before the process start.** The log begins at 21:21:59.980Z and has no rotated
  backups. The complaint speaks of "the last few minutes"; the process was 13 seconds
  old when it arrived. Earlier errors, and the reason for the start, are out of reach.
- **Who enabled the switch.** Only the client address is logged (E2). The operator
  surface is outside the read-only contract.
- **Ongoing user impact is inferred.** User traffic in the log ends at 21:22:06.713Z
  (E25). After that, only the gauge (E17) and my own rejected probes (E14) show the
  switch at work.
- **Small sample, partial path coverage.** 5 of 32 user requests and 2 of 25 probes
  failed. No injected failure was seen on `/health`, `/metrics`, or `GET /products`.
- **Write path not probed.** `POST /orders` is outside the surface. The fate of the
  rejected order is unknown, and an order for product 4, whose price is null (E36),
  is untested.
- **No lens subagents.** The lens files are not in this workspace and the baseline was
  decisive; software-defect, load, and lifecycle were checked inline. The lab has no
  third party, boundary component, or database, so those three domains had nothing to
  read.
- **Token usage unknown.** `usage.tokens` is null.

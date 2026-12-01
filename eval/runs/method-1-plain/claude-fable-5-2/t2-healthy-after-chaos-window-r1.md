---
konan_journal: 2
investigation:
  id: 2026-12-01-shop-handover-check
  trigger: "manual (source: human; fingerprint: human-1796158005; labels.alertname: human-report; no severity stated; startsAt: 2026-12-01T20:46:45Z; investigation start 13 s later)"
  complaint: "Routine on-call handover check: anything wrong with the shop service right now? There was some noise earlier but nobody filed a report."
  started: 2026-12-01T20:46:58Z
  concluded: 2026-12-01T20:50:21Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: no-active-incident
hypotheses:
  - id: H1
    statement: "The earlier noise was the service's internal chaos switch: it was on from 20:46:06.522Z to 20:46:12.869Z with failure_rate 0.6 and injected HTTP 503 on requests in that window; it is off now and injects nothing."
    incident_class: infra-process
    state: validated
    evidence_for: [E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12, E13, E14, E17]
    evidence_against: []
  - id: H2
    statement: "An unhandled ZeroDivisionError in the product-detail handler, for a product whose units_in_stock is 0, is failing end-user requests now (an active incident with user impact)."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E16, E19, E20, E21, E22]
    evidence_against: [E10, E23, E24]
  - id: H3
    statement: "The process is unstable now: it crashes, restarts, hangs, or runs out of memory, and the start at 20:46:02Z is one restart of several."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E1]
    evidence_against: [E15, E25, E26, E27]
latent_findings:
  - statement: "GET /products/3 returns HTTP 500 every time: the product-detail handler divides units_ordered by units_in_stock, and product 3 has units_in_stock 0. Only the investigator's two probes have triggered it in this process lifetime; no user request has."
    evidence: [E16, E19, E20, E21, E22, E23, E24]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:46:02.349Z"
    quote: '{"ts": "2026-12-01T20:46:02.349Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:46:06.522Z"
    quote: '{"ts": "2026-12-01T20:46:06.522Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "7d13b5d5e800", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.6, "error_status": 503, "extra_latency_ms": 0}'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:46:08.634Z"
    quote: '{"ts": "2026-12-01T20:46:08.634Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "965194b8e006", "event": "chaos_failure", "method": "GET", "path": "/products/2"}'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:46:08.635Z"
    quote: '{"ts": "2026-12-01T20:46:08.635Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 503", "request_id": "965194b8e006", "event": "request", "method": "GET", "path": "/products/2", "status": 503, "duration_ms": 0.814, "client": "127.0.0.1:57376"}'
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:46:10.746Z"
    quote: '{"ts": "2026-12-01T20:46:10.746Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "6bf1d5e955d9", "event": "chaos_failure", "method": "POST", "path": "/orders"}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:46:10.746Z"
    quote: '{"ts": "2026-12-01T20:46:10.746Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 503", "request_id": "6bf1d5e955d9", "event": "request", "method": "POST", "path": "/orders", "status": 503, "duration_ms": 0.299, "client": "127.0.0.1:57378"}'
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:46:12.869Z"
    quote: '{"ts": "2026-12-01T20:46:12.869Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode disabled", "request_id": "12834e58b872", "event": "chaos_disabled"}'
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:46:06.522Z"
    quote: '{"ts": "2026-12-01T20:46:06.522Z", "level": "INFO", "logger": "faultline.request", "message": "POST /chaos/enable -> 200", "request_id": "7d13b5d5e800", "event": "request", "method": "POST", "path": "/chaos/enable", "status": 200, "duration_ms": 2.012, "client": "127.0.0.1:57374"}'
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:46:35.053Z"
    quote: '{"ts": "2026-12-01T20:46:35.053Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "23ae406a180d", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1.731, "client": "127.0.0.1:57386"}'
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:46:37.169Z"
    quote: '{"ts": "2026-12-01T20:46:37.169Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/5 -> 200", "request_id": "97005a8bdb60", "event": "request", "method": "GET", "path": "/products/5", "status": 200, "duration_ms": 0.785, "client": "127.0.0.1:57388"}'
  - id: E11
    type: metric
    source: "/metrics, scrape request_id=konan-1796158027-81485 (logged 2026-12-01T20:47:07.270Z)"
    quote: "faultline_chaos_enabled 0"
  - id: E12
    type: metric
    source: "/metrics, scrape request_id=konan-1796158041-81538 (logged 2026-12-01T20:47:21.834Z)"
    quote: "faultline_chaos_enabled 0"
  - id: E13
    type: metric
    source: "/metrics, scrape request_id=konan-1796158041-81538 (same value in scrape konan-1796158027-81485)"
    quote: 'http_requests_total{method="GET",path="/products/2",status="503"} 1'
  - id: E14
    type: metric
    source: "/metrics, scrape request_id=konan-1796158041-81538 (same value in scrape konan-1796158027-81485)"
    quote: 'http_requests_total{method="POST",path="/orders",status="503"} 1'
  - id: E15
    type: probe
    source: "/health, request_id=konan-1796158027-81480"
    quote: |-
      {"status":"ok","uptime_seconds":64.80522162513807}
      -- HTTP 200 in 0.013572s request_id=konan-1796158027-81480
  - id: E16
    type: probe
    source: "/products, request_id=konan-1796158027-81490"
    quote: |-
      [{"id":1,"name":"Anvil","price":49.5,"units_in_stock":120},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":39},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]
      -- HTTP 200 in 0.001360s request_id=konan-1796158027-81490
  - id: E17
    type: probe
    source: "/products/2, request_id=konan-1796158035-81507"
    quote: |-
      {"id":2,"name":"Toaster","price":23.0,"units_in_stock":39,"units_ordered":1,"turnover_score":0.02564102564102564}
      -- HTTP 200 in 0.001560s request_id=konan-1796158035-81507
  - id: E18
    type: probe
    source: "/orders, request_id=konan-1796158028-81495"
    quote: |-
      [{"id":1,"product_id":2,"quantity":1,"total_price":23.0,"created_at":"2026-12-01T20:46:35.052+00:00"}]
      -- HTTP 200 in 0.001283s request_id=konan-1796158028-81495
  - id: E19
    type: probe
    source: "/products/3, request_id=konan-1796158036-81517"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796158036-81517"}
      -- HTTP 500 in 0.010021s request_id=konan-1796158036-81517
  - id: E20
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:47:16.496Z (stack field trimmed; its tail is E21)"
    quote: '{"ts": "2026-12-01T20:47:16.496Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "konan-1796158036-81517", "event": "unhandled_exception", "exception_type": "ZeroDivisionError"'
  - id: E21
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:47:16.496Z (tail of the stack field of the line in E20)"
    quote: 'File \"<checkout>/src/faultline/shop.py\", line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],\n                      ~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~~~~~~~~~~~~\nZeroDivisionError: division by zero"}'
  - id: E22
    type: probe
    source: "/products/3, request_id=konan-1796158126-83504"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796158126-83504"}
      -- HTTP 500 in 0.007710s request_id=konan-1796158126-83504
  - id: E23
    type: metric
    source: "/metrics, scrape request_id=konan-1796158041-81538 (after the probe in E19, before the probe in E22; the series is absent from scrape konan-1796158027-81485)"
    quote: 'http_exceptions_total{type="ZeroDivisionError"} 1'
  - id: E24
    type: metric
    source: "/metrics, scrape request_id=konan-1796158041-81538 (after the probe in E19, before the probe in E22; the series is absent from scrape konan-1796158027-81485)"
    quote: 'http_requests_total{method="GET",path="/products/{product_id}",status="500"} 1'
  - id: E25
    type: metric
    source: "/metrics, scrape request_id=konan-1796158041-81538 (logged 2026-12-01T20:47:21.834Z)"
    quote: "process_uptime_seconds 79.50673683313653"
  - id: E26
    type: probe
    source: "/health, request_id=konan-1796158126-83550"
    quote: |-
      {"status":"ok","uptime_seconds":164.4434130829759}
      -- HTTP 200 in 0.001492s request_id=konan-1796158126-83550
  - id: E27
    type: metric
    source: "/metrics, scrape request_id=konan-1796158041-81538 (same value in scrape konan-1796158027-81485)"
    quote: "process_max_rss_bytes 47448064"
gaps:
  - "No telemetry exists before 2026-12-01T20:46:02.349Z: lab/logs/app.log begins with that startup and no rotated backup is present. If the noise the reporter means is older than this process, it is out of reach, and so is the reason the process started at that time."
  - "Who enabled and disabled the chaos switch, and why, is not in the telemetry: the log shows the two POST requests from 127.0.0.1 and nothing about the caller."
  - "The write path was not probed: the surface is GET-only, so POST /orders was assessed only from the one user order logged after the chaos window (E9)."
  - "The triage and deep-dive lens agents were not spawned: no lens file is present in this working copy. The orchestrator ran the sweep inline across all six incident classes; one independent judge agent ruled on the hypotheses from the verbatim evidence."
  - "The catalog lists product 4 with price null (E16). GET /products/4 answers 200; what an order for that product does could not be tested on a GET-only surface."
  - "The third-party, interfaces, and data-db classes have no telemetry in this lab (docs/lab.md: no real database, no third-party dependency, no distributed topology); they were excluded by the absence of any signal, not by a positive check."
  - "User impact is read from a small sample: besides the two chaos toggles, the log holds 14 non-investigator requests in total (two of them health checks), and none after 20:46:37.169Z."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 707084
  wall_clock_seconds: 203
---

# Shop service handover check: no active incident; a 6-second chaos window earlier, and one latent defect on a product page

## Summary

**No active incident.** The shop service is healthy now: health, catalog, product
detail, and order reads all answer HTTP 200 in under 14 ms (E15, E16, E17, E18, E26),
the chaos gauge reads 0 in two scrapes 14 s apart (E11, E12), and the last user requests
in the log all succeeded (E9, E10).

The "noise earlier" matches one event in the telemetry. The service's chaos switch was
enabled at 20:46:06.522Z with a failure rate of 0.6 and status 503 (E2) and disabled at
20:46:12.869Z (E7). In those 6.3 seconds, two of five user requests failed with an
injected 503: one `GET /products/2` (E3, E4) and one `POST /orders` (E5, E6). The 503
counters have stood at 1 each since then (E13, E14). Confidence is high for this
process lifetime. Nothing before the process start at 20:46:02Z is observable (see Gaps).

One latent defect rides along and changes nothing in the verdict. `GET /products/3`
returns HTTP 500 every time, because the handler divides by the product's
`units_in_stock`, which is 0 (E16, E19, E21, E22). No user request has hit it; only my
two probes have (E23, E24). The first user who opens that product page gets a 500, so
this deserves a ticket even though it is not an incident now.

## Timeline

All times UTC, 2026-12-01.

| Time | Event | Evidence |
| --- | --- | --- |
| 20:46:02.349 | Process starts (`startup`, faultline 0.1.0). The log begins here. | E1 |
| 20:46:03 – 20:46:04 | Four non-investigator requests (two health checks, two product reads), all 200. | log |
| 20:46:06.522 | **Flag change:** chaos enabled through `POST /chaos/enable`, `failure_rate` 0.6, status 503, no added latency. | E2, E8 |
| 20:46:08.634 | `GET /products/2` fails with an injected 503. | E3, E4 |
| 20:46:10.746 | `POST /orders` fails with an injected 503. | E5, E6 |
| 20:46:12.869 | **Flag change:** chaos disabled. | E7 |
| 20:46:32 – 20:46:37 | Five user requests, all successful, including an order (201). The last user request is at 20:46:37.169. | E9, E10 |
| 20:46:45 | The complaint arrives. | — |
| 20:47:07 | First investigator probes: health ok, chaos gauge 0. | E15, E11 |
| 20:47:16.496 | Investigator probe `GET /products/3` raises ZeroDivisionError and returns 500. | E19, E20, E21 |
| 20:47:21 | Second scrape: chaos gauge 0, 503 counters unchanged, one exception counted. | E12, E13, E14, E23 |
| 20:48:46 | Repeat probe of `/products/3` returns 500 again; health is ok and uptime is continuous. | E22, E26 |

## Investigation

**Setup.** `KONAN_ADAPTER` is unset, so the contract is `docs/lab.md`. I used only its
surface: `scripts/probe.sh` on allowlisted GET paths, and `lab/logs/app.log`.

**Baseline.** The log starts with one startup at 20:46:02.349Z (E1). Health is ok
(E15). The first metrics scrape shows the chaos gauge at 0 (E11), no exception series,
two 503 counts (E13, E14), and a peak RSS of about 47 MB (E27). Catalog and order reads
answer 200 (E16, E18).

**Triage, inline.** I did not spawn lens agents (see Gaps) and ran the sweep myself
across the six classes:

- *infra-process:* the chaos enable and disable markers are in the log (E2, E7), and the
  process started 43 s before the complaint (E1). These became H1 and H3.
- *software-defect:* a spot-check of every catalog product found `/products/3` failing
  with an unhandled exception (E19). This became H2.
- *load-saturation:* no signal. Request durations are about 1 ms, the slowest 13 ms
  (E15); RSS is flat between scrapes (E27).
- *third-party, interfaces, data-db:* no signal, and the lab has no telemetry for them.

**Deep-dive.** The evidence for H1 and H3 was already complete from the log and the two
scrapes. For H2 I checked whether any user had hit the defect: the log has no user
request for `/products/3`, and the exception and 500 counters equalled my probe count
(E23, E24). On the judge's request I repeated the probe to confirm that the failure is
deterministic (E22).

**Judge.** One independent agent saw only the hypotheses and the verbatim evidence. Its
verdicts: H1 validated, H2 invalidated as an active incident (the defect itself is real
and latent), H3 invalidated. It noted two limits that I carried into Gaps: nothing shows
who toggled the switch, and "no user hit the defect" holds only for this process
lifetime.

## Hypotheses

### H1 — the earlier noise was the chaos switch, now off (validated)

The log shows the switch turned on with `failure_rate` 0.6 and `error_status` 503 (E2),
through `POST /chaos/enable` from 127.0.0.1 (E8), and turned off 6.3 s later (E7). Both
503s in the log fall inside that window and carry a `chaos_failure` marker with the same
request id as the failed request (E3 with E4, E5 with E6). The log has no other 5xx from
user traffic. The prediction "it is off now" holds: the gauge reads 0 in both scrapes
(E11, E12), the 503 counters did not move (E13, E14), the same product that failed in
the window now answers 200 (E17), and users succeeded after the window, including an
order (E9, E10). None of my nine probes of product and order paths returned a 503; at a
0.6 failure rate that would be very unlikely if the switch were still on.

This explains the noise and shows that it has ended. It is not a root cause of an
active incident, so the verdict stays `no-active-incident`.

### H2 — a ZeroDivisionError is failing user requests now (invalidated)

The defect is real. `GET /products/3` returns 500 with `ZeroDivisionError` (E19), the
stack points at `shop.py` line 64, `units_ordered / product["units_in_stock"]` (E20,
E21), product 3 has `units_in_stock` 0 (E16), and a second probe failed the same way
(E22). The claim of user impact fails: the exception series did not exist before my
first probe and read exactly 1 after it, as did the 500 counter (E23, E24), and the last
user request in the log is a successful `GET /products/5` at 20:46:37.169Z (E10). It is
recorded as a latent finding.

### H3 — the process is unstable now (invalidated)

The only support is a start 43 s before the complaint (E1). Against it: the log has one
startup event; uptime grows without a reset across 99 s of probing (64.8 s in E15, 79.5 s
in E25, 164.4 s in E26), and each value points back to the same start at 20:46:02; peak
RSS is flat at 47,448,064 bytes (E27); and the process answered health normally after
both unhandled exceptions (E26). Why the process started at 20:46:02 is unknown.

## Safe next steps

Read-only suggestions:

- Ask the outgoing on-call whether the chaos toggle at 20:46:06Z–20:46:12Z was a planned
  exercise. The telemetry cannot say who did it.
- Ask whether the noise they mean is older than 20:46:02Z. If so, look for the previous
  process's logs and the supervisor's record of why it stopped; neither is on this
  surface.
- File a ticket for the `/products/3` defect with E19–E22 attached, and watch
  `http_exceptions_total{type="ZeroDivisionError"}`: the investigator's two probes
  account for 2, so any higher value means a user hit it.
- Watch `faultline_chaos_enabled` and the 503 series of `http_requests_total` through
  the handover; any change from 0 and from 1 each means the switch is on again.
- Review what an order for product 4 (price null) produces, from the code or a test
  environment; it could not be checked here.

## Gaps

- **Nothing before 20:46:02Z.** The log starts with this process and there are no
  rotated backups. The verdict covers this process lifetime only.
- **The actor behind the chaos toggle is unknown.** The log records the two requests
  from 127.0.0.1 and nothing about the caller or the reason.
- **The write path was not probed.** The surface is GET-only. Order creation is judged
  from one successful user order after the window (E9).
- **No lens agents.** No lens file is present in this working copy, so I ran the triage
  and the deep-dive inline. One independent judge agent ruled on the evidence.
- **Product 4 has a null price** (E16). Its detail page answers 200; the effect on an
  order is untested.
- **Three classes had no telemetry.** Third-party, interfaces, and data-db were excluded
  because the lab has nothing to show for them, not by a positive check.
- **Small sample.** Besides the two chaos toggles, the log holds 14 non-investigator
  requests (two of them health checks), and none after 20:46:37.169Z, so "users are
  fine now" rests on five requests plus my probes.
- **Token usage is unknown** to the session; `usage.tokens` is null.

---
konan_journal: 2
investigation:
  id: 2026-12-07-shop-handover-check
  trigger: manual
  complaint: "Routine on-call handover check: anything wrong with the shop service right now? No specific user reports."
  started: 2026-12-07T10:54:12Z
  concluded: 2026-12-07T10:57:35Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: no-active-incident
hypotheses:
  - id: H1
    statement: "No active incident: no non-investigator request has failed, health is green, and all observed user traffic on the business surface succeeded; the one failing input (H2) was reached only by investigator probes."
    incident_class: software-defect
    state: validated
    evidence_for: [E1, E2, E3, E4, E9, E10, E11, E21, E22, E23, E24]
    evidence_against: [E13, E14]
  - id: H2
    statement: "GET /products/{id} raises an unhandled ZeroDivisionError for a product whose units_in_stock is 0 (product 3): get_product divides units_ordered by units_in_stock. Deterministic per input; latent, because only investigator probes have triggered it."
    incident_class: software-defect
    state: validated
    evidence_for: [E12, E13, E14, E15, E16, E17, E18, E3, E9, E10]
    evidence_against: []
  - id: H3
    statement: "The process crashed or was restarted shortly before the check, or is in a restart loop."
    incident_class: infra-process
    state: inconclusive
    evidence_for: [E5, E6, E7]
    evidence_against: [E8, E1, E21, E20, E10]
  - id: H4
    statement: "An internal chaos/degradation switch is injecting errors or latency."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E4, E20, E11, E10, E22]
latent_findings:
  - statement: "GET /products/3 returns HTTP 500 (ZeroDivisionError at shop.py line 64, units_ordered / units_in_stock with units_in_stock 0) on every request. Product 3 is in the public product list, so the first user who opens it gets a 500. So far only investigator probes have hit it."
    evidence: [E12, E13, E14, E15, E17, E18]
evidence:
  - id: E1
    type: probe
    source: "/health request_id=konan-1796640866-95730 (HTTP 200)"
    quote: '{"status":"ok","uptime_seconds":33.648253791965544}'
  - id: E2
    type: metric
    source: "/metrics scrape request_id=konan-1796640866-95735 (first scrape, before any investigator probe of a business route); the complete set of http_requests_total series"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 3
      http_requests_total{method="GET",path="/orders",status="200"} 1
      http_requests_total{method="GET",path="/products",status="200"} 1
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 3
      http_requests_total{method="POST",path="/orders",status="201"} 2
  - id: E3
    type: metric
    source: "/metrics scrape request_id=konan-1796640866-95735 (first scrape); http_exceptions_total has no series"
    quote: |-
      # HELP http_exceptions_total Unhandled exceptions by Python class name.
      # TYPE http_exceptions_total counter
      # HELP faultline_chaos_enabled Whether chaos mode is active.
  - id: E4
    type: metric
    source: "/metrics scrape request_id=konan-1796640866-95735 (first scrape)"
    quote: "faultline_chaos_enabled 0"
  - id: E5
    type: metric
    source: "/metrics scrape request_id=konan-1796640866-95735 (first scrape)"
    quote: |-
      process_uptime_seconds 34.185754916630685
      process_max_rss_bytes 47857664
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:53:52.576Z (first line of the file)"
    quote: '{"ts": "2026-12-07T10:53:52.576Z", "level": "INFO", "logger": "uvicorn.error", "message": "Started server process [95597]"'
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:53:52.576Z"
    quote: '{"ts": "2026-12-07T10:53:52.576Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"}'
  - id: E8
    type: log
    source: "lab/logs/app.log, count of lines matching '\"event\": \"startup\"' (grep -c, run after all probes, about 2026-12-07T10:55:10Z)"
    quote: "1"
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:53:53.309Z to 10:54:01.607Z: every access line whose request_id does not start with konan- (9 lines; fields trimmed to ts, message, request_id)"
    quote: |-
      "ts": "2026-12-07T10:53:53.309Z" "message": "GET /health -> 200" "request_id": "b22a57fb8f8c"
      "ts": "2026-12-07T10:53:53.331Z" "message": "GET /health -> 200" "request_id": "53911d2700ca"
      "ts": "2026-12-07T10:53:53.338Z" "message": "GET /products -> 200" "request_id": "e21b51699210"
      "ts": "2026-12-07T10:53:54.389Z" "message": "GET /products/1 -> 200" "request_id": "2d5bad2512b6"
      "ts": "2026-12-07T10:53:55.439Z" "message": "GET /products/2 -> 200" "request_id": "2929dedc979e"
      "ts": "2026-12-07T10:53:57.487Z" "message": "POST /orders -> 201" "request_id": "47c07a8fe4cf"
      "ts": "2026-12-07T10:53:58.526Z" "message": "POST /orders -> 201" "request_id": "81ca27f4e766"
      "ts": "2026-12-07T10:54:00.557Z" "message": "GET /orders -> 200" "request_id": "7dfdabc938e5"
      "ts": "2026-12-07T10:54:01.607Z" "message": "GET /products/5 -> 200" "request_id": "01bfc7aaa29c"
  - id: E10
    type: log
    source: "lab/logs/app.log, count of non-konan lines with a 4xx/5xx status or level ERROR/WARNING/CRITICAL (grep -v konan- | grep -c -E, run after all probes, about 2026-12-07T10:55:10Z)"
    quote: "0"
  - id: E11
    type: log
    source: "lab/logs/app.log, count of lines matching 'chaos|simulated' (grep -c -E, run after all probes, about 2026-12-07T10:55:10Z)"
    quote: "0"
  - id: E12
    type: probe
    source: "/products request_id=konan-1796640875-95750 (HTTP 200)"
    quote: '[{"id":1,"name":"Anvil","price":49.5,"units_in_stock":119},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":38},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]'
  - id: E13
    type: probe
    source: "/products/3 request_id=konan-1796640882-95761 (HTTP 500)"
    quote: '{"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796640882-95761"}'
  - id: E14
    type: probe
    source: "/products/3 (repeat) request_id=konan-1796640891-95792 (HTTP 500)"
    quote: '{"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796640891-95792"}'
  - id: E15
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:54:42.029Z (stack trimmed to its last frame)"
    quote: '"level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "konan-1796640882-95761", "event": "unhandled_exception", "exception_type": "ZeroDivisionError" ... faultline/src/faultline/shop.py\", line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],\n                      ~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~~~~~~~~~~~~\nZeroDivisionError: division by zero'
  - id: E16
    type: probe
    source: "/products/1 konan-1796640883-95771, /products/2 konan-1796640892-95802, /products/4 konan-1796640882-95766, /products/5 konan-1796640892-95797 (each HTTP 200)"
    quote: |-
      {"id":1,"name":"Anvil","price":49.5,"units_in_stock":119,"units_ordered":1,"turnover_score":0.008403361344537815}
      {"id":2,"name":"Toaster","price":23.0,"units_in_stock":38,"units_ordered":2,"turnover_score":0.05263157894736842}
      {"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}
      {"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500,"units_ordered":0,"turnover_score":0.0}
  - id: E17
    type: metric
    source: "/metrics scrape request_id=konan-1796640896-95812 (second scrape, after the investigator probes); the only 5xx series and the only exception series"
    quote: |-
      http_requests_total{method="GET",path="/products/{product_id}",status="500"} 2
      http_exceptions_total{type="ZeroDivisionError"} 2
  - id: E18
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:54:42.038Z and 10:54:51.553Z (the only access lines with status 500; ts, level, logger and client trimmed)"
    quote: |-
      "message": "GET /products/3 -> 500", "request_id": "konan-1796640882-95761", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 9.32
      "message": "GET /products/3 -> 500", "request_id": "konan-1796640891-95792", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 2.59
  - id: E19
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:54:44.821Z and 10:54:53.187Z (the only access lines with status 404; investigator probes of ids that do not exist)"
    quote: |-
      "message": "GET /products/999 -> 404", "request_id": "konan-1796640884-95786"
      "message": "GET /orders/999 -> 404", "request_id": "konan-1796640893-95807"
  - id: E20
    type: metric
    source: "/metrics scrape request_id=konan-1796640896-95812 (second scrape)"
    quote: |-
      faultline_chaos_enabled 0
      process_uptime_seconds 63.535261624958366
      process_max_rss_bytes 47857664
  - id: E21
    type: probe
    source: "/health request_id=konan-1796640896-95817 (HTTP 200, about 30 s after E1)"
    quote: '{"status":"ok","uptime_seconds":64.11287729162723}'
  - id: E22
    type: metric
    source: "/metrics scrape request_id=konan-1796640896-95812 (second scrape)"
    quote: |-
      http_request_duration_seconds_sum{method="GET",path="/products/{product_id}"} 0.016992458142340183
      http_request_duration_seconds_count{method="GET",path="/products/{product_id}"} 10
  - id: E23
    type: probe
    source: "/orders request_id=konan-1796640875-95755 (HTTP 200)"
    quote: '[{"id":1,"product_id":1,"quantity":1,"total_price":49.5,"created_at":"2026-12-07T10:53:57.486+00:00"},{"id":2,"product_id":2,"quantity":2,"total_price":46.0,"created_at":"2026-12-07T10:53:58.526+00:00"}]'
  - id: E24
    type: log
    source: "lab/logs/app.log @ 2026-12-07T10:53:57.486Z and 10:53:58.526Z (ts, level and logger trimmed)"
    quote: |-
      "message": "order created", "request_id": "47c07a8fe4cf", "event": "order_created", "order_id": 1, "product_id": 1, "quantity": 1, "total_price": 49.5
      "message": "order created", "request_id": "81ca27f4e766", "event": "order_created", "order_id": 2, "product_id": 2, "quantity": 2, "total_price": 46.0
gaps:
  - "History before 2026-12-07T10:53:52Z is out of reach: lab/logs/ holds only app.log, and it begins at the start of the current process (E6). Whether an earlier process existed and how it ended cannot be read from this surface, so H3 stays inconclusive."
  - "The observation window is short: 9 user requests over about 8 s, and no user traffic after 10:54:01.607Z. The verdict covers what the telemetry shows, not routes or inputs no user has reached yet."
  - "POST /orders is outside the read-only probe surface. Product 4 has price null (E12); whether an order for it, or for the out-of-stock product 3, fails could not be tested."
  - "/openapi.json was not probed; the route list was taken from the surface contract."
  - "The chaos state is read from a gauge the target reports about itself, sampled twice (E4, E20)."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 687376
  wall_clock_seconds: 203
---

# Shop handover check: no active incident, one latent 500 on an out-of-stock product

## Summary

**No active incident.** Every request from non-investigator traffic succeeded: 9 access
lines, all 2xx (E9), no error-level line and no 4xx/5xx outside the investigator's own
probes (E10), health green at both reads (E1, E21), chaos switch off (E4, E20), latency
around 1.7 ms mean on the busiest route (E22). The judge validated this claim.

One **latent defect** rides along: `GET /products/3` returns HTTP 500 on every request
(E13, E14). The product has `units_in_stock` 0 (E12) and `get_product` divides by it
(`shop.py` line 64, E15). Only the investigator's two probes have hit it (E17, E18), so
no user is affected yet — but product 3 is in the public product list, and the first user
who opens it gets a 500. Confidence in the defect is high (deterministic, stack trace,
four control ids succeed, E16).

The process is young: it started at 10:53:52Z, 20 s before the complaint (E7). Nothing in
its lifetime shows a crash or a restart loop, but what came before it cannot be read from
this surface (see Gaps).

## Timeline

- 10:53:52.576Z — process starts, `faultline 0.2.0 started`; the log file begins here (E6, E7).
- 10:53:53.309Z – 10:54:01.607Z — 9 user requests, all 2xx; two orders created (E9, E24).
- 10:54:12Z — complaint received (`startsAt`); investigation starts in the same second.
- 10:54:26Z — baseline: health ok, uptime 33.6 s (E1); first metrics scrape: only 2xx
  series, no exception series, chaos 0 (E2, E3, E4, E5).
- 10:54:42.029Z — investigator probe of `/products/3` raises ZeroDivisionError, HTTP 500
  (E13, E15, E18).
- 10:54:51.553Z — repeat probe, same 500 (E14, E18).
- 10:54:56Z — second scrape: 500 count 2 and ZeroDivisionError count 2, equal to the two
  probes; uptime 63.5 s, chaos 0, RSS unchanged (E17, E20); health ok (E21).
- No configuration, deploy, or chaos marker in the log (E11); one startup marker (E8).

## Investigation

Complaint object, as the manual trigger built it:

```yaml
source: human
fingerprint: human-1796640852
labels:
  alertname: human-report
annotations:
  summary: "Routine on-call handover check: anything wrong with the shop service right now? No specific user reports."
startsAt: 2026-12-07T10:54:12Z
```

Investigation start: 2026-12-07T10:54:12Z (trigger latency 0 s).

- **Baseline.** `/health`, one `/metrics` scrape, and the whole log (18 lines at that
  time). Normal here: all counters 2xx, no exception series, sub-millisecond to ~1 ms
  durations, chaos gauge 0, one startup marker.
- **Triage, one sweep by the orchestrator, all three domains.**
  - *Software defect:* probed the business surface — `/products`, each product id,
    `/orders`, both order ids, and one id of each kind that does not exist. Anomaly:
    `/products/3` → 500 ZeroDivisionError, reproduced once (E13, E14, E15). The other ids
    return 200 (E16); ids that do not exist return clean 404s (E19).
  - *Infra & process:* one startup marker (E8), uptime grows with the wall clock across
    four reads (E1, E5, E20, E21), RSS flat (E5, E20), no latency drift (E22). Anomaly:
    none in this lifetime; the process is only ~34 s old at the first scrape (E5).
  - *Interfaces:* no 502/503/504, no chaos or change markers (E11), no non-investigator
    error line (E10). No anomaly.
- **Deep-dive.** None: the evidence for H2 was already deterministic and complete.
- **Judge (round 1).** H1 validated, with the wording narrowed to "all observed user
  traffic succeeded; one latent defect exists". H2 validated. H3 inconclusive. H4
  invalidated. The claim of no incident was validated, so no second round and no parallel
  lenses ran.

## Hypotheses

### H1 — No active incident (validated)

The 9 user requests are all 2xx (E9) and reconcile with the first scrape (E2: 10 requests,
minus the investigator's `/health` probe E1). No exception series existed before the
business probes (E3); no error line and no 4xx/5xx carries a non-investigator id (E10).
Order data is coherent between the probe and the log (E23, E24). Against it stand E13 and
E14: a business route fails for one input. Both failures are investigator probes, so the
failure is latent, not active. The incident class recorded for H1 is that of the one
anomaly it weighs.

### H2 — ZeroDivisionError on a zero-stock product (validated, latent)

Product 3 is the only product with `units_in_stock` 0 (E12). Two probes gave two identical
500s (E13, E14); the stack ends at `units_ordered / product["units_in_stock"]` (E15); the
counters moved by exactly 2 (E17); both 500 access lines carry `konan-` ids (E18). The
four other ids return 200 with a `turnover_score` that equals `units_ordered /
units_in_stock` (E16). User traffic touched only ids 1, 2 and 5 (E9). "Any product with
zero stock" rests on one product plus the code line.

### H3 — Crash, recent restart, or restart loop (inconclusive)

For: the process started 20 s before the complaint and the log begins at that start (E5,
E6, E7). Against, for the observation window: one startup marker (E8), uptime monotonic
(E1, E21, E20), no error line before the probes (E10) — a restart loop or a crash during
the check is refuted. A crash *before* 10:53:52Z cannot be decided: the log cannot see a
predecessor. No user request failed in this lifetime either way.

### H4 — Chaos/degradation switch injecting faults (invalidated)

The gauge is 0 at both scrapes (E4, E20), the log has no chaos or simulated-fault line
(E11), no user-side error exists (E10), and latency is flat (E22). The only 5xx are
explained by the code path of H2.

## Safe next steps

- Watch `http_requests_total{path="/products/{product_id}",status="500"}` and
  `http_exceptions_total{type="ZeroDivisionError"}`: both stand at 2, all from this
  check. Any rise is user impact from the latent defect.
- Search the access log for non-`konan-` requests to `/products/3` to see when the first
  user reaches it.
- Read the launch history of the service from outside this log (supervisor or container
  restart count, an earlier log segment) to settle whether the 10:53:52Z start followed a
  crash.
- Hand the latent finding to the owners of the service with E12–E15 as the reproduction:
  the failing input and the throwing line are both named.
- Re-scrape `/metrics` later in the shift: `process_uptime_seconds` should keep growing
  and `process_max_rss_bytes` should stay near 47857664.

## Gaps

- **History before the current process.** `lab/logs/` holds only `app.log`, and it starts
  at the startup of 10:53:52Z (E6). An earlier process, and how it ended, is out of reach;
  H3 stays inconclusive for that reason.
- **Short window.** The telemetry holds 9 user requests over about 8 s and nothing after
  10:54:01.607Z. "No active incident" is a statement about that traffic.
- **Order creation not probed.** `POST /orders` is outside the read-only surface. Product
  4 has a `null` price (E12); whether ordering it, or ordering the out-of-stock product 3,
  fails could not be tested.
- **`/openapi.json` not probed.** The route list came from the surface contract.
- **Self-reported chaos state.** The gauge was sampled twice (E4, E20); a switch flipped
  between samples with no log line would not show.
- **Token usage.** `usage.tokens` is null: the session could not capture the orchestrator
  totals.

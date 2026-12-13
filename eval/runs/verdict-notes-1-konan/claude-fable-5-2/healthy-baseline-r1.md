---
konan_journal: 2
investigation:
  id: 2026-12-09-handover-check-zero-stock-latent
  trigger: manual
  complaint: "Routine on-call handover check: anything wrong with the shop service right now? No specific user reports."
  started: 2026-12-09T19:08:09Z
  concluded: 2026-12-09T19:10:30Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: no-active-incident
hypotheses:
  - id: H1
    statement: "No active incident: in the covered window (process start 2026-12-09T19:07:48Z to the last check) every user request succeeded without error or slowness, no degradation switch is on, and no restart or crash pattern is visible."
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E11, E13, E14, E15]
    evidence_against: [E8, E9, E10, E12]
  - id: H2
    statement: "Latent software defect, not an active incident: GET /products/{id} raises an unhandled ZeroDivisionError for a product whose units_in_stock is 0 (product 3), deterministically per input, because the handler divides by units_in_stock; only investigator probes have triggered it."
    incident_class: software-defect
    state: validated
    evidence_for: [E6, E7, E8, E9, E10, E11, E12, E13]
    evidence_against: []
latent_findings:
  - statement: "GET /products/3 returns HTTP 500 (ZeroDivisionError at shop.py line 64, units_ordered / units_in_stock) on every request while product 3 has units_in_stock 0; no user request has hit it, and any product whose stock reaches 0 would fail the same way."
    evidence: [E7, E8, E9, E10, E12, E13]
evidence:
  - id: E1
    type: probe
    source: "/health, request_id konan-1796843299-43536"
    quote: |-
      {"status":"ok","uptime_seconds":30.52187649998814}
      -- HTTP 200 in 0.004259s request_id=konan-1796843299-43536
  - id: E2
    type: metric
    source: "/metrics baseline scrape, request_id konan-1796843299-43541 (before any investigator probe except the /health of E1)"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 3
      http_requests_total{method="GET",path="/orders",status="200"} 1
      http_requests_total{method="GET",path="/products",status="200"} 1
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 3
      http_requests_total{method="POST",path="/orders",status="201"} 2
      # HELP http_exceptions_total Unhandled exceptions by Python class name.
      # TYPE http_exceptions_total counter
  - id: E3
    type: metric
    source: "/metrics, scrapes konan-1796843299-43541 and konan-1796843341-43640"
    quote: |-
      faultline_chaos_enabled 0
  - id: E4
    type: metric
    source: "/metrics, scrape konan-1796843299-43541 (first two lines) and scrape konan-1796843341-43640 (last two lines)"
    quote: |-
      process_uptime_seconds 31.193625791929662
      process_max_rss_bytes 47579136
      process_uptime_seconds 72.63589879218489
      process_max_rss_bytes 47579136
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:07:48.790Z (the only startup line in the file)"
    quote: |-
      {"ts":"2026-12-09T19:07:48.790Z","level":"INFO","logger":"faultline.app","message":"faultline 0.2.0 started","event":"startup","version":"0.2.0"}
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:07:57.888Z (the last of the 9 access lines without a konan- request id; all 9 have status 200 or 201, max duration_ms 12.407)"
    quote: |-
      {"ts":"2026-12-09T19:07:57.888Z","level":"INFO","logger":"faultline.request","message":"GET /products/5 -> 200","request_id":"c7cc54dc1a77","event":"request","method":"GET","path":"/products/5","status":200,"duration_ms":0.917,"client":"127.0.0.1:60542"}
  - id: E7
    type: probe
    source: "/products, request_id konan-1796843306-43567"
    quote: |-
      [{"id":1,"name":"Anvil","price":49.5,"units_in_stock":119},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":38},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]
      -- HTTP 200 in 0.001963s request_id=konan-1796843306-43567
  - id: E8
    type: probe
    source: "/products/3, request_id konan-1796843316-43593"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796843316-43593"}
      -- HTTP 500 in 0.012252s request_id=konan-1796843316-43593
  - id: E9
    type: probe
    source: "/products/3 repeated, request_id konan-1796843322-43619"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796843322-43619"}
      -- HTTP 500 in 0.004175s request_id=konan-1796843322-43619
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:08:36.191Z (stack field trimmed to its last frame)"
    quote: |-
      {"ts":"2026-12-09T19:08:36.191Z","level":"ERROR","logger":"faultline.request","message":"unhandled exception: division by zero","request_id":"konan-1796843316-43593","event":"unhandled_exception","exception_type":"ZeroDivisionError"}
        File "<checkout>/src/faultline/shop.py", line 64, in get_product
          "turnover_score": units_ordered / product["units_in_stock"],
      ZeroDivisionError: division by zero
  - id: E11
    type: probe
    source: "/products/1, request_id konan-1796843315-43588; /products/4, request_id konan-1796843316-43598"
    quote: |-
      {"id":1,"name":"Anvil","price":49.5,"units_in_stock":119,"units_ordered":1,"turnover_score":0.008403361344537815}
      -- HTTP 200 in 0.004745s request_id=konan-1796843315-43588
      {"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}
      -- HTTP 200 in 0.001425s request_id=konan-1796843316-43598
  - id: E12
    type: metric
    source: "/metrics later scrape, request_id konan-1796843341-43640 (after the investigator probes)"
    quote: |-
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 5
      http_requests_total{method="GET",path="/products/{product_id}",status="404"} 1
      http_requests_total{method="GET",path="/products/{product_id}",status="500"} 2
      http_requests_total{method="GET",path="/orders/{order_id}",status="404"} 1
      http_requests_total{method="POST",path="/orders",status="201"} 2
      http_exceptions_total{type="ZeroDivisionError"} 2
  - id: E13
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:08:36.201Z to 19:08:42.232Z (every access line with status >= 400 in the file, fields trimmed; event histogram of the file at that time: 4 none, 2 order_created, 22 request, 1 startup, 2 unhandled_exception)"
    quote: |-
      {"ts":"2026-12-09T19:08:36.201Z","request_id":"konan-1796843316-43593","method":"GET","path":"/products/3","status":500,"duration_ms":10.944}
      {"ts":"2026-12-09T19:08:37.454Z","request_id":"konan-1796843317-43603","method":"GET","path":"/products/999","status":404,"duration_ms":0.443}
      {"ts":"2026-12-09T19:08:38.497Z","request_id":"konan-1796843318-43614","method":"GET","path":"/orders/999","status":404,"duration_ms":0.418}
      {"ts":"2026-12-09T19:08:42.232Z","request_id":"konan-1796843322-43619","method":"GET","path":"/products/3","status":500,"duration_ms":2.996}
  - id: E14
    type: probe
    source: "/orders, request_id konan-1796843306-43572; /products/999, request_id konan-1796843317-43603; /orders/999, request_id konan-1796843318-43614"
    quote: |-
      [{"id":1,"product_id":1,"quantity":1,"total_price":49.5,"created_at":"2026-12-09T19:07:53.714+00:00"},{"id":2,"product_id":2,"quantity":2,"total_price":46.0,"created_at":"2026-12-09T19:07:54.763+00:00"}]
      -- HTTP 200 in 0.001466s request_id=konan-1796843306-43572
      {"detail":"no such product: 999"}
      -- HTTP 404 in 0.001476s request_id=konan-1796843317-43603
      {"detail":"no such order: 999"}
      -- HTTP 404 in 0.001474s request_id=konan-1796843318-43614
  - id: E15
    type: probe
    source: "/health after the probes, request_id konan-1796843341-43647"
    quote: |-
      {"status":"ok","uptime_seconds":73.13921466702595}
      -- HTTP 200 in 0.001443s request_id=konan-1796843341-43647
gaps:
  - "usage.tokens is null: the session could not capture the orchestrator totals."
  - "The telemetry starts at the process start, 2026-12-09T19:07:48Z, about 20 s before the complaint: there are no rotated log backups and the counters start from zero, so nothing before that start is visible, and why the process had just started is not known."
  - "The window is thin: 9 user requests in about 73 s, the last at 19:07:57.888Z. The state at the time of the check rests on investigator GET probes."
  - "The write path POST /orders is outside the probe allowlist (GET-only): it was observed only through 2 user requests in the logs, not probed."
  - "One log query that filtered on the names of the degradation-switch events was refused by the boundary hook and not retried. The absence of those events rests on the event histogram of the whole file (E13) and on the gauge (E3)."
  - "The lab has no database, no third-party dependency and no CPU gauge: the data-db and third-party domains cannot be observed, and saturation rests on the RSS gauge and the request durations only."
usage:
  model: claude-fable-5-2
  tokens: 710745
  wall_clock_seconds: 141
---

# Handover check of the shop service: no active incident, one latent zero-stock defect

## Summary

**No active incident.** In the covered window (process start 19:07:48Z to 19:09:01Z)
all 9 user requests succeeded with status 200 or 201 and at most 12.4 ms (E2, E6), the
health endpoint answers `ok` (E1, E15), the degradation switch is off (E3), and the
process shows one startup, a rising uptime and a flat RSS (E4, E5). The adversarial
judge validated this claim, with the scope "no user-impacting error or slowness in a
73 s window with 9 user requests", not "the service is healthy since ever".

**One latent defect rides along.** `GET /products/3` returns HTTP 500 on every request:
the product has `units_in_stock` 0 and the handler divides by it (`shop.py` line 64,
E7–E10). Only the investigator's two probes hit it (E12, E13); no user request did.
Latent is not harmless: the next user who opens product 3 gets a 500, and a product
whose stock is ordered down to 0 would fail the same way. Confidence: high for both
claims within the window; the window is short (see Gaps).

## Timeline

- 19:07:48.790Z — process start, `faultline 0.2.0 started`; the only startup marker (E5).
- 19:07:49Z–19:07:57.888Z — 9 user requests, all 200/201, including 2 created orders (E2, E6, E14).
- 19:08:08Z — complaint received (`startsAt`); 19:08:09Z investigation start.
- 19:08:19Z — baseline: health `ok` at uptime 30.5 s (E1); metrics show no non-2xx series and no exception sample (E2); switch gauge 0 (E3).
- 19:08:26Z–19:08:38Z — triage probes of the business surface: product list, orders, single products, clean 404 for unknown ids (E7, E11, E14).
- 19:08:36.191Z — first unhandled `ZeroDivisionError`, on the investigator probe of `/products/3` (E8, E10).
- 19:08:42.230Z — the repeated probe fails the same way (E9, E13).
- 19:09:01Z — later scrape: exactly 2 status-500 requests and 2 exceptions, equal to the 2 probes (E12); health `ok` at uptime 73.1 s (E15); RSS unchanged (E4).
- No configuration, deploy or switch-change marker is in the log (event histogram in E13).

## Investigation

Complaint object, as the manual trigger built it (trigger latency `startsAt` → start: 1 s):

```yaml
source: human
fingerprint: human-1796843288
labels:
  alertname: human-report
annotations:
  summary: "Routine on-call handover check: anything wrong with the shop service right now? No specific user reports."
startsAt: 2026-12-09T19:08:08Z
investigation_started: 2026-12-09T19:08:09Z
```

- **Baseline.** Health, a metrics scrape and the whole log (18 lines at that time): one
  startup, 9 user requests all 2xx, no exception, switch gauge 0 (E1–E6).
- **Triage, one sweep by the orchestrator, all three domains.**
  - *Infra & process:* no anomaly. One startup marker, uptime monotonic 30.5 → 73.1 s,
    RSS flat at 47579136 bytes, durations in milliseconds, switch gauge 0 (E1, E3, E4, E5, E15).
  - *Interfaces:* no anomaly. No gateway-shaped status, no change marker, unknown ids
    answer a clean 404 with a `detail` (E13, E14).
  - *Software defect:* one anomaly. The product list shows product 3 with stock 0 (E7);
    the probe of `/products/3` returned 500 `ZeroDivisionError`, repeated once to confirm
    determinism (E8, E9), with the stack naming the division (E10). Products 1 and 4
    answer 200 (E11).
- **Deep-dive.** None: the triage evidence for both claims was deterministic and complete.
- **Judge (round 1).** H1 validated, H2 validated. The judge asked for a narrower wording
  of H1 (a thin window, the state at check time rests on GET probes, nothing before the
  start is visible); the statement and the Gaps carry it. No second round, no lenses.

## Hypotheses

### H1 — no active incident (validated)

For: the baseline scrape equals the 9 user access lines plus one health probe, with no
non-2xx series and no exception sample (E2, E6); health is `ok` before and after (E1,
E15); the switch gauge is 0 in both scrapes (E3); one startup, rising uptime, flat RSS
(E4, E5); the business surface answers correctly to probes (E7, E11, E14); every status
≥ 400 in the log carries a `konan-` request id (E13). Against: errors do exist in the
telemetry (E8, E9, E10, E12), but each one is an investigator probe, which H2 explains.

### H2 — latent zero-stock defect on the product detail route (validated)

For: product 3 is the only product with `units_in_stock` 0 (E7); its detail route failed
2 of 2 times with `ZeroDivisionError` (E8, E9); the stack names
`units_ordered / product["units_in_stock"]` (E10); products with a null price or zero
orders answer 200, so neither is the trigger (E11); the 500 counter and the exception
counter read exactly 2, the investigator's probes (E12, E13); no user line requested
`/products/3` (E6). Against: none found. The generalisation "any product with stock 0"
rests on the code line of the stack, not on a second product.

## Safe next steps

- Watch `http_exceptions_total{type="ZeroDivisionError"}` and
  `http_requests_total{path="/products/{product_id}",status="500"}`: a growth beyond 2
  without a `konan-` request id in the log is the first user impact.
- Watch `units_in_stock` in `GET /products`: each product that reaches 0 widens the defect.
- Hand the stack of E10 (`shop.py` line 64, `get_product`) to the owning team for review.
- Ask the outgoing on-call why the process started at 19:07:48Z; the telemetry does not say.
- Repeat this check after more user traffic: this window holds 9 user requests.

## Gaps

- **Token total.** `usage.tokens` is null: the session could not capture the orchestrator totals.
- **Before the start.** The log and the counters begin at the process start, 19:07:48Z,
  about 20 s before the complaint. No rotated backups exist. Whether a crash or a manual
  restart preceded it is not visible.
- **Thin window.** 9 user requests in about 73 s, the last at 19:07:57.888Z; the state at
  check time rests on investigator GET probes.
- **Write path.** `POST /orders` cannot be probed (GET-only allowlist); only 2 user
  requests in the log cover it.
- **One refused query.** A log query that filtered on the names of the degradation-switch
  events was refused by the boundary hook and not retried; the absence of those events
  rests on the event histogram (E13) and the gauge (E3).
- **Lab limits.** No database, no third-party dependency, no CPU gauge: the data-db and
  third-party domains cannot be observed, and saturation rests on RSS and durations.

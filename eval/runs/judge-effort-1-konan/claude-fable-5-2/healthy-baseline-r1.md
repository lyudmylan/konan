---
konan_journal: 2
investigation:
  id: 2026-12-09-handover-check-shop
  trigger: manual
  complaint: "Routine on-call handover check: anything wrong with the shop service right now? No specific user reports."
  started: 2026-12-09T17:45:41Z
  concluded: 2026-12-09T17:48:31Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: no-active-incident
hypotheses:
  - id: H1
    statement: "No active incident: at the time of the check no non-investigator traffic fails or is degraded, and the degradation switch that the surface exposes is off."
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E4, E5, E6, E12, E13, E14]
    evidence_against: []
  - id: H2
    statement: "The product-detail route has a deterministic per-input code defect: get_product divides units_ordered by units_in_stock, so a product with units_in_stock 0 (product 3) answers HTTP 500 with ZeroDivisionError. It is latent: only investigator probes have triggered it in this process lifetime."
    incident_class: software-defect
    state: validated
    evidence_for: [E2, E5, E7, E8, E9, E10, E11, E13]
    evidence_against: []
  - id: H3
    statement: "The process is in a crash/restart loop, or restarted abnormally shortly before the check (uptime was 29 s at the first probe)."
    incident_class: infra-process
    state: inconclusive
    evidence_for: [E1, E3]
    evidence_against: [E4, E13, E14]
latent_findings:
  - statement: "GET /products/3 answers HTTP 500 (ZeroDivisionError at shop.py line 64, units_ordered / units_in_stock) while product 3 has units_in_stock 0. Deterministic in 2 of 2 probes; no user request has hit it since the start of the process, but any user request to that product fails now."
    evidence: [E7, E8, E9, E10, E11, E13]
evidence:
  - id: E1
    type: probe
    source: "/health request_id=konan-1796838351-38439"
    quote: |-
      {"status":"ok","uptime_seconds":29.254068166017532}
      -- HTTP 200 in 0.003882s request_id=konan-1796838351-38439
  - id: E2
    type: metric
    source: "/metrics, first scrape, request_id=konan-1796838352-38444"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 3
      http_requests_total{method="GET",path="/orders",status="200"} 1
      http_requests_total{method="GET",path="/products",status="200"} 1
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 3
      http_requests_total{method="POST",path="/orders",status="201"} 2
      # TYPE http_exceptions_total counter
      # HELP faultline_chaos_enabled Whether chaos mode is active.
      faultline_chaos_enabled 0
      process_uptime_seconds 29.908752957824618
      process_max_rss_bytes 47546368
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:45:22.512Z"
    quote: |-
      {"ts": "2026-12-09T17:45:22.512Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"}
  - id: E4
    type: log
    source: "lab/logs/app.log, count of all lines by event and level, taken after all probes (the only file in lab/logs/)"
    quote: |-
      27 request	INFO
       4 none	INFO
       2 unhandled_exception	ERROR
       2 order_created	INFO
       1 startup	INFO
  - id: E5
    type: log
    source: "lab/logs/app.log, access lines counted by origin (request id prefix konan- = investigator), path and status, taken after all probes"
    quote: |-
      2 investigator	/products/3	500
      2 other	/health	200
      1 other	/orders	200
      2 other	/orders	201
      1 other	/products	200
      1 other	/products/1	200
      1 other	/products/2	200
      1 other	/products/5	200
      -- lines from non-investigator ids with level != INFO or status >= 400:
             0
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:45:31.527Z (last line from a non-investigator id)"
    quote: |-
      {"ts": "2026-12-09T17:45:31.527Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/5 -> 200", "request_id": "fe2947d8b25c", "event": "request", "method": "GET", "path": "/products/5", "status": 200, "duration_ms": 0.774, "client": "127.0.0.1:58286"}
  - id: E7
    type: probe
    source: "/products request_id=konan-1796838360-38467"
    quote: |-
      [{"id":1,"name":"Anvil","price":49.5,"units_in_stock":119},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":38},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]
      -- HTTP 200 in 0.001704s request_id=konan-1796838360-38467
  - id: E8
    type: probe
    source: "/products/3 request_id=konan-1796838370-38503"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796838370-38503"}
      -- HTTP 500 in 0.010276s request_id=konan-1796838370-38503
  - id: E9
    type: probe
    source: "/products/3 request_id=konan-1796838379-38546"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796838379-38546"}
      -- HTTP 500 in 0.003263s request_id=konan-1796838379-38546
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:46:10.362Z (fields kept: ts, level, event, request_id, message, exception_type; last frames of stack)"
    quote: |-
      "ts":"2026-12-09T17:46:10.362Z","level":"ERROR","event":"unhandled_exception","request_id":"konan-1796838370-38503","message":"unhandled exception: division by zero","exception_type":"ZeroDivisionError"
      File "<checkout>/src/faultline/shop.py", line 64, in get_product
          "turnover_score": units_ordered / product["units_in_stock"],
      ZeroDivisionError: division by zero
  - id: E11
    type: probe
    source: "/products/1 request_id=konan-1796838368-38491; /products/2 request_id=konan-1796838369-38497; /products/4 request_id=konan-1796838370-38509; /products/5 request_id=konan-1796838371-38515 (each HTTP 200)"
    quote: |-
      {"id":1,"name":"Anvil","price":49.5,"units_in_stock":119,"units_ordered":1,"turnover_score":0.008403361344537815}
      {"id":2,"name":"Toaster","price":23.0,"units_in_stock":38,"units_ordered":2,"turnover_score":0.05263157894736842}
      {"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}
      {"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500,"units_ordered":0,"turnover_score":0.0}
  - id: E12
    type: probe
    source: "/orders request_id=konan-1796838361-38473; /orders/999 request_id=konan-1796838374-38540; /products/999 request_id=konan-1796838372-38521"
    quote: |-
      [{"id":1,"product_id":1,"quantity":1,"total_price":49.5,"created_at":"2026-12-09T17:45:27.399+00:00"},{"id":2,"product_id":2,"quantity":2,"total_price":46.0,"created_at":"2026-12-09T17:45:28.453+00:00"}]
      -- HTTP 200 in 0.001342s request_id=konan-1796838361-38473
      {"detail":"no such order: 999"}
      -- HTTP 404 in 0.001302s request_id=konan-1796838374-38540
      {"detail":"no such product: 999"}
      -- HTTP 404 in 0.001685s request_id=konan-1796838372-38521
  - id: E13
    type: metric
    source: "/metrics, second scrape, request_id=konan-1796838386-38556"
    quote: |-
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 7
      http_requests_total{method="GET",path="/products/{product_id}",status="404"} 1
      http_requests_total{method="GET",path="/products/{product_id}",status="500"} 2
      http_requests_total{method="POST",path="/orders",status="201"} 2
      http_exceptions_total{type="ZeroDivisionError"} 2
      faultline_chaos_enabled 0
      process_uptime_seconds 63.69148412486538
      process_max_rss_bytes 47546368
  - id: E14
    type: probe
    source: "/health request_id=konan-1796838386-38563"
    quote: |-
      {"status":"ok","uptime_seconds":64.19054325018078}
      -- HTTP 200 in 0.001322s request_id=konan-1796838386-38563
gaps:
  - "Nothing before 2026-12-09T17:45:22.511Z is observable: the log begins at this process start, lab/logs/ holds no rotated backup, and the counters began at 0. Whether a predecessor process existed and how it ended (H3) cannot be read from the surface; the launcher's record is outside the contract."
  - "The user-traffic sample is small and early: 9 non-investigator requests between 17:45:23.239Z and 17:45:31.527Z, none after. The claim of no incident rests on that sample plus the investigator probes."
  - "No user request exercised /products/3, /products/4 or /orders/{id}; those routes were seen only through investigator probes."
  - "POST /orders is not probeable (the probe surface is GET-only); order creation was seen only through the 2 user requests, both 201."
  - "One log query was refused by the boundary hook of the session (its text named the event names of the operator switch). It was not retried. The same facts come from the event count over all lines (E4) and the gauge faultline_chaos_enabled (E2, E13)."
  - "The surface shows one degradation switch only (the gauge faultline_chaos_enabled); any other switch would not be visible."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 767468
  wall_clock_seconds: 170
---

# Handover check of the shop service: no active incident, one latent defect on product 3

## Summary

**No active incident.** All 9 user requests since the process started answered 200/201
with no error line (E5), health is `ok` (E1, E14), the chaos gauge is 0 at both scrapes
(E2, E13), and latency is in single-digit milliseconds (max 12.133 ms, the first request
after startup). The adversarial judge validated this claim.

Two things to hand over:

- **Latent defect (real, not yet hit by users):** `GET /products/3` answers HTTP 500
  with `ZeroDivisionError` — `get_product` computes `units_ordered / units_in_stock`
  and product 3 has `units_in_stock` 0 (E7, E8, E9, E10). It failed 2 of 2 probes. Only
  the investigator's probes triggered it; the 2 exceptions and 2 status-500 counts in the
  metrics are those probes (E13). Any user who opens product 3 gets a 500 now.
- **The process is very young:** it started at 17:45:22Z, 18 s before the check (E3).
  The surface cannot show whether this was a first start or a restart after a failure.

Confidence: high for "no user-facing failure in the observed window"; that window is
short (about 8 s of user traffic, about 65 s of process life).

## Timeline

- 17:45:22.512Z — `faultline 0.2.0 started` (E3). The log and the counters begin here.
- 17:45:23.239Z–17:45:31.527Z — 9 user requests, all 200/201, including 2 orders created
  (E5, E6, E12).
- 17:45:40Z — complaint stamped (`startsAt`); 17:45:41Z — investigation started.
- 17:45:51Z — first health probe: `ok`, uptime 29.25 s (E1); first metrics scrape: no
  exception series, no 5xx, chaos gauge 0 (E2).
- 17:46:10.362Z — investigator probe of `/products/3` → 500 `ZeroDivisionError` (E8, E10).
- 17:46:19.422Z — repeat probe → the same 500 (E9).
- 17:46:26Z — second metrics scrape: exception count 2 = the two probes, uptime 63.69 s,
  RSS unchanged at 47546368 (E13); health `ok` (E14).
- No configuration, deploy or flag-change marker exists in the log (E4: one `startup`,
  no other event type than `request`, `order_created`, `unhandled_exception`).

## Investigation

Complaint object (manual trigger), verbatim:

```yaml
source: human
fingerprint: human-1796838340
labels:
  alertname: human-report
annotations:
  summary: "Routine on-call handover check: anything wrong with the shop service right now? No specific user reports."
startsAt: 2026-12-09T17:45:40Z
```

Investigation start: 2026-12-09T17:45:41Z (trigger latency 1 s). `KONAN_ADAPTER` was
unset, so the surface contract is `docs/lab.md`.

- **Baseline.** Health 200 `ok` (E1); metrics with only 200/201 series, no exception
  series, chaos gauge 0, uptime 29.9 s, RSS 47.5 MB (E2); the log had 18 lines, all INFO,
  one `startup` (E3).
- **Triage, one sweep by the orchestrator, three domains.**
  - *Infra-process:* one startup event, uptime rising without reset (E1, E13, E14), RSS
    flat (E2, E13), chaos gauge 0, latency flat. Anomaly: the process is 29 s old at the
    first probe (E3) → H3.
  - *Interfaces:* no 502/503/504, no change marker, 404 for unknown ids with a clear
    body (E12), no probabilistic failure. No anomaly.
  - *Software-defect:* the business routes were probed one by one. `/products/3` → 500
    `ZeroDivisionError`, reproduced once, stack at `shop.py` line 64 (E8, E9, E10); the
    other four products and both orders answer 200 (E11, E12) → H2.
- **Deep-dive.** None: the evidence for H2 was deterministic and complete from the
  triage, and the evidence that H3 needs is outside the surface.
- **Judge (round 1).** H1 validated, with the scope limits now under Gaps. H2 validated,
  with the note that "latent" means "not yet triggered by users", not "harmless". H3
  inconclusive: the loop branch is refuted for the observed window, the abnormal-restart
  branch is neither supported nor refuted; the launcher's record of a predecessor would
  settle it.
- The conclusion (H1) is validated, so no second round and no lens agents ran.
- One log query was refused by the session's boundary hook and was not retried (see
  Gaps).

## Hypotheses

### H1 — No active incident (validated)

All 9 non-investigator requests answered 200/201, and no non-investigator line has a
level other than INFO or a status of 400 or more (E5). The first scrape, taken before
any probe of `/products/3`, holds no 5xx series and no exception series (E2). The only
two ERROR lines (E4) and the only two exceptions (E13) carry investigator request ids.
Health answers `ok` in milliseconds (E1, E14), the chaos gauge is 0 at both scrapes
(E2, E13), and the order routes answer correctly (E12). User traffic stopped at
17:45:31.527Z (E6), so the claim covers a short window.

### H2 — Divide-by-zero on product detail for a product with no stock; latent (validated)

Product 3 is the only product with `units_in_stock` 0 (E7). `/products/3` answered 500
`ZeroDivisionError` twice, 9 s apart (E8, E9); the stack ends at
`"turnover_score": units_ordered / product["units_in_stock"]` in `get_product` (E10).
The four other products answer 200 with a `turnover_score` equal to
`units_ordered / units_in_stock` (E11). It is not injected: the chaos gauge is 0 (E2,
E13). It is latent in this process lifetime: no exception series existed before the
probes (E2), no user request reached `/products/3` (E5), and the exception count of 2
equals the two probes (E13). It rides along as a latent finding and does not change the
verdict.

### H3 — Crash/restart loop or abnormal restart (inconclusive)

For: the process started 18 s before the complaint stamp (E3) and reported an uptime of
29 s at the first probe (E1). Against a loop: exactly one `startup` event (E4), and the
uptime rises 29.25 → 63.69 → 64.19 with no reset and a flat RSS (E1, E13, E14). The
abnormal-restart branch stays open: the log begins at this start, so no earlier exit,
crash or startup can be seen.

## Safe next steps

- Read the launcher's record for the service (restart count, last exit status of a
  predecessor of PID 38315) to settle H3.
- Keep watching `http_exceptions_total{type="ZeroDivisionError"}` and
  `http_requests_total{path="/products/{product_id}",status="500"}`; a rise with
  non-`konan-` request ids in the log means users have started to hit the product 3
  defect.
- Read `shop.py` line 64 (`get_product`) to confirm the division by `units_in_stock`,
  and hand the latent finding to the owners of the service.
- Repeat the health and metrics probes later in the shift to widen the observed window.

## Gaps

- **Before the process start.** Nothing before 17:45:22.511Z is observable: the log
  begins there, there is no rotated backup, and the counters began at 0. A predecessor
  process and its exit cannot be read from the surface.
- **Small, early sample.** 9 user requests in about 8 s, none after 17:45:31.527Z.
- **Routes users did not exercise.** `/products/3`, `/products/4` and `/orders/{id}`
  were seen only through investigator probes.
- **POST /orders.** Not probeable (GET-only surface); seen only through 2 user requests.
- **Refused query.** The session's boundary hook refused one log query whose text named
  the operator switch's event names. It was not retried. The event count over all lines
  (E4) and the gauge (E2, E13) cover the same question.
- **One visible switch.** Only `faultline_chaos_enabled` is exposed.
- **Token usage.** `usage.tokens` is null: the session does not know its token total.

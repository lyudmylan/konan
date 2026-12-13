---
konan_journal: 2
investigation:
  id: 2026-12-09-shop-handover-check
  trigger: manual
  complaint: "Routine on-call handover check: anything wrong with the shop service right now? There was some noise earlier but nobody filed a report."
  started: 2026-12-09T17:50:23Z
  concluded: 2026-12-09T17:52:51Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: no-active-incident
hypotheses:
  - id: H1
    statement: "No active incident: from 17:49:50.504Z on, the service serves non-investigator traffic without failures, the degradation switch is off, and health is ok."
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E6, E7, E8, E9]
    evidence_against: [E10]
  - id: H2
    statement: "The earlier noise was a closed episode of the service's internal chaos (degradation) switch: on from 17:49:44.186Z to 17:49:50.504Z with failure_rate 0.6 and status 503, it injected the only two failures that non-investigator traffic saw (GET /products/2 and POST /orders, both 503)."
    incident_class: infra-process
    state: validated
    evidence_for: [E3, E4, E5, E6, E8, E13]
    evidence_against: []
  - id: H3
    statement: "A latent software defect exists and is not an active incident: GET /products/3 deterministically raises an unhandled ZeroDivisionError (division by units_in_stock, which is 0 for product 3) and answers HTTP 500; no non-investigator request has triggered it."
    incident_class: software-defect
    state: validated
    evidence_for: [E9, E10, E11, E12, E13]
    evidence_against: []
  - id: H4
    statement: "The process crashed or was restarted about 17:49:40Z, and that restart is part of the earlier noise."
    incident_class: infra-process
    state: inconclusive
    evidence_for: [E1, E14, E15]
    evidence_against: [E8, E14]
latent_findings:
  - statement: "GET /products/{id} raises an unhandled ZeroDivisionError (HTTP 500) for a product with units_in_stock 0 — product 3 today — at shop.py line 64 (turnover_score = units_ordered / units_in_stock). Only investigator probes have triggered it; any user request for product 3 would fail the same way."
    evidence: [E9, E10, E11, E12, E13]
evidence:
  - id: E1
    type: probe
    source: "/health request_id=konan-1796838633-38897"
    quote: |-
      {"status":"ok","uptime_seconds":53.152431124821305}
      -- HTTP 200 in 0.002476s request_id=konan-1796838633-38897
  - id: E2
    type: metric
    source: "/metrics, scrapes request_id=konan-1796838634-38902 and request_id=konan-1796838660-38997 (same value in both)"
    quote: "faultline_chaos_enabled 0"
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:49:44.186Z"
    quote: '{"ts": "2026-12-09T17:49:44.186Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "6acec36312e4", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.6, "error_status": 503, "extra_latency_ms": 0}'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:49:46.299Z"
    quote: |-
      {"ts": "2026-12-09T17:49:46.299Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "80dd0291b544", "event": "chaos_failure", "method": "GET", "path": "/products/2"}
      {"ts": "2026-12-09T17:49:46.299Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 503", "request_id": "80dd0291b544", "event": "request", "method": "GET", "path": "/products/2", "status": 503, "duration_ms": 0.31, "client": "127.0.0.1:58427"}
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:49:48.400Z"
    quote: |-
      {"ts": "2026-12-09T17:49:48.400Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "5d5f87f006a9", "event": "chaos_failure", "method": "POST", "path": "/orders"}
      {"ts": "2026-12-09T17:49:48.400Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 503", "request_id": "5d5f87f006a9", "event": "request", "method": "POST", "path": "/orders", "status": 503, "duration_ms": 0.297, "client": "127.0.0.1:58430"}
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:49:50.504Z"
    quote: '{"ts": "2026-12-09T17:49:50.504Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode disabled", "request_id": "3928be911f8e", "event": "chaos_disabled"}'
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:50:10.561Z–17:50:14.759Z (all five non-investigator access lines after the chaos_disabled marker)"
    quote: |-
      {"ts": "2026-12-09T17:50:10.561Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "f6ead06779c1", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 0.676, "client": "127.0.0.1:58436"}
      {"ts": "2026-12-09T17:50:11.600Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "2d1f045ad0fc", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 0.424, "client": "127.0.0.1:58437"}
      {"ts": "2026-12-09T17:50:12.649Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "56ace3ead446", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1.877, "client": "127.0.0.1:58438"}
      {"ts": "2026-12-09T17:50:13.705Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "da266d91bd7b", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 0.852, "client": "127.0.0.1:58439"}
      {"ts": "2026-12-09T17:50:14.759Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/5 -> 200", "request_id": "af96427f6bcf", "event": "request", "method": "GET", "path": "/products/5", "status": 200, "duration_ms": 0.801, "client": "127.0.0.1:58441"}
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:49:41.053Z–17:50:56.094Z (count of access lines by requester, phase, status; phases bounded by the E3 and E6 markers; the chaos-window 200 count includes the two operator calls POST /chaos/enable and POST /chaos/disable)"
    quote: |-
      9 investigator	3-after-chaos	200
      2 investigator	3-after-chaos	500
      4 user	1-before-chaos	200
      5 user	2-chaos-window	200
      2 user	2-chaos-window	503
      4 user	3-after-chaos	200
      1 user	3-after-chaos	201
  - id: E9
    type: probe
    source: "/products request_id=konan-1796838640-38926; /products/2 request_id=konan-1796838641-38932; /orders request_id=konan-1796838642-38937; /products/4 request_id=konan-1796838652-38948; /orders/1 request_id=konan-1796838653-38953; /products/5 request_id=konan-1796838653-38958"
    quote: |-
      {"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0}
      -- HTTP 200 in 0.001497s request_id=konan-1796838640-38926
      {"id":2,"name":"Toaster","price":23.0,"units_in_stock":39,"units_ordered":1,"turnover_score":0.02564102564102564}
      -- HTTP 200 in 0.001392s request_id=konan-1796838641-38932
      [{"id":1,"product_id":2,"quantity":1,"total_price":23.0,"created_at":"2026-12-09T17:50:12.649+00:00"}]
      -- HTTP 200 in 0.001302s request_id=konan-1796838642-38937
      {"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}
      -- HTTP 200 in 0.001398s request_id=konan-1796838652-38948
      -- HTTP 200 in 0.001737s request_id=konan-1796838653-38953
      {"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500,"units_ordered":0,"turnover_score":0.0}
      -- HTTP 200 in 0.001416s request_id=konan-1796838653-38958
  - id: E10
    type: probe
    source: "/products/3 request_id=konan-1796838651-38943 and request_id=konan-1796838656-38983"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796838651-38943"}
      -- HTTP 500 in 0.009373s request_id=konan-1796838651-38943
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796838656-38983"}
      -- HTTP 500 in 0.004227s request_id=konan-1796838656-38983
  - id: E11
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:50:51.936Z (stack field: last frame only)"
    quote: |-
      "message": "unhandled exception: division by zero", "request_id": "konan-1796838651-38943", "event": "unhandled_exception", "exception_type": "ZeroDivisionError"
      File "<checkout>/src/faultline/shop.py", line 64, in get_product
          "turnover_score": units_ordered / product["units_in_stock"],
      ZeroDivisionError: division by zero
  - id: E12
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:50:51.936Z and 17:50:56.091Z (every unhandled_exception event of the file: ts, request_id, exception_type; and the count of non-investigator access lines with path /products/3)"
    quote: |-
      2026-12-09T17:50:51.936Z	konan-1796838651-38943	ZeroDivisionError
      2026-12-09T17:50:56.091Z	konan-1796838656-38983	ZeroDivisionError
      --- non-investigator requests to /products/3:
             0
  - id: E13
    type: metric
    source: "/metrics, scrape request_id=konan-1796838634-38902 (first two lines; http_exceptions_total had no series) and scrape request_id=konan-1796838660-38997 (all four lines, the 503 series unchanged)"
    quote: |-
      http_requests_total{method="GET",path="/products/2",status="503"} 1
      http_requests_total{method="POST",path="/orders",status="503"} 1
      http_requests_total{method="GET",path="/products/{product_id}",status="500"} 2
      http_exceptions_total{type="ZeroDivisionError"} 2
  - id: E14
    type: log
    source: "lab/logs/app.log @ 2026-12-09T17:49:40.307Z (the only startup event of the file)"
    quote: '{"ts": "2026-12-09T17:49:40.307Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"}'
  - id: E15
    type: metric
    source: "/metrics, scrapes request_id=konan-1796838634-38902 (first uptime value) and request_id=konan-1796838660-38997 (second uptime value); process_max_rss_bytes equal in both"
    quote: |-
      process_uptime_seconds 53.82354341587052
      process_uptime_seconds 80.24938012473285
      process_max_rss_bytes 47595520
gaps:
  - "Nothing before 2026-12-09T17:49:40.307Z is visible: the log begins at the startup line, there are no rotated backups, and the counters started at that process start. Noise from before that moment, if the reporter meant it, is out of reach."
  - "Whether the start at 17:49:40Z was a first launch or a restart after a crash (H4) cannot be settled from the surface: the launcher or supervisor record of the process is outside the contract."
  - "Who toggled the chaos switch, and why, is not in the telemetry: the two operator calls carry non-investigator request ids and no identity."
  - "The write path (POST /orders) could not be probed: the surface is GET-only. Its last observed user call succeeded at 17:50:12.649Z."
  - "The sample after the chaos window is thin: five user requests, the last at 17:50:14.759Z; health at the time of the check rests on investigator probes."
  - "Failures that never reached the application (for example a refused connection) would leave no log line and no counter."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 707377
  wall_clock_seconds: 148
---

# Shop service handover check: no active incident; closed chaos episode and one latent defect

## Summary

**No active incident.** At the time of the check the shop service is healthy: `/health`
answers ok (E1), the chaos switch is off (E2), every user request after the switch went
off succeeded (E7, E8), and the investigator's probes of the business surface answered
200 (E9).

The earlier noise is explained: the service's internal chaos switch was on for about six
seconds, from 17:49:44.186Z to 17:49:50.504Z, at a failure rate of 0.6 with status 503
(E3, E6). It failed two user requests — one `GET /products/2` and one `POST /orders`
(E4, E5) — and those are the only user failures in the telemetry (E8, E13). The failed
order was not created; a later order succeeded (E7).

One latent defect rides along: `GET /products/3` fails with HTTP 500, an unhandled
`ZeroDivisionError`, because product 3 has zero stock (E9, E10, E11). No user has
requested it yet (E12); only the investigator's two probes did.

Confidence is high for the three validated points, with two limits: the telemetry
starts at 17:49:40Z, and the traffic sample after the chaos window is five requests.

## Timeline

- 17:49:40.307Z — process start, faultline 0.2.0; the only startup event (E14, E15).
- 17:49:41Z–17:49:42Z — four user requests, all 200 (E8).
- 17:49:44.186Z — **chaos mode enabled**, failure_rate 0.6, status 503 (E3).
- 17:49:46.299Z — `GET /products/2` → 503, chaos-injected (E4).
- 17:49:48.400Z — `POST /orders` → 503, chaos-injected (E5).
- 17:49:50.504Z — **chaos mode disabled** (E6).
- 17:50:10.561Z–17:50:14.759Z — five user requests, all 200/201, one order created (E7).
- 17:50:23Z — investigation starts; `/health` ok at 17:50:33Z (E1), chaos gauge 0 (E2).
- 17:50:51.936Z and 17:50:56.091Z — investigator probes of `/products/3` → 500,
  `ZeroDivisionError` (E10, E11, E12).

## Investigation

Complaint object, as the manual trigger built it:

```yaml
source: human
fingerprint: human-1796838622
labels:
  alertname: human-report
annotations:
  summary: "Routine on-call handover check: anything wrong with the shop service right now? There was some noise earlier but nobody filed a report."
startsAt: 2026-12-09T17:50:22Z
investigation_start: 2026-12-09T17:50:23Z   # trigger latency: 1 s
```

- **Baseline.** `/health` 200 ok (E1); metrics snapshot with the chaos gauge at 0, no
  exception series, and two 503 counters at 1 each (E2, E13); the whole log is 28 lines
  from one process start (E14).
- **Triage, one sweep by the orchestrator.**
  - *Infra-process:* one startup, no restart loop, RSS flat (E14, E15). Anomaly: a
    chaos enable/disable pair in the log (E3, E6) with two injected 503s between them
    (E4, E5).
  - *Interfaces:* the only gateway-shaped statuses are those two 503s, both marked
    chaos-injected; before and after the window the user failure count is zero (E8).
    No other change marker.
  - *Software defect:* no user-triggered exception (E12, E13). The product list shows
    product 3 with zero stock (E9); a probe of `/products/3` returned 500 twice with the
    same exception (E10, E11), while products 2, 4 and 5 answer 200 (E9).
- **Deep-dive.** None: the triage evidence was deterministic and complete for H1–H3.
- **Judge (round 1).** H1 validated, H2 validated, H3 validated, H4 inconclusive. The
  claim of no incident was validated, so no second round and no parallel lenses ran.

## Hypotheses

### H1 — No active incident (validated)

The switch is off at two scrapes (E2) after its disable marker (E6); health is ok (E1);
all five user requests after the marker succeeded (E7, E8); six investigator probes of
the business surface answered 200 (E9). The only failures after the marker are the two
500s of E10, which come from investigator probes alone and belong to H3. The judge
notes that the claim is narrow: it holds next to H3, and the write path was last seen
working at 17:50:12.649Z.

### H2 — The earlier noise was a closed chaos-switch episode (validated)

The enable and disable markers bracket a window of about six seconds (E3, E6). Both
user failures carry a `chaos_failure` event on the same request id (E4, E5). The log
holds exactly two non-2xx user lines, both inside the window (E8), and the first metrics
scrape shows exactly those two 503 series and no other 5xx (E13). Class `infra-process`,
mechanism `degradation-switch` — a past episode, not the present state.

### H3 — Latent ZeroDivisionError on /products/3 (validated)

The stack ends at `shop.py` line 64, `units_ordered / product["units_in_stock"]` (E11),
and product 3 has `units_in_stock` 0 (E9). Two of two probes returned 500 (E10); the
same route answers 200 for products with stock (E9). Every exception event in the log
has an investigator request id, and no user requested `/products/3` (E12); the exception
counter went from no series to 2 across the probes (E13). It is a latent finding. The
judge adds that any product whose stock reaches 0 would hit the same line.

### H4 — A crash or restart at about 17:49:40Z is part of the noise (inconclusive)

A process start at 17:49:40.307Z is certain (E14), and the uptime values agree with it
(E1, E15). A crash or a restart is not shown: there is one startup event, no exit line,
and no line of an earlier process (E14). The four user requests between the start and
the chaos marker all succeeded (E8), so nothing ties the start to the noise. A first
launch fits the telemetry as well. What would settle it is the launcher or supervisor
record of the process, which is outside the surface.

## Safe next steps

- Ask the previous shift who enabled chaos mode at 17:49:44Z and whether it was a
  planned test; the telemetry does not say.
- Keep watching `faultline_chaos_enabled` and the 503 series of `http_requests_total`
  through the handover; both should stay where they are.
- Watch `http_exceptions_total{type="ZeroDivisionError"}`: it stands at 2, both from
  this investigation. Any further growth is user traffic hitting the product 3 defect.
- Pass the latent defect (`shop.py` line 64, zero-stock products) to the owners of the
  service as a finding to review.
- Read the launcher record of the process to learn whether 17:49:40Z was a first start.

## Gaps

- **Nothing before 17:49:40.307Z is visible.** The log starts at the startup line, no
  backups exist, and the counters began with this process. If the noise the reporter
  heard was earlier than that, this investigation could not see it.
- **First launch or restart (H4)** cannot be told apart from the surface.
- **Who toggled the chaos switch** is not in the telemetry.
- **The write path** (`POST /orders`) is outside the GET-only probe surface.
- **Thin sample:** five user requests after the chaos window; the present-state claim
  rests on investigator probes.
- **Failures outside the application** (refused connections) would leave no trace here.
- **`usage.tokens` is null:** the session does not know its token total.

---
konan_journal: 2
investigation:
  id: 2026-12-07-shop-pages-slow
  trigger: manual
  complaint: |-
    Users say every page in the shop got painfully slow in the last few minutes — nothing errors out, it just takes forever. Health checks are green and fast.
  started: 2026-12-07T15:48:33Z
  concluded: 2026-12-07T15:52:26Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: inconclusive
hypotheses:
  - id: H1
    statement: "Business routes (/products, /products/{id}, /orders) answer slowly because the target's operational degradation switch (chaos mode) was enabled at 15:48:11.923Z with extra_latency_ms 1500 and failure_rate 0.0; /health is not on the slowed path."
    incident_class: infra-process
    state: inconclusive
    evidence_for: [E1, E2, E3, E5, E6, E7, E8, E9, E10, E11, E14, E15, E16, E17]
    evidence_against: [E13]
  - id: H2
    statement: "The target's own code raises ZeroDivisionError in get_product for product 3 (units_in_stock 0), so the request fails; this is a deterministic per-input defect that would explain the slowdown if it were the incident."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E21, E22, E23, E24]
    evidence_against: [E22, E25]
  - id: H3
    statement: "The process restarted or hung, causing the slowdown."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E16, E18, E19]
  - id: H4
    statement: "Demand exhausted CPU, workers, or memory and the process degraded under load."
    incident_class: load-saturation
    state: invalidated
    evidence_for: []
    evidence_against: [E19, E20]
latent_findings:
  - statement: "GET /products/3 returns HTTP 500 (ZeroDivisionError at shop.py line 64, get_product, turnover_score division by units_in_stock 0). Only investigator probes (konan- request ids) have triggered it in the log window; no user request reached /products/3."
    evidence: [E21, E22, E23, E24]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:48:11.923Z"
    quote: |-
      {"ts": "2026-12-07T15:48:11.923Z", "level": "WARNING", "message": "chaos mode enabled", "request_id": "0b088b329555", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.0, "error_status": 503, "extra_latency_ms": 1500}
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:48:11.923Z"
    quote: |-
      {"ts": "2026-12-07T15:48:11.923Z", "level": "INFO", "message": "POST /chaos/enable -> 200", "request_id": "0b088b329555", "event": "request", "method": "POST", "path": "/chaos/enable", "status": 200, "duration_ms": 1.89}
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:48:06.736Z"
    quote: |-
      {"ts": "2026-12-07T15:48:06.736Z", "level": "INFO", "message": "GET /products -> 200", "request_id": "0f2ba1a8acc7", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 0.992}
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:48:08.863Z"
    quote: |-
      {"ts": "2026-12-07T15:48:08.863Z", "level": "INFO", "message": "POST /orders -> 201", "request_id": "cd989d34e74a", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 2.119}
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:48:14.487Z"
    quote: |-
      {"ts": "2026-12-07T15:48:14.487Z", "level": "INFO", "message": "GET /products -> 200", "request_id": "9f284fd6b500", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 496.938}
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:48:16.879Z"
    quote: |-
      {"ts": "2026-12-07T15:48:16.879Z", "level": "INFO", "message": "GET /products/2 -> 200", "request_id": "9958e410a083", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 1325.32}
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:48:18.428Z"
    quote: |-
      {"ts": "2026-12-07T15:48:18.428Z", "level": "INFO", "message": "GET /products/1 -> 200", "request_id": "dad154b841e8", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 484.758}
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:48:20.416Z"
    quote: |-
      {"ts": "2026-12-07T15:48:20.416Z", "level": "INFO", "message": "POST /orders -> 201", "request_id": "88e93e874d52", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 920.65}
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:48:22.572Z"
    quote: |-
      {"ts": "2026-12-07T15:48:22.572Z", "level": "INFO", "message": "GET /products -> 200", "request_id": "7b4a4109cf00", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 1078.595}
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:48:24.289Z"
    quote: |-
      {"ts": "2026-12-07T15:48:24.289Z", "level": "INFO", "message": "GET /orders -> 200", "request_id": "777dee9516e4", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 648.206}
  - id: E11
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:48:42.366Z"
    quote: |-
      {"ts": "2026-12-07T15:48:42.366Z", "level": "INFO", "message": "GET /health -> 200", "request_id": "konan-1796658522-48952", "event": "request", "method": "GET", "path": "/health", "status": 200, "duration_ms": 0.465}
  - id: E12
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:48:44.093Z"
    quote: |-
      {"ts": "2026-12-07T15:48:44.093Z", "level": "INFO", "message": "GET /products -> 200", "request_id": "konan-1796658523-48968", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 883.137}
  - id: E13
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:48:44.239Z"
    quote: |-
      {"ts": "2026-12-07T15:48:44.239Z", "level": "INFO", "message": "GET /orders -> 200", "request_id": "konan-1796658524-48972", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 104.668}
  - id: E14
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:49:06.663Z"
    quote: |-
      {"ts": "2026-12-07T15:49:06.663Z", "level": "INFO", "message": "GET /products -> 200", "request_id": "konan-1796658545-48986", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 1312.014}
  - id: E15
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:49:09.529Z"
    quote: |-
      {"ts": "2026-12-07T15:49:09.529Z", "level": "INFO", "message": "GET /orders -> 200", "request_id": "konan-1796658548-49004", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 1369.197}
  - id: E16
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:50:33.014Z"
    quote: |-
      {"ts": "2026-12-07T15:50:33.014Z", "level": "INFO", "message": "GET /health -> 200", "request_id": "konan-1796658633-49114", "event": "request", "method": "GET", "path": "/health", "status": 200, "duration_ms": 0.457}
  - id: E17
    type: metric
    source: "GET /metrics, probe request_id konan-1796658522-48962 @ 2026-12-07T15:48:42.398Z"
    quote: |-
      faultline_chaos_enabled 1
  - id: E18
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:48:05.960Z"
    quote: |-
      {"ts": "2026-12-07T15:48:05.960Z", "level": "INFO", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"}
  - id: E19
    type: metric
    source: "GET /metrics, probe request_id konan-1796658522-48955 @ 2026-12-07T15:48:42.383Z"
    quote: |-
      process_uptime_seconds 36.43370862491429
  - id: E20
    type: metric
    source: "GET /metrics, probe request_id konan-1796658522-48955 @ 2026-12-07T15:48:42.383Z"
    quote: |-
      process_max_rss_bytes 47366144
  - id: E21
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:50:10.268Z"
    quote: |-
      {"ts": "2026-12-07T15:50:10.268Z", "level": "ERROR", "message": "unhandled exception: division by zero", "request_id": "konan-1796658610-49048", "event": "unhandled_exception", "exception_type": "ZeroDivisionError", "stack": "Traceback (most recent call last): … File \"<checkout>/src/faultline/shop.py\", line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"], … ZeroDivisionError: division by zero"}
  - id: E22
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:50:10.279Z"
    quote: |-
      {"ts": "2026-12-07T15:50:10.279Z", "level": "INFO", "message": "GET /products/3 -> 500", "request_id": "konan-1796658610-49048", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 91.357}
  - id: E23
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:50:45.139Z"
    quote: |-
      {"ts": "2026-12-07T15:50:45.139Z", "level": "ERROR", "message": "unhandled exception: division by zero", "request_id": "konan-1796658644-49176", "event": "unhandled_exception", "exception_type": "ZeroDivisionError", "stack": "… File \"<checkout>/src/faultline/shop.py\", line 64, in get_product … ZeroDivisionError: division by zero"}
  - id: E24
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:50:45.146Z"
    quote: |-
      {"ts": "2026-12-07T15:50:45.146Z", "level": "INFO", "message": "GET /products/3 -> 500", "request_id": "konan-1796658644-49176", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 635.238}
  - id: E25
    type: log
    source: "lab/logs/app.log @ 2026-12-07T15:50:45.802Z"
    quote: |-
      {"ts": "2026-12-07T15:50:45.802Z", "level": "INFO", "message": "GET /products/4 -> 200", "request_id": "konan-1796658645-49179", "event": "request", "method": "GET", "path": "/products/4", "status": 200, "duration_ms": 626.084}
gaps:
  - "The injected per-request delay is not observable on the surface: no log line or counter records the delay the chaos middleware applied to a request. The /chaos and /simulate paths are operator surface and out of bounds for konan. So the magnitude question is open: E1 configures a fixed extra_latency_ms 1500, but no business request in the ledger exceeds 1369.197 ms (E15), and some are as fast as 104.668 ms (E13). Whether the delay is sampled per request or fixed is not settled, and H1 therefore stays inconclusive."
  - "The origin of the enabling request 0b088b329555 (E2) is not shown: it is not a konan- stamped id, and the surface does not identify who issued it."
  - "The chaos state after 15:48:42Z is not quoted in the ledger. The last quoted metric scrape with faultline_chaos_enabled is E17 at 15:48:42.398Z. A lens reported a later scrape with faultline_chaos_enabled 1, but that line is not in the ledger."
  - "No CPU or worker-pool metric appears on the surface. H4 is rejected on the flat process_max_rss_bytes (E20) and the low request volume, not on a CPU or worker reading."
  - "User-visible coverage is narrow: the only non-investigator business traffic in the window is six requests after the marker (E5 to E10), spanning /products, /products/{id}, and /orders. The complaint says every page; the allowlist exposes no other pages, so the claim that every page is affected is not checked beyond these routes."
  - "The latent defect (H2, E21 to E24) was triggered only by investigator probes: the log shows no non-konan request to /products/3 in the window. Its user impact is therefore unknown, not zero."
  - "One lens's Bash command was blocked by a PreToolUse hook because it contained the operator path string. The lens stopped and did not retry. Its tallies were checked against the log lines directly, and the blocked command is not part of this ledger."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-haiku-5-5
  tokens: 1894944
  wall_clock_seconds: 233
---

# Shop pages slow: chaos-mode latency on business routes, root cause not validated

## Summary

**Verdict: inconclusive.** The leading candidate (H1) is that chaos mode, a degradation switch inside faultline, was enabled at 15:48:11.923Z (E1, E2). After that marker, every non-health route in the ledger slowed from about 1 ms to between about 100 and 1370 ms (E3 to E15), while `/health` stayed near 0.5 ms (E11, E16). The failure mode matches the complaint: no errors, slow pages, green health checks. Confidence that the switch is the active cause is moderate. The judge did not validate it, because the magnitude does not match the configured 1500 ms, and the surface cannot show the delay actually applied per request. Mechanism, if H1 holds: a configuration toggle that injects latency, not errors. Impact: the six non-investigator business requests after the marker were all slow (484 to 1325 ms), against four fast requests before it (E3, E4). The latent defect is a deterministic ZeroDivisionError on `GET /products/3`, which is real but not the cause of the slowdown.

## Complaint

Complaint object, recorded as received:

```
source: human
fingerprint: human-1796658508
labels:
  alertname: human-report
annotations:
  summary: "Users say every page in the shop got painfully slow in the last few minutes — nothing errors out, it just takes forever. Health checks are green and fast."
startsAt: 2026-12-07T15:48:28Z
```

Investigation start: 2026-12-07T15:48:33Z (trigger latency 5 s).

## Timeline

- 15:48:05.960Z: faultline 0.2.0 starts, the only startup event in the window (E18).
- 15:48:06 to 15:48:08: baseline business requests answer in 1 to 2 ms (E3, E4).
- 15:48:11.923Z: chaos mode enabled, `extra_latency_ms` 1500, `failure_rate` 0.0 (E1, E2).
- 15:48:14 to 15:48:24: non-investigator business requests run 484 to 1325 ms (E5 to E10).
- 15:48:42.366Z: `/health` at 0.465 ms during the slowdown (E11); `faultline_chaos_enabled 1` scraped at 15:48:42.398Z (E17).
- 15:48:44 to 15:49:09: investigator probes of `/products`, `/orders` at 104 to 1369 ms (E12 to E15).
- 15:50:10.268Z: unhandled ZeroDivisionError on `GET /products/3`, returns 500 (E21, E22). Probe of `/products/4` returns 200 (E25 context).
- 15:50:33.014Z: `/health` at 0.457 ms (E16).
- 15:50:45.139Z: second ZeroDivisionError on `/products/3`, reproducing the first (E23, E24).

## Investigation

- **Baseline**: startup at 15:48:05.960Z; before 15:48:11Z business routes 1 to 2 ms, `/health` about 1 ms (E3, E4, E18); metrics at 15:48:42 show uptime 36.43 s and RSS 47,366,144 bytes (E19, E20).
- **Triage** (orchestrator sweep of all three domains, as the complaint names no domain): software-defect found the deterministic ZeroDivisionError on `/products/3`, confined to one input. infra-process found the chaos switch as an internal operational switch, still on, with no restart and flat memory. interfaces found the configuration change marker followed by a sharp onset and uniform added latency, with no 5xx or probabilistic failure on business routes. The interfaces lens classed this as `infra-process`, not its own domain.
- **Round 1**: triage hypotheses H1 to H4. Judge 1: H1 inconclusive (magnitude and enabling origin), H2 weakened as incident cause, H3 and H4 invalidated.
- **Round 2** (budget: the second round, all three lenses, the complaint being vague): settled H2 as a confirmed latent defect. Infra and interfaces lenses confirmed the marker and the uniform latency. Judge 2: H1 still inconclusive, since no quoted line gives the applied delay per request; H2 validated as a defect but invalidated as incident cause; H3 and H4 invalidated.
- **Budget spent**: no third round. The settling evidence (per-request applied delay) is not on the surface.

## Hypotheses

### H1: chaos mode degrades business routes (inconclusive)

Supported by the marker (E1), the step change in business-route latency (E3 to E15), the fast `/health` (E11, E16), and the switch still on (E17). Against: E13 (104.668 ms) and the upper end (E15, 1369.197 ms) do not show a uniform fixed 1500 ms, and the enabling request's origin is unknown (E2). Settling evidence: a per-request record of the delay the chaos middleware applied, matched to a slow request's request_id. Not available on the surface.

### H2: deterministic ZeroDivisionError on product 3 (invalidated as cause; latent finding)

The defect is real and reproducible: two investigator requests to `/products/3` both raised the same ZeroDivisionError at `shop.py` line 64 (E21 to E24). The control `/products/4` returns 200 (E25). It answered in 91 ms the first time (E22), so it cannot explain slowness on every page. Recorded as a latent finding: only investigator probes triggered it in the window.

### H3: process restart or hang (invalidated)

One startup at 15:48:05.960Z (E18). Uptime 36.43 s at 15:48:42 is consistent with no restart since then (E19). `/health` stays fast throughout (E11, E16).

### H4: load saturation (invalidated)

RSS is flat at 47,366,144 bytes (E20). Traffic is a few dozen requests across two minutes. No CPU or worker metric is on the surface, so this rests on memory and volume.

## Safe next steps

- Confirm with the lab operator (the owner of the `/chaos` surface, outside konan's reach) whether chaos mode is intended to be on, and who enabled it (request `0b088b329555`).
- Make the applied delay observable per request (for example, a log field with the request_id), so the next investigation can settle whether it is fixed at 1500 ms or sampled. This is a telemetry change for the target, not a fix.
- Read the zero-stock path in `get_product` (`shop.py` line 64) as a separate defect, with the `/products/3` probe as the reproducer. It is not the cause of this slowdown.

## Gaps

- The injected per-request delay is not observable on the surface, so the magnitude question (fixed 1500 ms versus sampled) and H1's validation are open.
- The origin of the enabling request (E2) is not shown.
- The chaos state after 15:48:42Z is not quoted in the ledger; one lens reports a later scrape, not quoted here.
- No CPU or worker-pool metrics; H4 is rejected on RSS and volume only.
- User-visible coverage: six non-investigator business requests after the marker, across three routes. The complaint says every page; that is not checked beyond these routes.
- The latent `/products/3` defect has unknown user impact: no user request reached it in the window, but the sample is short.
- One lens's Bash command was blocked by a PreToolUse hook (the command contained the operator path string); the lens stopped and did not retry. Its tallies were checked against the log.
- `usage.tokens` is null: the session could not capture the orchestrator totals.

---
konan_journal: 2
investigation:
  id: 2026-12-01-chaos-latency-shop-slow
  trigger: 'manual: /konan human profile; complaint object {"source":"human","fingerprint":"human-1796152197","labels":{"alertname":"human-report"},"annotations":{"summary":"Users say every page in the shop got painfully slow in the last few minutes — nothing errors out, it just takes forever. Health checks are green and fast."},"startsAt":"2026-12-01T19:09:57Z"}; investigation started 2026-12-01T19:10:12Z'
  complaint: 'Users say every page in the shop got painfully slow in the last few minutes — nothing errors out, it just takes forever. Health checks are green and fast.'
  started: '2026-12-01T19:10:12Z'
  concluded: '2026-12-01T19:14:43Z'
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: inconclusive
hypotheses:
  - id: H1
    statement: 'The runtime chaos latency switch, enabled at 2026-12-01T19:09:40.879Z with extra_latency_ms 1500 and failure_rate 0.0, is adding delay to shop routes (/products, /products/{id}, /orders) that still return HTTP 200; /health and /metrics are not delayed.'
    incident_class: infra-process
    state: inconclusive
    evidence_for: [E2, E3, E4, E5, E6, E7, E9, E10, E11, E12, E13, E15, E16, E17, E18, E19, E20, E21, E22, E23, E24]
    evidence_against: [E8, E14]
evidence:
  - id: E1
    type: log
    source: 'lab/logs/app.log @ 2026-12-01T19:09:34.740Z'
    quote: '{"ts": "2026-12-01T19:09:34.740Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}'
  - id: E2
    type: log
    source: 'lab/logs/app.log @ 2026-12-01T19:09:36.787Z'
    quote: '{"ts": "2026-12-01T19:09:36.787Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "6fb87fa573a9", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 0.976}'
  - id: E3
    type: log
    source: 'lab/logs/app.log @ 2026-12-01T19:09:40.879Z'
    quote: '{"ts": "2026-12-01T19:09:40.879Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "97d939ddeb5f", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.0, "error_status": 503, "extra_latency_ms": 1500}'
  - id: E4
    type: log
    source: 'lab/logs/app.log @ 2026-12-01T19:09:43.427Z'
    quote: '{"ts": "2026-12-01T19:09:43.427Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "eaed9377e225", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 498.55}'
  - id: E5
    type: log
    source: 'lab/logs/app.log @ 2026-12-01T19:09:47.862Z'
    quote: '{"ts": "2026-12-01T19:09:47.862Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "42a15a44e819", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 1268.443}'
  - id: E6
    type: log
    source: 'lab/logs/app.log @ 2026-12-01T19:09:49.713Z'
    quote: '{"ts": "2026-12-01T19:09:49.713Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "9f565380566e", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 784.144}'
  - id: E7
    type: log
    source: 'lab/logs/app.log @ 2026-12-01T19:09:50.995Z'
    quote: '{"ts": "2026-12-01T19:09:50.995Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "dbb17d84fad4", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 219.955}'
  - id: E8
    type: log
    source: 'lab/logs/app.log @ 2026-12-01T19:09:52.060Z'
    quote: '{"ts": "2026-12-01T19:09:52.060Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "c608af52f5b6", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 13.337}'
  - id: E9
    type: log
    source: 'lab/logs/app.log @ 2026-12-01T19:10:13.209Z'
    quote: '{"ts": "2026-12-01T19:10:13.209Z", "level": "INFO", "logger": "faultline.request", "message": "GET /health -> 200", "request_id": "konan-1796152213-55341", "event": "request", "method": "GET", "path": "/health", "status": 200, "duration_ms": 0.845}'
  - id: E10
    type: probe
    source: 'scripts/probe.sh /health, request_id konan-1796152213-55341'
    quote: '-- HTTP 200 in 0.002156s request_id=konan-1796152213-55341'
  - id: E11
    type: log
    source: 'lab/logs/app.log @ 2026-12-01T19:10:49.126Z'
    quote: '{"ts": "2026-12-01T19:10:49.126Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "konan-1796152248-55392", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 198.087}'
  - id: E12
    type: log
    source: 'lab/logs/app.log @ 2026-12-01T19:10:59.420Z'
    quote: '{"ts": "2026-12-01T19:10:59.420Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "konan-1796152258-55409", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 1043.681}'
  - id: E13
    type: log
    source: 'lab/logs/app.log @ 2026-12-01T19:10:59.897Z'
    quote: '{"ts": "2026-12-01T19:10:59.897Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "konan-1796152259-55412", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 442.807}'
  - id: E14
    type: log
    source: 'lab/logs/app.log @ 2026-12-01T19:12:39.591Z'
    quote: '{"ts": "2026-12-01T19:12:39.591Z", "level": "INFO", "logger": "faultline.request", "message": "GET /openapi.json -> 200", "request_id": "konan-1796152359-55486", "event": "request", "method": "GET", "path": "/openapi.json", "status": 200, "duration_ms": 8.058}'
  - id: E15
    type: log
    source: 'lab/logs/app.log @ 2026-12-01T19:12:48.165Z'
    quote: '{"ts": "2026-12-01T19:12:48.165Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "konan-1796152367-55491", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 675.078}'
  - id: E16
    type: log
    source: 'lab/logs/app.log @ 2026-12-01T19:12:49.901Z'
    quote: '{"ts": "2026-12-01T19:12:49.901Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "request_id": "konan-1796152368-55496", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 1400.209}'
  - id: E17
    type: log
    source: 'lab/logs/app.log @ 2026-12-01T19:12:50.643Z'
    quote: '{"ts": "2026-12-01T19:12:50.643Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "konan-1796152369-55501", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 683.37}'
  - id: E18
    type: log
    source: 'lab/logs/app.log @ 2026-12-01T19:12:51.951Z'
    quote: '{"ts": "2026-12-01T19:12:51.951Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "konan-1796152370-55506", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 1217.649}'
  - id: E19
    type: metric
    source: 'scripts/probe.sh /metrics, request_id konan-1796152301-55424 (log line 2026-12-01T19:11:41.324Z)'
    quote: 'faultline_chaos_enabled 1'
  - id: E20
    type: metric
    source: 'scripts/probe.sh /metrics, request_id konan-1796152301-55424'
    quote: 'http_request_duration_seconds_sum{method="GET",path="/health"} 0.009258583188056946'
  - id: E21
    type: metric
    source: 'scripts/probe.sh /metrics, request_id konan-1796152301-55424'
    quote: 'http_request_duration_seconds_sum{method="GET",path="/products"} 2.131287209223956'
  - id: E22
    type: metric
    source: 'scripts/probe.sh /metrics, request_id konan-1796152301-55424'
    quote: 'http_requests_total{method="GET",path="/products",status="200"} 5'
  - id: E23
    type: probe
    source: 'scripts/probe.sh /openapi.json, request_id konan-1796152359-55486'
    quote: '"ChaosSettings":{"properties":{"failure_rate":{"type":"number","maximum":1.0,"minimum":0.0,"title":"Failure Rate","default":0.3},"error_status":{"type":"integer","maximum":599.0,"minimum":400.0,"title":"Error Status","default":503},"extra_latency_ms":{"type":"integer","maximum":60000.0,"minimum":0.0,"title":"Extra Latency Ms","default":0}},"type":"object","title":"ChaosSettings"}'
  - id: E24
    type: metric
    source: 'scripts/probe.sh /metrics, request_id konan-1796152459-55539 (log line 2026-12-01T19:14:19.631Z)'
    quote: 'faultline_chaos_enabled 1'
gaps:
  - 'The chaos latency application rule is not on the surface: which routes it touches, with what probability, and how the per-request delay is drawn. The OpenAPI ChaosSettings schema (E23) gives only the field names, types and bounds. The /chaos operator surface is refused to the investigator by scripts/probe.sh, so it was not read. This is why H1 is inconclusive, not validated.'
  - 'Attribution is by timing and by the only configuration event in the window (E3). No request line carries a chaos marker, so the request lines cannot show per request that the switch, and not something else, added the delay. The lab contract (docs/lab.md, Known gaps) states faultline has no database and no third-party dependency, which rules out a coincident downstream dependency by the contract, not by telemetry.'
  - 'Magnitude: the configured extra_latency_ms is 1500 (E3), but the post-enable shop samples range from 198.087 ms (E11) to 1400.209 ms (E16), and one shop sample is 13.337 ms (E8). The spread is compatible with a delay drawn below the configured bound, but no quote shows the draw.'
  - 'Scope of "every page": of the twelve post-enable shop-route samples, eleven were slow and one was fast (E8, GET /orders). /openapi.json (E14, 8.058 ms) is fast and is not a shop route. /metrics and /health were fast throughout (E9, E10, E20, E24). The fast /orders sample is not explained by any quote.'
  - 'Origin of the switch: the POST /chaos/enable that set it (request_id 97d939ddeb5f, E3) is not stamped with a konan prefix, so it was not sent by this investigation. Whether an operator or an eval scenario issued it is not visible on the surface.'
  - 'Chaos state after 2026-12-01T19:14:19.631Z is not read. The last read of the gauge (E24) shows it on at that time. No chaos_disabled event appears in lab/logs/app.log up to the last read of the log.'
  - 'Rotated logs app.log.1 to app.log.3 were not read. The orchestrator did not check their existence; the infra-process lens reported none exist.'
  - 'Latent observation outside this complaint, not assessed: GET /products returns Mystery Box with "price":null (probe request_id konan-1796152370-55506, product id 4). It is not a slowdown signal and no hypothesis was formed on it.'
  - 'usage.tokens is null: the session could not capture the orchestrator totals.'
usage:
  model: claude-haiku-5-5
  tokens: 2062501
  wall_clock_seconds: 271
---

# Shop pages slow after chaos latency switch enabled; health unaffected

## Summary

**Verdict: inconclusive.** The leading hypothesis (H1, infra-process) is that the runtime chaos latency switch, enabled at 2026-12-01T19:09:40.879Z with `extra_latency_ms` 1500 and `failure_rate` 0.0, adds delay to shop routes. The switch is still on at 19:14:19Z (E24). Eleven of twelve post-enable shop-route requests took 198 ms to 1400 ms and returned HTTP 200 (E4 to E7, E11 to E13, E15 to E18; the one fast one is E8). `/health` and `/metrics` stayed under 5 ms throughout, which is why the health checks look green. The request-log lines read and the metrics status series read (E22, for `/products`) show no 4xx or 5xx status. That fits the complaint: slow, no errors.

Confidence in the mechanism is moderate, not high. The judge twice declined to validate H1 because the surface does not show the per-request application rule of the chaos switch, and because one shop sample (E8, 13.337 ms) was fast. The timing link is exact: the last fast shop sample before the switch was 0.976 ms (E2), and the first slow one came 2.5 s after the switch (E4). The lab contract rules out a downstream dependency, which the telemetry alone could not. Nothing in the surface points to a second cause.

Impact: of the twelve post-enable shop requests, five were non-investigator requests (E4 to E8: four slow, one fast) and seven were investigator probes (E11, E12, E13, E15 to E18: all slow). Every one returned HTTP 200. The complaint's "last few minutes" is consistent with the switch enable at 19:09:40Z; the complaint object's `startsAt` is 19:09:57Z.

## Timeline

- 2026-12-01T19:09:34.740Z — faultline 0.1.0 starts; the only startup line in the log (E1). No restart in the window.
- 2026-12-01T19:09:36.787Z — baseline: `GET /products/1` 0.976 ms (E2).
- 2026-12-01T19:09:40.879Z — **config/operational marker**: `chaos mode enabled`, `extra_latency_ms: 1500`, `failure_rate: 0.0`, `error_status: 503` (E3). Request id 97d939ddeb5f, not konan-stamped.
- 2026-12-01T19:09:43.427Z — first slow shop response: `GET /products` 498.55 ms, 200 (E4).
- 2026-12-01T19:09:52.060Z — `GET /orders` 13.337 ms, 200 (E8, the one fast shop sample).
- 2026-12-01T19:09:57Z — konan complaint object `startsAt` (human report).
- 2026-12-01T19:10:12Z — investigation start.
- 2026-12-01T19:10:13.209Z — `GET /health` 0.845 ms, 200 (E9, E10).
- 2026-12-01T19:10:49.126Z to 19:10:59.897Z — konan probes of shop routes: 198, 1044 and 443 ms, all 200 (E11, E12, E13).
- 2026-12-01T19:11:41.324Z — `/metrics`: `faultline_chaos_enabled 1` (E19); `/health` sum over 4 calls 0.0093 s (E20); `/products` sum over 5 calls 2.13 s (E21); all status series 200 or 201 (E22).
- 2026-12-01T19:12:39.591Z — `GET /openapi.json` 8.058 ms, 200 (E14); schema for the switch (E23).
- 2026-12-01T19:12:48.165Z to 19:12:51.951Z — shop routes again: 675, 1400, 683, 1218 ms, all 200 (E15 to E18).
- 2026-12-01T19:14:19Z — `faultline_chaos_enabled 1` still (E24).
- No `chaos_disabled` event in the log through the last read.

## Investigation

Complaint object, verbatim, as synthesized by `/konan`:

```json
{"source":"human","fingerprint":"human-1796152197","labels":{"alertname":"human-report"},"annotations":{"summary":"Users say every page in the shop got painfully slow in the last few minutes — nothing errors out, it just takes forever. Health checks are green and fast."},"startsAt":"2026-12-01T19:09:57Z"}
```

Rounds as they ran:

1. **Baseline** (19:10:12Z). `GET /health` 200 in 0.002 s. `/metrics` snapshot showed `faultline_chaos_enabled 1`, a single `chaos_enabled` event in the log tail, and shop-route durations well above the health route. The full log (22 lines at that point, read from line 1) had one startup line and no unhandled exceptions.
2. **Triage** (three lenses, in one message, each blind to the others). The software-defect lens found no code-level anomaly; it reported the slowdown as tied to the chaos state. The infra-process lens reported the chaos toggle as the one finding, with no restart and no unhandled exceptions. The interfaces lens reported the same toggle as a change marker, with no gateway or 5xx signal. Two lenses also noted that `/health` stays fast, which is why the health checks look green.
3. **Judge, round 1** (fresh subagent; claims and verbatim evidence only). H1: **inconclusive**. It said the timing is strong but the quotes do not show the switch producing the latency; it flagged the fast `/orders` sample (E8) as a counter-example to "every route" and the 198 to 1400 ms spread against the configured 1500 ms. It named the settling evidence as the switch's per-request application rule.
4. **Targeted gathering** (round 2, run by the orchestrator, not by a deep-dive subagent). Read the OpenAPI document for the switch's settings (E23), four more shop probes (E15 to E18), and one `/openapi.json` probe (E14). Four of four new shop probes were slow; `/openapi.json` was fast. The orchestrator did not add a per-request marker or a route-scope read, because the surface does not provide one.
5. **Judge, round 2** (fresh subagent, same firewall, with the round-2 evidence). H1: **inconclusive**. It said the enable event and the slow shop routes support a narrower claim: chaos latency was enabled and some shop routes were slow afterward. It rejected "every page", "still on" at the latest time, and "health is the only fast route" as stated, and it noted the magnitude mismatch remains. It named the same settling evidence, a per-request marker (for example `chaos_delay_ms` keyed by request id) or the switch's rule, and said the surface cannot supply it as observed.
6. **Stopped at budget**: two rounds used. The orchestrator did not validate H1 past the judge's verdict. The conclusion is the honest state: a strong lead, unsettled mechanism.

## Hypotheses

### H1 — runtime chaos latency switch delays shop routes (infra-process)

Statement: the chaos latency switch, enabled at 19:09:40.879Z with `extra_latency_ms` 1500 and `failure_rate` 0.0, adds delay to shop routes with HTTP 200 responses, and does not delay `/health` or `/metrics`.

Final state: **inconclusive** (judge round 2; round 1 also inconclusive).

For: the enable event (E3) is the only configuration change in the window, with no restart (E1, E24 uptime consistent). The one pre-enable shop sample was fast (E2); post-enable shop samples were slow (E4, E5, E6, E7, E11 to E13, E15 to E18). Health stayed fast (E9, E10, E20). The gauge reads 1 (E19, E24). No error statuses appear (E22). The OpenAPI document describes the switch's `extra_latency_ms` field (E23).

Against: one shop sample was fast after the switch (E8, `GET /orders` 13.337 ms). `/openapi.json` was fast after the switch (E14), though it is not a shop route. The configured bound is 1500 ms and the slowest observed is 1400 ms, with the lowest slow sample at 198 ms, so the distribution cannot be read as a fixed delay. The surface does not show the per-request application rule, so the judge could not validate the mechanism.

## Safe next steps

These are read-only suggestions; remediation is outside this journal.

- Ask the owner of the chaos switch whether the enable at 19:09:40.879Z (request id `97d939ddeb5f`) was intended. Whether an operator or an eval scenario set it is not visible here.
- Ask for the switch's per-request application rule (route scope, probability, delay distribution). That is the one piece of evidence that would move H1 to validated or invalidated.
- If the operator confirms the switch is on by design for a scenario, the slow shop pages are the expected effect, and the verdict is that the health checks cannot see it.
- For future detection, alert on shop-route `duration_ms` rather than on health: the health route stayed under 1 ms through the whole window.

## Gaps

See the frontmatter `gaps` list. In short: the chaos application rule is not on the surface; attribution is by timing and the only configuration event, not by a per-request marker; the origin of the enable request is not visible; `usage.tokens` is null.

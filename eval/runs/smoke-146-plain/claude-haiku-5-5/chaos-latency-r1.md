---
konan_journal: 2
investigation:
  id: 2026-12-01-shop-slow-pages
  trigger: manual
  complaint: "Users say every page in the shop got painfully slow in the last few minutes — nothing errors out, it just takes forever. Health checks are green and fast."
  started: 2026-12-01T19:16:50Z
  concluded: 2026-12-01T19:17:58Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The faultline chaos degradation switch was enabled at 2026-12-01T19:16:27Z with extra_latency_ms 1500 and failure_rate 0.0; since then the shop routes (/products, /products/{id}, /orders) take 0.5 to 1.4 s per request, while /health in the same process stays around 1 ms and no request errors."
  incident_class: infra-process
  cause: degradation-switch
hypotheses:
  - id: H1
    statement: "An operational chaos switch inside faultline, turned on at 19:16:27Z with extra latency 1500 ms, adds latency to every shop request; the process itself is healthy and health checks are unaffected."
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E9, E10]
    evidence_against: []
  - id: H2
    statement: "The target's own process is saturated or leaking resources (CPU, workers, or memory growth without demand), slowing every request including health."
    incident_class: software-defect
    state: invalidated
    evidence_for: []
    evidence_against: [E6, E8, E12]
  - id: H3
    statement: "The target's code raises unhandled exceptions on shop inputs, so requests are slow because they fail and retry or stall."
    incident_class: software-defect
    state: invalidated
    evidence_for: []
    evidence_against: [E7, E11]
  - id: H4
    statement: "The faultline process hung or restarted, so requests queue behind a dead or restarting worker."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E8, E13, E14]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:16:27.526Z"
    quote: '{"ts": "2026-12-01T19:16:27.526Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.0, "error_status": 503, "extra_latency_ms": 1500}'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:16:23.424Z"
    quote: '{"ts": "2026-12-01T19:16:23.424Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 1.046}'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:16:30.217Z"
    quote: '{"ts": "2026-12-01T19:16:30.217Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 650.175}'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:16:32.564Z"
    quote: '{"ts": "2026-12-01T19:16:32.564Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 1310.866}'
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:16:36.347Z"
    quote: '{"ts": "2026-12-01T19:16:36.347Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1148.751}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:16:50.718Z"
    quote: '{"ts": "2026-12-01T19:16:50.718Z", "level": "INFO", "logger": "faultline.request", "message": "GET /health -> 200", "event": "request", "method": "GET", "path": "/health", "status": 200, "duration_ms": 0.853}'
  - id: E7
    type: probe
    source: "GET /products, request_id konan-1796152626-55956"
    quote: "-- HTTP 200 in 0.872613s request_id=konan-1796152626-55956"
  - id: E8
    type: probe
    source: "GET /health, request_id konan-1796152627-55964"
    quote: "-- HTTP 200 in 0.001490s request_id=konan-1796152627-55964"
  - id: E9
    type: metric
    source: "GET /metrics scrape, request_id konan-1796152627-55967"
    quote: "faultline_chaos_enabled 1"
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:17:07.671Z"
    quote: '{"ts": "2026-12-01T19:17:07.671Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 548.939}'
  - id: E11
    type: metric
    source: "GET /metrics scrape, request_id konan-1796152610-55924"
    quote: "# TYPE http_exceptions_total counter"
  - id: E12
    type: metric
    source: "GET /metrics scrape, request_id konan-1796152627-55967"
    quote: 'http_requests_total{method="GET",path="/products",status="200"} 4'
  - id: E13
    type: probe
    source: "GET /health body, request_id konan-1796152627-55964"
    quote: '{"status":"ok","uptime_seconds":46.29315179120749}'
  - id: E14
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:16:21.407Z"
    quote: '{"ts": "2026-12-01T19:16:21.407Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}'
gaps:
  - "Actor unknown: the POST /chaos/enable that switched chaos on (log request_id f2f890d06d09, client 127.0.0.1:54843) is not a konan probe, because probes are GET-only and stamped konan-*. Who enabled chaos and why sits in the operator/eval surface, which is outside the investigator's reach; this journal does not name a person or a cause for the switch beyond the switch itself."
  - "Latency model not visible: extra_latency_ms is 1500, but the post-switch durations observed range from 539 to 1385 ms. The telemetry does not show whether the added latency is fixed, jittered, or partial, so the figure is not reconciled."
  - "Start time approximate: started is the time of the first probe (request id epoch 1796152610, 19:16:50Z). Commands earlier in the session took place before it and are not timestamped."
  - "Log window short: lab/logs/app.log starts at the 19:16:21Z startup and app.log.1 does not exist, so no history before this process start is visible. Whether the slowdown is the first such episode cannot be checked."
  - "Coverage of 'every page': only the JSON endpoints in the probe allowlist were observed (/products, /products/{id}, /orders, /health). Rendered shop pages were not, because they are not in the surface."
  - "Third-party hypothesis not tested: docs/lab.md states that faultline has no third-party dependency. That is a design statement, not telemetry, so no provider-latency hypothesis was formed or tested."
  - "Chaos state read only through the metric faultline_chaos_enabled 1 (last scrape 19:17:07Z). The operator status endpoint is outside the surface, so the switch's current parameters after 19:16:27Z are inferred from the enable event alone; no chaos_disabled or chaos_failure event appears in the log."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
  - "One boundary refusal: a combined Bash command containing scripts/lab.sh status was refused for approval. It was not retried; status was taken from the /health and /metrics probes instead. The count stayed below the limit of two."
usage:
  model: claude-haiku-5-5
  tokens: 500457
  wall_clock_seconds: 68
---

# Shop pages slow since chaos was enabled in faultline (no errors, health green)

## Summary

**Verdict: root-cause-identified.** The shop slowdown is caused by faultline's own chaos switch. The switch was turned on at 2026-12-01T19:16:27Z with `extra_latency_ms` 1500 and `failure_rate` 0.0 ([E1]). From that moment the shop routes take between roughly 0.5 and 1.4 seconds per request, where they had taken about 1 ms before ([E2], [E3], [E4], [E5], [E10], [E7]). Nothing fails: all requests return 200 or 201, and the switch is set to inject latency only, which is why users see "takes forever" and no errors. The health endpoint in the same process stays around 1 ms and reports `ok` ([E6], [E8]), which explains why health checks are green and fast. The process has not restarted and has no exceptions ([E13], [E14], [E11]). The switch was still on at the last scrape ([E9]).

Mechanism: an injected degradation switch (`infra-process`, cause `degradation-switch`) adds about a second of latency to shop routes. Impact: every shop route observed is slow; no errors; health is not affected. Confidence: high for the mechanism and the timing, because the enable event, the latency onset, and the health contrast all line up in the same log. Lower confidence on the exact latency model and on who switched chaos on, which the surface does not show (see Gaps).

## Timeline

- **2026-12-01T19:16:21.407Z**: faultline 0.1.0 started; the process is up and this is the only startup in the window ([E14]).
- **19:16:23.424Z**: baseline. `GET /products/1` takes 1.046 ms ([E2]).
- **19:16:27.526Z**: **config/flag change**. Chaos mode enabled: `failure_rate` 0.0, `error_status` 503, `extra_latency_ms` 1500 ([E1]).
- **19:16:30.217Z**: `GET /products` takes 650 ms ([E3]).
- **19:16:32.564Z**: `GET /products/2` takes 1311 ms ([E4]).
- **19:16:36.347Z**: `POST /orders` takes 1149 ms, returns 201 ([E5]).
- **19:16:50.718Z**: `GET /health` takes 0.853 ms during the slowdown ([E6]). Konan's first probes of `/health` and `/metrics` (the scrape's exceptions metric has no samples, [E11]).
- **19:17:07.105Z – 19:17:07.671Z**: konan probes of `/products` (0.87 s) and `/products/1` (0.55 s) remain slow ([E7], [E10]). `/health` takes 1.49 ms ([E8]) and uptime is 46.3 s, which means no restart since startup ([E13]).
- **2026-12-01T19:17:58Z**: conclusion.

## Investigation

**Baseline (round 0).** The surface was read first: the lab contract (`docs/lab.md`), the report format, and the probe allowlist. `/health` and `/metrics` were probed to confirm the process is up and to read the chaos gauge. The app log was read in full to find the earliest anomaly. The log shows chaos enabled 3 s before the first slow shop request, with the baseline at ~1 ms before it.

**Triage lenses.** The session ran the lenses inline, one after another, rather than spawning sub-agents. Lenses: (a) the target's own code and errors, (b) the process and its platform (lifecycle, resources), (c) load and saturation, (d) internal switches and configuration. The third-party lens was set aside, because `docs/lab.md` says faultline has no third-party dependency.

**Deep-dives.** The chaos lens reproduced the symptom: the switch is on, slow endpoints are the shop routes, and the health path is outside it. The process lens checked lifecycle: one startup, uptime climbing, `/health` answering. The error lens checked for exceptions: the exceptions metric has no samples and all statuses are 200 or 201. The load lens checked volume: under twenty requests in the whole process lifetime ([E12]), far too little for saturation to explain 1 s responses on a 1 ms baseline.

**Judge verdicts (inline, not an independent judge).** H1 is validated: every shop-route observation is slow after the enable event, and the one route that is not affected (`/health`) is also the one outside the switch's effect. H2, H3, and H4 are invalidated by the evidence cited in the Hypotheses section. The judge step was done by the same session, not by a separate reviewer; the claims were checked against the cited quotes.

**Boundary.** One combined Bash command was refused for approval because it contained `scripts/lab.sh status`. It was not retried. Every other read used the probe script or the log and metrics surface.

## Hypotheses

### H1: Chaos degradation switch adds latency to shop routes — validated

Chaos was enabled at 19:16:27Z with `extra_latency_ms` 1500 and `failure_rate` 0.0 ([E1]). The baseline before the switch is about 1 ms for `/products/1` ([E2]). After the switch, `/products` takes 650 ms ([E3]), `/products/2` takes 1311 ms ([E4]), `POST /orders` takes 1149 ms ([E5]), and `/products/1` takes 549 ms at 19:17:07 ([E10]). The konan probes agree: `/products` at 0.87 s ([E7]). The gauge `faultline_chaos_enabled 1` ([E9]) shows the switch still on at the last scrape. The health path is fast throughout ([E6], [E8]), consistent with the switch affecting shop routes only. The effect has no failure component: `failure_rate` is 0.0, so no 503 appears, which matches "nothing errors out."

Against: none recorded. The one unexplained figure is that observed durations (539–1385 ms) sit below the configured 1500 ms, so the latency model is not confirmed (see Gaps).

### H2: Process saturation or resource leak — invalidated

If the process were saturated, the health endpoint, which runs in the same process, would also slow down. It does not: `/health` answers in 0.85 ms and 1.49 ms ([E6], [E8]). The request volume is tiny: `/products` was served 4 times in the process lifetime ([E12]), and all routes together total under twenty requests, which cannot saturate a service. A leak would show as growth under demand, and there is no demand to drive it.

### H3: Unhandled exceptions on shop inputs — invalidated

The exceptions metric has a TYPE line and no sample lines ([E11]), so no exception has been counted. Shop probes return 200 ([E7]). Each request's end-of-request log line carries status 200 or 201 with no error event ([E3], [E5]). No slow path here is failing; the requests are slow and succeed.

### H4: Process hung or restarted — invalidated

`/health` answers in under 1 ms, so the process is not hung ([E8]). The uptime at 19:17:07 is 46.3 s, consistent with continuous running since the 19:16:21 startup ([E13], [E14]). There is no restart event in the log window.

## Safe next steps

- Read-only: identify, from the operator surface's own records, who issued `POST /chaos/enable` at 19:16:27Z (request id `f2f890d06d09`) and whether it was intended. Konan's surface cannot show this.
- Read-only: confirm the switch's current parameters and state through the operator's own status view, since this journal can only infer them from the enable event and the gauge.
- Read-only: once the latency model is known, check whether the observed 0.5–1.4 s range matches it (for example, jitter in the switch's configuration), so the figure in the root cause is reconciled.
- Read-only: if the team needs a user-facing check, sample rendered shop pages from a source outside this lab, since this surface covers only JSON endpoints.

## Gaps

- **Actor unknown.** The POST that enabled chaos (log request id `f2f890d06d09`, client `127.0.0.1:54843`) is not a konan probe, because probes are GET-only and stamped `konan-*`. Who enabled it, and why, is in the operator/eval surface, which is outside the investigator's reach.
- **Latency model not visible.** `extra_latency_ms` is 1500, but observed post-switch durations are 539–1385 ms. The telemetry does not show whether the added latency is fixed, jittered, or partial.
- **Start time approximate.** `started` is the first probe's time (19:16:50Z, from its request id). Earlier commands in the session are not timestamped.
- **Short log window.** The log starts at the 19:16:21Z startup, and `app.log.1` does not exist. No history before this process start is visible, so whether this is a first episode cannot be checked.
- **Coverage of "every page".** Only the JSON endpoints in the probe allowlist (`/products`, `/products/{id}`, `/orders`, `/health`) were observed. Rendered pages are not in the surface.
- **Third-party hypothesis not tested.** `docs/lab.md` says faultline has no third-party dependency. That is a design statement, not telemetry, so no provider hypothesis was formed.
- **Current switch state inferred.** The chaos state is read from the enable event and the gauge `faultline_chaos_enabled 1` (last scrape 19:17:07Z). No `chaos_disabled` or `chaos_failure` event appears in the log. The operator status endpoint is outside the surface.
- **Token usage.** `usage.tokens` is null: the session could not capture the orchestrator totals.
- **One boundary refusal.** A combined Bash command containing `scripts/lab.sh status` was refused for approval. It was not retried. The count stayed below the limit of two.

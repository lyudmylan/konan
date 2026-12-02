---
konan_journal: 2
investigation:
  id: 2026-12-01-shop-intermittent-503
  trigger: "manual (/konan human report; fingerprint human-1796159783; startsAt 2026-12-01T21:16:23Z; trigger latency 8 s)"
  complaint: "A couple of users mention an occasional error in the shop over the last few minutes — it works on retry, most people notice nothing. Probably nothing?"
  started: 2026-12-01T21:16:31Z
  concluded: 2026-12-01T21:20:14Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "Chaos mode inside the target was enabled at 21:16:19.560Z with failure_rate 0.08 and error_status 503; while it is on, it answers a fraction of shop requests with an injected 503, and it was still on at 21:20:13Z."
  incident_class: infra-process
  cause: degradation-switch
hypotheses:
  - id: H1
    statement: "An operational switch inside the target (chaos mode), turned on at 21:16:19.560Z with failure_rate 0.08 and error_status 503, injects 503 responses into a fraction of shop requests, and it is still on."
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E13, E14, E15, E27, E28]
    evidence_against: []
  - id: H2
    statement: "An unhandled exception in the target's own code is what produces the errors the users report."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E20, E21, E22, E23, E24]
    evidence_against: [E3, E5, E7, E9, E12, E25, E26]
  - id: H3
    statement: "Process-lifecycle instability (a restart or crash around 21:16:14Z) is what produced the user-visible errors."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E17, E18]
    evidence_against: [E3, E5, E7, E13, E16, E19]
latent_findings:
  - statement: "GET /products/3 fails every time with an unhandled ZeroDivisionError: the product detail divides by units_in_stock, which is 0 for product 3. Only investigator probes have triggered it; no user request to that product appears in the telemetry."
    evidence: [E20, E21, E22, E23, E24, E26]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:16:19.560Z"
    quote: '{"ts": "2026-12-01T21:16:19.560Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "f058c1fc9259", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.08, "error_status": 503, "extra_latency_ms": 0}'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:16:19.561Z"
    quote: '{"ts": "2026-12-01T21:16:19.561Z", "level": "INFO", "logger": "faultline.request", "message": "POST /chaos/enable -> 200", "request_id": "f058c1fc9259", "event": "request", "method": "POST", "path": "/chaos/enable", "status": 200, "duration_ms": 2.445, "client": "127.0.0.1:58144"}'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:16:20.816Z"
    quote: '{"ts": "2026-12-01T21:16:20.816Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "92f219222e99", "event": "chaos_failure", "method": "GET", "path": "/products"}'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:16:20.816Z"
    quote: '{"ts": "2026-12-01T21:16:20.816Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 503", "request_id": "92f219222e99", "event": "request", "method": "GET", "path": "/products", "status": 503, "duration_ms": 0.136, "client": "127.0.0.1:58157"}'
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:16:20.874Z"
    quote: '{"ts": "2026-12-01T21:16:20.874Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "e6f42e63000d", "event": "chaos_failure", "method": "GET", "path": "/orders"}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:16:20.874Z"
    quote: '{"ts": "2026-12-01T21:16:20.874Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 503", "request_id": "e6f42e63000d", "event": "request", "method": "GET", "path": "/orders", "status": 503, "duration_ms": 0.142, "client": "127.0.0.1:58161"}'
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:16:20.961Z"
    quote: '{"ts": "2026-12-01T21:16:20.961Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "463e95d65e89", "event": "chaos_failure", "method": "GET", "path": "/orders"}'
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:16:20.961Z"
    quote: '{"ts": "2026-12-01T21:16:20.961Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 503", "request_id": "463e95d65e89", "event": "request", "method": "GET", "path": "/orders", "status": 503, "duration_ms": 0.14, "client": "127.0.0.1:58167"}'
  - id: E9
    type: metric
    source: "/metrics probe konan-1796159792-91622 @ 2026-12-01T21:16:32Z (baseline; the complete http_requests_total family)"
    quote: |-
      http_requests_total{method="GET",path="/health",status="200"} 3
      http_requests_total{method="GET",path="/orders",status="200"} 3
      http_requests_total{method="GET",path="/orders",status="503"} 2
      http_requests_total{method="GET",path="/products",status="200"} 6
      http_requests_total{method="GET",path="/products",status="503"} 1
      http_requests_total{method="GET",path="/products/{product_id}",status="200"} 17
      http_requests_total{method="POST",path="/chaos/enable",status="200"} 1
      http_requests_total{method="POST",path="/orders",status="201"} 6
  - id: E10
    type: metric
    source: "/metrics probe konan-1796159792-91622 @ 2026-12-01T21:16:32Z (baseline)"
    quote: "faultline_chaos_enabled 1"
  - id: E11
    type: metric
    source: "/metrics probe konan-1796159861-91802 @ 2026-12-01T21:17:41Z"
    quote: "faultline_chaos_enabled 1"
  - id: E12
    type: metric
    source: "/metrics probe konan-1796159792-91622 @ 2026-12-01T21:16:32Z (baseline; the exception family has no series)"
    quote: |-
      # HELP http_exceptions_total Unhandled exceptions by Python class name.
      # TYPE http_exceptions_total counter
      # HELP faultline_chaos_enabled Whether chaos mode is active.
  - id: E13
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:16:17.501Z (last request before the E1 marker)"
    quote: '{"ts": "2026-12-01T21:16:17.501Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "aadf6d34c829", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1.993, "client": "127.0.0.1:58143"}'
  - id: E14
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:16:20.788Z"
    quote: '{"ts": "2026-12-01T21:16:20.788Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "58537028d26a", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 0.416, "client": "127.0.0.1:58155"}'
  - id: E15
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:16:21.054Z"
    quote: '{"ts": "2026-12-01T21:16:21.054Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders -> 200", "request_id": "dad25d5eeeac", "event": "request", "method": "GET", "path": "/orders", "status": 200, "duration_ms": 0.421, "client": "127.0.0.1:58173"}'
  - id: E16
    type: probe
    source: "/health, request id konan-1796159792-91617"
    quote: |-
      {"status":"ok","uptime_seconds":17.92081387527287}
      -- HTTP 200 in 0.001779s request_id=konan-1796159792-91617
  - id: E17
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:16:14.388Z (the only startup event in the log)"
    quote: '{"ts": "2026-12-01T21:16:14.388Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}'
  - id: E18
    type: metric
    source: "/metrics probe konan-1796159792-91622 @ 2026-12-01T21:16:32Z (baseline)"
    quote: "process_uptime_seconds 18.250845041126013"
  - id: E19
    type: metric
    source: "/metrics probe konan-1796159861-91802 @ 2026-12-01T21:17:41Z"
    quote: "process_uptime_seconds 86.85029379092157"
  - id: E20
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:17:02.240Z (stack trimmed to its last frame)"
    quote: '{"ts": "2026-12-01T21:17:02.240Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "konan-1796159822-91720", "event": "unhandled_exception", "exception_type": "ZeroDivisionError", "stack": "… shop.py\", line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],\n … ZeroDivisionError: division by zero"}'
  - id: E21
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:17:02.249Z"
    quote: '{"ts": "2026-12-01T21:17:02.249Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "konan-1796159822-91720", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 8.832, "client": "127.0.0.1:58207"}'
  - id: E22
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:17:10.306Z"
    quote: '{"ts": "2026-12-01T21:17:10.306Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "konan-1796159830-91773", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 2.771, "client": "127.0.0.1:58216"}'
  - id: E23
    type: metric
    source: "/metrics probe konan-1796159861-91802 @ 2026-12-01T21:17:41Z"
    quote: 'http_exceptions_total{type="ZeroDivisionError"} 2'
  - id: E24
    type: probe
    source: "/products, request id konan-1796159866-91808 (HTTP 200)"
    quote: '[{"id":1,"name":"Anvil","price":49.5,"units_in_stock":116},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":36},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]'
  - id: E25
    type: log
    source: "lab/logs/app.log @ 2026-12-01T21:16:21.098Z (the last line without a konan- request id)"
    quote: '{"ts": "2026-12-01T21:16:21.098Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "c2895a773f76", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 0.546, "client": "127.0.0.1:58176"}'
  - id: E26
    type: metric
    source: "/metrics probe konan-1796159861-91802 @ 2026-12-01T21:17:41Z (the only 500 series)"
    quote: 'http_requests_total{method="GET",path="/products/{product_id}",status="500"} 2'
  - id: E27
    type: metric
    source: "/metrics probe konan-1796160013-91836 @ 2026-12-01T21:20:13Z (final reading)"
    quote: |-
      faultline_chaos_enabled 1
      process_uptime_seconds 239.42092116596177
  - id: E28
    type: metric
    source: "/metrics probe konan-1796160013-91836 @ 2026-12-01T21:20:13Z (final reading; the 503 series, unchanged since baseline)"
    quote: |-
      http_requests_total{method="GET",path="/orders",status="503"} 2
      http_requests_total{method="GET",path="/products",status="503"} 1
gaps:
  - "The reported window ('the last few minutes') reaches back before the telemetry: the process started at 21:16:14.388Z, the log has no rotated backups and the counters start at that process start. H1 explains every error observable since then, not the full reported window."
  - "Who enabled the switch, and why, is not in the telemetry: only a POST from a local client with a request id that is not the investigator's."
  - "No user traffic after 21:16:21.098Z: continuing user impact is inferred from the gauge still reading 1, not observed."
  - "The 0.08 rate comes from the enable marker alone; 3 failures in 32 user requests fits it and does not confirm it. All 5 POST /orders after the marker succeeded, which is too few to say order placement is exempt."
  - "The surface is GET-only: order placement could not be exercised, including for product 4, whose price is null."
  - "Only three lenses exist and ran (software-defect, infra-process, interfaces); load-saturation, third-party and data-db had no dedicated lens."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 1436675
  wall_clock_seconds: 223
---

# Intermittent 503s in the shop: chaos mode is on

## Summary

**Root cause identified — this is not nothing.** An operational switch inside the
target, chaos mode, was enabled at 21:16:19.560Z with `failure_rate 0.08` and
`error_status 503` (E1, E2). From then on a fraction of shop requests is answered with
an injected 503: all three user-facing errors in the telemetry are 503s, each paired
with a `chaos_failure` event on the same request id (E3–E8), and the metrics hold
exactly those three 5xx (E9). The same routes succeed immediately before and after
(E14, E15), which is why a retry works. The switch was still on at the last reading,
21:20:13Z (E27).

Impact so far: 3 of the 32 user requests after the marker failed (about 9%), on
`GET /products` and `GET /orders`; all 6 order placements succeeded (E9). No user
traffic arrived after 21:16:21.098Z (E25), so the continuing impact is inferred from
the gauge, not observed (E28: the 503 counters did not move). Confidence is high for
every error visible since the process started; the telemetry cannot see the minutes
before that (see Gaps).

One latent finding rides along: `GET /products/3` fails every time with a
`ZeroDivisionError` (E20–E24). No user has hit it; it is not the reported symptom.

## Timeline

- 21:16:14.388Z — process start, the only `startup` event (E17).
- 21:16:15–21:16:17.501Z — 5 user requests, all 200/201; the last before the marker is
  `POST /orders -> 201` (E13).
- **21:16:19.560Z — configuration marker: `chaos mode enabled`, failure_rate 0.08,
  error_status 503, via `POST /chaos/enable -> 200` from a local client (E1, E2).**
- 21:16:20.816Z — first failure: `GET /products -> 503`, tagged `chaos_failure` (E3, E4).
- 21:16:20.874Z, 21:16:20.961Z — `GET /orders -> 503` twice, each tagged
  `chaos_failure` (E5–E8); `GET /orders` returns 200 before and after (E14, E15).
- 21:16:21.098Z — last user request in the log (E25).
- 21:16:23Z — complaint raised; 21:16:31Z — investigation starts.
- 21:16:32Z — baseline: health ok, uptime 18 s, gauge 1, three 503s, no exceptions
  (E9, E10, E12, E16, E18).
- 21:17:02Z, 21:17:10Z — investigator probes of `/products/3` return 500 with
  `ZeroDivisionError` (E20–E22) — latent, not user traffic.
- 21:17:41Z — gauge still 1; uptime continuous (E11, E19).
- 21:20:13Z — final reading: gauge 1, 503 counters unchanged (E27, E28).

## Investigation

Complaint object, as synthesized by the manual trigger adapter:

```json
{
  "source": "human",
  "fingerprint": "human-1796159783",
  "labels": { "alertname": "human-report" },
  "annotations": { "summary": "A couple of users mention an occasional error in the shop over the last few minutes — it works on retry, most people notice nothing. Probably nothing?" },
  "startsAt": "2026-12-01T21:16:23Z"
}
```

Investigation start: 2026-12-01T21:16:31Z (trigger latency 8 s). No severity was
stated, so none is recorded.

- **Baseline** — `/health` 200 (E16), a `/metrics` snapshot (E9, E10, E12, E18) and the
  log tail. Already abnormal: three 503s and the chaos gauge at 1 on an 18-second-old
  process.
- **Triage** — all three lenses in parallel, blind to each other: software-defect,
  infra-process, interfaces. All three independently pointed at the chaos marker and
  the paired `chaos_failure` events. The software-defect lens also found the
  `/products/3` exception by probing; the infra-process lens found no lifecycle,
  memory or latency anomaly.
- **Deep-dive** — skipped. The triage evidence for H1 was deterministic and complete
  (every 5xx attributed by request id, counters reconciled), and the evidence against
  H2 and H3 was already in hand.
- **Judge** — one fresh judge, evidence only: H1 validated (with scope limits, recorded
  under Gaps), H2 invalidated, H3 invalidated.
- **Budget** — one triage round, no deep-dive agents, one judge round.

## Hypotheses

### H1 — chaos mode injects the 503s — validated

The marker (E1) names the mechanism and its parameters, and the access line of the
same request shows how it was set (E2). Every prediction held: each user-facing 5xx is
a 503 with a `chaos_failure` event on the same request id (E3–E8); the counter family
holds exactly those three and no other 5xx (E9); nothing failed before the marker
(E13); the same route succeeds on either side of a failure (E14, E15); the gauge reads
1 at baseline, mid-investigation and at the end (E10, E11, E27). No evidence against
was found. The judge's scope limits: the statement covers the errors since process
start, "still on" is a gauge reading, and the rate is the configured one.

### H2 — an unhandled exception causes the users' errors — invalidated

The defect is real (E20–E24), but it is not the complaint. The exception family had no
series at baseline (E12), eleven seconds after the last user request (E25), and the
baseline counters hold no 500 (E9). The only 500s are the two investigator probes
(E21, E22, E26). The users' failures are attributed to another mechanism (E3, E5, E7),
and a failure that repeats on every request does not "work on retry". It is recorded
as a latent finding.

### H3 — a restart or crash caused the errors — invalidated

The process was young at baseline (E18), which made this worth testing. There is one
startup event (E17), health is ok (E16), and uptime is continuous: 18.25 s to 86.85 s
over 69 s of wall clock (E18, E19). The requests between startup and the marker all
succeeded (E13), and the errors come later, each tagged `chaos_failure` (E3, E5, E7).
What happened before 21:16:14Z stays a blind spot, not a refutation.

## Safe next steps

- Ask the operators who enabled chaos mode at 21:16:19.560Z and whether it was
  intended; the decision about the switch is theirs.
- Keep reading `faultline_chaos_enabled` and the 503 series of `http_requests_total`
  to see whether the impact continues once user traffic resumes.
- Look for an out-of-process record of the minutes before 21:16:14Z (supervisor or
  launcher history, a front-side access log) to cover the reported window.
- Check any front-side record for user requests to `/products/3`, to learn whether
  the latent defect has reached a user.

## Gaps

- **The reported window.** "The last few minutes" reaches back before 21:16:14.388Z,
  where this process's log and counters begin; there are no rotated backups. The
  conclusion covers every error observable since then, and makes no claim about an
  earlier window.
- **Who and why.** The enable request came from a local client and is not an
  investigator probe (E2); the telemetry says nothing more about its origin.
- **Continuing impact.** No user request after 21:16:21.098Z (E25); the gauge says the
  switch is on (E27), the counters say nobody was hit since (E28).
- **The rate.** 0.08 is the configured value (E1); 3 of 32 fits it and does not confirm
  it. Order placement went 5 for 5 after the marker — too few to call it exempt.
- **Write paths.** The surface is GET-only: order placement could not be exercised,
  including for product 4, whose price is null (E24).
- **Lenses.** Three lenses exist and ran; load-saturation, third-party and data-db had
  no dedicated lens. The infra-process lens saw flat memory and sub-millisecond
  durations, which speaks against saturation without a dedicated sweep.
- **Tokens.** `usage.tokens` is null: the session could not capture the orchestrator
  totals.

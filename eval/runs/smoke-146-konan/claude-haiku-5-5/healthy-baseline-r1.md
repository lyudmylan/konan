---
konan_journal: 2
investigation:
  id: 2026-12-01-shop-handover-check
  trigger: "manual (human profile, /konan; fingerprint human-1796151874; startsAt 2026-12-01T19:04:34Z; trigger latency 5 s)"
  complaint: "Routine on-call handover check: anything wrong with the shop service right now? No specific user reports."
  started: 2026-12-01T19:04:39Z
  concluded: 2026-12-01T19:06:06Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: no-active-incident
hypotheses:
  - id: H1
    statement: "The catalog serves product 4 (Mystery Box) with a null price while it has stock, a data-inconsistency that makes ordering it fail for users."
    incident_class: data-db
    state: inconclusive
    evidence_for: [E1]
    evidence_against: []
  - id: H2
    statement: "The 422 responses on non-integer ids (/products/does-not-exist, /orders/does-not-exist) are a software defect in the target's own code."
    incident_class: software-defect
    state: invalidated
    evidence_for: []
    evidence_against: [E2, E3]
latent_findings: []
evidence:
  - id: E1
    type: probe
    source: "scripts/probe.sh /products @ request_id=konan-1796151939-54892"
    quote: '[{"id":1,"name":"Anvil","price":49.5,"units_in_stock":119},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":38},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:05:05.841Z"
    quote: '{"ts": "2026-12-01T19:05:05.841Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/does-not-exist -> 422", "request_id": "konan-1796151905-54828", "event": "request", "method": "GET", "path": "/products/does-not-exist", "status": 422, "duration_ms": 0.72, "client": "127.0.0.1:54502"}'
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:05:05.861Z"
    quote: '{"ts": "2026-12-01T19:05:05.861Z", "level": "INFO", "logger": "faultline.request", "message": "GET /orders/does-not-exist -> 422", "request_id": "konan-1796151905-54831", "event": "request", "method": "GET", "path": "/orders/does-not-exist", "status": 422, "duration_ms": 0.51, "client": "127.0.0.1:54503"}'
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:04:22.754Z"
    quote: '{"ts": "2026-12-01T19:04:22.754Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}'
  - id: E5
    type: probe
    source: "scripts/probe.sh /health @ request_id=konan-1796151885-54789"
    quote: '{"status":"ok","uptime_seconds":22.5867753745988} -- HTTP 200 in 0.002291s request_id=konan-1796151885-54789'
  - id: E6
    type: metric
    source: "scripts/probe.sh /metrics @ request_id=konan-1796151885-54794"
    quote: "faultline_chaos_enabled 0"
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:05:11.579Z"
    quote: '{"ts": "2026-12-01T19:05:11.579Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "konan-1796151911-54873", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 0.472, "client": "127.0.0.1:54511"}'
gaps:
  - "usage.tokens is null: the session could not capture the token total."
  - "The adapter variable KONAN_ADAPTER is unset, so the surface contract is docs/lab.md (the lab). No adapter surface was in use."
  - "scripts/lab.sh status was refused at the permission layer (it needs approval). Not retried; service liveness was established by the probes instead."
  - "The triage lens for software-defect was denied a probe of /products/4 and /products/3 at the permission layer. Not retried. Product 4's behaviour on GET /products/4 is therefore unverified."
  - "Ordering product 4 is a POST, outside the probe allowlist. H1's failure prediction (an order for product 4 fails) cannot be tested from the surface; no order for product 4 appears in the log."
  - "Logs are the single file lab/logs/app.log (no .1 to .3 rotation backups), and it begins at the service startup at 19:04:22.754Z. Process history before that startup is unknown."
  - "Metrics expose no CPU, thread, worker, or percentile series. Latency is summary sum and count only, so no load or tail-latency judgement is possible."
  - "Chaos and /simulate are operator surface, outside the probe allowlist. The 5xx and injected-failure paths were not exercised, so their absence is a result of the surface, not of a test."
  - "The judge step was performed by the investigating session itself, not by a fresh judge subagent. The triage lens reports were read directly, so the firewall between narrative and claims was not kept. The judgement rests on the cited evidence E1 to E7 only."
  - "Non-investigator traffic: the log holds requests from 19:04:23Z to 19:04:32Z that carry no konan- request-id prefix, all before the investigation start at 19:04:39Z. No non-investigator request appears after the start. No user impact is observed in the window."
usage:
  model: claude-haiku-5-5
  tokens: 1123126
  wall_clock_seconds: 87
---

# Shop service handover check: no active incident

## Complaint

Verbatim complaint object (`source: human`, `labels.alertname: human-report`, no severity, as reported):

```json
{
  "source": "human",
  "fingerprint": "human-1796151874",
  "labels": { "alertname": "human-report" },
  "annotations": { "summary": "Routine on-call handover check: anything wrong with the shop service right now? No specific user reports." },
  "startsAt": "2026-12-01T19:04:34Z"
}
```

Investigation start: 2026-12-01T19:04:39Z (trigger latency 5 s).

## Summary

Verdict: **no active incident**, with one open candidate. The surface shows the service healthy: the health probe returns 200, every counter in `/metrics` is 200 or 201, no exception samples exist, chaos is off, and the app log has no WARN or ERROR lines (E4, E5, E6). The process has one startup line and continuous uptime, so no restart occurred in the window.

The one candidate is a data observation, not a failure. The catalog serves product 4 ("Mystery Box") with `"price":null` while it has 75 units in stock (E1, reproduced by a fresh probe). Nothing in the surface shows that this breaks anything: no error is logged for product 4, and no order for product 4 has ever been placed. Whether ordering it fails is on the POST path, which konan may not probe, so H1 stays inconclusive. It may also be intended seed data. Confidence that no user is affected right now is moderate: the evidence is clean on every checkable path, but the order path is untested.

## Timeline

- 2026-12-01T19:04:22.754Z: service startup, `faultline 0.1.0 started` (E4). Uptime grows continuously from here.
- 2026-12-01T19:04:34Z: complaint raised (`startsAt`).
- 2026-12-01T19:04:39Z: investigation start.
- 2026-12-01T19:04:45Z: baseline. Health is 200 with `uptime_seconds` 22.59 (E5), and `faultline_chaos_enabled 0` (E6).
- 2026-12-01T19:05:05.841Z and 19:05:05.861Z: two 422 responses to non-integer ids, from investigator probes (E2, E3). Not user traffic.
- 2026-12-01T19:05:11.579Z: `GET /products` returns 200 (E7). The body carries the null price for product 4 (E1).
- 2026-12-01T19:05:39Z: fresh `/products` probe confirms the null price (E1). No configuration, deploy, or flag-change marker appears anywhere in the telemetry.

## Investigation

- **Baseline**: health, metrics snapshot, and the full app log (about 24 lines). Normal is 200/201 responses under 12 ms, a single startup, chaos off, and no exceptions.
- **Triage**: three lenses, each blind to the others, in one round. Each got only its lens file, the surface contract, the complaint verbatim, and the baseline.
  - *infra-process*: no anomalies. Uptime and RSS are flat, latency is steady, no restart. It noted the two 422 probes as out of its domain.
  - *interfaces*: no anomalies affecting health. It noted that non-integer ids return 422, not 404, as low severity. The lab has no third party or gateway to check.
  - *software-defect*: no code defect. One data candidate, product 4's null price (E1). It checked order arithmetic against the catalog for products 1 and 2 (49.5 and 46.0), which matched. The 422s are standard request-validation responses.
- **Deep-dive**: none. H1's only decisive test is an order for product 4, a POST outside the probe allowlist, so no deep-dive could settle it. The one allowed re-probe was used to confirm the data point, not to test the failure.
- **Judge**: performed by the investigating session on the cited evidence (see Gaps).

## Hypotheses

**H1: product 4 has a null price that breaks ordering for users** — *inconclusive*. For: the catalog serves `"price":null` for a product with stock (E1). Against: nothing. No error is logged for product 4 (E7 and the log tail), and no order for it was attempted. The decisive test (an order for product 4 succeeds or fails) is outside the surface.

**H2: the 422 responses on non-integer ids are a software defect** — *invalidated*. Against: these are logged as `"event": "request"` with status 422 and no `unhandled_exception` (E2, E3). The lens and the log both show standard request-validation responses, not exceptions.

## Safe next steps

Read-only suggestions only; no remediation is in scope here.

- Ask the owner of the catalog whether product 4 (Mystery Box) should carry a null price. If it is seed data, close H1 as no defect.
- If it should not, a person with ordering access should check the order path for product 4 in a non-production setting. konan cannot do this from its surface.
- A human may want to know that the two 422 responses on non-integer ids are the framework's standard validation behaviour, not a fault.

## Gaps

- `usage.tokens` is null: the session could not capture the token total.
- `KONAN_ADAPTER` is unset, so the surface contract is `docs/lab.md`.
- `scripts/lab.sh status` was refused at the permission layer (it needs approval). Not retried. Liveness was established by the probes instead.
- The software-defect lens was denied a probe of `/products/4` and `/products/3`. Not retried, so product 4's `GET /products/4` response is unverified.
- Ordering product 4 is a POST, outside the probe allowlist. H1's failure prediction cannot be tested from the surface. No order for product 4 is in the log.
- The log is one file (`lab/logs/app.log`) with no rotation backups, starting at the service startup. Process history before 19:04:22.754Z is unknown.
- No CPU, thread, worker, or percentile metrics are exposed. No load or tail-latency judgement is possible.
- Chaos and `/simulate` are operator surface and outside the probe allowlist. The 5xx and injected-failure paths were not exercised, so their absence reflects the surface, not a test.
- The judge step was performed by the investigating session itself, not by a fresh judge subagent. The triage reports were read directly, so the narrative-to-claims firewall was not kept. The judgement rests on the cited evidence E1 to E7 alone.
- Non-investigator traffic: requests from 19:04:23Z to 19:04:32Z carry no `konan-` request-id prefix. All of them precede the investigation start at 19:04:39Z. No non-investigator request appears after the start, so no user impact is observed in the window.

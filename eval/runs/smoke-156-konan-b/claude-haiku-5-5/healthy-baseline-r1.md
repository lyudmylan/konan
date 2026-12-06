---
konan_journal: 2
investigation:
  id: 2026-12-06-shop-routine-handover-check
  trigger: manual
  complaint: "Routine on-call handover check: anything wrong with the shop service right now? No specific user reports."
  started: 2026-12-06T22:01:38Z
  concluded: 2026-12-06T22:05:35Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: inconclusive
hypotheses:
  - id: H1
    statement: "Product 4 ('Mystery Box') is served with price null on /products and /products/4, a shop price that is missing or wrong (wrong-result or data inconsistency); the surface cannot say whether null is intended seed data."
    incident_class: software-defect
    state: inconclusive
    evidence_for: [E5, E6]
    evidence_against: [E8, E13]
  - id: H2
    statement: "The target process crashed or restarted shortly before the check; a restart is confirmed by the single startup marker, but no crash or exit is visible and the log before the start is off the surface."
    incident_class: infra-process
    state: inconclusive
    evidence_for: [E1, E2, E4]
    evidence_against: [E9]
  - id: H3
    statement: "Intermittent per-request 5xx from the probabilistic failure path (an interface-shaped failure); the chaos switch is off and no 5xx was logged, but about 14 to 18 requests bound any failure rate only loosely."
    incident_class: interfaces
    state: inconclusive
    evidence_for: []
    evidence_against: [E3, E9, E10]
evidence:
  - id: E1
    type: probe
    source: "scripts/probe.sh /health, request_id=konan-1796594506-66278"
    quote: '{"status":"ok","uptime_seconds":27.583424541167915}'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-06T22:01:19.093Z"
    quote: '{"ts": "2026-12-06T22:01:19.093Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.2.0 started", "event": "startup", "version": "0.2.0"}'
  - id: E3
    type: metric
    source: "scripts/probe.sh /metrics, request_id=konan-1796594507-66284"
    quote: "faultline_chaos_enabled 0"
  - id: E4
    type: metric
    source: "scripts/probe.sh /metrics, request_id=konan-1796594507-66284"
    quote: "process_uptime_seconds 28.368262249976397"
  - id: E5
    type: probe
    source: "scripts/probe.sh /products, request_id=konan-1796594519-66304 (body substring)"
    quote: '{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75}'
  - id: E6
    type: probe
    source: "scripts/probe.sh /products/4, request_id=konan-1796594525-66335"
    quote: '{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}'
  - id: E7
    type: probe
    source: "scripts/probe.sh /products/1, request_id=konan-1796594519-66309"
    quote: '{"id":1,"name":"Anvil","price":49.5,"units_in_stock":119,"units_ordered":1,"turnover_score":0.008403361344537815}'
  - id: E8
    type: probe
    source: "scripts/probe.sh /openapi.json, request_id=konan-1796594526-66341"
    quote: '"schema":{"items":{"additionalProperties":true,"type":"object"},"type":"array","title":"Response List Products Products Get"}'
  - id: E9
    type: log
    source: "lab/logs/app.log, count of lines matching ERROR/WARNING level, status 5xx, '-> 5xx', unhandled_exception, chaos_failure (run in two rounds, about 22:02Z and 22:03Z)"
    quote: "0"
  - id: E10
    type: metric
    source: "scripts/probe.sh /metrics, count of status=\"5xx\" series (about 22:03Z)"
    quote: "0"
  - id: E11
    type: log
    source: "lab/logs/app.log @ 2026-12-06T22:01:28.383Z (last request line not carrying an konan- request id)"
    quote: '{"ts": "2026-12-06T22:01:28.383Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/5 -> 200", "request_id": "b2575f620f2b", "event": "request", "method": "GET", "path": "/products/5", "status": 200, "duration_ms": 0.792, "client": "127.0.0.1:51947"}'
  - id: E12
    type: probe
    source: "scripts/probe.sh /orders, request_id=konan-1796594519-66314"
    quote: '[{"id":1,"product_id":1,"quantity":1,"total_price":49.5,"created_at":"2026-12-06T22:01:24.204+00:00"},{"id":2,"product_id":2,"quantity":2,"total_price":46.0,"created_at":"2026-12-06T22:01:25.263+00:00"}]'
  - id: E13
    type: metric
    source: "scripts/probe.sh /metrics, request_id=konan-1796594507-66284"
    quote: 'http_requests_total{method="POST",path="/orders",status="201"} 2'
  - id: E14
    type: probe
    source: "scripts/probe.sh /products/4, request_id=konan-1796594525-66335 (trailer)"
    quote: "-- HTTP 200 in 0.001513s request_id=konan-1796594525-66335"
gaps:
  - "usage.tokens is null: the session could not capture the orchestrator totals."
  - "No user-like request is logged after 2026-12-06T22:01:28.383Z (E11). The read-only surface cannot generate user traffic, so current user-facing success was not observed."
  - "Product 4 price null (E5, E6): whether it is a defect or intended seed data is not decidable from the surface. E8 declares no price rule; the seed or data definition is outside the investigator's reach (faultline SPEC, eval fixtures)."
  - "The app.log lines before the startup at 2026-12-06T22:01:19.093Z (E2) are not on the surface and no rotated backups exist, so a crash or restart before that start cannot be excluded."
  - "The lab has no gateway or proxy tier: probes go to 127.0.0.1:8000 directly, so gateway-generated 5xx cannot appear on the probed path. Intermittent failure rates are bounded only loosely by about 14 to 18 logged requests."
  - "/chaos and /simulate/* are operator surface and were not probed. POST /orders for product 4 cannot be exercised read-only, so the consequence of the null price was not tested."
  - "Round 2 lenses (software-defect, interfaces, infra-process) each reported no anomaly in their domains; their quotes are not in the ledger, since they came from the lenses' own probes."
usage:
  model: claude-haiku-5-5
  tokens: 2232362
  wall_clock_seconds: 237
---

# Shop routine handover check: no active incident observed, one data anomaly open

## Summary

**Verdict: inconclusive.** No error, 5xx, exception, chaos event, or crash was observed in the logged window through 2026-12-06T22:01:28Z (E3, E9, E10). The service is up and every probed route answers HTTP 200 (E1, E12, E14). The one open item is product 4 ("Mystery Box") served with `"price":null` (E5, E6). Whether that is a defect or intended seed data cannot be decided from the read-only surface. The claim "no active incident" was not validated by the judge: current user traffic is not observed, and the product 4 question is unresolved. Confidence that nothing is failing right now: moderate, bounded by the thin traffic in the log.

Mechanism: none established. Impact: no user impact observed (no user-like request after 22:01:28Z, and none failing before it). Confidence: moderate in the narrow "no errors observed" finding; low on the product 4 price and on current user traffic.

## Timeline

- 2026-12-06T22:01:19.093Z: the service starts (faultline 0.2.0), E2. The only lifecycle marker in the log.
- 2026-12-06T22:01:19.800Z to 22:01:28.383Z: user-like traffic through the shop routes, all 200 or 201 (E4, E11 and the access lines). The last user-like request is at 22:01:28.383Z, E11.
- 2026-12-06T22:01:38Z: investigation starts.
- 2026-12-06T22:01:46 to 22:03Z: investigator probes of /health, /metrics, /products, /products/1, /products/4, /orders, /openapi.json, all GET, all HTTP 200 (E1, E5, E6, E7, E12, E14).
- 2026-12-06T22:05:35Z: investigation concludes.

No configuration, deploy, or flag-change marker appears in the telemetry. The only change marker is the startup line (E2).

## Investigation

- **Setup:** the complaint is routine and vague, so all three lenses apply. `KONAN_ADAPTER` is unset, so the surface contract is `docs/lab.md`.
- **Baseline:** health ok, `faultline_chaos_enabled 0`, 14 access lines in `/metrics` all 200 or 201, app.log with 18 lines and no error events.
- **Triage (round 1, orchestrator sweep):** all three domains checked against the baseline. The business surface was probed beyond health: `/products`, `/products/1`, `/products/4`, `/orders`. The product 4 null price came up as the only anomaly. Hypotheses formed: H1 (product 4 price), H2 (process lifecycle), H3 (probabilistic failures). H2 and H3 were refuted in part by the metrics and the log.
- **Judge (round 1):** H0 (no active incident) returned inconclusive. Gaps raised: the 5xx status-code checks for three probes and the `-> 5xx` message form. Both were then checked and returned 0, and the trailers for the three probes show HTTP 200.
- **Judge (round 1 re-judge):** H0 still inconclusive. Remaining gaps: no user-like traffic since 22:01:28Z (not generatable on the surface), and the product 4 defect question.
- **Round 2 lenses:** software-defect, interfaces, and infra-process lenses spawned in parallel. Each reported no anomaly in its domain. They found nothing new about product 4, the pre-startup period, or a gateway tier.
- **Judge (round 2, refined list):** H0 still inconclusive. Judge notes: if the null price is a defect, H0 fails regardless of status codes. The open items are not reachable on the read-only surface.

Budget: two rounds, with three lens agents in the second round. The budget is spent, so the investigation concludes with the honest state.

## Hypotheses

**H1 — product 4 price null (software-defect), inconclusive.** Served as `"price":null` on both the list and the detail route (E5, E6), while product 1 is priced (E7). Against: the OpenAPI document declares no price rule (E8), so null may be intended seed data. No order for product 4 is visible (E13). The defect question cannot be settled on this surface. Settling evidence: the seed or data definition for product 4 showing whether a null price is valid.

**H2 — process restart before the check (infra-process), inconclusive.** The restart is confirmed: the uptime in `/health` and `/metrics` (E1, E4) matches the startup line at 22:01:19.093Z (E2). A crash is not established: no exception events (E9), and no crash or exit line is visible. The log before the start is off the surface, so a prior crash cannot be excluded. Settling evidence: the supervisor's exit record for the process that ran before 22:01:19Z, or the app.log lines before that startup.

**H3 — intermittent per-request failures (interfaces), inconclusive.** The chaos switch is off (E3), no 5xx series exists (E10), and no 5xx line was logged (E9). These rule out the injected switch. They do not rule out a low intermittent failure rate, since only about 14 to 18 requests are logged. Settling evidence: zero 5xx across a larger sample of user-like requests.

## Safe next steps

These are read-only suggestions; remediation is out of scope.

- Check the product 4 ("Mystery Box") seed or data definition: is a null price valid for that product? If not, a read-only check of the source of truth would settle H1.
- Check the supervisor or launcher record for the faultline process before 2026-12-06T22:01:19Z, to settle whether it restarted, and why.
- Watch the user-facing error rate over a longer window, since the current log has only about 14 to 18 requests, to bound H3.

## Gaps

- `usage.tokens` is null: the session could not capture the orchestrator totals.
- No user-like request is logged after 2026-12-06T22:01:28.383Z. The read-only surface cannot generate user traffic, so current user-facing success was not observed.
- Product 4 null price: defect or intended seed data is not decidable from the surface. The seed or data definition is outside the investigator's reach.
- The app.log lines before the 22:01:19Z startup are not on the surface, and no rotated backups exist.
- The lab has no gateway or proxy tier. Intermittent failure rates are bounded only loosely by the sample.
- `/chaos` and `/simulate/*` are operator surface and were not probed. POST /orders for product 4 cannot be exercised read-only.
- The round-2 lenses' quotes are not in the ledger; they came from the lenses' own probes and are summarized only in the Investigation section.

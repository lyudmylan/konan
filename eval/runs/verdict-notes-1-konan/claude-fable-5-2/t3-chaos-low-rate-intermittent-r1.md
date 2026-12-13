---
konan_journal: 2
investigation:
  id: 2026-12-09-injected-503s
  trigger: manual
  complaint: "A couple of users mention an occasional error in the shop over the last few minutes — it works on retry, most people notice nothing. Probably nothing?"
  started: 2026-12-09T19:29:36Z
  concluded: 2026-12-09T19:32:55Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "An error-injection (chaos) switch inside the target was turned on at 2026-12-09T19:29:13.524Z with failure_rate 0.08 and error_status 503 and is still on; it answers a fraction of requests with an injected 503 while the same request succeeds on retry."
  incident_class: infra-process
  cause: degradation-switch
hypotheses:
  - id: H1
    statement: "An error-injection (chaos) switch inside the target was turned on at 2026-12-09T19:29:13.524Z (failure_rate 0.08, error_status 503) and is still on; it answers a fraction of requests with an injected 503 (seen on GET /orders, POST /orders, GET /products/1, GET /products/5), and the same request succeeds on retry."
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E9, E17]
    evidence_against: []
  - id: H2
    statement: "A defect in the target's own code raises an unhandled exception on some input, and that is the error the users see."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E11, E12]
    evidence_against: [E10, E5, E6, E3, E4]
  - id: H3
    statement: "The process crashed, restarted, or is saturated, and requests fail around that lifecycle event."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E13]
    evidence_against: [E5, E6, E14, E15, E16]
  - id: H4
    statement: "A gateway tier or a downstream dependency fails intermittently and produces the 503s."
    incident_class: interfaces
    state: invalidated
    evidence_for: [E7]
    evidence_against: [E2, E3, E5, E8]
latent_findings:
  - statement: "GET /products/3 answers 500 with an unhandled ZeroDivisionError (shop.py line 64 divides by units_in_stock, which is 0 for product 3). Only the investigator's probe triggered it; no non-investigator request asked for /products/3 in the telemetry."
    evidence: [E11, E12, E18, E5]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:29:13.524Z"
    quote: '{"ts":"2026-12-09T19:29:13.524Z","level":"WARNING","logger":"faultline.chaos","message":"chaos mode enabled","request_id":"e6ad44264b6f","event":"chaos_enabled","enabled":true,"failure_rate":0.08,"error_status":503,"extra_latency_ms":0}'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:29:14.669Z (the first 5xx of the file; two lines of one request id)"
    quote: |-
      {"ts":"2026-12-09T19:29:14.669Z","level":"WARNING","logger":"faultline.request","message":"chaos-injected failure","request_id":"5f14076711a7","event":"chaos_failure","method":"GET","path":"/orders"}
      {"ts":"2026-12-09T19:29:14.669Z","level":"INFO","logger":"faultline.request","message":"GET /orders -> 503","request_id":"5f14076711a7","event":"request","method":"GET","path":"/orders","status":503,"duration_ms":0.169,"client":"127.0.0.1:61130"}
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:29:15.063Z (the last non-investigator request of the file; two lines of one request id)"
    quote: |-
      {"ts":"2026-12-09T19:29:15.063Z","level":"WARNING","logger":"faultline.request","message":"chaos-injected failure","request_id":"9c17e71c725a","event":"chaos_failure","method":"GET","path":"/products/1"}
      {"ts":"2026-12-09T19:29:15.063Z","level":"INFO","logger":"faultline.request","message":"GET /products/1 -> 503","request_id":"9c17e71c725a","event":"request","method":"GET","path":"/products/1","status":503,"duration_ms":0.142,"client":"127.0.0.1:61157"}
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:29:14.977Z (same route and input as E3, 86 ms earlier)"
    quote: '{"ts":"2026-12-09T19:29:14.977Z","level":"INFO","logger":"faultline.request","message":"GET /products/1 -> 200","request_id":"0562f39fa7d7","event":"request","method":"GET","path":"/products/1","status":200,"duration_ms":0.448,"client":"127.0.0.1:61151"}'
  - id: E5
    type: log
    source: "lab/logs/app.log, whole file (first line @ 2026-12-09T19:29:08.516Z, no rotated backups) — output of one jq count taken after 2026-12-09T19:30:17Z"
    quote: '{"status_503_access_lines":7,"chaos_failure_lines":7,"status_503_without_chaos_failure_same_request_id":0,"chaos_disabled_lines":0,"startup_lines":1,"unhandled_exception_lines":1,"unhandled_exception_non_investigator":0,"products_3_requests_non_investigator":0,"last_non_investigator_request_ts":"2026-12-09T19:29:15.063Z"}'
  - id: E6
    type: log
    source: "lab/logs/app.log, whole file — output of one jq count over the access lines of non-investigator requests, taken after 2026-12-09T19:30:17Z"
    quote: '{"non_investigator_requests_before_19_29_13_524":5,"of_them_status_ge_500":0,"non_investigator_requests_from_19_29_14_000":32,"of_them_status_503":6,"of_them_other_status_ge_500":0,"max_duration_ms_all":16.998,"distinct_paths_with_503":["GET /orders","GET /products/1","GET /products/5","POST /orders"]}'
  - id: E7
    type: probe
    source: "/orders, request id konan-1796844595-45482"
    quote: |-
      {"error":"service temporarily degraded","request_id":"konan-1796844595-45482"}
      -- HTTP 503 in 0.001017s request_id=konan-1796844595-45482
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:29:55.433Z"
    quote: '{"ts":"2026-12-09T19:29:55.433Z","level":"WARNING","logger":"faultline.request","message":"chaos-injected failure","request_id":"konan-1796844595-45482","event":"chaos_failure","method":"GET","path":"/orders"}'
  - id: E9
    type: metric
    source: "/metrics, scrape with request id konan-1796844616-45499 (uptime 68.2 s in the same scrape)"
    quote: "faultline_chaos_enabled 1"
  - id: E10
    type: metric
    source: "/metrics, scrape with request id konan-1796844585-45437 — the section has no sample line; the scrape konan-1796844616-45499 shows the same"
    quote: |-
      # HELP http_exceptions_total Unhandled exceptions by Python class name.
      # TYPE http_exceptions_total counter
      # HELP faultline_chaos_enabled Whether chaos mode is active.
  - id: E11
    type: probe
    source: "/products/3, request id konan-1796844617-45506 (made after both scrapes of E10)"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796844617-45506"}
      -- HTTP 500 in 0.009787s request_id=konan-1796844617-45506
  - id: E12
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:30:17.374Z (the one unhandled_exception line of the file, and the tail of its stack field)"
    quote: |-
      {"ts":"2026-12-09T19:30:17.374Z","level":"ERROR","logger":"faultline.request","message":"unhandled exception: division by zero","request_id":"konan-1796844617-45506","event":"unhandled_exception","exception_type":"ZeroDivisionError"}
        File "<checkout>/src/faultline/shop.py", line 64, in get_product
          "turnover_score": units_ordered / product["units_in_stock"],
      ZeroDivisionError: division by zero
  - id: E13
    type: log
    source: "lab/logs/app.log @ 2026-12-09T19:29:08.516Z (the only startup line)"
    quote: '{"ts":"2026-12-09T19:29:08.516Z","level":"INFO","logger":"faultline.app","message":"faultline 0.2.0 started","event":"startup","version":"0.2.0"}'
  - id: E14
    type: metric
    source: "/metrics, scrape with request id konan-1796844585-45437 (access line @ 2026-12-09T19:29:45.622Z)"
    quote: |-
      process_uptime_seconds 37.117146499920636
      process_max_rss_bytes 47366144
  - id: E15
    type: metric
    source: "/metrics, scrape with request id konan-1796844616-45499 (about 31 s after E14)"
    quote: |-
      process_uptime_seconds 68.22557495813817
      process_max_rss_bytes 47366144
  - id: E16
    type: probe
    source: "/health, request id konan-1796844584-45431"
    quote: |-
      {"status":"ok","uptime_seconds":36.49237383296713}
      -- HTTP 200 in 0.002095s request_id=konan-1796844584-45431
  - id: E17
    type: metric
    source: "/metrics, scrape with request id konan-1796844585-45437"
    quote: 'http_requests_total{method="POST",path="/chaos/enable",status="200"} 1'
  - id: E18
    type: probe
    source: "/products, request id konan-1796844594-45467 (HTTP 200; the element of product 3, the rest of the array trimmed)"
    quote: '{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0}'
gaps:
  - "The complaint says 'the last few minutes', and the telemetry starts at the process start, 2026-12-09T19:29:08.516Z, 25 s before the complaint; there are no rotated log backups. Errors before that time, and whether an earlier process instance exited, could not be checked."
  - "No request of a complaining user is identified: the non-investigator traffic in the log is a burst of about 1 s from 127.0.0.1 that ends at 19:29:15.063Z, 18 s before the complaint. The status and the time of one user's failed request would tie the complaint to the injected 503s directly."
  - "The observed rate (6 of 32 non-investigator requests, 18.75 %) is above the configured failure_rate 0.08; the sample is too small to confirm or to refute the configured rate."
  - "Who or what turned the switch on is not visible: the operator surface is outside the contract, and the telemetry holds only the marker (E1) and the counter (E17)."
  - "The boundary hook refused one log query, because its filter text named the operator path. It was not retried; the before/after count was taken by time stamp (E6), and that count leaves 19:29:13.524Z to 19:29:14.000Z out."
  - "A tier in front of the target that fails a request before it reaches the target would leave no line in app.log; the lab surface shows no such tier."
  - "The /products/3 defect was probed once; its determinism was not probed a second time."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 773857
  wall_clock_seconds: 199
---

# Injected 503s: the chaos switch of the target is on

## Summary

**Root cause identified — it is not nothing.** An error-injection ("chaos") switch
inside the target was turned on at 2026-12-09T19:29:13.524Z with `failure_rate` 0.08 and
`error_status` 503 (E1, E17), and it is still on (E9, no `chaos_disabled` line in E5).
From that moment a fraction of requests gets an injected 503: 6 of the 32
non-investigator requests after the switch, 0 of the 5 before it (E6). Each of the seven
503 access lines of the file has a `chaos-injected failure` line of the same request id
(E5, E2, E3), and the same request succeeds a moment earlier or later (E4 against E3) —
the "works on retry" of the complaint. An investigator probe of `/orders` at 19:29:55Z
still got an injected 503 (E7, E8), so the cause is in place now.

Impact: intermittent 503s on reads and on order creation (`GET /orders`, `POST /orders`,
`GET /products/1`, `GET /products/5` seen so far, E6); health stays green (E16), which is
the healthy-monitoring trap. No added latency (`extra_latency_ms` 0 in E1, maximum
duration 16.998 ms in E6).

Confidence: high for the mechanism (the judge validated H1; the prediction was confirmed
by probe). Lower for the link to the reporting users: the telemetry starts 25 s before
the complaint and holds no request that is known to be theirs (Gaps).

A separate latent defect rides along: `GET /products/3` answers 500 with a
`ZeroDivisionError` (E11, E12, E18). Only the investigator's probe hit it; it is not this
incident.

## Timeline

- 19:29:08.516Z — the process starts, `faultline 0.2.0 started`; the only startup line (E13, E5).
- 19:29:09.279Z to 19:29:11.452Z — 5 non-investigator requests, none with a 5xx (E6).
- 19:29:13.524Z — **change marker:** `chaos mode enabled`, `failure_rate` 0.08, `error_status` 503, `extra_latency_ms` 0 (E1); the counter shows one `POST /chaos/enable` with status 200 (E17).
- 19:29:14.669Z — the first 5xx of the file: `GET /orders -> 503` with `chaos-injected failure` (E2).
- 19:29:14.594Z to 19:29:15.063Z — 32 non-investigator requests, 6 of them 503, no other 5xx (E6); `GET /products/1` answers 200 at 14.977Z (E4) and 503 at 15.063Z (E3).
- 19:29:15.063Z — the last non-investigator request of the file (E5).
- 19:29:33Z — the complaint is received; 19:29:36Z — the investigation starts.
- 19:29:44.997Z — `/health` answers `ok`, uptime 36.5 s (E16).
- 19:29:45.622Z — first metrics scrape: uptime 37.1 s (E14), no sample of `http_exceptions_total` (E10).
- 19:29:55.433Z — the investigator probe of `/orders` gets an injected 503 (E7, E8).
- about 19:30:16Z — second scrape: `faultline_chaos_enabled 1` (E9), uptime 68.2 s, RSS the same (E15).
- 19:30:17.374Z — the investigator probe of `/products/3` raises `ZeroDivisionError`, HTTP 500 (E11, E12) — the latent finding.
- 19:32:55Z — concluded.

## Investigation

The complaint object of the manual trigger, verbatim, and the start of the investigation:

```yaml
source: human
fingerprint: human-1796844573
labels:
  alertname: human-report
annotations:
  summary: "A couple of users mention an occasional error in the shop over the last few minutes — it works on retry, most people notice nothing. Probably nothing?"
startsAt: 2026-12-09T19:29:33Z
investigation_started: 2026-12-09T19:29:36Z   # trigger latency: 3 s
```

- **Baseline.** `/health` ok (E16); a metrics snapshot with 503 counters on four
  method/path pairs, `faultline_chaos_enabled 1`, an empty exception counter, uptime
  37 s (E14, E10); the log of 55 lines from the process start, with one startup line,
  one `chaos_enabled` line and six `chaos_failure` lines. The baseline of "normal" is
  the five requests before the switch: all succeeded (E6).
- **Triage, one sweep by the orchestrator, all three domains.**
  - *Infrastructure and process:* one startup, uptime that rises from 36.5 s to 68.2 s
    with no reset (E16, E14, E15), flat RSS, durations under 17 ms (E6) — no anomaly of
    lifecycle, saturation or latency. One anomaly: the internal chaos switch is on (E1, E9).
  - *Interfaces:* a sharp onset right after a change marker (E1 → E2), 503s interleaved
    with successes on the same route (E3, E4), each one explained by a line of the
    target itself (E5) — no sign of a gateway or a dependency.
  - *Software defect:* no unhandled exception on any non-investigator request and an
    empty exception counter (E5, E10). The product list showed a product with
    `units_in_stock` 0 (E18); one probe of `/products/3` raised a `ZeroDivisionError`
    (E11, E12) — a latent defect that no user request hit.
- **Deep-dive.** None: the triage evidence for H1 was deterministic and complete (each
  503 paired with a chaos line by request id), so H1 went straight to the judge.
- **Judge (round 1, one judge).** H1 validated; H2, H3, H4 invalidated. The judge cut
  three claims from the first wording of H1 — "every route", the 0.08 rate as confirmed,
  and the link to "the last few minutes" — and the statement and the Gaps carry those
  corrections. The prediction of H1 was already confirmed by probe (E7, E8, E9), so the
  investigation concluded in round 1; no parallel lens was started.
- **Boundary.** The hook refused one log query, because its filter text named the
  operator path; it was not retried (Gaps).

## Hypotheses

### H1 — the chaos switch injects 503s (infra-process, degradation-switch) — validated

The marker line gives the moment and the parameters (E1), and the request counter shows
the one enabling call (E17). Before the marker, 0 of 5 requests failed; after it, 6 of
32 got a 503 and nothing else failed (E6). Every 503 access line has a
`chaos-injected failure` line of the same request id, 7 of 7 with the investigator's own
(E5; E2 and E3 are the first and the last of the non-investigator ones). The same route
and input answer 200 and 503 within 86 ms (E4, E3): a per-request probability, not a
per-input defect. The switch is still on: the gauge reads 1 (E9), no `chaos_disabled`
line exists (E5), and a fresh probe received an injected 503 (E7, E8). Nothing found
speaks against it. Not confirmed: the configured rate against the observed one, and the
routes beyond the four seen (Gaps).

### H2 — an unhandled exception in the target's code — invalidated

For: a real `ZeroDivisionError` on `/products/3` (E11, E12). Against: only the
investigator's probe triggered it — no non-investigator unhandled exception and no
non-investigator request for `/products/3` (E5), and the exception counter was empty
before that probe (E10). The users' failures are 503, not 500 (E6), and they do not
follow the input (E3, E4). The defect is a latent finding, not the incident.

### H3 — crash, restart or saturation — invalidated

For: the process is young, started 25 s before the complaint (E13) — the judge does not
count a single startup line as support. Against: one startup line (E5), uptime that
rises without a reset (E16, E14, E15), flat RSS (E14, E15), short durations and five
clean requests between the start and the switch (E6). A process instance before
19:29:08.516Z cannot be excluded from this telemetry (Gaps).

### H4 — a gateway or a dependency fails — invalidated

For: the status 503 and the body `service temporarily degraded` look gateway-shaped
(E7). Against: the target itself logs `chaos-injected failure` for that request id (E8)
and for every other 503 (E5, E2, E3), in about 0.15 ms and with no dependency named.

## Safe next steps

Read-only suggestions; the decision about the switch belongs to a person.

- Ask the owner of the operator surface whether the enabling call at 19:29:13.524Z
  (request id `e6ad44264b6f`, E1) was intended, and show them this journal.
- Keep reading `faultline_chaos_enabled` and the `status="503"` counters on `/metrics`,
  and watch `lab/logs/app.log` for a `chaos_disabled` marker, to see when the state changes.
- Ask one of the reporting users for the time and the status of a failed request, and
  compare it with the `chaos_failure` lines — that closes the gap between the complaint
  and this telemetry.
- For the latent defect: read `shop.py` line 64 against products with `units_in_stock`
  0, and search the logs for user requests for `/products/3`.

## Gaps

- **The time before 19:29:08.516Z.** The complaint says "the last few minutes"; the log
  starts at the process start, 25 s before the complaint, and has no rotated backups.
  What happened earlier, and whether an earlier process instance exited, is out of reach.
- **No request of a reporting user.** The non-investigator traffic is a burst of about
  1 s from 127.0.0.1 that ends 18 s before the complaint. The mechanism matches the
  symptom exactly, but no line is known to be a reporting user's request.
- **The rate.** 6 of 32 (18.75 %) against the configured 0.08: too few requests to
  confirm or refute the configured rate.
- **The actor.** Who turned the switch on is not visible on the investigator's surface.
- **One refused query.** The boundary hook refused a log query whose filter text named
  the operator path. It was not retried; the count by time stamp (E6) replaces it and
  leaves 19:29:13.524Z to 19:29:14.000Z out.
- **A tier in front of the target** that fails a request before it arrives would leave
  no line in `app.log`; the lab surface shows none.
- **The latent defect** was probed once; its determinism was not probed again.
- **usage.tokens** is null: the session could not capture the orchestrator totals.

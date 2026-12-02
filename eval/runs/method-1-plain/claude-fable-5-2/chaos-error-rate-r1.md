---
konan_journal: 2
investigation:
  id: 2026-12-01-chaos-switch-503s
  trigger: "manual (source: human; alertname: human-report; fingerprint: human-1796154295; startsAt: 2026-12-01T19:44:55Z; no severity stated)"
  complaint: "Users report the shop is intermittently failing — some page loads and orders error out, then work again on retry. It started suddenly a few minutes ago. Our health dashboard is green."
  started: 2026-12-01T19:44:55Z
  concluded: 2026-12-01T19:47:22Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The service's internal chaos switch was enabled at 2026-12-01T19:44:17.760Z with failure_rate 0.4 and error_status 503, and while it is on it answers a share of business requests (page loads and orders) with an injected 503, independent of the input, while /health keeps returning 200."
  incident_class: infra-process
  cause: degradation-switch
hypotheses:
  - id: H1
    statement: "An operational chaos switch inside the service was turned on at 19:44:17.760Z (configured failure_rate 0.4, error_status 503); while on, it rejects a share of business requests with an injected 503 regardless of input, so a retry often succeeds, and /health is not affected, so health monitoring stays green."
    incident_class: infra-process
    state: validated
    evidence_for: [E1, E2, E3, E4, E5, E6, E7, E8, E9, E10, E11, E12, E13, E14, E15, E16, E17, E18, E19, E20, E21]
    evidence_against: []
  - id: H2
    statement: "The user-facing failures come from the service's own code raising an unhandled exception (ZeroDivisionError in get_product when units_in_stock is 0)."
    incident_class: software-defect
    state: invalidated
    evidence_for: [E23, E24, E25, E26, E27]
    evidence_against: [E22, E14, E5, E7, E9, E28]
  - id: H3
    statement: "The failures come from a process crash or restart: the process had about 46 seconds of uptime when first probed."
    incident_class: infra-process
    state: invalidated
    evidence_for: [E29, E30]
    evidence_against: [E12, E13, E6, E15, E20, E31]
  - id: H4
    statement: "Demand exceeds capacity and the service sheds requests with 503."
    incident_class: load-saturation
    state: invalidated
    evidence_for: [E14]
    evidence_against: [E5, E6, E7, E8, E9, E10, E12]
latent_findings:
  - statement: "GET /products/3 fails deterministically with HTTP 500: get_product divides units_ordered by units_in_stock, and product 3 has units_in_stock 0 (ZeroDivisionError, shop.py line 64). Only the investigator's two probes triggered it; no user request to /products/3 exists in the log, so it is not part of the reported incident."
    evidence: [E23, E24, E25, E26, E27, E28]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:44:17.760Z"
    quote: '{"ts": "2026-12-01T19:44:17.760Z", "level": "WARNING", "logger": "faultline.chaos", "message": "chaos mode enabled", "request_id": "c43990e248e5", "event": "chaos_enabled", "enabled": true, "failure_rate": 0.4, "error_status": 503, "extra_latency_ms": 0}'
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:44:17.762Z"
    quote: '{"ts": "2026-12-01T19:44:17.762Z", "level": "INFO", "logger": "faultline.request", "message": "POST /chaos/enable -> 200", "request_id": "c43990e248e5", "event": "request", "method": "POST", "path": "/chaos/enable", "status": 200, "duration_ms": 3.179, "client": "127.0.0.1:55824"}'
  - id: E3
    type: metric
    source: "/metrics @ konan-1796154295-58789 (2026-12-01T19:44:55.666Z, first scrape)"
    quote: "faultline_chaos_enabled 1"
  - id: E4
    type: metric
    source: "/metrics @ konan-1796154442-58946 (2026-12-01T19:47:22Z, final scrape)"
    quote: "faultline_chaos_enabled 1"
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:44:19.809Z"
    quote: '{"ts": "2026-12-01T19:44:19.809Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "dff8f4e3e7dd", "event": "chaos_failure", "method": "GET", "path": "/products"}'
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:44:19.810Z"
    quote: '{"ts": "2026-12-01T19:44:19.810Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 503", "request_id": "dff8f4e3e7dd", "event": "request", "method": "GET", "path": "/products", "status": 503, "duration_ms": 0.267, "client": "127.0.0.1:55825"}'
  - id: E7
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:44:22.958Z"
    quote: '{"ts": "2026-12-01T19:44:22.958Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "b33826bb98d6", "event": "chaos_failure", "method": "POST", "path": "/orders"}'
  - id: E8
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:44:22.958Z"
    quote: '{"ts": "2026-12-01T19:44:22.958Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 503", "request_id": "b33826bb98d6", "event": "request", "method": "POST", "path": "/orders", "status": 503, "duration_ms": 0.254, "client": "127.0.0.1:55828"}'
  - id: E9
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:44:27.142Z"
    quote: '{"ts": "2026-12-01T19:44:27.142Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "42649036160e", "event": "chaos_failure", "method": "GET", "path": "/products/1"}'
  - id: E10
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:44:27.143Z"
    quote: '{"ts": "2026-12-01T19:44:27.143Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 503", "request_id": "42649036160e", "event": "request", "method": "GET", "path": "/products/1", "status": 503, "duration_ms": 0.282, "client": "127.0.0.1:55835"}'
  - id: E11
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:44:20.861Z"
    quote: '{"ts": "2026-12-01T19:44:20.861Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/1 -> 200", "request_id": "09b2c8b2e429", "event": "request", "method": "GET", "path": "/products/1", "status": 200, "duration_ms": 0.811, "client": "127.0.0.1:55826"}'
  - id: E12
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:44:12.653Z"
    quote: '{"ts": "2026-12-01T19:44:12.653Z", "level": "INFO", "logger": "faultline.request", "message": "POST /orders -> 201", "request_id": "f2eb0babfd6c", "event": "request", "method": "POST", "path": "/orders", "status": 201, "duration_ms": 1.75, "client": "127.0.0.1:55820"}'
  - id: E13
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:44:10.538Z"
    quote: '{"ts": "2026-12-01T19:44:10.538Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products -> 200", "request_id": "bc5e1cb048d0", "event": "request", "method": "GET", "path": "/products", "status": 200, "duration_ms": 1.42, "client": "127.0.0.1:55818"}'
  - id: E14
    type: metric
    source: "/metrics @ konan-1796154295-58789 (2026-12-01T19:44:55.666Z, first scrape, before any investigator probe of a business path)"
    quote: |-
      http_requests_total{method="GET",path="/products",status="503"} 1
      http_requests_total{method="GET",path="/products/1",status="503"} 1
      http_requests_total{method="POST",path="/orders",status="503"} 1
  - id: E15
    type: probe
    source: "/health @ konan-1796154295-58784"
    quote: |-
      {"status":"ok","uptime_seconds":45.8081375407055}
      -- HTTP 200 in 0.005846s request_id=konan-1796154295-58784
  - id: E16
    type: probe
    source: "/products/1 @ konan-1796154311-58800"
    quote: |-
      {"id":1,"name":"Anvil","price":49.5,"units_in_stock":119,"units_ordered":1,"turnover_score":0.008403361344537815}
      -- HTTP 200 in 0.001493s request_id=konan-1796154311-58800
  - id: E17
    type: probe
    source: "/products/1 @ konan-1796154312-58810"
    quote: |-
      {"error":"service temporarily degraded","request_id":"konan-1796154312-58810"}
      -- HTTP 503 in 0.001080s request_id=konan-1796154312-58810
  - id: E18
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:45:12.637Z"
    quote: '{"ts": "2026-12-01T19:45:12.637Z", "level": "WARNING", "logger": "faultline.request", "message": "chaos-injected failure", "request_id": "konan-1796154312-58810", "event": "chaos_failure", "method": "GET", "path": "/products/1"}'
  - id: E19
    type: probe
    source: "/orders @ konan-1796154312-58805"
    quote: |-
      {"error":"service temporarily degraded","request_id":"konan-1796154312-58805"}
      -- HTTP 503 in 0.000951s request_id=konan-1796154312-58805
  - id: E20
    type: probe
    source: "/health @ konan-1796154440-58940 (the last of 12 investigator /health probes sent while the gauge read 1; all 12 returned 200)"
    quote: |-
      {"status":"ok","uptime_seconds":190.5738945826888}
      -- HTTP 200 in 0.001353s request_id=konan-1796154440-58940
  - id: E21
    type: metric
    source: "/metrics @ konan-1796154442-58946 (2026-12-01T19:47:22Z, final scrape; the scrape holds no /health series with another status)"
    quote: 'http_requests_total{method="GET",path="/health",status="200"} 14'
  - id: E22
    type: metric
    source: "/metrics @ konan-1796154295-58789 (2026-12-01T19:44:55.666Z, first scrape; the exceptions family has no series)"
    quote: |-
      # HELP http_exceptions_total Unhandled exceptions by Python class name.
      # TYPE http_exceptions_total counter
      # HELP faultline_chaos_enabled Whether chaos mode is active.
  - id: E23
    type: probe
    source: "/products/3 @ konan-1796154324-58833"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796154324-58833"}
      -- HTTP 500 in 0.011068s request_id=konan-1796154324-58833
  - id: E24
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:45:24.279Z (stack field trimmed; see E25)"
    quote: '{"ts": "2026-12-01T19:45:24.279Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "konan-1796154324-58833", "event": "unhandled_exception", "exception_type": "ZeroDivisionError"'
  - id: E25
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:45:24.279Z (stack field, final frame, JSON escapes as logged)"
    quote: 'File \"<checkout>/src/faultline/shop.py\", line 64, in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],\n                      ~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~~~~~~~~~~~~\nZeroDivisionError: division by zero'
  - id: E26
    type: probe
    source: "/products/3 @ konan-1796154328-58853"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796154328-58853"}
      -- HTTP 500 in 0.003456s request_id=konan-1796154328-58853
  - id: E27
    type: probe
    source: "/products @ konan-1796154311-58795 (HTTP 200; response body, the array element of id 3)"
    quote: '{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0}'
  - id: E28
    type: metric
    source: "/metrics @ konan-1796154442-58946 (2026-12-01T19:47:22Z, final scrape)"
    quote: 'http_exceptions_total{type="ZeroDivisionError"} 2'
  - id: E29
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:44:09.545Z"
    quote: '{"ts": "2026-12-01T19:44:09.545Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}'
  - id: E30
    type: metric
    source: "/metrics @ konan-1796154295-58789 (2026-12-01T19:44:55.666Z, first scrape)"
    quote: "process_uptime_seconds 46.13272279081866"
  - id: E31
    type: metric
    source: "/metrics @ konan-1796154442-58946 (2026-12-01T19:47:22Z, final scrape)"
    quote: "process_uptime_seconds 192.58912899997085"
  - id: E32
    type: log
    source: "lab/logs/app.log @ 2026-12-01T19:44:29.252Z"
    quote: '{"ts": "2026-12-01T19:44:29.252Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/4 -> 200", "request_id": "f2fe252f6bec", "event": "request", "method": "GET", "path": "/products/4", "status": 200, "duration_ms": 0.816, "client": "127.0.0.1:55837"}'
  - id: E33
    type: metric
    source: "/metrics @ konan-1796154442-58946 (2026-12-01T19:47:22Z, final scrape; both values equal the first scrape)"
    quote: |-
      http_requests_total{method="POST",path="/orders",status="201"} 2
      http_requests_total{method="POST",path="/orders",status="503"} 1
gaps:
  - "Who enabled the switch, and why, is unknown: the log shows only the request (id c43990e248e5, client 127.0.0.1:55824); the operator surface (/chaos) is outside the investigator's surface, so the switch's own status endpoint was never read. Its state is known from the chaos_enabled log event and the faultline_chaos_enabled gauge only."
  - "The complaint says 'a few minutes ago'; the log covers one process lifetime starting 2026-12-01T19:44:09.545Z and no rotated backup exists (app.log.1 is absent). Anything before that startup, including an earlier process and why it ended, is invisible."
  - "No user request appears in the log after 2026-12-01T19:44:29.252Z. Continuing impact after that time is shown by the investigator's own probes and the gauge, not by user traffic."
  - "The selection logic of the switch was not observed. 0.4 is the configured rate; the observed rates (3 of 10 user requests, 4 of 10 investigator business probes) are consistent with it on a small sample. The /health exemption is inferred from 12 of 12 passing probes, not from the exemption rule itself."
  - "POST /orders cannot be probed (the surface is GET-only), so the order path was observed through user traffic only (2 created, 1 injected 503). Order-path defects of the service's own code were not tested."
  - "No triage lens subagents and no deep-dive subagents ran: the worktree holds no lens files (skills/ is absent), and the baseline already carried a deterministic config-change marker. The orchestrator checked software-defect, process-lifecycle and load-saturation inline. third-party, interfaces and data-db were not tested as hypotheses: docs/lab.md states the lab has no third-party dependency, no proxy tier and no real database."
  - "The judge received a miscounted tally of investigator business probes (11 probes, 5 with 200). The correct tally is 10 probes: 4 with 503, 4 with 200, 2 with 500. No verdict rests on the difference."
  - "started and concluded are the stamps of the first and the last probe (request ids konan-1796154295 and konan-1796154442): a clock command is outside the pre-approved surface. The session read the contract before the first probe and wrote this journal after the last one, so the true wall clock is somewhat longer than 147 seconds."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 1105620
  wall_clock_seconds: 147
---

# Chaos switch enabled: injected 503s on business requests while /health stays green

## Summary

**Root cause identified, high confidence.** The service's internal chaos switch was
turned on at 2026-12-01T19:44:17.760Z with `failure_rate` 0.4 and `error_status` 503
(E1, E2). Since then the service answers a share of business requests with an injected
503, whatever the input: every failed user request in the log carries a
`chaos_failure` line with the same request id (E5–E10). The same product page
succeeded and failed seconds apart (E11 against E9/E10; E16 against E17/E18), which is
why a retry works. `/health` is not affected: 12 of 12 health probes returned 200 while
the switch was on (E15, E20, E21). That is why the dashboard is green.

Impact in the log: 0 of 4 user business requests failed before the switch was enabled
(E12, E13); 3 of 10 failed after it (one product list, one product page, one order:
E6, E8, E10). The switch was still on at the last scrape, 19:47:22Z (E4).

The complaint object, as received: `source: human`, `labels.alertname: human-report`,
no severity stated, `annotations.summary` equal to the complaint text in the machine
core, `startsAt` 2026-12-01T19:44:55Z; the investigation started at the same stamp.

One separate defect was found and is **not** the incident: `GET /products/3` always
fails with HTTP 500, a division by zero on a product with no stock (E23–E28). Only the
investigator's probes reached it.

Not known: who enabled the switch and whether it was intended (see Gaps).

## Timeline

All times are UTC, 2026-12-01.

| Time | Event | Evidence |
| --- | --- | --- |
| 19:44:09.545 | Process starts (`startup`, version 0.1.0); the only startup marker in the log | E29 |
| 19:44:10.538 – 19:44:14.709 | 4 user business requests, all succeed (product list, product pages, one order created) | E12, E13 |
| **19:44:17.760** | **Configuration marker: `chaos_enabled`, failure_rate 0.4, error_status 503, extra_latency_ms 0, through `POST /chaos/enable` from 127.0.0.1:55824** | E1, E2 |
| 19:44:19.809 | First injected failure: `GET /products` returns 503 | E5, E6 |
| 19:44:20.861 | `GET /products/1` returns 200 with the switch on | E11 |
| 19:44:22.958 | Injected failure on an order: `POST /orders` returns 503 | E7, E8 |
| 19:44:27.142 | Injected failure: `GET /products/1` returns 503 (the same path as 19:44:20) | E9, E10 |
| 19:44:29.252 | Last user request in the log (`GET /products/4`, 200) | E32 |
| 19:44:55.342 | Investigation starts: `/health` 200; first scrape shows the gauge at 1 and three 503 counters, no exception series | E15, E3, E14, E22 |
| 19:45:11 – 19:45:13 | Probes of business paths: `/products/1` 200, then 503 one second later; `/orders` 503; each 503 has a `chaos_failure` line | E16, E17, E18, E19 |
| 19:45:24.279, 19:45:28.663 | Latent defect: `GET /products/3` returns 500 twice (ZeroDivisionError) | E23, E24, E25, E26 |
| 19:47:15 – 19:47:20 | 10 more `/health` probes, all 200 | E20, E21 |
| 19:47:22 | Final scrape: gauge still 1; order counters unchanged since the first scrape | E4, E33 |

## Investigation

**Setup.** `KONAN_ADAPTER` is unset, so the contract is `docs/lab.md`. Only
`scripts/probe.sh` (GET, allowlisted paths) and `lab/logs/app.log` were used. No
command was refused.

**Baseline.** `/health` returned 200 with 45.8 s of uptime (E15). The first `/metrics`
scrape showed `faultline_chaos_enabled 1` (E3), three 503 counters on business paths
(E14), a counted `POST /chaos/enable` request, and an empty exception family (E22).
The log (one process lifetime) showed the `chaos_enabled` marker
(E1) between an error-free period and the first failures.

**Triage.** No lens subagents ran (see Gaps). The baseline already held a deterministic
marker, so the orchestrator formed four hypotheses and tested each prediction directly:

- H1 predicts that probes of business paths fail with 503 at random, each with a
  `chaos_failure` line, and that `/health` does not fail. Confirmed: 4 of 10 business
  probes returned 503, each tagged (E17–E19); 12 of 12 health probes returned 200 (E20).
- H2 predicts 500 responses and `unhandled_exception` lines in user traffic. None exist
  before the investigator's probes (E22, E14).
- H3 predicts more than one startup marker, or a reset of uptime. Neither appears
  (E29, E30, E31).
- H4 predicts slow responses and rising latency. The 503s are the fastest responses in
  the log (E6, E8, E10).

Probes of `/products/3`, `/products/4`, `/orders/1` and `/orders` looked for a second
cause behind the obvious one. They found the latent ZeroDivisionError.

**Deep-dive.** Skipped: the evidence for H1 was already deterministic and complete.

**Judge.** One fresh subagent received only the hypothesis list and the verbatim
evidence, without tools. Verdicts: H1 validated, H2 invalidated as a cause of the user
failures (a real but separate defect), H3 invalidated, H4 invalidated. The judge named
four clauses of H1 as stronger than their evidence: "random ~40%" (0.4 is configured,
not measured), "regardless of input" (inferred from same-path opposite outcomes),
"/health keeps answering 200" (two probes only, at that point), and "still on at the
last observation" (true only as of the last scrape). In response, 10 more `/health`
probes and a final scrape were run (E20, E21, E4); the first two clauses stay as
stated limits in Gaps.

## Hypotheses

### H1 — chaos switch injects 503s (infra-process, degradation-switch): validated

The log records the switch being enabled with its parameters (E1) through
`POST /chaos/enable` (E2), and the gauge reads 1 at the first and the last scrape
(E3, E4). Before the marker, user business requests succeed (E12, E13). After it, each
of the three failed user requests is a 503 paired by request id with a `chaos_failure`
line (E5/E6, E7/E8, E9/E10), and the counters agree (E14). The failures do not follow
the input: `/products/1` returned 200 at 19:44:20 (E11) and 503 at 19:44:27 (E10); the
investigator saw the same path return 200 and then 503 one second apart (E16, E17,
E18). Page loads and orders are both hit (E6, E8, E19). `/health` returned 200 on all
12 probes sent while the switch was on (E15, E20), and the health counter has no other
status (E21). At a rate of 0.4, 12 passes by chance has a probability of about 0.2 %.
No evidence against.

### H2 — unhandled exception in the service's code (software-defect): invalidated

The defect is real: `GET /products/3` returns 500 with a ZeroDivisionError both times
it was probed (E23, E26), the stack names the division by `units_in_stock` (E24, E25),
and product 3 has `units_in_stock` 0 (E27). It is not the incident: before the
investigator probed it, the exception family held no series (E22) and no 500 counter
existed (E14); every user failure is a 503 tagged `chaos_failure` (E5, E7, E9); the
final exception count is 2, exactly the investigator's two probes (E28). It is recorded
as a latent finding.

### H3 — process crash or restart (infra-process): invalidated

The process had started 46 s before the first scrape (E29, E30), which is recent. But
user requests succeeded after the startup and before the switch (E12, E13); the 503s
are sub-millisecond answers of a live process (E6); uptime rises without a reset across
the investigation (E15, E20, E30, E31). The log holds one startup marker and no trace
of an earlier process (E29); what ran before 19:44:09 is a gap.

### H4 — load saturation (load-saturation): invalidated

The only support is the status code itself (E14), and the judge gave it no weight.
Against: the log shows about one user request per second, successful requests take
under 2 ms (E12), and the 503s are the fastest responses at 0.25–0.28 ms (E6, E8, E10)
— a request that is rejected before work, not one that waited in a queue. Every 503 is
tagged `chaos_failure` (E5, E7, E9).

## Safe next steps

Read-only only.

1. Ask the owner of the operator surface whether the `POST /chaos/enable` at
   19:44:17.760Z (request id `c43990e248e5`, client 127.0.0.1:55824) was intended, and
   check change or experiment records for that minute.
2. Watch `faultline_chaos_enabled` on `/metrics` and the log for a `chaos_disabled`
   event. After the gauge reads 0, probe `/products`, `/products/1` and `/orders`
   again and confirm that the 503 counters stop rising.
3. Compare the health dashboard with the rate of 5xx in `http_requests_total` on
   business paths: `/health` alone does not show this failure mode.
4. Read `shop.py` line 64 (`get_product`, `turnover_score`) for the zero-stock division,
   and check whether other products can reach `units_in_stock` 0 through orders.
5. If older logs exist outside `lab/logs/`, read them for the period before
   19:44:09.545Z, to test the reporter's "a few minutes ago".

## Gaps

- **Actor and intent of the switch.** The log shows the request, not the person or the
  reason. The `/chaos` surface is outside the investigator's contract, so the switch
  was read only through its log event and its gauge.
- **History before 19:44:09.545Z.** One process lifetime, no rotated backups. The
  reporter's "a few minutes ago" cannot be checked against the 38 seconds between the
  switch and the first probe; an earlier process may have existed.
- **No user traffic after 19:44:29.252Z.** The order counters did not move between the
  first and the last scrape (E33). Continuing impact rests on the investigator's probes
  and on the gauge.
- **Selection logic and the /health exemption.** Both are inferred from outcomes, not
  read from a rule: 3 of 10 user requests and 4 of 10 investigator business probes
  failed; 12 of 12 health probes passed.
- **The order path.** `POST /orders` is outside the GET-only surface. Product 4 lists
  `price` null in the `/products` body; whether an order for it fails was not tested.
- **Lenses and deep-dives.** None ran; the lens files are absent from this worktree and
  the baseline was already decisive. third-party, interfaces and data-db were not
  tested: the lab has no such components.
- **Judge input.** The tally of investigator business probes given to the judge was
  miscounted (11, with 5 successes); the correct tally is 10 (4 × 503, 4 × 200,
  2 × 500).
- **Timestamps.** `started` and `concluded` are probe stamps; no clock command was
  available on the pre-approved surface, so the true wall clock is somewhat longer.
- **Tokens.** `usage.tokens` is null: the session could not capture the totals.

---
konan_journal: 2
investigation:
  id: 2026-12-01-product-3-zero-stock-500
  trigger: "manual (human report; source human, fingerprint human-1796155754, labels.alertname human-report, no severity stated, startsAt 2026-12-01T20:09:14Z; investigation start stamped by the same clock reading)"
  complaint: "Support reports: several customers say a product page errors out with 'Internal Server Error' when they open it — started within the last hour, still happening when they refresh. Other pages load fine for them. No deploys that we know of."
  started: 2026-12-01T20:09:14Z
  concluded: 2026-12-01T20:12:13Z
target:
  name: faultline
  surface_contract: docs/lab.md
verdict: root-cause-identified
root_cause:
  hypothesis: H1
  statement: "The product-detail handler divides units_ordered by units_in_stock with no guard for zero, so every GET /products/3 (the one product with units_in_stock 0) raises an unhandled ZeroDivisionError and returns HTTP 500."
  incident_class: software-defect
  cause: unhandled-exception
hypotheses:
  - id: H1
    statement: "The product-detail handler computes turnover_score = units_ordered / units_in_stock with no guard for zero stock; product 3 has units_in_stock 0, so every GET /products/3 raises an unhandled ZeroDivisionError and returns HTTP 500, while products with non-zero stock succeed."
    incident_class: software-defect
    state: validated
    evidence_for: [E2, E3, E4, E6, E7, E8, E9, E10, E11, E12, E13, E20]
    evidence_against: []
  - id: H2
    statement: "An internal chaos/fault-injection switch is on and injects the 500 responses."
    incident_class: infra-process
    state: invalidated
    evidence_for: []
    evidence_against: [E15, E3, E5, E10, E11]
  - id: H3
    statement: "A restart or rollout at 20:08:45Z put a build in place that introduced the failing code path; the failure began with that process start."
    incident_class: infra-process
    state: inconclusive
    evidence_for: [E1, E16]
    evidence_against: []
  - id: H4
    statement: "Product 3's stock record is wrong or corrupt (units_in_stock should not be 0), and that bad record is the cause."
    incident_class: data-db
    state: invalidated
    evidence_for: [E9]
    evidence_against: [E3, E14]
  - id: H5
    statement: "The failures come from demand exceeding capacity."
    incident_class: load-saturation
    state: invalidated
    evidence_for: []
    evidence_against: [E18, E19, E5, E10]
latent_findings:
  - statement: "Product 4 is served with a null price in the list and the detail response. No request in the telemetry failed on it; the order path for it is a POST, outside the read-only surface, so whether a null price breaks ordering is untested."
    evidence: [E9, E13]
  - statement: "The 500 response body tells the client the internal exception class name."
    evidence: [E10]
evidence:
  - id: E1
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:08:45.897Z"
    quote: |-
      {"ts": "2026-12-01T20:08:45.897Z", "level": "INFO", "logger": "faultline.app", "message": "faultline 0.1.0 started", "event": "startup", "version": "0.1.0"}
  - id: E2
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:08:53.142Z (head of the line; the stack field follows)"
    quote: |-
      {"ts": "2026-12-01T20:08:53.142Z", "level": "ERROR", "logger": "faultline.request", "message": "unhandled exception: division by zero", "request_id": "93833c9ed78d", "event": "unhandled_exception", "exception_type": "ZeroDivisionError"
  - id: E3
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:08:53.142Z (tail of the stack field of the same line, raw JSON escapes kept)"
    quote: |-
      in get_product\n    \"turnover_score\": units_ordered / product[\"units_in_stock\"],\n                      ~~~~~~~~~~~~~~^~~~~~~~~~~~~~~~~~~~~~~~~~~\nZeroDivisionError: division by zero"}
  - id: E4
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:08:53.153Z"
    quote: |-
      {"ts": "2026-12-01T20:08:53.153Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "93833c9ed78d", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 11.894, "client": "127.0.0.1:56490"}
  - id: E5
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:08:56.261Z"
    quote: |-
      {"ts": "2026-12-01T20:08:56.261Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/2 -> 200", "request_id": "af4f587a8db6", "event": "request", "method": "GET", "path": "/products/2", "status": 200, "duration_ms": 0.788, "client": "127.0.0.1:56495"}
  - id: E6
    type: log
    source: "lab/logs/app.log @ 2026-12-01T20:08:59.442Z"
    quote: |-
      {"ts": "2026-12-01T20:08:59.442Z", "level": "INFO", "logger": "faultline.request", "message": "GET /products/3 -> 500", "request_id": "3e546f520019", "event": "request", "method": "GET", "path": "/products/3", "status": 500, "duration_ms": 5.095, "client": "127.0.0.1:56500"}
  - id: E7
    type: metric
    source: "/metrics scraped 2026-12-01T20:09:28Z (request_id=konan-1796155768-79099), before any investigator probe of a product page"
    quote: |-
      http_requests_total{method="GET",path="/products/{product_id}",status="500"} 4
  - id: E8
    type: metric
    source: "/metrics scraped 2026-12-01T20:09:28Z (request_id=konan-1796155768-79099)"
    quote: |-
      http_exceptions_total{type="ZeroDivisionError"} 4
  - id: E9
    type: probe
    source: "/products request_id=konan-1796155779-79106 (HTTP 200)"
    quote: |-
      [{"id":1,"name":"Anvil","price":49.5,"units_in_stock":118},{"id":2,"name":"Toaster","price":23.0,"units_in_stock":39},{"id":3,"name":"Unobtainium Ingot","price":999.0,"units_in_stock":0},{"id":4,"name":"Mystery Box","price":null,"units_in_stock":75},{"id":5,"name":"Rubber Duck","price":6.25,"units_in_stock":500}]
  - id: E10
    type: probe
    source: "/products/3 request_id=konan-1796155780-79111"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796155780-79111"}
      -- HTTP 500 in 0.004889s request_id=konan-1796155780-79111
  - id: E11
    type: probe
    source: "/products/3 request_id=konan-1796155788-79170 (8 s after E10)"
    quote: |-
      {"error":"internal server error","exception_type":"ZeroDivisionError","request_id":"konan-1796155788-79170"}
      -- HTTP 500 in 0.003455s request_id=konan-1796155788-79170
  - id: E12
    type: probe
    source: "/products/1 request_id=konan-1796155780-79116"
    quote: |-
      {"id":1,"name":"Anvil","price":49.5,"units_in_stock":118,"units_ordered":2,"turnover_score":0.01694915254237288}
      -- HTTP 200 in 0.001927s request_id=konan-1796155780-79116
  - id: E13
    type: probe
    source: "/products/4 request_id=konan-1796155787-79160"
    quote: |-
      {"id":4,"name":"Mystery Box","price":null,"units_in_stock":75,"units_ordered":0,"turnover_score":0.0}
      -- HTTP 200 in 0.001404s request_id=konan-1796155787-79160
  - id: E14
    type: probe
    source: "/orders request_id=konan-1796155781-79126 (HTTP 200)"
    quote: |-
      [{"id":1,"product_id":1,"quantity":2,"total_price":99.0,"created_at":"2026-12-01T20:08:51.083+00:00"},{"id":2,"product_id":2,"quantity":1,"total_price":23.0,"created_at":"2026-12-01T20:08:58.383+00:00"}]
  - id: E15
    type: metric
    source: "/metrics scraped 2026-12-01T20:09:50Z (request_id=konan-1796155790-79180); same value at the 20:09:28Z scrape"
    quote: |-
      faultline_chaos_enabled 0
  - id: E16
    type: metric
    source: "/metrics scraped 2026-12-01T20:09:28Z (request_id=konan-1796155768-79099)"
    quote: |-
      process_uptime_seconds 42.82215750031173
  - id: E17
    type: probe
    source: "/health request_id=konan-1796155768-79094"
    quote: |-
      {"status":"ok","uptime_seconds":42.7537787090987}
      -- HTTP 200 in 0.002718s request_id=konan-1796155768-79094
  - id: E18
    type: metric
    source: "/metrics scraped 2026-12-01T20:09:50Z (request_id=konan-1796155790-79180)"
    quote: |-
      http_request_duration_seconds_sum{method="GET",path="/products/{product_id}"} 0.036902873776853085
      http_request_duration_seconds_count{method="GET",path="/products/{product_id}"} 13
  - id: E19
    type: metric
    source: "/metrics scraped 2026-12-01T20:09:50Z (request_id=konan-1796155790-79180); same value at the 20:09:28Z scrape"
    quote: |-
      process_max_rss_bytes 48906240
  - id: E20
    type: metric
    source: "/metrics scraped 2026-12-01T20:09:50Z (request_id=konan-1796155790-79180), after two investigator probes of /products/3"
    quote: |-
      http_requests_total{method="GET",path="/products/{product_id}",status="500"} 6
gaps:
  - "No telemetry exists from before 2026-12-01T20:08:45Z: lab/logs/app.log begins at a process start and has no rotated backups, and the counters reset with the process. The complaint's onset ('within the last hour') and whether the failure predates this process start cannot be checked."
  - "Source history and deploy records are outside the surface, so H3 stays inconclusive: nothing shows which build ran before 20:08:45Z or whether it guarded the division."
  - "No stock history: the surface shows product 3 at units_in_stock 0 now, not when or how it reached 0, nor whether 0 is the true inventory figure."
  - "Only one product has zero stock, so 'any zero-stock product fails' rests on one product id."
  - "The triage lenses were not spawned as separate agents: the lens files are not in this working copy, and the whole log was small enough to read in full. The orchestrator swept the lenses itself; one independent judge reviewed the evidence. The third-party and interfaces lenses had nothing to examine: docs/lab.md records no external dependency and no gateway tier."
  - "Write paths are outside the read-only surface: the order path for product 4 (null price) was not exercised."
  - "'Several customers' cannot be counted: every client address in the log is 127.0.0.1. Four end-user requests failed in the observed window."
  - "usage.tokens is null: the session could not capture the orchestrator totals."
usage:
  model: claude-fable-5-2
  tokens: 1015280
  wall_clock_seconds: 179
---

# Product 3 page returns HTTP 500: divide-by-zero on zero stock

## Summary

**Root cause identified, high confidence.** The product-detail handler computes
`turnover_score = units_ordered / units_in_stock` with no guard for zero (E3). Product 3
("Unobtainium Ingot") has `units_in_stock` 0 (E9), so every `GET /products/3` raises an
unhandled `ZeroDivisionError` and returns HTTP 500 (E2, E4, E10, E11). It is a software
defect, deterministic for that input.

Impact: one product page. All six observed requests for product 3 failed: four from end
users (E4, E6, E7) and two investigator probes (E10, E11). Products 1, 2 and 4, the
product list, orders and health all answer 200 (E5, E9, E12, E13, E14, E17). The failure is
still active at 20:09:48Z (E11) and a refresh cannot clear it.

Not confirmed: when it started. The process started at 20:08:45Z (E1) and no telemetry
exists from before that, so the reported onset "within the last hour" and the "no deploys"
statement could not be checked (H3, inconclusive).

## Timeline

All times UTC, 2026-12-01.

- **20:08:45.897** — process start, `faultline 0.1.0 started` (E1). The log begins here.
- **20:08:53.142** — first end-user failure: `ZeroDivisionError` in `get_product`, then
  `GET /products/3 -> 500` (E2, E3, E4).
- **20:08:56.261** — an end-user `GET /products/2` returns 200 between failures (E5).
- **20:08:59.442** — fourth and last end-user failure in the window (E6).
- **20:09:14** — complaint received; investigation starts.
- **20:09:28** — baseline: health `ok` with uptime 42.8 s (E16, E17); four 500s on the
  product-detail route and four `ZeroDivisionError`s (E7, E8); chaos gauge 0 (E15).
- **20:09:40** — probe of `/products/3` reproduces the 500 (E10); `/products/1` returns
  200 (E12).
- **20:09:48** — second probe of `/products/3` fails the same way (E11).
- **20:09:50** — final scrape: the 500 counter is 6, the four user failures plus the two
  probes (E20).

No configuration, flag-change or chaos marker appears in the log. The only lifecycle
marker is the process start (E1).

## Investigation

- **Setup.** `KONAN_ADAPTER` is unset, so the contract is `docs/lab.md`. All access was
  read-only: `scripts/probe.sh` GETs and reads of `lab/logs/app.log`.
- **Baseline.** Health is green while the business surface fails — the healthy-monitoring
  shape (E17 against E7). The metrics showed every 500 on one route and one exception
  type (E7, E8). The log, read in full, showed all four user 500s on `/products/3`.
- **Triage.** The orchestrator swept the lenses itself instead of spawning lens agents
  (see Gaps). Five hypotheses came out of it.
- **Deep-dive.** None spawned: targeted probes made the H1 evidence deterministic.
  `/products/3` failed twice (E10, E11); products 1 and 4 returned 200 (E12, E13).
- **Judge.** One fresh agent received only the hypotheses and the verbatim evidence. Its
  verdicts: H1 validated; H2, H4 and H5 invalidated; H3 inconclusive. Round one
  concluded; the item that would settle H3 is outside the surface.

## Hypotheses

### H1 — unguarded division in the product-detail handler (validated)

The stack names the line: `units_ordered / product["units_in_stock"]` in `get_product`,
raising `ZeroDivisionError` (E2, E3), and the same request id is the `GET /products/3 ->
500` access line (E4). Product 3 is the only product with zero stock (E9). The failure
reproduces on every attempt (E10, E11). Controls pass: product 1, with stock 118, returns
a `turnover_score` (E12), and product 4, with zero orders and stock 75, returns 0.0 (E13),
so the denominator is what matters. The counts close: four 500s equal four exceptions
before probing (E7, E8), six after two probes (E20). No evidence points against it.

### H2 — chaos switch injecting errors (invalidated)

The chaos gauge is 0 at both scrapes (E15) and the log holds no chaos or
simulated-exception event. The failures are a real arithmetic error at a source line
(E3), selective by product id: product 2 succeeds between failures (E5) while product 3
fails every time with the gauge at 0 (E10, E11).

### H3 — a restart or rollout introduced the failure (inconclusive)

A process start at 20:08:45Z is real (E1, E16), and the first failure follows it by 8 s.
But the log begins at that start, so every event follows it; the timing is an artefact of
the window. Nothing shows which build ran before. Even if true, this explains when the
defect arrived, not how it fails — the mechanism stays H1's. What would settle it: the
handler's source in the build that ran before 20:08:45Z, or a pre-restart result for
`/products/3`.

### H4 — product 3's stock record is corrupt (invalidated)

The record is well-formed and zero stock is an ordinary state for a catalogue item (E9).
No order touches product 3 (E14) and nothing shows a mutation or sync fault. The zero is
the trigger; the failure is the code raising on an in-domain value (E3). Whether 0 is the
true inventory figure was not checkable.

### H5 — load saturation (invalidated)

Thirteen product-detail requests in total, about 2.8 ms mean (E18). Peak RSS is flat
across scrapes (E19). The failures are fast and carry a code exception (E10), with
healthy sub-millisecond traffic interleaved (E5).

## Safe next steps

- Read the `get_product` source at the line the stack names (`shop.py`, line 64) and
  confirm there is no zero-stock guard.
- Read the deploy and version-control history for that line to settle H3: when the
  division arrived, and what ran before 20:08:45Z.
- Read the stock history for product 3 to learn when it reached 0; that time is the
  likely onset of the customer reports.
- Read why the process started at 20:08:45Z (supervisor or platform records), given the
  report of no deploys.
- Check, on a non-production copy, whether an order for product 4 (null price) succeeds.

## Gaps

- **No history before 20:08:45Z.** The log begins at a process start with no rotated
  backups, and the counters reset with the process. The reported onset and anything
  before the restart are out of reach.
- **No source or deploy records.** They are outside the surface, so H3 cannot be settled
  here.
- **No stock history.** The surface shows the current value only.
- **One zero-stock product.** The claim that any zero-stock product fails rests on one id.
- **Lenses not spawned as agents.** The lens files are not in this working copy and the
  log was small enough to read in full, so the orchestrator did the sweep and one judge
  reviewed it independently. Third-party and interfaces had nothing to examine in this
  lab.
- **Write paths untested.** POST is outside the read-only surface; the product 4 null
  price is recorded as a latent finding only.
- **Customer count unverifiable.** Every client address is 127.0.0.1; four end-user
  requests failed in the observed window.
- **Token usage unknown.** `usage.tokens` is null.

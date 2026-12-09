# Architecture & flows

Three pictures of konan, kept current with the code (a PR that changes structure or
flow updates the affected diagram — the docs gate covers diagrams). Solid = shipped;
dashed = planned, labeled with its tracker reference. Contracts behind the pictures:
[product.md](product.md), [triggers.md](triggers.md), [lab.md](lab.md).

## The system

Detection lives outside. One adapter design normalizes every delivery into the same
complaint object; the loop never knows which adapter fired. The investigator touches
the target read-only, through a mechanical allowlist and a content-based boundary
hook (`hooks/boundary.py`) — a security boundary is never a prompt. The eval spine is
blinded from investigations by contract.

```mermaid
flowchart LR
  human[Human reporter] --> konancmd
  stack[Observability stack] -->|webhook call, token| recv["receiver, scripts/receive.py"]
  recv -->|one line per new firing alert| inbox[alerts inbox]
  evalside[Operator, eval-side] -->|scripts/alert.sh| inbox
  stack -.->|webhook, planned #35| fire

  subgraph adapters[Trigger adapters — one design]
    konancmd["/konan manual"]
    shift["/oncall shift, Monitor"]
    fire["cloud routine fire endpoint"]
  end
  inbox --> shift

  konancmd --> c[complaint object]
  shift --> c
  fire -.-> c

  c --> loop[investigate loop]
  loop -->|"read-only probes (allowlist + boundary hook)"| target[("target — faultline lab")]
  loop -.->|"read-only MCP tools, planned v0.2 target adapter proof"| obs[("observability plane — Grafana Cloud")]
  loop --> journal[journal — every claim cites evidence]

  journal --> page[page the owner]
  journal --> scorer[deterministic eval scorer]
  journal -.->|planned #23| tracker[team tracker]

  classDef planned stroke-dasharray: 5 5
  class fire,tracker,obs planned
```

## The investigation loop

Baseline before judgment; one triage sweep by the main session; every hypothesis must
predict observable state; a judge in every investigation whose job is to refute; blind
parallel lenses in a second round when the judge does not validate. "No incident" is a
legitimate, evidence-requiring verdict, and the judge reads it too.

The judge runs at the effort `medium`. It makes one model call over a closed list and uses
no tool, and its thinking was most of the wait of the main session; a measure of the 11
judge requests of the round `light-1-konan` (#94, #167) gave the same verdict on the
conclusion at `medium` as at `high`, in 35 s against 59 s. The known cost: in that
measure the judges at `medium` left out the item "what would settle it" for 6 side
hypotheses that they did not validate, the judges at `high` for none, and none of the 6
was for a conclusion. The lenses and the deep-dive agents keep the effort of the session.

```mermaid
flowchart TD
  c[complaint — recorded verbatim, untrusted] --> b[baseline: know normal first]
  b --> t[triage: one sweep by the main session over each discipline]
  t --> q{hypotheses worth spend?}
  q -->|no: clean sweep, the claim is no incident| j
  q -->|yes| d[deep-dives per hypothesis — confirm AND refute]
  d --> j[adversarial judge: validated / invalidated / inconclusive]
  j --> r{validated, evidence exhausted, or budget hit?}
  r -->|not validated: second round| l[discipline lenses in parallel, blind to each other and to the main session]
  l --> d
  r -->|conclude| v[verdict: root-cause-identified / no-active-incident / inconclusive]
  v --> jr[journal: evidence-cited, schema-enforced]
  jr --> ck[check of the journal: scripts/check-journal.py]
```

## The on-call trigger path

The inbox line is durable: an alert raised while nobody watches waits, and the
latency stamp shows the wait honestly. Between events the shift is idle at zero
model cost — delivery is push or event, never poll. A webhook call reaches the inbox
through the receiver, which runs while a shift or the operator runs it. A call that
finds no receiver is not stored; the stack sends a firing alert again.

```mermaid
sequenceDiagram
  participant A as Alerter (stack / eval-side)
  participant R as scripts/receive.py
  participant I as alerts/inbox.jsonl
  participant S as /oncall shift session
  participant T as target telemetry
  participant O as shift owner

  S->>I: shift start: Monitor tail — event-driven
  S->>R: start the receiver (when the token file exists)
  Note over S: catch-up: any line no journal cites
  A->>R: webhook call with the token (stack)
  R->>I: append one complaint line per new firing alert
  A->>I: or append the line with scripts/alert.sh (eval-side)
  I-->>S: new line delivered
  S->>T: probes, logs, metrics — read-only
  S->>S: investigate: sweep, deep-dives, judge
  S->>S: journal written, committed locally
  S->>O: page — one-line verdict
  Note over I,S: machine asleep? the line waits; latency stamped
```

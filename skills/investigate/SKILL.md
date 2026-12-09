---
name: investigate
description: "Use when asked to investigate a suspected production issue, incident, outage, error spike, or 'something is wrong' report against a target system. Runs the konan investigation loop: baseline first, one triage sweep by the orchestrator, an adversarial judge in every investigation, parallel discipline lenses in a second round when the judge does not validate, evidence-cited conclusion. Read-only always; 'no incident' is a legitimate verdict."
---

# Investigate

Prime directives, in force for every step:

- **Argue only from telemetry** gathered through the target's surface contract. Every
  claim cites its evidence: a quoted log line with timestamp, a metric name and value,
  or a probe response with status. No citation, no claim.
- **Read-only, always.** You observe the target; you never change it.
- **"No incident" is a legitimate conclusion** — reaching it requires evidence too.
- **Correlated is not causal.** A suspicious signal near the failure is a hypothesis,
  not a cause, until its prediction checks out.
- **Your probes are telemetry-visible.** Read-only probes still increment request and
  exception counters, and can exercise latent defects. Your stamped request-id prefix
  distinguishes your traffic from users' — when assessing user impact, count only
  non-investigator traffic; a defect only your own probes have triggered is a **latent**
  finding, not the active incident.
- **Each message rereads the whole conversation.** Send the calls that do not depend
  on each other in one message. Keep long output out of the conversation: count and
  filter inside the command, and do not print a whole log.

## 0. Setup

The setup is two messages. The first message holds: the read of this file, the read of
[report-contract.md](report-contract.md), the list of the lens files (one call of the
file search tool of the session on `skills/investigate/lenses/*.md`, or the one command
`ls skills/investigate/lenses` when the session has no such tool), the command of item 1
as a call of its own, and the time stamp of the start (`date -u +%Y-%m-%dT%H:%M:%SZ`)
when the trigger that started you did not take it. When that trigger made one of these
calls already, do not repeat it. The second message holds the read of the surface contract and the read of each lens
file: their paths come from the answers of the first message. The investigation itself
reads no other file of instructions: not `AGENTS.md`, not `docs/triggers.md`, and not
the schema file, which the check of the journal enforces. A trigger skill reads what its
own text names.

1. Read the target surface contract — the document defining what you may probe, where
   logs live, and what metrics exist. The adapter in use is named by the environment
   variable `KONAN_ADAPTER`; it holds the path of an adapter document under `docs/adapters/`.
   Read it with exactly one command, `printenv KONAN_ADAPTER`, and chain nothing to it (no `;`,
   `&&`, `||`, pipe, or `echo "exit=$?"` after it): a chained command is outside the pre-approved
   surface and is refused. No output means the variable is unset or empty; then the contract is this
   repo's lab, `docs/lab.md`. Under an adapter document the lab's files and probes are out of bounds,
   and the journal's `surface_contract` field names the document in use. Touch
   nothing outside that contract.
2. Record the complaint verbatim (who reports what, since when — as given).
3. Budget for this investigation, unless the caller overrides: at most 2 rounds, the
   parallel lenses in the second round only, at most 3 deep-dive agents per round. A
   deep-dive agent that works through a lens file is no lens of the triage, and it can
   run in each round. When the budget runs out you conclude with the honest state — never
   with manufactured certainty.

## 1. Baseline — know normal before declaring abnormal

Capture, via the contract's surface: current health, a metrics snapshot, and the recent
log tail. Establish what normal looks like (steady counters, error-free cadence, stable
latency). Later, every hypothesis must predict a deviation from THIS baseline, and its
validation probes that prediction.

## 2. Triage: one sweep by the orchestrator (cheap; it gates everything after it)

The orchestrator makes the triage sweep itself. The three lens files, which you read
in the setup, are your list of what to look for in each domain. Sweep
each domain against the baseline with targeted queries. Sweep all three also when the
complaint names one: complaint framing is untrusted (misattribution is normal, and
secondary causes hide behind obvious ones). For each domain, record its anomalies with
cited evidence, or "no anomaly" with the checks you made. When the surface gives you no
way to look at a domain, say so under Gaps: that is the one reason to leave a domain
out.

Turn the findings into a hypothesis list. A hypothesis is:
`{cause statement, incident class, prediction (observable state it implies), evidence so
far}`. If the sweep finds no anomaly and the baseline diff is clean, the candidate
conclusion is **no incident**, and the checks performed are its evidence. It goes to
the judge like every other conclusion.

## 3. Deep-dive — hypothesis-parallel

**The orchestrator selects.** Rank hypotheses by: evidence strength from triage,
explanatory power against the complaint, cost of the decisive test (prefer cheap tests
that can kill a hypothesis), and severity if true. Take at most the budgeted number. A
hypothesis whose triage evidence is already deterministic and complete skips deep-dive
and goes straight to the judge — deep-dives exist to fill evidence gaps, not to
re-prove. Spawn one subagent per selected hypothesis (parallel in a single message when
there are several — one hypothesis is one agent, never ceremony), through the fitting
lens, tasked to **confirm and refute**:

> "Test this hypothesis with targeted queries only — probe what it predicts, and
> actively seek disconfirming evidence. Never collect everything. Return: proposed
> verdict, evidence for, evidence against, confidence, what is still missing."

## 4. Judge — adversarial, evidence-only

The judge runs in every investigation, also for a conclusion of no incident. For that
conclusion the claim "no active incident" is one entry of the list, and the checks
performed are its cited evidence.

Spawn one fresh judge subagent whose prompt contains only the hypothesis list with the
verbatim cited evidence (quotes, not summaries) — no lens reasoning, no narrative. Its
job is to refute, not to bless:

> "For each hypothesis: does the cited evidence actually support it? Verdict
> validated / invalidated / inconclusive. For every non-validated verdict, state what
> single piece of evidence would settle it."

The judge sees claims and evidence, never the investigation story — that firewall
prevents narrative capture.

Start each judge with the `effort` parameter of the agent call set to `medium`. The
judge reads a closed list and uses no tool, and a measure of 11 judge requests gave the
same deciding verdict at this level in about half the time.

## 5. Iterate or conclude

The conclusion is the claim that you propose as the result: the hypothesis of the root
cause, or the claim of no incident. The verdict of the judge on that claim decides.

- A **validated** hypothesis whose prediction was confirmed by probing, or a validated
  claim of no incident → conclude. When the judge validates a hypothesis whose prediction
  no probe confirmed yet, probe the prediction first. When the probe does not confirm
  it, the conclusion is not validated.
- The parallel lenses run only in a second round, after a judge verdict that does not
  validate the conclusion. When the judge gives the hypothesis of the conclusion a state
  other than validated, or does not validate the claim of no incident, and the budget
  holds a second round: spawn every lens whose domain the evidence so far cannot
  exclude, and for a vague complaint or a claim of no incident that is all of them.
  Never spawn a lens as coverage theater. Spawn them in a single message so they run in
  parallel, each blind to the others and to your story. Start no other judge before the
  lenses answer: a round has one judge. Each lens prompt contains exactly: the lens file
  path, the surface contract path, the complaint verbatim, the baseline summary, and the
  question below. It holds nothing else: not your hypotheses, and not the verdict of the
  judge. Each lens answers only:

  > "Anomalies in your domain? At most 3 findings, each with cited evidence. No deep
  > dives, no fixes, no speculation beyond your domain."

  Collect the findings, deduplicate them against your list, and refine the hypothesis
  list. The judge's "what would settle it" items are targeted gathering for this round.
  The orchestrator gathers them itself, in the message that starts the lenses or after it,
  or gives an item to a deep-dive agent, and it still selects which hypotheses proceed
  (step 3). Then a fresh judge judges the refined list (step 4).
- Budget or evidence exhausted → conclude with the honest state: ranked hypotheses,
  verdicts, and gaps.

## Conclusion — write the journal

The investigation ends by writing exactly one file, the journal, per
[report-contract.md](report-contract.md): `journals/<YYYY-MM-DD>-<slug>.md` — a YAML
machine core (shape-enforced by [journal.schema.json](journal.schema.json)) over a
human body. Take the time stamp of the conclusion with one call before you write
(`date -u +%Y-%m-%dT%H:%M:%SZ`): it is `concluded`, and you take no second stamp after
the write. While writing it:

- **Verdict**: root-cause-identified / no-active-incident (latent findings ride along)
  / inconclusive. The machine core carries the complete tested-hypothesis list with
  the judge's states — killed hypotheses are results too. A root cause names its
  `cause`: one id of the contract's list ("Causes, defined"), in the class of the root
  cause — the id states the mechanism, the statement the instance.
- **Evidence ledger**: every quote verbatim; hypotheses cite by `E<n>` reference. No
  citation, no claim — the schema rejects an uncited hypothesis.
- **Timeline** anchored to evidence ids, including any configuration/deploy/flag-change
  markers found in logs — a behavior change right after a config-change marker is
  prime timeline evidence.
- **Safe next steps** — read-only suggestions only; remediation is out of scope.
- **Gaps**: what could not be checked, and why — an empty list is a deliberate claim
  that nothing was out of reach.
- **The section `## Investigation`** tells the rounds as they ran: the triage is the
  sweep of the orchestrator, and the lenses are named only when a second round started
  them.

After the write, in your next message: Run `scripts/check-journal.py` on the journal,
and write no check script of your own. The command is `scripts/check-journal.py
journals/<id>.md`, where `<id>` is the name of the file that you wrote, with nothing
chained to it. It checks the schema and the referential rules of the report contract,
and it prints every violation in one pass, each on a line that starts with `violation:`.
Correct them all with edits in one message, then run the command again. After two rounds
of corrections, record under Gaps each violation that the last run still prints, and
stop correcting: that ends the investigation too. A pass is a line that starts with
`ok:`, and it ends the investigation. The check is part of the investigation: a trigger
that commits the journal or pages a person does that after the check. Then return to the
trigger that started you for its next step; with no such step, give your final answer.

When the command cannot check the journal, apply the two enforcement layers of the
report contract by hand, and say so under Gaps; the investigation ends with that. That
is the case when the command does not exist (a workspace without the konan scripts),
when it is refused, and when it ends with no line that starts with `ok:`, `violation:`
or `unreadable:`. Only in that case you read the schema file. A line `unreadable:` names
a fault of the frontmatter: correct it and run the command again.

## Rules that survive contact

- The healthy-monitoring trap: a green health endpoint while business traffic fails is
  a known incident shape — always check the business surface, not just health.
- Prefer disconfirming queries; the fastest investigations kill hypotheses early.
- Data-dependent failures are real: "most inputs succeed, specific inputs fail" is a
  defect shape, not noise.
- Uptime resets, counter resets, and startup markers are process-lifecycle evidence —
  read them before theorizing.

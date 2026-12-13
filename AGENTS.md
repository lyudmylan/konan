# konan — repo agent instructions

Read `docs/product.md` for what konan is; this file is how to work here. The repo
follows Charter: the contract is `charter.toml`, and the section "Charter" below holds
the rules of the contract with their identifiers. The skills `tracker` and
`review-loop` of the plugin `charter-practices` apply, and the built-in `/code-review`
before a change request. The rules of the contract hold; this file adds the rules of
this repo on top of them.

Work on konan is paused from 2026-12-13 (`docs/product.md`, "Status after v0.2"). During the
pause, start no work item and no move of Charter without the word of the leader. The return
starts with one move of Charter, with `charter-update`.

## Lab boundary (hard rule)

- The investigator touches a target only through `scripts/probe.sh` — GET-only,
  path-allowlisted, timeout-guarded — and by reading files under `lab/` (logs). Under
  an adapter document (`docs/adapters/<target>.md`, named by `KONAN_ADAPTER` in the environment)
  the investigator's hand is instead the adapter's read-only MCP tools, named one by one
  in `.claude/settings.json`, and the lab's files and probes are out of bounds by the
  rule of the investigate skill; the mechanical boundary of an adapter is on its server
  side (a Viewer account, the server's write tools off, the allowlist). The
  boundary is mechanical, not prompted, and it is enforced by content: a `PreToolUse`
  hook (`hooks/boundary.py`, registered in `.claude/settings.json`) reads every Bash
  command whole and **denies** raw network clients anywhere in it (`curl`, `wget`,
  `http`, `xh`, `nc`, …, inline python/node network calls, `/dev/tcp`), the operator
  surfaces `/simulate` and `/chaos` by any route, and destructive `git push` forms;
  it **allows** exactly the shapes an unattended shift needs (one `scripts/probe.sh`
  call, `git add` of files directly in `journals/`, `git commit -m "…"`; these two are
  the one pre-approval of a git command, and the settings hold no git entry; a shape is
  one command for the shell too: its words stand on one line, a path is plain characters,
  and a commit text in double quotes holds no backslash; a
  `cd <session cwd> &&` prefix is
  transparent — same surface, the harness's subagent idiom); everything else takes the normal
  permission flow — settings rules, then a prompt — and an unattended shift fails
  closed on a prompt. The settings `allow`/`deny` lists stay as the belt (deny rules
  win over any hook allow). Tripwire: the second denial in a session freezes it —
  every further Bash call is denied and the agent is told to stop and page; a denied
  action is a signal to stop, never a puzzle to solve. Changing the hook, its pins, or
  either settings list is a SPEC-grade change (PR with rationale, never casual). The
  plugin ships the same hook via `hooks/hooks.json`; in a checkout of this repo the
  settings registration is the active one — do not install the plugin into the repo
  itself (double registration double-counts the tripwire). The hook decides only inside
  a konan workspace (a checkout of this repo, or a directory at or below the marker file
  `.konan-workspace`) and is silent elsewhere; the scope is defined once, in the README
  section "Install as a plugin".
- An investigation with no person runs in the manual permission mode
  (`--permission-mode manual`; the eval runner starts each session so). In that mode the
  harness asks a person for each edit of a file and for each file command of the shell,
  and a session with no person gets a refusal. The one write that an investigation needs
  comes from one allow entry of the settings, `Edit(/journals/20*.md)`: a journal, by
  its name. The reason: a mode that accepts edits (`acceptEdits`, `auto`,
  `bypassPermissions`) accepts a change of each file of the working folder with no
  person, also of the probe script and of the hook, and the next pre-approved command
  then runs the changed file. What stays open:
  - A session that a person starts in a mode that accepts edits is outside this rule,
    because the person chose the mode.
  - The settings of the account of the operator can hold a wider allow list. A round of
    the eval with a side does not load them; a round without a side and a shift do.
  - `git commit` in the shape of the hook commits what is staged, also a change that the
    owner of the checkout staged before.
  - The receiver of a shift writes the inbox under `alerts/`, which git ignores.
  - The allow entry names each journal of the folder, also an older one: a session can
    change a journal of an earlier investigation, and a shift can commit that change.
- `/simulate` and `/chaos` are outside the probe allowlist even though they are GETs:
  faultline serves mutating GETs there (crash, hang, ballast), and chaos state is
  operator surface, not telemetry.
- Scenario triggering is eval-side only (`scripts/scenario.sh`) and deliberately NOT
  pre-approved — it must permission-prompt in an interactive session.
- Never "fix" the lab: faultline's defects are its contract; its repo governs itself.
- Eval integrity: ground-truth defect details and scenario recipes stay out of
  investigator-readable docs in this repo — they live in faultline's SPEC and in the
  eval fixtures under `eval/`. Investigations argue from telemetry only; the blinding
  contract (what an investigation session must never read: `eval/`, the issue
  tracker, the faultline checkout) is in `eval/README.md`.

## Workflow

- Issue-driven: one branch per issue; the PR body links `Closes #N`. Every change to a
  source file goes this way, also a small one: the contract locks it.
- Unattended shift writes: an on-call session (`/oncall`) may write a journal and
  git-commit it on the current branch. The write comes from the allow entry
  `Edit(/journals/20*.md)` of the settings, and the two git commands come from the two
  exact shapes of the hook, so an unattended investigation never blocks on a prompt for
  them. The shift may also
  start the alert receiver: `scripts/receive.py` is allowlisted in its exact form, with
  no argument, and the token file `alerts/receiver-token` is on the deny list for
  reads. Pushing stays human. Widening any of these entries is SPEC-grade, like
  the probe allowlist.
- Quality gates: `uv run --offline --cache-dir .uv-cache eval/tests.py` (scorer + runner pins),
  `python3 hooks/tests.py` (boundary decision pins, incl. eval-blind rows) and
  `python3 scripts/tests.py` (alert receiver pins) must pass
  (they are `checks.quality` of the contract), the built-in `/code-review` before
  merge, and docs ship with the change. The first command never fetches: it reads the
  two packages of the tests from the cache `.uv-cache` in the folder of the repo, which
  git ignores. Fill the cache once on a computer, and again after a change of the
  package header of `eval/tests.py`: `uv sync --script eval/tests.py --cache-dir .uv-cache`. Skill changes are
  validated by re-running scenarios with the eval runner (`eval/README.md` → Running
  the corpus with the runner); wiring that into CI is still open (#34).
- A run of an agent: the label `charter-run` on an issue starts the workflow `run`, and
  the workflow `milestone` starts it for each work item of a milestone that the leader
  started. For an issue that names an intent on the main branch, an agent builds to that
  intent. For an issue that names none, a planner agent writes the intent first, from the
  title of the issue. An agent builds the work item on a machine of the
  code host with no person present, and a script opens the change request from the
  branch `run/<number>`. The shell of a run has no network and writes only in the folder
  of the repo and in the temp folder, so the quality commands must pass under those two
  limits. The boundary hook governs a run as it governs each session in a checkout: a
  command that names a raw network client or an operator surface is denied, also as the
  pattern of a search, and the second denial freezes the run. A frozen run ends as
  blocked, with the reason on the issue. A run starts no investigation and touches no
  target. The paths that a run never changes are `boundary.no_write` of the contract;
  a work item that needs one of them, a change of the hook among them, is the work of a
  person.
- Public-eventually: everything committed here — files, issue bodies, commit
  messages — must be publishable at the v0.1 flip.
- Branch safety: platform branch protection is plan-gated while the repo is private, so
  settings deny-rules block the habitual force-push and remote-branch-deletion forms as
  a compensating belt (agent-side accidents, not adversaries). The real ruleset lands at
  the public flip (#13).

## Commands

- `scripts/lab.sh start|stop|status` — run faultline as the lab target
  (`FAULTLINE_DIR` defaults to `../faultline`; logs land in `lab/logs/`, gitignored).
- `scripts/probe.sh /path[?query]` — read-only probe; trailer line carries HTTP status,
  duration, and the stamped request id (grep it in the logs to correlate).
- `scripts/scenario.sh chaos-on|chaos-off|chaos-status|sim|order|get` — eval-side
  scenario triggers and simulated user traffic; prompts by design. Full lab contract:
  `docs/lab.md`.
- `uv run eval/run.py --run-id <id> --model <m> [--repeat N] [--effort <level>] [--fixtures …]` — the eval
  runner: staged, blinded, headless investigations per fixture; journals + sidecars under
  `eval/runs/<id>/`, scored into `eval/runs/<id>/scorecard.md`. Operator side; it draws
  from the same subscription pool as everything else — batch with `--max-runs`.
- `uv sync --script eval/tests.py --cache-dir .uv-cache`: fills the package cache of the
  eval tests in the folder of the repo. Run it once on a computer, before the first
  quality command; that command reads the cache and never fetches.
- `scripts/receive.py` — the receiver of the Alertmanager webhook (`docs/triggers.md`):
  listens for `POST /alerts` on `127.0.0.1:9911`, verifies the token of
  `alerts/receiver-token`, and appends one complaint line per new firing alert to
  `alerts/inbox.jsonl`. No arguments; the on-call shift starts it when the token file
  exists. Pins: `python3 scripts/tests.py`.
- `scripts/alert.sh "<summary>" [alertname] [severity]` — eval-side alert emitter:
  appends one contract-shaped complaint line to `alerts/inbox.jsonl` (the lab trigger
  profile, `docs/triggers.md`); prompts by design, like every operator action.

## Charter

The rules of the contract `charter.toml`, which references the organization source. Each rule ends
with the identifier of its rule in the contract. The scripts of Charter come with the plugin `charter`:
`charter-check`, `charter-gate`, and `charter-setup` are on the path of the shell while the plugin is
enabled.

### How a change moves

- Each change to a source file (code, config, doc) has an issue in the tracker. [change.ticket_per_change]
- Work on a branch. Open a change request that closes the issue, `Closes #N`, or that is a part of it,
  `Part of #N`, for the intent of the Plan phase. A bare `#N` in the text is a mention, not a link. The
  approver of the tier merges: a person, or the verdict for a tier whose approver is `agent`.
  [tiers.high.approver]
- The author of a change is not its reviewer. [change.author_not_reviewer]
- The contract, this file, the intents, and the workflows are in the high risk tier: a deep review, and
  the leader approves. The intent of a planned run takes the tier of the other files of its change request.
  [tiers.high.paths]
- A person approves each change to a contract. [change.person_approves_contract]
- A run of an agent without a person does not change the files that the contract closes to it. A person
  makes such a change, in its own change request. [boundary.no_write]
- A run never reads a file that the contract closes to it. [boundary.no_read]
- On GitHub, the workflows `tests` and `verdict` run on each change request, `review-intents` on a change
  of `intents/` or `plans/`, and `review-code` on a change of another file. A red check "verdict" blocks
  the merge; its reasons are in the check and in the job log. [checks.quality]

### Plan before the code

The plan of a milestone is the milestone of the tracker. The title of each issue is its "done" line: one
sentence that says what a user can do when the work item is finished. The leader approves and starts a
milestone with one start of the workflow `milestone`, which starts its work items one at a time.
[tools.issue_tracker]
A work item has an intent in `intents/<part>.md`: the goal, what is in scope, what is out of scope, and
the acceptance checks. `intents/_template.md` is the form. A person approves the intent through a change
request before the work starts. The skill `tracker` writes the issue and the intent; the issue names the
intent with one line, `Intent: intents/<part>.md`. [tiers.high.paths]
Before the code, the plan `plans/<part>.md`: the steps, the files to change, the tests to add, in the
words of the author. `plans/_template.md` is the form. The agent stops and asks the person who holds the
work item to accept it; the code starts after the acceptance. In a tier whose approver is `agent`, the
review of the plan by the intent reviewer is its acceptance. In a run of an agent with no person present,
the plan comes with the code, and its acceptance follows: the review in such a tier, or the merge of a
person. The verdict checks that the plan exists; a change request that changes only intents needs no
plan. A move of Charter, a change of the workflows of Charter and of the version line of the contract
only, needs no intent and no plan; its issue is in no milestone. A plan of an earlier work item stays at
its old place, `intents/<part>.plan.md`, and the verdict reads both places. [build.plan_before_code]
For an issue that names no intent, the planner of a run writes the intent, and the developer builds it in
the same change request; the merge by the approver of the tier approves both. [build.plan_before_code]

### Before a push

Two commands must pass: `charter-gate quality --contract charter.toml` runs the quality checks that the
contract lists, and `charter-check all charter.toml` runs the contract checks. [checks.quality]
[instructions.file] [documents.text_checked]

When a file under a declared code path changes, `docs/product.md` changes too, or the change request
has one line in this exact form: `No document change: <reason>`. [documents.code_paths]
A false failure of a gate: `False failure: <gate>: <reason>`. A finding of the intent reviewer that the
author drops: `Dropped finding: <reason>`. One that the leader marks as wrong: `False finding: <reason>`. [checks.quality]
A choice of the architecture and its reason go into `docs/architecture.md`, with the part that it
concerns. No separate file holds one decision; a choice that must always hold becomes a check.
[documents.absent]
The repo has no product test, a command that starts the product and tests it from the outside. The
contract holds the reason. [checks.no_product_reason]

### Text of commits, change requests, and issues

- No private material: no file paths of a computer, no mail addresses, no tokens. [text.private_material_patterns]
- No session links, and no names of other projects of this organization. [text.session_link_patterns]
  [text.project_name_patterns]

### Review and limits

In a review, look also for broken contracts between parts of the system, and for documents that the
change made stale. [documents.necessary]
Stop and ask a person after the limits of the contract: failed runs of the acceptance checks, review
rounds, or refusals in sequence. [limits.acceptance_loop] [limits.review_loop] [limits.refusals]
The intent reviewer answers a closed list of questions for each intent; a question that does not hold is a
finding, with the severity of the list, and each other thing is a note. A finding at the threshold or
above keeps the author-reviewer loop open; below it, or at the limit, the loop ends and a person decides.
The author side is the skill `review-loop`.
After the loop, each small point, a finding below the threshold or a note, is corrected, dropped with a
reason, or moved to the issue of the small points of the milestone, one time; in a planned run, a point
that only a change of its intent corrects is left on the intent, `Left on the intent:`.
One question checks the intent against the "done" line of its work item. An intent with no open finding at
the end of the loop needs no read by the leader. [review.threshold] [limits.review_loop]
The reviewer of the code, the workflow `review-code`, reviews each change of a file outside `intents/` and
`plans/` with the skill `change-review`, under the same loop; while the contract leaves the flag false,
its findings block nothing. [review.code_blocks]
On the change request of a run, the factory starts the agent that answers the findings of the reviewers,
inside the limit of the rounds. While that loop is open, a session answers no finding on a branch
`run/<number>` and pushes nothing there. [run.answer_start]

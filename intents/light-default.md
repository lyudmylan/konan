# Intent: the default investigation is light

Work item: #156. Approval: a person merges the change request that adds this file.

## Goal

By default an investigation runs with one agent and the judge. The parallel lenses start only when the judge
does not confirm the result. One command checks the journal after it is written.

## In scope

- Why: the method comparison of 2026-12-01 (`eval/BENCHMARK.md`, "Method comparison") measured the
  investigation as it is against Claude Code without the method, on `claude-fable-5-2`, ten scenarios, one
  repetition. "Verdict and cause right" was 10 of 10 against 9 of 10. The median was 1,458,288 tokens
  against 702,334, and 370 s against 209 s. The session records of the ten konan runs give the split: the
  main session 75%, the lenses of the triage 23%, the judge 2%. The main session alone used 354,000 tokens
  more than a whole run without the method: 193,000 in the steps after the write of the journal, 54,000
  before the first probe, 92,000 in a longer conversation during the evidence work, 16,000 in the write.
  The product document says what to do with a part of the method that the model does without help: delete
  the ceremony.
- Decision: the triage is one sweep by the orchestrator. The main session looks at the three domains
  itself, with the three lens files as its list of what to look for. `skills/investigate/SKILL.md` says it
  in these words: "The orchestrator makes the triage sweep itself."
- Decision: the judge runs in every investigation, also for the conclusion "no active incident". For that
  conclusion the judge gets the claim and the checks that were made, as cited evidence. The skill says it
  in these words: "The judge runs in every investigation, also for a conclusion of no incident."
- Decision: the parallel lenses are the second round. When the judge gives the hypothesis of the
  conclusion a state other than `validated`, or does not accept the claim "no active incident", the lenses
  start as the skill describes them today: in one message, each blind to the others and to the story of
  the main session. Then the judge runs again. The budget stays at two rounds. The skill says it in these
  words: "The parallel lenses run only in a second round, after a judge verdict that does not validate the
  conclusion."
- The deep-dive agents stay as the skill describes them: an agent for a gap in the evidence, inside the
  budget. In the ten runs of the comparison none started.
- Decision: one command checks a journal: `scripts/check-journal.py <journal>`. It checks the schema and
  the referential rules of the report contract. It prints each violation in one pass, with the expected
  value where the contract gives one, and it ends with a status other than 0 when a violation exists. It
  refuses a path that resolves outside the folder `journals/` of the repo, so the pre-approved form reads
  no other file. The scorer and the command use the same code for these checks. The command runs with `uv` and the two
  packages of the scorer; `uv` is a prerequisite that the setup skill checks already.
- Decision: the command is in the pre-approved surface of a session. `.claude/settings.json` allows the
  form `scripts/check-journal.py journals/` with the name of the file. The rules file names a wider allow
  list as a decision of the grade of the specification, so this entry is named here: the command reads one
  file of the folder `journals/` and writes no file of the repo. `uv` can fetch the two packages on the
  first use, and it writes its own cache. The entry ends with `journals/*`, with no colon before the star:
  the harness reads `:*` as the start of a new word, and such an entry does not match the name of a file
  that follows `journals/` directly. A test session showed it.
- Decision of the leader, 2026-12-06: the eval runner gives the allow entries of the working copy to each
  session on the command line (`claude --allowedTools`). The working copy of a round is a new folder that
  no person trusted. The harness of version 2.1.337 ignores the allow entries of the settings file of
  such a folder, and it refuses each command of the list with a request for approval. The first smoke
  attempt ended there, with no journal. An entry of the command line applies. The entries are the ones of
  the settings file of the working copy, in their order, so the pre-approved surface of a session is the
  same as in each round before. The deny entries and the boundary hook stay as they are: the hook runs in
  such a folder too. The change is in `eval/run.py`, for each run, with a side or without.
- Decision: after the write of the journal the session runs the command, and it writes no check script of
  its own. The skill says it in these words: "Run `scripts/check-journal.py` on the journal, and write no
  check script of your own." The field `concluded` is the time stamp that the session takes before the
  write, and the session takes no second stamp after the write.
- Decision: the setup of an investigation is two steps, with the files that an investigation needs and
  no other: the skill, the surface contract, the report contract, and the three lens files. The read of
  the surface contract and of the lens files is the second step, because the path of the contract comes
  from the answer of the first step. An investigation does not read `AGENTS.md`, `docs/triggers.md` or the schema
  file. `CLAUDE.md` says that `AGENTS.md` is for work on this
  repo and that an investigation does not read it. `skills/konan/SKILL.md` gives the whole shape of the
  complaint object, and it says that a manual trigger does not read `docs/triggers.md`.
- The documents that describe the loop say the same as the skill: `docs/product.md` ("The loop"),
  `docs/architecture.md` (the picture of the loop), `README.md` ("Skills carry the methodology"),
  `skills/README.md`, the description line of the skill, and the description of the plugin
  (`.claude-plugin/plugin.json`). The setup skill (`skills/setup/SKILL.md`) says that the check command
  needs `uv`.
- Decision: the README and the protocol document say that each benchmark number of before this change is a
  number of the procedure with the parallel lenses in the first round. `eval/BENCHMARK.md` gets one
  paragraph with the date of the change. `README.md` gets one sentence in the section of the benchmark
  table, in these words: "Each number of this section was measured with the parallel lenses in the first
  round."
- `eval/runs/smoke-156-konan-b/`: two investigations on `claude-haiku-5-5` with the option `--side konan`,
  the healthy baseline and the latency scenario. Committed as they ran, except the redaction of a
  home-directory prefix by the rule of `eval/BENCHMARK.md`. They show that the new flow runs from the
  prompt to a journal that the scorer reads. They say nothing on the quality or the cost of the change.
  Their session records gave two corrections of the skill text, in a commit after the runs. The call
  that lists the lens files names no single tool, because the harness of these sessions has no Glob
  tool. And a round has one judge: one session started a second judge before the lenses.
- `eval/runs/smoke-156-konan/`: the first attempt, at the commit before the change of the runner. Its two
  sessions ended with no journal after the first refused command. The folder stays as it ran, with a note
  that says so. A plan is registered with its commit, so the valid runs have a run id of their own.

## Out of scope

- The measure of the change. It is the next work item, and it starts on the word of the leader: one round
  of ten runs on `claude-fable-5-2` at effort `high`, the konan side, the ten fixtures, one repetition, the
  conditions of `method-1-konan`. The rule of the decision is fixed here, before the round: with 9 or 10 of
  10 on "verdict and cause right" the light default stays. With less, the parallel lenses return to the
  first round, and the other parts of this change stay, because they remove no check of the method.
  One fault is read apart from that rule, because the return of the lenses does not correct it: a
  healthy system that the journal calls `inconclusive`, because the judge did not validate the claim of
  no incident. One smoke run on `claude-haiku-5-5` showed it. When the round shows it on
  `claude-fable-5-2`, the change is in the judge step of that conclusion, and the leader decides it.
- A switch that lets the caller ask for the parallel lenses in the first round.
- The model of each role (#65).
- The report contract and the schema: no field changes. The plain side of the comparison reads the report
  contract byte for byte, so the contract does not name the new command.
- The lens files, the prompt of the judge, the on-call skill and the adapter skill.
- The boundary hook. The command needs no change of the hook. When a smoke run shows that the hook or the
  harness refuses the command, the work stops and the leader decides. The first smoke attempt showed a
  refusal by the harness, and the leader decided the change of the runner that the scope names.
- The entry `Bash(git add journals/:*)` of the settings, which has the form with the colon. The hook
  allows that command by its own rule, so no session met a refusal.
- The fixtures, the matchers and the scorer semantics. The scorer keeps each result that it gives today.

## Acceptance checks

Each check proves one sentence of the goal or of the scope.

## Automatic checks

1. The command accepts a valid journal with the status 0. For a journal with more than one violation it
   prints each one in one pass and ends with another status: a field outside the schema, a reference that
   names no evidence entry, a root cause on a hypothesis that is not validated, and a wall clock that is
   not `concluded` minus `started`, with the expected number. It refuses a path outside `journals/`.
   test: `eval/tests.py`, `test_check_journal_reports_each_violation`
2. The scorer and the command use the same code: for each journal of `eval/runs/method-1-konan` and of
   `eval/runs/method-1-plain-b`, the violations of the command are the format violations of the scorer.
   test: `eval/tests.py`, `test_check_journal_agrees_with_the_scorer`
3. The settings allow the command, and no other new entry.
   command: `grep -qF '"Bash(scripts/check-journal.py journals/*)"' .claude/settings.json && [ "$(git diff origin/main -- .claude/settings.json | grep -c '^+ ')" -le 1 ]`
4. The skill states the three rules of the loop and the rule of the check in the words of this intent.
   command: `s=$(tr '\n' ' ' < skills/investigate/SKILL.md | tr -s ' '); echo "$s" | grep -qF 'The orchestrator makes the triage sweep itself.' && echo "$s" | grep -qF 'The judge runs in every investigation, also for a conclusion of no incident.' && echo "$s" | grep -qF 'The parallel lenses run only in a second round, after a judge verdict that does not validate the conclusion.' && echo "$s" | grep -qF 'and write no check script of your own.'`
5. The setup names the files of an investigation and no other: the rules file of Claude Code says that an
   investigation does not read `AGENTS.md`, and the manual trigger says that it does not read
   `docs/triggers.md`.
   command: `tr '\n' ' ' < CLAUDE.md | tr -s ' ' | grep -qF 'An investigation does not read it.' && tr '\n' ' ' < skills/konan/SKILL.md | tr -s ' ' | grep -qF 'does not read `docs/triggers.md`'`
6. The documents of the loop name the second round, and the README names what the benchmark numbers
   measured.
   command: `for f in docs/product.md docs/architecture.md README.md skills/README.md; do grep -qi 'second round' "$f" || exit 1; done; tr '\n' ' ' < README.md | tr -s ' ' | grep -qF 'Each number of this section was measured with the parallel lenses in the first round.' && grep -q 'parallel lenses in the first round' eval/BENCHMARK.md`
7. The change touches no file of the hook, no lens file, and neither the report contract nor the schema.
   command: `git diff --quiet origin/main -- hooks skills/investigate/lenses skills/investigate/report-contract.md skills/investigate/journal.schema.json`
8. No file of the two smoke directories carries a home-directory path of macOS, Linux or Windows.
   command: `[ -d eval/runs/smoke-156-konan ] && [ -d eval/runs/smoke-156-konan-b ] && ! grep -rIqE '/Users/|/home/[a-z]|/root/|[A-Za-z]:\\Users' eval/runs/smoke-156-konan eval/runs/smoke-156-konan-b`
9. The quality checks and the contract checks pass.
   command: `charter-gate quality --contract charter.toml && charter-check all charter.toml`
10. The command of a session carries each allow entry of the settings of the working copy, in their
    order, before the prompt, and the runner reads them from the working copy of the round.
    test: `eval/tests.py`, `test_runner_passes_the_allow_entries`

This work item changes the behaviour of the product. The contract names no product test, because each start
of the product is a model call against a running lab. The two smoke investigations of check 11 show the
change.

## Manual checks

11. The two smoke investigations of `eval/runs/smoke-156-konan-b` end with a journal that the scorer
    reads, and their session records show the new flow: the command of the check ran, the session wrote
    no check script of its own, the judge ran, and the parallel lenses started only after a judge verdict
    that did not validate the conclusion.
    who: the author of the change request runs the two investigations, counts these events in the session
    records with a command, and writes the counts into the change request, with the count of the steps
    after the write of the journal. Not automatic: each run is a model call against a running lab, and the
    session records are on the computer of the operator, outside the repository.
12. The skill tells one procedure with no contradiction between its sections: a reader who knows only the
    skill gives the same order of steps for three cases (a clear cause, no incident, a judge verdict that
    does not validate), and that order is the one of this intent. drafted by the agent, reviewed by an
    agent that is not the author, confirmed by the leader with the merge. Each reading that stays open is
    in the change request under `## Disagreements`. Not automatic: whether a text tells one procedure is a
    reading.

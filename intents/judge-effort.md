# Intent: the judge runs at the effort medium

Work item: #167. Approval: a person merges the change request that adds this file.

## Goal

The judge of an investigation runs at the effort `medium`. An investigation ends sooner, and a round of ten
investigations shows no worse result.

## In scope

- Why: the time profile of the round `light-1-konan` (#94, the comment of 2026-12-08) gives a mean run of
  314 s for the default investigation and of 205 s for Claude Code without the method. The judge step
  takes 143 s, which is more than the whole difference of 109 s. The main session waits 64 s for the
  judge. A judge makes one model call and no tool call, and about 50 s of the wait is its thinking before
  the answer.
- Why this level: the measure of 2026-12-08 (#94, the second comment of that day) gave the 11 judge
  requests of that round again to a judge on `claude-fable-5-2` at the efforts `low`, `medium` and `high`.
  The mean time was 31 s, 35 s and 59 s; the record of the round has 64 s. The verdict on the conclusion,
  validated or not validated, was the same in the record and in all 33 repeats. The 11 requests hold 43
  hypotheses, and the record validates 12 of them. No judge of the repeats, at no level, validated one of
  the 31 others. Of the 43 verdict words, the judge at `medium` gave 42 as the record, the judge at `low`
  41, and the repeat at `high` 41. The 11 requests do not separate `low` from `medium`.
- Decision: the level is `medium`. It is the smaller step from `high`, and it costs 4 s against `low`. The
  measure gives no reason for one of the two levels over the other; this is a choice of caution.
- Decision: the skill sets the effort in the call that starts the judge. Since version 2.1.292 of Claude
  Code the call of an agent has the parameter `effort`, and it applies to that one agent (the page
  "sub-agents" of the documentation of Claude Code). `skills/investigate/SKILL.md` says it in step 4, in
  these words: "Start each judge with the `effort` parameter of the agent call set to `medium`." The next
  sentence of the skill gives the reason, in these words: "The judge reads a closed list and uses no tool,
  and a measure of 11 judge requests gave the same deciding verdict at this level in about half the
  time."
- The rule holds for each judge of an investigation, also for the judge of a second round: the skill
  sends that judge to step 4.
- The skill names an effort for no other agent. The lenses and the deep-dive agents use tools and look for
  evidence, and no measure exists for them: they keep the effort of the session.
- The documents say the same as the skill. `docs/architecture.md` ("The investigation loop") gets the
  choice and its reason in two or three sentences, with the sentence "The judge runs at the effort
  `medium`." It names the known cost too: in the measure, the judges at `medium` left out the item "what
  would settle it" for 6 side hypotheses that they did not validate, and the judges at `high` for none.
  None of the 6 was for a conclusion. `docs/product.md` ("The loop", the judge) gets the sentence "The
  judge runs at the effort `medium`." `eval/BENCHMARK.md` gets one paragraph with the date of the commit
  of the change, with the words "the judge at the effort of the session": each number of before the
  change was measured so.
- One round measures the change before the merge. The rule of the decision is fixed here, before the
  round. The round: ten investigations on `claude-fable-5-2` at effort `high`, the konan side, the ten
  fixtures, one repetition, from the head commit of the change request of this work item. These are the
  conditions of `light-1-konan`, with two differences that the file `plan.json` of the round records: the runner
  starts each session in the manual permission mode since 2026-12-07, and the version of the harness is
  the one of the day of the round. The scorer counts the passed scenarios and the false attributions.
  `light-1-konan` had 9 of 10 and no false attribution; its one failed scenario is
  `t2-quiet-d1-suggestive-complaint` (#91).
  - What the round can show: that the setting applies, that the wait for the judge is shorter, and that
    no other step breaks. It shows little on the quality of the judge. In `light-1-konan` the judge
    validated the conclusion at its first verdict in 9 of 10 runs, and a judge that validates too much
    changes the score only when the main session brings a wrong conclusion. The evidence on the verdicts
    is the measure of the 11 requests.
  - The change request is ready for the merge when five things hold. 9 or 10 scenarios passed. No false
    attribution. Each judge call of the ten session records carries the effort `medium`: the input of the
    agent call has the field `effort` with that value, and a judge call with no such field counts
    against. The mean wait for the first judge is below 50 s; the record has 64 s, and the measure
    expects about 35 s. No failed scenario has the cause "the judge validated a wrong conclusion" in the
    reading of check 8.
  - When one of the five does not hold, the change request is not merged, and the leader decides: a change
    of the level, or the close of the change request.
  - The wait for the judge is also the proof that the harness applied the effort: the field of the call
    says what the session asked for, and the shorter wait says that the judge got it.
  - The rule reads ten scored runs. A run that ends with no journal because of a fault of the runner or
    of the quota is no failed scenario: it runs again.
  - The time of a whole run is reported and decides nothing: the runs of `light-1-konan` took 210 s to
    574 s, so ten runs do not show a difference of 24 s to 29 s.

## Out of scope

- The text of the request to the judge, the three verdicts and the rules of step 5. The judge gets the
  same list and the same question.
- Another model for the judge (#65).
- The other lever of the judge step: the main session writes the evidence one time (#94).
- The effort of the main session. The caller sets it, and the eval runner sets it with `--effort`.
- A harness older than version 2.1.292. It has no such parameter. What such a harness does with the
  sentence of the skill is not tested here.
- A rule for the item "what would settle it" of a side hypothesis. The architecture document names the
  cost that the measure showed. A rule is a later work item, when a round shows that a second round lacks
  such an item.
- A test of the judge with wrong conclusions that look right. The ten fixtures hold few of them. The
  measure of the 11 requests holds two, the two requests of `t2-quiet-d1-suggestive-complaint`: there the
  judge did not validate the conclusion at any level.
- The folder of the round, `eval/runs/**`. A run of an agent does not write it. The author adds it in a
  later change request, with the results in `eval/BENCHMARK.md`.
- The report contract, the schema, the lens files, the boundary hook, the settings and the manifest of the
  plugin.
- The fixtures, the matchers, the scorer and the runner.

## Acceptance checks

Each check proves one sentence of the goal or of the scope.

## Automatic checks

1. Step 4 of the skill states the rule and its reason in the words of this intent.
   command: `s=$(sed -n '/^## 4\./,/^## 5\./p' skills/investigate/SKILL.md | tr '\n' ' ' | tr -s ' '); echo "$s" | grep -qF 'Start each judge with the `effort` parameter of the agent call set to `medium`.' && echo "$s" | grep -qF 'The judge reads a closed list and uses no tool, and a measure of 11 judge requests gave the same deciding verdict at this level in about half the time.'`
2. The skill names an effort one time, for the judge: the word stands one time in the whole skill.
   command: `[ "$(tr '\n' ' ' < skills/investigate/SKILL.md | grep -o -i 'effort' | grep -c .)" = 1 ]`
3. The question to the judge, its request for the item "what would settle it", and the rule of the list
   stand as before.
   command: `s=$(sed -n '/^## 4\./,/^## 5\./p' skills/investigate/SKILL.md | tr '\n' ' ' | tr -s ' '); echo "$s" | grep -qF 'does the cited evidence actually support it? Verdict > validated / invalidated / inconclusive.' && echo "$s" | grep -qF 'For every non-validated verdict, state what > single piece of evidence would settle it.' && echo "$s" | grep -qF 'whose prompt contains only the hypothesis list with the verbatim cited evidence'`
4. The two documents of the loop carry the sentence, the architecture document names the known cost, and
   the benchmark protocol names what the earlier numbers measured.
   command: `for f in docs/architecture.md docs/product.md; do tr '\n' ' ' < "$f" | tr -s ' ' | grep -qF 'The judge runs at the effort `medium`.' || exit 1; done; tr '\n' ' ' < docs/architecture.md | tr -s ' ' | grep -qF 'what would settle it' && tr '\n' ' ' < eval/BENCHMARK.md | tr -s ' ' | grep -qF 'the judge at the effort of the session'`
5. The change touches no file of the hook, of the settings or of the plugin manifest, no lens file,
   neither the report contract nor the schema, and no file of the eval code or of the scripts.
   command: `git diff --quiet origin/main...HEAD -- hooks .claude .claude-plugin skills/investigate/lenses skills/investigate/report-contract.md skills/investigate/journal.schema.json 'eval/*.py' eval/scenarios scripts`
6. The quality checks and the contract checks pass.
   command: `charter-gate quality --contract charter.toml && charter-check all charter.toml`

This work item changes the behaviour of the product. The contract names no product test, because each start
of the product is a model call against a running lab. The round of check 7 shows the change.

## Manual checks

7. The round of the scope ran from the head commit of the change request. The change request carries the
   numbers of the rule: the count of passed scenarios, the count of false attributions, the count of judge
   calls with the effort `medium` among all judge calls of the ten session records, and the mean wait for
   the first judge. It carries the mean time of a run too.
   who: the author of this intent runs the round on the word of the leader, counts with the scorer and
   with a command on the session records, and writes the numbers into the change request. Not automatic:
   each run is a model call against a running lab on the subscription of the operator, and the session
   records are on the computer of the operator, outside the repository.
8. For each failed scenario of the round: the step that caused the failure. The reading says whether the
   judge validated a wrong conclusion, or whether the failure has the cause that `light-1-konan` showed for
   `t2-quiet-d1-suggestive-complaint`. drafted by the agent, reviewed by an agent that is not the author,
   confirmed by the leader with the merge. Each reading that stays open is in the change request under
   `## Disagreements`. Not automatic: the cause of a failed investigation is a reading of its session
   record.

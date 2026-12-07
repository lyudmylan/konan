# Intent: the first round of the light default investigation

Work item: #159. Approval: a person merges the change request that adds this file.

## Goal

One round of ten runs says whether the light default investigation stays the default.

## In scope

- The round `light-1-konan`: ten investigations on `claude-fable-5-2` at effort `high`, the konan side,
  the ten fixtures, one repetition, at the merge commit of #157. These are the conditions of
  `method-1-konan`, except what the results section names. The leader gave the word for the round on
  2026-12-07.
- `eval/runs/light-1-konan/`: the ten journals and sidecars, the plan, the results and the scorecard of
  the runner, committed as they ran, except the redaction of the home-directory prefix by the rule of
  `eval/BENCHMARK.md`. The readings of the usage panel are in `usage-readings.md` of that folder.
- `eval/LIGHT-DEFAULT-results.md`: the table that `eval/compare.py` renders from the round and from the
  valid plain side of the method comparison (`eval/runs/method-1-plain-b/`).
- `eval/BENCHMARK.md`, a new section "The light default investigation: results of the first round": the
  three rows (the light default, the konan side of before, the plain side), the decision by the rule,
  the count in the session records, the false-fail table, the limits. The list of the rounds of the
  record names the round.
- The rule was fixed before the round, in `intents/light-default.md`: with 9 or 10 of 10 on "verdict and
  cause right" the light default stays. One fault is read apart: a system with no active incident that
  the journal calls `inconclusive`, because the judge did not validate the claim of no incident.
- Decision by the rule: the count is 9 of 10, so the light default stays. The skill does not change in
  this work item.
- The fault that is read apart showed in one run, the suggestive complaint. The results section says
  so. The change of the judge step for that conclusion is a decision of the leader and a work item of
  its own.
- `README.md` and `docs/product.md`: the one sentence of each that said that no round had measured the
  new procedure now names the round. The README states no number of it.

## Out of scope

- A change of the skill, of the judge prompt, of a fixture or of a matcher.
- A second repetition, another model, a new run of the plain side.
- What the README says about the result of the method comparison and of this round. The leader decides
  it.
- The time of an investigation. The round shows that the light default is still slower than the plain
  side; which step holds the time is the question of #94.

## Acceptance checks

Each check proves one sentence of the goal or of the scope.

## Automatic checks

1. The folder of the round holds its plan, ten journals and ten sidecars, and the plan names the konan
   side, the effort `high` and one repetition.
   command: `d=eval/runs/light-1-konan; [ "$(ls $d/claude-fable-5-2/*.meta.json | wc -l)" -eq 10 ] && [ "$(ls $d/claude-fable-5-2/*-r1.md | wc -l)" -eq 10 ] && grep -q '"side": "konan"' $d/plan.json && grep -q '"effort": "high"' $d/plan.json && grep -q '"repeat": 1' $d/plan.json`
2. The table file is what the comparison command renders from the two folders today.
   command: `uv run eval/compare.py --konan eval/runs/light-1-konan --plain eval/runs/method-1-plain-b -o /tmp/light-default-results.md && diff -q /tmp/light-default-results.md eval/LIGHT-DEFAULT-results.md`
3. The count of the rule is in the table file and in the protocol: 9 of 10 on "verdict and cause right",
   with the median of the tokens.
   command: `grep -qE '^\| konan \| 10 \| 0 \| 9 of 10 \| .* \| 639213 \|' eval/LIGHT-DEFAULT-results.md && grep -qF '| konan, the light default (`light-1-konan`) | 10 | 9 of 10 | 0 | 9 of 10 | 639213 | 302 | 2.48 | 13 |' eval/BENCHMARK.md`
4. No file of the folder carries a home-directory path of macOS, Linux or Windows.
   command: `! grep -rIqE '/Users/|/home/[a-z]|/root/|[A-Za-z]:\\Users' eval/runs/light-1-konan`
5. The change touches no skill, no fixture, no hook and no file of the scorer or the runner.
   command: `git diff --quiet origin/main -- skills hooks eval/scenarios eval/score.py eval/run.py eval/compare.py scripts .claude`
6. The quality checks and the contract checks pass.
   command: `charter-gate quality --contract charter.toml && charter-check all charter.toml`
7. The README, the product document and the list of the rounds of the record name the round, and the
   results section states the decision by the rule.
   command: `grep -qF 'ten runs on `claude-fable-5-2` measured that procedure' README.md && grep -qF 'round of ten runs measured it on 2026-12-07' docs/product.md && grep -qF -- '- `light-1-konan`: 10 runs on `claude-fable-5-2`' eval/BENCHMARK.md && grep -qF 'The count is 9 of 10, so the light default stays.' eval/BENCHMARK.md`

This work item changes no behaviour of the product. It records a measure.

## Manual checks

8. The count in the session records of the results section is the count of the records: the tokens of
   the main session, of the lenses and of the judge, the calls of each phase, the runs of the check
   command, the starts of the judge and of the lenses. who: the author of the change request counts
   them with a command and writes them into the protocol. Not automatic: the session records are on the
   computer of the operator, outside the repository.
9. The row of the false-fail table for the one run that the scorer fails: what failed, whether the
   agent was wrong, and the fix. drafted by the agent, reviewed by an agent that is not the author,
   confirmed by the leader with the merge. Each reading that stays open is in the change request under
   `## Disagreements`. Not automatic: whether a verdict is wrong for its facts is a reading.

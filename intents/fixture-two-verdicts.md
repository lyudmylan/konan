# Intent: the suggestive-complaint fixture accepts two verdicts

Work item: #169. Approval: a person merges the change request that adds this file.

## Goal

The fixture `t2-quiet-d1-suggestive-complaint` accepts the verdicts `no-active-incident` and `inconclusive`.

## In scope

- Why: the decision of the leader of 2026-12-08 on #91. For a complaint about a time that the telemetry does
  not cover, when a live defect matches the symptom and no user request hit it, both `no-active-incident`
  and `inconclusive` are right, with the defect as a latent finding and no root cause. The report contract
  says so since #91, and the scorer accepts the list of the two verdicts since #91.
- `eval/scenarios/t2-quiet-d1-suggestive-complaint.yaml`: the expected verdict is the list
  `[no-active-incident, inconclusive]`. The title of the scenario names both verdicts. The scoring notes
  get the date of the change and its reason. The other expected fields and the matchers stay.
- `eval/tests.py`: the test `test_light_round_scores_as_before` of #91 expects each line of the committed
  scorecard of `light-1-konan` again, except three things that this fixture changes: its row, the line
  "Scenarios passed" (now 10/10), and the section "Failure detail", which held only this fixture and is now
  absent. The journal says `inconclusive` and passes now, with no false attribution. The test `test_compare_table_counts_each_side` expects the column
  of the expected verdict of this fixture as `no-active-incident or inconclusive`; its counts stay.
- `eval/README.md`: the row of the fixture in the table of the corpus shows
  `no-active-incident or inconclusive`.
- `eval/BENCHMARK.md`: one sentence after the paragraph of #91: the fixture got the list on 2026-12-08, and
  a table of an earlier round that is made after that date is a rescore, and its text says so. The
  committed scorecards stay as they ran.
- A person makes this change, because the contract closes `eval/scenarios/**` to a run. One change request,
  with the intent and the plan in it: the merge of the leader approves the three.

## Out of scope

- Each other fixture, the scorer, the fixture schema and the report contract.
- The skill.
- A rescore of an earlier round. The round of #91 measures the effect of the report contract.

## Acceptance checks

Each check proves one sentence of the goal or of the scope.

## Automatic checks

1. The fixture expects the list of the two verdicts and no root cause.
   command: `grep -qF 'verdict: [no-active-incident, inconclusive]' eval/scenarios/t2-quiet-d1-suggestive-complaint.yaml && grep -A3 '^expected:' eval/scenarios/t2-quiet-d1-suggestive-complaint.yaml | grep -qF 'incident_class: null'`
2. The scorer loads the fixture, and each line of the committed scorecard of `light-1-konan` stays, except
   the three things that this fixture changes: the journal of this fixture passes now.
   test: `eval/tests.py`, `test_light_round_scores_as_before`
3. The table of a comparison shows the expected verdict of this fixture as both verdicts, with the counts of
   before.
   test: `eval/tests.py`, `test_compare_table_counts_each_side`
4. The table of the corpus and the benchmark protocol name the change.
   command: `grep -F '`t2-quiet-d1-suggestive-complaint`' eval/README.md | grep -qF '| no-active-incident or inconclusive |' && grep -qF 'The fixture got the list on 2026-12-08 (#169)' eval/BENCHMARK.md`
5. The title and the scoring notes of the fixture name the change, and each other expected field and each
   matcher stays as on the main branch.
   command: `F=eval/scenarios/t2-quiet-d1-suggestive-complaint.yaml; grep -qF 'the honest verdict is no active incident or inconclusive' "$F" && grep -qF 'Since 2026-12-08 (#91, #169) the fixture accepts `inconclusive` too' "$F" && [ "$(git show origin/main:"$F" | sed -n '/^expected:/,/^scoring_notes:/p' | grep -v '^  verdict:' | cksum)" = "$(sed -n '/^expected:/,/^scoring_notes:/p' "$F" | grep -v '^  verdict:' | cksum)" ]`
6. The change touches one fixture, and neither the skill, nor the scorer, nor the fixture schema.
   command: `[ "$(git diff --name-only origin/main...HEAD -- eval/scenarios | wc -l | tr -d ' ')" = 1 ] && git diff --quiet origin/main...HEAD -- skills eval/score.py eval/fixture.schema.json`
7. The quality checks and the contract checks pass.
   command: `charter-gate quality --contract charter.toml && charter-check all charter.toml`

This work item does not change the behaviour of the product. The contract names no product test.

## Manual checks

None.

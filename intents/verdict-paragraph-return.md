# Intent: the report contract returns to its text of before #91 on the verdict

Work item: #182. Approval: a person merges the change request that adds this file.

## Goal

The report contract defines no verdict for a complaint about a time that the telemetry does not cover, as
before #91, and the scorer and the fixture still accept both verdicts for that case.

## In scope

- Why: the round `verdict-notes-1-konan` measured the paragraph that #91 added to the field note on
  `verdict`. One condition of its rule did not hold by its words, and the rule gave the decision to the
  leader: a change of the paragraph, or the return to the earlier text (`eval/BENCHMARK.md`, "The rounds of
  2026-12-09"). The leader first decided for a change of the paragraph.
- Why the return: two drafts of new words were read by an adversarial agent against the ten fixtures and
  against cases outside the lab, before an intent for them reached the leader. The first draft let a fault
  with no signal in the telemetry become "no incident". The second draft closed that and opened two new ways:
  a fault on a whole route that a session reads as "it depends on its input", and a condition that a session
  cannot prove from its probes. No fixture breaks with either draft, because each fault of the lab has a
  signal, so no round can test such words. The paragraph has no measured benefit either: the scenario
  `t2-quiet-d1-suggestive-complaint` gave `inconclusive` and `no-active-incident` in the two rounds before
  the paragraph existed. The leader decided on 2026-12-13 for the return to the earlier text.
- Decision: `skills/investigate/report-contract.md` is the file of before #91. The field note on `verdict`
  starts with "is the incident-level conclusion. `no-active-incident` is a legitimate verdict and still
  requires evidence", and the paragraph of #91 is gone. No other line of the file changed since #91.
- What stays from #91: the expected verdict of a fixture is one verdict or the list of `no-active-incident`
  and `inconclusive`, the scorer accepts a member of the list, and the fixture
  `t2-quiet-d1-suggestive-complaint` holds the list (#169). The decision of the leader of 2026-12-08 holds:
  both verdicts are right for this case, with the defect as a latent finding and no root cause. It lives in
  the fixture and in the semantics of the scorer, which an investigation does not read.
- The sentences that said what the contract allows say what holds now:
  - `docs/product.md`: the sentence of #91 on this case is gone.
  - `eval/README.md`, the semantics of the verdict: both are right by the decision of the leader, and the
    report contract defines no verdict for that case.
  - `eval/BENCHMARK.md`: the paragraph on the list of the two verdicts says the same, one new paragraph says
    with which text each round ran, and the section of the rounds of 2026-12-09 names the second decision of
    the leader.
  - `eval/scenarios/t2-quiet-d1-suggestive-complaint.yaml`: its scoring notes say the same. The expected
    verdict, the tripwires and each other field of the fixture do not change.
- `eval/tests.py`: the test `test_report_contract_holds_the_paragraph` pinned the sentences of the paragraph.
  It becomes `test_report_contract_defines_no_verdict_for_a_gap`, which pins the return: the field note
  starts with the text of before #91 and holds none of the words of the paragraph. This is a change of a
  test by this intent.
- Decision: a person builds this work item, in one change request with the intent and the plan. It changes
  a fixture file, and `eval/scenarios/**` is closed to a run of an agent.
- Decision: no new round. After this change an investigation reads the files that the round
  `judge-effort-1-konan` read on 2026-12-09: the report contract of before #91, and the skill with the judge
  at the effort `medium`. That round had 10 of 10 with no false attribution.

## Out of scope

- The scorer, the schema of a fixture, the tables of a benchmark and of a comparison.
- The expected verdict of each fixture.
- The text of the skill, the request to the judge and the rules of steps 4 and 5.
- A new definition of the verdicts in the report contract (#37).
- The committed folders of the rounds. The round `verdict-notes-1-konan` stays as it ran, with the
  paragraph.

## Acceptance checks

Each check proves one sentence of the goal or of the scope.

## Automatic checks

1. The field note on `verdict` starts with the text of before #91 and holds no word of the paragraph.
   command: `s=$(sed -n '/^- \*\*`verdict`\*\*/,/^- \*\*`hypotheses`\*\*/p' skills/investigate/report-contract.md | tr '\n' ' ' | tr -s ' '); echo "$s" | grep -qF -- '- **`verdict`** is the incident-level conclusion. `no-active-incident` is a legitimate verdict and still requires evidence' && ! echo "$s" | grep -qF 'does not cover' && ! echo "$s" | grep -qF 'never this case'`
2. The test of the field note pins the return and passes.
   test: `eval/tests.py`, `test_report_contract_defines_no_verdict_for_a_gap`
3. The scorer still accepts both verdicts on the fixture: a journal of the round `light-1-konan` with
   `inconclusive` on `t2-quiet-d1-suggestive-complaint` passes the verdict with the fixtures of the branch.
   test: `eval/tests.py`, `test_light_round_scores_as_before`
4. The fixture still holds the list of the two verdicts, and its notes say that the contract defines no
   verdict for the case.
   command: `tr '\n' ' ' < eval/scenarios/t2-quiet-d1-suggestive-complaint.yaml | tr -s ' ' | grep -qF 'The report contract defines no verdict for that case (#182).' && uv run --offline --cache-dir .uv-cache eval/tests.py`
5. The documents say what holds now.
   command: `! grep -qF 'does not cover' docs/product.md && tr '\n' ' ' < eval/README.md | tr -s ' ' | grep -qF 'the report contract defines no verdict for that case' && tr '\n' ' ' < eval/BENCHMARK.md | tr -s ' ' | grep -qF 'the contract returned to the text of before #91' && tr '\n' ' ' < eval/BENCHMARK.md | tr -s ' ' | grep -qF 'the leader decided for the other outcome of the rule, the return to the earlier text'`
6. The change touches neither the skill text, nor the lens files, nor the journal schema, nor the scorer, nor
   the schema of a fixture, nor another fixture, nor the folder of a round, nor the hook.
   command: `git diff --quiet origin/main...HEAD -- skills/investigate/SKILL.md skills/investigate/lenses skills/investigate/journal.schema.json eval/score.py eval/fixture.schema.json eval/bench.py eval/compare.py eval/runs hooks scripts && [ "$(git diff --name-only origin/main...HEAD -- eval/scenarios | wc -l | tr -d ' ')" = 1 ]`
7. The quality checks and the contract checks pass.
   command: `charter-gate quality --contract charter.toml && charter-check all charter.toml`

This work item changes the behaviour of the product: the investigation reads the report contract. The
contract names no product test, because each start of the product is a model call against a running lab.
The round `judge-effort-1-konan` ran with the text that this change returns to.

## Manual checks

8. The file `skills/investigate/report-contract.md` of the branch is the file of the commit before #91
   (f2ad8ee), byte for byte. who: the author of the change request compares the two files with `git diff` before the
   merge and writes the result into the change request. Not automatic: the commit of before #91 is named by
   its id, and a check of the code host does not hold the whole history.

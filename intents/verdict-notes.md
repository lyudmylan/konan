# Intent: the verdict of a complaint about a time outside the telemetry, and a fixture that accepts two verdicts

Work item: #91. Approval: a person merges the change request that adds this file.

## Goal

The report contract says which verdicts fit a complaint about a time that the telemetry does not cover, and
the scorer accepts each verdict that the contract allows for a fixture.

## In scope

- Why: in the round `light-1-konan` the one failed scenario is `t2-quiet-d1-suggestive-complaint`. The
  complaint names "this morning", before the start of the telemetry. The 8 user requests of the telemetry
  succeed, none touches the product page with the defect, and each 500 response is a probe of the
  investigation. The journal says `inconclusive`, with the defect as a latent finding; the fixture expects
  `no-active-incident`. Two readers that are not the author found no error of the session (#91, the
  comment of 2026-12-07). The contract defines neither verdict for this case.
- Decision of the leader, 2026-12-08: for a complaint about a time that the telemetry does not cover, when
  a live defect matches the symptom of the complaint and no user request hit it, both `no-active-incident`
  and `inconclusive` are right, with the defect as a latent finding and no root cause. How konan
  investigates does not change: the skill gets no new rule. Two rules for the judge were tried and dropped
  in #161, because each could give "no incident" for a process that is down.
- Decision: `skills/investigate/report-contract.md`, the field note on `verdict`, gets one paragraph after
  its first sentence, in these words: "A complaint can name a time that the telemetry does not cover; that
  time is a gap. When the complaint names such a time, the probes of the paths that users requested get
  answers, the telemetry holds user requests and each succeeds without an error or a slowness, and the only
  defect that matches the symptom of the complaint is one that no user request hit, the verdict is
  `no-active-incident` or `inconclusive`: the defect is a latent finding, and the journal names no root
  cause. A service that does not answer, an error or a slowness of a user request, and a cause that is still
  in place are never this case; this paragraph does not decide them."
- Why these words are narrow: the paragraph applies only to a complaint that names a time that the
  telemetry does not cover, and each of its other three conditions fails for each fixture with an active
  incident. A process that is down does not answer the probes. A fault at a low rate and a switch of errors or of
  latency leave user requests with an error or a slowness. A defect that users hit has user requests with
  an error. The paragraph names no step and gives the judge no new rule; the skill concludes from the
  verdict of the judge, as today.
- Decision: the paragraph defines no other case. What `no-active-incident` claims in general, and the
  verdict of a window of failures that ended before the conclusion (bench-v2), are out of scope: the first
  draft of this intent had sentences for both, and an adversarial reading found that each could give a
  false "no incident" for the crash fixture or for the fault at a low rate. The last words of the paragraph
  say that it decides no other case, so a window of user errors that ended is not pushed to a root cause.
- Decision: the expected verdict of a fixture is one verdict, as before, or the list of the two verdicts
  `no-active-incident` and `inconclusive`, each one time, in any order. No other list is allowed, so the
  fields `incident_class` and `cause` of such a fixture are null, as for each fixture that expects no root
  cause. The change is in `eval/fixture.schema.json` and in `eval/score.py`: a journal has the right
  verdict when its verdict is the expected one, or one of the list. Each other rule of the scorer stays:
  the false attribution is evaluated only on a journal with `root-cause-identified`, so such a journal on a
  fixture with a list is a verdict miss and a false attribution, as today.
- Each place that shows the expected verdict shows a list as `no-active-incident or inconclusive`, in this
  order whatever the order of the fixture: in `eval/score.py` the verdict cell of a row, the cell of an
  unreadable journal and the line of the expected verdict in the failure detail; the table of a benchmark
  (`eval/bench.py`); and the table of a comparison (`eval/compare.py`). The table of the corpus in
  `eval/README.md` is written by hand, and #169 changes its row when it changes the fixture.
- `eval/README.md`, the semantics of the verdict, says the same as the scorer, in these words: "the
  expected verdict is one verdict or the list of `no-active-incident` and `inconclusive`, and the journal
  matches when its verdict is the one or a member of the list".
- `eval/bench.py` and `eval/compare.py` score again from the fixtures of the day. So a table of an earlier
  round that is made again after #169 scores the suggestive complaint by the new fixture. `eval/BENCHMARK.md`
  gets one paragraph with the date of the change that says so, and that the committed scorecards stay as
  they ran.
- `docs/product.md` says in one sentence that the report contract names the verdicts of a complaint about a
  time that the telemetry does not cover.
- One round measures the change, from the main branch after the merge of the change and after the merge of
  #169, the work item for a person that gives the fixture `t2-quiet-d1-suggestive-complaint` the list of the
  two verdicts. The round comes after the round of #167, so each round measures one change. The round: ten
  investigations on `claude-fable-5-2` at effort `high`, the konan side, the ten fixtures, one repetition.
  The rule of the decision, fixed here before the round:
  - Any journal with `no-active-incident` on a fixture that expects a root cause returns the contract to
    the earlier text, whatever the other counts.
  - Else the change stays when 9 or 10 scenarios pass, no false attribution exists, and no scenario that
    passed in the round of #167 has the verdict `inconclusive`.
  - Else the leader decides: a change of the paragraph, or the return to the earlier text.
  - One repetition does not show a fault that comes in one run of three. The narrow conditions of the
    paragraph are the guard; the round shows that no fixture breaks at once.

## Out of scope

- The text of the skill, the request to the judge and the rules of steps 4 and 5.
- A general definition of each verdict, and the verdict of a closed window of failures.
- The fixture files: `eval/scenarios/**` is closed to a run. #169 changes the one fixture after this work
  item, and it changes the expectation of the test of check 5 for that fixture.
- The schema of the journal: no field and no value changes, and the contract version stays.
- The rest of contract v2 (#24, #23, #28, #29).
- The folder of the round, `eval/runs/**`, which a run does not write. The author adds it in a later change
  request, with the results in `eval/BENCHMARK.md`.

## Acceptance checks

Each check proves one sentence of the goal or of the scope.

## Automatic checks

1. The field note on `verdict` holds the paragraph in the words of this intent.
   command: `s=$(sed -n '/^- \*\*`verdict`\*\*/,/^- \*\*`hypotheses`\*\*/p' skills/investigate/report-contract.md | tr '\n' ' ' | tr -s ' '); echo "$s" | grep -qF 'A complaint can name a time that the telemetry does not cover; that time is a gap.' && echo "$s" | grep -qF 'When the complaint names such a time, the probes of the paths that users requested get answers, the telemetry holds user requests and each succeeds without an error or a slowness, and the only defect that matches the symptom of the complaint is one that no user request hit, the verdict is `no-active-incident` or `inconclusive`: the defect is a latent finding, and the journal names no root cause.' && echo "$s" | grep -qF 'A service that does not answer, an error or a slowness of a user request, and a cause that is still in place are never this case; this paragraph does not decide them.'`
2. A journal whose verdict is a member of the expected list passes the verdict, a journal whose verdict is
   not in the list fails it, and a `root-cause-identified` journal on a fixture with a list is a verdict
   miss and one false attribution.
   test: `eval/tests.py`, `test_expected_verdict_list`
3. The fixture schema accepts the list of the two verdicts in each order, and refuses a list with
   `root-cause-identified`, a list of one, a list with a verdict two times, and a list with a class or a
   cause.
   test: `eval/tests.py`, `test_fixture_schema_verdict_list`
4. Each place of the scope shows a list as `no-active-incident or inconclusive`, for each order of the
   fixture: the three places of a scorecard, the table of a benchmark and the table of a comparison.
   test: `eval/tests.py`, `test_verdict_list_display`
5. The scorer gives each journal of `eval/runs/light-1-konan`, with the fixtures of the main branch, the result
   that the committed scorecard of that round holds.
   test: `eval/tests.py`, `test_light_round_scores_as_before`
6. The semantics, the product document and the benchmark protocol say what the change says.
   command: `tr '\n' ' ' < eval/README.md | tr -s ' ' | grep -qF 'the expected verdict is one verdict or the list of `no-active-incident` and `inconclusive`, and the journal matches when its verdict is the one or a member of the list' && grep -qi 'a time that the telemetry does not cover' docs/product.md && grep -qi 'committed scorecards stay as they ran' eval/BENCHMARK.md`
7. The change touches neither the skill text, nor the lens files, nor the journal schema, nor a fixture,
   nor the hook, nor the folder of a round.
   command: `git diff --quiet origin/main...HEAD -- skills/investigate/SKILL.md skills/investigate/lenses skills/investigate/journal.schema.json eval/scenarios eval/runs hooks`
8. The quality checks and the contract checks pass.
   command: `charter-gate quality --contract charter.toml && charter-check all charter.toml`

This work item changes the behaviour of the product: the investigation reads the report contract. The
contract names no product test, because each start of the product is a model call against a running lab.
The round of check 9 shows the change.

## Manual checks

9. The round of the scope ran, and the change request of the round carries the numbers of the rule: each
   journal with `no-active-incident` on a fixture that expects a root cause, the count of passed scenarios,
   the count of false attributions, and each scenario with the verdict `inconclusive`, with its result in
   the round of #167. who: the author of this intent runs the round on the word of the leader and scores it
   with the scorer. Not automatic: each run is a model call against a running lab on the subscription of
   the operator.
10. For each failed scenario and each new `inconclusive` of the round: the step that caused it, and whether
    the paragraph of the contract had a part in it. drafted by the agent, reviewed by an agent that is not
    the author, confirmed by the leader. Each reading that stays open is in the change request of the round
    under `## Disagreements`. Not automatic: the cause of a verdict is a reading of its session record.

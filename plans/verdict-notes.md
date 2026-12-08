# Plan: the verdict of a complaint about a time outside the telemetry, and a list of verdicts (#91)

Intent: `intents/verdict-notes.md`, checks 1-8. Check 8 runs on the code host (no organization source
here). The manual checks 9 and 10 (the round after #167 and #169, and its reading) are done by the author
of the intent in a later change request.

## Steps

1. `skills/investigate/report-contract.md`: the field note on `verdict` gets the paragraph of the intent,
   word for word, after its first sentence (check 1). No other line of the contract changes.
2. `eval/fixture.schema.json`: `expected.verdict` is one verdict or a list of exactly the two verdicts
   `no-active-incident` and `inconclusive` (two items, unique, from those two). The `if` on
   `root-cause-identified` stays, so a list falls under `else`: `incident_class` and `cause` are null.
3. `eval/score.py`: two helpers, `accepted_verdicts(expected)` (the list of the verdicts that match) and
   `show_verdict(v)` (a list as `no-active-incident or inconclusive`, in that order whatever the order of
   the fixture). `score_pair` matches when the verdict is a member. The three places of a scorecard (the
   verdict cell, the cell of an unreadable journal, the line of the expected verdict in the failure
   detail) use `show_verdict`. The rule of the false attribution does not change.
4. `eval/bench.py`: the column "Expected" of the table of each run uses `score.show_verdict`.
5. `eval/compare.py`: the column "Expected verdict" of the table per scenario uses `bench.score.show_verdict`.
6. `eval/tests.py`: four pins (below), added to the list of the runner.
7. `eval/README.md`: the rule "Verdict" of the semantics, in the words of the intent; the comment of the
   fixture format names the list.
8. `docs/product.md`: one sentence that the report contract names the verdicts of a complaint about a
   time that the telemetry does not cover.
9. `eval/BENCHMARK.md`: one paragraph with the date 2026-12-08: the expected verdict can be a list;
   `eval/bench.py` and `eval/compare.py` score again from the fixtures of the day, so a table made again
   after #169 scores the suggestive complaint by the new fixture; the committed scorecards stay as they ran.

## Files

- `skills/investigate/report-contract.md`, `eval/fixture.schema.json`, `eval/score.py`, `eval/bench.py`,
  `eval/compare.py`, `eval/tests.py`, `eval/README.md`, `docs/product.md`, `eval/BENCHMARK.md`, this plan.

## Tests

- `eval/tests.py`, `test_expected_verdict_list` (check 2): a member of the list passes the verdict, a
  verdict out of the list fails it, `root-cause-identified` on a fixture with a list is a verdict miss and
  one false attribution.
- `eval/tests.py`, `test_fixture_schema_verdict_list` (check 3): the list in each order is valid; a list
  with `root-cause-identified`, a list of one, a list with a verdict two times, and a list with a class or a
  cause are refused.
- `eval/tests.py`, `test_verdict_list_display` (check 4): the three places of a scorecard, the table of a
  benchmark and the table of a comparison show `no-active-incident or inconclusive` for each order.
- `eval/tests.py`, `test_light_round_scores_as_before` (check 5): each journal of
  `eval/runs/light-1-konan`, scored with the fixtures of the main branch (the test reads `eval/scenarios`
  of the checkout, and this change touches no fixture), renders the committed scorecard of the round (all
  lines but the line of generation time).
- `eval/tests.py`, `test_report_contract_holds_the_paragraph` (check 1 as a pin): the three sentences of the
  paragraph stand in the field note on `verdict`.

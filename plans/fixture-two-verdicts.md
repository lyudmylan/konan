# Plan: the suggestive-complaint fixture accepts two verdicts (#169)

Intent: `intents/fixture-two-verdicts.md`, checks 1 to 6 (automatic).
The intent, the plan, and the change are in one change request; the merge of the leader approves the three.

## Steps

1. `eval/scenarios/t2-quiet-d1-suggestive-complaint.yaml`: the expected verdict becomes the list; the title
   names both verdicts; the scoring notes get the date and the reason.
2. `eval/tests.py`: `test_light_round_scores_as_before` compares each row of the committed scorecard but
   the row of the fixture, and expects that journal to pass with `inconclusive` and no false attribution.
   `test_compare_table_counts_each_side` expects `no-active-incident or inconclusive` in the column of the
   expected verdict.
3. `eval/README.md`: the row of the fixture in the table of the corpus.
4. `eval/BENCHMARK.md`: one sentence after the paragraph of #91.
5. Run the commands of checks 1 to 6.

## Files

- `eval/scenarios/t2-quiet-d1-suggestive-complaint.yaml`
- `eval/tests.py`
- `eval/README.md`
- `eval/BENCHMARK.md`
- `intents/fixture-two-verdicts.md`
- `plans/fixture-two-verdicts.md`

## Tests

- `eval/tests.py`, `test_light_round_scores_as_before` (check 2) and `test_compare_table_counts_each_side`
  (check 3): changed expectations, no new test.

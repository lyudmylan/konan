# Plan: the report contract returns to its text of before #91 on the verdict (#182)

Intent: `intents/verdict-paragraph-return.md`, checks 1 to 7 (automatic). The author of the change request
does the manual check 8 before the merge.
The intent, the plan, and the change are in one change request; the merge of the leader approves the three.

## Steps

1. Take `skills/investigate/report-contract.md` from the commit before #91 (f2ad8ee). The paragraph of #91
   is the one change of the file since that commit.
2. `docs/product.md`: remove the sentence of #91 on this case.
3. `eval/README.md` and `eval/BENCHMARK.md`: the sentences that say "the report contract allows both" say
   that both are right by the decision of the leader of 2026-12-08, and that the contract defines no verdict
   for the case. `eval/BENCHMARK.md` gets one paragraph on the text of each round, and the section of the
   rounds of 2026-12-09 gets the second decision of the leader.
4. `eval/scenarios/t2-quiet-d1-suggestive-complaint.yaml`: the scoring notes say the same. No other field.
5. `eval/tests.py`: the test of the paragraph becomes `test_report_contract_defines_no_verdict_for_a_gap`.
6. Run the commands of checks 1 to 7.
7. Compare the report contract of the branch with the file of f2ad8ee (check 8), and write the result into
   the change request.

## Files

- `skills/investigate/report-contract.md`
- `docs/product.md`
- `eval/README.md`
- `eval/BENCHMARK.md`
- `eval/scenarios/t2-quiet-d1-suggestive-complaint.yaml`
- `eval/tests.py`
- `intents/verdict-paragraph-return.md`
- `plans/verdict-paragraph-return.md`

## Tests

`eval/tests.py`, `test_report_contract_defines_no_verdict_for_a_gap`: the field note on `verdict` starts with
the text of before #91 and holds none of the words of the paragraph. It takes the place of
`test_report_contract_holds_the_paragraph`.

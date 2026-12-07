# Plan: the first round of the light default investigation (#159)

Intent: `intents/light-1-round.md`, checks 1 to 6 (automatic). The author of the change request does the
manual check 7, and two agents that are not the author read the row of check 8.
The intent, the plan, and the change are in one change request; the merge of the leader approves the three.

## Steps

1. On the word of the leader, run the round from the main branch at the merge commit of #157:
   `uv run eval/run.py --run-id light-1-konan --model claude-fable-5-2 --effort high --side konan`.
2. Redact the home-directory prefix in the folder of the round by the rule of the protocol, and confirm
   that the comparison command gives the same counts after the redaction.
3. Render the table: `uv run eval/compare.py --konan eval/runs/light-1-konan --plain
   eval/runs/method-1-plain-b -o eval/LIGHT-DEFAULT-results.md`.
4. Count the tokens, the calls of each phase and the events of the new flow in the session records of the
   ten runs, with the commands that counted the two sides of the method comparison.
5. Write the results section of `eval/BENCHMARK.md` and the line of the round in the list of the rounds.
   State the decision by the rule.
6. Draft the row of the false-fail table. Give the run to two agents that are not the author: one reads
   the machine core without the draft, one reads the draft against the whole journal. Write each open
   reading under `## Disagreements`.
7. Correct the one sentence of `README.md` and of `docs/product.md` that said that no round had measured
   the procedure.
8. Record the readings of the usage panel that the leader states.

## Files

- `eval/runs/light-1-konan/` (new)
- `eval/LIGHT-DEFAULT-results.md` (new)
- `eval/BENCHMARK.md`
- `README.md`
- `docs/product.md`
- `intents/light-1-round.md`
- `plans/light-1-round.md`

## Tests

No new test: the change adds no code. Check 2 renders the table again and compares it with the file.

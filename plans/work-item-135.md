# Plan: small points of the review milestone (#135)

Intent: `intents/work-item-135.md`, checks 1 to 5 (check 6 runs on the host).

## Steps

1. `eval/score.py`: `failed_pair` keeps `journal_path`; the verdict cell reads `✗ unreadable journal, expected <v>`
   for a failed pair and `✗ <got>, expected <v>` for a wrong verdict; the detail reads
   `unreadable journal, no verdict: <reason>`; the false-attr cell of a failed pair is a dash. The heading of each
   failing row in the failure detail names its journal, `### <scenario> (journal: <path>)`; the function `shown_path`
   gives the path from the root of the repo, or the folder and the name of the file. `eval/bench.py` names an
   unreadable journal with the same function.
2. Pins 25 and 28 in `eval/tests.py` follow the new text; pin 25b tries the status of the benchmark table, pin 20
   the cell of a wrong-verdict row, and pin 29 a bad regex, a bad cause, and a journal that cannot be opened.
3. `eval/README.md`: the failed-pair paragraph follows the new cells.
4. `skills/investigate/report-contract.md`: remove the sentence "These checks parse and compare...".
5. Change request: one-line reason for each dropped point; note that the next eval round starts a new pin.

## Files

- `eval/score.py`, `eval/bench.py`, `eval/tests.py`, `eval/README.md`, `skills/investigate/report-contract.md`,
  `intents/work-item-135.md`, `plans/work-item-135.md`

## Tests

- `eval/tests.py` pins 20, 25, 25b, 28 and 29 (changed and new asserts); pin 30 (clean batch renders as before)
  stays as is.

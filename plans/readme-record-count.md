# Plan: the README states the count of the whole benchmark record (#152)

Intent: `intents/readme-record-count.md`, checks 1 to 4 (automatic). An agent that is not the author does
the manual check 5, and the author writes its result into the change request.
The intent, the plan, and the change are in one change request; the merge of the leader approves the three.

## Steps

1. Count the sidecar files and the journals in each folder under `eval/runs/`, for each model, and read the
   first and the last start time of each folder.
2. `README.md`: the paragraph with the count, after the first paragraph of the section of the table.
3. `eval/BENCHMARK.md`: the section "The rounds of the record" before "The question", and the one sentence
   in the section of the rounds on `claude-fable-5-2`.
4. Run the commands of checks 1 to 4.
5. Give the paragraph, the list and the run folders to a fresh agent that is not the author (check 5).

## Files

- `README.md`
- `eval/BENCHMARK.md`
- `intents/readme-record-count.md`
- `plans/readme-record-count.md`

## Tests

- None: the change holds no code. Checks 1 to 3 are commands.

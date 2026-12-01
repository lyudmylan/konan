# Plan: the first step of the method comparison (#148)

Intent: `intents/method-comparison-step-1.md`, checks 1 to 7 (automatic). The author of the change request
does the manual check 8, drafts check 9 for two agents that are not the author, and records check 10.
The intent, the plan, and the change are in one change request; the merge of the leader approves the three.

## Steps

Steps 1 to 5 ran before the change request was opened; they are the record of how the change came to be.

1. Run the twenty investigations of the protocol, the sides in turn (run ids `method-1-konan`,
   `method-1-plain`).
2. Count the marks in the session records. The count finds the calls of the skills on the plain side.
3. Test on the small model where the skills come from: a worktree lists them, a repository of its own does
   not.
4. `eval/run.py`: `standalone_copy` makes the working copy of a side from the tree; `make_working_copy`
   builds the tree in a worktree and removes that worktree; `remove_working_copy` removes both kinds.
   `eval/tests.py`: pin 1 of the comparison asserts the repository of its own.
5. Run one plain investigation with the corrected runner and read its session record; then the other nine
   (run id `method-1-plain-b`).
6. Redact the paths of the computer in the three folders. Add the note to the folder that is not valid, and
   the usage readings.
7. Render `eval/METHOD-COMPARISON-results.md`. Write the results section of `eval/BENCHMARK.md` and the
   sentence of the protocol section; one sentence in `eval/README.md`.
8. Give the failed journal, as its machine core with no name of a side, and the results section to two fresh
   agents (check 9). Correct what they find, and list each reading that stays open.

## Files

- `eval/run.py`
- `eval/tests.py`
- `eval/README.md`
- `eval/BENCHMARK.md`
- `eval/METHOD-COMPARISON-results.md`
- `eval/runs/method-1-konan/`
- `eval/runs/method-1-plain/`
- `eval/runs/method-1-plain-b/`
- `intents/method-comparison-step-1.md`
- `plans/method-comparison-step-1.md`

## Tests

- `eval/tests.py`, `test_runner_plain_working_copy_holds_no_method`

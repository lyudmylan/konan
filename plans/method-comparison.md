# Plan: the eval can compare konan with Claude Code without the method (#146)

Intent: `intents/method-comparison.md`, checks 1 to 9 (automatic). The author of the change request does the
manual check 10, and drafts check 11 for two agents that are not the author.
The intent, the plan, and the change are in one change request; the merge of the leader approves the three.

## Steps

1. Test on the small model which options keep the files of the operator out of a headless session: the
   setting sources for the personal instruction file and the personal skills, and a switch for the memory
   notes. The boundary hook and the skills of the repository must stay.
2. `eval/run.py`: the option `--side`; `strip_method` reduces the working copy of the plain side to the
   keep list and the two copies of the report contract; the konan side of a comparison loses the paths of
   `KONAN_DROP` (the development records, the workflows, the product document, the onboarding skill); `session_prompt` gives the prompt of a side; `session_command` takes the setting sources of
   a run with a side; `side_record` gives the two fields of the plan and of each sidecar; `register_plan`
   refuses another side and records the commit.
3. `eval/bench.py`: the fields `side`, `verdict_ok`, `cause_ok`, `claims_ok`, `ids_right`,
   `passed_format_apart`, `runner_s`, `harness_version` and `commit` in each row.
4. `eval/compare.py`: the table of the two sides.
5. `eval/tests.py`: five pins, one for each of the checks 1 to 5.
6. Two investigations on `claude-haiku-5-5` for each side, through the runner, the sides in turn: the
   healthy baseline and the latency scenario. Commit the two run directories as they ran.
7. `eval/BENCHMARK.md`: the protocol section. `eval/README.md`: the option and the generator.
8. Count the marks of the files of the operator in the session records of the four smoke runs (check 10).
9. Give the protocol and the two sides to two fresh agents, one without the draft and one against it
   (check 11). Correct what they find, and list each reading that stays open under `## Disagreements`.

## Files

- `eval/run.py`
- `eval/bench.py`
- `eval/compare.py`
- `eval/tests.py`
- `eval/README.md`
- `eval/BENCHMARK.md`
- `eval/runs/smoke-146-plain/`
- `eval/runs/smoke-146-konan/`
- `intents/method-comparison.md`
- `plans/method-comparison.md`

## Tests

- `eval/tests.py`, `test_runner_plain_working_copy_holds_no_method`
- `eval/tests.py`, `test_runner_plain_prompt_names_no_method`
- `eval/tests.py`, `test_runner_side_keeps_the_files_of_the_operator_out`
- `eval/tests.py`, `test_runner_side_is_pre_registered`
- `eval/tests.py`, `test_compare_table_counts_each_side`

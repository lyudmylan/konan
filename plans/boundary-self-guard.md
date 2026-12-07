# Plan: an investigation with no person writes only its journal (#158)

Intent: `intents/boundary-self-guard.md`, checks 1 to 7 (automatic). The author of the change request does
the manual check 8, and an agent that is not the author does the reading of check 9.
The intent, the plan, and the change are in one change request; the merge of the leader approves the three.
A session with the leader builds this work item: the hook and the settings are closed to a run of the
factory.

## Steps

1. `eval/run.py`: the constant `SESSION_MODE = "manual"`, used by `session_command`; the field
   `permission_mode` in `invocation_record` (each sidecar) and in the plan of a round. The mode is
   recorded and not compared, as the version of the harness is.
2. `.claude/settings.json`: add the allow entry `Edit(/journals/20*.md)`; remove the entries
   `Bash(git add journals/:*)` and `Bash(git commit -m:*)`.
3. `hooks/boundary.py`: the shape of `git add` takes no path that holds `..`. After the reading of the
   built change: each of the three shapes is one command for the shell (the words on one line, plain
   characters in a path, no backslash in the double-quoted text of a commit).
4. `scripts/check-journal.py`: the validator gets a registry that refuses each reference to another
   document; `main` ends with the status 2 and a line `error:` for such a schema. `eval/score.py` builds
   its journal validator with the same function.
5. The tests: `hooks/tests.py` (the two git shapes, the two settings lists entry by entry) and
   `eval/tests.py` (the mode of a session and its record, the journal check that fetches nothing). The
   two pins of the command of a session that named the old mode name the new one.
6. The documents: `AGENTS.md` (the rule, its reason, what stays open, the writes of a shift),
   `docs/product.md` (one sentence in the section of the lab), `eval/BENCHMARK.md` (item 4 of the
   protocol and one dated paragraph), `eval/README.md` (the command of a session and the recorded field).
7. Run the three quality commands and the contract checks. Commit.
8. Check 8: the headless sessions on `claude-haiku-5-5` in a copy of the repo at the head commit, with the
   command of the runner; then the three smoke investigations with `--keep-worktree`, and a look at the
   kept working copies with `git status`. Add a `NOTE.md` to each smoke folder. Write the counts into the
   change request.
9. Check 9: a fresh agent lists the properties that the goal needs and the test of each one. Close a
   property with no test, or write it under `## Disagreements`.

## Files

- `eval/run.py`
- `eval/score.py`
- `eval/tests.py`
- `.claude/settings.json`
- `hooks/boundary.py`
- `hooks/tests.py`
- `scripts/check-journal.py`
- `AGENTS.md`
- `docs/product.md`
- `eval/BENCHMARK.md`
- `eval/README.md`
- `eval/runs/smoke-158-konan/` (new)
- `eval/runs/smoke-158-plain/` (new)
- `eval/runs/smoke-158-noside/` (new)
- `intents/boundary-self-guard.md`
- `plans/boundary-self-guard.md`

## Tests

- `hooks/tests.py`, `test_git_shapes_stay_in_journals` (new)
- `hooks/tests.py`, `test_settings_lists_are_pinned` (new)
- `hooks/tests.py`, `test_shapes_are_one_command_for_the_shell` (new)
- `eval/tests.py`, `test_runner_session_mode_is_manual` (new)
- `eval/tests.py`, `test_check_journal_fetches_no_remote_reference` (new)
- `eval/tests.py`, `test_runner_records_effort_and_version` and `test_runner_passes_the_allow_entries`:
  the pinned command of a session names the manual mode, and the pinned record holds the new field.

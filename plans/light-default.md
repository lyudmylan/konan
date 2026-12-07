# Plan: the default investigation is light (#156)

Intent: `intents/light-default.md`, checks 1 to 10 (automatic). The author of the change request does the
manual check 11 before the merge, and an agent that is not the author does the reading of check 12.
The intent, the plan, and the change are in one change request; the merge of the leader approves the three.

## Steps

1. Add `scripts/check-journal.py`: the reader of the machine core, the schema check, the referential checks,
   and a `main` that prints each violation and ends with 0, 1 or 2. The referential checks and the reader
   move there from `eval/score.py` with no change of their text.
2. `eval/score.py` loads that file by its path and uses its functions. It keeps its own errors for a journal
   that cannot be read and for an unknown version, so each result of the scorer stays.
3. Add the entry `Bash(scripts/check-journal.py journals/*)` to the allow list of `.claude/settings.json`.
4. `skills/investigate/SKILL.md`: the setup in two messages, the triage sweep by the orchestrator, the judge
   in every investigation, the parallel lenses in the second round, the time stamp before the write, and
   the check command after the write. The section of the deep-dives and the prompt of the judge keep their
   text.
5. `skills/konan/SKILL.md`: the first message of a manual trigger, and no read of `docs/triggers.md`.
   `CLAUDE.md`: `AGENTS.md` is for work on this repo.
6. The documents of the loop: `docs/product.md`, `docs/architecture.md`, `README.md`, `skills/README.md`,
   the description of the plugin (`.claude-plugin/plugin.json`). `skills/setup/SKILL.md`: why `uv` is needed.
   The README and `eval/BENCHMARK.md` say what the benchmark numbers of before this change measured.
7. Add the two tests to `eval/tests.py` and run the three quality commands.
8. Commit, then run the two smoke investigations from that commit:
   `uv run eval/run.py --run-id smoke-156-konan --model claude-haiku-5-5 --effort high --side konan
   --fixtures <the healthy baseline and the latency scenario>`. Add a `NOTE.md` to the folder, in the form of
   the note of `eval/runs/smoke-146-konan`. Redact a home-directory prefix by the rule of the protocol.
   This attempt ended with no journal: the harness refused the first command of the allow list.
9. After the decision of the leader: `eval/run.py` reads the allow entries of the working copy
   (`allow_entries`) and gives them to the command of a session (`--allowedTools`, before
   `--permission-mode`, so the prompt stays the last argument). Add the pin to `eval/tests.py`, one
   sentence to `eval/README.md` and to the protocol, and the note of the stopped attempt. Commit, and run
   the two smoke investigations again with the run id `smoke-156-konan-b`.
10. Count the events of check 11 in the session records of the two runs with a command, and write the
    counts into the change request.
11. Check 12: a fresh agent reads the skill alone and gives the order of the steps for the three cases.
    Compare it with the intent, and write each open reading under `## Disagreements`.

## Files

- `scripts/check-journal.py` (new)
- `eval/score.py`
- `eval/run.py`
- `eval/README.md`
- `eval/tests.py`
- `.claude/settings.json`
- `skills/investigate/SKILL.md`
- `skills/konan/SKILL.md`
- `CLAUDE.md`
- `docs/product.md`
- `docs/architecture.md`
- `README.md`
- `skills/README.md`
- `skills/setup/SKILL.md`
- `.claude-plugin/plugin.json`
- `eval/BENCHMARK.md`
- `eval/runs/smoke-156-konan/` (new, the stopped attempt)
- `eval/runs/smoke-156-konan-b/` (new)
- `intents/light-default.md`
- `plans/light-default.md`

## Tests

- `eval/tests.py`, `test_check_journal_reports_each_violation` (new)
- `eval/tests.py`, `test_check_journal_agrees_with_the_scorer` (new)
- `eval/tests.py`, `test_runner_passes_the_allow_entries` (new)

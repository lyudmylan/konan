# Plan: an unreadable journal fails its own pair (#92)

Intent: `intents/work-item-92.md`, checks 1 to 9.

## Steps

1. `eval/score.py`: add `JournalUnreadable`, a subclass of `InputError`, raised by `load_journal` for missing or unclosed fences, frontmatter that is not YAML (first line of the parser's message), and frontmatter that is not a mapping. A missing file and an unknown version stay plain `InputError`. As a subclass, it keeps `bench.py` (which catches `InputError`) working; `bench.py` names the journal path in its `unscorable:` status when the error is a `JournalUnreadable` (one line, pin 25).
2. Add `failed_pair`: a failing row of the same record, `read_error` set, `verdict_got` None, `rc_hit` None, no tokens, model from the folder of the journal.
3. `main` loads the fixture first (broken fixture still exits 2), catches `JournalUnreadable` per pair and appends the row; exit 1 follows from the failed row.
4. `render_scorecard`: verdict cell `✗ no journal (want …)` and a failure-detail line for such a row; other rows render as before.
5. Docstring and `eval/README.md` ("Scoring a run"): the rule and the two costs.
6. `eval/tests.py`: pins 25 to 30. Pin 26 holds also a journal that is not valid UTF-8, which `load_journal` reports as `JournalUnreadable`.

## Files

- `eval/score.py`, `eval/bench.py` (one line), `eval/tests.py`, `eval/README.md`, this plan.

## Tests

- `eval/tests.py`, pin 25 "unreadable journal fails its pair" (check 1); pin 26 "truncated and shapeless journals" (2); pin 27 "model of a failed pair from the path" (3); pin 28 "failed pair in the summary" (4); pin 29 "refusals that stay" (5); pin 30 "scorecard unchanged without a failed pair" (6).

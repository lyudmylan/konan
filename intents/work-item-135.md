# Intent: the small points of the review milestone, corrected or dropped with a reason

Work item: #135. Approval: a person merges the change request that adds this file.

## Goal

Each small point of this milestone is corrected or dropped with a reason.

## In scope

The leader gave each decision to the run on 2026-11-30, so no point waits for a person. The decision of each point:

**Corrected (code and text):**

- #134, manual check 9, four points of the scorecard (`eval/score.py`, `failed_pair` and `render_scorecard`):
  - The verdict cell of a failed row no longer reads like a given verdict. The expected verdict is written as
    `expected <verdict>` in place of `(want <verdict>)`, in each failed row (a wrong verdict and a failed pair).
  - The word is "unreadable journal" in both places: the verdict cell of a failed pair reads
    `✗ unreadable journal, expected <verdict>`, and the failure detail reads `unreadable journal, no verdict: <reason>`.
  - In the failure detail, the heading of each failing row names its journal, `### <scenario> (journal: <path>)`,
    so two rows of one scenario can be told apart: a failed pair, and a row whose journal was read. The path is
    the one from the root of the repo when the journal is under it, else the folder of the journal and its name.
    A scorecard is a file of the repo, and it holds no full path of the computer that scored. The eval runner
    gives the scorer full paths, so the path as given is not shown. The benchmark table (`eval/bench.py`) names an
    unreadable journal by the same rule.
  - The detail lines of a wrong verdict and of a wrong cause keep the words "got ..., want ...". The committed
    rounds and the error analysis of `eval/BENCHMARK.md` use these words, and the lines name both values.
  - The column "False attr" of a failed pair shows a dash (the journal was not read), like the columns of class and
    root cause. The summary line "False attributions" keeps counting the rows that have a number.
  - The pins 25 and 28 of `eval/tests.py` and the line of `eval/README.md` on the verdict cell `✗ no journal` follow
    the new text.
- #134, check 5 of its intent tries no bad regex, no bad cause, and no journal file that cannot be opened: pin 29 of
  `eval/tests.py` gets one case for each. The intent of #134 stays as it is: it is merged and closed.
- #139, manual check 9: the sentence "These checks parse and compare; they never interpret prose. That separation is
  why the machine core exists." leaves `skills/investigate/report-contract.md`. It gives a reason and no requirement,
  and it tells the investigator that the prose goes unchecked. `eval/README.md` already holds the rule ("parses and
  compares and never interprets"), so nothing moves. The contract is a pinned path of the benchmark: the change
  request says that the next round of the eval runner starts a new pin, and no committed round is edited.

**Dropped, with the reason (one line each in the change request):**

- #134: the empty heading "Acceptance checks"; pins named by title while the pins carry numbers 25 to 30; "stops
  raising `InputError`" against `JournalUnreadable`. #136: the empty heading, and check 2 resting on `git status`.
  Each is a wording of an intent that is merged and closed. The empty heading was the form of `intents/_template.md`
  when those intents were written. The checks themselves are sound, and no later work depends on the wording.
- #139: check 1 lists no word of the evaluation: manual check 9 of the intent of #120 covers it, and the contract
  holds none of the four words today. No
  automatic pin of "No semantic changes" for the moved text: a grep cannot tell a changed meaning from a moved one,
  so only a reader can judge it, and manual check 9 does. The other disagreements of check 9 and the unconfirmed
  manual check 9: the leader gave the decision to the run, and each disagreement is one point of this list, corrected
  or dropped here. Check 8 (`charter-check`, `charter-gate`) cannot run on the machine of the reviewer; the host
  runs it.
- #139, "A runner that has the totals writes them after the session.": the intent of #120 requires the sentence
  (scope and check 3). It tells the investigator why `null` is the right value, and that it must not guess the
  totals.
- #139, "however confident the prose sounds" and "enforced by schema, not by review": rated low by the reader, older
  than #120, and they state the rule that a claim outside the machine core was not concluded.

## Out of scope

The schema (`skills/investigate/journal.schema.json`). The scoring semantics of `eval/score.py`: what passes and
fails does not change, only the text and the cells of the scorecard. The edit of any merged intent. Any other
sentence of the report contract. The committed rounds (`eval/runs/`, `eval/BENCHMARK.md`).

## Acceptance checks

Each check proves one sentence of the goal or of the scope.

## Automatic checks

1. The scorecard of a failed pair says "unreadable journal" and `expected <verdict>`, and shows a dash in the
   column of false attributions. The heading of each failing row in the failure detail names its journal, and no
   scorecard and no status of the benchmark table holds the full path of the computer. The row of a wrong verdict reads
   `✗ <got>, expected <verdict>`.
   test: `eval/tests.py`, the pins 25 and 28 (the scorecard and the summary of a failed pair, the headings, and
   the path of the journal), pin 25b (the status of the benchmark table), pin 20 (the cell of a wrong-verdict row),
   and pin 29 (a bad regex, a bad cause, and a journal that cannot be opened are refused), run with
   `uv run --offline --cache-dir .uv-cache eval/tests.py`
2. The old wording is gone from the scorer.
   command: `! grep -nE '\(want |no journal' eval/score.py`
3. The sentence that the checks never interpret prose has left the contract, and the rule stays in the README of the
   eval.
   command: `! grep -qi 'never interpret' skills/investigate/report-contract.md && grep -qi 'never interprets' eval/README.md`
4. The schema and the committed rounds are unchanged.
   command: `git diff --quiet origin/main -- skills/investigate/journal.schema.json eval/runs/ eval/BENCHMARK.md`
5. The quality commands pass.
   command: `uv run --offline --cache-dir .uv-cache eval/tests.py && python3 hooks/tests.py && python3 scripts/tests.py`
6. The contract checks pass.
   command: `charter-check all charter.toml && charter-gate quality --contract charter.toml`

The contract names no product test (`checks.product` is empty: `no_product_reason` in `charter.toml`), so no scenario
of a product test shows the change. The change touches the text of a scorecard and of the contract, not an
investigation.

## Manual checks

7. The reading of the drops and of the new cells: each dropped point has a reason in the change request that a reader
   accepts, and the cells of a failed row of the scorecard read clearly. drafted by the agent, reviewed by an agent
   that is not the author, confirmed by the leader. Not automatic: whether a reason holds, and whether a cell reads
   clearly, are judgments on text.

# Intent: the report contract speaks to the investigator only

Work item: #120. Status: planned. Approval: a person merges the change request that adds this file.

## Goal

The report contract tells an investigator what a journal must hold, and it says nothing about how an evaluation reads the journal.

## In scope

- `skills/investigate/report-contract.md`: each sentence about the scorer, the fixtures or the scoring becomes the
  requirement behind it, or it moves to `eval/README.md`. Examples: "scenario fixtures pin the expected class per
  scenario, so an invented class scores as a miss" becomes "a class outside the taxonomy is invalid"; "false
  attributions are scored from this list" becomes the plain duty of the list ("the complete list considered, with
  the invalidated and inconclusive ones"); the opening claim of "the record the eval scorer consumes" becomes a
  statement of the two layers of the file with no reader named; the bullet "Scorer" of "Enforcement layers" keeps
  the checks that bind a journal (every `E<n>` reference resolves, `root_cause.hypothesis` names a `validated`
  hypothesis, `wall_clock_seconds` equals `concluded` minus `started`) as requirements, and the ground-truth
  comparison against a fixture (expected class, expected cause, `must_claim`, `must_not_claim`) leaves the file.
  The same holds for the sentences of "Causes, defined" and "Citation discipline" that name the scorer, and for
  "the in-loop judge ... never fills the scorecard".
- `eval/README.md`: it receives the moved sentences, in the section that holds the semantics of the scorer: the
  prose is never scored; the scorer reads the machine core only; the ground-truth comparison and its parts (class,
  cause by equality of ids, `must_claim`, `must_not_claim` for version 1); an invented class scores as a miss; a
  false attribution is an inequality of ids; the scorer parses and compares and never interprets; the in-loop judge
  never fills the scorecard. No semantic changes: the text says what the scorer does today.
- The field note of `usage.tokens` in the contract: a session writes `null`, with a gap that says the session
  could not capture the orchestrator totals (for example "usage.tokens is null: the session could not capture the
  orchestrator totals"); a runner that has the totals writes them after the session. The sentence "eval runs must
  fill it" leaves. The rule for the runner moves to `eval/README.md` only if it is not there already.
- The dates, the issue numbers and the reasons of past changes leave the text of the contract: "(benchmark finding
  2026-08-19, #63: ...)", "Contract v2 (#78)", "(#24)" in the example block, and the reasons under "Versioning".
  The versioning rule stays: breaking changes bump `konan_journal`; which versions exist (1 and 2); what version 2
  requires (`root_cause.cause`, one id of the list, required when the verdict is `root-cause-identified`); a
  version 1 journal stays valid and carries no `cause`. The definitions of the incident classes stay, without the
  history of why they were written.
- The contract keeps its shape: no version bump, no field and no value changes, and `journal.schema.json` does not
  change. The table of "Causes, defined" stays as it is, with the `| class | `id` |` row form that
  `eval/tests.py` parses, and the heading `### Causes, defined`.
- The contract is a pinned path of the benchmark (`skills/investigate`), so the change starts a new pin: the change
  request says that the next round of the eval runner starts a new pin of the skills, and no committed round
  (`eval/runs/`, the results of `eval/BENCHMARK.md`) is edited.
- `docs/product.md`: change it where it describes the report contract, if it does; otherwise the change request
  carries the line `No document change: <reason>`. The path `skills/investigate/report-contract.md` is under the
  code paths of `charter.toml` (`skills/**`), so one of the two holds.

## Out of scope

The verdict notes (#91). The schema (`skills/investigate/journal.schema.json`). The scorer (`eval/score.py`) and its
semantics. The fields of contract v2 (#24, #23, #28, #29). The other files of `skills/` (the text of
`skills/investigate/SKILL.md` and the other skills). A measurement of the effect on investigations: none is claimed;
the change removes a known pattern and a gap in the blinding contract.

## Acceptance checks

## Automatic checks

1. The contract holds none of the words of the evaluation.
   command: `! grep -qiE 'scorer|fixture|scored|must-claim|must_claim|must-not-claim|scorecard' skills/investigate/report-contract.md`
2. The contract holds no issue number and no reference to a benchmark finding. (The example block keeps its sample
   dates: they are values of a sample journal, not history.)
   command: `! grep -qiE '#[0-9]+|benchmark|finding 20' skills/investigate/report-contract.md`
3. The note of `usage.tokens` says that a session writes `null`, and the phrase "eval runs must fill" is gone.
   command: `grep -q 'usage.tokens' skills/investigate/report-contract.md && grep -qi 'session writes .null' skills/investigate/report-contract.md && ! grep -qi 'eval runs must' skills/investigate/report-contract.md`
4. The versioning rule stays: both versions and the requirement of version 2 are in the contract.
   command: `grep -q 'konan_journal' skills/investigate/report-contract.md && grep -q 'root_cause.cause' skills/investigate/report-contract.md && grep -qi 'version 1' skills/investigate/report-contract.md`
5. The moved sentences are in `eval/README.md`: the ground-truth comparison, the miss of an invented class, the
   rule that prose is never scored, the false attribution by equality of ids (the README holds it already), the rule that the scorer parses
   and compares and never interprets, and the rule that the in-loop judge never fills the scorecard.
   command: `grep -q 'must_not_claim' eval/README.md && grep -qi 'never scored' eval/README.md && grep -qi 'invented class' eval/README.md && grep -qi 'equality of ids' eval/README.md && grep -qi 'never interprets' eval/README.md && grep -qi 'never fills the scorecard' eval/README.md`
6. The schema, the scorer and the fixtures are unchanged by this work item, and no committed round is edited
   (`eval/runs/`, the results of `eval/BENCHMARK.md`).
   command: `git diff --quiet origin/main -- skills/investigate/journal.schema.json eval/score.py eval/scenarios/ eval/fixture.schema.json eval/runs/ eval/BENCHMARK.md`
7. The table of causes still equals the list of the scorer and the schema (the test parses the contract), and the
   other pins of the scorer and the boundary hook hold.
   test: `eval/tests.py`, the pin of the cause list ("One list, four copies"), run with
   `uv run --offline --cache-dir .uv-cache eval/tests.py`
8. The quality commands and the contract checks pass.
   command: `charter-check all charter.toml && charter-gate quality --contract charter.toml`

The contract names no product test (`checks.product` is empty: `no_product_reason` in `charter.toml`), so no
scenario of a product test shows the change. The change touches the text of the contract, not behaviour that a test
reaches; the effect on a session is not measured (see out of scope).

## Manual checks

9. The reading of the new contract: no sentence of it describes the grader, and each requirement that the scorer
   checks is still stated to the investigator (class in the taxonomy, cause id in the class, resolving references,
   a validated root-cause hypothesis, wall clock equal to `concluded` minus `started`, verbatim quotes).
   drafted by the agent, reviewed by an agent that is not the author, confirmed by the leader.
   Not automatic: a grep finds words, and it cannot tell a requirement from a description of the grader.

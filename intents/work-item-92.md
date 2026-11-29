# Intent: a journal the scorer cannot read fails its own pair

Work item: #92. Status: planned. Approval: a person merges the change request that adds this file.

## Goal

One unreadable journal fails its own pair and nothing else.

## In scope

- `eval/score.py`:
  - A journal whose frontmatter cannot be read as YAML is a failed pair, not an input error. Unreadable
    means: the text is not valid UTF-8 (a file cut inside a character), the frontmatter is not YAML,
    the fences are missing or unclosed (what a file the harness truncated looks like), or the frontmatter
    is not a mapping. `load_journal` stops raising `InputError`
    for these; it reports them as a failed read (the way is the developer's: a distinct exception caught
    per pair, or a return value), and `main` turns it into a row.
  - The row of a failed pair is a failing row of the same record as any other row: `passed` false,
    `citations_ok` false, the verdict a mark of "no journal" (not a verdict string that could equal an
    expected one), no tokens and no wall clock, and the reason: the first line of the parser's message
    (for fences and mapping, the scorer's own one-line message). The scenario id still comes from the
    fixture.
  - The model of a failed pair comes from the path of the journal, not from the journal: the name of the
    directory that holds it (for the runner's layout `eval/runs/<run-id>/<model>/<scenario>-r<n>.md`,
    the model). The model of every readable pair still comes from `usage.model`.
  - The scorecard is still written, with all pairs. The failed pair counts in "Scenarios passed" (as a
    miss), in "Evidence-citation compliance" (as a miss), and in the number of scenarios scored; it adds no
    false attribution, no root-cause hit or miss (its `rc_hit` is `None`, it is outside the
    root-cause denominator), and no tokens or wall clock. The failure detail section names it with the
    reason.
  - Exit codes: a scorecard with a failed pair exits 1 (scored, with failures) unless a different failure
    rule already gives 2. Exit 2 stays only for a broken harness: a fixture that fails its schema or
    cannot be read, a fixture with a bad regex or cause, a journal file that is missing or cannot be
    opened, an unknown contract version (`konan_journal` not 1 or 2) on a journal that does parse. In the
    case of exit 2 nothing is rendered, as before.
  - Two costs stated in the semantics, and in the docstring of the module (which now says "unreadable
    journal is refused", and must stop): a file the harness truncated is not YAML either and counts as
    failed; and the model of such a run comes from the path, so a journal moved out of the layout of the
    runner shows the name of its folder.
- `eval/tests.py`: the pins of the new behaviour (the acceptance checks below).
- `eval/README.md`: the semantics. The section "Scoring a run" (exit codes) and the text of what the
  scorecard shows; the two costs.

## Out of scope

The claim surface (#133, split from this issue). The matchers (their own issue). The aggregator's cells
(their own issue). Re-scoring bench-v2. A change to `eval/run.py`, the journal schema, or the fixtures. A
new column in the table of scenarios: the failed pair is a row of the existing columns.

## Acceptance checks

## Automatic checks

1. A journal whose frontmatter is not YAML (the shape of bench-v2: a traceback quoted with uneven
   indentation inside a block scalar) is a failed pair: `main` over two pairs, one good and one such
   journal, writes a scorecard with both scenarios, the good one passed, the bad one failed with the
   first line of the parser's message in the failure detail, and exits 1, not 2.
   test: `eval/tests.py`, the pin for #92 "unreadable journal fails its pair"
2. A truncated journal (the file cut inside the frontmatter, no closing fence), a file with no fences,
   a file with a frontmatter that is a list, and a file cut inside a multibyte character are failed pairs
   by the same rule, each with its reason.
   test: `eval/tests.py`, the pin for #92 "truncated and shapeless journals"
3. The model of a failed pair is the name of the folder of the journal: a journal at
   `<tmp>/<model>/<scenario>-r1.md` shows `<model>` in the Model column and in the model list of the
   header; a readable journal still shows `usage.model`.
   test: `eval/tests.py`, the pin for #92 "model of a failed pair from the path"
4. The failed pair counts as a miss and adds nothing else: the summary of a batch of N pairs with one
   failed one reads `N` scored, passed less one, citation compliance less one, false attributions 0 from
   it, the root-cause denominator without it, tokens and wall clock without it; the verdict cell is not
   a verdict string.
   test: `eval/tests.py`, the pin for #92 "failed pair in the summary"
5. The refusals that stay: a fixture that fails its schema, a missing journal file, and a journal with an
   unknown contract version each still exit 2 with no scorecard written (the existing pins 10 and 23 and
   the pin of the fixture keep passing, and one new pin covers the missing journal file in `main`).
   test: `eval/tests.py`, the pin for #92 "refusals that stay"
6. A scorecard of a batch with no failed pair is byte-equal to what it was before, but for the line of
   generation time: the pin compares the rendering of a fixed set of rows with the earlier text.
   test: `eval/tests.py`, the pin for #92 "scorecard unchanged without a failed pair"
7. The README and the docstring state the new rule and its two costs.
   command: `grep -q 'harness truncated' eval/README.md && grep -q 'the model of a failed pair comes from the path' eval/README.md && grep -q 'FAILED PAIR' eval/score.py && ! grep -q 'journal is a broken harness' eval/score.py`
8. The quality commands and the contract checks pass.
   command: `charter-check all charter.toml && charter-gate quality --contract charter.toml`

The contract names no product test (`checks.product` is empty: `no_product_reason` in `charter.toml`), so
no scenario of a product test shows the change; the pins of the scorer are the test.

## Manual checks

9. The form of the stored record changed (the scorecard has a new kind of row): a person reads one
   scorecard rendered from a batch with a failed pair and confirms the row and the failure detail are
   understandable and cannot be read as a verdict. who: the leader. Not automatic: whether a row reads
   as "no journal" and not as a result is a judgment on the text; the pins check only the fields.

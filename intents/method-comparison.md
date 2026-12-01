# Intent: the eval can compare konan with Claude Code without the method

Work item: #146. Approval: a person merges the change request that adds this file.

## Goal

The eval can run the ten scenarios with Claude Code without konan's method, under the same conditions as a
konan run, and one table compares the two sides.

## In scope

- Why: the benchmark holds the method constant and compares models ("skills constant, model swapped" in
  `docs/product.md`). It has no run without the method, so it cannot say what the method adds to the model.
  This work item adds the other axis: the model constant, the method swapped.
- `eval/run.py`, the option `--side konan|plain`. The konan side is the investigation as it is, with the
  prompt `/konan <complaint>`. Its working copy is what a user of konan has: the skills, the hook, the
  scripts, the documents, the rules files.
- Decision: the konan side of a comparison loses the records of the development of this repository: the
  intents, the plans, the README, the tests, `eval/`, and the workflows of the code host (`.github/`). They
  name the scenarios and their expected answers, and the plain side cannot read them. The product document
  and the onboarding skill go too, because each names one scenario. A pin reads the tree that stays for the
  id of each scenario. The rules files that stay point to some of these files; the protocol states this as
  a limit.
- The plain side. Its working copy holds nine files and nothing else of the tree: `.claude/settings.json`,
  `.gitignore`, `hooks/boundary.py`, `scripts/probe.sh`, `scripts/lab.sh`, `scripts/scenario.sh`,
  `docs/lab.md`, and the report contract with its schema, byte for byte, as `docs/report-format.md` and
  `docs/journal.schema.json`. The list is a keep list: a file of the method that is added later is out of the
  plain side with no change of the runner. The prompt is a fixed text with the complaint verbatim. It names
  the surface contract and the report format, and no word of the method.
- Decision: the prompt of the plain side states three facts of the environment that the konan side reads
  in its rules files: no person is present, the boundary refuses a command outside the surface, and the
  second refusal stops the session. Without them a plain run can end with no journal for a reason that is
  not the method.
- Decision: the plain side reads the report contract whole. The contract defines the three verdicts and the
  latent finding, and the scorer reads nothing else. A shorter text written for this comparison would be a
  text that its author shaped. The protocol states that this favours the plain side.
- Decision: a run with a side, on either side, loads no file of the operator. The session reads the
  settings of the working copy only (`--setting-sources project`), and the environment turns the memory
  notes off (`CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`). The limits of the rounds on `claude-fable-5-2` name these
  files as a defect of the runner, and on the plain side they would bring procedure of konan back in.
- The side is part of the pre-registered plan. `plan.json` and each sidecar record `side`,
  `operator_files` and the commit of the repository. Another side under the same run id is refused. A run without the option is the run of
  before, and its plan reads as the konan side with the files of the operator loaded.
- `eval/compare.py`: the table of the two sides from their run directories, for each side, each tier and
  each scenario. Each number is a count. It refuses a run directory of the other side and one that loaded
  the files of the operator. It states at its head each condition that the two sides do not share (the
  model, the effort level, the fixtures, the commit, the version of the harness) and each planned run that
  is missing, and it lists each run with no score and the reason.
- Decision: the first number of the table is "Verdict and cause right": the verdict, the cause id when the
  fixture expects one, and no false attribution. It uses no claim matcher and no format rule. The claim
  matchers were calibrated on konan journals, so the pass of the scorer stands beside the first number and
  not in its place. The format is measured apart.
- Decision: the time of the table is the clock of the runner around the session. The clock of the harness
  under-measures some sessions: the bench-v2 section of the protocol document counts 24 of 90 runs, and one
  committed sidecar of that round shows 10 s there and 1547 s on the clock of the runner.
- `eval/bench.py`: more fields in each row, for the table of the comparison. Its own table gets no new
  column.
- `eval/BENCHMARK.md`: the protocol of the comparison, written before the first run: the question, the two
  sides, what is compared, the runs, the limits. `eval/README.md`: the option and the generator.
- `eval/runs/smoke-146-plain/` and `eval/runs/smoke-146-konan/`: two investigations for each side on
  `claude-haiku-5-5`, the healthy baseline and the latency scenario, which expects a root cause. Committed
  as they ran, the sides in turn, except the redaction of a home-directory prefix to `<checkout>` by the
  rule of `eval/BENCHMARK.md`; the change request names each redacted file. They show that each side runs from its prompt to a journal that the scorer
  reads. They are no part of the comparison, and they say nothing on which side is better.

## Out of scope

- The runs of the comparison and their results: a second work item, after the merge of this one. The
  protocol names them: `claude-fable-5-2` at effort `high`, the ten fixtures, one repetition for each side
  first, and the leader decides on two more.
- The published table (`eval/BENCHMARK-results.md`, the README of the repository).
- The fixtures, the matchers and the scorer semantics. A matcher is not changed during the comparison.
- The boundary hook and the settings: the plain side uses them as they are.
- A short neutral text of the report format for the plain side, and a plain side with no report contract.
- An external benchmark (#32).

## Acceptance checks

Each check proves one sentence of the goal or of the scope.

## Automatic checks

1. The working copy of the plain side holds the nine files and no file of the method, it is one clean
   commit, and the boundary hook governs it in the blind mode of the runner. A path of the keep list that
   HEAD does not hold stops the run. The konan side of a comparison keeps the method and the rules files and
   loses the records of the development, and no file that stays in the tree of this repository holds the id
   of a scenario. A run without a side keeps the tree of HEAD without the journals.
   test: `eval/tests.py`, `test_runner_plain_working_copy_holds_no_method`
2. The prompt of the plain side is the fixed text with the complaint verbatim. It states the three facts of
   the environment, it names no word of the method, and the protocol quotes it word for word. The konan
   side keeps its prompt.
   test: `eval/tests.py`, `test_runner_plain_prompt_names_no_method`
3. A run with a side reads the settings of the working copy only, with the switch for the memory notes in
   the environment of the session. A run without a side is the command of before.
   test: `eval/tests.py`, `test_runner_side_keeps_the_files_of_the_operator_out`
4. The side is part of the pre-registered plan: another side, or none when the plan holds one, is refused,
   and a plan from before the option reads as the konan side with the files of the operator loaded. The
   plan records the commit.
   test: `eval/tests.py`, `test_runner_side_is_pre_registered`
5. The table of the comparison counts each side: the first number without a matcher and without the format,
   the verdict, the cause, the false attributions, the claims, the format apart, the two passes, and the time
   by the clock of the runner. It refuses a directory of the other side and a round that loaded the files of
   the operator. It states a condition that the two sides do not share and a planned run that is missing,
   and it lists a run with no score. The table of `eval/bench.py` gets no new column.
   test: `eval/tests.py`, `test_compare_table_counts_each_side`
6. The protocol of the comparison is in the protocol document: the two run ids of the first step, the
   false-fail table as the control of the matchers, both directions of the limits, and the limit that the
   rules files of the konan side point to files that its working copy does not hold.
   command: `s=$(awk '/^## Method comparison/{f=1;next} f&&/^## /{f=0} f' eval/BENCHMARK.md); echo "$s" | grep -q 'method-1-konan' && echo "$s" | grep -q 'method-1-plain' && echo "$s" | grep -q 'false-fail' && echo "$s" | grep -q 'favours the plain side' && echo "$s" | grep -q 'favours the konan side' && echo "$s" | grep -q 'working copy does not hold'`
7. Each of the two smoke directories holds two runs of its side that the scorer reads, with no file of the
   operator loaded: the generator accepts the pair, counts two runs and no run without a score on each side,
   and finds the same conditions on both sides. The pair holds the scenario that expects a root cause.
   command: `m=$(uv run --offline --cache-dir .uv-cache eval/compare.py --konan eval/runs/smoke-146-konan --plain eval/runs/smoke-146-plain); echo "$m" | grep -qE '^\| konan \| 2 \| 0 \| ' && echo "$m" | grep -qE '^\| plain \| 2 \| 0 \| ' && echo "$m" | grep -q 'the same on both sides: model claude-haiku-5-5' && ! echo "$m" | grep -q 'Incomplete' && echo "$m" | grep -qE '^\| [a-z]+-latency \| 1 \| root-cause-identified \| '`
8. No file of the two smoke directories carries a home-directory path of macOS, Linux or Windows.
   command: `! grep -rIqE '/Users/|/home/[a-z]|/root/|[A-Za-z]:\\Users' eval/runs/smoke-146-plain eval/runs/smoke-146-konan`
9. The quality checks and the contract checks pass.
   command: `charter-gate quality --contract charter.toml && charter-check all charter.toml`

This work item does not change the behaviour of the product. The contract names no product test.

## Manual checks

10. The sessions of the four smoke runs loaded no file of the operator: the session records hold no mark of
    the personal instruction file, of the memory notes, or of a personal skill or plugin. who: the author of
    the change request counts the marks with a command and writes the counts into the change request. Not
    automatic: the session records are on the computer of the operator, outside the repository.
11. The two sides are a fair comparison: the plain side lost the method and nothing that an investigation
    needs, and the protocol names each condition that favours a side. drafted by the agent, reviewed by an
    agent that is not the author, confirmed by the leader with the merge. Each reading that stays open is
    in the change request under `## Disagreements`. Not automatic: whether a comparison is fair is a
    reading.

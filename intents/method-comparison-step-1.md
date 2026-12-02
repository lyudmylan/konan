# Intent: the first step of the method comparison, with a plain side that holds no skill of konan

Work item: #148. Approval: a person merges the change request that adds this file.

## Goal

The first step of the method comparison is in the repository as it ran, with a plain side that holds no skill
of konan, and the protocol document states the result and its limits.

## In scope

- Why: the first ten runs of the plain side were not without the method. The working copy of a side was a
  worktree of this repository, and the harness finds the skills of a project through the main checkout of a
  worktree. Each plain session listed the skills of konan and used them.
- `eval/run.py`: the working copy of a side is a repository of its own, made from the tree of HEAD, with no
  link to this repository. A run without a side keeps its worktree, as before.
- `eval/runs/method-1-konan/`: the ten runs of the konan side, committed whole.
- `eval/runs/method-1-plain/`: the ten plain runs that are not valid, committed whole, with a note that says
  why. The table of the comparison does not read them.
- `eval/runs/method-1-plain-b/`: the ten plain runs after the correction, committed whole.
- The run files carry no path of the computer of the operator: the author redacted each one to
  `<checkout>`, `<home>` or `<tmp>` by the rule of `eval/BENCHMARK.md`, and the change request names each
  redacted file.
- `eval/METHOD-COMPARISON-results.md`: the table that `eval/compare.py` renders from the konan side and the
  valid plain side.
- `eval/BENCHMARK.md`, one results section, the last section of the file: the numbers of the two sides; what
  the step shows and what it does not; each point where the runs left the protocol; the count in the session
  records; the false-fail table; the limits of the step. The protocol section gets one sentence on the
  working copy of a side.
- `eval/runs/method-1-konan/usage-readings.md`: the reading that the leader stated before the runs, and
  the reading that the leader stated on the morning after.
- Decision: the ten konan runs are not run again. They ran with the method, as they must, and the skills of
  the main checkout were the skills of their commit. Their working copy was a worktree, so a session could
  reach the onboarding skill and the history of the repository; the session records show that no session
  did, and the results section states the counts.
- Decision: the valid plain side ran after the konan side and on the commit of the correction, so the two
  sides did not run in turn and not on one commit. The results section and the head of the table state it.

## Out of scope

- Two more repetitions: the leader decides after this result.
- A second run of the konan side in a working copy of its own.
- The published table (`eval/BENCHMARK-results.md`, the README of the repository).
- The fixtures, the matchers and the scorer.
- A cause for the cost of the konan side: which part of the method costs the tokens.

## Acceptance checks

Each check proves one sentence of the goal or of the scope.

## Automatic checks

1. The working copy of a side is a repository of its own: no worktree of the source stays, git finds no
   other repository from inside it, and the one function of the runner removes both kinds of working copy.
   test: `eval/tests.py`, `test_runner_plain_working_copy_holds_no_method`
2. The konan side and the valid plain side cover their plans, and the committed table is the table that the
   generator renders from them.
   command: `m=$(uv run --offline --cache-dir .uv-cache eval/compare.py --konan eval/runs/method-1-konan --plain eval/runs/method-1-plain-b) && echo "$m" | cmp -s - eval/METHOD-COMPARISON-results.md && test "$(echo "$m" | grep -cE 'planned 10, completed 10, failed 0, missing 0$')" = 2 && ! echo "$m" | grep -q 'Incomplete'`
3. The committed journals give the numbers of the results section: the konan side 10 of 10 on the verdict and
   the cause, the valid plain side 9 of 10 with one false attribution.
   command: `m=$(uv run --offline --cache-dir .uv-cache eval/compare.py --konan eval/runs/method-1-konan --plain eval/runs/method-1-plain-b) && echo "$m" | grep -qE '^\| konan \| 10 \| 0 \| 10 of 10 \| 10 of 10 \| 7 of 7 \| 0 \| ' && echo "$m" | grep -qE '^\| plain \| 10 \| 0 \| 9 of 10 \| 9 of 10 \| 7 of 7 \| 1 \| '`
4. The table states that the two sides ran on two commits, and the folder of the runs that are not valid is
   no side of it: it has a note, and the generator takes it as a plain side only when a person names it.
   command: `grep -q 'did not run under the same conditions' eval/METHOD-COMPARISON-results.md && grep -q 'the commit: konan 01844bd3b742, plain 1d2c0bf37c94' eval/METHOD-COMPARISON-results.md && ! grep -q 'method-1-plain\.' eval/METHOD-COMPARISON-results.md && grep -q 'not valid' eval/runs/method-1-plain/NOTE.md`
5. No file of the three folders carries a path of the computer of the operator.
   command: `! grep -rIqE '/Users/|/home/[a-z]|/root/|/var/folders|[A-Za-z]:\\Users' eval/runs/method-1-konan eval/runs/method-1-plain eval/runs/method-1-plain-b`
6. The results section is the last section of the protocol document. It states the runs that are not valid,
   the two commits, that the valid plain side did not run in turn, that one repetition supports no rate, and
   it holds the false-fail table with one row. The protocol section says that the working copy of a side is a
   repository of its own.
   command: `awk '/^## Method comparison: with the method/{f=1;next} f&&/^## /{f=0} f' eval/BENCHMARK.md | grep -q 'repository of its own' && s=$(awk '/^## Method comparison: results of the first step/{f=1;next} f&&/^## /{f=0} f' eval/BENCHMARK.md); echo "$s" | grep -q 'are not valid' && echo "$s" | grep -q '1d2c0bf' && echo "$s" | grep -q 'not in turn' && echo "$s" | grep -q 'supports no' && test "$(grep -cE '^\| method-1-plain-b \| ' eval/BENCHMARK.md)" = 1 && test "$(grep -c '^## ' eval/BENCHMARK.md)" = "$(grep -n '^## ' eval/BENCHMARK.md | grep -n 'results of the first step' | cut -d: -f1)"`
7. The quality checks and the contract checks pass.
   command: `charter-gate quality --contract charter.toml && charter-check all charter.toml`

This work item does not change the behaviour of the product. The contract names no product test.

## Manual checks

8. The count in the session records, as the results section states it: no mark of a file of the operator in
   the records of the thirty sessions; the text of the investigate skill in 10 of 10 konan sessions, in 10 of
   10 sessions of the runs that are not valid, and in 0 of 10 sessions of the valid plain side; no konan
   session called the onboarding skill, ran a git command, or read a file outside its working copy. who: the
   author of the change request counts with a command and writes the counts into the change request. Not
   automatic: the session records are on the computer of the operator, outside the repository.
9. The row of the false-fail table says rightly whether the agent was wrong, and the results section claims
   no more than the runs show. drafted by the agent, reviewed by an agent that is not the author, confirmed
   by the leader with the merge. Each reading that stays open is in the change request under
   `## Disagreements`. Not automatic: whether the agent was wrong, and whether a sentence claims too much,
   is a reading.
10. The usage readings file carries the reading that the leader stated. who: the engineer records it, the
    leader reads it. Not automatic: a person reads the usage panel.

# Intent: the README states the count of the whole benchmark record

Work item: #152. Approval: a person merges the change request that adds this file.

## Goal

A reader of the README finds the count of the whole benchmark record: each round, the count of its blind
runs, and each model by name.

## In scope

- Why: the README names one round, bench-v2, with 90 runs on three models. The protocol document holds four
  rounds: bench-v1, bench-v2, and two rounds on `claude-fable-5-2`. The run folders hold 240 runs on four
  models. A reader of the README cannot find that count, and a count that is stated elsewhere finds no
  line in the README that carries it.
- `README.md`, the section of the benchmark table: one paragraph. It states 240 blind investigations on
  four Claude models, 60 on each, and names each model by its name and its id. It names the four rounds
  with their counts, and it says that 6 runs of bench-v1 left no journal. It says why the table holds one
  round only.
- `eval/BENCHMARK.md`: a list of the four rounds with their dates, models, runs and journals, and the
  folders that are not in the count, each with its reason. The section of the rounds on `claude-fable-5-2`
  gets one sentence: the README counts them and gives no result of them.
- Decision: a run is one sidecar file in the folder of its round. The count holds the runs that left no
  journal, because the benchmark counts them as failed runs.
- Decision: the count holds the four rounds of the benchmark only. The method comparison is not in it: it
  compares the method on one model, 20 of its 30 runs are runs without the method, and 10 of those are not
  valid. The batch that a defect of the runner made invalid and the smoke runs are not in it.

## Out of scope

- The table of the README, its numbers, and `eval/BENCHMARK-results.md`.
- A result of the rounds on `claude-fable-5-2` in the README: they ran on one model at another effort
  level, so the protocol document keeps them out of the comparison of models.
- The method comparison in the README: the leader decides when and how the README states it.
- `docs/product.md`: it names bench-v2 for one decision on tier 3, and it states no count of the record.

## Acceptance checks

Each check proves one sentence of the goal or of the scope.

## Automatic checks

1. The folders of the four rounds hold 240 sidecar files, 60 for each of the four models, and 234 journals.
   command: `sh -c 'R="eval/runs/bench-v1 eval/runs/bench-v2 eval/runs/move-fable-5-2 eval/runs/fable-5-2-round-2"; [ "$(find $R -name "*.meta.json" | wc -l | tr -d " ")" = 240 ] && [ "$(find $R -path "*/claude-*/*-r[0-9].md" | wc -l | tr -d " ")" = 234 ] && for m in claude-fable-5 claude-opus-5 claude-sonnet-5 claude-fable-5-2; do [ "$(find $R -path "*/$m/*" -name "*.meta.json" | wc -l | tr -d " ")" = 60 ] || exit 1; done'`
2. The README states the count, the four models by name and by id, the four rounds, and the runs with no
   journal.
   command: `sh -c 'grep -q "240 blind headless investigations" README.md && grep -q "four Claude models, 60 on each: Fable 5, Opus 5, Sonnet 5 and Fable 5.2" README.md && for m in claude-fable-5 claude-opus-5 claude-sonnet-5 claude-fable-5-2; do grep -qF "\`$m\`" README.md || exit 1; done && grep -q "one round of four" README.md && grep -q "6 of its Sonnet runs left no journal" README.md'`
3. The protocol document holds the list of the four rounds with the counts of check 1, and the section of
   the rounds on `claude-fable-5-2` says that the README counts them.
   command: `sh -c 's=$(awk "/^## The rounds of the record/{f=1;next} f&&/^## /{f=0} f" eval/BENCHMARK.md); echo "$s" | grep -q "Four rounds, 240 blind investigations, four models, 60 investigations on each model" && [ "$(echo "$s" | grep -c "^| \`")" = 4 ] && echo "$s" | grep -q "| 90 | 84 |" && echo "$s" | grep -q "| 90 | 90 |" && [ "$(echo "$s" | grep -c "| 30 | 30 |")" = 2 ] && grep -q "The README counts them in the record and gives no result of them" eval/BENCHMARK.md'`
4. The quality checks and the contract checks pass.
   command: `charter-gate quality --contract charter.toml && charter-check all charter.toml`

This work item does not change the behaviour of the product. The contract names no product test.

## Manual checks

5. Each number and each name of the new paragraph of the README is the one of the run folders and of the
   protocol document, and no sentence claims more than the record holds. drafted by the agent, reviewed by
   an agent that is not the author, confirmed by the leader with the merge. Not automatic: whether a
   sentence claims too much is a reading.

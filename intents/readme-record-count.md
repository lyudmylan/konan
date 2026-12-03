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
- `README.md`, the section of the benchmark table: one paragraph. It states 240 headless investigations in
  the blind mode of the runner, on four Claude models, and names each model by its name and its id. It
  says in its second sentence that the record is no comparison of four models, and why. It names the four
  rounds with their counts, and it says that 6 runs of bench-v1 left no journal and count as failed runs.
  It points to the limits of the blind mode in the protocol document.
- `README.md`, the same section: three places that say "the first round" or "both rounds" name the round
  by its id, because the paragraph now names four rounds. The sentence on bench-v2 above the paragraph
  uses the same words for the blind mode as the paragraph.
- Decision: the count says "in the blind mode of the runner", not "blind". The runner of each round set
  the mode, and the protocol document states limits of it for each round: the names of earlier journals in
  the context of a session, and files of the operator that a session loaded.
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
   The 6 runs with no journal are runs of bench-v1 on `claude-sonnet-5`: that folder holds 24 journals.
   command: `sh -c 'R="eval/runs/bench-v1 eval/runs/bench-v2 eval/runs/move-fable-5-2 eval/runs/fable-5-2-round-2"; [ "$(find $R -name "*.meta.json" | wc -l | tr -d " ")" = 240 ] && [ "$(find $R -path "*/claude-*/*-r[0-9].md" | wc -l | tr -d " ")" = 234 ] && [ "$(find eval/runs/bench-v1/claude-sonnet-5 -name "*-r[0-9].md" | wc -l | tr -d " ")" = 24 ] && for m in claude-fable-5 claude-opus-5 claude-sonnet-5 claude-fable-5-2; do [ "$(find $R -path "*/$m/*" -name "*.meta.json" | wc -l | tr -d " ")" = 60 ] || exit 1; done'`
2. The README states the count, the four models by name and by id, that the record is no comparison of
   four models, each of the four rounds with the count of its runs, the runs with no journal, and the pointer to the
   limits of the blind mode. No place of the README says "first round", "both rounds" or "blind
   headless". The command reads the text without its line breaks.
   command: `sh -c 't=$(tr "\n" " " < README.md); echo "$t" | grep -q "240 headless investigations in the blind" && echo "$t" | grep -q "four Claude models: Fable 5, Opus 5, Sonnet 5 and Fable 5.2" && echo "$t" | grep -q "The record is no comparison" && for m in claude-fable-5 claude-opus-5 claude-sonnet-5 claude-fable-5-2; do echo "$t" | grep -qF "\`$m\`" || exit 1; done && echo "$t" | grep -q "one round of four" && echo "$t" | grep -q "bench-v1 (2026-08-19 to 2026-08-26) is 90" && echo "$t" | grep -q "bench-v2 is the 90 runs of the table" && echo "$t" | grep -q "two rounds on Fable 5.2 (2026-11-15) are 30 runs each" && echo "$t" | grep -q "6 of its Sonnet runs left no journal" && echo "$t" | grep -q "count as failed runs" && echo "$t" | grep -q "the limits of the blind mode among them" && echo "$t" | grep -q "90 headless investigations in the blind mode of the runner" && ! echo "$t" | grep -qE "first round|both rounds|blind headless"'`
3. The protocol document holds the list of the four rounds with the counts of check 1 and the folders that
   are not in the count, and the section of the rounds on `claude-fable-5-2` says that the README counts
   them.
   command: `sh -c 's=$(awk "/^## The rounds of the record/{f=1;next} f&&/^## /{f=0} f" eval/BENCHMARK.md); echo "$s" | grep -q "Four rounds, 240 headless investigations in the blind mode of the runner, four models, 60 investigations on" && echo "$s" | grep -q "KONAN_EVAL_BLIND=1" && [ "$(echo "$s" | grep -c "^| \`")" = 4 ] && echo "$s" | grep -q "| 90 | 84 |" && echo "$s" | grep -q "| 90 | 90 |" && [ "$(echo "$s" | grep -c "| 30 | 30 |")" = 2 ] && echo "$s" | grep -q "bench-v1-invalid-logs" && echo "$s" | grep -q "The method comparison: 30 runs" && echo "$s" | grep -q "smoke-78" && grep -q "The README counts them in the record and gives no result of them" eval/BENCHMARK.md'`
4. The quality checks and the contract checks pass.
   command: `charter-gate quality --contract charter.toml && charter-check all charter.toml`

This work item does not change the behaviour of the product. The contract names no product test.

## Manual checks

5. Each number and each name of the new paragraph of the README is the one of the run folders and of the
   protocol document, and no sentence claims more than the record holds. drafted by the agent, reviewed by
   an agent that is not the author, confirmed by the leader with the merge. Not automatic: whether a
   sentence claims too much is a reading.

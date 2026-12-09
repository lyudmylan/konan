# Intent: this repo moves to Charter 0.3.61

Work item: #178. Approval: a person merges the change request that adds this file.

## Goal

The repo follows Charter 0.3.61.

## In scope

- Why: with Charter 0.3.61 the verdict reads the text that a change request adds (each added line, the
  title, the text, each commit message) against the text patterns of the organization, the gate `private`.
  A hit makes the verdict not ready, and a person decides. Before, the contract checks read those patterns
  only in the files of `documents.text_checked`, and a run did pass a change with a full path of a computer
  in a scorecard. The gate is in the scripts of Charter, which the workflows fetch at the tag of the version
  line; the workflow `verdict` does not change.
- `charter.toml`: the version 0.3.61. The contract gets no new field.
- The workflows `run`, `review-intents` and `review-code` under `.github/workflows/`: the files that
  `charter-update` of 0.3.61 writes. In each of the three, the step that reads the model of a role stops with
  the error when a script of Charter fails; only a Charter with no command `model` takes the default model.
  The workflow of a run prints the reason of a start with no number in the step of the outcome. The brief of
  the reviewer of the code says how to read a changed file under `intents/` or `plans/` that has no diff
  file.
- `AGENTS.md`: the two new sentences of the template of the rules file, added by hand, as the command names
  them. The first: a move of Charter, a change of the workflows of Charter and of the version line of the
  contract only, needs no intent and no plan, and its issue is in no milestone. The second: in a planned run,
  a small point that only a change of its intent corrects is left on the intent, with the line
  `Left on the intent:`. The sentence of this repo on the old place of a plan stays.
- One change request, with the intent and the plan in it: the change has no code of the product, and the
  merge of a person is the approval of the intent. This move still has an intent and a plan, because the
  verdict of this change request runs with the scripts of 0.3.58, and because the change holds the rules
  file.

## Out of scope

- The workflows `tests`, `verdict` and `milestone` and the two templates: the command names no change of
  them.
- A new field of the contract.
- The merge with no person. The approver of the low tier stays `engineer`, `review.code_blocks` stays
  `false`, and the secret `CHARTER_MERGE_TOKEN` is not created.
- The proof of the new behaviour on a machine of the code host. The gate `private` takes effect with the
  first change request after the merge, because the verdict runs with the contract of the main branch. The
  workflow of a run proves its new lines with the first run after the merge. The stop of the answers after a
  line `For a person:` shows with the first run whose agent gives a finding to a person. A fault goes to
  Charter as a defect.

## Acceptance checks

Each check proves one sentence of the goal or of the scope.

## Automatic checks

Each command is the one of Charter 0.3.61.

1. The contract passes the contract checks.
   command: `charter-check all charter.toml`
2. The quality checks pass.
   command: `charter-gate quality --contract charter.toml`
3. The contract names the version 0.3.61.
   command: `grep -q '^version = "0\.3\.61"$' charter.toml`
4. Each generated file is the file that `charter-update` of 0.3.61 writes: a second run of the command
   finds nothing to change.
   command: `sh -c 'charter-update --check | grep -q "nothing to change"'`
5. The rules file holds the two new sentences: the command names no paragraph of the rules file as
   changed, and the two sentences are in the file.
   command: `sh -c '! charter-update --check | grep -q "changed paragraph"' && grep -qF 'A move of Charter, a change of the workflows of Charter' AGENTS.md && grep -qF 'Left on the intent:' AGENTS.md`
6. The change touches no other workflow and no template.
   command: `git diff --quiet origin/main...HEAD -- .github/workflows/tests.yml .github/workflows/verdict.yml .github/workflows/milestone.yml intents/_template.md plans/_template.md`
7. In each of the three workflows, a probe of the command `model` that fails for another reason than a
   Charter with no such command stops the step.
   command: `grep -qF 'the probe of the command model of Charter failed' .github/workflows/run.yml && grep -qF 'the probe of the command model of Charter failed' .github/workflows/review-intents.yml && grep -qF 'the probe of the command model of Charter failed' .github/workflows/review-code.yml`
8. The scripts of the version that the contract names hold the gate `private`.
   command: `sh -c 'charter-gate private --help >/dev/null'`
9. No workflow names an outside action by a tag, and the 17 lines of an outside action name a full commit
   with its version.
   command: `[ "$(cat .github/workflows/*.yml | grep -c -E 'uses: [^ ]+@v[0-9]')" = 0 ] && [ "$(cat .github/workflows/*.yml | grep -c -E 'uses: [^ ]+@[0-9a-f]{40} # v[0-9]')" = 17 ]`

This work item does not change the behaviour of the product. The contract names no product test.

## Manual checks

10. The contract of this branch passes the contract checks of Charter 0.3.58 also, because the verdict of
    this change request runs with the scripts of the version that the main branch names. who: the author of
    the change request runs `charter-check all charter.toml` of the tag `charter--v0.3.58` before the merge
    and writes the result into the change request. Not automatic: the commands of this intent are the ones
    of 0.3.61, and the older scripts are not a part of this repo.

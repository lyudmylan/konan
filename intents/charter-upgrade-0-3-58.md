# Intent: this repo moves to Charter 0.3.58

Work item: #172. Approval: a person merges the change request that adds this file.

## Goal

The repo follows Charter 0.3.58.

## In scope

- Why: with Charter 0.3.58 each agent role of the factory runs on a model that the contract can name. Before,
  each agent ran on the model of Claude Code on the machine of the code host, which no file of this repo
  names. The builds of #167 and #91 can then run on `claude-opus-5-5`, and the rounds that measure them run
  on `claude-fable-5-2` on the computer of the operator.
- `charter.toml`: the version 0.3.58. The contract gets no new field.
- Decision: the contract names no model, so the defaults of Charter apply: `claude-opus-5-5` for the planner
  and the developer of a run, `claude-sonnet-5-5` for the reviewer of intents and the reviewer of the code.
  The command `charter-update` names the four optional fields `models.planner`, `models.developer`,
  `models.intent_reviewer` and `models.code_reviewer`; a field that the scripts of 0.3.57 do not know would
  fail the verdict of this change request, which runs with the scripts of the main branch.
- The workflows `run`, `review-intents` and `review-code` under `.github/workflows/`: the files that
  `charter-update` of 0.3.58 writes. The workflow of a run passes the model of the planner to each start of
  the planner and the model of the developer to each start of the developer. Each reviewer workflow reads the
  model of its reviewer from the contract of the base branch, so a change request cannot choose the model of
  its own reviewer, and the two tries of a reviewer get the same model.
- One change request, with the intent and the plan in it: the change has no code of the product, and the
  merge of a person is the approval of the intent.

## Out of scope

- The workflows `tests`, `verdict` and `milestone`, the two templates and `AGENTS.md`: the command names no
  change of them.
- A field `models.*` in the contract.
- The merge with no person. The approver of the low tier stays `engineer`, `review.code_blocks` stays
  `false`, and the secret `CHARTER_MERGE_TOKEN` is not created.
- The proof of the models on a machine of the code host. The two reviewer workflows of this branch run on
  this change request, so the step that reads the model runs one time here. The workflow of a run proves its
  lines with the first run after the merge, whose comment names the models that it used. A fault goes to
  Charter as a defect.

## Acceptance checks

Each check proves one sentence of the goal or of the scope.

## Automatic checks

Each command is the one of Charter 0.3.58.

1. The contract passes the contract checks.
   command: `charter-check all charter.toml`
2. The quality checks pass.
   command: `charter-gate quality --contract charter.toml`
3. The contract names the version 0.3.58 and no model.
   command: `grep -q '^version = "0\.3\.58"$' charter.toml && ! grep -q '^\[models\]' charter.toml`
4. Each generated file is the file that `charter-update` of 0.3.58 writes: a second run of the command
   finds nothing to change.
   command: `sh -c 'charter-update --check | grep -q "nothing to change"'`
5. The change touches no other workflow, no template and no rules file.
   command: `git diff --quiet origin/main...HEAD -- .github/workflows/tests.yml .github/workflows/verdict.yml .github/workflows/milestone.yml AGENTS.md intents/_template.md plans/_template.md`
6. The workflow of a run passes a model to each of its three starts of an agent, and each reviewer workflow
   reads the model of its reviewer from the contract of the base branch and gives it to both tries.
   command: `[ "$(grep -c -F '${MODEL:+--model "$MODEL"}' .github/workflows/run.yml)" = 3 ] && grep -qF -- '--role intent_reviewer' .github/workflows/review-intents.yml && [ "$(grep -c -F '${{ steps.model.outputs.model }}' .github/workflows/review-intents.yml)" = 2 ] && grep -qF -- '--role code_reviewer' .github/workflows/review-code.yml && [ "$(grep -c -F '${{ steps.tier.outputs.model }}' .github/workflows/review-code.yml)" = 2 ] && grep -A1 -F -- '--role intent_reviewer' .github/workflows/review-intents.yml | grep -qF 'base-charter.toml' && grep -A1 -F -- '--role code_reviewer' .github/workflows/review-code.yml | grep -qF 'base-charter.toml'`
7. The default models are the ones of this intent.
   command: `[ "$(charter-gate model --role planner --contract charter.toml)" = claude-opus-5-5 ] && [ "$(charter-gate model --role developer --contract charter.toml)" = claude-opus-5-5 ] && [ "$(charter-gate model --role intent_reviewer --contract charter.toml)" = claude-sonnet-5-5 ] && [ "$(charter-gate model --role code_reviewer --contract charter.toml)" = claude-sonnet-5-5 ]`
8. No workflow names an outside action by a tag, and the 17 lines of an outside action name a full commit
   with its version.
   command: `[ "$(cat .github/workflows/*.yml | grep -c -E 'uses: [^ ]+@v[0-9]')" = 0 ] && [ "$(cat .github/workflows/*.yml | grep -c -E 'uses: [^ ]+@[0-9a-f]{40} # v[0-9]')" = 17 ]`

This work item does not change the behaviour of the product. The contract names no product test.

## Manual checks

9. The contract of this branch passes the contract checks of Charter 0.3.57 also, because the verdict of
   this change request runs with the scripts of the version that the main branch names. who: the author of
   the change request runs `charter-check all charter.toml` of the tag `charter--v0.3.57` before the merge
   and writes the result into the change request. Not automatic: the commands of this intent are the ones of
   0.3.58, and the older scripts are not a part of this repo.

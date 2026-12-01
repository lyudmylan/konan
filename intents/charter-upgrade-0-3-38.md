# Intent: this repo moves to Charter 0.3.38

Work item: #144. Approval: a person merges the change request that adds this file.

## Goal

The repo follows Charter 0.3.38.

## In scope

- Why: Charter 0.3.34 to 0.3.38 correct faults that the runs of this repo and of Charter showed. A run
  stops in its first step when the secret `CHARTER_RUN_TOKEN` has no value, so no agent works for a result
  that cannot be published. The intent of a planner must hold each heading of the template; after a fault of
  form the planner works one more time, and a second fault stops the run before the developer works. The
  brief of the planner names the paths that are closed to a run. The verdict asks the code host again after
  a server error, and its check holds the message of the collector when no verdict was written.
- `charter.toml`: the version 0.3.38. The contract gets no new field.
- `.github/workflows/run.yml` and `.github/workflows/verdict.yml`: the files that `charter-update` of 0.3.38
  writes.
- One change request, with the intent and the plan in it: the change has no code of the product, and the
  merge of a person is the approval of the intent.

## Out of scope

- The other four workflows and the two templates: the command names them as the same.
- `AGENTS.md`: the command names no changed paragraph of the rules file.
- The merge with no person. The approver of the low tier stays `engineer`, `review.code_blocks` stays
  `false`, and the secret `CHARTER_MERGE_TOKEN` is not created.
- The proof that the new steps work on a machine of the code host. The verdict of this change request runs
  with the workflow and the contract of the main branch, and no run starts in this work item. The proof comes
  with the first change request and the first run after the merge. A fault goes to Charter as a defect.

## Acceptance checks

Each check proves one sentence of the goal or of the scope.

## Automatic checks

Each command is the one of Charter 0.3.38.

1. The contract passes the contract checks.
   command: `charter-check all charter.toml`
2. The quality checks pass.
   command: `charter-gate quality --contract charter.toml`
3. The contract names the version 0.3.38.
   command: `grep -q '^version = "0\.3\.38"$' charter.toml`
4. Each generated file is the file that `charter-update` of 0.3.38 writes: a second run of the command
   finds nothing to change.
   command: `sh -c 'charter-update --check | grep -q "nothing to change"'`
5. The workflow of a run holds the stop for a secret with no value, the read of the form of the intent, the
   second try of the planner, and the settings in the brief of the planner. The workflow of the verdict
   holds the message of the collector.
   command: `grep -q 'RUN_TOKEN_SET' .github/workflows/run.yml && grep -q 'charter_run.py" form --root' .github/workflows/run.yml && grep -q 'planner-again-brief.md' .github/workflows/run.yml && grep -qF 'settings.json" --out "$RUN/planner-brief.md"' .github/workflows/run.yml && grep -q 'TEXT=collect.txt' .github/workflows/verdict.yml`

This work item does not change the behaviour of the product. The contract names no product test.

## Manual checks

6. The contract of this branch passes the contract checks of Charter 0.3.33 also, because the verdict of
   this change request runs with the scripts of the version that the main branch names. who: the author of
   the change request runs `charter-check all charter.toml` of the tag `charter--v0.3.33` before the merge
   and writes the result into the change request. Not automatic: the commands of this intent are the ones of
   0.3.38, and the older scripts are not a part of this repo.

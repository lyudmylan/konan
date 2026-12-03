# Intent: this repo moves to Charter 0.3.40

Work item: #150. Approval: a person merges the change request that adds this file.

## Goal

The repo follows Charter 0.3.40.

## In scope

- Why: Charter 0.3.39 and 0.3.40 correct faults that the runs of Charter and of its repos showed. The agent
  of a run gets no file of the commands of the runner, so a quality command of the contract that writes the
  summary of a step does not fail in the sandbox of a run. A start of a run by hand with no number ends with
  a clear reason. A probe of the reviewer of the code that fails says so in the log, and the denied commands
  of its first read are printed. The verdict says when the small points got no answer because a reviewer is
  at the limit of its rounds. The reviewers give no finding on the form of the template of an intent.
- `charter.toml`: the version 0.3.40. The contract gets no new field.
- `.github/workflows/run.yml`, `.github/workflows/review-code.yml` and
  `.github/workflows/review-intents.yml`: the files that `charter-update` of 0.3.40 writes. The workflow of
  the intent reviewer changes in one comment only.
- One change request, with the intent and the plan in it: the change has no code of the product, and the
  merge of a person is the approval of the intent.

## Out of scope

- The other three workflows and the two templates: the command names them as the same.
- `AGENTS.md`: the command names no changed paragraph of the rules file.
- The merge with no person. The approver of the low tier stays `engineer`, `review.code_blocks` stays
  `false`, and the secret `CHARTER_MERGE_TOKEN` is not created.
- The proof that the new steps work on a machine of the code host. The verdict of this change request runs
  with the workflow and the contract of the main branch, and no run starts in this work item. The two
  reviewer workflows of this branch do run on this change request, so their new lines run one time here. The
  proof of the workflow of a run comes with the first run after the merge. A fault goes to Charter as a
  defect.

## Acceptance checks

Each check proves one sentence of the goal or of the scope.

## Automatic checks

Each command is the one of Charter 0.3.40.

1. The contract passes the contract checks.
   command: `charter-check all charter.toml`
2. The quality checks pass.
   command: `charter-gate quality --contract charter.toml`
3. The contract names the version 0.3.40.
   command: `grep -q '^version = "0\.3\.40"$' charter.toml`
4. Each generated file is the file that `charter-update` of 0.3.40 writes: a second run of the command
   finds nothing to change.
   command: `sh -c 'charter-update --check | grep -q "nothing to change"'`
5. The workflow of a run starts each of its three agents without the files of the commands of the runner,
   it holds the job for a start by hand with no number, and that start does not reach the job of a run. The
   workflow of the reviewer of the code prints the denied commands of the first read and says when a probe
   gave no answer.
   command: `[ "$(grep -c 'env -u GITHUB_STEP_SUMMARY -u GITHUB_OUTPUT -u GITHUB_ENV -u GITHUB_PATH -u GITHUB_STATE' .github/workflows/run.yml)" = 3 ] && grep -q '^  no_number:$' .github/workflows/run.yml && grep -qF "inputs.change_request == '' && inputs.issue != ''" .github/workflows/run.yml && grep -qF 'first-record.json" || true' .github/workflows/review-code.yml && [ "$(grep -c 'of Charter gave no answer' .github/workflows/review-code.yml)" = 4 ]`

This work item does not change the behaviour of the product. The contract names no product test.

## Manual checks

6. The contract of this branch passes the contract checks of Charter 0.3.38 also, because the verdict of
   this change request runs with the scripts of the version that the main branch names. who: the author of
   the change request runs `charter-check all charter.toml` of the tag `charter--v0.3.38` before the merge
   and writes the result into the change request. Not automatic: the commands of this intent are the ones of
   0.3.40, and the older scripts are not a part of this repo.

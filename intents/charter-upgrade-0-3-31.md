# Intent: this repo moves to Charter 0.3.31

Work item: #137. Approval: a person merges the change request that adds this file.

## Goal

The repo follows Charter 0.3.31, and the reviewer of the code gets one diff file for each changed file.

## In scope

- Why: Charter 0.3.30 and 0.3.31 correct two faults that the first planned run of this repo met. The answer
  of a run ended as blocked when its planner gave no whole intent; now it keeps the intent of the change
  request and goes on. The intent reviewer read the path of a test with a comma after it as a file that is
  not in the repo; now it reads the path. The two corrections are in the scripts of Charter, which the
  workflows fetch at the version that the contract names.
- `charter.toml`: the version 0.3.31. The contract gets no new field.
- `.github/workflows/review-code.yml`: the file that `charter-update` of 0.3.31 writes. The reviewer of the
  code gets one diff file for each changed file, with a list of them. When the first report names changed
  files in the line `Files not read:`, the same run starts one second read for those files.
- One change request, with the intent and the plan in it: the change has no code of the product, and the
  merge of a person is the approval of the intent.

## Out of scope

- `AGENTS.md`: Charter 0.3.30 and 0.3.31 add no rule to the rules file, and the command names none.
- The other workflows and the two templates: the command names them as the same.
- The field `checks.test_paths` of the contract. It comes in its own change request.
- The merge with no person. The approver of the low tier stays `engineer`, `review.code_blocks` stays
  `false`, and the secret `CHARTER_MERGE_TOKEN` is not created.
- The proof that the two corrected faults are gone. No change request of this repo is blocked now, so the
  proof comes with the planned runs after the merge. A fault that comes back goes to Charter as a defect.

## Acceptance checks

## Automatic checks

Each command is the one of Charter 0.3.31.

1. The contract passes the contract checks.
   command: `charter-check all charter.toml`
2. The quality checks pass.
   command: `charter-gate quality --contract charter.toml`
3. The contract names the version 0.3.31.
   command: `grep -q '^version = "0\.3\.31"$' charter.toml`
4. Each generated file is the file that `charter-update` of 0.3.31 writes: a second run of the command
   finds nothing to change.
   command: `sh -c 'charter-update --check | grep -q "nothing to change"'`
5. The workflow of the code review gives the diff of each changed file to the reviewer, and it holds the
   second read.
   command: `grep -q 'charter_review.py" diffs --base' .github/workflows/review-code.yml && grep -q 'review/diff/index.md' .github/workflows/review-code.yml && grep -q 'steps.first.outputs.second' .github/workflows/review-code.yml`

This work item does not change the behaviour of the product. The contract names no product test.

## Manual checks

6. The code review of this change request runs with the new workflow: the log of its job `review-code`
   holds the step "Give the diff of each changed file to the reviewer" with no failure, and the posted
   report ends with the lines `Files not read:` and `Highest open severity:`. who: the author of the change
   request reads the log of the job and the report before the merge. Not automatic: the job works with the
   model on a machine of the code host, and no command of this repo starts it.

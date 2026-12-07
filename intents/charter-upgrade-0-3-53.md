# Intent: this repo moves to Charter 0.3.53

Work item: #162. Approval: a person merges the change request that adds this file.

## Goal

The repo follows Charter 0.3.53.

## In scope

- Why: Charter 0.3.50, 0.3.52 and 0.3.53 correct faults that the runs and the reviews of Charter and of
  its repos showed. The reviewer of the code judges a removed test file. The briefs of a run say that a
  changed file that the plan does not name goes into the plan. At the limit of the review rounds, a start
  of the workflow of a run by hand with the number of the change request runs one more answer of the
  agent, so a correction stays a commit of a run. The reviewer of the code finds the test files to judge
  in its list of files. The reviewer of the code judges each line of a dropped finding against the head
  commit, and the planner of an answer writes no line for a finding that the developer corrects.
- `charter.toml`: the version 0.3.53. The contract gets no new field.
- The command `charter-update` of 0.3.53 changes this one line. It names each workflow and each template
  as the same: no workflow changed since 0.3.48. The new behaviour is in the scripts of Charter that the
  workflows fetch at the tag.
- One change request, with the intent and the plan in it: the change has no code of the product, and the
  merge of a person is the approval of the intent.

## Out of scope

- The six workflows, the two templates and `AGENTS.md`: the command names no change of them.
- The merge with no person. The approver of the low tier stays `engineer`, `review.code_blocks` stays
  `false`, and the secret `CHARTER_MERGE_TOKEN` is not created.
- The proof that the new behaviour works on a machine of the code host. The verdict of this change request
  runs with the contract of the main branch. The proof comes with the first run and the first review
  after the merge. A fault goes to Charter as a defect.

## Acceptance checks

Each check proves one sentence of the goal or of the scope.

## Automatic checks

Each command is the one of Charter 0.3.53.

1. The contract passes the contract checks.
   command: `charter-check all charter.toml`
2. The quality checks pass.
   command: `charter-gate quality --contract charter.toml`
3. The contract names the version 0.3.53.
   command: `grep -q '^version = "0\.3\.53"$' charter.toml`
4. Each generated file is the file that `charter-update` of 0.3.53 writes: a second run of the command
   finds nothing to change.
   command: `sh -c 'charter-update --check | grep -q "nothing to change"'`
5. The change touches the contract, the intent and the plan, and no workflow.
   command: `git diff --quiet origin/main...HEAD -- .github AGENTS.md intents/_template.md plans/_template.md`

This work item does not change the behaviour of the product. The contract names no product test.

## Manual checks

6. The contract of this branch passes the contract checks of Charter 0.3.48 also, because the verdict of
   this change request runs with the scripts of the version that the main branch names. who: the author of
   the change request runs `charter-check all charter.toml` of the tag `charter--v0.3.48` before the merge
   and writes the result into the change request. Not automatic: the commands of this intent are the ones of
   0.3.53, and the older scripts are not a part of this repo.

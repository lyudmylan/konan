# Intent: this repo moves to Charter 0.3.48

Work item: #154. Approval: a person merges the change request that adds this file.

## Goal

The repo follows Charter 0.3.48.

## In scope

- Why: Charter 0.3.45 and 0.3.48 correct faults that the runs of Charter and of its repos showed, and they
  add the record of a release. A verdict that waits for the tests or for a reviewer shows a check in progress
  and no red mark. The evidence record names its commit, so a late verdict of an earlier commit does not
  write over the record of the head commit. An answer of an agent of a run always gives a commit, and it
  reads the failed gate of the documents. A start of a run by hand with a text that is no number ends with a
  clear reason. The printed line of a denied command of a reviewer has a limit of 200 characters. The
  workflow of a milestone writes the scope of the release into the description of the milestone. When no
  work item of a milestone is open, it tests the main branch and writes the record of the release on a draft
  release page. A person publishes the page, and that makes the tag.
- `charter.toml`: the version 0.3.48. The contract gets no new field.
- The six workflows under `.github/workflows/`: the files that `charter-update` of 0.3.48 writes.
- Each outside action of a workflow is named by its full commit, with the version in a comment. The command
  writes this for the actions of Charter. The action of the toolchain of this repo, the setup of uv, stands
  in the block that the command keeps, so this change request writes its commit by hand: the commit of the
  tag `v5`, which is the version 5.4.2.
- The workflow of a milestone gets two permissions. The whole workflow can read change requests, because the
  scope of the release names the change request that closed an issue. Its new job `record` alone can write
  the contents of the repo, because the code host asks for that permission for a draft release page. That job
  runs no agent and no file of the product. The workflow holds no command that makes a tag, that pushes, or
  that publishes a release: the script of Charter writes a draft page, and a tag comes only when a person
  publishes that page.
- One change request, with the intent and the plan in it: the change has no code of the product, and the
  merge of a person is the approval of the intent.

## Out of scope

- The two templates: the command names them as the same.
- `AGENTS.md`: the command names no changed paragraph of the rules file.
- The merge with no person. The approver of the low tier stays `engineer`, `review.code_blocks` stays
  `false`, and the secret `CHARTER_MERGE_TOKEN` is not created. So the new rules of Charter 0.3.45 for the
  merge by the verdict change nothing in this repo.
- A release of a milestone. No milestone of this repo is started, so the new jobs `test` and `record` do not
  run in this work item.
- The proof that the new steps work on a machine of the code host. The verdict of this change request runs
  with the workflow and the contract of the main branch, and no run and no milestone starts in this work
  item. The workflow of the tests and the two reviewer workflows of this branch do run on this change
  request, so their new lines and their pinned actions run one time here. The proof of the workflow of the
  verdict comes with the first change request after the merge. The proof of the workflow of a run and of the
  workflow of a milestone comes with the first run and the first milestone after the merge. That the script
  of Charter writes a draft page and no tag is the behaviour of Charter 0.3.48, and its proof in this repo
  comes with the first release of a milestone. A fault goes to Charter as a defect.

## Acceptance checks

Each check proves one sentence of the goal or of the scope.

## Automatic checks

Each command is the one of Charter 0.3.48.

1. The contract passes the contract checks.
   command: `charter-check all charter.toml`
2. The quality checks pass.
   command: `charter-gate quality --contract charter.toml`
3. The contract names the version 0.3.48.
   command: `grep -q '^version = "0\.3\.48"$' charter.toml`
4. Each generated file is the file that `charter-update` of 0.3.48 writes: a second run of the command
   finds nothing to change.
   command: `sh -c 'charter-update --check | grep -q "nothing to change"'`
5. No workflow names an outside action by a tag, and the 16 lines of an outside action name a full commit
   with its version.
   command: `[ "$(cat .github/workflows/*.yml | grep -c -E 'uses: [^ ]+@v[0-9]')" = 0 ] && [ "$(cat .github/workflows/*.yml | grep -c -E 'uses: [^ ]+@[0-9a-f]{40} # v[0-9]')" = 16 ]`
6. The workflow of a milestone holds the job of the record, and that job alone can write the contents of the
   repo. The permission to read change requests stands in two places: for the whole workflow and for the job
   of the record. The workflow holds no command that makes a tag, that pushes, or that publishes a release.
   The workflow of the tests accepts the call of the workflow of a milestone.
   command: `grep -q '^  record:$' .github/workflows/milestone.yml && [ "$(grep -c 'contents: write' .github/workflows/milestone.yml)" = 1 ] && [ "$(grep -c 'pull-requests: read' .github/workflows/milestone.yml)" = 2 ] && [ "$(grep -c -E 'git tag|git push|gh release|tag_name' .github/workflows/milestone.yml)" = 0 ] && grep -q '^  workflow_call:$' .github/workflows/tests.yml`
7. The workflow of the verdict knows the state of a check that waits. The workflow of a run passes the fault
   of the gate of the documents to the brief of an answer, and it ends a start that names no number. The
   workflow of the reviewer of the code limits the printed line of a denied command.
   command: `grep -qF 'status=in_progress' .github/workflows/verdict.yml && grep -qF 'KIND+=(--documents)' .github/workflows/run.yml && grep -qF 'the start names no number of an issue' .github/workflows/run.yml && grep -qF 'tojson | .[0:200]' .github/workflows/review-code.yml`

This work item does not change the behaviour of the product. The contract names no product test.

## Manual checks

8. The contract of this branch passes the contract checks of Charter 0.3.40 also, because the verdict of
   this change request runs with the scripts of the version that the main branch names. who: the author of
   the change request runs `charter-check all charter.toml` of the tag `charter--v0.3.40` before the merge
   and writes the result into the change request. Not automatic: the commands of this intent are the ones of
   0.3.48, and the older scripts are not a part of this repo.
9. Each of the four commits of an outside action is the commit of the tag that its comment names, in the
   repo of that action. who: the author of the change request asks the code host for the commit of each tag
   before the merge and writes the four results into the change request. Not automatic: a tag can move, so
   the answer of the code host is a reading at one moment and no stable check of this repo.

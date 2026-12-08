# Intent: this repo moves to Charter 0.3.57

Work item: #165. Approval: a person merges the change request that adds this file.

## Goal

The repo follows Charter 0.3.57.

## In scope

- Why: Charter 0.3.54 to 0.3.57 correct faults that the runs and the reviews of Charter and of its repos
  showed. A reviewer of intents whose report was not posted stopped a run with no report: with 0.3.54, the
  file that a script gives to the reviewer holds no line that starts as an answer and is none; with 0.3.55,
  the workflow `review-intents` starts the reviewer one more time in the same run when the first report is
  not complete, or when the first final answer holds no report. One second try at most: a second report
  that is not complete is not posted, and the run fails, as before. With 0.3.57, the log of that workflow
  says when a second try left no report, and it prints the code of the command `close` when that command
  cannot run; the reviewer of the code found these two faults of the log on the change request of this
  work item. 0.3.57 also changes the merge by the verdict and the brief of the planner of a run.
- `charter.toml`: the version 0.3.57. The contract gets no new field.
- The workflows `review-intents`, `review-code` and `verdict` under `.github/workflows/`: the files that
  `charter-update` of 0.3.57 writes.
- The second try of the reviewer of intents has the limits of the first try: the same limit of turns, the
  same permission mode, the same closed list of tools, and the same list of denied tools. That list holds
  no tool that writes a file and no command that writes to the code host, so the second try posts nothing;
  a later step of the workflow posts the report.
- The second step of each reviewer workflow starts also when the first run of the reviewer ended as failed,
  and not after a cancel of the workflow.
- The step of the merge of the workflow `verdict` tries the merge up to four times, and each try names the
  commit that the verdict read. In this repo the step merges nothing: no tier has the approver `agent`, and
  the secret `CHARTER_MERGE_TOKEN` is not set, so the step ends before the merge.
- The new step of the workflow `review-intents` names its outside action by the full commit, with the
  version in a comment, as each other step does. The command writes this.
- One change request, with the intent and the plan in it: the change has no code of the product, and the
  merge of a person is the approval of the intent.

## Out of scope

- The workflows `tests`, `run` and `milestone`, the two templates and `AGENTS.md`: the command names no
  change of them.
- The merge with no person. The approver of the low tier stays `engineer`, `review.code_blocks` stays
  `false`, and the secret `CHARTER_MERGE_TOKEN` is not created.
- The proof that the new lines work on a machine of the code host. The two reviewer workflows of this
  branch run on this change request, so their new lines run one time here. The second try itself starts
  only when a first report is not complete, so its proof comes with the first such report. The verdict of
  this change request runs with the workflow and the contract of the main branch, so the new lines of the
  workflow `verdict` run first on the change request after the merge. A fault goes to Charter as a defect.

## Acceptance checks

Each check proves one sentence of the goal or of the scope.

## Automatic checks

Each command is the one of Charter 0.3.57.

1. The contract passes the contract checks.
   command: `charter-check all charter.toml`
2. The quality checks pass.
   command: `charter-gate quality --contract charter.toml`
3. The contract names the version 0.3.57.
   command: `grep -q '^version = "0\.3\.57"$' charter.toml`
4. Each generated file is the file that `charter-update` of 0.3.57 writes: a second run of the command
   finds nothing to change.
   command: `sh -c 'charter-update --check | grep -q "nothing to change"'`
5. The change touches no other workflow, no template and no rules file.
   command: `git diff --quiet origin/main...HEAD -- .github/workflows/tests.yml .github/workflows/run.yml .github/workflows/milestone.yml AGENTS.md intents/_template.md plans/_template.md`
6. The workflow of the reviewer of intents holds the step that reads the first report and the two new log
   lines, the second step of each reviewer workflow starts also after a first run that ended as failed, and
   the step of the merge of the verdict tries four times and names the commit that the verdict read. No tier
   of the contract has the approver `agent`.
   command: `grep -qF 'Check the report of the first try' .github/workflows/review-intents.yml && grep -qF 'the second try of the reviewer left no record' .github/workflows/review-intents.yml && grep -qF 'the command close ended with the code' .github/workflows/review-intents.yml && grep -qF '!cancelled() && steps.first.outputs.second' .github/workflows/review-intents.yml && grep -qF '!cancelled() && steps.first.outputs.second' .github/workflows/review-code.yml && grep -qF '[ "$TRY" -ge 4 ]' .github/workflows/verdict.yml && grep -qF -- '--match-head-commit "$PR_SHA"' .github/workflows/verdict.yml && ! grep -q '^approver = "agent"' charter.toml`
7. The two tries of the reviewer of intents have the same limits: the workflow holds two lines of each of
   the four flags, and the two lines of a flag are the same line.
   command: `for f in max-turns permission-mode allowedTools disallowedTools; do [ "$(grep -c -F -- "--$f" .github/workflows/review-intents.yml)" = 2 ] && [ "$(grep -F -- "--$f" .github/workflows/review-intents.yml | sort -u | grep -c .)" = 1 ] || exit 1; done`
8. The closed list of tools of each try holds no tool that writes a file and no command that writes to the
   code host.
   command: `[ "$(grep -F -- '--allowedTools' .github/workflows/review-intents.yml | grep -c -E 'Write|Edit|gh pr comment|gh pr edit|gh pr review|gh issue comment|gh api')" = 0 ]`
9. No workflow names an outside action by a tag, and the 17 lines of an outside action name a full commit
   with its version.
   command: `[ "$(cat .github/workflows/*.yml | grep -c -E 'uses: [^ ]+@v[0-9]')" = 0 ] && [ "$(cat .github/workflows/*.yml | grep -c -E 'uses: [^ ]+@[0-9a-f]{40} # v[0-9]')" = 17 ]`

This work item does not change the behaviour of the product. The contract names no product test.

## Manual checks

10. The contract of this branch passes the contract checks of Charter 0.3.53 also, because the verdict of
    this change request runs with the scripts of the version that the main branch names. who: the author of
    the change request runs `charter-check all charter.toml` of the tag `charter--v0.3.53` before the merge
    and writes the result into the change request. Not automatic: the commands of this intent are the ones of
    0.3.57, and the older scripts are not a part of this repo.

# Intent: this repo moves to Charter 0.3.33

Work item: #140. Approval: a person merges the change request that adds this file.

## Goal

The repo follows Charter 0.3.33, and the gate counts the three test files of this repo as tests.

## In scope

- Why: Charter 0.3.32 and 0.3.33 correct the points that the first planned runs of this repo showed. The
  default test paths of the gate hold `**/tests.py`, so a change that removes one of the three test files of
  this repo, or deletes a line of one, goes to a person. A posted reviewer report starts at its marker line,
  also when the reviewer wrote a sentence with a marker before the report. A small point on the intent of a
  planned run is dropped with a reason, and it is not moved to a later run.
- `charter.toml`: the version 0.3.33. The contract gets no new field.
- `.github/workflows/review-intents.yml` and `.github/workflows/review-code.yml`: the files that
  `charter-update` of 0.3.33 writes. The step that posts the report takes the text from the marker line that
  a line `Commit:` follows.
- `intents/_template.md`: the file that the command writes. It has one new sentence under "Acceptance
  checks".
- One change request, with the intent and the plan in it: the change has no code of the product, and the
  merge of a person is the approval of the intent.

## Out of scope

- The field `checks.test_paths` of the contract. An earlier intent planned it for its own change request.
  With the default test paths of 0.3.33 the repo does not need it, so the contract does not get it.
- `AGENTS.md`: the command names no changed paragraph of the rules file.
- The other workflows and the template of a plan: the command names them as the same.
- The merge with no person. The approver of the low tier stays `engineer`, `review.code_blocks` stays
  `false`, and the secret `CHARTER_MERGE_TOKEN` is not created.
- The proof of the other corrections of the two versions. It comes with the planned runs after the merge. A
  fault that comes back goes to Charter as a defect.

## Acceptance checks

Each check proves one sentence of the goal or of the scope.

## Automatic checks

Each command is the one of Charter 0.3.33.

1. The contract passes the contract checks.
   command: `charter-check all charter.toml`
2. The quality checks pass.
   command: `charter-gate quality --contract charter.toml`
3. The contract names the version 0.3.33, and it holds no field of test paths.
   command: `grep -q '^version = "0\.3\.33"$' charter.toml && ! grep -q 'test_paths' charter.toml`
4. Each generated file is the file that `charter-update` of 0.3.33 writes: a second run of the command
   finds nothing to change.
   command: `sh -c 'charter-update --check | grep -q "nothing to change"'`
5. The two reviewer workflows post a report from the marker line that a line `Commit:` follows.
   command: `grep -q 'charter-intent-review -->. .{ l\[NR\]' .github/workflows/review-intents.yml && grep -q 'charter-code-review -->. .{ l\[NR\]' .github/workflows/review-code.yml`

This work item does not change the behaviour of the product. The contract names no product test.

## Manual checks

6. The gate of 0.3.33 counts `eval/tests.py`, `hooks/tests.py` and `scripts/tests.py` as tests: the
   function of the scripts that matches a path against the default test paths answers true for each of the
   three files, and false for `eval/score.py`. who: the author of the change request runs the function of the
   scripts of the tag `charter--v0.3.33` before the merge and writes the output into the change request.
   Not automatic: the scripts have no command that prints this answer.
7. The reviews of this change request run with the two new workflows: each job posts a report that starts
   with its marker line. who: the author of the change request reads the two reports before the merge.
   Not automatic: the jobs work with the model on a machine of the code host, and no command of this repo
   starts them.

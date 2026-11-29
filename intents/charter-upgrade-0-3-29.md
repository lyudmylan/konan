# Intent: this repo moves to Charter 0.3.29

Work item: #131. Approval: a person merges the change request that adds this file.

## Goal

The repo follows Charter 0.3.29: the leader starts the work items of a milestone with one start of a
workflow, and a run of an agent plans and builds a work item whose issue names no intent.

## In scope

- Why: with Charter 0.3.21 a person writes the intent of each work item and starts each run. Charter 0.3.29
  moves the approval of the leader to the title of the issue, its "done" line: a planner agent writes the
  intent from that title, a developer agent builds to it, and the workflow `milestone` starts the work items
  of a milestone one at a time.
- `charter.toml`: the version 0.3.29. The contract gets no new field.
- `.github/workflows/review-intents.yml`, `.github/workflows/review-code.yml` and
  `.github/workflows/run.yml`: the files that `charter-update` of 0.3.29 writes. The block of the toolchain
  in `run.yml` stays as it is.
- `.github/workflows/milestone.yml`: new, as the command writes it.
- `AGENTS.md`, by hand, because the command changes no file that holds content of this repo:
  - Section "Charter", the rules that 0.3.29 adds: the plan of a milestone is the milestone of the tracker
    and the title of an issue is its "done" line `[tools.issue_tracker]`; the intent of a planned run takes
    the tier of the other files of its change request; for an issue that names no intent, the planner of a
    run writes the intent; the intent reviewer answers a closed list of questions, and each small point is
    corrected, dropped, or moved one time.
  - Section "Workflow", the point on a run of an agent: the two ways to start a run, and the planner.
- One change request, with the intent and the plan in it: the change has no code of the product, and the
  merge of a person is the approval of the intent.

## Out of scope

- The field `checks.test_paths` of the contract. The three test files of this repo (`eval/tests.py`,
  `hooks/tests.py`, `scripts/tests.py`) are under no default pattern of that field, so the field is needed
  before a merge with no person. It comes in its own change request after this one: the verdict of the main
  branch runs with the scripts of 0.3.21 until this merge, and those scripts refuse a field that they do not
  know.
- The merge with no person. The approver of the low tier stays `engineer`, `review.code_blocks` stays
  `false`, and the secret `CHARTER_MERGE_TOKEN` is not created.
- The first milestone: its issues, their titles, and its start.
- The workflows `tests` and `verdict` and the two templates: the command names them as the same.
- The secrets of a run. The three that the workflows read exist in this repo.

## Acceptance checks

## Automatic checks

Each command is the one of Charter 0.3.29.

1. The contract passes the contract checks.
   command: `charter-check all charter.toml`
2. The quality checks pass.
   command: `charter-gate quality --contract charter.toml`
3. The contract names the version 0.3.29.
   command: `grep -q '^version = "0\.3\.29"$' charter.toml`
4. Each generated file is the file that `charter-update` of 0.3.29 writes: a second run of the command
   finds nothing to change.
   command: `sh -c 'charter-update --check | grep -q "nothing to change"'`
5. The workflow of a milestone is in the repo.
   command: `test -f .github/workflows/milestone.yml`
6. The rules file holds the rules that 0.3.29 adds: the new rule with its identifier, the tier of the intent
   of a planned run, the planner, the small points, and the start of a run by the workflow `milestone`.
   command: `grep -q '\[tools.issue_tracker\]' AGENTS.md && grep -q 'The intent of a planned run takes the tier' AGENTS.md && grep -q 'the planner of a run writes the intent' AGENTS.md && grep -q 'each small point' AGENTS.md && grep -q 'the workflow .milestone. starts it' AGENTS.md`

This work item does not change the behaviour of the product. The contract names no product test.

## Manual checks

7. After the merge, the code host lists the workflow `milestone` among the workflows of the repo, with the
   button that starts it by hand. who: the leader. Not automatic: the code host shows the button only when
   the file is on the main branch.
8. The first run on an issue that names no intent, after the merge, plans and builds it: the run writes
   `intents/work-item-<number>.md` from the title of the issue, and its one change request holds that
   intent, the plan and the change, with a text that begins with `Done: <title>`. who: the engineer reads
   the change request of that run. Not automatic: such a run works with the model on a machine of the code
   host, and the workflow that starts it exists there only after this merge. If that run fails at this
   point, the failure goes to Charter as a defect of the generated workflow.

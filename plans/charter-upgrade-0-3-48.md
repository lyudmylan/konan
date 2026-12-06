# Plan: this repo moves to Charter 0.3.48 (#154)

Intent: `intents/charter-upgrade-0-3-48.md`, checks 1 to 7 (automatic). The author of the change request
does the manual checks 8 and 9 before the merge.
The intent, the plan, and the change are in one change request; the merge of the leader approves the three.

## Steps

1. Run `charter-update --check` of Charter 0.3.48 in the root of the repo, and read its lines.
2. Run `charter-update`. Its output: the six workflows are updated, the two templates are the same, and the
   version line of the contract moves. It names no new optional field and no changed paragraph of the rules
   file.
3. In the block of the toolchain of this repo, name the setup of uv by the commit of its tag `v5`, with the
   version in a comment. The block stands in the workflow of the tests (two places) and in the workflow of a
   run (one place). Run `charter-update --check` again: the command keeps the block and finds nothing to
   change.
4. Run the commands of checks 1 to 7 with the scripts of Charter 0.3.48.
5. Run `charter-check all charter.toml` with the scripts of Charter 0.3.40 (check 8).
6. Ask the code host for the commit of the tag of each outside action (check 9).

## Files

- `charter.toml`
- `.github/workflows/milestone.yml`
- `.github/workflows/review-code.yml`
- `.github/workflows/review-intents.yml`
- `.github/workflows/run.yml`
- `.github/workflows/tests.yml`
- `.github/workflows/verdict.yml`
- `intents/charter-upgrade-0-3-48.md`
- `plans/charter-upgrade-0-3-48.md`

## Tests

- None: the change holds no code of the product. Checks 1 to 7 are commands.

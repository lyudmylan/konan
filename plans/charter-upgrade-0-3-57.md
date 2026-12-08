# Plan: this repo moves to Charter 0.3.57 (#165)

Intent: `intents/charter-upgrade-0-3-57.md`, checks 1 to 9 (automatic). The author of the change request
does the manual check 10 before the merge.
The intent, the plan, and the change are in one change request; the merge of the leader approves the three.

## Steps

1. Run `charter-update --check` of the tag `charter--v0.3.57` in the root of the repo, and read its lines.
2. Run `charter-update`. Its output: the workflows `review-intents`, `review-code` and `verdict` are updated
   against the main branch, the three other workflows and the two templates are the same, and the version
   line of the contract moves. It names no new optional field and no changed paragraph of the rules file.
3. Run the commands of checks 1 to 9 with the scripts of Charter 0.3.57.
4. Run `charter-check all charter.toml` with the scripts of the tag `charter--v0.3.53` (check 10), and write
   the result into the change request.

## Files

- `charter.toml`
- `.github/workflows/review-intents.yml`
- `.github/workflows/review-code.yml`
- `.github/workflows/verdict.yml`
- `intents/charter-upgrade-0-3-57.md`
- `plans/charter-upgrade-0-3-57.md`

## Tests

No new test: the change holds no code of the product. Checks 1 to 9 are commands.

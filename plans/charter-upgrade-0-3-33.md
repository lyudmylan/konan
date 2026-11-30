# Plan: this repo moves to Charter 0.3.33 (#140)

Intent: `intents/charter-upgrade-0-3-33.md`, checks 1 to 5 (automatic). The author of the change request
does the manual checks 6 and 7 before the merge.
The intent, the plan, and the change are in one change request; the merge of the leader approves the three.

## Steps

1. Run `charter-update --check` of Charter 0.3.33 in the root of the repo, and read its lines.
2. Run `charter-update`. Its output: the two reviewer workflows and the template of an intent are updated,
   the other three workflows and the template of a plan are the same, and the version line of the contract
   moves. It names no new optional field and no changed paragraph of the rules file.
3. Run the commands of checks 1 to 5 with the scripts of Charter 0.3.33.
4. Run the function of the scripts that matches a path against the default test paths, on the three test
   files (check 6).
5. After the push, read the two reviewer reports of this change request (check 7).

## Files

- `charter.toml`
- `.github/workflows/review-intents.yml`
- `.github/workflows/review-code.yml`
- `intents/_template.md`
- `intents/charter-upgrade-0-3-33.md`
- `plans/charter-upgrade-0-3-33.md`

## Tests

- None: the change holds no code of the product. Checks 1 to 5 are commands.

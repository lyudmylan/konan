# Plan: this repo moves to Charter 0.3.40 (#150)

Intent: `intents/charter-upgrade-0-3-40.md`, checks 1 to 5 (automatic). The author of the change request
does the manual check 6 before the merge.
The intent, the plan, and the change are in one change request; the merge of the leader approves the three.

## Steps

1. Run `charter-update --check` of Charter 0.3.40 in the root of the repo, and read its lines.
2. Run `charter-update`. Its output: the workflow of a run, the workflow of the reviewer of the code and the
   workflow of the intent reviewer are updated, the other three workflows and the two templates are the
   same, and the version line of the contract moves. It names no new optional field and no changed paragraph
   of the rules file.
3. Run the commands of checks 1 to 5 with the scripts of Charter 0.3.40.
4. Run `charter-check all charter.toml` with the scripts of Charter 0.3.38 (check 6).

## Files

- `charter.toml`
- `.github/workflows/run.yml`
- `.github/workflows/review-code.yml`
- `.github/workflows/review-intents.yml`
- `intents/charter-upgrade-0-3-40.md`
- `plans/charter-upgrade-0-3-40.md`

## Tests

- None: the change holds no code of the product. Checks 1 to 5 are commands.

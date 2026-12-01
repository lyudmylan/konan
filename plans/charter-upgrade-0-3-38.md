# Plan: this repo moves to Charter 0.3.38 (#144)

Intent: `intents/charter-upgrade-0-3-38.md`, checks 1 to 5 (automatic). The author of the change request
does the manual check 6 before the merge.
The intent, the plan, and the change are in one change request; the merge of the leader approves the three.

## Steps

1. Run `charter-update --check` of Charter 0.3.38 in the root of the repo, and read its lines.
2. Run `charter-update`. Its output: the workflow of a run and the workflow of the verdict are updated, the
   other four workflows and the two templates are the same, and the version line of the contract moves. It
   names no new optional field and no changed paragraph of the rules file.
3. Run the commands of checks 1 to 5 with the scripts of Charter 0.3.38.
4. Run `charter-check all charter.toml` with the scripts of Charter 0.3.33 (check 6).

## Files

- `charter.toml`
- `.github/workflows/run.yml`
- `.github/workflows/verdict.yml`
- `intents/charter-upgrade-0-3-38.md`
- `plans/charter-upgrade-0-3-38.md`

## Tests

- None: the change holds no code of the product. Checks 1 to 5 are commands.

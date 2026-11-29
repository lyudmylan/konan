# Plan: this repo moves to Charter 0.3.31 (#137)

Intent: `intents/charter-upgrade-0-3-31.md`, checks 1 to 5 (automatic). The author of the change request
does the manual check 6 on the code host before the merge.
The intent, the plan, and the change are in one change request; the merge of the leader approves the three.

## Steps

1. Run `charter-update --check` of Charter 0.3.31 in the root of the repo, and read its lines.
2. Run `charter-update`. Its output: `review-code.yml` is updated, the other four workflows and the two
   templates are the same, and the version line of the contract moves. It names no new rule for the rules
   file.
3. Run the commands of checks 1 to 5 with the scripts of Charter 0.3.31.
4. After the push, read the log of the job `review-code` of this change request and its report (check 6).

## Files

- `charter.toml`
- `.github/workflows/review-code.yml`
- `intents/charter-upgrade-0-3-31.md`
- `plans/charter-upgrade-0-3-31.md`

## Tests

- None: the change holds no code of the product. Checks 1 to 5 are commands.

# Plan: this repo moves to Charter 0.3.61 (#178)

Intent: `intents/charter-upgrade-0-3-61.md`, checks 1 to 9 (automatic). The author of the change request
does the manual check 10 before the merge.
The intent, the plan, and the change are in one change request; the merge of the leader approves the three.

## Steps

1. Run `charter-update` of the tag `charter--v0.3.61` in the root of the repo. Its output: the workflows
   `run`, `review-intents` and `review-code` are updated, the three other workflows and the two templates
   are the same, the version line of the contract moves, and two paragraphs of the rules file are named as
   changed.
2. Add the two new sentences of those paragraphs to `AGENTS.md` by hand, each at its place. Keep the
   sentence of this repo on the old place of a plan.
3. Run the commands of checks 1 to 9 with the scripts of Charter 0.3.61.
4. Run `charter-check all charter.toml` with the scripts of the tag `charter--v0.3.58` (check 10), and write
   the result into the change request.

## Files

- `charter.toml`
- `.github/workflows/run.yml`
- `.github/workflows/review-intents.yml`
- `.github/workflows/review-code.yml`
- `AGENTS.md`
- `intents/charter-upgrade-0-3-61.md`
- `plans/charter-upgrade-0-3-61.md`

## Tests

No new test: the change holds no code of the product. Checks 1 to 9 are commands.

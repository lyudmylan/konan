# Plan: this repo moves to Charter 0.3.53

Intent: `intents/charter-upgrade-0-3-53.md`, checks 1 to 5 (automatic). The author of the change request
does the manual check 6 before the merge.
The intent, the plan, and the change are in one change request; the merge of the leader approves the three.

## Steps

1. Run `charter-update` of the tag `charter--v0.3.53` in the root of the repo. It changes the version line
   of `charter.toml` and names each workflow and each template as the same.
2. Run `charter-check all charter.toml`, `charter-gate quality --contract charter.toml` and
   `charter-update --check` of 0.3.53.
3. Run `charter-check all charter.toml` of the tag `charter--v0.3.48`, and write the result into the change
   request.

## Files

- `charter.toml`
- `intents/charter-upgrade-0-3-53.md`
- `plans/charter-upgrade-0-3-53.md`

## Tests

No new test: the change holds no code of the product.

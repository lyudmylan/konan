# Plan: this repo moves to Charter 0.3.29 (#131)

Intent: `intents/charter-upgrade-0-3-29.md`, checks 1 to 6 (automatic). The two manual checks are done on
the code host after the merge: check 7 by the leader, and check 8 by the engineer on the first run on an
issue that names no intent.
The intent, the plan, and the change are in one change request; the merge of the leader approves the three.

## Steps

1. Run `charter-update --check` of Charter 0.3.29 in the root of the repo, and read its lines.
2. Run `charter-update`. Its output: the two reviewer workflows and `run.yml` are updated, `milestone.yml`
   is written, `tests.yml`, `verdict.yml` and the two templates are the same, and the version line of the
   contract moves. It names one new rule, `[tools.issue_tracker]`, for the rules file.
3. `AGENTS.md`, by hand: the rules of the intent in the section "Charter", with the words of the rules
   template of Charter 0.3.29, and the point on a run of an agent in the section "Workflow".
4. Run the commands of checks 1 to 6 with the scripts of Charter 0.3.29.

## Files

- `charter.toml`
- `.github/workflows/review-intents.yml`
- `.github/workflows/review-code.yml`
- `.github/workflows/run.yml`
- `.github/workflows/milestone.yml`
- `AGENTS.md`
- `intents/charter-upgrade-0-3-29.md`
- `plans/charter-upgrade-0-3-29.md`

## Tests

- None: the change holds no code of the product. Checks 1 to 6 are commands.

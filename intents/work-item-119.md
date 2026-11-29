# Intent: one approved command reads the adapter variable

Work item: #119. Status: planned. Approval: a person merges the change request that adds this file.

## Goal

A session reads the adapter variable with one pre-approved command, and no investigation spends a refused call on it.

## In scope

- `skills/investigate/SKILL.md`, step 0, item 1: the instruction names the exact command, `printenv KONAN_ADAPTER`,
  says that nothing is chained to it (no `;`, `&&`, `||`, pipe, or `echo "exit=$?"` after it), and says that no output
  means the variable is unset, so the contract is the lab's `docs/lab.md`. The rest of the item (the adapter document,
  the `surface_contract` field, the touch-nothing rule) keeps its meaning.
- The check of the next round: in the sidecars of the next eval round, no entry of `permission_denials` holds
  `printenv KONAN_ADAPTER` (see the manual check).
- `docs/product.md`: change it where it describes step 0 or the reading of the adapter variable, if it does;
  otherwise the change request carries the line `No document change: <reason>`.

## Out of scope

The permission rules (`.claude/settings.json`) and the boundary hook (`hooks/boundary.py`): a chained command stays
outside the pre-approved surface. The other refused calls of the two rounds (a validation script written outside the
working copy, 9 runs): a separate decision. The fixtures and the scorer.

## Acceptance checks

## Automatic checks

1. Step 0 of the skill names the exact command, forbids chaining, and states that no output means unset.
   command: `grep -q 'printenv KONAN_ADAPTER' skills/investigate/SKILL.md && grep -qi 'chain' skills/investigate/SKILL.md && grep -qi 'no output' skills/investigate/SKILL.md`
2. The permission rules and the hook are unchanged by this work item.
   command: `git diff --quiet origin/main -- .claude/settings.json hooks/ eval/ charter.toml` (run on the branch of the change request; the diff of `eval/` and `hooks/` is empty)
3. The quality commands and the contract checks pass.
   command: `charter-check all charter.toml && charter-gate quality --contract charter.toml`

The contract names no product test (`checks.product` is empty: `no_product_reason` in `charter.toml`), so no scenario
of a product test shows the change; the skill is validated by re-running scenarios with the eval runner (the manual check).

## Manual checks

4. In the sidecars of the next round of the eval runner on the same model, no `permission_denials` entry holds
   `printenv KONAN_ADAPTER` (a command that contains it, chained or not). who: the operator who runs the round.
   Not automatic: the check needs a round of live model sessions, which cost subscription budget and cannot run in CI
   or in a run with no network (#34 is still open).

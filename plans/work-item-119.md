# Plan: one approved command reads the adapter variable (#119)

Intent: `intents/work-item-119.md`, checks 1, 2, 3 (check 4 is manual, in the next eval round).

## Steps

1. Rewrite item 1 of step 0 in `skills/investigate/SKILL.md`: name the exact command
   `printenv KONAN_ADAPTER`, say that nothing is chained to it (no `;`, `&&`, `||`, pipe,
   or `echo "exit=$?"`), and say that no output means the variable is unset, so the contract
   is `docs/lab.md`. The rest of the item keeps its meaning.
2. Check that `docs/product.md` does not describe step 0 or the reading of the variable;
   if so, the change request carries `No document change: <reason>`.
3. Run the grep of check 1, the diff of check 2, and the three quality commands of `checks.quality` (check 3 runs them through `charter-gate quality`).

## Files

- `skills/investigate/SKILL.md` (step 0, item 1)
- `plans/work-item-119.md` (this plan)

## Tests

- No new test: the change is prose in a skill; check 1 is a grep. The quality commands run unchanged.

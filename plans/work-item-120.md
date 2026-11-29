# Plan: the report contract speaks to the investigator only (#120)

Intent: `intents/work-item-120.md`, checks 1-8 (check 9 is manual).

## Steps

1. Rewrite `skills/investigate/report-contract.md`: no reader named in the opening; each sentence about the
   scorer, fixtures or scoring becomes the requirement behind it; the `usage.tokens` note says a session writes
   `null` with a gap; dates, issue numbers and reasons of past changes go; versioning keeps the rule.
   The table of causes and the heading `### Causes, defined` stay as they are.
2. `eval/README.md`: add the moved sentences to "Scoring semantics" (prose never scored, machine core only,
   ground-truth comparison and its parts, invented class is a miss, parse-and-compare, in-loop judge never fills
   the scorecard). The runner rule for `usage.tokens` is already in "Tokens, defined"; no change there.
3. `docs/product.md` does not describe the report contract's text: the change request carries `No document change`.
4. Run the greps of checks 1-6 and the three quality commands.

## Files

- `skills/investigate/report-contract.md`
- `eval/README.md`
- `plans/work-item-120.md`, `.charter-run/change-request.md`

## Tests

No new test: prose. `eval/tests.py` (pin "One list, four copies") parses the contract and runs unchanged.

# Plan: the judge runs at the effort medium (#167)

Intent: `intents/judge-effort.md`, checks 1-6. The manual checks 7 (the round of ten investigations from
the head commit) and 8 (the reading of each failed scenario) are done by the author of the intent on the
word of the leader, before the merge; a run of an agent starts no investigation.

## Steps

1. `skills/investigate/SKILL.md`, step 4: after the firewall sentence, one paragraph with the rule "Start
   each judge with the `effort` parameter of the agent call set to `medium`." and its reason, in the words
   of the intent. The question to the judge and the rule of the list stay as they are. The word "effort"
   stands one time in the skill; no other agent gets an effort.
2. `docs/architecture.md`, "The investigation loop": one paragraph with the sentence "The judge runs at the
   effort `medium`.", the reason (the measure of the 11 requests), and the known cost (the item "what would
   settle it" left out for 6 side hypotheses at `medium`, none for a conclusion).
3. `docs/product.md`, "The loop", the judge: the sentence "The judge runs at the effort `medium`."
4. `eval/BENCHMARK.md`, protocol point 11 "Effort": one paragraph that the level of `--effort` is that of
   the main session, the lenses and the deep-dive agents, that the skill starts the judge at `medium` since
   the commit of #167 (2026-12-08), and that each earlier round ran with "the judge at the effort of the
   session".
5. Run the acceptance commands 1-5 and the three quality commands of `checks.quality`.

## Files

- `skills/investigate/SKILL.md`, `docs/architecture.md`, `docs/product.md`, `eval/BENCHMARK.md`, this plan.

## Tests

- No test file changes: the change is the text of a skill and of documents, and no code changes. The
  automatic acceptance checks 1-5 of the intent are the tests; they run as commands over the files.

# A smoke run, not a result

The runs of this folder are a test of the mechanism of the light default investigation (#156): the new
flow runs from the prompt to a journal that the scorer reads. They ran on `claude-haiku-5-5`, two fixtures,
one repetition, the konan side, at commit 3347a1a. They are no round of the benchmark, and they say nothing
on the quality or the cost of the new procedure.

In each run the first judge did not validate the conclusion, so the parallel lenses ran in a second round,
and a fresh judge followed. Each journal says `inconclusive`. The scorecard of this folder is the one the
runner wrote; a wrong verdict in it is a wrong verdict of that run of the small model. In the run of the
healthy baseline no judge validated the claim of no incident. The round of ten runs that measures the
procedure reads that fault apart from its rule (`intents/light-default.md`).

At that commit the skill named a Glob call for the list of the lens files, and the harness of these
sessions has no such tool. In the run of the healthy baseline the session started a second judge before
the lenses. A later commit of the same change request corrects the two points of the skill text.

`eval/runs/smoke-156-konan/` is the first attempt, which ended with no journal.

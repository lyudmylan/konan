# A smoke run, not a result

The runs of this folder are a test of the manual permission mode of a session (#158): an investigation
that the runner starts in that mode runs from its prompt to a journal that the scorer reads. They ran on
`claude-haiku-5-5`, two fixtures, one repetition, the konan side, at commit 2e86599. They are no round of
the benchmark, and they say nothing on the quality or the cost of an investigation.

Each session wrote its journal with no refusal. The working copy that the runner kept held one change
after the runs: the journal of the last session. The files of the lab under `lab/` are ignored by git.
The refusals of the two sessions are of forms that are refused in each round: a command of the lab
script, and a compound read of the log. No refusal is of a write of a journal.

Each journal says `inconclusive`. The scorecard of this folder is the one the runner wrote; a wrong
verdict in it is a wrong verdict of that run of the small model, as in `eval/runs/smoke-156-konan-b/`.

The plain side of the same test is `eval/runs/smoke-158-plain/`.

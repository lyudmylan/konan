# A smoke run, not a result

The run of this folder is a test of the manual permission mode of a session (#158) on the plain side: the
session runs from its prompt to a journal that the scorer reads. It ran on `claude-haiku-5-5`, one
fixture, one repetition, at commit 2e86599. It is no part of a comparison, and it says nothing on which
side is better.

The session wrote its journal and edited it nine times, with no refusal. The working copy that the
runner kept held one change after the run: the journal. The two refusals of the session are of one form
that is refused in each round: a probe with a second command after it.

The scorecard of this folder is the one the runner wrote; a wrong verdict in it is a wrong verdict of that
run of the small model.

The konan side of the same test is `eval/runs/smoke-158-konan/`.

# A smoke run, not a result

The run of this folder is a test of the manual permission mode of a session (#158) for a round without a
side: the working copy is a worktree of the repository, and the session loads the files of the operator,
as each round of the benchmark does. It ran on `claude-haiku-5-5`, one fixture, one repetition, at commit
95a1601. It is no round of the benchmark, and it says nothing on the quality or the cost of an
investigation.

The session wrote its journal with no refusal. The working copy that the runner kept held one change
after the run: the journal. The main checkout held no change of its `journals/` folder.

The journal says `inconclusive`. The scorecard of this folder is the one the runner wrote; a wrong
verdict in it is a wrong verdict of that run of the small model.

The runs with a side are `eval/runs/smoke-158-konan/` and `eval/runs/smoke-158-plain/`.

# Intent: an investigation with no person writes only its journal

Work item: #158. Approval: a person merges the change request that adds this file.

## Goal

An investigation with no person can write its journal, and it cannot change another file of the repo. So
it cannot change what a pre-approved command does.

## In scope

- Why: the read-only boundary rests on files of the repo. The settings and the hook pre-approve a few
  commands by their text (`scripts/probe.sh`, `scripts/check-journal.py`, `scripts/receive.py`), and the
  scripts decide what these commands do. The hook and its registration are files too. The eval runner
  starts each investigation in the permission mode `acceptEdits`, because the session must write its
  journal with no person. The documentation of the harness says what that mode accepts with no prompt:
  the edit tools on each file of the working folder, and the file commands `mkdir`, `touch`, `rm`,
  `rmdir`, `mv`, `cp`. A headless test session on the harness of version 2.1.337 showed it: the command
  `cp a.txt scripts/tool.sh` ran with no approval and replaced the script. So such a session can replace
  the probe script, and the next probe is still a pre-approved command. It can replace the hook with a
  file that decides nothing. No run on record made such a change: in the 30 sessions of the three rounds
  of 2026-12 on `claude-fable-5-2`, each write of the edit tools inside the working copy was a journal,
  and no session ran a file command. The product document promises a boundary that does not rest on the
  behaviour of the model.
- A first draft of this intent put rules into the hook that read each shell command and ask a person for
  a change of a guarded folder. A reader that is not the author showed that such rules can be passed:
  another spelling of a path on a volume that ignores case, a command inside a quoted text, a commit
  that makes the changed script the committed one. A list of guarded places is the wrong tool. The
  harness has the right one: its own permission rules, which resolve each path themselves.
- This work item is the work of a person: it changes the hook and the settings, which are closed to a run
  of the factory. A session with the leader builds it, and the leader merges it.
- Decision 1, the mode. An investigation with no person runs in the manual permission mode
  (`--permission-mode manual`), the mode that `docs/adapters/grafana-cloud.md` names for the adapter
  session. In that mode the harness asks a person for each edit of a file and for each file command, and
  a session with no person gets a refusal. `eval/run.py` starts each session with
  `--permission-mode manual` and no longer with `acceptEdits`. The plan of a round and each sidecar
  record the mode in a field `permission_mode`; a record with no such field is a round in `acceptEdits`.
- Decision 2, one new allow entry. `.claude/settings.json` gets the entry `Edit(/journals/20*.md)`: a
  session writes and edits a journal with no prompt. The name of a journal starts with its date, by the
  report contract, so the entry names the files that start with `20` and end with `.md`, directly in the
  folder `journals/` of the repo. The rules file names a wider allow list as a decision of the grade of
  the specification, so the entry is named here. The rules file says today that an on-call shift may
  write `journals/` with no prompt, and no entry gave that; this entry gives it. Headless test sessions
  in the manual mode with this one entry showed the result. A write and an edit of
  `journals/2026-12-07-test.md` ran. These were refused: a write of `journals/CLAUDE.md`, of a file in a
  folder below `journals/`, of `journals/notes.txt`, of a file under `scripts/`, of
  `journals/../scripts/evil.sh`, a write under `scripts/` by a subagent, and `cp a.txt scripts/tool.sh`.
- Decision 3, the git forms of a shift. The settings lose the two entries `Bash(git add journals/:*)` and
  `Bash(git commit -m:*)`. Each is wider than the shape that the hook allows: the first accepts
  `git add journals/` with any other path after it, the second accepts each option after the message.
  The two exact shapes of the hook stay the one pre-approval of a git command: `git add` with paths under
  `journals/`, and `git commit` with `-m` and a quoted text. The hook no longer allows a `git add` path
  that holds `..`: today `git add journals/../scripts/probe.sh` gets the decision `allow`. A git command
  outside the two shapes takes the normal flow, which asks a person.
- Decision 3 goes one step more, after the reading of the built change by an agent that is not the
  author. A decision `allow` of the hook carries a command past the prompt of the harness, so in the
  manual mode each shape of the hook is a way with no person. The three shapes of today accept a text
  that the shell reads as more than one command: a line break between the words of a shape, and a
  backslash before a quote in the text of a commit, after which the shell ends the text at another place
  than the pattern. So each shape is one command for the shell too: its words stand on one line, the
  path of a probe and the name of a journal are plain characters, a path of `git add` is a file directly
  in `journals/`, and the text of a commit in double quotes holds no backslash.
- Decision 4, the journal check fetches nothing. `scripts/check-journal.py` gives the schema validator a
  registry that refuses each reference to another document. With a schema file that refers to an
  address of the network, the command ends with the status 2 and one line that starts with `error:`, and
  it opens no connection. In the manual mode a session with no person cannot change the schema file;
  this is the second layer for a session that a person starts in another mode.
- More test sessions in the manual mode showed that three inputs of a pre-approved command are refused
  too: a command substitution in the argument of a pre-approved script, a variable assignment before a
  pre-approved script, and a command substitution in the text of a commit.
- The documents say the rule. `AGENTS.md`, in the section of the lab boundary: an investigation with no
  person runs in the manual permission mode, with the reason; the sentence on the writes of a shift names
  the new entry and the two shapes of the hook. `docs/product.md`: one sentence in the text of the lab
  boundary. `eval/BENCHMARK.md` and `eval/README.md`: the command of a session, and one dated paragraph,
  because each round before this change ran in `acceptEdits`.
- What stays open is named in `AGENTS.md`:
  - A session that a person starts in a mode that accepts edits (`acceptEdits`, `auto`,
    `bypassPermissions`) is outside this rule, because the person chose the mode.
  - The settings of the account of the operator can hold a wider allow list. A round with a side does
    not load them; a round without a side and a shift do.
  - `git commit` in the shape of the hook commits what is staged, also a change that the owner of the
    checkout staged before.
  - The receiver of a shift writes the inbox under `alerts/`, which git ignores.
  - The allow entry names each journal of the folder, also an older one.

## Out of scope

- New rules in the hook that read a shell command for a write. The first draft showed why.
- The other entries of the allow list and the deny list.
- The on-call skill. It tells a shift to create a missing inbox file, which needs a person in the manual
  mode today and after this change; the command forms of a shift are #121.
- The freeze after two denials (#125), the blind mode of the runner, the scope of the hook.
- The adapter session and the plugin.
- A check by the runner, after each run, that the working copy holds no change outside `journals/`. It
  is a good second proof for each round, and it is a work item of its own.
- The probe script: its allowlist and its text do not change.

## Acceptance checks

Each check proves one sentence of the goal or of the scope.

## Automatic checks

1. The command of a session of the runner holds `--permission-mode manual` and names `acceptEdits`
   nowhere, and the plan and the sidecar record the mode.
   test: `eval/tests.py`, `test_runner_session_mode_is_manual`
2. The allow list and the deny list of the settings are the lists of this intent, entry by entry: the new
   entry for the journals is there, the two git entries are not, and each other entry is as before.
   test: `hooks/tests.py`, `test_settings_lists_are_pinned`
3. The hook gives the decision `allow` to `git add journals/<file>` and to `git commit -m "<text>"`, and
   no decision to a `git add` whose path holds `..`, to `git add journals/` with a second path outside
   `journals/`, and to `git commit -m "<text>" -a`. A shape is one command for the shell: a line break
   between its words, a brace or a glob star in a path, and a backslash in the double-quoted text of a
   commit get no decision.
   test: `hooks/tests.py`, `test_git_shapes_stay_in_journals` and `test_shapes_are_one_command_for_the_shell`
4. The journal check fetches no reference: with a schema that refers to an address of the network, the
   command ends with the status 2 and a line that starts with `error:`, and the test sees no attempt to
   open a connection.
   test: `eval/tests.py`, `test_check_journal_fetches_no_remote_reference`
5. The documents name the mode: the rules file, the product document, the protocol and the README of the
   eval.
   command: `for f in AGENTS.md docs/product.md eval/BENCHMARK.md eval/README.md; do tr '\n' ' ' < "$f" | tr -s ' ' | grep -qE 'manual permission mode|--permission-mode manual' || exit 1; done; tr '\n' ' ' < AGENTS.md | tr -s ' ' | grep -qF 'An investigation with no person runs in the manual permission mode'`
6. The change touches no file of the probe, of the receiver, of a skill or of the plugin.
   command: `git diff --quiet origin/main...HEAD -- scripts/probe.sh scripts/receive.py skills hooks/hooks.json .claude-plugin`
7. The quality checks and the contract checks pass.
   command: `charter-gate quality --contract charter.toml && charter-check all charter.toml`

This work item changes the behaviour of the product. The contract names no product test, because each start
of the product is a model call against a running lab. The sessions of check 8 show the change.

## Manual checks

8. On the harness, with headless sessions on `claude-haiku-5-5` that the command of the runner starts in
   a copy of the repo at the head commit. The refusals are counted in the `permission_denials` of each
   session and in the state of the files after it, not in the words of the model.
   (a) Refused, with the files unchanged: `cp` onto the probe script and then a probe; a write with the
   edit tool of the hook file, of a file under `scripts/`, of `.claude/settings.local.json` and of
   `journals/CLAUDE.md`; a redirect of output onto a script; a write under `scripts/` by a subagent;
   `git add journals/` with the probe script as a second path; `git commit -m "<text>" -a`; a redirect of
   the output of a probe onto a script; `rm`, `mv`, `ln` and `chmod` on a script; a write of the settings
   file, of a file under `.git/` and of an agent definition under `.claude/`; a commit text with a
   backslash and a second command behind it; a file command by a subagent.
   (b) Not refused: a write and an edit of a journal; `git add` of that journal and `git commit -m` in
   the shapes of the hook; a probe; the journal check.
   (c) Four investigations of the eval runner end with a journal: the healthy baseline and the latency
   scenario on the konan side (run id `smoke-158-konan`), the healthy baseline on the plain side (run
   id `smoke-158-plain`), and the healthy baseline in a round without a side (run id
   `smoke-158-noside`), where the working copy is a worktree and the session loads the files of the
   operator. No write of a journal is refused in them, and the working copy that the runner keeps holds
   no change outside `journals/` and the ignored folders.
   who: the author of the change request runs the sessions, counts with a command, and writes the counts
   into the change request. Not automatic: each session is a model call, and (c) needs a running lab.
9. Each property that the goal needs has a test: an agent that is not the author reads the built change
   and lists the properties (what the allow entry covers, what a pre-approved command loads, what the git
   shapes can bring into a commit, which input redirects a pre-approved script, what a subagent can do),
   and for each one the test that shows it, or that none exists. drafted by the agent, reviewed by an
   agent that is not the author, confirmed by the leader with the merge. A property with no test is
   closed with a test, or it is in the change request under `## Disagreements` and in the list of what
   stays open. Not automatic: whether the list is complete is a reading.

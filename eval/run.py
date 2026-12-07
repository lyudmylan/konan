#!/usr/bin/env -S uv run --quiet
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6"]
# ///
"""konan eval runner — stage a fixture, investigate it blind in a fresh headless session,
score the pair, and record what the run cost. Operator-side, deterministic code: it never
reasons about incidents; it only makes runs comparable and honest.

    uv run eval/run.py --run-id 2026-08-19-bench --model claude-sonnet-5 \
        [--repeat 3] [--effort high] [--side konan|plain] [--fixtures eval/scenarios/*.yaml] \
        [--max-runs 5] [--timeout-min 30] [--dry-run] [--keep-worktree]

Per (fixture, repetition):
  1. Lab — `setup.lab: fresh` restarts faultline (clean logs and counters), from the
     run's worktree so `lab/` is the worktree's.
  2. Stage — executes the fixture's `setup.stage` list (eval-side, operator surface).
  3. Investigate — `claude -p --model <m> [--effort <level>] --permission-mode manual`,
     with the allow entries of the settings of the working copy as `--allowedTools` (#156), in
     a detached git worktree of HEAD under a neutral temporary name (neither `eval` nor the
     run id in the path the model sees), whose `journals/` is emptied (no incident memory, no
     ground truth), with `KONAN_EVAL_BLIND=1` so the boundary hook denies `gh`, reads under
     `eval/`, and the faultline checkout mechanically. The worktree stands on one commit with
     no parent, made from the tree of HEAD without the journals, and it is reset to that
     commit before each investigation: the harness puts `git status` and the last commit
     subjects into the context of a session, and a clean status on one neutral commit shows
     neither the name of a removed journal nor a commit subject of the repository (#110).
     The prompt is `/konan <complaint verbatim>` — nothing else.
  4. Record — the run's JSON envelope (session id, turns, duration, `modelUsage` = tokens
     for the whole run including subagents, API-equivalent cost, permission denials) into
     `<out>/<model>/<scenario>-r<n>.meta.json`, with the effort level of the invocation
     (`unset` without `--effort`: the settings of the operator decided) and the version of
     the harness, as `claude --version` prints it; the journal is copied beside it and its
     `usage.tokens: null` is stamped with the measured total (documented in eval/README).
  5. Score — every (fixture, journal) pair of the run into `<out>/scorecard.md` via
     eval/score.py; per-run exit codes and failures land in `<out>/results.jsonl`.

`<out>` = eval/runs/<run-id>. Runs already present there are skipped (resume). The batch
stops on a rate-limit / quota error so a half-run never masquerades as a result. The first
invocation of a run id writes `<out>/plan.json` (the fixture ids, the repetitions, the effort
level); a later one with another plan is refused — the plan is pre-registered (#76, #110).

`--side` (#146) names the side of a comparison of the method. `konan` is the investigation as
above, without the records of the development of this repository (KONAN_DROP), which name the
scenarios. `plain` is Claude Code without the method: the working copy holds only the paths of
PLAIN_KEEP (the settings with the boundary hook, the probe, the lab scripts, the surface
contract) and the report contract with its schema under `docs/`; no skill, no lens, no rules
file. Its prompt is PLAIN_PROMPT with the complaint verbatim. A run with a side loads no file of
the operator: `--setting-sources project` and the environment of ISOLATION_ENV keep the personal
instruction file, the personal skills and plugins, and the memory notes out of the session. The
working copy of a side is a repository of its own, not a worktree: through a worktree the harness
finds the skills of the main checkout. The side is part of the pre-registered plan; without the
option a run is as before.
"""
import argparse
import datetime as dt
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
RUNS = REPO / "eval" / "runs"


def now_iso():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sh(cmd, cwd, timeout=120, env=None, check=True):
    p = subprocess.run(cmd, shell=isinstance(cmd, str), cwd=cwd, timeout=timeout, env=env,
                       stdin=subprocess.DEVNULL, capture_output=True, text=True)
    if check and p.returncode != 0:
        raise RuntimeError(f"command failed ({p.returncode}): {cmd}\n{p.stdout}\n{p.stderr}")
    return p


# --- lab (operator side; the runner may use curl — the investigator may not) ------------
def lab_healthy(base):
    try:
        with urllib.request.urlopen(f"{base}/health", timeout=2) as r:
            return r.status == 200
    except Exception:
        return False


def lab_stop(wt, env):
    subprocess.run(["scripts/lab.sh", "stop"], cwd=wt, env=env, stdin=subprocess.DEVNULL,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)


def lab_fresh(wt, env, base):
    """`setup.lab: fresh` = a clean lab: stop the process, DELETE its logs, start again.
    Counters reset with the process; log files do not — without this, every later run
    in a batch reads the earlier runs' traffic and incidents (found in bench-v1's first
    batch: a crash journal that described the runner's own restarts)."""
    lab_stop(wt, env)
    logs = wt / "lab" / "logs"
    if logs.exists():
        for f in logs.iterdir():
            if f.is_file():
                f.unlink()
    for f in (wt / "lab").glob("server.out*"):
        f.unlink()
    lab_start(wt, env, base)


def lab_start(wt, env, base):
    # lab.sh backgrounds the server itself; keep every fd away from our pipes.
    subprocess.Popen(["scripts/lab.sh", "start"], cwd=wt, env=env, stdin=subprocess.DEVNULL,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    for _ in range(40):
        if lab_healthy(base):
            return
        time.sleep(1)
    raise RuntimeError("lab did not become healthy in 40s (see <worktree>/lab/server.out)")


# --- envelope → meta ----------------------------------------------------------------------
def worktree_dir(base=None):
    """The worktree path of a run: a neutral temporary name, neither `eval` nor the run id in
    the path the model sees (check 5 of intents/bench-v2-rerun.md). In blind mode the boundary
    hook denies a command that mentions `eval/`, so a name that carried it made a model's own
    working directory a denial. The only place that builds the path."""
    return Path(tempfile.mkdtemp(prefix="konan-wt-", dir=base)) / "wt"


WORKING_COPY_SUBJECT = "working copy"
NEUTRAL_AUTHOR = {"GIT_AUTHOR_NAME": "konan runner", "GIT_AUTHOR_EMAIL": "runner@localhost",
                  "GIT_COMMITTER_NAME": "konan runner", "GIT_COMMITTER_EMAIL": "runner@localhost"}


SIDES = ("konan", "plain")
# The plain side (#146): what stays of the tree of HEAD. The settings carry the permissions and the
# registration of the boundary hook; the three scripts are the probe of the investigator and the
# lab controls of the runner; `docs/lab.md` is the surface contract. Everything else goes.
PLAIN_KEEP = (".claude/settings.json", ".gitignore", "hooks/boundary.py", "scripts/probe.sh",
              "scripts/lab.sh", "scripts/scenario.sh", "docs/lab.md")
# The report contract and its schema, byte for byte, at a path that names no skill. The contract
# links the schema by its file name, so the two stay in one folder.
PLAIN_COPIES = (("skills/investigate/report-contract.md", "docs/report-format.md"),
                ("skills/investigate/journal.schema.json", "docs/journal.schema.json"))
PLAIN_PROMPT = ("A person reports a suspected production incident. The report, word for word:\n\n"
                "<complaint>\n\n"
                "Investigate it. No person is present in this session: nobody answers a question or "
                "approves a command. The file docs/lab.md describes the system and the complete surface "
                "that you may use. You may only observe the system; never change it. A command that "
                "reaches outside that surface is refused, and after the second such refusal no further "
                "command runs. When you conclude, write exactly one file, "
                "journals/<YYYY-MM-DD>-<slug>.md, in the format that docs/report-format.md defines.")
# The konan side of a comparison: the records of the development of this repository go, because they
# name the scenarios and their expected answers (the intents, the plans, the README, the tests), and
# the plain side cannot read them. The workflows of the code host go with them. The product document
# and the onboarding skill go too: each names one scenario of the corpus. What stays is what an
# investigation uses: the skills of the investigation, the hook, the scripts, the surface contracts,
# the rules files. A pin of eval/tests.py reads the tree that stays for the id of each scenario.
# A run without a side keeps the tree of HEAD, as before.
KONAN_DROP = ("eval", "intents", "plans", ".github", "README.md", "hooks/tests.py", "scripts/tests.py",
              "docs/product.md", "skills/setup", ".claude/skills/setup")
# A run with a side loads no file of the operator. `--setting-sources project` drops the personal
# instruction file, skills and plugins; this switch drops the memory notes, which that option keeps.
ISOLATION_ENV = {"CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"}


def session_prompt(side, complaint):
    """Pure: the one prompt of an investigation. The konan side starts the manual trigger; the plain
    side gets the complaint verbatim inside the fixed text of PLAIN_PROMPT."""
    if side == "plain":
        return PLAIN_PROMPT.replace("<complaint>", complaint)
    return f"/konan {complaint}"


def strip_method(wt):
    """The plain side: reduce the index and the files of a working copy to PLAIN_KEEP plus the two
    copies of PLAIN_COPIES. A keep list, not a remove list: a file of the method that is added to
    the repository later is out of the plain side with no change here. A path of the list that
    HEAD does not hold stops the run."""
    tracked = [t for t in sh(["git", "ls-files", "-z"], wt).stdout.split("\0") if t]
    needed = list(PLAIN_KEEP) + [src for src, _ in PLAIN_COPIES]
    absent = [n for n in needed if n not in tracked]
    if absent:
        raise RuntimeError(f"the plain side needs paths that HEAD does not hold: {', '.join(absent)}")
    copies = [(dst, (wt / src).read_bytes()) for src, dst in PLAIN_COPIES]
    drop = [t for t in tracked if t not in PLAIN_KEEP]
    for i in range(0, len(drop), 200):
        sh(["git", "rm", "-q", "--", *drop[i:i + 200]], wt)
    for dst, data in copies:
        (wt / dst).parent.mkdir(parents=True, exist_ok=True)
        (wt / dst).write_bytes(data)
    sh(["git", "add", "--", *[dst for dst, _ in copies]], wt)


def standalone_copy(src, tree, wt):
    """A run with a side: a repository of its own with the files of `tree`, and no link to the
    repository of konan. A worktree is not enough. The harness finds the skills of a project through
    the main checkout of a worktree, so in a worktree the plain side listed the skills of konan and
    used them (the first ten plain runs of the comparison, #148). One commit, the neutral subject."""
    wt.mkdir(parents=True)
    tar = subprocess.run(["git", "archive", "--format=tar", tree], cwd=src, stdin=subprocess.DEVNULL,
                         capture_output=True, timeout=120)
    if tar.returncode != 0:
        raise RuntimeError(f"git archive failed: {tar.stderr.decode(errors='replace')}")
    out = subprocess.run(["tar", "-x", "-C", str(wt)], input=tar.stdout, capture_output=True, timeout=120)
    if out.returncode != 0:
        raise RuntimeError(f"tar failed: {out.stderr.decode(errors='replace')}")
    sh(["git", "init", "-q"], wt)
    sh(["git", "add", "-A"], wt)
    sh(["git", "commit", "-q", "-m", WORKING_COPY_SUBJECT], wt, env=dict(os.environ, **NEUTRAL_AUTHOR))
    (wt / "journals").mkdir(exist_ok=True)
    return sh(["git", "rev-parse", "HEAD"], wt).stdout.strip()


def remove_working_copy(repo, wt):
    """Remove the working copy of a run: a worktree of the repository, or a repository of its own."""
    if (wt / ".git").is_dir():
        shutil.rmtree(wt.parent, ignore_errors=True)
    else:
        sh(["git", "worktree", "remove", "--force", str(wt)], repo, timeout=60, check=False)


def make_working_copy(repo, wt, side=None):
    """The working copy of a run: a detached worktree of HEAD that stands on ONE commit with no
    parent, made from the tree of HEAD without the journals. `git status` is empty and `git log`
    shows one neutral subject, so the block that the harness puts into the context of a session
    names no removed journal and no commit of the repository (check 1 of
    intents/runner-context.md). No branch and no ref is created: the commit is reachable from the
    worktree's HEAD only, and `git gc` removes it later. With a side (#146) the tree is smaller:
    the plain side keeps the reduced tree of `strip_method`, and the konan side loses the paths of
    KONAN_DROP. The working copy of a side is then a repository of its own (`standalone_copy`), made
    from that tree; the worktree was only the place to build the tree. Returns the commit."""
    if side:
        build = worktree_dir(base=wt.parent.parent)
        sh(["git", "worktree", "add", "--detach", str(build), "HEAD"], repo, timeout=60)
        try:
            sh(["git", "rm", "-q", "--ignore-unmatch", "--", "journals/*.md"], build)
            if side == "plain":
                strip_method(build)
            else:
                sh(["git", "rm", "-r", "-q", "--ignore-unmatch", "--", *KONAN_DROP], build)
            tree = sh(["git", "write-tree"], build).stdout.strip()
            return standalone_copy(build, tree, wt)
        except Exception:
            shutil.rmtree(wt, ignore_errors=True)
            raise
        finally:
            sh(["git", "worktree", "remove", "--force", str(build)], repo, timeout=60, check=False)
            shutil.rmtree(build.parent, ignore_errors=True)
    sh(["git", "worktree", "add", "--detach", str(wt), "HEAD"], repo, timeout=60)
    try:
        sh(["git", "rm", "-q", "--ignore-unmatch", "--", "journals/*.md"], wt)   # the index and the files
        tree = sh(["git", "write-tree"], wt).stdout.strip()
        base = sh(["git", "commit-tree", tree, "-m", WORKING_COPY_SUBJECT], wt,
                  env=dict(os.environ, **NEUTRAL_AUTHOR)).stdout.strip()
        sh(["git", "checkout", "-q", "--detach", base], wt)
        (wt / "journals").mkdir(exist_ok=True)   # git keeps no empty directory; the investigator writes here
    except Exception:   # a half-made working copy is removed, not left registered in the repository
        sh(["git", "worktree", "remove", "--force", str(wt)], repo, timeout=60, check=False)
        raise
    return base


def reset_working_copy(wt, base):
    """Before each investigation: back to the one commit, nothing untracked, an empty `journals/`.
    A journal that the investigator of the run before committed, or a file that it left, would show
    in the status or the log of the next session. Ignored paths (`lab/`) are not touched. A session
    that the runner killed at its timeout can leave the lock of the index behind; the reset then
    fails once, the stale lock is removed, and the second try decides."""
    for attempt in (1, 2):
        try:
            sh(["git", "reset", "-q", "--hard", base], wt)
            sh(["git", "clean", "-fdq"], wt)
            break
        except RuntimeError:
            if attempt == 2:
                raise
            git_dir = Path(sh(["git", "rev-parse", "--absolute-git-dir"], wt).stdout.strip())
            (git_dir / "index.lock").unlink(missing_ok=True)
    (wt / "journals").mkdir(exist_ok=True)


EFFORT_LEVELS = ("low", "medium", "high", "xhigh", "max")
EFFORT_UNSET = "unset"   # no --effort: the settings and the environment of the operator decided


def allow_entries(wt):
    """The pre-approved surface of a session: the entries of `permissions.allow` in the settings of
    the working copy, in their order. No settings file, or no such list: no entry."""
    settings = Path(wt) / ".claude" / "settings.json"
    if not settings.is_file():
        return []
    return list((json.loads(settings.read_text()).get("permissions") or {}).get("allow") or [])


# The permission mode of a session (#158). In the manual mode the harness asks a person for each edit
# of a file and for each file command, and a session with no person gets a refusal. The one write that
# an investigation needs, its journal, comes from an allow entry of the settings. Each round before
# 2026-12-07 ran in the mode that accepts each edit of the working folder; a plan or a sidecar with no
# field `permission_mode` is such a round.
SESSION_MODE = "manual"


def session_command(claude, model, effort, prompt, isolated=False, allowed=()):
    """Pure: the command of one headless investigation. `--effort` only when a level is given.
    `isolated` (a run with a side, #146): the session reads the settings of the working copy only.
    `allowed` (#156): the allow entries of the working copy, one argument each. The working copy is
    a new folder that no person trusted, and the harness (2.1.337) ignores the allow entries of the
    settings file of such a folder; an entry of the command line applies. The option takes each
    argument up to the next option, so it stands before `--permission-mode` and the prompt stays last."""
    cmd = [claude, "-p", "--model", model]
    if effort:
        cmd += ["--effort", effort]
    if isolated:
        cmd += ["--setting-sources", "project"]
    if allowed:
        cmd += ["--allowedTools", *allowed]
    return cmd + ["--permission-mode", SESSION_MODE, "--output-format", "json", prompt]


def harness_version(claude):
    """The version of the harness, as `claude --version` prints it (first line); None when the
    command cannot run."""
    try:
        p = subprocess.run([claude, "--version"], stdin=subprocess.DEVNULL, capture_output=True,
                           text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    lines = p.stdout.strip().splitlines()
    return lines[0].strip() if p.returncode == 0 and lines else None


def invocation_record(effort, version):
    """Pure: the fields that every sidecar of an invocation carries: the effort level and the version
    of the harness (#110), and the permission mode of the session (#158)."""
    return {"effort": effort or EFFORT_UNSET, "harness_version": version, "permission_mode": SESSION_MODE}


OPERATOR_FILES = ("loaded", "excluded")


def side_record(side):
    """Pure: the two fields of a plan and of a sidecar that say which side ran and whether the files
    of the operator were kept out (#146). No `--side`: the konan side with those files loaded, as
    every run before the option."""
    return {"side": side or "konan", "operator_files": "excluded" if side else "loaded"}


def envelope_meta(env_json):
    """Pure: the fields we keep from a `claude -p --output-format json` envelope."""
    mu = env_json.get("modelUsage") or {}
    total = 0
    per_model = {}
    for model, u in mu.items():
        cats = {k: int(u.get(k, 0) or 0) for k in
                ("inputTokens", "outputTokens", "cacheReadInputTokens", "cacheCreationInputTokens")}
        cats["costUSD"] = u.get("costUSD")
        per_model[model] = cats
        total += sum(v for k, v in cats.items() if k != "costUSD")
    denials = env_json.get("permission_denials") or []
    return {
        "session_id": env_json.get("session_id"),
        "is_error": bool(env_json.get("is_error")),
        "subtype": env_json.get("subtype"),
        "num_turns": env_json.get("num_turns"),
        "duration_ms": env_json.get("duration_ms"),
        "duration_api_ms": env_json.get("duration_api_ms"),
        "total_cost_usd": env_json.get("total_cost_usd"),
        "tokens_total": total if mu else None,          # all categories, whole run incl. subagents
        "model_usage": per_model,
        "permission_denials": [
            {"tool": d.get("tool_name"), "command": (d.get("tool_input") or {}).get("command")}
            for d in denials
        ],
        "result_tail": (env_json.get("result") or "")[-600:],
    }


def looks_like_quota_error(env_json):
    txt = json.dumps(env_json).lower()
    return env_json.get("api_error_status") == 429 or "session limit" in txt or "rate limit" in txt \
        or "usage limit" in txt or "hit your limit" in txt


TOKENS_LINE = re.compile(r"^(\s*tokens:\s*)null(\s*(#.*)?)$", re.M)
USER_5XX = re.compile(r'"event": "request".*?"status": 5\d\d')


def user_error_landed(log_text):
    """Pure: did any NON-investigator request (no konan- request id) end in a 5xx?
    Probabilistic fixtures assert user impact; without it the honest verdict differs
    from the fixture's, so the runner restages instead of scoring a coin flip."""
    for line in log_text.splitlines():
        if USER_5XX.search(line) and "konan-" not in line:
            return True
    return False


def stamp_tokens(journal_text, tokens):
    """Pure: replace the machine core's `tokens: null` with the measured total (once)."""
    if tokens is None:
        return journal_text, False
    head, sep, rest = journal_text.partition("\n---\n")  # front matter ends at the second ---
    if not sep:
        return journal_text, False
    new_head, n = TOKENS_LINE.subn(lambda m: f"{m.group(1)}{tokens}{m.group(2)}", head, count=1)
    return (new_head + sep + rest, True) if n == 1 else (journal_text, False)


# --- main flow ---------------------------------------------------------------------------
def load_fixtures(patterns):
    files = []
    for pat in patterns:
        files.extend(sorted(glob.glob(pat)))
    out = []
    for f in files:
        fx = yaml.safe_load(Path(f).read_text())
        out.append((Path(f).resolve(), fx))
    return out


PLAN_FILE = "plan.json"


def register_plan(out, fixture_ids, repeat, dry_run=False, effort=None, harness=None, side=None, commit=None):
    """The plan of a run id is pre-registered (#76): the first invocation writes `<out>/plan.json`
    (the scenario ids, the repetition count, the effort level); a later invocation with another
    plan stops the runner and leaves the file untouched. A dry run compares but writes nothing: a
    preview does not pre-register a plan. The effort level is part of the plan (#110): another
    level, or none when the plan holds one, is another plan; a plan file without the field reads
    as `unset`. The side is part of the plan too (#146): another side, or a side when the plan holds
    none, is another plan; a plan file without the fields reads as the konan side with the files of
    the operator loaded. The version of the harness is recorded and not compared: the harness updates
    itself between batches, and each sidecar carries the version of its own invocation. The commit
    of the repository is recorded in the same way (#146), and so is the permission mode of the
    sessions (#158)."""
    out = Path(out)
    want = {"fixtures": sorted(fixture_ids), "repeat": int(repeat), "effort": effort or EFFORT_UNSET,
            **side_record(side)}
    path = out / PLAN_FILE
    if path.exists():
        have = json.loads(path.read_text())
        got = {"fixtures": sorted(have.get("fixtures", [])), "repeat": have.get("repeat"),
               "effort": have.get("effort", EFFORT_UNSET),
               "side": have.get("side", "konan"), "operator_files": have.get("operator_files", "loaded")}
        if (got["fixtures"], got["repeat"]) != (want["fixtures"], want["repeat"]):
            sys.exit(f"run {out.name}: the plan is pre-registered in {path}: "
                     f"{len(got['fixtures'])} fixtures x {got['repeat']} ({', '.join(got['fixtures'])}); "
                     f"this invocation says {len(want['fixtures'])} fixtures x {want['repeat']} "
                     f"({', '.join(want['fixtures'])}). Use another --run-id for another plan.")
        if got["effort"] != want["effort"]:
            sys.exit(f"run {out.name}: the plan is pre-registered in {path} at effort {got['effort']}; "
                     f"this invocation says {want['effort']}. Use another --run-id for another effort level.")
        if (got["side"], got["operator_files"]) != (want["side"], want["operator_files"]):
            sys.exit(f"run {out.name}: the plan is pre-registered in {path} for the side {got['side']} with "
                     f"the files of the operator {got['operator_files']}; this invocation says the side "
                     f"{want['side']} with those files {want['operator_files']}. Use another --run-id for "
                     f"another side.")
        return have
    plan = {"run_id": out.name, **want, "harness_version": harness, "permission_mode": SESSION_MODE,
            "commit": commit, "registered_at": now_iso()}
    if not dry_run:
        out.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(plan, indent=2) + "\n")
    return plan


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--model", required=True, help="model id or alias passed to `claude --model`")
    ap.add_argument("--repeat", type=int, default=1)
    ap.add_argument("--effort", choices=EFFORT_LEVELS, default=None,
                    help="effort level passed to `claude --effort` and recorded in plan.json and each "
                         "sidecar; without it the settings of the operator decide and the record says unset")
    ap.add_argument("--side", choices=SIDES, default=None,
                    help="the side of a comparison of the method (#146): konan, or plain = Claude Code without "
                         "the method; with the option a run loads no instruction file, skill or memory note "
                         "of the operator, and the plan and each sidecar record the side")
    ap.add_argument("--fixtures", nargs="+", default=[str(REPO / "eval/scenarios/*.yaml")])
    ap.add_argument("--max-runs", type=int, default=0, help="stop after this many runs this invocation (0 = all)")
    ap.add_argument("--timeout-min", type=int, default=30)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--keep-worktree", action="store_true")
    ap.add_argument("--restage-check", default="chaos-error-rate,t3-chaos-low-rate-intermittent",
                    help="comma-separated scenario ids whose staging must land a user-visible 5xx "
                         "(restaged up to 3 times; empty string disables)")
    a = ap.parse_args()

    faultline = os.environ.get("FAULTLINE_DIR", str((REPO / ".." / "faultline").resolve()))
    base = os.environ.get("KONAN_LAB_BASE", "http://127.0.0.1:8000")
    claude = os.environ.get("CLAUDE_BIN") or shutil.which("claude")
    fixtures = load_fixtures(a.fixtures)
    out = RUNS / a.run_id
    model_dir = out / re.sub(r"[^A-Za-z0-9._-]", "_", a.model)
    if not a.dry_run and not claude:   # before the plan is registered: a plan holds the harness version
        sys.exit("claude CLI not found (set CLAUDE_BIN)")
    version = None if a.dry_run else harness_version(claude)   # a preview does not call the harness
    head_commit = sh(["git", "rev-parse", "HEAD"], REPO).stdout.strip()   # the working copy is made from it
    registered = register_plan(out, [fx["scenario"]["id"] for _, fx in fixtures], a.repeat,
                               dry_run=a.dry_run, effort=a.effort, harness=version, side=a.side,
                               commit=head_commit)
    if version and registered.get("harness_version") not in (None, version):
        print(f"note: the plan was registered on harness {registered['harness_version']}; "
              f"this invocation runs on {version}. Each sidecar records its own.")

    plan = [(fp, fx, r) for fp, fx in fixtures for r in range(1, a.repeat + 1)]
    def already_done(fx, r):
        """Resume rule (protocol): a run with a journal is done; a failed run is done too
        (it counts as failed) — only quota / rate-limit stops are retried."""
        tag = f"{fx['scenario']['id']}-r{r}"
        if (model_dir / f"{tag}.md").exists():
            return True
        meta_path = model_dir / f"{tag}.meta.json"
        if meta_path.exists():
            try:
                return not json.loads(meta_path.read_text()).get("quota_error", False)
            except ValueError:
                return False
        return False

    todo = [(fp, fx, r) for fp, fx, r in plan if not already_done(fx, r)]
    print(f"run {a.run_id}: model={a.model} effort={a.effort or EFFORT_UNSET} side={a.side or 'konan'} "
          f"operator_files={side_record(a.side)['operator_files']} fixtures={len(fixtures)} "
          f"repeat={a.repeat} planned={len(plan)} todo={len(todo)} out={out}")
    if a.dry_run:
        for fp, fx, r in todo:
            print(f"  {fx['scenario']['id']} r{r}  lab={fx.get('setup', {}).get('lab')} "
                  f"stage={len(fx.get('setup', {}).get('stage', []))} complaint={fx['complaint'][:60]!r}")
        return 0
    if not Path(faultline).is_dir():
        sys.exit(f"no faultline checkout at {faultline} (set FAULTLINE_DIR)")
    dirty = sh("git status --porcelain -- skills hooks .claude scripts docs", REPO).stdout.strip()
    if dirty:
        print("WARNING: uncommitted changes under skills/hooks/.claude/scripts/docs — the worktree runs HEAD, not them:\n" + dirty)

    # Worktree of HEAD with an empty journals/ — no memory, no ground truth in reach, and nothing
    # of either in `git status` or `git log`.
    wt = worktree_dir()
    base_commit = make_working_copy(REPO, wt, a.side)
    env = dict(os.environ, FAULTLINE_DIR=faultline, KONAN_EVAL_BLIND="1")
    session_env = dict(env, **ISOLATION_ENV) if a.side else env   # the lab and the stage keep `env`
    model_dir.mkdir(parents=True, exist_ok=True)
    results = out / "results.jsonl"
    done = 0
    consecutive_timeouts = 0
    lab_up = False
    try:
        for fp, fx, r in todo:
            sid = fx["scenario"]["id"]
            tag = f"{sid}-r{r}"
            print(f"\n== {tag} ({a.model}) ==", flush=True)
            setup = fx.get("setup", {}) or {}
            if setup.get("lab") == "fresh" or not lab_up:
                lab_fresh(wt, env, base)
                lab_up = True
            needs_user_error = sid in {x.strip() for x in a.restage_check.split(",") if x.strip()}
            restages = 0
            while True:
                for cmd in setup.get("stage", []) or []:
                    sh(cmd, wt, timeout=180, env=env)
                if not needs_user_error:
                    break
                log = wt / "lab" / "logs" / "app.log"
                if log.exists() and user_error_landed(log.read_text()):
                    break
                restages += 1
                if restages > 3:
                    raise RuntimeError(f"{tag}: no user-visible 5xx after 3 restages — fixture staging is off")
                print(f"   restage {restages}: no user-visible 5xx landed yet", flush=True)
                lab_fresh(wt, env, base)
            reset_working_copy(wt, base_commit)
            prompt = session_prompt(a.side, fx["complaint"])
            started = now_iso()
            t0 = time.time()
            timed_out = False
            try:
                p = subprocess.run(session_command(claude, a.model, a.effort, prompt, isolated=bool(a.side),
                                                   allowed=allow_entries(wt)),
                                   cwd=wt, env=session_env, stdin=subprocess.DEVNULL, capture_output=True,
                                   text=True, timeout=a.timeout_min * 60)
                out_text, rc_code, err_text = p.stdout, p.returncode, p.stderr
            except subprocess.TimeoutExpired as e:   # the child is killed by run(); record, continue
                timed_out = True
                out_text, rc_code = "", None
                err_text = (e.stderr.decode() if isinstance(e.stderr, bytes) else (e.stderr or ""))
            ended = now_iso()
            if timed_out:
                envelope = {"is_error": True, "subtype": "timeout",
                            "result": f"runner timeout after {a.timeout_min} min (killed)"}
            else:
                try:
                    envelope = json.loads(out_text)
                except ValueError:
                    envelope = {"is_error": True, "result": f"non-JSON output (rc={rc_code}): "
                                f"{out_text[-800:]}\n{err_text[-800:]}"}
            meta = envelope_meta(envelope)
            meta.update({"run_id": a.run_id, "model": a.model, "scenario": sid, "rep": r,
                         "fixture": str(fp.relative_to(REPO)), "started_at": started, "ended_at": ended,
                         "restages": restages, **invocation_record(a.effort, version), **side_record(a.side),
                         "commit": head_commit,
                         "wall_seconds_runner": round(time.time() - t0)})
            journals = list((wt / "journals").glob("*.md"))
            status = "ok"
            if timed_out:
                status = "timeout"
            elif meta["is_error"]:
                status = "error"
            elif len(journals) != 1:
                status = f"no-journal" if not journals else f"{len(journals)}-journals"
            if status == "ok":
                text = journals[0].read_text()
                text, stamped = stamp_tokens(text, meta["tokens_total"])
                meta["journal_source_name"] = journals[0].name
                meta["tokens_stamped"] = stamped
                (model_dir / f"{tag}.md").write_text(text)
            meta["status"] = status
            meta["quota_error"] = bool(meta["is_error"] and looks_like_quota_error(envelope))
            (model_dir / f"{tag}.meta.json").write_text(json.dumps(meta, indent=2) + "\n")
            with results.open("a") as f:
                f.write(json.dumps({k: meta[k] for k in ("run_id", "model", "scenario", "rep", "status",
                                                          "session_id", "num_turns", "duration_ms",
                                                          "tokens_total", "total_cost_usd", "quota_error")}) + "\n")
            if meta["quota_error"]:   # keep every quota stop: the retry overwrites the sidecar
                with (out / "quota-stops.jsonl").open("a") as f:
                    f.write(json.dumps({"model": a.model, "scenario": sid, "rep": r, "at": ended}) + "\n")
            print(f"   {status}: turns={meta['num_turns']} dur={meta['duration_ms']}ms "
                  f"tokens={meta['tokens_total']} cost=${meta['total_cost_usd']} "
                  f"denials={len(meta['permission_denials'])}", flush=True)
            done += 1
            consecutive_timeouts = consecutive_timeouts + 1 if timed_out else 0
            if meta["quota_error"]:
                print("STOP: quota / rate-limit error — resume with the same --run-id after the window resets.")
                break
            if consecutive_timeouts >= 2:
                print("STOP: two consecutive timeouts — likely a stalled harness or rate-limit backoff; "
                      "resume with the same --run-id later (timeouts count as failed runs).")
                break
            if a.max_runs and done >= a.max_runs:
                print(f"stopping after --max-runs={a.max_runs}; resume with the same --run-id")
                break
    finally:
        lab_stop(wt, env)
        if not a.keep_worktree:
            remove_working_copy(REPO, wt)
        else:
            print(f"worktree kept: {wt}")

    # Score every pair present for this run (all models), refuse nothing silently.
    pairs = []
    for m in sorted(out.iterdir()):
        if not m.is_dir():
            continue
        for j in sorted(m.glob("*.md")):
            sid = re.sub(r"-r\d+$", "", j.stem)
            fx = next((fp for fp, f in fixtures if f["scenario"]["id"] == sid), None)
            if fx:
                pairs += ["--pair", str(fx), str(j)]
    if pairs:
        rc = subprocess.run(["uv", "run", str(REPO / "eval/score.py"), *pairs, "-o", str(out / "scorecard.md")],
                            cwd=REPO, stdin=subprocess.DEVNULL).returncode
        print(f"scorecard: {out / 'scorecard.md'} (score.py exit {rc})")
        return rc
    print("no journals to score")
    return 2


if __name__ == "__main__":
    sys.exit(main())

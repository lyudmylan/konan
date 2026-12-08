#!/usr/bin/env -S uv run --quiet
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6", "jsonschema>=4.21"]
# ///
"""konan method comparison — the two sides of one corpus, side by side (#146).

    uv run eval/compare.py --konan eval/runs/<run-id> [...] --plain eval/runs/<run-id> [...] \
        [-o <file>]

The konan side is the investigation with the method (the skills, the lenses, the judge). The plain
side is Claude Code without the method, under the same conditions (eval/BENCHMARK.md, "Method
comparison"). Both come from eval/run.py with `--side`; this file reads their committed run
directories through eval/bench.py and scores nothing itself.

It refuses a run directory whose pre-registered plan names another side than the option, or whose
plan loaded the files of the operator. It does not refuse sides that ran under different
conditions (the model, the effort level, the fixtures, the commit, the version of the harness):
it states each difference at the head of the table, because a table of two unlike sides is still
the record of what ran. A side that is short of its plan is stated at the head too.

The numbers are counts, never rates: a small round supports no percentage.

- "Verdict and cause right" is the first number of the comparison. It uses no matcher and no
  format rule: the verdict equals the expected one, the cause id equals the expected one when the
  fixture expects a cause, and no false attribution. The claim matchers of the fixtures were
  calibrated on journals of the konan side, so "Claims hit", "Passed" and "Passed, format apart"
  carry that calibration; they stand beside the first number, not in its place.
- "Format ok" measures the journal format (the schema and the references), not the investigation.
- The time is the clock of the runner around the session (`wall_seconds_runner`), not the clock of
  the harness (`duration_ms`). The harness clock under-measures some sessions, for example one that
  works through background agents: the sidecar of bench-v2, claude-fable-5,
  d1-zero-stock-product-page, rep 3, shows 10 s there and 1547 s on the clock of the runner. A
  comparison on the harness clock would favour the side whose sessions it under-measures more.
"""
import argparse
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bench  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
SIDES = ("konan", "plain")


def plan_of(run_dir):
    """The conditions that the plan of a run directory pre-registered. A plan from before the side
    reads as the konan side with the files of the operator loaded."""
    path = Path(run_dir) / "plan.json"
    if not path.exists():
        sys.exit(f"compare.py: no plan for {Path(run_dir).name}: {path} is missing")
    plan = json.loads(path.read_text())
    return {"side": plan.get("side", "konan"), "operator_files": plan.get("operator_files", "loaded"),
            "effort": plan.get("effort", "unset"), "repeat": plan.get("repeat"),
            "fixtures": sorted(plan.get("fixtures", []))}


def check_sides(by_side):
    """Refuse a directory that is not of its side, or that loaded the files of the operator."""
    for side, dirs in by_side.items():
        for d in dirs:
            plan = plan_of(d)
            if plan["side"] != side:
                sys.exit(f"compare.py: {Path(d).name} is a run of the side {plan['side']}, given as --{side}")
            if plan["operator_files"] != "excluded":
                sys.exit(f"compare.py: {Path(d).name} loaded the files of the operator; a comparison needs "
                         f"runs of eval/run.py with --side")


def conditions(by_side, rows):
    """Per side: the models, the effort levels, the fixtures and the repetitions of the plans, and
    the commits and the versions of the harness that the sidecars record."""
    out = {}
    for side, dirs in by_side.items():
        plans = [plan_of(d) for d in dirs]
        names = {Path(d).name for d in dirs}
        mine = [r for r in rows if r["run"] in names]
        out[side] = {"models": sorted({r["model"] for r in mine}),
                     "effort": sorted({p["effort"] for p in plans}),
                     "fixtures": sorted({f for p in plans for f in p["fixtures"]}),
                     "planned": sum(len(p["fixtures"]) * int(p["repeat"] or 0) for p in plans),
                     "commit": sorted({(r["commit"] or "not recorded")[:12] for r in mine}),
                     "harness": sorted({r["harness_version"] or "not recorded" for r in mine})}
    return out


CONDITION_WORDS = (("models", "the model"), ("effort", "the effort level"), ("fixtures", "the fixtures"),
                   ("planned", "the count of planned runs"), ("commit", "the commit"),
                   ("harness", "the version of the harness"))


def _show(value):
    if not isinstance(value, list):
        return str(value)
    return ", ".join(value) if len(value) <= 3 else f"{len(value)} of them"


def differences(cond):
    """One clause for each condition that the two sides do not share."""
    k, p = cond["konan"], cond["plain"]
    out = []
    for key, word in CONDITION_WORDS:
        if k[key] != p[key]:
            a, b = _show(k[key]), _show(p[key])
            note = " (not the same set)" if a == b else ""
            out.append(f"{word}: konan {a}, plain {b}{note}")
    return out


def coverage_lines(by_side, rows):
    """The coverage of each run directory against its pre-registered plan, and the count of
    missing runs over both sides."""
    lines, missing = [], 0
    for side in SIDES:
        for d in by_side[side]:
            for c in bench.coverage(rows, bench.load_plan(d), d):
                missing += c["missing"]
                lines.append(f"- {side}, {c['run']} {c['model']}: planned {c['planned']}, completed "
                             f"{c['completed']}, failed {c['failed']}, missing {c['missing']}")
            if not any(r["run"] == Path(d).name for r in rows):
                plan = bench.load_plan(d)
                n = len(plan["fixtures"]) * plan["repeat"]
                missing += n
                lines.append(f"- {side}, {Path(d).name}: planned {n}, completed 0, failed 0, missing {n}")
    return lines, missing


def counts(rows):
    """The numbers of one group of rows. Each is a count over the rows of the group; the cause is
    counted over the rows whose fixture expects one, and the claims over the rows whose fixture
    has a claim matcher."""
    done = [r for r in rows if r["status"] == "ok"]
    cause_rows = [r for r in rows if r["cause_ok"] is not None]
    claim_rows = [r for r in rows if r["claims_ok"] is not None]
    return {
        "runs": len(rows),
        "no_score": sum(1 for r in rows if r["status"] != "ok"),
        "ids_right": sum(1 for r in rows if r["ids_right"]),
        "verdict": sum(1 for r in rows if r["verdict_ok"]),
        "cause": sum(1 for r in cause_rows if r["cause_ok"]), "cause_of": len(cause_rows),
        "false_attr": sum(r["false_attr"] for r in rows),
        "claims": sum(1 for r in claim_rows if r["claims_ok"]), "claims_of": len(claim_rows),
        "format": sum(1 for r in rows if r["citations_ok"]),
        "passed": sum(1 for r in rows if r["passed"]),
        "passed_format_apart": sum(1 for r in rows if r["passed_format_apart"]),
        "tokens": bench._med([r["tokens"] for r in done]),
        "runner_s": bench._med([r["runner_s"] for r in done]),
        "cost_usd": bench._med([r["cost_usd"] for r in done]),
        "denials": sum(r["denials"] for r in rows),
    }


HEAD = ("| Runs | No score | Verdict and cause right | Verdict right | Cause right | False attr. | Claims hit | "
        "Format ok | Passed | Passed, format apart | Tokens (median) | Runner s (median) | Cost $ (median) | "
        "Denials (sum) |")
RULE = "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"


def _cells(c):
    n = c["runs"]
    return (f"| {n} | {c['no_score']} | {c['ids_right']} of {n} | {c['verdict']} of {n} | "
            f"{c['cause']} of {c['cause_of']} | {c['false_attr']} | {c['claims']} of {c['claims_of']} | "
            f"{c['format']} of {n} | {c['passed']} of {n} | {c['passed_format_apart']} of {n} | "
            f"{bench._num(c['tokens'])} | {bench._num(c['runner_s'])} | "
            f"{bench._num(c['cost_usd'], '{:.2f}')} | {c['denials']} |")


LEGEND = [
    "Each number is a count.",
    "\"Verdict and cause right\" is the first number of the comparison: the verdict is the expected one, the "
    "cause id is the expected one when the fixture expects a cause, and no false attribution. It uses no "
    "matcher and no format rule.",
    "\"False attr.\" counts the journals that name a cause other than the expected one; a journal that names "
    "no cause counts under the verdict, not here.",
    "\"Claims hit\", \"Passed\" and \"Passed, format apart\" use the claim matchers of the fixtures, which were "
    "calibrated on journals of the konan side.",
    "\"Format ok\" measures the journal format, not the investigation.",
    "\"No score\" is a run with no journal, with more than one, with an error, or with a journal that the "
    "scorer cannot read; such a run counts as wrong in each column, and the last section lists each one.",
    "\"Runner s\" is the clock of the runner around the session; the clock of the harness under-measures a "
    "session that works through background agents. The medians cover the runs that completed.",
    "\"Denials\" sums the refusals of the boundary hook and the commands that needed an approval.",
]


def render(rows, by_side):
    names = {side: [Path(d).name for d in dirs] for side, dirs in by_side.items()}
    of = {side: [r for r in rows if r["run"] in names[side]] for side in SIDES}
    cond = conditions(by_side, rows)
    cov, missing = coverage_lines(by_side, rows)
    out = ["# konan method comparison: with the method and without it", "",
           f"The konan side: {', '.join(names['konan'])}. The plain side: {', '.join(names['plain'])}. "
           f"Protocol and limits: `eval/BENCHMARK.md`, \"Method comparison\".", ""]
    if missing:
        out += [f"**Incomplete: {missing} planned runs are missing.** Not published as complete.", ""]
    diff = differences(cond)
    if diff:
        out += ["**The two sides did not run under the same conditions:** " + "; ".join(diff) + ".", ""]
    else:
        k = cond["konan"]
        out += [f"Conditions, the same on both sides: model {_show(k['models']) or 'none'}, effort "
                f"{_show(k['effort'])}, {len(k['fixtures'])} fixtures, {k['planned']} planned runs for each "
                f"side, commit {_show(k['commit'])}, harness {_show(k['harness'])}.", ""]
    out += ["## Coverage", ""] + cov + [""]
    out += ["## The two sides", "", "| Side " + HEAD, "| --- " + RULE]
    for side in SIDES:
        out.append(f"| {side} " + _cells(counts(of[side])))
    out += [""] + [f"- {line}" for line in LEGEND]
    out += ["", "## Per tier", "", "| Tier | Side " + HEAD, "| --- | --- " + RULE]
    for tier in sorted({r["tier"] for r in rows}):
        for side in SIDES:
            out.append(f"| {tier} | {side} " + _cells(counts([r for r in of[side] if r["tier"] == tier])))
    out += ["", "## Per scenario", "",
            "\"Right\" is \"Verdict and cause right\".", "",
            "| Scenario | Tier | Expected verdict | konan right | plain right | konan verdicts | plain verdicts |",
            "| --- | --- | --- | --- | --- | --- | --- |"]
    for sid in sorted({r["scenario"] for r in rows}, key=lambda s: (bench.tier_of(s or ""), s or "")):
        cell = {}
        for side in SIDES:
            rs = sorted((r for r in of[side] if r["scenario"] == sid), key=lambda r: (r["run"], r["rep"] or 0))
            cell[side] = (f"{sum(1 for r in rs if r['ids_right'])} of {len(rs)}",
                          ", ".join(r["verdict_got"] or "none" for r in rs) or "none")
        expected = bench.score.show_verdict(next((r["verdict_expected"] for r in rows if r["scenario"] == sid), None))
        out.append(f"| {sid} | {bench.tier_of(sid or '')} | {expected or 'none'} | {cell['konan'][0]} | "
                   f"{cell['plain'][0]} | {bench._cell(cell['konan'][1])} | {bench._cell(cell['plain'][1])} |")
    out += ["", "## Runs with no score", ""]
    bad = [(side, r) for side in SIDES for r in of[side] if r["status"] != "ok"]
    if bad:
        out += ["| Side | Run | Scenario | Rep | Why |", "| --- | --- | --- | --- | --- |"]
        out += [f"| {side} | {r['run']} | {r['scenario']} | {r['rep']} | {bench._cell(r['status'])} |"
                for side, r in bad]
    else:
        out.append("None.")
    return "\n".join(out) + "\n"


def build(konan_dirs, plain_dirs):
    """What main() renders, and what the pins render through: the rows and the markdown."""
    by_side = {"konan": [str(d) for d in konan_dirs], "plain": [str(d) for d in plain_dirs]}
    check_sides(by_side)
    fixtures = bench.load_fixtures()
    jv = Draft202012Validator(json.loads((REPO / "skills/investigate/journal.schema.json").read_text()))
    rows = bench.collect(by_side["konan"] + by_side["plain"], fixtures, jv)
    return rows, render(rows, by_side)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--konan", nargs="+", required=True, help="run directories of the konan side")
    ap.add_argument("--plain", nargs="+", required=True, help="run directories of the plain side")
    ap.add_argument("-o", "--output", help="write the markdown here (default: stdout)")
    a = ap.parse_args()
    rows, md = build(a.konan, a.plain)
    if a.output:
        Path(a.output).write_text(md)
        print(f"compare.py: wrote {a.output} ({len(rows)} runs)")
    else:
        sys.stdout.write(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())

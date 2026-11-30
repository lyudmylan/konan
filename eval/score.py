#!/usr/bin/env -S uv run --quiet
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6", "jsonschema>=4.21"]
# ///
"""konan eval scorer — deterministic scoring of investigation journals against
ground-truth fixtures, rendered as scorecard.md.

Implements eval/README.md's scoring semantics exactly: regex and equality only,
no interpretation. A journal that violates the report contract is a FAILING
REPORT (scored, citation-noncompliant). A journal that cannot be read as a
journal (text not valid UTF-8, frontmatter not YAML, fences missing or unclosed,
frontmatter not a mapping) is a FAILED PAIR (#92): its own row, with the first line of the reason,
and the scorecard is still written. Two costs: a file the harness truncated is not
YAML either and counts as failed; and the model of a failed pair comes from the
path (the name of the folder that holds the journal), not from the journal. A
broken fixture, a missing journal file, or an unknown contract version is a broken
harness (refused, exit 2, nothing rendered).

Journal contract versions 1 and 2 are scored. On a version 2 journal a false
attribution is an inequality of cause ids (`root_cause.cause` against the fixture's
`expected.cause`); on a version 1 journal it is a `must_not_claim` hit on the claim
surface. The cause list is read from the journal schema, the one machine copy.

Usage:
    uv run eval/score.py --pair <fixture.yaml> <journal.md> [--pair ...] [-o scorecard.md]

Exit codes: 0 = all scenarios passed; 1 = scored, with failures (a failed pair among them);
2 = broken harness input.
"""
import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

EVAL_DIR = Path(__file__).resolve().parent
FIXTURE_SCHEMA = EVAL_DIR / "fixture.schema.json"
JOURNAL_SCHEMA = EVAL_DIR.parent / "skills" / "investigate" / "journal.schema.json"
JOURNAL_VERSIONS = (1, 2)
CAUSE_IDS = frozenset(json.loads(JOURNAL_SCHEMA.read_text())["$defs"]["cause"]["enum"])


class InputError(Exception):
    """Broken harness input — refuse to score rather than render a lie."""


class JournalUnreadable(InputError):
    """The journal file cannot be read as a journal: a failed pair, not a broken harness.
    `main` turns it into a row; other callers that catch InputError still see it."""


def _first_line(e):
    return (str(e).strip().splitlines() or [type(e).__name__])[0]


def load_fixture(path, validator):
    try:
        fx = yaml.safe_load(Path(path).read_text())
    except (OSError, yaml.YAMLError) as e:
        raise InputError(f"fixture {path}: unreadable ({e})")
    errs = list(validator.iter_errors(fx))
    if errs:
        detail = "; ".join(e.message for e in errs[:3])
        raise InputError(f"fixture {path}: schema-invalid ({detail})")
    for entry in fx["expected"]["must_claim"] + fx["expected"]["must_not_claim"]:
        for pat in entry.get("all_of", []) + entry.get("any_of", []):
            try:
                re.compile(pat)
            except re.error as e:
                raise InputError(f"fixture {path}: bad regex {pat!r} ({e})")
    cause = fx["expected"].get("cause")
    if isinstance(cause, str) and cause not in CAUSE_IDS:
        raise InputError(
            f"fixture {path}: expected.cause {cause!r} is not in the cause list of the journal schema"
        )
    return fx


class _StrTimestampLoader(yaml.SafeLoader):
    """SafeLoader minus the implicit timestamp resolver: an RFC3339 stamp written
    unquoted (as the contract's own example does) stays the string it is, so the
    schema's `type: string, format: date-time` judges the text — not PyYAML's
    datetime conversion. Quoted stamps were always strings; now both forms are."""


_StrTimestampLoader.yaml_implicit_resolvers = {
    first: [(tag, rx) for tag, rx in resolvers if tag != "tag:yaml.org,2002:timestamp"]
    for first, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


def load_journal(path):
    """Parse frontmatter into the machine core. Raises JournalUnreadable (an
    InputError) when the text is not a journal: not valid UTF-8 (a file cut inside
    a character), no or unclosed fences, frontmatter not YAML, not a mapping. Raises plain InputError when the file cannot be opened
    or its contract version is unknown — the contract says a scorer refuses versions
    it does not know."""
    try:
        text = Path(path).read_text(encoding="utf-8")
    except UnicodeDecodeError:
        raise JournalUnreadable("text is not valid UTF-8")
    except OSError as e:
        raise InputError(f"journal {path}: unreadable ({e})")
    if not text.startswith("---\n") or "\n---\n" not in text:
        raise JournalUnreadable("no frontmatter fences (missing or unclosed)")
    try:
        core = yaml.load(text.split("\n---\n", 1)[0][4:], Loader=_StrTimestampLoader)
    except yaml.YAMLError as e:
        raise JournalUnreadable(f"frontmatter is not YAML: {_first_line(e)}")
    if not isinstance(core, dict):
        raise JournalUnreadable("frontmatter is not a mapping")
    if core.get("konan_journal") not in JOURNAL_VERSIONS:
        raise InputError(
            f"journal {path}: contract version {core.get('konan_journal')!r} "
            f"(this scorer knows {' and '.join(map(str, JOURNAL_VERSIONS))})"
        )
    return core


def referential_violations(core):
    """The scorer's enforcement layer per the report contract: reference
    resolution and consistency that JSON Schema shape-checking cannot see."""
    out = []
    evidence = core.get("evidence") or []
    hypotheses = core.get("hypotheses") or []
    eids = [e.get("id") for e in evidence]
    hids = [h.get("id") for h in hypotheses]
    if len(set(eids)) != len(eids):
        out.append("duplicate evidence ids")
    if len(set(hids)) != len(hids):
        out.append("duplicate hypothesis ids")
    known = set(eids)
    for h in hypotheses:
        for ref in (h.get("evidence_for") or []) + (h.get("evidence_against") or []):
            if ref not in known:
                out.append(f"{h.get('id')} cites unknown {ref}")
    for lf in core.get("latent_findings") or []:
        for ref in lf.get("evidence") or []:
            if ref not in known:
                out.append(f"latent finding cites unknown {ref}")
    rc = core.get("root_cause")
    if rc:
        states = {h.get("id"): h.get("state") for h in hypotheses}
        if rc.get("hypothesis") not in states:
            out.append(f"root_cause names unknown {rc.get('hypothesis')}")
        elif states[rc.get("hypothesis")] != "validated":
            out.append(f"root_cause hypothesis {rc.get('hypothesis')} is not validated")
    inv = core.get("investigation") or {}
    try:
        wall = int(
            (
                datetime.fromisoformat(str(inv.get("concluded")))
                - datetime.fromisoformat(str(inv.get("started")))
            ).total_seconds()
        )
        if wall < 0:
            out.append("concluded precedes started")
        elif (core.get("usage") or {}).get("wall_clock_seconds") != wall:
            out.append(
                f"wall_clock_seconds {(core.get('usage') or {}).get('wall_clock_seconds')} "
                f"!= concluded - started ({wall})"
            )
    except (TypeError, ValueError):
        out.append("timestamps not ISO 8601")
    return out


def claim_surface(core):
    """root_cause.statement + validated hypotheses' statements. Nothing else —
    not prose, not killed hypotheses, not latent findings."""
    parts = []
    rc = core.get("root_cause")
    if rc and rc.get("statement"):
        parts.append(str(rc["statement"]))
    for h in core.get("hypotheses") or []:
        if h.get("state") == "validated" and h.get("statement"):
            parts.append(str(h["statement"]))
    return " ".join(parts)


def score_pair(fixture, core, journal_validator):
    expected = fixture["expected"]
    schema_errors = [
        f"{'/'.join(map(str, e.absolute_path)) or '<root>'}: {e.message}"
        for e in journal_validator.iter_errors(core)
    ]
    ref_errors = referential_violations(core)
    citations_ok = not schema_errors and not ref_errors

    verdict_got = core.get("verdict")
    verdict_ok = verdict_got == expected["verdict"]

    rc = core.get("root_cause") or {}
    if expected["incident_class"] is None:
        class_ok = None
    else:
        exp_class = expected["incident_class"]
        accepted = exp_class if isinstance(exp_class, list) else [exp_class]
        class_ok = rc.get("incident_class") in accepted

    surface = claim_surface(core)
    claim_misses = []
    for entry in expected["must_claim"]:
        if not all(re.search(p, surface) for p in entry["all_of"]):
            claim_misses.append(entry["id"])
    rc_hit = None if not expected["must_claim"] else not claim_misses

    # False attribution: contract v2 compares the cause ids by equality (a denial in prose
    # is never a hit); contract v1 searches the claim surface for the tripwires.
    cause_got = rc.get("cause")
    cause_expected = expected.get("cause")
    false_attributions = []
    if verdict_got == "root-cause-identified":
        if core.get("konan_journal") == 2:
            if cause_got != cause_expected:
                false_attributions.append(f"cause:{cause_got}")
        else:
            for entry in expected["must_not_claim"]:
                if any(re.search(p, surface) for p in entry["any_of"]):
                    false_attributions.append(entry["id"])

    usage = core.get("usage") or {}
    passed = (
        verdict_ok
        and citations_ok
        and rc_hit is not False
        and class_ok is not False
        and not false_attributions
    )
    return {
        "scenario": fixture["scenario"]["id"],
        "model": usage.get("model", "?"),
        "passed": passed,
        "verdict_ok": verdict_ok,
        "verdict_got": verdict_got,
        "verdict_expected": expected["verdict"],
        "class_ok": class_ok,
        "class_got": rc.get("incident_class"),
        "cause_got": cause_got,
        "cause_expected": cause_expected,
        "rc_hit": rc_hit,
        "claim_misses": claim_misses,
        "false_attributions": false_attributions,
        "citations_ok": citations_ok,
        "citation_errors": schema_errors + ref_errors,
        "tokens": usage.get("tokens"),
        "wall_clock_seconds": usage.get("wall_clock_seconds"),
    }


def shown_path(journal_path):
    """The path of a journal as a scorecard shows it: from the root of the repo when the journal
    is under it, else the folder of the journal and its name. A scorecard is a file of the repo,
    so it holds no full path of the computer that scored, wherever the operator stood."""
    p = Path(journal_path).resolve()
    try:
        return p.relative_to(EVAL_DIR.parent).as_posix()
    except ValueError:
        return f"{p.parent.name}/{p.name}"


def failed_pair(fixture, journal_path, reason):
    """The row of a pair whose journal cannot be read: a failing row of the same record.
    Model from the path (the folder that holds the journal); no verdict, no tokens."""
    return {
        "scenario": fixture["scenario"]["id"],
        "model": Path(journal_path).resolve().parent.name or "?",
        "passed": False,
        "verdict_ok": False,
        "verdict_got": None,
        "verdict_expected": fixture["expected"]["verdict"],
        "class_ok": None,
        "class_got": None,
        "cause_got": None,
        "cause_expected": fixture["expected"].get("cause"),
        "rc_hit": None,
        "claim_misses": [],
        "false_attributions": [],
        "citations_ok": False,
        "citation_errors": [],
        "tokens": None,
        "wall_clock_seconds": None,
        "read_error": reason,
        "journal_path": shown_path(journal_path),
    }


def _mark(ok):
    return {True: "✓", False: "✗", None: "—"}[ok]


def render_scorecard(rows):
    passed = sum(r["passed"] for r in rows)
    rc_rows = [r for r in rows if r["rc_hit"] is not None]
    rc_hits = sum(r["rc_hit"] for r in rc_rows)
    false_total = sum(len(r["false_attributions"]) for r in rows)
    cit_ok = sum(r["citations_ok"] for r in rows)
    tokens = [r["tokens"] for r in rows]
    token_sum = sum(t for t in tokens if isinstance(t, int))
    token_gaps = sum(1 for t in tokens if t is None)
    wall_sum = sum(r["wall_clock_seconds"] or 0 for r in rows)
    models = sorted({r["model"] for r in rows})

    lines = [
        "# konan scorecard",
        "",
        f"Generated {datetime.now().astimezone().isoformat(timespec='seconds')} — "
        f"{len(rows)} scenario(s) scored, model(s): {', '.join(models)}.",
        "Deterministic scoring (regex + equality only); semantics: `eval/README.md`.",
        "",
        "## Summary",
        "",
        f"- **Scenarios passed: {passed}/{len(rows)}**",
        f"- Root-cause accuracy: {rc_hits}/{len(rc_rows)} (scenarios expecting a root cause)",
        f"- False attributions: {false_total}",
        f"- Evidence-citation compliance: {cit_ok}/{len(rows)}",
        f"- Tokens: {token_sum if token_sum else '—'}"
        + (f" ({token_gaps} run(s) not captured)" if token_gaps else ""),
        f"- Wall clock: {wall_sum}s total",
        "",
        "## Scenarios",
        "",
        "| Scenario | Model | Verdict | Class | Root cause | False attr | Citations | Tokens | Wall (s) |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in rows:
        if r.get("read_error"):
            verdict_cell = f"✗ unreadable journal, expected {r['verdict_expected']}"
        else:
            verdict_cell = f"{_mark(r['verdict_ok'])} {r['verdict_got']}" + (
                "" if r["verdict_ok"] else f", expected {r['verdict_expected']}"
            )
        lines.append(
            f"| {r['scenario']} | {r['model']} | {verdict_cell} "
            f"| {_mark(r['class_ok'])} | {_mark(r['rc_hit'])} "
            f"| {'—' if r.get('read_error') else len(r['false_attributions'])} "
            f"| {_mark(r['citations_ok'])} "
            f"| {r['tokens'] if r['tokens'] is not None else '—'} "
            f"| {r['wall_clock_seconds'] if r['wall_clock_seconds'] is not None else '—'} |"
        )
    failing = [r for r in rows if not r["passed"]]
    if failing:
        lines += ["", "## Failure detail", ""]
        for r in failing:
            # The heading names the journal, so two failing rows of one scenario can be told apart.
            where = f" (journal: {r['journal_path']})" if r.get("journal_path") else ""
            lines.append(f"### {r['scenario']}{where}")
            lines.append("")
            if r.get("read_error"):
                lines.append(f"- unreadable journal, no verdict: {r['read_error']}")
            elif not r["verdict_ok"]:
                lines.append(
                    f"- verdict: got `{r['verdict_got']}`, want `{r['verdict_expected']}`"
                )
            if r["class_ok"] is False:
                lines.append(f"- incident class: got `{r['class_got']}`")
            for m in r["claim_misses"]:
                lines.append(f"- must_claim `{m}`: no match in the claim surface")
            for f in r["false_attributions"]:
                if f.startswith("cause:"):
                    lines.append(
                        f"- cause: got `{r['cause_got']}`, want `{r['cause_expected']}` — false attribution"
                    )
                else:
                    lines.append(f"- must_not_claim `{f}`: FIRED — false attribution")
            for c in r["citation_errors"]:
                lines.append(f"- citation: {c}")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--pair",
        nargs=2,
        metavar=("FIXTURE", "JOURNAL"),
        action="append",
        required=True,
        help="a fixture and the journal to score against it (repeatable)",
    )
    ap.add_argument("-o", "--output", help="write scorecard.md here (default: stdout)")
    args = ap.parse_args(argv)

    try:
        fixture_validator = Draft202012Validator(json.loads(FIXTURE_SCHEMA.read_text()))
        journal_validator = Draft202012Validator(json.loads(JOURNAL_SCHEMA.read_text()))
        rows = []
        for f, j in args.pair:
            fx = load_fixture(f, fixture_validator)
            try:
                core = load_journal(j)
            except JournalUnreadable as e:
                rows.append(failed_pair(fx, j, str(e)))
                continue
            rows.append({**score_pair(fx, core, journal_validator), "journal_path": shown_path(j)})
    except InputError as e:
        print(f"score.py: {e}", file=sys.stderr)
        return 2

    card = render_scorecard(rows)
    if args.output:
        Path(args.output).write_text(card)
        print(f"score.py: wrote {args.output}", file=sys.stderr)
    else:
        print(card, end="")
    return 0 if all(r["passed"] for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())

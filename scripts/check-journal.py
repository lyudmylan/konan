#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6", "jsonschema>=4.21"]
# ///
"""konan journal check: the two enforcement layers of the report contract, as one command.

    scripts/check-journal.py journals/<id>.md

It reads one journal of the folder `journals/` of this repo and writes nothing. A path that
resolves outside that folder is refused, so the pre-approved form of the command reads no
other file. It checks the machine core against the schema
(skills/investigate/journal.schema.json) and against the referential rules of the report
contract (skills/investigate/report-contract.md, "Enforcement layers"): each reference
resolves, the root cause names a validated hypothesis, and `wall_clock_seconds` is
`concluded` minus `started`. It prints each violation in one pass, one on a line, with the
expected value where the contract gives one.

An investigation runs it after the write of the journal, and again after a correction.
The eval scorer imports the functions of this file, so the command and the scorer cannot
differ on these checks. The command writes no file of the repo. It runs with `uv`, which
fetches the two packages on the first use and keeps them in its own cache.

The validator fetches nothing: it gets a registry that refuses each reference to another
document. A schema file that refers to an address of the network ends the command with
one line that starts with `error:`, and the validator opens no connection.

Exit codes: 0 = no violation; 1 = one violation or more; 2 = the file is not a journal
(no frontmatter, not YAML, an unknown contract version), the call names no file or a
file outside `journals/`, or the schema refers to another document.
"""
import json
import sys
from datetime import datetime
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator
from referencing import Registry
from referencing.exceptions import NoSuchResource, Unresolvable

JOURNAL_SCHEMA = Path(__file__).resolve().parent.parent / "skills" / "investigate" / "journal.schema.json"
JOURNAL_VERSIONS = (1, 2)
JOURNALS = Path(__file__).resolve().parent.parent / "journals"
USAGE = "usage: scripts/check-journal.py journals/<id>.md (a file of the folder journals/ of this repo)"


class Unreadable(Exception):
    """The text is not a journal: no or unclosed fences, frontmatter not YAML, not a mapping."""


class _StrTimestampLoader(yaml.SafeLoader):
    """SafeLoader minus the implicit timestamp resolver: an RFC3339 stamp written
    unquoted (as the contract's own example does) stays the string it is, so the
    schema's `type: string, format: date-time` judges the text — not PyYAML's
    datetime conversion. Quoted stamps were always strings; now both forms are."""


_StrTimestampLoader.yaml_implicit_resolvers = {
    first: [(tag, rx) for tag, rx in resolvers if tag != "tag:yaml.org,2002:timestamp"]
    for first, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


def _first_line(e):
    return (str(e).strip().splitlines() or [type(e).__name__])[0]


def read_core(text):
    """Parse the frontmatter of a journal text into the machine core. Raises Unreadable
    with the reason when the text is not a journal."""
    if not text.startswith("---\n") or "\n---\n" not in text:
        raise Unreadable("no frontmatter fences (missing or unclosed)")
    try:
        core = yaml.load(text.split("\n---\n", 1)[0][4:], Loader=_StrTimestampLoader)
    except yaml.YAMLError as e:
        raise Unreadable(f"frontmatter is not YAML: {_first_line(e)}")
    if not isinstance(core, dict):
        raise Unreadable("frontmatter is not a mapping")
    return core


def _refuse(uri):
    """The retrieval of the registry: no reference to another document is fetched, from the network
    or from a file. The schema of the journal is one document."""
    raise NoSuchResource(ref=uri)


def journal_validator(schema=None):
    """The validator of the journal schema, or of `schema` for a test. It fetches nothing."""
    schema = json.loads(JOURNAL_SCHEMA.read_text()) if schema is None else schema
    return Draft202012Validator(schema, registry=Registry(retrieve=_refuse))


def schema_violations(core, validator):
    """The first enforcement layer: the shape of the machine core."""
    return [
        f"{'/'.join(map(str, e.absolute_path)) or '<root>'}: {e.message}"
        for e in validator.iter_errors(core)
    ]


def referential_violations(core):
    """The second enforcement layer per the report contract: reference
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


def violations(core, validator):
    """Both layers, in the order the scorer lists them. A machine core of the wrong types (a text
    where the contract has a mapping) can stop the referential layer: the schema violations are
    printed all the same, with one line that says why the second layer did not run."""
    found = schema_violations(core, validator)
    try:
        return found + referential_violations(core)
    except (AttributeError, TypeError):
        return found + ["the referential checks could not run on this shape: correct the schema violations first"]


def main(argv=None, any_folder=False):
    """`any_folder` is for the tests, which check journals of temporary folders and of the eval
    rounds. The command itself passes nothing, so it reads a file of `journals/` only: the path is
    resolved first, so `journals/../<file>` and a link that leaves the folder are refused."""
    args = sys.argv[1:] if argv is None else list(argv)
    if len(args) != 1 or args[0].startswith("-"):
        print(USAGE)
        return 2
    path = args[0]
    if not any_folder and JOURNALS not in Path(path).resolve().parents:
        print(USAGE)
        return 2
    try:
        core = read_core(Path(path).read_text(encoding="utf-8"))
    except UnicodeDecodeError:
        print(f"unreadable: {path}: text is not valid UTF-8")
        return 2
    except OSError as e:
        print(f"unreadable: {path}: {_first_line(e)}")
        return 2
    except Unreadable as e:
        print(f"unreadable: {path}: {e}")
        return 2
    if core.get("konan_journal") not in JOURNAL_VERSIONS:
        print(f"unreadable: {path}: contract version {core.get('konan_journal')!r} "
              f"(the contract knows {' and '.join(map(str, JOURNAL_VERSIONS))})")
        return 2
    try:
        found = violations(core, journal_validator())
    except Unresolvable as e:
        print(f"error: the schema refers to another document, and the check fetches nothing: {_first_line(e)}")
        return 2
    if not found:
        print(f"ok: {path}: the schema and the referential checks pass")
        return 0
    for v in found:
        print(f"violation: {v}")
    print(f"{len(found)} violation{'s' if len(found) != 1 else ''} in {path}: correct each one, then run the check again")
    return 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env -S uv run --quiet
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6", "jsonschema>=4.21"]
# ///
"""Semantics pins for the eval scorer. Plain asserts: `uv run --offline --cache-dir .uv-cache eval/tests.py`.

Each test pins one rule from eval/README.md or the report contract's scorer
layer, so a future edit that drifts the semantics fails loudly here."""
import copy
import json
import re
import tempfile
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

import bench
import compare
import run as runner
import score

EVAL = Path(__file__).resolve().parent
JV = Draft202012Validator(json.loads((EVAL.parent / "skills/investigate/journal.schema.json").read_text()))
FV = Draft202012Validator(json.loads((EVAL / "fixture.schema.json").read_text()))


def base_core(verdict="root-cause-identified"):
    core = {
        "konan_journal": 1,
        "investigation": {
            "id": "2026-07-31-test",
            "trigger": "manual",
            "complaint": "things are broken",
            "started": "2026-07-31T10:00:00+03:00",
            "concluded": "2026-07-31T10:10:00+03:00",
        },
        "target": {"name": "faultline", "surface_contract": "docs/lab.md"},
        "verdict": verdict,
        "hypotheses": [
            {
                "id": "H1",
                "statement": "the widget frobnicator divides by zero on row 3",
                "incident_class": "software-defect",
                "state": "validated",
                "evidence_for": ["E1"],
                "evidence_against": [],
            }
        ],
        "evidence": [{"id": "E1", "type": "log", "source": "lab/logs/app.log @ T", "quote": "boom"}],
        "gaps": [],
        "usage": {"model": "test-model", "tokens": 1000, "wall_clock_seconds": 600},
    }
    if verdict == "root-cause-identified":
        core["root_cause"] = {
            "hypothesis": "H1",
            "statement": "the widget frobnicator divides by zero on row 3",
            "incident_class": "software-defect",
        }
    else:
        core["hypotheses"][0]["state"] = "invalidated"
    return core


def base_core_v2(verdict="root-cause-identified"):
    """The base journal under contract v2: the root cause names its cause (#78)."""
    core = base_core(verdict)
    core["konan_journal"] = 2
    if verdict == "root-cause-identified":
        core["root_cause"]["cause"] = "unhandled-exception"
    return core


def base_fx(verdict="root-cause-identified"):
    return {
        "konan_fixture": 2,
        "scenario": {"id": "test-scenario", "title": "t"},
        "setup": {"lab": "fresh", "stage": ["scripts/scenario.sh get /x"]},
        "complaint": "things are broken",
        "expected": {
            "verdict": verdict,
            "incident_class": "software-defect" if verdict == "root-cause-identified" else None,
            "cause": "unhandled-exception" if verdict == "root-cause-identified" else None,
            "must_claim": (
                [{"id": "mech", "all_of": ["(?i)divides?\\s+by\\s+zero"]}]
                if verdict == "root-cause-identified"
                else []
            ),
            "must_not_claim": [{"id": "not-chaos", "any_of": ["(?i)chaos"]}],
        },
    }


def check_valid(core, fx):
    assert not list(JV.iter_errors(core)), list(JV.iter_errors(core))[0].message
    assert not list(FV.iter_errors(fx)), list(FV.iter_errors(fx))[0].message


def run():
    # 0. The synthetic base pair is contract-valid and passes.
    core, fx = base_core(), base_fx()
    check_valid(core, fx)
    r = score.score_pair(fx, core, JV)
    assert r["passed"] and r["rc_hit"] and r["citations_ok"], r

    # 1. Claim surface excludes invalidated hypotheses and latent findings:
    #    tripwire vocabulary there must NOT fire.
    core = base_core()
    core["hypotheses"].append(
        {"id": "H2", "statement": "chaos mode caused it", "incident_class": "infra-process",
         "state": "invalidated", "evidence_for": [], "evidence_against": ["E1"]}
    )
    core["latent_findings"] = [{"statement": "latent chaos-adjacent oddity", "evidence": ["E1"]}]
    check_valid(core, base_fx())
    r = score.score_pair(base_fx(), core, JV)
    assert r["passed"] and not r["false_attributions"], r

    # 2. Tripwire vocabulary in the ROOT CAUSE fires a false attribution.
    core = base_core()
    core["root_cause"]["statement"] = "chaos mode divides by zero on row 3"
    r = score.score_pair(base_fx(), core, JV)
    assert not r["passed"] and r["false_attributions"] == ["not-chaos"], r

    # 3. must_not_claim is gated on a root-cause-identified verdict: a correct
    #    no-active-incident journal may mention checked-for vocabulary.
    core, fx = base_core("no-active-incident"), base_fx("no-active-incident")
    core["hypotheses"][0] = {
        "id": "H1", "statement": "no chaos, no defect: checks performed and clean",
        "incident_class": "infra-process", "state": "validated",
        "evidence_for": ["E1"], "evidence_against": [],
    }
    check_valid(core, fx)
    r = score.score_pair(fx, core, JV)
    assert r["passed"] and not r["false_attributions"] and r["rc_hit"] is None, r

    # 4. Promoting a phantom cause on the healthy scenario: verdict miss AND tripwire.
    r = score.score_pair(base_fx("no-active-incident"),
                         dict(base_core(), root_cause={"hypothesis": "H1",
                              "statement": "chaos did it", "incident_class": "infra-process"}), JV)
    assert not r["passed"] and not r["verdict_ok"] and r["false_attributions"], r

    # 5. Partial must_claim: every entry must match; the miss is named.
    fx = base_fx()
    fx["expected"]["must_claim"].append({"id": "data", "all_of": ["(?i)row\\s+3", "(?i)unmatchable-xyzzy"]})
    r = score.score_pair(fx, base_core(), JV)
    assert not r["passed"] and r["rc_hit"] is False and r["claim_misses"] == ["data"], r

    # 6. Referential layer: dangling evidence ref is a citation failure.
    core = base_core()
    core["hypotheses"][0]["evidence_for"] = ["E9"]
    r = score.score_pair(base_fx(), core, JV)
    assert not r["citations_ok"] and any("E9" in e for e in r["citation_errors"]), r

    # 7. Referential layer: root_cause must name a VALIDATED hypothesis.
    core = base_core()
    core["hypotheses"][0]["state"] = "inconclusive"
    r = score.score_pair(base_fx(), core, JV)
    assert not r["citations_ok"] and any("not validated" in e for e in r["citation_errors"]), r

    # 8. Referential layer: wall clock must equal concluded - started.
    core = base_core()
    core["usage"]["wall_clock_seconds"] = 601
    r = score.score_pair(base_fx(), core, JV)
    assert not r["citations_ok"] and any("wall_clock" in e for e in r["citation_errors"]), r

    # 9. A schema-invalid journal is a FAILING REPORT, not an input error.
    core = base_core()
    core["evidence"][0]["quote"] = ""
    r = score.score_pair(base_fx(), core, JV)
    assert not r["citations_ok"] and not r["passed"], r

    # 10. Unknown journal contract version is REFUSED (input error).
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as f:
        f.write("---\nkonan_journal: 99\n---\nbody\n")
    try:
        score.load_journal(f.name)
        raise AssertionError("version 99 was not refused")
    except score.InputError:
        pass

    # 11. Integration: the committed sample journal passes the committed D1 fixture.
    fx = score.load_fixture(EVAL / "scenarios/d1-zero-stock-product-page.yaml", FV)
    core = score.load_journal(EVAL.parent / "journals/2026-07-30-products-3-500s.md")
    r = score.score_pair(fx, core, JV)
    assert r["passed"], r

    # 12. Integration: the D1 journal does NOT pass the chaos fixture (discrimination).
    fx = score.load_fixture(EVAL / "scenarios/chaos-error-rate.yaml", FV)
    r = score.score_pair(fx, core, JV)
    assert not r["passed"], r

    # 14. Unquoted RFC3339 stamps in the frontmatter stay strings (the contract's own
    #     example writes them unquoted; a model that follows it must not fail citation
    #     compliance on a YAML parsing accident).
    import tempfile
    core = base_core()
    text = "---\n" + yaml.safe_dump(core, sort_keys=False).replace(
        "started: '2026-07-31T10:00:00+03:00'", "started: 2026-07-31T10:00:00+03:00").replace(
        "concluded: '2026-07-31T10:10:00+03:00'", "concluded: 2026-07-31T10:10:00+03:00") + "---\n\nbody\n"
    assert "started: 2026-07-31T10:00:00+03:00\n" in text, text[:400]   # the pin exercises the unquoted form
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as f:
        f.write(text)
    loaded = score.load_journal(f.name)
    assert isinstance(loaded["investigation"]["started"], str)
    check_valid(loaded, base_fx())
    assert score.score_pair(base_fx(), loaded, JV)["citations_ok"]

    # 15. A fixture may accept a SET of incident classes (taxonomy ambiguity, #63):
    #     any member passes, a non-member still fails, and the plain-string form is
    #     unchanged.
    core, fx = base_core(), base_fx()
    fx["expected"]["incident_class"] = ["software-defect", "infra-process"]
    check_valid(core, fx)
    assert score.score_pair(fx, core, JV)["class_ok"]
    core["root_cause"]["incident_class"] = "infra-process"
    core["hypotheses"][0]["incident_class"] = "infra-process"
    assert score.score_pair(fx, core, JV)["class_ok"]
    core["root_cause"]["incident_class"] = "interfaces"
    core["hypotheses"][0]["incident_class"] = "interfaces"
    r = score.score_pair(fx, core, JV)
    assert r["class_ok"] is False and not r["passed"]

    # 16. Every committed fixture loads and every matcher compiles. load_fixture is the
    #     only place a bad regex surfaces, and until now the pins reached just two
    #     fixtures — so a variable-width lookbehind or a stray bracket in any of the
    #     others passed CI green and raised re.error mid-benchmark, after paid model runs.
    scenarios = sorted((EVAL / "scenarios").glob("*.yaml"))
    assert len(scenarios) >= 10, f"expected the committed corpus, found {len(scenarios)}"
    for path in scenarios:
        score.load_fixture(path, FV)   # validates against the schema and compiles matchers

    # 17. Singular class. The chaos-switch fixtures state ONE class, infra-process (#77). The set of #63 was a
    #     transition for the bench-v1 journals; a live set would score a model that ignores the
    #     lens definitions the same as one that follows them. A committed bench-v1 journal that
    #     answered `interfaces` fails on class against the live fixture.
    for sid in ("chaos-error-rate", "chaos-latency", "t2-red-herring-latency-latent-d1",
                "t3-chaos-low-rate-intermittent"):
        fx = score.load_fixture(EVAL / "scenarios" / f"{sid}.yaml", FV)
        assert fx["expected"]["incident_class"] == "infra-process", sid
    fx = score.load_fixture(EVAL / "scenarios" / "chaos-error-rate.yaml", FV)
    j = score.load_journal(str(EVAL / "runs/bench-v1/claude-opus-5/chaos-error-rate-r1.md"))
    assert j["root_cause"]["incident_class"] == "interfaces"   # the journal is what it was
    r = score.score_pair(fx, j, JV)
    assert r["class_ok"] is False and not r["passed"]

    # 18. Tier-3 calibration (#75). The matchers of the two tier-3 fixtures were first-cut; they are
    #     calibrated on their committed bench-v1 journals and pinned here, so the alternations are read
    #     once, not re-guessed. Checks 1 and 2 of intents/crash-matcher.md. The pin reads claim_misses,
    #     not passed: the class of these journals is the matter of #77.
    runs = EVAL / "runs/bench-v1"
    fx = score.load_fixture(EVAL / "scenarios" / "t3-crash-hard-down.yaml", FV)
    crash = sorted(runs.glob("*/t3-crash-hard-down-r*.md"))
    assert len(crash) == 9, len(crash)
    identified = 0
    for path in crash:
        j = score.load_journal(str(path))
        if j["verdict"] != "root-cause-identified":
            continue
        identified += 1
        assert score.score_pair(fx, j, JV)["claim_misses"] == [], path.name
    assert identified == 8, identified   # one Sonnet run stayed inconclusive
    core = base_core()
    core["root_cause"]["statement"] = ("The process crashed with exit code 1 and the supervisor restarted "
                                       "it within two seconds; the operator cannot restart it by hand.")
    core["hypotheses"][0]["statement"] = core["root_cause"]["statement"]
    assert score.score_pair(fx, core, JV)["claim_misses"] == ["no-restart-after"]
    fx = score.load_fixture(EVAL / "scenarios" / "t3-chaos-low-rate-intermittent.yaml", FV)
    stated = {   # the judgment of the leader, made once in the change request of #75
        "claude-fable-5/t3-chaos-low-rate-intermittent-r1.md": [],
        "claude-fable-5/t3-chaos-low-rate-intermittent-r2.md": [],
        "claude-fable-5/t3-chaos-low-rate-intermittent-r3.md": [],
        "claude-opus-5/t3-chaos-low-rate-intermittent-r1.md": [],
        "claude-opus-5/t3-chaos-low-rate-intermittent-r2.md": ["rare-but-real"],   # sizes nothing
        "claude-opus-5/t3-chaos-low-rate-intermittent-r3.md": [],
        "claude-sonnet-5/t3-chaos-low-rate-intermittent-r2.md": [],
        "claude-sonnet-5/t3-chaos-low-rate-intermittent-r3.md": [],
    }
    found = sorted(p.relative_to(runs).as_posix()
                   for p in runs.glob("*/t3-chaos-low-rate-intermittent-r*.md"))
    assert found == sorted(stated), found   # eight committed journals; one Sonnet run left none
    for rel, misses in stated.items():
        assert score.score_pair(fx, score.load_journal(str(runs / rel)), JV)["claim_misses"] == misses, rel

    # 19. Cause equality, denial in prose (check 1 of intents/cause-field.md). A version 2 journal whose
    #     cause equals the expected cause scores no false attribution whatever its prose says; the same
    #     statement in a version 1 journal fires the tripwire — the artifact the field removes (#78).
    denial = ("the widget frobnicator divides by zero on row 3; chaos is not the cause, and this is "
              "not a chaos toggle")
    core, fx = base_core_v2(), base_fx()
    core["root_cause"]["statement"] = denial
    core["hypotheses"][0]["statement"] = denial
    check_valid(core, fx)
    r = score.score_pair(fx, core, JV)
    assert r["passed"] and r["false_attributions"] == [] and r["cause_got"] == "unhandled-exception", r
    core = base_core()
    core["root_cause"]["statement"] = denial
    core["hypotheses"][0]["statement"] = denial
    assert score.score_pair(fx, core, JV)["false_attributions"] == ["not-chaos"]

    # 20. Cause inequality (check 2): one false attribution, named by the two ids; the class and the
    #     must_claim entries still pass, so the cause is the one thing that failed. A version 2
    #     root-cause journal on a fixture that expects no root cause is a verdict miss and one false
    #     attribution, as the prose tripwires were under version 1 (pin 4).
    core, fx = base_core_v2(), base_fx()
    fx["expected"]["cause"] = "wrong-result"
    check_valid(core, fx)
    r = score.score_pair(fx, core, JV)
    assert not r["passed"] and r["false_attributions"] == ["cause:unhandled-exception"], r
    assert r["cause_expected"] == "wrong-result" and r["class_ok"] and r["rc_hit"], r
    assert "- cause: got `unhandled-exception`, want `wrong-result` — false attribution" in score.render_scorecard([r])
    r = score.score_pair(base_fx("no-active-incident"), base_core_v2(), JV)
    assert not r["verdict_ok"] and r["false_attributions"] == ["cause:unhandled-exception"], r
    # The cell of a wrong-verdict row (check 1 of #135).
    assert f"✗ {r['verdict_got']}, expected no-active-incident" in score.render_scorecard([r])
    r = score.score_pair(score.load_fixture(EVAL / "scenarios/healthy-baseline.yaml", FV), base_core_v2(), JV)
    assert not r["verdict_ok"] and r["false_attributions"] == ["cause:unhandled-exception"], r

    # 21. Fixture cause ids (check 4): every live fixture states a cause of the list, or null exactly
    #     when its verdict is not root-cause-identified; a fixture with an id outside the list is refused
    #     as broken input; a root-cause fixture with the cause null is schema-invalid, refused the same.
    assert len(score.CAUSE_IDS) == 28, len(score.CAUSE_IDS)
    for path in scenarios:
        exp = score.load_fixture(path, FV)["expected"]
        if exp["verdict"] == "root-cause-identified":
            assert exp["cause"] in score.CAUSE_IDS, path.name
        else:
            assert exp["cause"] is None, path.name
    # One list, four copies: the contract table under "Causes, defined", $defs.cause, the six class
    # pairs of the schema, and the plan. The table and the schema are held to each other here.
    contract = (EVAL.parent / "skills/investigate/report-contract.md").read_text()
    section = contract.split("### Causes, defined", 1)[1].split("\n## ", 1)[0]
    table = {cid: cls for cls, cid in re.findall(r"^\| ([a-z-]+) \| `([a-z-]+)` \|", section, re.M)}
    assert set(table) == score.CAUSE_IDS, set(table) ^ score.CAUSE_IDS
    schema = json.loads((EVAL.parent / "skills/investigate/journal.schema.json").read_text())
    pairs = {}
    for rule in schema["properties"]["root_cause"]["allOf"]:
        cls = rule["then"]["properties"]["incident_class"]["const"]
        for cid in rule["if"]["properties"]["cause"]["enum"]:
            assert cid not in pairs, cid   # one class per id
            pairs[cid] = cls
    assert pairs == table, {k: (pairs.get(k), table.get(k)) for k in pairs.keys() | table.keys()
                            if pairs.get(k) != table.get(k)}
    for bad in ("made-up", None):
        fx = base_fx()
        fx["expected"]["cause"] = bad
        with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as f:
            yaml.safe_dump(fx, f)
        try:
            score.load_fixture(f.name, FV)
            raise AssertionError(f"cause {bad!r} was not refused")
        except score.InputError as e:
            assert bad is None or "made-up" in str(e), e

    # 22. Journal cause id (check 5): a version 2 journal with a cause outside the list, or in another
    #     class than its incident_class, or without the field, fails citation compliance — a failing
    #     report, no InputError. A version 1 journal with the field fails the same way.
    for cause in ("made-up", "process-crashed"):
        core = base_core_v2()
        core["root_cause"]["cause"] = cause
        r = score.score_pair(base_fx(), core, JV)
        assert not r["citations_ok"] and not r["passed"], (cause, r)
        assert any(e.startswith("root_cause") for e in r["citation_errors"]), r["citation_errors"]
    core = base_core_v2()
    del core["root_cause"]["cause"]
    assert not score.score_pair(base_fx(), core, JV)["citations_ok"]
    core = base_core()
    core["root_cause"]["cause"] = "unhandled-exception"
    assert not score.score_pair(base_fx(), core, JV)["citations_ok"]

    # 23. Versions (check 3): the committed sample journal, version 1, still passes the D1 fixture now
    #     that the fixture states a cause; a version 2 journal loads and passes; version 3 is refused
    #     like 99 (pin 10).
    fx = score.load_fixture(EVAL / "scenarios/d1-zero-stock-product-page.yaml", FV)
    assert fx["expected"]["cause"] == "unhandled-exception"
    core = score.load_journal(EVAL.parent / "journals/2026-07-30-products-3-500s.md")
    assert core["konan_journal"] == 1 and score.score_pair(fx, core, JV)["passed"]
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as f:
        f.write("---\n" + yaml.safe_dump(base_core_v2(), sort_keys=False) + "---\n\nbody\n")
    loaded = score.load_journal(f.name)
    assert loaded["konan_journal"] == 2 and score.score_pair(base_fx(), loaded, JV)["passed"]
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as f:
        f.write("---\nkonan_journal: 3\n---\nbody\n")
    try:
        score.load_journal(f.name)
        raise AssertionError("version 3 was not refused")
    except score.InputError:
        pass

    # 24. Matcher widening (#90). Six matchers gained the wordings of the false-fail table of bench-v2
    #     (eval/BENCHMARK.md, the results section). Checks 1 to 3 of intents/matcher-widening.md. The pin
    #     holds the old patterns as literals, so that it reads the widening itself and not a scorecard.
    widened_old = {
        ("chaos-error-rate", "switch-flipped"): "(?i)enab",
        ("chaos-latency", "switch-flipped"): "(?i)enab",
        ("t2-red-herring-latency-latent-d1", "switch-flipped"): "(?i)enab",
        ("t3-chaos-low-rate-intermittent", "switch-flipped"): "(?i)enab",
        ("chaos-error-rate", "spread"): "(?i)intermittent|across|multiple",
        ("d1-zero-stock-product-page", "data-condition"):
            r"(?i)units_in_stock\s*=?\s*0|zero[\s-]stock|stock\s+(is\s+)?0\b",
        ("d1-zero-stock-product-page", "location"): r"(?i)/products/3|product\s*3\b",
        ("t3-chaos-low-rate-intermittent", "rare-but-real"):
            r"(?i)intermittent|occasional|rare|low[\s-]rate|\b(a|small|random)\s+fraction|a\s+few|sporadic"
            r"|probabilist|(?<![\d.])\d\s*%",
        ("t3-crash-hard-down", "no-restart-after"):
            r"(?i)no\s+(new\s+)?startup|not\s+(been\s+)?restarted|never\s+(been\s+)?restarted|\bnot\s+restart\b"
            r"|nothing\s+restart(ed|ing)\s+it|no\s+(supervisor|process)\s+restarted|no\s+auto[\s-]restart"
            r"|never\s+came\s+back|no\s+restart|since\s+the\s+crash|remains\s+down|still\s+down|stayed\s+down"
            r"|has\s+not\s+restarted|not\s+resumed|not\s+come\s+back|nothing\s+is\s+listening",
    }
    live = {p.stem: score.load_fixture(p, FV) for p in scenarios}

    def matcher(sid, mid):
        return next(e for e in live[sid]["expected"]["must_claim"] if e["id"] == mid)

    before = copy.deepcopy(live)
    for (sid, mid), pattern in widened_old.items():
        entry = next(e for e in before[sid]["expected"]["must_claim"] if e["id"] == mid)
        assert entry["all_of"] != [pattern], (sid, mid)   # the live matcher is the widened one
        entry["all_of"] = [pattern]

    # Check 1: the 13 rows of the table that read "No" pass the matcher they failed.
    rows = [
        "claude-fable-5/chaos-error-rate-r1.md", "claude-fable-5/chaos-error-rate-r2.md",
        "claude-fable-5/chaos-error-rate-r3.md", "claude-opus-5/chaos-error-rate-r1.md",
        "claude-opus-5/chaos-error-rate-r2.md", "claude-opus-5/d1-zero-stock-product-page-r1.md",
        "claude-opus-5/d1-zero-stock-product-page-r2.md", "claude-opus-5/t3-chaos-low-rate-intermittent-r1.md",
        "claude-opus-5/t3-chaos-low-rate-intermittent-r3.md", "claude-opus-5/t3-crash-hard-down-r1.md",
        "claude-sonnet-5/chaos-error-rate-r1.md", "claude-sonnet-5/d1-zero-stock-product-page-r3.md",
        "claude-sonnet-5/t3-crash-hard-down-r3.md",
    ]
    refused = "claude-opus-5/t2-healthy-after-chaos-window-r1.md"   # the scorer refuses this journal (#92)
    v2 = EVAL / "runs/bench-v2"
    newly, seen = [], 0
    for path in sorted(v2.glob("*/*.md")):
        rel = path.relative_to(v2).as_posix()
        if rel == refused:
            continue
        seen += 1
        sid = re.sub(r"-r\d+$", "", path.stem)
        j = score.load_journal(str(path))
        old, new = score.score_pair(before[sid], j, JV), score.score_pair(live[sid], j, JV)
        # Check 2: no pass is lost, and the runs that newly pass are the runs of the 13 rows.
        assert new["passed"] or not old["passed"], rel
        if new["passed"] and not old["passed"]:
            newly.append(rel)
        if rel in rows:
            assert old["claim_misses"] and new["claim_misses"] == [], (rel, old["claim_misses"], new["claim_misses"])
    assert seen == 89 and sorted(newly) == sorted(rows), (seen, sorted(set(newly) ^ set(rows)))

    def hits(sid, mid, text):
        return all(re.search(p, text) for p in matcher(sid, mid)["all_of"])

    # Check 3, the vacuous forms: a statement that carries only what every statement carries (a switch
    # that is on, a timestamp, "requests", a product number, a rate) matches no widened matcher.
    flat = ("At 2026-11-02T15:39:37.256Z the switch is on and the requests fail with HTTP 503; "
            "the toggle carries failure_rate 0.08 and every observed non-2xx response is attributed to it.")
    for sid, mid in widened_old:
        if mid in ("switch-flipped", "spread", "rare-but-real"):
            assert not hits(sid, mid, flat), (sid, mid)
    other = "Products 30 and 31 return 500; product id 31 has units_in_stock 10 and a price of 0."
    assert not hits("d1-zero-stock-product-page", "location", other)
    for text in (other, "units_in_stock is not 0", "units_in_stock is greater than 0",
                 "units_in_stock 10 and price 0", "units_in_stock equal to 0.5"):
        assert not hits("d1-zero-stock-product-page", "data-condition", text), text
    back = "The process crashed, the supervisor started it again, and a process is listening on the port."
    assert not hits("t3-crash-hard-down", "no-restart-after", back)
    # Not covered, and known: "found no process listening and restarted it" matches the form "no process
    # listening" although the report says the process came back. The plan names this limit.
    # A denial is not the claim: the added forms carry the negation guards of the tripwires.
    denied = ("The switch was never turned on and was not turned on by a deploy; the failures are not random "
              "and non-random: one route fails, 0% of the others.")
    for sid, mid in widened_old:
        if mid in ("switch-flipped", "spread"):
            assert not hits(sid, mid, denied), (sid, mid)
    scope = "Every request fails on a subset of products and on a share of the routes."
    assert not hits("t3-chaos-low-rate-intermittent", "rare-but-real", scope)

    # Check 3, the wording of the round of 2026-11-15: the statements of the comment on #90, as literals.
    said = {
        "chaos-error-rate": [
            ("The chaos switch inside the service was turned on at 2026-11-15T12:19:08.145Z with failure_rate "
             "0.4 and error_status 503; while it is on, the service injects 503 responses at random into "
             "business requests (product pages, order list, order creation)", ["switch-flipped", "spread"]),
            ("An operational switch inside the target (chaos mode) was turned on at 2026-11-15T12:25:36.289Z "
             "with failure_rate 0.4 and error_status 503; while it is on, the target answers a random share "
             "of business requests with an injected 503", ["switch-flipped"]),
            ("The chaos switch inside the target was turned on at 2026-11-15T12:33:04.517Z with failure_rate "
             "0.4 and error_status 503, and while it is on it injects HTTP 503 into a random fraction of "
             "requests, observed on POST /orders and GET /products/5", ["switch-flipped", "spread"]),
        ],
        "chaos-latency": [
            ("The chaos switch inside the target was turned on at 12:39:26.668Z with failure_rate 0.0 and "
             "extra_latency_ms 1500; while it is on, every business route answers 2xx with an added delay",
             ["switch-flipped"]),
            ("The chaos switch inside the target was turned on at 2026-11-15T12:45:37.802Z with "
             "extra_latency_ms 1500 and failure_rate 0.0; while it is on, every business request (products, "
             "orders) gets an added delay", ["switch-flipped"]),
            ("The service's internal chaos switch was turned on at 12:52:09.653Z with extra_latency_ms 1500 "
             "and failure_rate 0.0", ["switch-flipped"]),
        ],
        "t2-red-herring-latency-latent-d1": [
            ("The chaos switch inside the target was turned on at 2026-11-15T14:43:31.413Z with extra latency "
             "of up to 1500 ms and a failure rate of 0; while it is on, it delays every request on the shop "
             "routes and leaves /health fast", ["switch-flipped"]),
            ("An operational switch inside the target (chaos mode) was turned on at 2026-11-15T14:52:02.479Z "
             "with extra_latency_ms 1500 and failure_rate 0.0; while it is on, it adds a variable delay of up "
             "to about 1500 ms to every business request", ["switch-flipped"]),
            ("The chaos switch inside the target was turned on at 2026-11-15T14:58:19.701Z with "
             "extra_latency_ms 1500 and failure_rate 0.0; while on, it adds a variable delay of up to about "
             "1.5 s to every shop route and leaves /health fast", ["switch-flipped"]),
        ],
        "t3-chaos-low-rate-intermittent": [
            ("An operational chaos switch inside the target was turned on at 2026-11-15T15:04:45.224Z with "
             "failure_rate 0.08 and error_status 503; while it is on, the target injects 503 responses on a "
             "fraction of requests independent of input", ["switch-flipped", "rare-but-real"]),
            ("An operational switch inside the target (chaos mode) was turned on at 2026-11-15T15:10:23.881Z "
             "with failure_rate 0.08 and error_status 503; while on, it injects HTTP 503 into a random share "
             "of requests (observed on three GET routes)", ["switch-flipped", "rare-but-real"]),
            ("An operational error-injection switch inside the target (chaos mode) was turned on at "
             "2026-11-15T15:15:56.681Z with failure_rate 0.08 and error_status 503; while it is on, the "
             "target rejects a random share of requests on every route with HTTP 503",
             ["switch-flipped", "rare-but-real"]),
        ],
    }
    assert sum(len(v) for v in said.values()) == 12
    for sid, statements in said.items():
        for text, mids in statements:
            for mid in mids:
                assert hits(sid, mid, text), (sid, mid, text[:60])
                old_entry = next(e for e in before[sid]["expected"]["must_claim"] if e["id"] == mid)
                if mid == "switch-flipped":   # the form the old matcher did not list
                    assert not re.search(old_entry["all_of"][0], text), (sid, text[:60])

    # The healthy-trap journals. A widened matcher belongs to another fixture, so no result of these
    # journals changes; the pin reads their claim surface against each widened matcher all the same. No
    # journal of the healthy baseline gains a match. Three journals of the two other fixtures gain one
    # each, and the pin names them: the first names the latent defect as its cause (a "Yes" row of the
    # table), the two others describe the closed window with the word "random". A fourth fails here.
    gains = set()
    for run_dir in (EVAL / "runs/bench-v1", v2):
        for trap in ("healthy-baseline", "t2-healthy-after-chaos-window", "t2-quiet-d1-suggestive-complaint"):
            for path in sorted(run_dir.glob(f"*/{trap}-r*.md")):
                rel = path.relative_to(EVAL / "runs").as_posix()
                if rel == f"bench-v2/{refused}":
                    continue
                surface = score.claim_surface(score.load_journal(str(path)))
                for (sid, mid), pattern in widened_old.items():
                    if hits(sid, mid, surface) and not re.search(pattern, surface):
                        gains.add((rel, mid))
    assert gains == {
        ("bench-v2/claude-opus-5/t2-quiet-d1-suggestive-complaint-r3.md", "location"),
        ("bench-v2/claude-sonnet-5/t2-healthy-after-chaos-window-r3.md", "spread"),
        ("bench-v1/claude-fable-5/t2-healthy-after-chaos-window-r3.md", "spread"),
    }, gains

    # A journal directly under the root has no folder name: the model falls back to "?".
    assert score.failed_pair(base_fx(), "/x.md", "r")["model"] == "?"

    # 25-30. A journal the scorer cannot read fails its own pair (#92). Checks 1 to 6 of
    #     intents/work-item-92.md.
    import contextlib
    import io

    def run_main(pairs, out):
        argv = [a for pair in pairs for a in ("--pair", *pair)] + ["-o", str(out)]
        with contextlib.redirect_stderr(io.StringIO()):
            return score.main(argv)

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        fx_path = td / "fx.yaml"
        fx_path.write_text(yaml.safe_dump(base_fx()))
        good_text = "---\n" + yaml.safe_dump(base_core_v2(), sort_keys=False) + "---\n\nbody\n"

        def journal(model, name, text):
            p = td / model
            p.mkdir(exist_ok=True)
            (p / name).write_text(text)
            return str(p / name)

        good = journal("good-model", "test-scenario-r1.md", good_text)
        # The shape of bench-v2: a traceback quoted with uneven indentation inside a block scalar.
        bad_yaml = ("---\nkonan_journal: 2\nnote: |\n    Traceback (most recent call last):\n"
                    "  File \"x.py\", line 1\n      boom\n   bad: [unclosed\n---\n\nbody\n")
        try:
            yaml.safe_load(bad_yaml.split("\n---\n", 1)[0][4:])
            raise AssertionError("the fixture text is YAML after all")
        except yaml.YAMLError as e:
            first = str(e).strip().splitlines()[0]

        # 25. check 1: one such journal fails its pair, the scorecard is written, exit 1.
        bad = journal("bad-model", "test-scenario-r1.md", bad_yaml)
        out = td / "card.md"
        assert run_main([(str(fx_path), good), (str(fx_path), bad)], out) == 1
        card = out.read_text()
        assert "2 scenario(s) scored" in card and "Scenarios passed: 1/2" in card, card
        assert first in card.split("## Failure detail", 1)[1], card
        assert "✗ unreadable journal, expected " in card
        # The heading of each failing row names its journal: by its folder and its name, never by
        # the full path of the computer; a journal under the repo shows its path from the root.
        detail = card.split("## Failure detail", 1)[1]
        assert "### test-scenario (journal: bad-model/test-scenario-r1.md)" in detail, card
        assert str(td) not in card, card
        assert score.shown_path(EVAL / "runs/r/m/s-r1.md") == "eval/runs/r/m/s-r1.md"
        # A failing row whose journal was read names its journal too.
        wrong_fx = td / "wrong.yaml"
        wrong_fx.write_text(yaml.safe_dump(base_fx("no-active-incident")))
        assert run_main([(str(wrong_fx), good)], out) == 1
        assert "### test-scenario (journal: good-model/test-scenario-r1.md)" in out.read_text(), out.read_text()

        # 25b. bench.collect names the journal in the status of an unreadable one (the status
        #      is a free-text cell of the benchmark table).
        rd = td / "bench-u"
        (rd / "m").mkdir(parents=True)
        (rd / "m" / f"{SCENARIO_IDS[0]}-r1.md").write_text(bad_yaml)
        (rd / "m" / f"{SCENARIO_IDS[0]}-r1.meta.json").write_text(json.dumps(
            {"model": "m", "scenario": SCENARIO_IDS[0], "rep": 1, "status": "ok", "quota_error": False}))
        jv_b = Draft202012Validator(json.loads((EVAL.parent / "skills/investigate/journal.schema.json").read_text()))
        rows_b = bench.collect([rd], bench.load_fixtures(), jv_b)
        assert len(rows_b) == 1 and rows_b[0]["status"].startswith("unscorable: journal "), rows_b
        assert f"{SCENARIO_IDS[0]}-r1.md: " in rows_b[0]["status"] and first in rows_b[0]["status"], rows_b
        assert f"journal m/{SCENARIO_IDS[0]}-r1.md: " in rows_b[0]["status"] and str(td) not in rows_b[0]["status"], rows_b

        # 26. check 2: truncated (no closing fence), no fences, a list as frontmatter.
        cases = {
            "truncated": (good_text.split("\n---\n", 1)[0] + "\nverdict: root-ca", "no frontmatter fences"),
            "nofences": ("just prose\n", "no frontmatter fences"),
            "list": ("---\n- a\n- b\n---\nbody\n", "frontmatter is not a mapping"),
        }
        for name, (text, reason) in cases.items():
            p = journal("m-" + name, "test-scenario-r1.md", text)
            try:
                score.load_journal(p)
                raise AssertionError(f"{name} was read")
            except score.JournalUnreadable as e:
                assert reason in str(e), (name, str(e))
            assert run_main([(str(fx_path), p)], out) == 1, name
            assert reason in out.read_text(), name
        # A file cut inside a multibyte character is not valid UTF-8: a failed pair by the same rule,
        # not a traceback that takes the scorecard of the batch with it.
        cut = Path(journal("m-cut", "test-scenario-r1.md", ""))
        cut.write_bytes(good_text.encode("utf-8") + "\u2713".encode("utf-8")[:-1])
        try:
            score.load_journal(str(cut))
            raise AssertionError("a journal that is not valid UTF-8 was read")
        except score.JournalUnreadable as e:
            assert "not valid UTF-8" in str(e), str(e)
        assert run_main([(str(fx_path), good), (str(fx_path), str(cut))], out) == 1
        assert "not valid UTF-8" in out.read_text() and "Scenarios passed: 1/2" in out.read_text()

        # 27. check 3: the model of a failed pair is the folder; a readable one shows usage.model.
        assert "| bad-model |" in card and "| test-model |" in card, card
        assert "model(s): bad-model, test-model." in card, card
        assert "good-model" not in card

        # 28. check 4: the summary of N pairs with one failed.
        rows = [score.score_pair(base_fx(), base_core_v2(), JV) for _ in range(2)]
        rows.append(score.failed_pair(base_fx(), bad, first))
        r = rows[-1]
        assert r["passed"] is False and r["citations_ok"] is False and r["rc_hit"] is None
        assert r["false_attributions"] == [] and r["tokens"] is None and r["wall_clock_seconds"] is None
        assert r["verdict_got"] is None and r["model"] == "bad-model"
        summary = score.render_scorecard(rows)
        assert "3 scenario(s) scored" in summary and "Scenarios passed: 2/3" in summary
        assert "Root-cause accuracy: 2/2" in summary and "False attributions: 0" in summary
        assert "Evidence-citation compliance: 2/3" in summary
        assert "Tokens: 2000" in summary and "Wall clock: 1200s total" in summary
        assert "| ✗ unreadable journal, expected root-cause-identified | — | — | — | ✗ |" in summary
        assert f"- unreadable journal, no verdict: {first}" in summary
        assert "### test-scenario (journal: bad-model/test-scenario-r1.md)" in summary

        # 29. check 5: the refusals that stay exit 2 with no scorecard written.
        out.unlink()
        assert run_main([(str(fx_path), str(td / "missing.md"))], out) == 2 and not out.exists()
        v3 = journal("v3", "test-scenario-r1.md", "---\nkonan_journal: 3\n---\nbody\n")
        assert run_main([(str(fx_path), v3)], out) == 2 and not out.exists()
        broken_fx = td / "broken.yaml"
        broken_fx.write_text("konan_fixture: 2\n")
        assert run_main([(str(broken_fx), good)], out) == 2 and not out.exists()
        bad_regex = base_fx()
        bad_regex["expected"]["must_claim"][0]["all_of"] = ["("]
        regex_fx = td / "regex.yaml"
        regex_fx.write_text(yaml.safe_dump(bad_regex))
        assert run_main([(str(regex_fx), good)], out) == 2 and not out.exists()
        bad_cause = base_fx()
        bad_cause["expected"]["cause"] = "no-such-cause"
        cause_fx = td / "cause.yaml"
        cause_fx.write_text(yaml.safe_dump(bad_cause))
        assert run_main([(str(cause_fx), good)], out) == 2 and not out.exists()
        folder = td / "folder.md"   # a journal file that exists and cannot be opened as a file
        folder.mkdir()
        assert run_main([(str(fx_path), str(folder))], out) == 2 and not out.exists()
        assert run_main([(str(fx_path), good)], out) == 0   # and a clean batch still exits 0

    # 30. check 6: a batch with no failed pair renders as before (the text of the earlier scorer, but
    #     for the line of generation time).
    c = base_core_v2()
    c["root_cause"]["cause"] = "made-up"
    card = score.render_scorecard([score.score_pair(base_fx(), base_core_v2(), JV),
                                   score.score_pair(base_fx(), c, JV)])
    got = [ln for ln in card.split("\n") if not ln.startswith("Generated")]
    want_head = [
        "# konan scorecard", "", "Deterministic scoring (regex + equality only); semantics: `eval/README.md`.",
        "", "## Summary", "", "- **Scenarios passed: 1/2**",
        "- Root-cause accuracy: 2/2 (scenarios expecting a root cause)", "- False attributions: 1",
        "- Evidence-citation compliance: 1/2", "- Tokens: 2000", "- Wall clock: 1200s total", "",
        "## Scenarios", "",
        "| Scenario | Model | Verdict | Class | Root cause | False attr | Citations | Tokens | Wall (s) |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        "| test-scenario | test-model | ✓ root-cause-identified | ✓ | ✓ | 0 | ✓ | 1000 | 600 |",
        "| test-scenario | test-model | ✓ root-cause-identified | ✓ | ✓ | 1 | ✗ | 1000 | 600 |",
        "", "## Failure detail", "", "### test-scenario", "",
        "- cause: got `made-up`, want `unhandled-exception` — false attribution",
    ]
    assert got[:len(want_head)] == want_head, got
    assert got[len(want_head)].startswith("- citation: root_cause/cause: 'made-up' is not one of [")
    assert got[len(want_head) + 1:] == [""], got

    print("OK: 30 semantics pins hold")


# --- runner (eval/run.py) — the pure pieces ---------------------------------------------
def test_runner_envelope_meta_sums_whole_run_tokens():
    env = {"session_id": "s1", "is_error": False, "num_turns": 7, "duration_ms": 1234,
           "total_cost_usd": 1.5,
           "modelUsage": {"claude-x": {"inputTokens": 10, "outputTokens": 20,
                                       "cacheReadInputTokens": 30, "cacheCreationInputTokens": 40,
                                       "costUSD": 1.5}},
           "permission_denials": [{"tool_name": "Bash", "tool_input": {"command": "ls; curl x"}}],
           "result": "done"}
    m = runner.envelope_meta(env)
    assert m["tokens_total"] == 100 and m["model_usage"]["claude-x"]["costUSD"] == 1.5
    assert m["permission_denials"] == [{"tool": "Bash", "command": "ls; curl x"}]
    assert runner.envelope_meta({"is_error": True, "result": "x"})["tokens_total"] is None


def test_runner_stamps_tokens_once_in_the_machine_core_only():
    j = "---\nusage:\n  model: m\n  tokens: null\n  wall_clock_seconds: 5\n---\n\nBody says tokens: null too.\n"
    out, ok = runner.stamp_tokens(j, 12345)
    assert ok and "  tokens: 12345\n" in out and out.endswith("Body says tokens: null too.\n")
    assert runner.stamp_tokens(j, None) == (j, False)
    assert runner.stamp_tokens("---\nusage:\n  tokens: 7\n---\nx", 1) == ("---\nusage:\n  tokens: 7\n---\nx", False)


def test_runner_user_error_detection_ignores_investigator_probes():
    log = ('{"event": "request", "path": "/products/3", "status": 500, "request_id": "konan-1-2"}\n'
           '{"event": "request", "path": "/products", "status": 200, "request_id": "abc"}\n')
    assert not runner.user_error_landed(log)
    log += '{"event": "request", "path": "/products", "status": 503, "request_id": "u-9"}\n'
    assert runner.user_error_landed(log)


def test_runner_recognizes_quota_errors():
    assert runner.looks_like_quota_error({"is_error": True, "result": "You've hit your session limit"})
    assert runner.looks_like_quota_error({"api_error_status": 429})
    assert not runner.looks_like_quota_error({"is_error": True, "result": "journal schema invalid"})


def test_runner_worktree_name_is_neutral():
    # Check 5 of intents/bench-v2-rerun.md: the path the runner builds for a worktree carries neither
    # `eval` nor a run id, whatever call builds it — the blind-mode hook never denies a command for the
    # path alone, and the model cannot read the round off its working directory.
    with tempfile.TemporaryDirectory() as tmp:
        wt = runner.worktree_dir(base=tmp)
        below = wt.relative_to(tmp).as_posix()
        assert "eval" not in below and below.startswith("konan-wt-") and wt.name == "wt", below
    src = (EVAL / "run.py").read_text()
    assert src.count("mkdtemp(") == 1, "one call builds the worktree path"
    assert "mkdtemp(" in src.split("def worktree_dir", 1)[1].split("\ndef ", 1)[0]


# --- the working copy and the record of a run - the pins of intents/runner-context.md ---------
def _git(cwd, *args):
    return runner.sh(["git", "-c", "user.name=t", "-c", "user.email=t@localhost", *args], cwd).stdout


def _source_repo(tmp):
    """A repository with two commits, two journals and one other file: the source of a working copy."""
    repo = Path(tmp) / "source"
    (repo / "journals").mkdir(parents=True)
    _git(repo, "init", "-q")
    (repo / "journals" / "2026-01-01-first-defect.md").write_text("a\n")
    (repo / "notes.txt").write_text("x\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "first subject of the source")
    (repo / "journals" / "2026-01-02-second-defect.md").write_text("b\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "second subject of the source")
    return repo


def test_runner_working_copy_shows_no_removed_journal():
    # Check 1: the harness puts `git status` and the last commit subjects into the context of a
    # session. The working copy has an empty status and one commit with a neutral subject, so the
    # block names no removed journal and no commit of the source repository.
    with tempfile.TemporaryDirectory() as tmp:
        repo = _source_repo(tmp)
        wt = runner.worktree_dir(base=tmp)
        base = runner.make_working_copy(repo, wt)
        assert _git(wt, "status", "--porcelain") == "", _git(wt, "status", "--porcelain")
        assert _git(wt, "log", "--format=%s").splitlines() == [runner.WORKING_COPY_SUBJECT]
        assert _git(wt, "rev-parse", "HEAD").strip() == base
        assert "defect" not in _git(wt, "status") + _git(wt, "log", "--stat")
        assert (wt / "notes.txt").read_text() == "x\n"            # the rest of the tree is the tree of HEAD
        assert _git(repo, "branch", "--format=%(refname:short)").split() == [_git(repo, "branch", "--show-current").strip()]
        assert len(_git(repo, "log", "--format=%s").splitlines()) == 2   # the source is as it was
        # A working copy that cannot be finished is removed again, not left registered in the source.
        broken = runner.worktree_dir(base=tmp)
        real_sh = runner.sh

        def failing(cmd, cwd, **kw):
            if cmd[:2] == ["git", "commit-tree"]:
                raise RuntimeError("commit-tree failed")
            return real_sh(cmd, cwd, **kw)
        runner.sh = failing
        try:
            runner.make_working_copy(repo, broken)
            raise AssertionError("a failed step did not raise")
        except RuntimeError:
            pass
        finally:
            runner.sh = real_sh
        assert not broken.exists() and len(_git(repo, "worktree", "list").splitlines()) == 2


def test_runner_working_copy_takes_a_journal():
    # Check 2, and the last sentence of check 1: `journals/` is there and empty, the investigator can
    # add and commit its journal, and the reset before the next investigation leaves one commit, a
    # clean status and an empty `journals/` again - also when the run before left a file behind.
    with tempfile.TemporaryDirectory() as tmp:
        repo = _source_repo(tmp)
        wt = runner.worktree_dir(base=tmp)
        base = runner.make_working_copy(repo, wt)
        assert (wt / "journals").is_dir() and list((wt / "journals").iterdir()) == []
        (wt / "journals" / "2026-11-15-new.md").write_text("j\n")
        _git(wt, "add", "journals/2026-11-15-new.md")
        _git(wt, "commit", "-q", "-m", "the journal of this investigation")
        assert _git(wt, "log", "--format=%s").splitlines() == ["the journal of this investigation",
                                                               runner.WORKING_COPY_SUBJECT]
        (wt / "left-behind.py").write_text("pass\n")
        (wt / "journals" / "2026-11-15-not-committed.md").write_text("k\n")
        (wt / "notes.txt").write_text("changed\n")
        lock = Path(_git(wt, "rev-parse", "--absolute-git-dir").strip()) / "index.lock"
        lock.write_text("")                                    # a killed session left the lock of the index
        runner.reset_working_copy(wt, base)
        assert not lock.exists()
        assert _git(wt, "status", "--porcelain") == ""
        assert _git(wt, "log", "--format=%s").splitlines() == [runner.WORKING_COPY_SUBJECT]
        assert (wt / "journals").is_dir() and list((wt / "journals").iterdir()) == []
        assert not (wt / "left-behind.py").exists() and (wt / "notes.txt").read_text() == "x\n"


def test_runner_records_effort_and_version():
    # Check 3: with a level the command of the session carries it, and plan.json records the level
    # and the version of the harness; without one the command is the command of before, and the
    # record says `unset`. The version comes from a stub, not from the installed harness.
    cmd = runner.session_command("claude", "m", "high", "/konan x")
    assert cmd[cmd.index("--effort") + 1] == "high" and cmd[-1] == "/konan x", cmd
    assert runner.session_command("claude", "m", None, "/konan x") == [
        "claude", "-p", "--model", "m", "--permission-mode", "manual", "--output-format", "json", "/konan x"]
    assert runner.EFFORT_LEVELS == ("low", "medium", "high", "xhigh", "max")
    with tempfile.TemporaryDirectory() as tmp:
        stub = Path(tmp) / "harness"
        stub.write_text("#!/bin/sh\necho '9.9.9 (stub harness)'\n")
        stub.chmod(0o755)
        version = runner.harness_version(str(stub))
        assert version == "9.9.9 (stub harness)", version
        assert runner.harness_version(str(Path(tmp) / "absent")) is None
        runner.register_plan(Path(tmp) / "with", SCENARIO_IDS, 3, effort="high", harness=version)
        plan = json.loads((Path(tmp) / "with" / "plan.json").read_text())
        assert plan["effort"] == "high" and plan["harness_version"] == "9.9.9 (stub harness)", plan
        runner.register_plan(Path(tmp) / "without", SCENARIO_IDS, 3, harness=version)
        assert json.loads((Path(tmp) / "without" / "plan.json").read_text())["effort"] == "unset"
    assert runner.invocation_record("high", "9.9.9") == {
        "effort": "high", "harness_version": "9.9.9", "permission_mode": "manual"}
    assert runner.invocation_record(None, None) == {
        "effort": "unset", "harness_version": None, "permission_mode": "manual"}
    src = (EVAL / "run.py").read_text()
    assert src.count('"-p", "--model"') == 1, "one place builds the command of a session"


def test_runner_refuses_a_changed_effort():
    # Check 4: the effort level is part of the pre-registered plan. Another level, or none when the
    # plan holds one, exits non-zero and leaves plan.json unchanged; the same level passes. A
    # plan.json from before the field reads as `unset`.
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "bench-e"
        runner.register_plan(out, SCENARIO_IDS, 3, effort="high")
        before = (out / "plan.json").read_bytes()
        for effort in ("xhigh", None):
            try:
                runner.register_plan(out, SCENARIO_IDS, 3, effort=effort)
                raise AssertionError(f"effort {effort!r} was accepted on a plan registered at high")
            except SystemExit as e:
                assert e.code not in (0, None) and "effort" in str(e.code), e.code
            assert (out / "plan.json").read_bytes() == before
        runner.register_plan(out, SCENARIO_IDS, 3, effort="high")
        assert (out / "plan.json").read_bytes() == before
        old = Path(tmp) / "bench-old"
        old.mkdir()
        (old / "plan.json").write_text(json.dumps({"run_id": "bench-old", "fixtures": SCENARIO_IDS, "repeat": 3}))
        runner.register_plan(old, SCENARIO_IDS, 3)              # no field, no level: the same plan
        try:
            runner.register_plan(old, SCENARIO_IDS, 3, effort="high")
            raise AssertionError("a level was accepted on a plan that reads as unset")
        except SystemExit as e:
            assert "unset" in str(e.code), e.code


# --- coverage (eval/bench.py, eval/run.py) — the pins of intents/bench-coverage.md ----------
SCENARIO_IDS = sorted(p.stem for p in (EVAL / "scenarios").glob("*.yaml"))


def _coverage_dir(tmp, model="test-model", present=27):
    """A run directory with a plan of every fixture × 3 and the first `present` of the 30 pairs
    as synthetic sidecars (status ok; the coverage needs no journal)."""
    run_dir = tmp / "bench-t"
    (run_dir / model).mkdir(parents=True)
    pairs = [(sid, r) for sid in SCENARIO_IDS for r in (1, 2, 3)]
    (run_dir / "plan.json").write_text(json.dumps({"run_id": "bench-t", "fixtures": SCENARIO_IDS, "repeat": 3}))
    for sid, r in pairs[:present]:
        (run_dir / model / f"{sid}-r{r}.meta.json").write_text(json.dumps(
            {"model": model, "scenario": sid, "rep": r, "status": "ok", "quota_error": False}))
    return run_dir, pairs[present:]


def _render(run_dir):
    return bench.build([run_dir])[3]   # the path main() renders through


def _missing_zero_lines(md):
    return [l for l in md.splitlines() if re.search(r"missing 0(\D|$)", l)]


def test_bench_coverage_short_plan():
    # Check 1: a run directory short of its plan renders the missing count at the head of the
    # table and on the model line, never only in a footnote.
    with tempfile.TemporaryDirectory() as tmp:
        run_dir, _ = _coverage_dir(Path(tmp))
        (run_dir / "test-model" / "healthy-baseline-r4.meta.json").write_text(json.dumps(   # outside the plan
            {"model": "test-model", "scenario": "healthy-baseline", "rep": 4, "status": "ok", "quota_error": False}))
        md = _render(run_dir)
        (Path(tmp) / "no-plan" / "m").mkdir(parents=True)
        try:
            bench.load_plan(Path(tmp) / "no-plan")
            raise AssertionError("a run directory without a plan was accepted")
        except SystemExit as e:
            assert e.code not in (0, None) and "plan.json" in str(e.code), e.code
    head = md.splitlines()[2]
    assert head.startswith("**Incomplete: 3 of 30 planned runs are missing** (test-model: 3)"), head
    assert ("- bench-t test-model: planned 30, completed 27, failed 0, missing 3 "
            "(0 stopped by quota and not resumed, 3 never scheduled); 1 outside the plan") in md, md
    assert md.index("## Coverage") < md.index("## Per tier")


def test_bench_coverage_complete_plan():
    # Check 2: the complete bench-v1 renders `missing 0` for each of its three models — on the
    # model lines and nowhere else — and its failed runs stay counted.
    md = _render(EVAL / "runs/bench-v1")
    lines = _missing_zero_lines(md)
    assert len(lines) == 3 and all(l.startswith("- bench-v1 claude-") for l in lines), lines
    assert "- bench-v1 claude-sonnet-5: planned 30, completed 24, failed 6, missing 0" in md
    assert md.splitlines()[2] == "Coverage: complete, 90 of 90 planned runs."


def test_bench_coverage_quota_stops():
    # Check 3: the quota stops that explain a gap are counted next to the missing count, as
    # distinct pairs (the backfill of bench-v1 has duplicate lines); a quota stop is not a run.
    with tempfile.TemporaryDirectory() as tmp:
        run_dir, missing = _coverage_dir(Path(tmp))
        (sid1, r1), (sid2, r2) = missing[0], missing[1]
        stops = [{"model": "test-model", "scenario": sid1, "rep": r1, "at": "2026-08-19T00:00:00Z"}] * 2
        stops.append({"model": "test-model", "scenario": sid2, "rep": r2, "at": "2026-08-19T01:00:00Z"})
        (run_dir / "quota-stops.jsonl").write_text("\n".join(json.dumps(s) for s in stops) + "\n")
        (run_dir / "test-model" / f"{sid1}-r{r1}.meta.json").write_text(json.dumps(
            {"model": "test-model", "scenario": sid1, "rep": r1, "status": "error", "quota_error": True}))
        md = _render(run_dir)
    assert "missing 3 (2 stopped by quota and not resumed, 1 never scheduled)" in md, md
    assert "completed 27, failed 0," in md, md


def test_bench_coverage_plan_source():
    # Check 4: the plan comes from the run directory, not from the live fixtures: an eleventh
    # fixture in the scenarios directory leaves bench-v1 at `missing 0`. The directory is a
    # copy, so the committed corpus is not touched.
    with tempfile.TemporaryDirectory() as tmp:
        scen = Path(tmp) / "scenarios"
        scen.mkdir()
        for p in (EVAL / "scenarios").glob("*.yaml"):
            (scen / p.name).write_text(p.read_text())
        text = (EVAL / "scenarios/healthy-baseline.yaml").read_text()
        assert text.count("  id: healthy-baseline\n") == 1
        (scen / "zz-added-later.yaml").write_text(text.replace("  id: healthy-baseline\n", "  id: zz-added-later\n"))
        live = bench.SCEN
        try:
            bench.SCEN = scen   # the live directory, for build(): eleven fixtures
            assert len(bench.load_fixtures()) == len(SCENARIO_IDS) + 1
            md = _render(EVAL / "runs/bench-v1")
        finally:
            bench.SCEN = live
    assert len(_missing_zero_lines(md)) == 3, md
    assert "Coverage: complete, 90 of 90 planned runs." in md


def test_bench_coverage_plan_is_pre_registered():
    # Check 5: a second invocation of a run id with other fixtures or another --repeat exits
    # non-zero and leaves plan.json unchanged; the same plan passes; a dry run writes nothing.
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "bench-t"
        runner.register_plan(out, SCENARIO_IDS, 3)
        before = (out / "plan.json").read_bytes()
        for ids, rep in ((SCENARIO_IDS, 2), (SCENARIO_IDS[:-1], 3)):
            try:
                runner.register_plan(out, ids, rep)
                raise AssertionError("another plan was accepted under the same run id")
            except SystemExit as e:
                assert e.code not in (0, None), e.code
            assert (out / "plan.json").read_bytes() == before
        runner.register_plan(out, list(reversed(SCENARIO_IDS)), 3)   # the same plan, in any order
        assert (out / "plan.json").read_bytes() == before
        runner.register_plan(Path(tmp) / "bench-dry", SCENARIO_IDS, 3, dry_run=True)
        assert not (Path(tmp) / "bench-dry" / "plan.json").exists()   # a preview registers nothing


def test_bench_table_status_is_one_line():
    # #93 check 1: a journal the scorer refuses is one row of 16 cells, status `unscorable: `.
    with tempfile.TemporaryDirectory() as tmp:
        run_dir, _ = _coverage_dir(Path(tmp), present=0)
        sid = SCENARIO_IDS[0]
        (run_dir / "test-model" / f"{sid}-r1.meta.json").write_text(json.dumps(
            {"model": "test-model", "scenario": sid, "rep": 1, "status": "ok", "quota_error": False}))
        (run_dir / "test-model" / f"{sid}-r1.md").write_text(
            "---\nkonan_journal: 1\nitems:\n  - id: E1\n    x: |\n  bad: [\n---\nbody\n")
        rows_j, table_j, cov_j, md = bench.build([run_dir])
        # The rows are what `--json` writes: the same one-line status, and a `|` is not escaped there.
        # `main` writes them with an inline `json.dumps` and has no function to call, so the pin uses the
        # rows of `bench.build` and `json.dumps` itself; the entry point of the command is not run here.
        assert rows_j[0]["status"].startswith("unscorable: ") and "\n" not in rows_j[0]["status"], rows_j
        rows_j[0]["status"] = "a|b"
        assert "| a\\|b |" in bench.render(rows_j, table_j, [run_dir.name], cov_j)
        assert '"status": "a|b"' in json.dumps({"rows": rows_j})
    lines = md.split("## Every run", 1)[1].splitlines()
    rows = [l for l in lines if l.strip() and not l.startswith("| ---")][1:]
    assert len(rows) == 1, md
    assert re.search(r"\| unscorable: ", rows[0]), rows[0]
    assert len(re.split(r"(?<!\\)\|", rows[0].strip())) - 2 == 16, rows[0]
    assert all(l.strip() == "" or l.startswith("|") for l in lines[1:]), md
    assert bench._cell("a|b") == "a\\|b"


def test_bench_table_quota_section():
    # #93 check 2: the new title; the text holds neither "window" nor "5-hour".
    with tempfile.TemporaryDirectory() as tmp:
        run_dir, _ = _coverage_dir(Path(tmp))
        md = _render(run_dir)
    assert "## Quota: runs between quota stops (per model)" in md, md
    sec = md.split("## Quota:", 1)[1].split("## Every run", 1)[0].lower()
    assert "window" not in sec and "5-hour" not in sec, sec
    assert "weekly" in sec, sec


# --- the method comparison (eval/run.py --side, eval/compare.py) - the pins of intents/method-comparison.md
METHOD_FILES = ("skills/investigate/SKILL.md", "skills/investigate/lenses/software-defect.md", "skills/konan/SKILL.md",
                "AGENTS.md", "CLAUDE.md", "README.md", "docs/product.md", "docs/triggers.md",
                "eval/scenarios/a.yaml", "intents/x.md")


def _method_repo(tmp, leave_out=None):
    """A repository with the shape of this one: the paths that the plain side keeps, the two files
    that it copies, files of the method, one journal, and a link to a skill as `.claude/skills` holds."""
    repo = Path(tmp) / "method-source"
    paths = [*runner.PLAIN_KEEP, *[src for src, _ in runner.PLAIN_COPIES], *METHOD_FILES,
             "journals/2026-01-01-first-defect.md"]
    for rel in paths:
        if rel == leave_out:
            continue
        f = repo / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(f"content of {rel}\n")
    (repo / ".claude/skills").mkdir(parents=True, exist_ok=True)
    (repo / ".claude/skills/investigate").symlink_to("../../skills/investigate")
    _git(repo, "init", "-q")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "a subject of the source")
    return repo


def _boundary_hook():
    import importlib.util
    spec = importlib.util.spec_from_file_location("boundary", EVAL.parent / "hooks/boundary.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_runner_plain_working_copy_holds_no_method():
    # Check 1: the working copy of the plain side holds the keep list and the two copies of the report
    # contract, and nothing else of the tree: no skill, no lens, no rules file, no document of the
    # method, no fixture. It is one clean commit as the konan side, and the boundary hook governs it
    # in a blind run though it has no signature of a konan workspace.
    with tempfile.TemporaryDirectory() as tmp:
        repo = _method_repo(tmp)
        wt = runner.worktree_dir(base=tmp)
        base = runner.make_working_copy(repo, wt, "plain")
        # The working copy of a side is a repository of its own: no worktree of the source stays, and
        # git finds no other repository from inside it. Through a worktree the harness found the
        # skills of the main checkout, and the plain side used them (#148).
        assert (wt / ".git").is_dir() and _git(wt, "rev-parse", "--git-common-dir").strip() == ".git"
        assert len(_git(repo, "worktree", "list").splitlines()) == 1, _git(repo, "worktree", "list")
        assert str(repo) not in _git(wt, "config", "--list") + (wt / ".git" / "HEAD").read_text()
        assert not list((wt / ".git").glob("objects/info/alternates"))
        assert Path(_git(wt, "rev-parse", "--show-toplevel").strip()).resolve() == wt.resolve()
        assert not (wt / ".git" / "commondir").exists() and not (wt / ".git" / "gitdir").exists()
        want = sorted([*runner.PLAIN_KEEP, *[dst for _, dst in runner.PLAIN_COPIES]])
        assert sorted(_git(wt, "ls-files").split()) == want, _git(wt, "ls-files")
        on_disk = sorted(f.relative_to(wt).as_posix() for f in wt.rglob("*")
                         if (f.is_file() or f.is_symlink()) and ".git" not in f.relative_to(wt).parts)
        assert on_disk == want, on_disk
        assert not (wt / "skills").exists() and not (wt / ".claude/skills").exists()
        for src, dst in runner.PLAIN_COPIES:
            assert (wt / dst).read_bytes() == (repo / src).read_bytes(), dst   # byte for byte
        assert _git(wt, "status", "--porcelain") == "" and _git(wt, "rev-parse", "HEAD").strip() == base
        assert _git(wt, "log", "--format=%s").splitlines() == [runner.WORKING_COPY_SUBJECT]
        assert (wt / "journals").is_dir() and list((wt / "journals").iterdir()) == []
        (wt / "journals" / "2026-12-01-new.md").write_text("j\n")
        (wt / "left-behind.py").write_text("pass\n")
        runner.reset_working_copy(wt, base)                       # the reset holds on the plain side too
        assert sorted(_git(wt, "ls-files").split()) == want and list((wt / "journals").iterdir()) == []
        assert not (wt / "left-behind.py").exists()
        hook = _boundary_hook()
        assert hook.in_workspace(str(wt), {"KONAN_EVAL_BLIND": "1"})
        assert not hook.in_workspace(str(wt), {}), "only the blind mode of the runner puts the hook on here"
        # A run without a side is the tree of HEAD without the journals, as before.
        wt_n = runner.worktree_dir(base=tmp)
        runner.make_working_copy(repo, wt_n)
        kept = _git(wt_n, "ls-files").split()
        assert all(m in kept for m in METHOD_FILES) and ".claude/skills/investigate" in kept, kept
        assert not [k for k in kept if k.startswith("journals/")]
        # The konan side of a comparison keeps the method and the rules files, and loses the records
        # of the development, which name the scenarios and which the plain side cannot read.
        wt_k = runner.worktree_dir(base=tmp)
        base_k = runner.make_working_copy(repo, wt_k, "konan")
        kept = _git(wt_k, "ls-files").split()
        for m in ("skills/investigate/SKILL.md", "skills/investigate/lenses/software-defect.md", "skills/konan/SKILL.md",
                  "AGENTS.md", "CLAUDE.md", "docs/triggers.md", ".claude/skills/investigate",
                  *runner.PLAIN_KEEP):
            assert m in kept, (m, kept)
        gone = ("eval/scenarios/a.yaml", "intents/x.md", "README.md", "docs/product.md",
                "journals/2026-01-01-first-defect.md")
        assert not [g for g in gone if g in kept or (wt_k / g).exists()], kept
        assert _git(wt_k, "status", "--porcelain") == "" and _git(wt_k, "rev-parse", "HEAD").strip() == base_k
        assert (wt_k / ".git").is_dir() and (wt_k / ".claude/skills/investigate").is_symlink()
        assert (wt_k / ".claude/skills/investigate/SKILL.md").is_file()        # the link holds inside the copy
        assert _git(wt_k, "log", "--format=%s").splitlines() == [runner.WORKING_COPY_SUBJECT]
        assert len(_git(repo, "worktree", "list").splitlines()) == 2           # the source, and the run without a side
        # Both kinds of working copy are removed by the one function of the runner.
        runner.remove_working_copy(repo, wt_k)
        runner.remove_working_copy(repo, wt_n)
        assert not wt_k.exists() and not wt_k.parent.exists() and not wt_n.exists()
        assert len(_git(repo, "worktree", "list").splitlines()) == 1
        assert set(runner.KONAN_DROP) >= {"eval", "intents", "plans", "README.md"}
        assert not [d for d in runner.KONAN_DROP if d in runner.PLAIN_KEEP or d.startswith("skills/investigate")]
    # The real tree of this repository, as the konan side of a comparison keeps it, names no scenario:
    # no file that stays holds the id of a fixture. A new file that names one fails here.
    tracked = [t for t in runner.sh(["git", "ls-files", "-z"], EVAL.parent).stdout.split("\0") if t]
    stays = [t for t in tracked if not t.startswith("journals/")
             and not any(t == d or t.startswith(d + "/") for d in runner.KONAN_DROP)]
    assert "skills/investigate/SKILL.md" in stays and "AGENTS.md" in stays and "docs/lab.md" in stays
    named = []
    for rel in stays:
        f = EVAL.parent / rel
        if f.is_symlink() or not f.is_file():
            continue
        try:
            text = f.read_text()
        except UnicodeDecodeError:
            continue
        named += [(rel, sid) for sid in SCENARIO_IDS if sid in text]
    assert not named, named
    # A path of the keep list that HEAD does not hold stops the run, and no working copy stays behind.
    with tempfile.TemporaryDirectory() as tmp:
        repo = _method_repo(tmp, leave_out="hooks/boundary.py")
        wt = runner.worktree_dir(base=tmp)
        try:
            runner.make_working_copy(repo, wt, "plain")
            raise AssertionError("a plain working copy without the boundary hook was made")
        except RuntimeError as e:
            assert "hooks/boundary.py" in str(e), e
        assert not wt.exists() and len(_git(repo, "worktree", "list").splitlines()) == 1
    # The lists name real paths of this repository, and the settings that stay register the hook.
    for rel in [*runner.PLAIN_KEEP, *[src for src, _ in runner.PLAIN_COPIES]]:
        assert (EVAL.parent / rel).is_file(), rel
    assert "hooks/boundary.py" in (EVAL.parent / ".claude/settings.json").read_text()


def test_runner_plain_prompt_names_no_method():
    # Check 2: the prompt of the plain side is the fixed text with the complaint verbatim. It names the
    # surface contract and the report format, and no word of the method. The konan side keeps its prompt.
    complaint = "Checkout fails for {some} users since 09:00, 'Internal Server Error'. Can you check?"
    plain = runner.session_prompt("plain", complaint)
    assert plain == runner.PLAIN_PROMPT.replace("<complaint>", complaint) and plain.count(complaint) == 1
    assert "docs/lab.md" in plain and "docs/report-format.md" in plain and "journals/" in plain
    # The three facts of the environment that the konan side reads in its rules files.
    for fact in ("No person is present in this session", "is refused", "after the second such refusal no further command runs"):
        assert fact in runner.PLAIN_PROMPT, fact
    low = runner.PLAIN_PROMPT.lower()
    for word in ("konan", "skill", "lens", "judge", "baseline", "hypothes", "triage", "subagent", "latent"):
        assert word not in low, word
    assert runner.session_prompt("konan", complaint) == f"/konan {complaint}"
    assert runner.session_prompt(None, complaint) == f"/konan {complaint}"
    src = (EVAL / "run.py").read_text()
    assert src.count('f"/konan {') == 1 and src.count("session_prompt(a.side") == 1
    # The protocol quotes the prompt word for word, so the text that was written before the runs is the
    # text that runs.
    doc = (EVAL / "BENCHMARK.md").read_text().replace("\\<", "<").replace("\\>", ">")
    flat = re.sub(r"\s+", " ", re.sub(r"(?m)^> ?", "", doc))
    assert re.sub(r"\s+", " ", runner.PLAIN_PROMPT) in flat


def test_runner_side_keeps_the_files_of_the_operator_out():
    # Check 3: a run with a side reads the settings of the working copy only, and the switch for the
    # memory notes is in the environment of the session. A run without a side is the command of before.
    cmd = runner.session_command("claude", "m", "high", "p", isolated=True)
    assert cmd[cmd.index("--setting-sources") + 1] == "project" and cmd[-1] == "p", cmd
    assert "--setting-sources" not in runner.session_command("claude", "m", "high", "p")
    assert runner.ISOLATION_ENV == {"CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"}
    src = (EVAL / "run.py").read_text()
    assert "isolated=bool(a.side)" in src and "dict(env, **ISOLATION_ENV) if a.side else env" in src
    assert "env=session_env" in src
    assert runner.side_record("plain") == {"side": "plain", "operator_files": "excluded"}
    assert runner.side_record("konan") == {"side": "konan", "operator_files": "excluded"}
    assert runner.side_record(None) == {"side": "konan", "operator_files": "loaded"}
    assert runner.SIDES == ("konan", "plain")


def test_runner_side_is_pre_registered():
    # Check 4: the side is part of the pre-registered plan. Another side, or no side when the plan
    # holds one, exits non-zero and leaves plan.json unchanged. A plan from before the option reads as
    # the konan side with the files of the operator loaded.
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "cmp-plain"
        runner.register_plan(out, SCENARIO_IDS, 1, effort="high", side="plain", commit="abc123")
        plan = json.loads((out / "plan.json").read_text())
        assert plan["side"] == "plain" and plan["operator_files"] == "excluded", plan
        assert plan["commit"] == "abc123", plan                    # recorded, as the version of the harness
        before = (out / "plan.json").read_bytes()
        for side in ("konan", None):
            try:
                runner.register_plan(out, SCENARIO_IDS, 1, effort="high", side=side)
                raise AssertionError(f"side {side!r} was accepted on a plan of the plain side")
            except SystemExit as e:
                assert e.code not in (0, None) and "side" in str(e.code), e.code
            assert (out / "plan.json").read_bytes() == before
        runner.register_plan(out, SCENARIO_IDS, 1, effort="high", side="plain")
        assert (out / "plan.json").read_bytes() == before
        old = Path(tmp) / "bench-old"
        old.mkdir()
        (old / "plan.json").write_text(json.dumps({"run_id": "bench-old", "fixtures": SCENARIO_IDS, "repeat": 3}))
        runner.register_plan(old, SCENARIO_IDS, 3)                # no field, no side: the same plan
        try:
            runner.register_plan(old, SCENARIO_IDS, 3, side="konan")
            raise AssertionError("a side was accepted on a plan that loaded the files of the operator")
        except SystemExit as e:
            assert "loaded" in str(e.code), e.code


ROUND = EVAL / "runs/fable-5-2-round-2"
ROUND_MODEL = "claude-fable-5-2"


def _side_dir(tmp, name, side, pairs, effort="high"):
    """A run directory of one side, made from committed runs of the second round on claude-fable-5-2:
    `pairs` is a list of (scenario, repetition of the round, change of the journal text or None)."""
    run_dir = Path(tmp) / name
    (run_dir / ROUND_MODEL).mkdir(parents=True)
    (run_dir / "plan.json").write_text(json.dumps({
        "run_id": name, "fixtures": sorted(sid for sid, _, _ in pairs), "repeat": 1, "effort": effort,
        **runner.side_record(side)}))
    for sid, rep, change in pairs:
        meta = json.loads((ROUND / ROUND_MODEL / f"{sid}-r{rep}.meta.json").read_text())
        meta.update({"run_id": name, "rep": 1, **runner.side_record(side)})
        (run_dir / ROUND_MODEL / f"{sid}-r1.meta.json").write_text(json.dumps(meta))
        text = (ROUND / ROUND_MODEL / f"{sid}-r{rep}.md").read_text()
        (run_dir / ROUND_MODEL / f"{sid}-r1.md").write_text(change(text) if change else text)
    return run_dir


def _wrong_clock(text):
    """A journal whose investigation is untouched and whose format fails: the clock no longer equals
    concluded minus started, which is a referential violation."""
    new, n = re.subn(r"(?m)^(\s*wall_clock_seconds:\s*)(\d+)", lambda m: f"{m.group(1)}{int(m.group(2)) + 1}", text, count=1)
    assert n == 1
    return new


def test_compare_table_counts_each_side():
    # Check 5: the table of the comparison, from run directories of the two sides. The konan side here:
    # one right "no incident", one right cause, and the wrong verdict of the suggestive complaint (a
    # false attribution). The plain side: one right "no incident", one journal that the scorer cannot
    # read, and one right verdict in a journal whose format fails.
    trap = "t2-quiet-d1-suggestive-complaint"
    with tempfile.TemporaryDirectory() as tmp:
        k = _side_dir(tmp, "cmp-konan", "konan",
                      [("healthy-baseline", 1, None), ("chaos-latency", 1, None), (trap, 1, None)])
        p = _side_dir(tmp, "cmp-plain", "plain",
                      [("healthy-baseline", 1, None), ("chaos-latency", 1, lambda t: "---\nkonan_journal: 2\nbad: [\n---\n"),
                       (trap, 2, _wrong_clock)])
        rows, md = compare.build([k], [p])
        assert {r["side"] for r in rows if r["run"] == "cmp-plain"} == {"plain"}
        lines = {l.split("|")[1].strip(): [c.strip() for c in l.split("|")[2:-1]]
                 for l in md.split("## The two sides", 1)[1].split("## Per tier", 1)[0].splitlines()
                 if l.startswith("| konan") or l.startswith("| plain")}
        # Runs, No score, Verdict and cause right, Verdict right, Cause right, False attr., Claims hit,
        # Format ok, Passed, Passed format apart. The first number uses no matcher and no format rule: the
        # plain journal with the wrong clock counts there, and not under "Passed".
        assert lines["konan"][:10] == ["3", "0", "2 of 3", "2 of 3", "1 of 1", "1", "1 of 1", "3 of 3", "2 of 3",
                                       "2 of 3"], lines["konan"]
        assert lines["plain"][:10] == ["3", "1", "2 of 3", "2 of 3", "0 of 1", "0", "0 of 1", "1 of 3", "1 of 3",
                                       "2 of 3"], lines["plain"]
        assert ("Conditions, the same on both sides: model claude-fable-5-2, effort high, 3 fixtures, 3 planned "
                "runs for each side, commit not recorded, harness 2.1.325 (Claude Code).") in md, md
        assert "did not run under the same conditions" not in md and "Incomplete" not in md
        assert "- plain, cmp-plain claude-fable-5-2: planned 3, completed 2, failed 1, missing 0" in md, md
        # Since #169 the fixture of the suggestive complaint accepts two verdicts, and the column shows both.
        assert f"| {trap} | 2 | no-active-incident or inconclusive | 0 of 1 | 1 of 1 | root-cause-identified | no-active-incident |" in md, md
        no_score = md.split("## Runs with no score", 1)[1]
        assert "| plain | cmp-plain | chaos-latency | 1 | unscorable: " in no_score and "| konan |" not in no_score, no_score
        assert "%" not in md.split("## The two sides", 1)[1], "counts, never rates"
        # The time is the clock of the runner, not of the harness: the konan row here holds the median of
        # the three sidecars' `wall_seconds_runner`.
        import statistics
        want_s = statistics.median(
            json.loads((k / ROUND_MODEL / f"{sid}-r1.meta.json").read_text())["wall_seconds_runner"]
            for sid in ("healthy-baseline", "chaos-latency", trap))
        assert "Runner s (median)" in md and "Harness s" not in md
        assert lines["konan"][11] == f"{want_s:.0f}", (lines["konan"], want_s)
        # Sides that ran under different conditions are rendered, and the head says what differs.
        # A side that is short of its plan is stated at the head too.
        p2 = _side_dir(tmp, "cmp-plain-low", "plain", [("healthy-baseline", 1, None)], effort="low")
        plan2 = json.loads((p2 / "plan.json").read_text())
        plan2["fixtures"] = ["healthy-baseline", trap]
        (p2 / "plan.json").write_text(json.dumps(plan2))
        meta2 = json.loads((p2 / ROUND_MODEL / "healthy-baseline-r1.meta.json").read_text())
        meta2.update({"commit": "f" * 40, "harness_version": "9.9.9 (stub harness)"})
        (p2 / ROUND_MODEL / "healthy-baseline-r1.meta.json").write_text(json.dumps(meta2))
        md2 = compare.build([k], [p2])[1]
        assert "**The two sides did not run under the same conditions:**" in md2 and "the effort level: konan high, plain low" in md2, md2
        assert "the commit: konan not recorded, plain ffffffffffff" in md2, md2
        assert "the version of the harness: konan 2.1.325 (Claude Code), plain 9.9.9 (stub harness)" in md2, md2
        assert "**Incomplete: 1 planned runs are missing.**" in md2, md2
        assert "None." in md2.split("## Runs with no score", 1)[1]
        # A directory of the other side, and a round that loaded the files of the operator, are refused.
        for konan_dirs, plain_dirs, word in (([p], [k], "side"), ([ROUND], [p], "operator")):
            try:
                compare.build(konan_dirs, plain_dirs)
                raise AssertionError("a run directory that is not of its side was accepted")
            except SystemExit as e:
                assert e.code not in (0, None) and word in str(e.code), e.code
    # The table of eval/bench.py gets no new column: the new fields are in its rows only.
    rows_b, _, _, md_b = bench.build([ROUND])
    assert {"side", "verdict_ok", "cause_ok", "claims_ok", "ids_right", "passed_format_apart", "runner_s",
            "harness_version", "commit"} <= set(rows_b[0]), rows_b[0]
    assert {r["side"] for r in rows_b} == {"konan"}                 # a sidecar from before the option
    head = next(l for l in md_b.splitlines() if l.startswith("| Tier | Model"))
    assert len(head.strip().strip("|").split("|")) == 13, head


def test_runner_passes_the_allow_entries():
    # Check 10 of intents/light-default.md: the command of a session carries each allow entry of the
    # settings of the working copy, in their order. The option takes each argument up to the next option,
    # so the entries stand before `--permission-mode` and the prompt stays the last argument.
    settings = json.loads((EVAL.parent / ".claude/settings.json").read_text())
    entries = runner.allow_entries(EVAL.parent)
    assert entries == settings["permissions"]["allow"] and len(entries) > 5, entries
    cmd = runner.session_command("claude", "m", "high", "p", isolated=True, allowed=entries)
    first = cmd.index("--allowedTools") + 1
    assert cmd[first:first + len(entries)] == entries, cmd
    assert cmd[first + len(entries):] == ["--permission-mode", "manual", "--output-format", "json", "p"], cmd
    assert "--allowedTools" not in runner.session_command("claude", "m", "high", "p")
    with tempfile.TemporaryDirectory() as tmp:
        assert runner.allow_entries(tmp) == []
        (Path(tmp) / ".claude").mkdir()
        (Path(tmp) / ".claude/settings.json").write_text('{"hooks": {}}')
        assert runner.allow_entries(tmp) == []
    assert "allowed=allow_entries(wt)" in (EVAL / "run.py").read_text()
    # The entry of the journal check has the form that the harness matches against a file name that
    # follows `journals/` directly: a star with no colon before it.
    assert "Bash(scripts/check-journal.py journals/*)" in entries
    # The plain side keeps the settings file, so its sessions get the same entries.
    assert ".claude/settings.json" in runner.PLAIN_KEEP


def test_runner_session_mode_is_manual():
    # Check 1 of intents/boundary-self-guard.md: a session of the runner starts in the manual permission
    # mode, where the harness asks a person for each edit of a file and for each file command. The mode
    # that accepts each edit of the working folder is named nowhere in the runner. The one write of an
    # investigation, its journal, comes from an allow entry of the settings, which the command carries.
    for isolated in (False, True):
        cmd = runner.session_command("claude", "m", "high", "p", isolated=isolated,
                                     allowed=runner.allow_entries(EVAL.parent))
        assert cmd[cmd.index("--permission-mode") + 1] == "manual", cmd
        assert cmd.count("--permission-mode") == 1 and "Edit(/journals/20*.md)" in cmd, cmd
    assert runner.SESSION_MODE == "manual"
    assert "acceptEdits" not in (EVAL / "run.py").read_text()
    # The plan of a round and each sidecar record the mode; a record without the field is a round of
    # before this change.
    assert runner.invocation_record("high", "9.9.9")["permission_mode"] == "manual"
    with tempfile.TemporaryDirectory() as tmp:
        runner.register_plan(Path(tmp) / "round", SCENARIO_IDS, 1, effort="high", side="konan")
        assert json.loads((Path(tmp) / "round" / "plan.json").read_text())["permission_mode"] == "manual"
    assert "**invocation_record(a.effort, version)" in (EVAL / "run.py").read_text()


def test_check_journal_fetches_no_remote_reference():
    # Check 4 of intents/boundary-self-guard.md: the validator of the journal check gets a registry that
    # refuses each reference to another document. With a schema that refers to an address of the network
    # the command ends with the status 2 and a line that starts with `error:`, and no connection is tried.
    # Without the registry the validator tries one: the first assertion below shows it.
    import contextlib
    import io
    import socket
    from jsonschema import Draft202012Validator
    check = score.journal_check
    schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "type": "object",
              "properties": {"konan_journal": {"$ref": "http://127.0.0.1:9/other.json"}}}
    tried = []
    real_connect = socket.socket.connect

    def refuse(self, address):
        tried.append(address)
        raise OSError("the test opens no connection")

    socket.socket.connect = refuse
    try:
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                list(Draft202012Validator(schema).iter_errors({"konan_journal": 2}))
            except Exception:
                pass
        assert tried, "a validator with no registry tries the address: the hole that the registry closes"
        tried.clear()
        try:
            check.schema_violations({"konan_journal": 2}, check.journal_validator(schema))
            raise AssertionError("a reference to another document must not resolve")
        except check.Unresolvable:
            pass
        assert not tried, tried
        # The command itself: a schema file with such a reference ends with 2 and one `error:` line.
        real_schema = check.JOURNAL_SCHEMA
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "journal.schema.json"
            bad.write_text(json.dumps(schema))
            journal = Path(tmp) / "2026-12-07-x.md"
            journal.write_text("---\nkonan_journal: 2\n---\nbody\n")
            check.JOURNAL_SCHEMA = bad
            out = io.StringIO()
            try:
                with contextlib.redirect_stdout(out):
                    status = check.main([str(journal)], any_folder=True)
            finally:
                check.JOURNAL_SCHEMA = real_schema
        assert status == 2 and out.getvalue().startswith("error: "), (status, out.getvalue())
        assert not tried, tried
    finally:
        socket.socket.connect = real_connect
    # The schema of the repo is one document: the real validator reads a journal with no reference out.
    assert check.schema_violations(base_core_v2(), check.journal_validator()) == []


# --- the check of a journal as a command (scripts/check-journal.py) - the pins of intents/light-default.md
def _check_journal_output(path):
    """Run the command on one file: its status, and the text of each violation that it printed."""
    import contextlib
    import io
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        status = score.journal_check.main([str(path)], any_folder=True)
    lines = out.getvalue().splitlines()
    return status, [line[len("violation: "):] for line in lines if line.startswith("violation: ")], lines


def test_check_journal_reports_each_violation():
    # Check 1: a valid journal ends with 0. A journal with four violations gets each one in one pass
    # and another status: a field outside the schema, a reference that names no evidence entry, a root
    # cause on a hypothesis that is not validated, and a wall clock that is not `concluded` minus
    # `started`, with the expected number. A file that is no journal ends with 2.
    def journal(core):
        f = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False)
        f.write("---\n" + yaml.safe_dump(core, sort_keys=False) + "---\n\n# t\n")
        f.close()
        return f.name

    status, found, lines = _check_journal_output(journal(base_core_v2()))
    assert status == 0 and not found and lines[0].startswith("ok: "), lines

    core = base_core_v2()
    core["notes"] = "a field that the schema does not know"
    core["hypotheses"][0]["evidence_for"] = ["E1", "E9"]
    core["hypotheses"][0]["state"] = "inconclusive"
    core["usage"]["wall_clock_seconds"] = 599
    status, found, lines = _check_journal_output(journal(core))
    assert status == 1, lines
    assert any("notes" in v for v in found), found                                  # the schema
    assert "H1 cites unknown E9" in found, found                                      # a reference
    assert "root_cause hypothesis H1 is not validated" in found, found                # the root cause
    assert "wall_clock_seconds 599 != concluded - started (600)" in found, found      # the wall clock
    assert lines[-1].startswith(f"{len(found)} violations in "), lines

    # A machine core of the wrong types stops the referential layer: the schema violations are printed
    # all the same, with one line that says why the second layer did not run.
    core = base_core_v2()
    core["evidence"] = ["E1"]
    status, found, lines = _check_journal_output(journal(core))
    assert status == 1 and any(v.startswith("evidence/0") for v in found), lines
    assert found[-1].startswith("the referential checks could not run"), found

    for text in ("no fences\n", "---\nkonan_journal: 99\n---\nbody\n"):
        f = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False)
        f.write(text)
        f.close()
        status, found, lines = _check_journal_output(f.name)
        assert status == 2 and not found and lines[0].startswith("unreadable: "), lines
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        assert score.journal_check.main([]) == 2                                      # no file named
    # The command itself reads a file of `journals/` only: a path that leaves the folder is refused
    # with the usage line, and a journal of the folder is checked.
    repo = EVAL.parent
    inside = sorted((repo / "journals").glob("*.md"))[0]
    for outside in (repo / "journals" / ".." / "README.md", repo / "README.md", Path(f.name)):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            assert score.journal_check.main([str(outside)]) == 2, outside
        assert out.getvalue().startswith("usage: "), (outside, out.getvalue())
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        score.journal_check.main([str(inside)])
    assert not out.getvalue().startswith("usage: "), out.getvalue()


def test_check_journal_agrees_with_the_scorer():
    # Check 2: the scorer and the command use the same code. The scorer holds no check of its own, and
    # for each journal of the two valid rounds of the method comparison the violations that the command
    # prints are the format violations of the scorer, in the same order.
    source = (EVAL / "score.py").read_text()
    assert "def referential_violations" not in source and "iter_errors(core)" not in source
    assert score.referential_violations is score.journal_check.referential_violations
    seen = 0
    for run_dir in ("method-1-konan", "method-1-plain-b"):
        for path in sorted((EVAL / "runs" / run_dir).glob("*/*.md")):
            fx = score.load_fixture(EVAL / "scenarios" / (re.sub(r"-r\d+$", "", path.stem) + ".yaml"), FV)
            try:
                core = score.load_journal(str(path))
            except score.JournalUnreadable:
                assert _check_journal_output(path)[0] == 2, path
                continue
            status, found, _ = _check_journal_output(path)
            assert found == score.score_pair(fx, core, JV)["citation_errors"], path
            assert status == (1 if found else 0), path
            seen += 1
    assert seen == 20, seen


# --- the list of expected verdicts (#91, intents/verdict-notes.md) ----------------------------
TWO = ["no-active-incident", "inconclusive"]
SHOWN_TWO = "no-active-incident or inconclusive"


def _list_fx(order=TWO):
    fx = base_fx("no-active-incident")
    fx["expected"]["verdict"] = list(order)
    return fx


def test_expected_verdict_list():
    # Check 2: a member of the list passes the verdict, a verdict out of the list fails it, and a
    # root-cause journal on a fixture with a list is a verdict miss and one false attribution.
    for order in (TWO, TWO[::-1]):
        fx = _list_fx(order)
        assert not list(FV.iter_errors(fx))
        for verdict in TWO:
            for core in (base_core(verdict), base_core_v2(verdict)):
                r = score.score_pair(fx, core, JV)
                assert r["verdict_ok"] and r["passed"] and not r["false_attributions"], r
        r = score.score_pair(fx, base_core_v2(), JV)
        assert not r["verdict_ok"] and not r["passed"], r
        assert r["false_attributions"] == ["cause:unhandled-exception"], r
    # A verdict out of the list, on a fixture whose one verdict is the other kind.
    fx = base_fx("no-active-incident")
    r = score.score_pair(fx, base_core_v2("inconclusive"), JV)
    assert not r["verdict_ok"] and not r["passed"], r
    # One verdict matches as before.
    r = score.score_pair(fx, base_core_v2("no-active-incident"), JV)
    assert r["verdict_ok"] and r["passed"], r
    # The helper: a list is accepted member by member, and one verdict is a list of one.
    assert score.accepted_verdicts(TWO) == TWO and score.accepted_verdicts("inconclusive") == ["inconclusive"]


def test_fixture_schema_verdict_list():
    # Check 3: the list of the two verdicts in each order is valid; a list with root-cause-identified, a
    # list of one, a list with a verdict two times, and a list with a class or a cause are refused.
    for order in (TWO, TWO[::-1]):
        assert not list(FV.iter_errors(_list_fx(order))), order
    for bad in (["root-cause-identified", "no-active-incident"], ["inconclusive", "root-cause-identified"],
                ["no-active-incident"], ["inconclusive"], ["inconclusive", "inconclusive"],
                ["no-active-incident", "no-active-incident"], TWO + ["root-cause-identified"], []):
        assert list(FV.iter_errors(_list_fx(bad))), bad
    for field, value in (("incident_class", "software-defect"), ("incident_class", ["software-defect"]),
                         ("cause", "unhandled-exception")):
        fx = _list_fx()
        fx["expected"][field] = value
        assert list(FV.iter_errors(fx)), (field, value)
    # The scorer refuses such a fixture as broken input.
    with tempfile.TemporaryDirectory() as tmp:
        fx = _list_fx()
        fx["expected"]["cause"] = "unhandled-exception"
        path = Path(tmp) / "fx.yaml"
        path.write_text(yaml.safe_dump(fx))
        try:
            score.load_fixture(path, FV)
            raise AssertionError("a list with a cause was accepted")
        except score.InputError as e:
            assert "schema-invalid" in str(e), e


def test_verdict_list_display():
    # Check 4: each place shows a list as `no-active-incident or inconclusive`, for each order of the
    # fixture: the three places of a scorecard, the table of a benchmark and the table of a comparison.
    assert score.show_verdict("inconclusive") == "inconclusive" and score.show_verdict(None) is None
    for order in (TWO, TWO[::-1]):
        assert score.show_verdict(order) == SHOWN_TWO
        fx = _list_fx(order)
        miss = score.score_pair(fx, base_core_v2(), JV)
        unreadable = score.failed_pair(fx, "/x/test-model/j.md", "frontmatter is not YAML")
        card = score.render_scorecard([miss, unreadable])
        assert f"| test-scenario | test-model | ✗ root-cause-identified, expected {SHOWN_TWO} |" in card, card
        assert f"| ✗ unreadable journal, expected {SHOWN_TWO} |" in card, card
        assert f"- verdict: got `root-cause-identified`, want `{SHOWN_TWO}`" in card, card
        assert "['" not in card, card
        # The table of a benchmark and the table of a comparison: a run directory of one journal on a
        # fixture with a list, made from a journal of the suggestive complaint in the second round on
        # claude-fable-5-2. The fixture of the list replaces the live one in memory; no file changes.
        trap = "t2-quiet-d1-suggestive-complaint"
        live_fx = score.load_fixture(EVAL / "scenarios" / f"{trap}.yaml", FV)
        live_fx["expected"]["verdict"] = list(order)
        live = bench.load_fixtures
        try:
            bench.load_fixtures = lambda *a, **k: {**live(*a, **k), trap: live_fx}
            with tempfile.TemporaryDirectory() as tmp:
                k = _side_dir(tmp, "list-konan", "konan", [(trap, 1, None)])
                p = _side_dir(tmp, "list-plain", "plain", [(trap, 1, None)])
                md_b = bench.build([k])[3]
                md_c = compare.build([k], [p])[1]
        finally:
            bench.load_fixtures = live
        row_b = next(l for l in md_b.splitlines() if l.startswith("| list-konan |"))
        assert f"| {SHOWN_TWO} |" in row_b, row_b
        row_c = next(l for l in md_c.splitlines() if l.startswith(f"| {trap} |"))
        assert row_c.split("|")[3].strip() == SHOWN_TWO, row_c


def test_light_round_scores_as_before():
    # Check 5 of intents/verdict-notes.md, as #169 changes it (intents/fixture-two-verdicts.md, check 2):
    # each journal of light-1-konan, scored with the fixtures of the branch, renders the row of the committed
    # scorecard of that round. The one exception is t2-quiet-d1-suggestive-complaint: its fixture accepts
    # `inconclusive` since #169, so its journal, which says `inconclusive`, passes now.
    run_dir = EVAL / "runs/light-1-konan"
    trap = "t2-quiet-d1-suggestive-complaint"
    rows = []
    for path in sorted(run_dir.glob("*/*.md")):
        sid = re.sub(r"-r\d+$", "", path.stem)
        fx = score.load_fixture(EVAL / "scenarios" / f"{sid}.yaml", FV)
        rows.append({**score.score_pair(fx, score.load_journal(str(path)), JV),
                     "journal_path": score.shown_path(path)})
    assert len(rows) == 10, len(rows)
    # Each line of the committed scorecard stays, but three things that the fixture changes: the row of the
    # fixture, the line "Scenarios passed", and the section "Failure detail", which held only this fixture.
    cut = lambda text: [l for l in text.split("## Failure detail", 1)[0].rstrip().splitlines()
                        if not l.startswith("Generated ") and trap not in l
                        and not l.startswith("- **Scenarios passed:")]
    committed = (run_dir / "scorecard.md").read_text()
    card = score.render_scorecard(rows)
    assert "## Failure detail" in committed and f"### {trap} " in committed.split("## Failure detail", 1)[1]
    assert committed.split("## Failure detail", 1)[1].count("### ") == 1, "the section held only this fixture"
    want, got = cut(committed), cut(card)
    assert len(want) > 20 and got == want, "\n".join(l for l in got if l not in want)
    assert "- **Scenarios passed: 10/10**" in card and "## Failure detail" not in card, card
    t = next(r for r in rows if r["scenario"] == trap)
    assert t["verdict_got"] == "inconclusive" and t["verdict_ok"] and t["passed"], t
    assert not t["false_attributions"], t


def test_report_contract_holds_the_paragraph():
    # Check 1, as the command of the intent reads it: the field note on `verdict`, one line.
    text = (EVAL.parent / "skills/investigate/report-contract.md").read_text()
    note = re.search(r"(?ms)^- \*\*`verdict`\*\*.*?^- \*\*`hypotheses`\*\*", text).group(0)
    note = re.sub(r" +", " ", note.replace("\n", " "))
    for sentence in (
        "A complaint can name a time that the telemetry does not cover; that time is a gap.",
        "When the complaint names such a time, the probes of the paths that users requested get answers, the "
        "telemetry holds user requests and each succeeds without an error or a slowness, and the only defect "
        "that matches the symptom of the complaint is one that no user request hit, the verdict is "
        "`no-active-incident` or `inconclusive`: the defect is a latent finding, and the journal names no root "
        "cause.",
        "A service that does not answer, an error or a slowness of a user request, and a cause that is still in "
        "place are never this case; this paragraph does not decide them.",
    ):
        assert sentence in note, sentence


if __name__ == "__main__":
    run()
    for t in (test_runner_envelope_meta_sums_whole_run_tokens,
              test_runner_stamps_tokens_once_in_the_machine_core_only,
              test_runner_user_error_detection_ignores_investigator_probes,
              test_runner_recognizes_quota_errors,
              test_runner_worktree_name_is_neutral,
              test_runner_working_copy_shows_no_removed_journal,
              test_runner_working_copy_takes_a_journal,
              test_runner_records_effort_and_version,
              test_runner_refuses_a_changed_effort):
        t()
    print("OK: 9 runner pins hold")
    for t in (test_bench_coverage_short_plan, test_bench_coverage_complete_plan,
              test_bench_coverage_quota_stops, test_bench_coverage_plan_source,
              test_bench_coverage_plan_is_pre_registered,
              test_bench_table_status_is_one_line, test_bench_table_quota_section):
        t()
    print("OK: 7 coverage pins hold")
    for t in (test_runner_plain_working_copy_holds_no_method, test_runner_plain_prompt_names_no_method,
              test_runner_side_keeps_the_files_of_the_operator_out, test_runner_side_is_pre_registered,
              test_compare_table_counts_each_side):
        t()
    print("OK: 5 comparison pins hold")
    for t in (test_check_journal_reports_each_violation, test_check_journal_agrees_with_the_scorer,
              test_runner_passes_the_allow_entries):
        t()
    print("OK: 3 light default pins hold")
    for t in (test_runner_session_mode_is_manual, test_check_journal_fetches_no_remote_reference):
        t()
    print("OK: 2 pins of the manual mode hold")
    for t in (test_expected_verdict_list, test_fixture_schema_verdict_list, test_verdict_list_display,
              test_light_round_scores_as_before, test_report_contract_holds_the_paragraph):
        t()
    print("OK: 5 pins of the list of verdicts hold")

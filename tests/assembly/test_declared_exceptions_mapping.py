"""The declared exceptions, mapped: each of the 11 rules that reach assembly only as a declared exception
(`written-form`, `configuration`, `exception`) is either mapped to a kind of DC-10 or DC-11, or stands as declared.

`docs/rule-form/declared-exceptions-mapping.md` holds the decision table. These tests hold the table, SCAT's declaration
(`rules.ini`), the closed set of declared exceptions, the registry and the contract texts to one another, so that a verdict
cannot drift from the declaration it is about: a rule that maps is declared under its kind and no exception is
left for it; a rule that does not map is declared under the kind of its exception, with its reason and a proposal (not adopted unless the ACE says so); a declared-exception
kind that no rule uses is not kept; and a proposal never changes the closed set of DC-10 here.
"""

import re
from dataclasses import replace
from pathlib import Path

import pytest
from scat_tools import pairing as scat
from scat_tools.checks.problem import REGISTRY

from byoo.assembly import check
from byoo.assembly.domain import CONSTRAINT_KINDS, DECLARED_EXCEPTIONS, FAMILIES, check_domain

ROOT = Path(__file__).resolve().parents[2]
TABLE = ROOT / "docs/rule-form/declared-exceptions-mapping.md"
CONTRACT = ROOT / "docs/contracts/domain-contract.md"
CHECKS_DOC = ROOT / "docs/contracts/assembly-checks.md"

# The 11 rules the declared exceptions of WP5c-U10 were built for (its record: work-packages/WP5c-decisions.md).
EXCEPTION_RULES = {
    "written-form": {
        "SCAT-FM-PARSE",
        "SCAT-FM-SHAPE",
        "SCAT-TABLE-HEADER",
        "SCAT-TABLE-ROW",
        "SCAT-STATEMENT",
    },
    "configuration": {"SCAT-MODE-CONFIG", "SCAT-CAP-CONFIG", "SCAT-OLD-SHAPE"},
    "exception": {"SCAT-BROADER", "SCAT-CAP", "SCAT-NARRATIVE-PARTS"},
}
ALL_EXCEPTION_RULES = set().union(*EXCEPTION_RULES.values())
# declared as an exception from the start, not one of the 11 (WP5d-U8): its row is in the table, and the rule is
# held to the same checks
LATER = {"exception": {"SCAT-RECORDS"}}
ROW = re.compile(r"^\| `(SCAT-[A-Z-]+)` \|(.*)\|\s*$")


def rows() -> dict[str, dict[str, str]]:
    out = {}
    for line in TABLE.read_text(encoding="utf-8").splitlines():
        m = ROW.match(line)
        if m:
            cells = [c.strip() for c in m.group(2).split("|")]
            assert len(cells) == 6, line
            current, candidate, covers, verdict, evidence, proposal = cells
            assert m.group(1) not in out, f"two rows for {m.group(1)}"
            out[m.group(1)] = {
                "current": current.strip("`"),
                "candidate": candidate,
                "covers": covers,
                "verdict": verdict,
                "evidence": evidence,
                "proposal": proposal,
            }
    return out


def mapped(r: dict[str, str]) -> bool:
    assert r["verdict"] in ("maps", "does not map"), r
    return r["verdict"] == "maps"


def test_the_table_has_one_row_for_each_of_the_11_rules_declared_as_exceptions():
    assert (
        set(rows()) == ALL_EXCEPTION_RULES | LATER["exception"] and len(ALL_EXCEPTION_RULES) == 11
    )


@pytest.mark.parametrize("rule", sorted(ALL_EXCEPTION_RULES))
def test_each_row_states_its_evidence_and_agrees_with_the_declaration(rule):
    r = rows()[rule]
    declared = REGISTRY.rules[rule].kind
    assert r["evidence"] and r["candidate"]
    # the conditions the nearest kind covers, counted from the rule: "n of m"
    got = re.match(r"(\d+) of (\d+)\b", r["covers"])
    assert got and int(got.group(1)) <= int(got.group(2)), r["covers"]
    was = next(k for k, ids in EXCEPTION_RULES.items() if rule in ids)
    assert r["current"] == was  # the kind the exception was built with
    if mapped(r):
        # the kind is a kind of DC-10 or DC-11, the rule is declared under it, and no exception is left for it
        assert declared == r["candidate"].strip("`")
        assert declared in CONSTRAINT_KINDS + FAMILIES
        assert declared not in DECLARED_EXCEPTIONS
        assert r["proposal"] in ("-", "")
    else:
        # the rule stays declared under its exception kind, with a proposal that names a way on
        assert declared == was and declared in DECLARED_EXCEPTIONS
        assert declared in REGISTRY.exceptions and REGISTRY.exceptions[declared].strip()
        assert re.search(
            r"exception kept|add (?:the )?(?:DC-10 kind|DC-11 family) `[a-z-]+`", r["proposal"]
        )


@pytest.mark.parametrize("rule", sorted(ALL_EXCEPTION_RULES))
def test_a_rule_is_accepted_by_assembly_under_its_declared_kind(rule):
    d = scat.PAIRING.domain
    both = {c.id: c.kind for c in d.constraints} | {k.id: k.family for k in d.completeness}
    assert both[rule] == REGISTRY.rules[rule].kind
    assert check_domain(d) == () and check(scat.PAIRING).accepted
    if (
        REGISTRY.rules[rule].kind in DECLARED_EXCEPTIONS
    ):  # not recorded, it is refused and by RR-41 alone
        bare = replace(d, exceptions={k: v for k, v in d.exceptions.items() if k != both[rule]})
        got = [r for r in check_domain(bare) if rule in r.where]
        assert got and {r.id for r in got} == {"RR-41"}


def test_no_exception_is_kept_that_no_rule_uses_and_the_set_is_what_the_verdicts_leave():
    left = {
        r["current"]: [
            i for i, x in rows().items() if x["current"] == r["current"] and not mapped(x)
        ]
        for r in rows().values()
    }
    used_in_rules = {r.kind for r in REGISTRY.rules.values() if r.kind in DECLARED_EXCEPTIONS}
    assert used_in_rules == {k for k, ids in left.items() if ids}
    assert set(DECLARED_EXCEPTIONS) == used_in_rules  # none that is unused; none that is missing
    for rec in check(scat.PAIRING).exceptions:
        assert rec.used_by, f"exception {rec.kind} is recorded and used by no constraint"
    kinds = {r.kind for r in REGISTRY.rules.values()}
    assert {k for k in REGISTRY.exceptions if k not in kinds} == set()
    assert {i for i, r in REGISTRY.rules.items() if r.kind in DECLARED_EXCEPTIONS} == {
        i for i, r in rows().items() if not mapped(r)
    }


def test_a_proposal_is_a_proposal_the_closed_set_of_dc_10_and_dc_11_is_unchanged_here():
    contract = CONTRACT.read_text(encoding="utf-8")
    (dc10,) = [ln for ln in contract.splitlines() if ln.startswith("| DC-10 |")]
    assert (
        "field presence; value in a value set; cardinality of a reference; reference resolves;"
        in dc10
    )
    for r in rows().values():
        for kind in re.findall(
            r"add (?:the )?(?:DC-10 kind|DC-11 family) `([a-z-]+)`", r["proposal"]
        ):
            assert kind not in CONSTRAINT_KINDS + FAMILIES and kind not in DECLARED_EXCEPTIONS
            assert f"`{kind}`" not in dc10


def test_the_rr_41_row_and_open_point_1_say_what_was_mapped_and_what_stays_declared():
    n = sum(mapped(r) for r in rows().values())
    said = f"WP5e-F1 mapped {n} of 11"
    (rr41,) = [
        ln
        for ln in CHECKS_DOC.read_text(encoding="utf-8").splitlines()
        if ln.startswith("| RR-41 |")
    ]
    point = re.search(
        r"1\. \*\*Rules about the written form.*?(?=\n2\. )",
        CONTRACT.read_text(encoding="utf-8"),
        re.DOTALL,
    )
    assert point
    for text in (rr41, point.group(0)):
        flat = " ".join(text.split())
        assert said in flat and "docs/rule-form/declared-exceptions-mapping.md" in flat
        assert "declared exceptions" in flat and "built in WP5c-U10" in flat
        assert "the exceptions stand as declared" in flat
        assert "bridge" not in flat.lower()
        assert "removed by WP5e-F1" not in flat
        for rule, r in rows().items():
            if mapped(r):
                assert (
                    rule in flat
                )  # a rule that moved out of the exceptions is named where they are recorded


def test_the_table_carries_the_decision_of_the_ace_and_the_trigger_to_add_a_kind():
    text = " ".join(TABLE.read_text(encoding="utf-8").split())
    assert "Decided (ACE, WP5e-decisions" in text and "DC-10 stays unchanged" in text
    assert "none of the four proposed kinds is added" in text
    assert (
        "Trigger to add a kind: a second pairing (ANT, in WP6) declares a rule that the same kind would cover"
        in text
    )
    assert "Noted, not F1's" in text and "SCAT-FM-SHAPE" in text and "open point 1" in text
    assert "bridge" not in text.lower()

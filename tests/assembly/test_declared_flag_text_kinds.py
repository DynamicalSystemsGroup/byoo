"""A flag is exactly a bool, a label or a text exactly a str: any other value is a reason, never a raise.

A declaration holds flags (`Action.trial_default`, `Attribute.silent`, `TypeDecl.shareable`, `GuardDecl.writes`, a
tier's `blocks`, ...), the labels an ontology states about itself (its name and its version) and texts in words (the
reason of a rule, the answer of an attribute, a template). A pairing a loader reads from a file may hold the text
`false` where a flag is, and the text is truthy: the declaration would silently mean the opposite. So a flag that is
not exactly a `bool` (a text, a number (0 and 1 included), none where a flag is required, a list, a value of an
author's own kind) is a reason at its place, `<place>: <the value shown>, which is not exactly a bool`, required `a
flag that is exactly a bool`; a label or a text that is not exactly a `str` (or none, where it may be none) is one
too, required `a text that is exactly a str[, or none]`. The kind is read by `type` alone, so no method of the value
runs (not its truth, its equality, its hash or its repr), and the declarations whose kinds are wrong are judged no
further, as for a declared name.

The flags, the labels and the texts are found by introspection of the dataclasses (`introspect`) and checked against
the table of the support module. Each place of the full pairing takes each hostile value in turn, through every entry
point of assembly that reads it. Each group of cases runs in a child process killed after 10 s (and by itself above
1 GB).
"""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import declared_flags_support as dfs
import declared_kinds_support as dks
import pytest

from byoo.assembly import check
from byoo.assembly.domain import check_domain
from byoo.shown import TEXT_BOUND

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BIDI = set("\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")
FLAG = "a flag that is exactly a bool"
TEXT = "a text that is exactly a str"


def one_line(text: str) -> bool:
    return not any(unicodedata.category(c) in ("Cc", "Cs", "Zl", "Zp") or c in BIDI for c in text)


def contract_ids() -> set[str]:
    text = (ROOT / "docs/contracts/assembly-checks.md").read_text(encoding="utf-8")
    return set(re.findall(r"^\| (RR-\d+) \|", text, re.MULTILINE))


def shows(reasons) -> list[str]:
    return [f"{rr}: {found}; at {where}" for rr, found, where, _ in reasons][:4]


def unharmed(point: str, seen: dict) -> None:
    """What every case says of an entry point: it raised nothing, ran no method of a value, and every part of every
    reason is one printable bounded line of a contract's row."""
    assert seen["raised"] is None, f"{point} raised {seen['raised']}"
    assert seen["calls"] == [], f"{point}: a method of the value ran: {seen['calls'][:4]}"
    for rr, found, where, required in seen["reasons"]:
        assert rr in contract_ids(), rr
        for part in (found, where, required):
            assert len(part) <= TEXT_BOUND, f"{point}: a part of {len(part)} characters"
            assert one_line(part), f"{point}: {part[:100]!r}"


ALL = [(at, kind) for at, kind in dfs.all_cases()]
KEPT = dfs.all_cases(whole=False)
FLAGS = [(at, kind) for at, kind in KEPT if at.is_flag]
WORDS = [(at, kind) for at, kind in KEPT if not at.is_flag]
ROUTED = [(at, kind) for at, kind in KEPT if dfs.reader(at)]


# ---- the table is the base's own


def test_every_flag_name_label_and_text_of_a_declaration_is_in_the_table():
    """A `bool` or `str` field the base gains is a failure here until it is classified; a class that is neither a
    declaration nor a runtime value is one too."""
    classes, fields = dfs.introspect()
    assert not classes - dfs.DECLARATIONS - dfs.RUNTIME, sorted(
        classes - dfs.DECLARATIONS - dfs.RUNTIME
    )
    assert dfs.DECLARATIONS <= classes and dfs.RUNTIME <= classes
    declared = {f for f in fields if f.rsplit(".", 1)[0] in dfs.DECLARATIONS}
    table = dfs.classified()
    assert declared == table, (sorted(declared - table), sorted(table - declared))
    assert len({a.field for a in dfs.FIELDS}) == len(dfs.FIELDS)


def test_every_place_of_the_table_is_a_place_of_the_full_pairing():
    assert len(dfs.FIELDS) >= 27 and len(ALL) >= 350
    pairing = dks.full()
    paths = [a.path for a in (*dfs.FIELDS, *dfs.VALUES)]
    assert len(paths) == len(set(paths)) and {a.path for a, _ in KEPT} == set(paths)
    for at in (*dfs.FIELDS, *dfs.VALUES):
        value = dks.get(pairing, dks.steps(at.path))
        if at.is_flag:
            assert type(value) is bool, at.path
        else:
            assert value is None or type(value) is str, at.path
    assert check(pairing).accepted


# ---- a flag that is not exactly a bool is a reason at its place


@pytest.mark.parametrize(("at", "kind"), FLAGS, ids=[f"{a.path}|{k}" for a, k in FLAGS])
def test_a_flag_that_is_not_exactly_a_bool_is_one_reason_at_its_place(at, kind, outcomes):
    seen = dfs.got(outcomes, "cases", at.group, f"{at.path}|{kind}")
    for point in at.points:
        unharmed(point, seen[point])
        reasons = seen[point]["reasons"]
        assert len(reasons) == 1, (point, shows(reasons))
        ((rr, found, where, required),) = reasons
        assert rr == at.rr, (point, rr)
        assert found.startswith(f"{at.what}: ") and found.endswith(
            ", which is not exactly a bool"
        ), (
            point,
            found[:200],
        )
        assert at.decl in where and at.what in where, (point, where)
        assert required == FLAG, (point, required)


@pytest.mark.parametrize(("at", "kind"), WORDS, ids=[f"{a.path}|{k}" for a, k in WORDS])
def test_a_label_or_text_that_is_not_exactly_a_str_is_one_reason_at_its_place(at, kind, outcomes):
    seen = dfs.got(outcomes, "cases", at.group, f"{at.path}|{kind}")
    for point in at.points:
        unharmed(point, seen[point])
        reasons = seen[point]["reasons"]
        assert len(reasons) == 1, (point, shows(reasons))
        ((rr, found, where, required),) = reasons
        assert rr == at.rr, (point, rr)
        assert found.startswith(f"{at.what}: ") and found.endswith(
            ", which is not exactly a str"
        ), (
            point,
            found[:200],
        )
        assert at.decl in where and at.what in where, (point, where)
        assert required == TEXT + (", or none" if at.optional else ""), (point, required)


@pytest.mark.parametrize(("at", "kind"), ROUTED, ids=[f"{a.path}|{k}" for a, k in ROUTED])
def test_each_place_hands_its_value_to_the_reader_of_its_kind(at, kind, outcomes):
    """Where a place runs one kind, the reader of `Names` its kind has (`flag`, `text`) judged it at every entry
    point (every kind runs at the reader: `test_declared_name_kinds.py`); a place that judged it by a check of its
    own is a failure here."""
    seen = dfs.got(outcomes, "cases", at.group, f"{at.path}|{kind}")
    for point in at.points:
        assert dfs.reader(at) in seen[point]["routed"], (point, seen[point]["routed"])


@pytest.mark.parametrize("group", dfs.GROUPS)
def test_a_flag_or_text_that_is_right_is_no_reason(group, outcomes):
    """True and false, a text of a million characters, an empty text and a label that is none are accepted: the
    kind is all that is judged of a text, and every such value is one the declaration was always given."""
    seen = dfs.got(outcomes, "right", group)
    assert seen
    for key, case in seen.items():
        for point, one in case.items():
            unharmed(point, one)
            assert not [r for r in one["reasons"] if ", which is not exactly a " in r[1]], (
                key,
                point,
                shows(one["reasons"]),
            )


# ---- an unsaid tier is the reason it always was; a flag that is said is judged as before


@pytest.mark.parametrize("field", ["blocks", "waivable", "advisory"])
def test_a_tier_that_says_nothing_is_the_reason_of_check_28_and_no_kind_reason(field):
    at = next(a for a in dfs.FIELDS if a.field.endswith(f"TierDecl.{field}"))
    reasons = check(dks.put(dks.full(), dks.steps(at.path), None)).reasons
    assert [r.id for r in reasons] == ["RR-28"], shows(
        [(r.id, r.found, r.where, "") for r in reasons]
    )
    assert "does not say" in reasons[0].found


def test_a_flag_that_is_a_bool_means_what_it_did():
    base = dks.full()
    p = dks.put(base, dks.steps("process.actions[0].trial_default"), True)
    assert [r.id for r in check(p).reasons] == ["RR-23"]
    p = dks.put(base, dks.steps("domain.types[0].status_bearing"), True)
    assert "RR-47" in [r.id for r in check(p).reasons]
    p = dks.put(base, dks.steps("pair.guards[0].writes"), True)
    assert [r.id for r in check(p).reasons] == ["RR-52"]
    p = dks.put(base, dks.steps("process.attributes[0].silent"), True)
    assert [r.id for r in check(p).reasons] == ["RR-80"]  # silent, and no reason given for it


def test_a_text_that_is_the_text_false_in_a_flag_is_not_the_opposite_of_what_it_says():
    """The point of the rule: the text `false` is truthy, so it was read as true and the declaration meant the
    opposite of what its author wrote. It is a reason now, and only that."""
    p = dks.put(dks.full(), dks.steps("domain.types[0].shareable"), "false")
    reasons = check_domain(p.domain)
    assert len(reasons) == 1 and "not exactly a bool" in reasons[0].found, [str(r) for r in reasons]
    p = dks.put(dks.full(), dks.steps("process.actions[0].trial_default"), "false")
    assert [r.id for r in check(p).reasons] == ["RR-23"]
    assert "not exactly a bool" in check(p).reasons[0].found


# ---- the kinds are read before the content: a declaration with a wrong kind waits


CONTENT = {
    "process": ("process.transitions[1].decider", "nobody", "process.actions[0].trial_default"),
    "domain": ("domain.constraints[0].types[0]", "T9", "domain.types[0].shareable"),
    "tiers": ("tiers.tiers[0].name", "t2", "tiers.tiers[1].waivable"),
    "pair": ("pair.guards[0].asks[0].check", "nonesuch", "pair.guards[0].writes"),
}


@pytest.mark.parametrize("group", list(CONTENT))
def test_a_wrong_flag_beside_a_wrong_content_is_the_kind_reason_alone(group):
    path, value, flag = CONTENT[group]
    base = dks.put(dks.full(), dks.steps(flag), "false")
    only_content = dks.put(dks.full(), dks.steps(path), value)
    assert check(only_content).reasons, "the content error is a reason by itself"
    if group == "pair":  # check 3 waits for checks 1 and 2: judge the pair on its own
        from byoo.assembly.pair import check_pair

        both = dks.put(base, dks.steps(path), value)
        reasons = check_pair(both.process, both.domain, both.tiers, both.pair)
    else:
        both = dks.put(base, dks.steps(path), value)
        reasons = check(both).reasons
    assert [r.found.split(":")[0] for r in reasons] == [dfs_what(flag)], [str(r) for r in reasons]


def dfs_what(path: str) -> str:
    return next(a.what for a in dfs.FIELDS if a.path == path)


@pytest.mark.parametrize("group", ["process", "domain", "tiers"])
def test_a_wrong_text_beside_a_wrong_content_is_the_kind_reason_alone(group):
    path, value, _ = CONTENT[group]
    text = {
        "process": "process.permissions[0].reason",
        "domain": "domain.types[0].identity",
        "tiers": "process.name",
    }[group]
    both = dks.put(dks.put(dks.full(), dks.steps(text), 5), dks.steps(path), value)
    reasons = check(both).reasons
    assert len(reasons) == 1 and "which is not exactly a str" in reasons[0].found, [
        str(r) for r in reasons
    ]


# ---- the values of the mappings of texts, and the labels, are in the report only when they are texts


def test_the_assembled_tool_reports_the_labels_it_was_given():
    from byoo.assembly import assemble

    tool = assemble(dks.full())
    version = tool.pairing_version
    assert (version.process.name, version.process.version) == ("P", "1")
    assert (version.domain.name, version.domain.version) == ("D", "2")


def test_the_labels_of_a_pairing_that_states_none_are_none():
    from dataclasses import replace

    from byoo.assembly import assemble

    base = dks.full()
    bare = replace(
        base,
        process=replace(base.process, name=None, version=None),
        domain=replace(base.domain, name=None, version=None),
    )
    assert check(bare).accepted
    version = assemble(bare).pairing_version
    assert version.process.name is None and version.domain.version is None

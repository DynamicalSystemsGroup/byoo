"""An entry of a collection of declarations that is no declaration is a reason, never a raise (the entry kinds).

A pairing a loader hands to assembly may hold an int, a text, none, a dict or a value of another kind where its
ontology expects a role, a transition, an action, a tier, a type, a coupling: an ordinary author's mistake.
`check()` is documented to raise nothing, and `assemble` refuses with reasons, so each such entry is a reason of
its own: one printable bounded line, `entry <k> of <collection>: <shown value>, which is not <a kind of
declaration>`, required `<a kind of declaration>`, at the place of the entry. The kind of the entry is judged by its
type alone, before any method of it runs, and the declarations whose entries are wrong are judged no further (as
for a name that is no text). A subclass of a declaration class is an ordinary use, and is accepted: the code reads
declarations by `isinstance` already (a waiver rule), and the declarations are frozen dataclasses with no method
that a subclass would change.

The matrix is found by introspection (`introspect`: every dataclass field of the base that is a collection or a
mapping of dataclasses) and checked against the table of the support module, then every collection of declarations
the pairing holds takes each hostile entry in turn, through every entry point of assembly that reads it. Each group
of cases runs in a child process killed after 10 s (and by itself above 1 GB).
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import unicodedata
from dataclasses import replace
from pathlib import Path

import declaration_entries_support as des
import pytest

from byoo.assembly import check
from byoo.shown import TEXT_BOUND

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LIMIT_S = 10
BIDI = set("\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")

_CHILD = """
import json, os, sys, threading, time
sys.path.insert(0, {support!r})
sys.path.insert(0, os.path.dirname({support!r}))
from budgets import CHILD_CEILING
from own_peak import own_peak_bytes
def _guard():
    while True:
        if own_peak_bytes() > CHILD_CEILING:
            os._exit(97)
        time.sleep(0.05)
threading.Thread(target=_guard, daemon=True).start()
sys.path.insert(0, {here!r})
import declaration_entries_support as des
print(json.dumps(des.run_group({group!r})))
"""

# the collections and mappings of dataclasses the base holds that are not what a pairing's author declares: what
# a loader or the base itself builds from the declarations once they are accepted
RUNTIME = {
    ("byoo.coupling.declaration.Facts", "constraints", "byoo.coupling.declaration.OwnConstraint"),
    ("byoo.coupling.declaration.Facts", "statuses", "byoo.coupling.declaration.StatusSet"),
    ("byoo.domain.loader.Domain", "edge_types", "byoo.domain.loader.EdgeTypeDecl"),
    ("byoo.domain.loader.Domain", "record_types", "byoo.domain.loader.RecordTypeDecl"),
    ("byoo.domain.loader.RecordTypeDecl", "optional", "byoo.domain.loader.FieldDecl"),
    ("byoo.domain.loader.RecordTypeDecl", "required", "byoo.domain.loader.FieldDecl"),
    ("byoo.domain.registry.Registry", "rules", "byoo.domain.registry.Rule"),
    ("byoo.process.permission.Permitted", "recorded", "byoo.process.ontology.PermissionRule"),
    ("byoo.tiers.tierset.TierSet", "tiers", "byoo.tiers.tierset.Tier"),
}


def outcome(group: str) -> dict | str:
    """What each entry point did with each case of a group, run in a child process; or why the child gave none."""
    try:
        done = subprocess.run(
            [
                sys.executable,
                "-c",
                _CHILD.format(here=str(HERE), support=str(HERE.parent / "support"), group=group),
            ],
            check=False,
            capture_output=True,
            text=True,
            timeout=LIMIT_S,
        )
    except subprocess.TimeoutExpired:
        return f"the group {group} did not finish in {LIMIT_S} s (the child was killed)"
    if done.returncode == 97:
        return f"the group {group} grew past 1 GB (the child stopped itself)"
    if done.returncode != 0:
        return f"the child of the group {group} failed: {done.stderr[-1500:]}"
    return json.loads(done.stdout.strip().splitlines()[-1])


@pytest.fixture(scope="module")
def group_outcomes():
    """What each group gave (`outcome`), each group run once for this module's tests; given back after them."""
    held: dict = {}
    yield lambda group: held[group] if group in held else held.setdefault(group, outcome(group))
    held.clear()


def got(group_outcomes, group: str, key: str) -> dict:
    result = group_outcomes(group)
    assert isinstance(result, dict), result
    return result[key]


def one_line(text: str) -> bool:
    return not any(unicodedata.category(c) in ("Cc", "Cs", "Zl", "Zp") or c in BIDI for c in text)


def contract_ids() -> set[str]:
    text = (ROOT / "docs/contracts/assembly-checks.md").read_text(encoding="utf-8")
    return set(re.findall(r"^\| (RR-\d+) \|", text, re.MULTILINE))


def shows(reasons) -> list[str]:
    return [f"{rr}: {found}; at {where}" for rr, found, where, _ in reasons][:4]


def unharmed(point: str, seen: dict) -> None:
    """What every case says of an entry point: it raised nothing, ran no method of a value, and every part of
    every reason is one printable bounded line of a contract's row."""
    assert seen["raised"] is None, f"{point} raised {seen['raised']}"
    assert seen["calls"] == [], f"{point}: a method of the value ran: {seen['calls'][:4]}"
    for rr, found, where, required in seen["reasons"]:
        assert rr in contract_ids(), rr
        for part in (found, where, required):
            assert len(part) <= TEXT_BOUND, f"{point}: a part of {len(part)} characters"
            assert one_line(part), f"{point}: {part[:100]!r}"


ROW_CASES = [(row, kind) for row in des.ROWS for kind in des.row_kinds(row)]
CONTAINER_CASES = [(row, kind) for row in des.ROWS for kind in des.container_kinds(row)]
SINGLE_CASES = [(one, kind) for one in des.SINGLES for kind in des.single_kinds(one)]
ROUTED = (
    [(f"{r.path}|{k}", r, "entries") for r, k in ROW_CASES if not des.own(r)]
    + [(f"{r.path}|container|{k}", r, "items") for r, k in CONTAINER_CASES if not des.own(r)]
    + [(f"{o.path}|{k}", o, "single") for o, k in SINGLE_CASES if k == des.KEPT]
)


# ---- the matrix is the base's own


def test_the_collections_of_declarations_are_the_ones_the_base_holds():
    """The table is checked against the dataclasses themselves: a collection or a mapping of declarations the base
    gains is a failure here until it is in the matrix (or named a runtime value)."""
    found = des.introspect()
    assert not {t for t in found if t[0] == "<unresolved>"}, (
        "a class whose annotations did not resolve"
    )
    table = {(des.named(row.owner), row.field, des.named(row.cls)) for row in des.ROWS}
    assert table == found - RUNTIME, (sorted(table - found), sorted(found - RUNTIME - table))
    assert RUNTIME <= found, sorted(RUNTIME - found)


def test_every_row_of_the_matrix_is_a_place_of_the_full_pairing():
    import declared_kinds_support as dks

    assert len(des.ROWS) >= 22 and sum(len(des.row_kinds(r, whole=True)) for r in des.ROWS) >= 350
    assert {r.path for r, _ in ROW_CASES} == {r.path for r in des.ROWS}
    paths = [r.path for r in des.ROWS]
    assert len(paths) == len(set(paths))
    pairing = dks.full()
    for row in des.ROWS:
        entries = dks.get(pairing, dks.steps(row.path))
        assert len(entries) >= 1 and isinstance(entries[0], row.cls | str), row.path
        assert isinstance(entries, tuple), row.path


# ---- an entry that is no declaration is a reason at its place


@pytest.mark.parametrize(("row", "kind"), ROW_CASES, ids=[f"{r.path}|{k}" for r, k in ROW_CASES])
def test_an_entry_that_is_no_declaration_is_one_reason_at_its_place(row, kind, group_outcomes):
    seen = got(group_outcomes, row.group, f"{row.path}|{kind}")
    for point in row.points:
        unharmed(point, seen[point])
        reasons = seen[point]["reasons"]
        assert len(reasons) == 1, (point, shows(reasons))
        ((_, found, where, required),) = reasons
        place = f"entry 0 of {row.what}"
        assert found.startswith(f"{place}: "), (point, found[:200])
        assert found.endswith(f", which is not {row.phrase}"), (point, found[-200:])
        assert row.decl in where and place in where, (point, where)
        assert row.phrase in required, (point, required)


@pytest.mark.parametrize(
    ("row", "kind"), CONTAINER_CASES, ids=[f"{r.path}|container|{k}" for r, k in CONTAINER_CASES]
)
def test_a_collection_of_declarations_that_is_no_collection_is_a_reason_and_is_not_read(
    row, kind, group_outcomes
):
    seen = got(group_outcomes, row.group, f"{row.path}|container|{kind}")
    for point in row.points:
        unharmed(point, seen[point])
        reasons = seen[point]["reasons"]
        assert len(reasons) == 1, (point, shows(reasons))
        ((_, found, where, _),) = reasons
        assert found.startswith(f"{row.what}: ") and ", which is not a" in found, (
            point,
            found[:200],
        )
        assert row.what in where and row.decl in where, (point, where)


@pytest.mark.parametrize("row", des.ROWS, ids=lambda r: r.path)
def test_a_subclass_of_a_declaration_is_accepted_like_the_declaration(row, group_outcomes):
    seen = got(group_outcomes, row.group, f"{row.path}|subclass")
    for point in row.points:
        unharmed(point, seen[point])
        assert seen[point]["reasons"] == [], (point, shows(seen[point]["reasons"]))


# ---- the parts of a pairing


@pytest.mark.parametrize(
    ("one", "kind"), SINGLE_CASES, ids=[f"{o.path}|{k}" for o, k in SINGLE_CASES]
)
def test_a_part_of_a_pairing_that_is_no_declaration_is_a_reason_at_its_place(
    one, kind, group_outcomes
):
    seen = got(group_outcomes, one.group, f"{one.path}|{kind}")
    for point in one.points:
        unharmed(point, seen[point])
        reasons = seen[point]["reasons"]
        if kind == "none" and point in one.absent:  # none is how those entry points say "not given"
            assert not [r for r in reasons if ", which is not " in r[1]], (point, shows(reasons))
            continue
        assert len(reasons) == 1, (point, shows(reasons))
        ((_, found, where, required),) = reasons
        assert found.startswith(f"{one.what}: "), (point, found[:200])
        assert found.endswith(f", which is not {one.phrase}"), (point, found[-200:])
        assert one.decl in where and one.phrase in required, (point, where, required)


def test_a_waiver_rule_given_as_its_tiers_name_is_still_an_entry():
    """The one collection of declarations that also takes a text (a rule given as its tier's name alone, which
    RR-85 refuses for what it lacks): the text is no entry-kind reason."""
    import declared_kinds_support as dks

    from byoo.assembly import check

    base = dks.full()
    by_name = dks.put(base, dks.steps("tiers.waiver_rules[0]"), "t2")
    reasons = check(by_name).reasons
    assert [r.id for r in reasons] == ["RR-85"] and "names its tier alone" in reasons[0].found


# ---- what is reported is what the ordinary declarations reported before


def test_the_accepted_pairing_is_accepted_and_ordinary_findings_are_the_ones_they_were():
    import declared_kinds_support as dks

    from byoo.assembly import check

    assert check(dks.full()).accepted
    p = dks.put(dks.full(), dks.steps("process.transitions[1].decider"), "nobody")
    assert [r.id for r in check(p).reasons] == ["RR-6"]
    p = dks.put(dks.full(), dks.steps("domain.constraints[0].types[0]"), "T9")
    assert [r.id for r in check(p).reasons] == ["RR-44"]
    p = dks.put(dks.full(), dks.steps("tiers.tiers[0].name"), "t2")
    assert "RR-72" in [r.id for r in check(p).reasons]


def test_a_set_of_tiers_with_an_entry_that_is_no_tier_names_the_member():
    import declared_kinds_support as dks

    from byoo.assembly import check

    base = dks.full()
    tiers = frozenset((*base.tiers.tiers, 5))
    p = dks.put(base, dks.steps("tiers.tiers"), tiers)
    try:
        reasons = check(p).reasons
        raised = None
    except Exception as err:  # noqa: BLE001 (the test says what was raised)
        reasons, raised = (), f"{type(err).__name__}: {str(err)[:100]}"
    assert raised is None, f"check raised {raised}"
    assert len(reasons) == 1, [str(r) for r in reasons]
    r = reasons[0]
    assert r.found == "member of tiers: 5, which is not a tier", r.found
    assert "member of tiers" in r.where


@pytest.mark.parametrize(("key", "place", "reader"), ROUTED, ids=[k for k, _, _ in ROUTED])
def test_each_place_hands_its_value_to_the_reader_of_its_kind(key, place, reader, group_outcomes):
    """Where a place runs one kind, the reader of `Names` its kind has (`entries`, `items`, `single`) judged it at
    every entry point (every kind runs at the reader: `test_declared_name_kinds.py`); a place that judged it by a
    check of its own is a failure here."""
    seen = got(group_outcomes, place.group, key)
    for point in place.points:
        assert reader in seen[point]["routed"], (point, seen[point]["routed"])


def test_every_reason_of_the_matrix_belongs_to_a_row_of_the_contract(group_outcomes):
    ids: set[str] = set()
    for group in des.GROUPS:
        result = group_outcomes(group)
        assert isinstance(result, dict), result
        for case in result.values():
            for seen in case.values():
                ids |= {rr for rr, *_ in seen["reasons"]}
    assert ids and ids <= contract_ids(), sorted(ids - contract_ids())


# ---- the place of an entry is its place in the collection, whatever else is wrong


def reasons_or_raise(pairing):
    try:
        return check(pairing).reasons, None
    except Exception as err:  # noqa: BLE001 (the test says what was raised)
        return (), f"{type(err).__name__}: {str(err)[:100]}"


def test_every_entry_that_is_no_declaration_is_a_reason_at_its_own_index():
    import declared_kinds_support as dks

    base = dks.full()
    roles = (5, base.process.roles[0], None, base.process.roles[1], "R3")
    reasons, raised = reasons_or_raise(dks.put(base, dks.steps("process.roles"), roles))
    assert raised is None, raised
    assert [r.found.split(":")[0] for r in reasons] == [
        "entry 0 of roles",
        "entry 2 of roles",
        "entry 4 of roles",
    ], [str(r) for r in reasons]


def test_a_reason_of_a_declaration_after_an_entry_that_is_no_declaration_keeps_its_own_index():
    import declared_kinds_support as dks

    base = dks.full()
    schemes = (5, replace(base.process.status_schemes[0], initial=7))
    reasons, raised = reasons_or_raise(dks.put(base, dks.steps("process.status_schemes"), schemes))
    assert raised is None, raised
    where = [r.where for r in reasons]
    assert len(reasons) == 2, [str(r) for r in reasons]
    assert "entry 0 of status schemes" in where[0] and "status set 1" in where[1], where
    asks = (None, replace(base.pair.guards[0].asks[0], check=7))
    reasons, raised = reasons_or_raise(dks.put(base, dks.steps("pair.guards[0].asks"), asks))
    assert raised is None, raised
    assert len(reasons) == 2 and "ask 1, check" in reasons[1].found, [str(r) for r in reasons]


def test_the_kind_of_every_entry_is_read_before_any_content_of_the_collection():
    """A collection with one entry that is no declaration is judged as to its entries only: a declaration beside
    it that is wrong in its content (a decider no role declares) waits, as for a name that is no text."""
    import declared_kinds_support as dks

    base = dks.full()
    bad = replace(base.process.transitions[1], decider="nobody")
    p = dks.put(base, dks.steps("process.transitions"), (5, bad, base.process.transitions[2]))
    reasons, raised = reasons_or_raise(p)
    assert raised is None, raised
    assert len(reasons) == 1 and "entry 0 of transitions" in reasons[0].found, [
        str(r) for r in reasons
    ]


# ---- a pair of names that is not a pair (an empty one among them) is a reason at its place


PAIRS = (
    ("domain.constraints[0].fields[0]", "constraint", "field 0"),
    ("domain.edges[0].ends[0]", "edge type", "end 0"),
    ("pair.state_fields[0]", "pair", "process state 0"),
)


@pytest.mark.parametrize("value", [(), [], ("T1",), ("T1", "f1", "x")], ids=repr)
@pytest.mark.parametrize(("path", "decl", "what"), PAIRS, ids=[p[0] for p in PAIRS])
def test_a_pair_of_names_that_is_not_two_names_is_one_reason_at_its_place(path, decl, what, value):
    import declared_kinds_support as dks

    reasons, raised = reasons_or_raise(dks.put(dks.full(), dks.steps(path), value))
    assert raised is None, raised
    assert len(reasons) == 1, [str(r) for r in reasons]
    (r,) = reasons
    assert r.found.startswith(f"{what}: ") and r.found.endswith("which is not a pair"), r.found
    assert decl in r.where and what in r.where, r.where


@pytest.mark.parametrize(
    ("field", "rr", "phrase"),
    [("status_schemes", "RR-16", "a status scheme"), ("status_changes", "RR-2", "a status change")],
)
def test_a_collection_of_texts_where_declarations_are_is_one_reason_per_text(field, rr, phrase):
    import declared_kinds_support as dks

    base = dks.full()
    p = replace(base, process=replace(base.process, **{field: ["a", "b"]}))
    reasons, raised = reasons_or_raise(p)
    assert raised is None, raised
    assert [r.id for r in reasons] == [rr, rr], [str(r) for r in reasons]
    assert [r.found for r in reasons] == [
        f"entry 0 of {field.replace('_', ' ')}: 'a', which is not {phrase}",
        f"entry 1 of {field.replace('_', ' ')}: 'b', which is not {phrase}",
    ]

"""A declared name that is not exactly a `str` is a reason, never a raise (the declared name kinds).

`check()` is the tool that tells a pairing author what is wrong with the declarations, and it is documented to
raise nothing. A name that is an int, a float, bytes, none, a list, a tuple, a dict, a set, an enumeration member, a
subclass of `str`, a member of a text enumeration, or a value of a kind of the author's own is a plausible mistake,
so `check()` reports it: one reason, one printable bounded line, that names the declaration and the place and says
the value is not exactly a `str`, and no method of the value runs.

The matrix: `full()` declares every kind of declaration of the process ontology, the tiers, the domain ontology, the
pair (the guards, the couplings, the name map) and the pairing's readers. Each place of it that holds a name (a name,
a member of a collection of names, a key of a mapping, a name that is a value of a mapping) takes each kind of value
in turn, and a collection or a mapping takes a value that is none. Each case runs in a child process killed after
10 s (and by itself above 1 GB), in groups, so that a case that hangs is a failure of the test and never a hang of the
run. An object whose own `__hash__`, `__eq__` or `__repr__` raises is the author's own hostile code and stays out.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import unicodedata
from dataclasses import replace
from pathlib import Path

import declared_flags_support as dfs
import declared_kinds_support as dks
import pytest

from byoo.assembly import check
from byoo.assembly.attributes import check_attributes
from byoo.assembly.domain import check_domain
from byoo.assembly.names import check_names
from byoo.assembly.pair import check_pair
from byoo.assembly.reason import Rejection
from byoo.assembly.tiers import check_tiers
from byoo.coupling import Facts, StatusSet, TierSet, verify_couplings
from byoo.process import Attribute, Citation, check_process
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
import declared_kinds_support as dks
print(json.dumps(dks.run_group({group!r})))
"""


def outcome(group: str) -> dict | str:
    """What `check` did with each case of a group, run in a child process; or why the child gave none."""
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


def bounded_lines(reasons) -> None:
    for rr, found, where, required in reasons:
        assert re.fullmatch(r"RR-\d+", rr), rr
        for part in (found, where, required):
            assert len(part) <= TEXT_BOUND, len(part)
            assert one_line(part), part[:100]


def contract_ids() -> set[str]:
    text = (ROOT / "docs/contracts/assembly-checks.md").read_text(encoding="utf-8")
    return set(re.findall(r"^\| (RR-\d+) \|", text, re.MULTILINE))


CASES = dks.cases(whole=False)
COLLECTION_CASES = dks.collection_cases()
IDS = [f"{pos.path}|{kind}" for pos, kind in CASES]
ROUTED = [(p, dks.KEPT) for p in dks.POSITIONS if dks.reader(p)] + [
    (c, dks.KEPT_COLLECTION) for c in dks.COLLECTIONS if dks.reader(c)
]
READER_CASES = [(r, k) for r in dfs.READERS for k in dfs.reader_values(r)]


def test_the_matrix_is_whole():
    """A matrix that has lost its places proves nothing: it holds every kind at every place, each place runs, and
    every kind a place no longer runs runs at the reader of `Names` that judges it."""
    assert len(dks.POSITIONS) >= 100 and len(dks.KINDS) >= 15 and len(dks.COLLECTIONS) >= 50
    assert len(dks.cases()) >= 1500
    assert {p.path for p, _ in CASES} == {p.path for p in dks.POSITIONS}
    assert {c.path for c, _ in COLLECTION_CASES} == {c.path for c in dks.COLLECTIONS}
    kept = set(IDS)
    at_reader = {r: {k for rr, k in READER_CASES if rr == r} for r in dfs.READERS}
    for pos, kind in dks.cases():
        assert f"{pos.path}|{kind}" in kept or kind in at_reader[dks.reader(pos)], (pos.path, kind)
    paths = [p.path for p in dks.POSITIONS]
    assert len(paths) == len(set(paths))
    assert check(dks.full()).accepted, [str(r) for r in check(dks.full()).reasons]


@pytest.mark.parametrize(("pos", "kind"), CASES, ids=IDS)
def test_a_name_that_is_not_exactly_a_str_is_a_reason_at_its_place(pos, kind, group_outcomes):
    result = got(group_outcomes, dks.group_of(pos), f"{pos.path}|{kind}")
    assert result["raised"] is None, f"check raised {result['raised']}"
    assert result["calls"] == [], f"a method of the value ran: {result['calls']}"
    bounded_lines(result["reasons"])
    named = [
        (rr, found, where)
        for rr, found, where, _ in result["reasons"]
        if pos.decl in where and pos.what in found + where and pos.wording in found
    ]
    assert named, [f"{rr}: {found}; at {where}" for rr, found, where, _ in result["reasons"]][:6]


@pytest.mark.parametrize(
    ("coll", "kind"),
    COLLECTION_CASES,
    ids=[f"{c.path}|{k}" for c, k in COLLECTION_CASES],
)
def test_a_collection_that_is_none_is_a_reason_at_its_place(coll, kind, group_outcomes):
    result = got(group_outcomes, dks.group_of(coll), f"{coll.path}|{kind}")
    assert result["raised"] is None, f"check raised {result['raised']}"
    assert result["calls"] == [], f"a method of the value ran: {result['calls']}"
    bounded_lines(result["reasons"])
    named = [
        (rr, found, where)
        for rr, found, where, _ in result["reasons"]
        if coll.decl in where and coll.what in found + where and "which is not a" in found
    ]
    assert named, [f"{rr}: {found}; at {where}" for rr, found, where, _ in result["reasons"]][:6]


@pytest.mark.parametrize(("place", "kind"), ROUTED, ids=[f"{p.path}|{k}" for p, k in ROUTED])
def test_each_place_hands_its_value_to_the_reader_of_its_kind(place, kind, group_outcomes):
    """Where a place runs one kind, the reader of `Names` its kind has is what judged it (every kind runs at the
    reader, below): a place that judged the kind by a check of its own is a failure here."""
    result = got(group_outcomes, dks.group_of(place), f"{place.path}|{kind}")
    assert dks.reader(place) in result["routed"], result["routed"]


@pytest.mark.parametrize(
    ("reader", "kind"), READER_CASES, ids=[f"{r}|{k}" for r, k in READER_CASES]
)
def test_each_reader_of_names_refuses_every_kind_its_places_took(reader, kind, outcomes):
    """Every kind a place took (here, and in the entries, the flags and texts, the shapes and the set
    containers), at the reader of `Names` that judges the place: one bounded reason, no raise, no method run."""
    seen = dfs.got(outcomes, "readers", reader, kind)
    assert seen["raised"] is None, f"the reader raised {seen['raised']}"
    assert seen["calls"] == [], f"a method of the value ran: {seen['calls']}"
    assert seen["refused"], "the reader took the value"
    bounded_lines(seen["reasons"])
    assert len(seen["reasons"]) == 1, seen["reasons"]
    assert dfs.REFUSAL[reader] in seen["reasons"][0][1], seen["reasons"][0][1]


def test_every_reason_the_matrix_found_belongs_to_a_row_of_the_contract(group_outcomes):
    ids = set()
    for group in dks.GROUPS:
        result = group_outcomes(group)
        assert isinstance(result, dict), result
        for case in result.values():
            ids |= {rr for rr, *_ in case["reasons"]}
    assert ids <= contract_ids(), sorted(ids - contract_ids())


def test_the_accepted_pairing_is_accepted_and_check_3_ran():
    report = check(dks.full())
    assert report.accepted and report.check3_ran


# ---- the checks that are called alone are as safe as the composing entry


def alone(path: str, value):
    return dks.put(dks.full(), dks.steps(path), value)


def returned(fn, *args):
    """What `fn` returned, or what it raised (a raise is a failure of the assertion that follows, not an error)."""
    try:
        return fn(*args)
    except Exception as err:  # noqa: BLE001 (the test says what was raised)
        return err


def reasons_of(got) -> bool:
    return isinstance(got, tuple) and bool(got) and all(isinstance(r, Rejection) for r in got)


def test_each_check_called_alone_returns_a_reason_for_a_list_where_a_name_is():
    bad = alone("process.transitions[1].decider", ["R1"])
    p = alone("process.actions[0].name", ["a1"])
    t = alone("tiers.tiers[0].name", ["t1"])
    d = alone("domain.types[0].key", ["T1"])
    pr = alone("pair.guards[0].name", ["g1"])
    c = alone("pair.couplings[0].constraint", ["c1"])
    facts = Facts({"T1": StatusSet(("s0", "s1"))}, TierSet(("t1",)), {})
    calls = {
        "check_process": (check_process, bad.process, ()),
        "check_names": (check_names, bad.process),
        "check_attributes": (check_attributes, bad.process, bad.tiers),
        "check_tiers with the process": (check_tiers, bad.tiers, bad.process),
        "check_names of an action": (check_names, p.process),
        "check_process of an action": (check_process, p.process, ()),
        "check_tiers": (check_tiers, t.tiers),
        "check_tiers with the process, a tier": (check_tiers, t.tiers, t.process),
        "check_domain": (check_domain, d.domain),
        "check_pair": (check_pair, pr.process, pr.domain, pr.tiers, pr.pair),
    }
    for label, (fn, *args) in calls.items():
        got = returned(fn, *args)
        assert reasons_of(got), (label, repr(got)[:200])
    got = returned(verify_couplings, c.pair.couplings, facts)
    assert isinstance(got, tuple) and got, repr(got)[:200]


def test_a_citation_whose_kind_is_no_text_is_a_bounded_reason_and_no_raw_value_is_echoed():
    class Own:
        def __repr__(self):
            dks.CALLS.append("repr")
            return "RAW-VALUE"

    del dks.CALLS[:]
    base = dks.full()
    for kind in (Own(), ["role"], 5, b"role", {"role": 1}, None):
        a = Attribute("who-acts", "x", (Citation(kind, ("R1",)),))  # type: ignore[arg-type]
        p = replace(base.process, attributes=(a, *base.process.attributes[1:]))
        reasons = returned(check_attributes, p, base.tiers)
        assert reasons_of(reasons) and [r.id for r in reasons] == ["RR-81"], repr(reasons)[:300]
        text = str(reasons[0])
        assert "RAW-VALUE" not in text and len(reasons[0].found) < TEXT_BOUND and "\n" not in text
        assert "not exactly a str" in reasons[0].found
    assert dks.CALLS == []


def test_a_citation_kind_outside_the_set_is_one_bounded_reason_of_the_set():
    base = dks.full()
    a = Attribute("who-acts", "x", (Citation("nobody\nhere " + "n" * 10**6, ("R1",)),))
    p = replace(base.process, attributes=(a, *base.process.attributes[1:]))
    got = returned(check_attributes, p, base.tiers)
    assert reasons_of(got) and len(got) == 1, repr(got)[:300]
    (r,) = got
    assert r.id == "RR-81" and "outside the set" in r.found
    assert len(r.found) <= TEXT_BOUND and "\n" not in r.found


def test_a_name_that_is_exactly_a_str_is_judged_as_before():
    """The kinds are judged first and only by their type: a name that is a text and names nothing declared is the
    reason it always was."""
    p = alone("process.transitions[1].decider", "nobody")
    reasons = check(p).reasons
    assert [r.id for r in reasons] == ["RR-6"], [str(r) for r in reasons]
    p = alone("domain.constraints[0].types[0]", "T9")
    assert [r.id for r in check(p).reasons] == ["RR-44"]


def test_the_report_of_a_pairing_with_a_wrong_kind_says_that_check_3_did_not_run():
    p = alone("pair.operations|a1|", 5)
    report = check(p)
    assert report.check3_ran and report.check3 and not report.accepted
    p = alone("process.stages[0]", 5)
    report = check(p)
    assert not report.check3_ran and report.check1 and "did not run" in str(report)


def test_a_pairing_with_a_wrong_kind_in_every_ontology_reports_each_ontology():
    p = alone("process.roles[0].name", 5)
    p = replace(p, domain=alone("domain.types[0].key", 5).domain)
    p = replace(p, tiers=alone("tiers.tiers[0].name", 5).tiers)
    report = check(p)
    assert {r.where.split(", ")[1] for r in report.check1} == {"process ontology"}
    assert report.check1 and report.check2 and not report.check3_ran
    assert len(report.reasons) == len(set(report.reasons)), "no reason is reported twice"

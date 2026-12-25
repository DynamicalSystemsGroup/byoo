"""The shape of what a declaration holds where a name or a pair of names goes is a reason, never a raise.

The kind of a declared name (`test_declared_name_kinds.py`) reads each name of a declaration, and each collection
of names, by its exact kind. Three places of a domain declaration were left to their own checks, which assume the
shape and so raised on an author's plausible mistake:

- a constraint's `reach` is a dimension and a member: a tuple or a list of a length other than two is a reason;
- the five fields a domain ontology must leave empty (`stages`, `signatures`, `roles`, `permissions`, `deciders`)
  and a type's `status_values` are collections: a value of another kind (none, a number, a text, an object of the
  author's own kind) is a reason, and a text is never read character by character;
- the words of a reason's place are not said twice ("domain ontology, domain ontology").

Each case runs in a child process killed after 10 s (and by itself above 1 GB): a text of a million characters
that was read one character at a time is a failure of the test and never a hang of the run.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import declared_kinds_support as dks
import pytest
from support.hostile import IMPOSTORS

HERE = Path(__file__).resolve().parent
LIMIT_S = 10
BOUND = dks.BOUND


def _shared(kind: str):
    return lambda: IMPOSTORS[kind]("abc")


NOT_COLLECTIONS = {  # "an enum member", "a text" and "a probe" are the ids the catalogue leaves to each file
    "none": _shared("none"),
    "an int": _shared("an int"),
    "a float": _shared("a float"),
    "an enum member": lambda: dks.Colour.RED,
    "a text": lambda: "abc",
    "a text of a million characters": _shared("a text of a million characters"),
    "a probe": lambda: dks.Probe(),
    "a text subclass whose size raises": _shared("a text subclass whose size raises"),
    "a hostile text": _shared("a hostile text"),
}
FIELDS = {
    "stages": ("domain.stages", "stages"),
    "signatures": ("domain.signatures", "signatures"),
    "roles": ("domain.roles", "roles"),
    "permissions": ("domain.permissions", "permissions"),
    "deciders": ("domain.deciders", "deciders"),
    "status values": ("domain.types[0].status_values", "status values"),
}
REACHES = {
    "one": ("D1",),
    "none": (),
    "three": ("a", "b", "c"),
    "one in a list": ["D1"],
    "none in a list": [],
    "three in a list": ["a", "b", "c"],
}
PAIRS = {
    "an edge's end": "domain.edges[0].ends[0]",
    "a constraint's field": "domain.constraints[0].fields[0]",
    "a process state": "pair.state_fields[0]",
}
SHAPES = {"none": (), "three": ("a", "b", "c"), "one": ("a",)}


def build(label: str):
    """The pairing that holds, at the place the label names, the value it names."""
    kind, *rest = label.split("|")
    pairing = dks.full()
    if kind == "field":
        path, _ = FIELDS[rest[0]]
        return dks.put(pairing, dks.steps(path), NOT_COLLECTIONS[rest[1]]())
    if kind == "reach":
        return dks.put(pairing, dks.steps("domain.constraints[0].reach"), REACHES[rest[0]])
    if kind == "pair":
        return dks.put(pairing, dks.steps(PAIRS[rest[0]]), SHAPES[rest[1]])
    if kind == "entries":
        path, _ = FIELDS[rest[0]]
        return dks.put(pairing, dks.steps(path), (5,))
    if kind == "declared":
        path, _ = FIELDS[rest[0]]
        return dks.put(pairing, dks.steps(path), ("x",))
    if kind == "member":
        return dks.put(pairing, dks.steps("domain.constraints[0].reach"), ("D1", None))
    raise AssertionError(label)


LABELS = (
    [f"field|{f}|{k}" for f in FIELDS for k in NOT_COLLECTIONS]
    + [f"reach|{r}" for r in REACHES]
    + [f"pair|{p}|{s}" for p in PAIRS for s in SHAPES]
    + [f"entries|{f}" for f in FIELDS if f != "permissions"]
    + [f"declared|{f}" for f in FIELDS]
    + ["member|none"]
)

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
import test_declared_kinds_shapes as m
print(json.dumps({{l: m.dks.observed(m.build(l)) for l in m.LABELS if m.group(l) == {group!r}}}))
"""


def group(label: str) -> str:
    """The cases that run together in one child: those of one field, and the rest of a kind."""
    kind, *rest = label.split("|")
    if kind != "field":
        return kind
    return f"{kind}|{rest[0]}" + ("|big" if "million" in rest[1] else "")


def outcome(which: str) -> dict | str:
    try:
        done = subprocess.run(
            [
                sys.executable,
                "-c",
                _CHILD.format(here=str(HERE), support=str(HERE.parent / "support"), group=which),
            ],
            check=False,
            capture_output=True,
            text=True,
            timeout=LIMIT_S,
        )
    except subprocess.TimeoutExpired:
        return f"the cases did not finish in {LIMIT_S} s (the child was killed)"
    if done.returncode == 97:
        return "the cases grew past 1 GB (the child stopped itself)"
    if done.returncode != 0:
        return f"the child failed: {done.stderr[-1500:]}"
    return json.loads(done.stdout.strip().splitlines()[-1])


@pytest.fixture(scope="module")
def group_outcomes():
    """What each group gave (`outcome`), each group run once for this module's tests; given back after them."""
    held: dict = {}
    yield lambda group: held[group] if group in held else held.setdefault(group, outcome(group))
    held.clear()


def got(group_outcomes, label: str) -> dict:
    result = group_outcomes(group(label))
    assert isinstance(result, dict), result
    return result[label]


def bounded_lines(reasons: list[list[str]]) -> None:
    for part in (p for r in reasons for p in r):
        assert part.isprintable() and len(part) <= BOUND, part[:120]


@pytest.mark.parametrize("kind", NOT_COLLECTIONS)
@pytest.mark.parametrize("field", FIELDS)
def test_a_field_that_is_no_collection_is_a_reason_and_is_never_read_by_its_characters(
    field, kind, group_outcomes
):
    out = got(group_outcomes, f"field|{field}|{kind}")
    assert out["raised"] is None, out["raised"]
    assert out["calls"] == [], out["calls"]
    assert 1 <= len(out["reasons"]) <= 2, len(out["reasons"])
    bounded_lines(out["reasons"])
    ids, found, where, _required = zip(*out["reasons"], strict=True)
    assert set(ids) == {"RR-47"}, ids
    assert any(FIELDS[field][1] in w for w in where), where
    assert any("which is not a tuple, list, set or frozenset" in f for f in found), found


@pytest.mark.parametrize("field", FIELDS)
def test_a_collection_of_declared_names_is_still_refused_by_what_it_declares(field, group_outcomes):
    out = got(group_outcomes, f"declared|{field}")
    assert out["raised"] is None and out["calls"] == []
    assert out["reasons"] and all(r[0] == "RR-47" for r in out["reasons"]), out["reasons"]
    assert not any("which is not a" in r[1] for r in out["reasons"]), out["reasons"]


@pytest.mark.parametrize("field", [f for f in FIELDS if f != "permissions"])
def test_an_entry_of_such_a_collection_that_is_not_exactly_a_str_is_a_reason(field, group_outcomes):
    out = got(group_outcomes, f"entries|{field}")
    assert out["raised"] is None and out["calls"] == []
    assert any("which is not exactly a str" in r[1] for r in out["reasons"]), out["reasons"]
    bounded_lines(out["reasons"])


@pytest.mark.parametrize("shape", REACHES)
def test_a_reach_that_is_not_a_dimension_and_a_member_is_a_reason(shape, group_outcomes):
    out = got(group_outcomes, f"reach|{shape}")
    assert out["raised"] is None, out["raised"]
    assert out["calls"] == []
    bounded_lines(out["reasons"])
    assert [r for r in out["reasons"] if r[0] == "RR-39" and "reach" in r[2]], out["reasons"]
    assert any("which is not a pair" in r[1] for r in out["reasons"]), out["reasons"]


def test_a_reach_with_no_member_is_still_a_reach(group_outcomes):
    out = got(group_outcomes, "member|none")
    assert out["raised"] is None
    assert not [r for r in out["reasons"] if "reach" in r[2]], out["reasons"]


@pytest.mark.parametrize("shape", SHAPES)
@pytest.mark.parametrize("pair", PAIRS)
def test_a_pair_of_names_of_a_length_other_than_two_is_a_reason(pair, shape, group_outcomes):
    out = got(group_outcomes, f"pair|{pair}|{shape}")
    assert out["raised"] is None, out["raised"]
    assert out["calls"] == []
    bounded_lines(out["reasons"])
    assert any("which is not a pair" in r[1] for r in out["reasons"]), out["reasons"]


REPEATED = re.compile(r"\b(\w+(?: \w+)?), \1\b")


@pytest.mark.parametrize("group", dks.GROUPS)
def test_the_place_of_a_reason_does_not_say_its_words_twice(group):
    seen = 0
    for pos, kind in dks.cases():
        if dks.group_of(pos) != group or kind != "an int":
            continue
        out = dks.run_case(pos, kind)
        for _, _, where, _ in out["reasons"]:
            seen += 1
            assert not REPEATED.search(where), where
        if seen > 40:
            break
    assert seen


# ---- one reason for one fault


ONE_REASON = {  # "a text", "a set" and "bytes" are the ids the catalogue leaves to each file
    "an int": IMPOSTORS["an int"]("abc"),
    "a text": "abc",
    "none": IMPOSTORS["none"]("abc"),
    "a set": {"a"},
    "bytes": b"x",
}


def reasons_of(path: str, value) -> list[list[str]]:
    out = dks.observed(dks.put(dks.full(), dks.steps(path), value))
    assert out["raised"] is None, out["raised"]
    return out["reasons"]


# the one kind each of these places takes: every kind runs at the reader of `Names` that judges it (the pairs and
# the types at `pair` and `items`, the initial status at `name`: `test_declared_name_kinds.py`)
KEPT = {"collection": "a set", "initial": "a subclass of str"}
ROUTED = {  # each of these places, the value it takes, and the reader of `Names` that judges it
    **{pair: (path, "a set", "pair") for pair, path in PAIRS.items()},
    "types": ("domain.types", "a set", "entries"),
    "initial status": ("domain.types[0].initial_status", "a subclass of str", "name"),
}


@pytest.mark.parametrize("kind", [KEPT["collection"]])
def test_a_types_declaration_that_is_no_collection_is_one_reason_not_two(kind):
    got = reasons_of("domain.types", ONE_REASON[kind])
    assert len(got) == 1, got


@pytest.mark.parametrize("kind", [KEPT["collection"]])
@pytest.mark.parametrize("pair", PAIRS)
def test_a_pair_of_names_that_is_no_collection_is_one_reason_not_two(pair, kind):
    got = reasons_of(PAIRS[pair], ONE_REASON[kind])
    assert len(got) == 1, got
    assert "which is not a" in got[0][1], got


INITIAL = {  # "bytes", "a list", "an enum member" and "a probe" are the ids the catalogue leaves to each file
    "an int": lambda: IMPOSTORS["an int"]("a"),
    "a float": lambda: IMPOSTORS["a float"]("a"),
    "bytes": lambda: b"x",
    "a list": lambda: ["a"],
    "an enum member": lambda: dks.Colour.RED,
    "a subclass of str": lambda: IMPOSTORS["a subclass of str"]("a"),
    "a subclass of str whose methods raise": lambda: IMPOSTORS[
        "a subclass of str whose methods raise"
    ]("a"),
    "a probe": lambda: dks.Probe(),
}


@pytest.mark.parametrize("place", ROUTED)
def test_each_place_hands_its_value_to_the_reader_of_its_kind(place):
    """The reader of `Names` its kind has is what judged the value; a place that judged it by a check of its own
    is a failure here."""
    path, kind, reader = ROUTED[place]
    value = (ONE_REASON | {k: make() for k, make in INITIAL.items()})[kind]
    seen = dks.observed(dks.put(dks.full(), dks.steps(path), value), value)
    assert reader in seen["routed"], seen["routed"]


@pytest.mark.parametrize("kind", [KEPT["initial"]])
def test_an_initial_status_a_domain_type_leaves_empty_is_a_name_or_none(kind):
    del dks.CALLS[:]
    got = reasons_of("domain.types[0].initial_status", INITIAL[kind]())
    assert dks.CALLS == [], dks.CALLS
    assert len(got) == 1, got
    assert got[0][0] == "RR-47" and "initial status" in got[0][2], got
    assert "not exactly a str" in got[0][1], got
    bounded_lines(got)


def test_an_initial_status_that_is_a_text_or_none_is_judged_as_before():
    assert reasons_of("domain.types[0].initial_status", None) == []
    got = reasons_of("domain.types[0].initial_status", "open")
    assert len(got) == 1 and got[0][1].startswith("an initial status")

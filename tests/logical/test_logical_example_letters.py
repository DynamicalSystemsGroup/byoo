"""R-2 and R-3 for the letters example: the reduced game gives the functional one's every value.

``logical.examples.letters`` is declarations and slot content only. The scripts of
``tests/functional/test_example_letters.py`` are replayed through both bindings, each on the evaluator, and at
every resolution every port the functional resolution has must hold the same value; so must the world, the held state, the
persisted entries and the ledger stores. Each variant the functional tests use is covered:
rule forms and weights, grants (a bad game, a stage-free grant), assessment, outside change and a stale actuation.
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path

import pytest
from functional.base import BASE as BASE_OLD
from functional.base import Act, HeldState, Shock
from functional.evaluate import Evaluator
from functional.examples import letters as fx
from logical.components import BASE
from logical.examples import letters as lx
from logical.slots import fills_only_slots

X0 = {"world": {}, "held": HeldState({"c1": None, "c2": None})}
FULL = {"purpose": "Why", "evidence": "What", "commitment": "How"}
TO_SIGNING = [
    ("rae", "open", "c1", {"request": "A letter for a grant"}),
    ("rae", "submit", "c1"),
    ("dov", "write", "c1", {"draft": FULL}),
    ("dov", "finish", "c1"),
]
SIGN = ("sol", "sign", "c1", {"signature": "S. O. L."})
TAKE_READING = ("sol", "a_y", None)
SEND = ("sol", "send", "c1")
OPEN = ("rae", "open", "c1", {"request": "A letter for a grant"})
OTHER = ("zed", "open", "c2", {"request": "x"})
AMEND = Shock({("c1", "request"): "An amended request"})
SCRIPTS = {
    "to sent": [*TO_SIGNING, SIGN, TAKE_READING, SEND],
    "returned to drafting, then finished": [
        *TO_SIGNING,
        ("sol", "return", "c1"),
        ("dov", "finish", "c1"),
    ],
    "sign too early": [*TO_SIGNING[:3], SIGN],
    "drafter signs": [*TO_SIGNING, ("dov", "sign", "c1", {"signature": "D"})],
    "positions metric": [
        TAKE_READING,
        OPEN,
        TAKE_READING,
        TO_SIGNING[1],
        TAKE_READING,
        *TO_SIGNING[2:],
        TAKE_READING,
    ]
    + [SIGN, TAKE_READING, SEND, TAKE_READING],
    "drafter measures": [*TO_SIGNING, ("dov", "a_y", None), TAKE_READING],
    "measure, then outside change": [
        *TO_SIGNING,
        TAKE_READING,
        (*TAKE_READING, {}, AMEND),
        TAKE_READING,
    ],
    "send blocked until measured": [
        *TO_SIGNING,
        SEND,
        TAKE_READING,
        SEND,
        SIGN,
        TAKE_READING,
        SEND,
    ],
    "inform only estimate": [*TO_SIGNING, SIGN],
    "directional refuses a shorter draft": [
        *TO_SIGNING[:3],
        ("dov", "write", "c1", {"draft": {"purpose": "Why"}}),
        ("dov", "write", "c1", {"draft": {}}),
        ("dov", "write", "c1"),
    ],
    "write at intake, no estimate": [TO_SIGNING[0], TO_SIGNING[2]],
    "empty request": [("rae", "open", "c1", {"request": ""})],
    "ledger kinds and a stranger": [*TO_SIGNING, SIGN, TAKE_READING, SEND, OTHER],
    "a letter on a second case": [OPEN, OTHER, ("rae", "open", "c2", {"request": "y"})]
    + [("rae", "submit", "c2"), TAKE_READING, ("dov", "write", "c2", {"draft": FULL})],
    "intake refusals": [
        ("rae", "open", "c9", {"request": "R"}),
        ("rae", "publish", "c1"),
        ("rae", "open", "c1", {"colour": "red"}),
        ("rae", "a_y", None, {"x": 1}),
        ("rae", "a_y", "c1"),
        ("rae", "a_y", None),
        ("sol", "a_y", None),
        ("zed", "open", "c1", {"request": "R"}),
    ],
    "refusals mid-process": [
        OPEN,
        ("rae", "open", "c1", {"request": "again"}),
        ("dov", "finish", "c1"),
        ("rae", "submit", "c1"),
        ("dov", "finish", "c1"),
        ("dov", "write", "c1", {"draft": {}}),
        ("dov", "finish", "c1"),
        ("dov", "return", "c1"),
        TO_SIGNING[2],
        TO_SIGNING[3],
        ("dov", "write", "c1", {"draft": FULL}),  # at signing: not afforded, and out of scope
        ("sol", "send", "c1"),
    ],
}
SHOCKS = {
    "stale": Shock({("c1", "signature"): "Changed outside"}),
    "created": Shock({("c1", "request"): "Made outside"}),
    "silent": Shock(disposition="no receipt"),
}
VARIANTS = {
    "default": {},
    "no rules": {"rules": {}},
    "a stage-free grant": {
        "grants": fx.GRANTS - {("signer", "sign", "signing")} | {("signer", "sign", "*")}
    },
    "star role": {
        "grants": fx.GRANTS - {("signer", "sign", "signing")} | {("*", "sign", "signing")}
    },
    "bad game": {
        "grants": fx.GRANTS - {("signer", "send", "signing")} | {("drafter", "send", "signing")}
    },
    "rule on open, elementwise": {"rules": {"open": "elementwise"}},
    "rule on open, directional": {"rules": {"open": "directional"}, "nu": (0.0, 1.0)},
    "rule on open, directional, equal weights": {"rules": {"open": "directional"}},
    "rule on open, inform only": {"rules": {"open": "inform only"}},
}
FA1_PORTS = {"metric evaluation.processed"}
"""The ports the reduced resolution adds to the functional one's (FA-1); every other port is compared."""
MEASURES = {
    "negative count": (lambda cases: -3, lambda cases: 0),
    "unreadable count": (lambda cases: 0, lambda cases: "n/a"),
    "a bool": (lambda cases: True, lambda cases: 0),
    "a real": (lambda cases: 1.5, lambda cases: 2),
    "a measure that raises": (lambda cases: 0, lambda cases: 1 / 0),
}


def ask(who, action, case, params=None, shock=None):
    draft = Act(action, case, params or {})
    return {
        "request": {"credential": f"tok-{who}", "draft": draft},
        "disturbance input": {"disturbance": shock or Shock()},
        "receipt input": {"receipts": ()},
    }


def pair(variant="default", **settings):
    """The functional office and the reduced one: the same rig slots, over the two games."""
    kw = dict(VARIANTS[variant])
    old = fx.Office(fx.Letters(**kw), **settings)
    new = fx.Office(**settings)
    return old, old.binding(), new, lx.board(new, lx.letters(**kw))


def unpack(move):
    shock, move = None, list(move)
    if isinstance(move[-1], Shock):
        shock = move.pop()
    return move, shock


def same(vx, vy, where):
    assert set(vx) <= set(vy) and set(vy) - set(vx) <= FA1_PORTS, where
    for port in vx:
        assert vy[port] == vx[port], f"{where}: {port}"


def drive(ob, nb, moves, x0=X0):
    """Both evaluators over the same moves; every port, the world and the held state are compared."""
    a, b = Evaluator(ob, **BASE_OLD), Evaluator(nb, **BASE)
    x = y = x0
    for n, move in enumerate(moves):
        move, shock = unpack(move)
        x, vx = a.resolve(x, ask(*move, shock=shock))
        y, vy = b.resolve(y, ask(*move, shock=shock))
        assert x == y, n
        same(vx, vy, f"resolution {n} {move}")
    return x


def agree(old, new):
    assert new.stores == old.stores


@pytest.mark.parametrize("script", SCRIPTS)
@pytest.mark.parametrize("variant", VARIANTS)
def test_the_reduced_game_gives_the_same_value_on_every_port_at_every_resolution(variant, script):
    old, ob, new, nb = pair(variant)
    drive(ob, nb, SCRIPTS[script])
    agree(old, new)


# nested 65 deep, past the bound of a value Log hashes; a list that holds itself
PAST, CYCLE = 0, []
for _ in range(65):
    PAST = [PAST]
CYCLE.append(CYCLE)
# a mapping whose entries cannot be read
RAISING = type(
    "Raising",
    (Mapping,),
    {"__getitem__": lambda s, k: 1 / 0, "__iter__": lambda s: iter("k"), "__len__": lambda s: 1},
)


@pytest.mark.parametrize("value", [object(), float("nan"), float("inf"), PAST, CYCLE, RAISING()])
def test_a_draft_that_log_cannot_hash_is_a_malformed_draft_on_both_bindings(value):
    """Log hashes the written move, so intake refuses a draft it cannot hash rather than let it raise."""
    old, ob, new, nb = pair()
    x = drive(ob, nb, TO_SIGNING[:2])
    write = ask("dov", "write", "c1", {"draft": value})
    vx, vy = (Evaluator(b, **e).resolve(x, write)[1] for b, e in ((ob, BASE_OLD), (nb, BASE)))
    same(vx, vy, "write")
    agree(old, new)
    assert vx["decide.decision"].refusals == (("intake", ("malformed draft",), ("write",)),)


@pytest.mark.parametrize("value", [1, -1, 0.5, True, None, "purpose", ["purpose"], {1: "Why"}])
def test_a_draft_that_is_not_a_mapping_of_section_names_is_a_malformed_draft_on_both_bindings(
    value,
):
    """The draft written event names the draft's sections, so intake refuses a draft that names none."""
    old, ob, new, nb = pair()
    x = drive(ob, nb, TO_SIGNING[:2])
    write = ask("dov", "write", "c1", {"draft": value})
    vx, vy = (Evaluator(b, **e).resolve(x, write)[1] for b, e in ((ob, BASE_OLD), (nb, BASE)))
    same(vx, vy, "write")
    agree(old, new)
    assert vx["decide.decision"].refusals == (("intake", ("malformed draft",), ("write",)),)


@pytest.mark.parametrize("name", SHOCKS)
def test_outside_change_and_silent_systems_of_record_give_the_same_values(name):
    old, ob, new, nb = pair()
    moves = [*TO_SIGNING[:3], ("dov", "finish", "c1", {}, SHOCKS[name]), SIGN, TAKE_READING]
    drive(ob, nb, moves)
    agree(old, new)


@pytest.mark.parametrize("variant", ["default", "rule on open, inform only"])  # it warns (C-K4.7)
@pytest.mark.parametrize("name", MEASURES)
def test_malformed_measure_outputs_read_the_same_way(name, variant):
    old, ob, new, nb = pair(variant, measures=MEASURES[name])
    drive(ob, nb, [TAKE_READING, *TO_SIGNING[:3], SIGN])
    agree(old, new)


def late(ob, nb, x, move, other):
    """A resolution whose checks run on ``x`` and whose actuation sees ``other`` (an actuation in between)."""
    a, b = Evaluator(ob, **BASE_OLD), Evaluator(nb, **BASE)
    _, vx = a.resolve(x, ask(*move), late=other)
    _, vy = b.resolve(x, ask(*move), late=other)
    same(vx, vy, f"late {move}")
    return vy


def test_an_assessment_actuation_between_the_checks_and_actuation_makes_send_stale_on_both():
    _, ob, _, nb = pair()
    x = drive(ob, nb, [*TO_SIGNING, SIGN, TAKE_READING])
    a = Evaluator(ob, **BASE_OLD)
    other, _ = a.resolve(x, ask(*TAKE_READING))
    values = late(ob, nb, x, SEND, other)
    assert values["actuate.move_result"].kind == "stale"


def test_an_outside_change_to_a_read_input_makes_the_assessment_stale_on_both():
    _, ob, _, nb = pair()
    x = drive(ob, nb, TO_SIGNING)
    a = Evaluator(ob, **BASE_OLD)
    other, _ = a.resolve(x, ask("rae", "a_y", None, shock=AMEND))
    # a late state in which the request changed: the assessment read it
    values = late(ob, nb, x, TAKE_READING, other)
    assert values["actuate.move_result"].kind == "stale"


def test_the_reduced_binding_reduces_to_the_same_blocks_as_the_functional_one():
    for variant in ("default",):
        _, ob, _, nb = pair(variant)
        assert [b.name for b in nb.reduce().blocks] == [b.name for b in ob.reduce().blocks]
        assert nb.nulls == ob.nulls and nb.folded == ob.folded
        assert nb.filling.off == ob.filling.off and not nb.folded


# R-3: the reduced example fills only slots (the checker is tested in test_logical_slots).

SOURCE = Path(lx.__file__)


def test_the_reduced_example_defines_no_block_body_wire_or_port_type():
    assert fills_only_slots(SOURCE.read_text(encoding="utf-8")) == []

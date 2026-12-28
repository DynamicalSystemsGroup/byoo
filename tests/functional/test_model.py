"""The framework of the executable specification: each check catches its planted fault (R-4 to R-6)."""

import pytest
from functional import model as m
from functional.model import Block, Port, Role, Tier, Wire


class View(m.DataType):
    """What a check reads."""


class Verdict(m.DataType):
    """What a check returns."""


class Proposal(m.DataType):
    """What a decision weighs."""


class Relaxation(Proposal):
    """A narrower proposal."""


SENSE = Block("sense", Role.BOUNDARY, Tier.BOUND, outputs=(Port("seen", View),))
LOOK = (Port("seen", View), Port("was", View))
CHECK = Block("check", Role.POLICY, Tier.CONCRETE, LOOK, (Port("v", Verdict),))
V = (Port("v", Verdict),)
NOTE = Block("note", Role.CONTROL, Tier.CONCRETE, V, V, nullable=True)
APPLY = Block("apply", Role.MECHANISM, Tier.ABSTRACT, (Port("v", Verdict),), (Port("now", View),))
STATE = m.CrossWire(APPLY, "now", CHECK, "was", name="state")


def resolution(**kw):
    wires = (Wire(SENSE, "seen", CHECK, "seen"), Wire(CHECK, "v", APPLY, "v"))
    return m.Resolution("resolution", (SENSE, CHECK, NOTE, APPLY), wires, **kw)


def test_a_wire_whose_types_differ_is_refused_when_built():
    decide = Block("decide", Role.POLICY, Tier.BOUND, (Port("p", Proposal),))
    with pytest.raises(m.WireTypeError, match=r"check\.v: Verdict -> decide\.p: Proposal"):
        Wire(CHECK, "v", decide, "p")
    with pytest.raises(m.WireTypeError):
        m.CrossWire(APPLY, "now", APPLY, "v", name="state")


def test_a_wire_may_narrow_its_type_but_not_widen_it():
    narrow = Block("n", Role.POLICY, Tier.BOUND, (Port("p", Relaxation),), (Port("p", Relaxation),))
    broad = Block("b", Role.POLICY, Tier.BOUND, (Port("p", Proposal),), (Port("p", Proposal),))
    assert Wire(narrow, "p", broad, "p").source_type is Relaxation
    with pytest.raises(m.WireTypeError):
        Wire(broad, "p", narrow, "p")


def test_unknown_ports_ports_of_no_data_type_and_ill_formed_blocks_are_refused():
    with pytest.raises(m.DeclarationError, match="no output port 'nope'"):
        Wire(CHECK, "nope", APPLY, "v")
    with pytest.raises(m.DeclarationError, match="not a DataType"):
        Port("x", str)
    with pytest.raises(m.DeclarationError, match="two input ports named 'a'"):
        Block("x", Role.POLICY, Tier.BOUND, (Port("a", View), Port("a", View)))
    with pytest.raises(m.DeclarationError, match="BoundaryAction"):
        Block("x", Role.BOUNDARY, Tier.BOUND, (Port("a", View),))
    with pytest.raises(m.DeclarationError, match="nullable"):
        Block("x", Role.POLICY, Tier.ABSTRACT, nullable=True)


def test_a_block_using_a_type_of_a_lower_tier_is_refused():
    class Rule(m.DataType):
        tier = Tier.CONCRETE

    assert Block("ok", Role.POLICY, Tier.CONCRETE, (Port("r", Rule),)).inputs[0].type is Rule
    with pytest.raises(
        m.WrongTierError, match="'base' is abstract; port 'r' has concrete type Rule"
    ):
        Block("base", Role.POLICY, Tier.ABSTRACT, (Port("r", Rule),))
    with pytest.raises(m.DeclarationError, match="not an identifier"):
        type("View, Verdict", (m.DataType,), {})


def test_a_class_fills_every_concrete_slot_and_an_instance_binds_every_bound_one():
    filling = m.Filling(resolution(), "letter", {"check": "rule", "note": None})
    assert m.Binding(filling, "demo", {"sense": "inbox"}).binds == {"sense": "inbox"}
    fills = {"check": "rule"}
    minimal = m.Filling(resolution(), "minimal", fills)
    fills["apply"] = "mine"  # the planted fault: a change after the check
    assert minimal.fills == {"check": "rule"} and minimal.nulls == {"note"}
    with pytest.raises(TypeError):
        minimal.fills["apply"] = "mine"


def test_a_null_part_feeding_a_part_that_is_not_null_is_refused():
    feeds = m.Resolution(
        "s", (CHECK, NOTE, APPLY), (Wire(CHECK, "v", NOTE, "v"), Wire(NOTE, "v", APPLY, "v"))
    )
    with pytest.raises(m.NullFeedError, match="null 'note' feeds 'apply'"):
        m.Filling(feeds, "letter", {"check": "rule"})
    assert m.Filling(feeds, "letter", {"check": "rule", "note": "log"}).nulls == frozenset()
    tap = Block("tap", Role.POLICY, Tier.BOUND, (Port("v", Verdict),), nullable=True)
    seen = m.Resolution(
        "t", (SENSE, CHECK, tap), (Wire(SENSE, "seen", CHECK, "seen"), Wire(CHECK, "v", tap, "v"))
    )
    filling = m.Filling(seen, "letter", {"check": "rule"})
    assert m.Binding(filling, "demo", {"sense": "inbox"}).binds == {"sense": "inbox"}  # null tap
    null_sense = Block("sense", Role.BOUNDARY, Tier.BOUND, outputs=SENSE.outputs, nullable=True)
    bare = m.Resolution("u", (null_sense, CHECK), (Wire(null_sense, "seen", CHECK, "seen"),))
    with pytest.raises(m.NullFeedError, match="null 'sense' feeds 'check'"):
        m.Binding(m.Filling(bare, "letter", {"check": "rule"}), "demo", {})


def test_a_concrete_or_bound_slot_left_empty_is_refused():
    for fills in ({}, {"check": None}):
        with pytest.raises(m.UnfilledSlotError, match="'letter' leaves concrete slot 'check'"):
            m.Filling(resolution(), "letter", fills)
    with pytest.raises(m.UnfilledSlotError, match="'demo' leaves bound slot 'sense'"):
        m.Binding(m.Filling(resolution(), "letter", {"check": "rule"}), "demo", {})


def test_a_fill_of_the_wrong_tier_is_refused():
    with pytest.raises(m.WrongTierError, match="'apply' is abstract, not concrete"):
        m.Filling(resolution(), "letter", {"check": "rule", "apply": "mine"})
    with pytest.raises(m.WrongTierError, match="'sense' is bound, not concrete"):
        m.Filling(resolution(), "letter", {"check": "rule", "sense": "inbox"})
    with pytest.raises(m.WrongTierError, match="'check' is concrete, not bound"):
        m.Binding(
            m.Filling(resolution(), "letter", {"check": "rule"}), "demo", {"sense": 1, "check": 2}
        )
    with pytest.raises(m.DeclarationError, match="no block 'ghost'"):
        m.Filling(resolution(), "letter", {"check": "rule", "ghost": 1})


def test_a_cycle_inside_a_resolution_is_refused():
    wires = (Wire(CHECK, "v", APPLY, "v"), Wire(APPLY, "now", CHECK, "seen"))
    with pytest.raises(m.CycleError, match="check -> apply -> check"):
        m.Resolution("resolution", (SENSE, CHECK, APPLY), wires)


def test_only_a_declared_cross_resolution_wire_may_close_the_loop():
    assert resolution(cross=(STATE,), declared={"state"}).cross == (STATE,)
    with pytest.raises(m.UndeclaredCrossWireError, match=r"undeclared \['state'\]"):
        resolution(cross=(STATE,), declared={"echo"})
    with pytest.raises(m.UndeclaredCrossWireError):
        resolution(cross=(m.CrossWire(APPLY, "now", CHECK, "was", name="tat"),), declared=["state"])
    with pytest.raises(m.DeclarationError, match="collection of names"):
        resolution(cross=(STATE,), declared="state")
    with pytest.raises(m.DeclarationError, match="is not a CrossWire"):
        resolution(cross=(Wire(APPLY, "now", CHECK, "was"),), declared={"state"})


def test_two_wires_into_one_input_port_are_refused():
    other = Block("other", Role.BOUNDARY, Tier.BOUND, outputs=(Port("seen", View),))
    with pytest.raises(m.DeclarationError, match="two wires feed check.seen"):
        m.Resolution(
            "s",
            (SENSE, other, CHECK),
            (Wire(SENSE, "seen", CHECK, "seen"), Wire(other, "seen", CHECK, "seen")),
        )
    late = m.CrossWire(
        APPLY, "now", CHECK, "seen", name="state"
    )  # a cross wire feeds its target too
    with pytest.raises(m.DeclarationError, match="two wires feed check.seen"):
        resolution(cross=(late,), declared={"state"})


def test_a_resolution_refuses_an_outside_block_two_blocks_of_one_name_and_no_blocks():
    with pytest.raises(
        m.DeclarationError, match="'apply' is not a block of resolution 'resolution'"
    ):
        m.Resolution("resolution", (SENSE, CHECK), (Wire(CHECK, "v", APPLY, "v"),))
    with pytest.raises(m.DeclarationError, match="two blocks named 'sense'"):
        m.Resolution("resolution", (SENSE, SENSE))
    with pytest.raises(m.DeclarationError, match="no blocks"):
        m.Resolution("resolution", ())

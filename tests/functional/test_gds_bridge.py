"""A resolution translates into a gds-core GDSSpec and SystemIR that pass gds-core's checks (R-7)."""

import pytest
from functional import model as m
from functional.gds_bridge import build, port_name, verify
from functional.model import Block, Port, Role, Tier, Wire


class Signal(m.DataType):
    """An exogenous signal."""


class Proposal(m.DataType):
    """A proposal."""


class Relaxation(Proposal):
    """A narrower proposal."""


class Decision(m.DataType):
    """A decision."""


class State(m.DataType):
    """The state."""


SENSE = Block("sense", Role.BOUNDARY, Tier.BOUND, outputs=(Port("signal", Signal),))
IN, ASK = (Port("signal", Signal), Port("now", State)), (Port("ask", Relaxation),)
PROPOSE = Block("propose", Role.POLICY, Tier.CONCRETE, IN, ASK, trace=("R-4", "R-7"))
DECIDE = Block(
    "decide", Role.POLICY, Tier.ABSTRACT, (Port("ask", Proposal),), (Port("d", Decision),)
)
APPLY = Block("apply", Role.MECHANISM, Tier.ABSTRACT, (Port("d", Decision),), (Port("now", State),))
REPORT = Block("report", Role.CONTROL, Tier.CONCRETE, (Port("now", State),), (Port("now", State),))


def resolution():
    wires = (
        Wire(SENSE, "signal", PROPOSE, "signal"),
        Wire(PROPOSE, "ask", DECIDE, "ask"),  # a Relaxation into a Proposal port: conforms
        Wire(DECIDE, "d", APPLY, "d"),
        Wire(APPLY, "now", REPORT, "now"),
    )
    cross = (m.CrossWire(APPLY, "now", PROPOSE, "now", name="state"),)
    return m.Resolution(
        "resolution", (SENSE, PROPOSE, DECIDE, APPLY, REPORT), wires, cross, {"state"}
    )


def test_a_well_formed_resolution_passes_every_gds_check():
    verdict = verify(*build(resolution()))
    assert verdict.ok, verdict.failures
    assert [f.check_id for f in verdict.warnings] == ["SC-007"]  # no state variables declared yet
    ran = {f.check_id for f in verdict.findings}  # G-003 is silent: no backward wires
    assert {"G-001", "G-002", "G-004", "G-005", "G-006", "SC-002", "SC-004"} <= ran


def test_the_translation_keeps_roles_tiers_traces_and_wires():
    spec, system = build(resolution())
    roles = {n: type(b).__name__ for n, b in spec.blocks.items()}
    assert roles == {b.name: b.role.value for b in resolution().blocks}
    assert spec.blocks["propose"].tags == {"tier": "concrete", "trace": "R-4 R-7"}
    edges = {(w.source, w.target, w.is_temporal) for w in system.wirings}
    assert ("apply", "propose", True) in edges and ("propose", "decide", False) in edges
    assert len(system.wirings) == 5
    assert port_name(Relaxation) == "Relaxation + Proposal"


def test_g005_cross_checks_a_smuggled_mismatch_when_the_block_has_no_port_of_that_type():
    wire = Wire(PROPOSE, "ask", DECIDE, "ask")
    object.__setattr__(wire, "target", APPLY)  # the planted fault: a Proposal into a Decision port
    object.__setattr__(wire, "target_port", "d")
    bad = m.Resolution(
        "bad", (SENSE, PROPOSE, APPLY), (Wire(SENSE, "signal", PROPOSE, "signal"), wire)
    )
    verdict = verify(*build(bad))
    assert [f.check_id for f in verdict.failures] == ["G-005"]
    assert "propose ; apply" in verdict.failures[0].message


def test_g005_misses_a_smuggled_mismatch_when_the_block_has_another_port_of_that_type():
    two = Block("two", Role.POLICY, Tier.BOUND, (Port("signal", Signal),), (*DECIDE.outputs, *ASK))
    wire = Wire(two, "ask", DECIDE, "ask")
    object.__setattr__(
        wire, "source_port", "d"
    )  # the planted fault: a Decision into a Proposal port
    bad = m.Resolution("bad", (SENSE, two, DECIDE), (Wire(SENSE, "signal", two, "signal"), wire))
    assert verify(
        *build(bad)
    ).ok  # the limit of a block-level check: Wire's own check is the exact one


def test_g006_catches_a_cycle_smuggled_past_the_python_check():
    s = m.Resolution("loop", (PROPOSE, DECIDE), (Wire(PROPOSE, "ask", DECIDE, "ask"),))
    back = Wire(APPLY, "now", PROPOSE, "now")
    object.__setattr__(
        back, "source", DECIDE
    )  # the planted fault: an edge back, inside the resolution
    object.__setattr__(back, "source_port", "d")
    object.__setattr__(s, "wires", (*s.wires, back))
    assert "G-006" in {f.check_id for f in verify(*build(s)).failures}


def test_two_types_gds_cannot_tell_apart_are_refused():
    lower = type("signal", (m.DataType,), {})  # the same tokens as Signal, to gds-core
    other = Block("other", Role.POLICY, Tier.BOUND, (Port("s", lower),), (Port("d", Decision),))
    with pytest.raises(m.DeclarationError, match="'Signal' and 'signal'"):
        build(m.Resolution("clash", (SENSE, other)))

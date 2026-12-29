"""byoo's abstract resolution is the spec's section 4, and its worked fillings reduce as section 4.8 says.

The coupling, block, type and wire tables and section 4.8's reduced resolution are read from ``spec.md``
itself and compared with ``functional.byoo`` (R-4 to R-7, R-11). Each framework extension the resolution
needs has its planted fault.
"""

from __future__ import annotations

import graphlib
import re
from collections import Counter
from dataclasses import replace

import pytest
from functional import byoo
from functional import model as m
from functional.examples import eligibility, game, letters
from functional.gds_bridge import build, verify
from functional.glossary import ROOT
from functional.model import Block, NullFill, Port, Role, Tier, Wire
from support.hookup import with_persisting_hookup

SPEC = (ROOT / "notes" / "mission-2" / "functional" / "spec.md").read_text(encoding="utf-8")
BY_NAME = {b.name: b for b in byoo.RESOLUTION.blocks}
SUFFIX = {"a condition": "condition", "a binding": "binding", "a rule": "rule"}


def table(header: str) -> list[list[str]]:
    """The cells of each row of the spec's table whose header line starts with ``header``."""
    lines = SPEC.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith(header))
    body = []
    for line in lines[start + 2 :]:
        if not line.startswith("|"):
            return body
        body.append([c.strip() for c in line.strip().strip("|").split("|")])
    return body


def ports(cell: str) -> list[tuple[str, str]]:
    each = re.search(r"each an? (\w+)", cell)  # decide: `intake`, ... and `rule`, each a Verdict
    return [(n, k or each.group(1)) for n, k in re.findall(r"`(\w+)(?:: (\w+))?`", cell)]


def ends(w: Wire) -> tuple[str, str]:
    return f"`{w.source.name}.{w.source_port}`", f"`{w.target.name}.{w.target_port}`"


def ids(resolution: m.Resolution) -> set[str]:
    named = {**byoo.WIRES, **byoo.CROSS}
    return {k for k, w in named.items() if w in (*resolution.wires, *resolution.cross)}


def wire_ids(text: str) -> set[str]:
    """``"W-1 to W-3, W-7"`` as a set of ids."""
    out = set()
    for item in text.split(", "):
        a, _, b = item.partition(" to ")
        out |= {f"W-{n}" for n in range(int(a[2:]), int((b or a)[2:]) + 1)}
    return out


def verified(resolution: m.Resolution) -> None:
    verdict = verify(*build(resolution))
    assert verdict.ok, (verdict.spec_errors, verdict.failures)
    assert tuple(f.check_id for f in verdict.warnings) == byoo.EXPECTED_WARNINGS
    assert sum(f.check_id == "G-005" for f in verdict.findings) == len(resolution.wires)


def test_the_couplings_are_the_spec_s_table():
    rows = table("| Coupling | Declares (concrete)")
    assert {r[0].split()[0]: tuple(r[0].split()[1].split("–")) for r in rows} == byoo.COUPLINGS


def test_the_blocks_are_the_spec_s_table():
    rows = table("| Block | GDS role | Tier |")
    assert [r[0] for r in rows] == list(BY_NAME)
    for name, role, tier, ins, outs, _, null, trace in rows:
        b = BY_NAME[name]
        assert (b.role.value, b.tier.value) == (role, tier), name
        assert [(p.name, p.type.__name__) for p in b.inputs] == ports(ins), name
        assert [(p.name, p.type.__name__) for p in b.outputs] == ports(outs), name
        assert b.trace == tuple(re.split(r"[,;] ", trace)), name
        filled, dropped = null.startswith("null filling"), null.startswith("dropped")
        assert (b.nullable, b.null_filling) == (dropped, filled), name
        assert (b.owner is not None) == (filled or null.startswith("dropped with")), name


def test_the_types_and_their_tiers_are_the_spec_s_table():
    rows = table("| Type | Tier | Carries |")
    assert {t.__name__: t.tier.value for t in byoo.TYPES} == {r[0]: r[1] for r in rows}
    used = {p.type for b in byoo.RESOLUTION.blocks for p in (*b.inputs, *b.outputs)}
    assert used == set(byoo.TYPES)


def test_the_wires_are_the_spec_s_tables_and_every_wire_s_types_match():
    inside, across = table("| Id | Source port |"), table("| Id | Name |")
    assert list(byoo.WIRES) == [r[0] for r in inside]
    assert list(byoo.CROSS) == [r[0] for r in across]
    for wid, src, tgt, kind, present in inside:
        w = byoo.WIRES[wid]
        assert (*ends(w), w.source_type.__name__, w.target_type.__name__) == (src, tgt, kind, kind)
        coupling, _, declaration = present.partition(", ")
        if present == "with its target":
            assert w.target.nullable and w.coupling is None, wid
        elif present == "always":
            assert w.coupling is None, wid
        else:
            suffix = next((v for k, v in SUFFIX.items() if declaration.startswith(k)), None)
            assert w.coupling == ":".join(filter(None, (coupling, suffix))), wid
    for wid, name, src, tgt, kind in across:
        c = byoo.CROSS[wid]
        assert (c.name, *ends(c), c.source_type.__name__) == (name, src, tgt, kind), wid
        assert issubclass(c.source_type, c.target_type), wid


def test_the_counts_are_the_spec_s():
    resolution = byoo.RESOLUTION
    assert (
        len(resolution.blocks) == 20 and len(resolution.wires) == 47 and len(resolution.cross) == 6
    )
    roles = {Role.BOUNDARY: 2, Role.POLICY: 11, Role.MECHANISM: 2, Role.CONTROL: 5}
    assert Counter(b.role for b in resolution.blocks) == roles
    assert Counter(b.tier for b in resolution.blocks) == {
        Tier.ABSTRACT: 2,
        Tier.CONCRETE: 10,
        Tier.BOUND: 8,
    }
    coupled = {k for k, w in byoo.WIRES.items() if w.coupling}
    droppable = {k for k, w in byoo.WIRES.items() if w.target.nullable and not w.coupling}
    assert coupled == wire_ids("W-17, W-19, W-20, W-25, W-26, W-29, W-44, W-45")
    assert droppable == wire_ids("W-42, W-43, W-46") and 47 - len(coupled | droppable) == 36
    assert {c.name for c in resolution.cross} == resolution.declared == {"world", "held"}


def test_each_input_is_fed_exactly_once_and_the_resolution_is_acyclic():
    resolution = byoo.RESOLUTION
    fed = Counter((w.target.name, w.target_port) for w in (*resolution.wires, *resolution.cross))
    every = {(b.name, p.name) for b in resolution.blocks for p in b.inputs}
    assert set(fed) == every and set(fed.values()) == {1}
    before = {
        b.name: {w.source.name for w in resolution.wires if w.target is b}
        for b in resolution.blocks
    }
    order = list(graphlib.TopologicalSorter(before).static_order())
    assert [order.index(n) for n in ("decide", "actuate", "advance", "raise events")] == sorted(
        order.index(n) for n in ("decide", "actuate", "advance", "raise events")
    )


def test_the_wiring_rules_hold():
    wires, resolution = byoo.WIRES.values(), byoo.RESOLUTION

    def carrying(t: type) -> set[tuple[str, str]]:
        return {(w.target.name, w.target_port) for w in wires if w.source_type is t}

    assert carrying(byoo.Credential) == {("identify", "credential")}  # rule 3
    assert {t for t, _ in carrying(byoo.Actor)} == {"role assignment", "raise events"}
    role_check = {k for k, w in byoo.WIRES.items() if w.target.name == "role check"}
    assert role_check == wire_ids("W-6, W-15, W-17")  # rule 4
    assert {t for t, _ in carrying(byoo.Estimate)} == {"rule check", "raise events"}  # rule 6
    assert {t for t, _ in carrying(byoo.MetricVector)} == {"decide"}
    assert carrying(byoo.Reports) == {("raise events", "reports")}  # W-53, in every game
    assert byoo.WIRES["W-53"].coupling is None and list(byoo.WIRES)[-1] == "W-53"
    assert carrying(byoo.Disturbance) == {("actuate", "disturbance")}  # rule 7
    world = {
        (w.target.name, w.target.tier) for w in resolution.cross if w.source_type is byoo.World
    }
    assert world == {("observation", Tier.BOUND), ("actuate", Tier.BOUND)}
    assert all(w.target.role is Role.CONTROL for w in wires if w.source.role is Role.CONTROL)  # 8


def test_the_resolution_translates_and_passes_gds_core_verification():
    verified(byoo.RESOLUTION)
    spec, _ = build(byoo.RESOLUTION)
    assert spec.blocks["disturbance input"].tags["role"] == "disturbance"
    dst = [f for f in verify(*build(byoo.RESOLUTION)).findings if f.check_id == "DST-001"]
    assert [f.passed for f in dst] == [True]


def test_the_full_game_keeps_the_whole_resolution():
    resolution = byoo.full().reduce()
    assert [b.name for b in resolution.blocks] == list(BY_NAME)
    assert ids(resolution) == set(byoo.WIRES) | set(byoo.CROSS)


REDUCED = re.search(
    r"gives the reduced resolution: (.+?), with verbose persistence while a persisting hookup is bound\. "
    r"Its wires are (.+?), W-42 while a persisting hookup is bound, and the six cross-resolution wires\.",
    SPEC,
)
POSITIONS_ONLY = re.search(r"The positions-only variant also removes (W-\d+)", SPEC)


@pytest.mark.parametrize("hooked", [True, False])
def test_the_minimal_game_reduces_to_the_spec_s_reduced_resolution(hooked):
    binding = byoo.minimal()  # it binds the persisting hookup; the helper leaves it unbound
    resolution = (binding if hooked else with_persisting_hookup(binding, None)).reduce()
    blocks = set(re.split(r", | and ", REDUCED[1])) | ({"verbose persistence"} if hooked else set())
    assert {b.name for b in resolution.blocks} == blocks
    wires = wire_ids(REDUCED[2]) | set(byoo.CROSS) | ({"W-42"} if hooked else set())
    assert ids(resolution) == wires
    verified(resolution)


def test_the_positions_only_variant_also_removes_w19():
    binding = byoo.minimal(null_couplings=("C-K2",))
    resolution = with_persisting_hookup(binding, None).reduce()
    assert ids(resolution) == (wire_ids(REDUCED[2]) | set(byoo.CROSS)) - {POSITIONS_ONLY[1]}
    verified(resolution)


WORKED = {"letters": letters.Office, "eligibility": eligibility.Board, "game": game.Floor}


@pytest.mark.parametrize("hooked", [True, False])
@pytest.mark.parametrize("name", WORKED)
def test_the_letters_eligibility_and_game_examples_resolutions_pass_gds_core_verification(
    name, hooked
):
    binding = WORKED[name]().binding()  # each binds its persisting hookup by default
    resolution = (binding if hooked else with_persisting_hookup(binding, None)).reduce()
    assert ("verbose persistence" in {b.name for b in resolution.blocks}) is hooked
    verified(resolution)


# Planted faults, one or more for each extension.


def filling(fills=None, parts=(), couplings=()) -> m.Filling:
    return m.Filling(
        byoo.RESOLUTION, "bad", byoo.full().filling.fills | (fills or {}), parts, couplings
    )


def test_a_null_part_that_must_stay_is_null_filled_never_left_empty():  # (a)
    minimal = byoo.minimal()
    fills = {**minimal.filling.fills, "role check": None}
    with pytest.raises(m.UnfilledSlotError, match="concrete slot 'role check'"):
        m.Filling(byoo.RESOLUTION, "bad", fills, ("role", "metric", "ledger"))
    with pytest.raises(m.DeclarationError, match="'state check' cannot take a null filling"):
        filling({"state check": NullFill("allowed")})
    binds = {**minimal.binds, "verbose persistence": NullFill("nothing")}
    with pytest.raises(m.DeclarationError, match="'verbose persistence' cannot take a null"):
        m.Binding(minimal.filling, "bad", binds)
    with pytest.raises(m.DeclarationError, match="dropped block takes no null filling"):
        replace(BY_NAME["ledger rules"], null_filling=True)
    with pytest.raises(m.DeclarationError, match="nullable or null-filled"):
        replace(BY_NAME["decide"], null_filling=True)
    with pytest.raises(m.DeclarationError, match="never null has no owner"):
        replace(BY_NAME["state check"], owner="C-K2")
    assert minimal.folded == {
        "role assignment",
        "role check",
        "measure inputs",
        "oracle calls",
        "metric evaluation",
        "rule check",
    }


def test_a_coupling_that_touches_a_null_part_is_null():  # M1, the probe's first case
    minimal = byoo.minimal(null_couplings=())
    assert minimal.filling.off >= {"C-K1", "C-K3", "C-K4", "C-K5", "C-K6"}
    assert "W-20" not in ids(minimal.reduce()) and "C-K2" not in minimal.filling.off


def test_an_owned_slot_is_null_exactly_when_its_owner_is():  # M1, the probe's other cases
    role_null = {"role assignment": NullFill("{none}")}
    with pytest.raises(
        m.NullPartError, match="'role assignment' is null, its owner 'role' present"
    ):
        filling(role_null)
    with pytest.raises(m.NullPartError, match="'role check' is filled, its owner 'C-K1' null"):
        filling(role_null, parts=("role",))
    metric_null = {"measure inputs": NullFill("no question"), "metric evaluation": NullFill("none")}
    with pytest.raises(
        m.NullPartError, match="'measure inputs' is null, its owner 'metric' present"
    ):
        filling(metric_null)
    with pytest.raises(m.NullPartError, match="'rule check' is filled, its owner 'C-K4:rule' null"):
        filling(metric_null, parts=("metric",))
    with pytest.raises(m.NullPartError, match="'role check' is filled, its owner 'C-K1' null"):
        filling(couplings=("C-K1",))
    metric = filling(metric_null | {"rule check": NullFill("allowed")}, parts=("metric",))
    with pytest.raises(m.NullPartError, match="'oracle calls' is filled, its owner 'metric' null"):
        m.Binding(metric, "bad", byoo.full().binds)
    with pytest.raises(m.DeclarationError, match="null parts and couplings must be collections"):
        filling(couplings="C-K2")


def test_conditional_wires_leave_with_their_coupling_and_an_unfed_input_is_refused():  # (b)
    with pytest.raises(m.DeclarationError, match="resolution 'byoo' has no coupling 'C-K7'"):
        filling(couplings=("C-K7",))
    with pytest.raises(m.DeclarationError, match="resolution 'byoo' has no part 'metrics'"):
        filling(parts=("metrics",))
    typo = replace(byoo.WIRES["W-19"], coupling="C-K22")
    with pytest.raises(m.DeclarationError, match="resolution 'byoo' declares no coupling 'C-K22'"):
        replace(
            byoo.RESOLUTION, wires=tuple(typo if k == "W-19" else w for k, w in byoo.WIRES.items())
        )
    held = filling(couplings=("C-K4:rule",), fills={"rule check": NullFill("allowed")})
    gone = (set(byoo.WIRES) | set(byoo.CROSS)) - ids(
        m.Binding(held, "demo", byoo.full().binds).reduce()
    )
    assert gone == {"W-29", "W-9", "W-32"}  # the rule's wire, and those of the folded rule check
    no_w18 = replace(byoo.RESOLUTION, wires=tuple(w for k, w in byoo.WIRES.items() if k != "W-18"))
    minimal = byoo.minimal()
    bad = m.Filling(no_w18, "minimal", minimal.filling.fills, ("role", "metric", "ledger"))
    with pytest.raises(m.UnfedInputError, match="state check.positions"):
        m.Binding(bad, "demo", minimal.binds).reduce()


def test_the_disturbance_tag_lets_dst001_refuse_a_disturbance_into_a_policy_role_block():  # (c)
    d = (Port("d", byoo.Disturbance),)
    push = Block("push", Role.POLICY, Tier.BOUND, d, d)
    src = BY_NAME["disturbance input"]
    bad = m.Resolution("bad", (src, push), (Wire(src, "disturbance", push, "d"),))
    assert [f.check_id for f in verify(*build(bad)).failures] == ["DST-001"]
    untagged = replace(src, disturbance=False)
    quiet = m.Resolution("quiet", (untagged, push), (Wire(untagged, "disturbance", push, "d"),))
    assert verify(*build(quiet)).ok  # without the tag the check cannot see it
    with pytest.raises(m.DeclarationError, match="only a BoundaryAction"):
        replace(BY_NAME["actuate"], disturbance=True)


def test_a_bad_game_builds_and_verifies():
    """A well-formed but useless game: the base refuses ill-formedness, never a bad game.

    At block level a fill is opaque, so the useless declarations stand as the fills of their slots:
    a state check whose guard can never be satisfied, a role check that grants only to a role no
    actor holds, and a metric evaluation whose metric is unrelated to any goal. The game fills, binds,
    reduces to the whole resolution and verifies with the expected warnings only.
    """
    useless = {
        "state check": "guard: MUST (x and not x) before any action",
        "role assignment": "every claim to {clerk}",
        "role check": "Gamma = {(auditor, *, *)}: no actor holds auditor",
        "metric evaluation": "L_1 = the number of vowels in the case id; epsilon = 0",
    }
    bad = m.Binding(filling(useless), "bad game deployment", byoo.full().binds)
    resolution = bad.reduce()
    assert ids(resolution) == set(byoo.WIRES) | set(byoo.CROSS)
    verified(resolution)

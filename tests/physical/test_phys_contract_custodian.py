"""CT-CU-1 and CT-CU-2 (test design 3.1): the custodian's boundary, as the spec can run it today.

* CT-CU-1 (7.3 row 6, K-1): a store that declines an append changes no decision. The result says the write was applied, the
  decision, the move result, the world and the held state are those of a store that accepts, and the entries are what the
  store kept. The other half of the case (the decline told as ``cannot be determined`` on the entries, naming the store)
  needs the append's outcome as a value, which the spec's ``Entries`` port cannot hold: it is a phase-4 case.
* CT-CU-2 (identify): an unverified credential gives the refusal "credential not verified"; observation reads nothing and
  actuate writes nothing for it, the verdict alone reaching observation (LR-10), however valid the draft.

The refusal itself ("credential not verified") is produced by the test kit's own ``authority()`` (:mod:`phys_kit`),
not by spec code, which has no identify: that half of CT-CU-2 guards future bindings (the world adapters, the MCP and command-line adapter) and
binds to the real authority in phase 4. Its downstream half (observation reads nothing, actuate writes nothing) does
exercise spec code.
"""

from __future__ import annotations

import phys_kit as kit
import pytest
from functional.base import Pos, Who
from logical.examples import minimal
from support.world import EmulatedWorld, Sensor

CASE = "d1"
ANA = {"tok-ana": Who("ana", ())}


def desk(**kw) -> kit.Run:
    world = EmulatedWorld({(CASE, "text"): "", (CASE, "note"): ""})
    return kit.Run(minimal.review(), world, None, ANA, {CASE: None}, **kw)


SCRIPT = [
    ("write", {"text": "a line"}),
    ("write", {"submit": True}),
    ("decide", {"verdict": "accept", "note": "ok"}),
    ("decide", {"verdict": "accept"}),  # refused: the case is closed
]


def play(run: kit.Run) -> list[dict]:
    return [run.resolve("ana", a, CASE, p) for a, p in SCRIPT]


def test_a_store_that_declines_every_append_changes_no_decision_move_result_world_or_held_state(
    monkeypatch,
):
    kept = desk()
    resolutions = play(kept)
    monkeypatch.setattr(kit, "Store", kit.DecliningStore)
    declining = desk()
    other = play(declining)
    for a, b in zip(resolutions, other, strict=True):
        for port in (
            "decide.decision",
            "actuate.move_result",
            "actuate.world",
            "advance.held",
            "reply.result",
        ):
            assert a[port] == b[port], port
    assert [kit.actuated(v) for v in other] == ["applied", "applied", "applied", None]
    assert [bool(v["actuate.move_result"].written) for v in other[:3]] == [True, False, True]
    assert declining.world.values() == kept.world.values() and declining.held == kept.held
    assert declining.position(CASE) == Pos("accepted", status="closed")


def test_the_declining_store_was_asked_and_kept_nothing_while_the_result_says_the_write_was_applied(
    monkeypatch,
):
    monkeypatch.setattr(kit, "Store", kit.DecliningStore)
    run = desk()
    v = run.resolve("ana", "write", CASE, {"text": "a line"})
    assert (
        run.store.declined == len(v["raise events.events"]) > 0
    )  # every event was offered to the store
    assert v["verbose persistence.entries"] == () and run.store.entries == []
    reply = v["reply.result"]
    assert reply.move_result.kind == "applied" and reply.decision == v["decide.decision"]
    assert reply.move_result.written
    assert run.world.values()[(CASE, "text")] == "a line"


# CT-CU-2


def looked(reads: list):
    """A sensor view that lists every record the sensor looks up (actuate and the snapshot read the emulated world apart)."""

    def view(world, key):
        reads.append(key)
        return world.record(key)

    return view


def watched() -> tuple[kit.Run, EmulatedWorld, list]:
    reads: list = []
    world = EmulatedWorld({(CASE, "text"): "", (CASE, "note"): ""})
    sensors = [Sensor("world", world, view=looked(reads), procedure="emulated read")]
    return kit.Run(minimal.review(), world, sensors, ANA, {CASE: None}), world, reads


def test_an_unverified_credential_gives_the_refusal_and_observation_reads_nothing_and_actuate_writes_nothing():
    run, world, reads = watched()
    before = world.snapshot()
    reads.clear()
    v = run.resolve("eve", "write", CASE, {"text": "a line"}, outside={(CASE, "note"): "theirs"})
    assert kit.refusals(v) == (("identify", ("credential not verified",), ("credential",)),)
    assert v["identify.actor"] is None
    assert [
        v[f"observation.{p}"] for p in ("positions", "observation", "last", "afforded", "reports")
    ] == [None] * 5
    assert reads == []  # no sensor looked at the world
    assert v["actuate.move_result"] is None and kit.actuated(v) is None
    assert world.values() == {
        **{k: x for k, (x, _) in before.items()},
        (CASE, "note"): "theirs",
    }  # w alone
    assert run.position(CASE) is None


def test_the_same_draft_under_a_verified_credential_is_read_and_actuates():
    run, _, reads = watched()
    v = run.resolve("ana", "write", CASE, {"text": "a line"})
    assert kit.actuated(v) == "applied" and v["actuate.move_result"].written
    assert v["observation.observation"] and (CASE, "text") in reads


@pytest.mark.parametrize(
    "draft", [("write", {"text": "x"}), ("decide", {"verdict": "accept"}), ("nothing", {})]
)
def test_every_draft_under_an_unverified_credential_is_refused_at_identify_whatever_the_draft(
    draft,
):
    run = desk()
    v = run.resolve("eve", draft[0], CASE, draft[1])
    first = kit.refusals(v)[0]
    if (
        draft[0] == "nothing"
    ):  # intake refuses the draft first: no actor is known, and identify is not asked
        assert first[0] == "intake"
    else:
        assert first[:2] == ("identify", ("credential not verified",))
    assert v["observation.observation"] is None and v["actuate.move_result"] is None

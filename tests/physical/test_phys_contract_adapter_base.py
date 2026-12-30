"""CT-AD-1 and CT-AD-2 (test design 3.2): the base suite every adapter also passes (PD-6's contract).

An adapter is another representation of the world: it replaces an emulated world's ``record``, ``put`` and ``held`` and nothing
else. The cases are written once, over :class:`AdapterContract`, whose ``make`` gives a world over a state. They run now
on the spec's reference :class:`~support.world.EmulatedWorld` and on a second representation of another kind (an append-only
ledger), so that nothing here depends on the reference's own numbering; each adapter file of phase 4 subclasses the
contract and binds ``make`` to its store.

* CT-AD-1 (P-3): a sensor's ``read``, repeated with no outside change, returns the same value and token; it writes
  nothing and moves nothing, and its token comes from the store, never from a count of reads.
* CT-AD-2 (outside change): an outside change moves the record's token, a rewrite of the same value included; a write
  through a stale token is refused and leaves the record; "cannot say, re-read" is an accepted move result where the store
  gives no signal, and it too writes nothing.
"""

from __future__ import annotations

import pytest
from functional.base import Act, HeldState, Permissible, Shock
from logical.examples import minimal
from support.world import Actuator, EmulatedWorld, Sensor

CASE = "d1"
TEXT, NOTE = (CASE, "text"), (CASE, "note")
ACCEPTED = {"applied", "stale", "cannot be determined"}
"""The move results a world may give a write (:class:`functional.base.MoveResult`'s kinds)."""


class AdapterContract:
    """The base cases. A subclass sets :attr:`make`: a world holding the given state, as the adapter's store."""

    def make(self, state: dict) -> EmulatedWorld:
        raise NotImplementedError

    @pytest.fixture
    def world(self) -> EmulatedWorld:
        return self.make({TEXT: "first", NOTE: "n0"})

    @staticmethod
    def sensor(world: EmulatedWorld, name: str = "world") -> Sensor:
        return Sensor(name, world, procedure="emulated read")

    @staticmethod
    def result(world: EmulatedWorld, token: int, text: str = "mine", **shock: object):
        """Actuate a permissible decision for a write of ``text`` that relied on ``token``; the move result."""
        decl = minimal.review()
        permissible = Permissible(Act("write", CASE, {"text": text}), {"tokens": {TEXT: token}})
        out = Actuator(decl, world).actuate(
            {
                "decision": permissible,
                "held": HeldState({CASE: None}),
                "disturbance": Shock(**shock),
            }
        )
        return out["move_result"]

    @classmethod
    def write(cls, world: EmulatedWorld, token: int, text: str = "mine", **shock: object) -> str:
        """The kind of that move result."""
        return cls.result(world, token, text, **shock).kind

    # CT-AD-1

    def test_a_read_repeated_with_no_outside_change_returns_the_same_value_and_token(self, world):
        s = self.sensor(world)
        first = s.read(TEXT, 0)
        reads = [s.read(TEXT, n) for n in range(1, 8)]
        assert all((r.value, r.token) == (first.value, first.token) for r in reads)
        assert first.value == "first" and first.token == world.record(TEXT)[1]

    def test_a_read_writes_nothing_and_moves_nothing(self, world):
        s = self.sensor(world)
        before, held = world.snapshot(), world.held()
        for n in range(5):
            s.read(TEXT, n)
            s.read(NOTE, n)
            s.news(n)
        assert (world.snapshot(), world.held()) == (before, held)

    def test_the_token_comes_from_the_store_not_from_a_count_of_reads(self, world):
        a, b = self.sensor(world, "a"), self.sensor(world, "b")
        for n in range(20):
            a.read(TEXT, n)
        assert b.read(TEXT, 0).token == a.read(TEXT, 99).token == world.record(TEXT)[1]
        assert (
            a.read(NOTE, 0).token == world.record(NOTE)[1]
        )  # a record's reads are no other record's
        assert a.read((CASE, "absent"), 0) is None  # a variable the store does not hold is not read

    # CT-AD-2

    @pytest.mark.parametrize(
        "value", ["theirs", "first"], ids=["a changed value", "the same value rewritten"]
    )
    def test_an_outside_change_moves_the_records_token_a_rewrite_of_the_same_value_included(
        self, world, value
    ):
        before = self.sensor(world).read(TEXT, 0).token
        world.apply(Shock({TEXT: value}))
        after = self.sensor(world).read(TEXT, 1)
        assert after.token != before and after.value == value
        assert (
            self.sensor(world).read(NOTE, 1).token == world.record(NOTE)[1]
        )  # no other record moved

    def test_a_write_through_a_stale_token_is_refused_and_leaves_the_record(self, world):
        token = self.sensor(world).read(TEXT, 0).token
        world.apply(Shock({TEXT: "theirs"}))
        record = world.record(TEXT)
        assert self.write(world, token) == "stale"
        assert world.record(TEXT) == record and world.values()[TEXT] == "theirs"

    def test_a_write_through_the_current_token_actuates(self, world):
        token = self.sensor(world).read(TEXT, 0).token
        moved = self.result(world, token)
        assert moved.kind == "applied" and moved.written == ("text",)
        assert world.values()[TEXT] == "mine" and world.record(TEXT)[1] != token

    def test_cannot_say_re_read_is_an_accepted_move_result_and_writes_nothing(self, world):
        token = self.sensor(world).read(TEXT, 0).token
        before = world.snapshot()
        moved = self.result(world, token, disposition="cannot say")
        move_result_kind = moved.kind
        assert move_result_kind == "cannot be determined" and move_result_kind in ACCEPTED
        assert moved.written == ()
        assert world.snapshot() == before
        assert (
            self.write(world, self.sensor(world).read(TEXT, 1).token) == "applied"
        )  # after a re-read it actuates


class TestReferenceEmulatedWorld(AdapterContract):
    def make(self, state):
        return EmulatedWorld(state)


class Ledger(EmulatedWorld):
    """Another representation of the world: an append-only ledger, a record's token its entry's position in it."""

    def __init__(self, state=None, **kw):
        self.ledger = []
        super().__init__(state, **kw)

    def record(self, key):
        for n in range(len(self.ledger) - 1, -1, -1):
            if self.ledger[n][0] == key:
                return self.ledger[n][1], 1000 + 7 * n
        return None

    def put(self, key, value):
        self.ledger.append((key, value))

    def held(self):
        return tuple(dict.fromkeys(k for k, _ in self.ledger))


class TestLedger(AdapterContract):
    def make(self, state):
        return Ledger(state)

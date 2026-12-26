"""byoo's base at run time: decide on the losses and their reads, and the persisted entry (E4e)."""

from dataclasses import replace
from typing import ClassVar

import pytest
from functional import base as ex
from functional import byoo
from functional.base import PERMIT, Act, Event, Permit, Refusal, Ruling

U = Act("write", "c1", {"text": "t"})


class Measured(tuple):
    """A class's losses value, which carries the reads it relied on."""

    reads: ClassVar = {"tokens": {("c2", "text"): 4}, "positions": {"c2": None}}


def checks(**given):
    return {"proposal": U, "losses": None} | {p: PERMIT for p in ex._CHECKS} | given


def test_decide_refuses_on_a_losses_refusal_last_in_the_order():
    bad = ex.refused([("malformed oracle output", "missing parts")])  # planted: a malformed output
    d = ex.decide(checks(losses=bad))["decision"]
    assert d == Refusal(U, (("loss evaluation", ("malformed oracle output",), ("missing parts",)),))
    state = ex.refused([("not permitted", "has_text")])
    d = ex.decide(checks(state=state, losses=bad))["decision"]
    assert [c for c, _, _ in d.refusals] == ["state check", "loss evaluation"]


def test_decide_merges_the_losses_and_the_estimate_s_reads_into_the_permit():
    state = Ruling("permit", reads={"positions": {"c1": None}, "tokens": {("c1", "text"): 0}})
    rule = Ruling(
        "permit", reads={"tokens": {("c1", "note"): 2}}
    )  # the estimate's, via its verdict
    d = ex.decide(checks(state=state, rule=rule, losses=Measured((1.0,))))["decision"]
    assert isinstance(d, Permit) and d.losses == (1.0,)
    assert d.reads == {
        "positions": {"c1": None, "c2": None},
        "tokens": {("c1", "text"): 0, ("c1", "note"): 2, ("c2", "text"): 4},
    }


E = Event("decision", "c1", 3, ex.Who("ana"), frozenset({"none"}), {"decision": "d", "n": (1, 2)})


def test_an_entry_is_its_envelope_and_payload_with_a_content_hash():
    z = ex.entry(E, versions={"metric": "1"})
    assert (z.env.kind, z.env.case, z.env.n, z.env.actor) == ("decision", "c1", 3, ex.Who("ana"))
    assert z.payload == E.payload and len(z.env.hash) == 64 and z.env.id.startswith("z-")
    assert ex.entry(E, versions={"metric": "1"}) == z  # from content alone
    assert ex.entry(E, {"decision": "other"}).env.hash != z.env.hash
    assert ex.intact(z)
    tampered = replace(z, payload={"decision": "forged"})  # planted: an entry altered after hashing
    assert not ex.intact(tampered)


@pytest.mark.parametrize(
    ("value", "ok"),
    [((), True), ((ex.entry(E),), True), ((E,), False), ([ex.entry(E)], False)],  # planted: raw
)
def test_entries_are_tuples_of_entries(value, ok):
    assert ex.CONFORMS[byoo.Entries](value) is ok


def test_a_losses_refusal_after_an_ended_action_is_not_evaluated():
    bad = ex.refused([("malformed oracle output", "missing parts")])
    d = ex.decide(checks(intake=ex.refused([("malformed draft", "write")]), losses=bad))["decision"]
    assert [c for c, _, _ in d.refusals] == ["intake"]
    assert d.skipped[-1] == ("loss evaluation", "an earlier stage ended the action")


def test_the_losses_port_never_takes_a_permit():
    with pytest.raises(TypeError, match="permit"):  # planted: a permit on the losses port
        ex.decide(checks(losses=PERMIT))
    for t in (byoo.Losses, byoo.Estimate):
        assert not ex.CONFORMS[t](PERMIT) and ex.CONFORMS[t](ex.SKIPPED)


TAMPERS = {
    "case": "c2",
    "n": 4,
    "actor": ex.Who("ben"),
    "roles": frozenset(),
    "versions": {"metric": "2"},
    "kind": "landing",
    "provenance": "reported",
}


@pytest.mark.parametrize(("name", "value"), TAMPERS.items())
def test_h_covers_every_envelope_field_but_the_id_and_itself(name, value):
    z = ex.entry(E, versions={"metric": "1"})
    assert ex.intact(z)
    assert not ex.intact(replace(z, env=replace(z.env, **{name: value})))  # planted: a tamper


def h(payload):
    return ex.entry(replace(E, payload=payload)).env.hash


def test_h_ignores_dict_and_set_order_and_tells_kinds_apart():
    assert h({"a": 1, "b": 2}) == h({"b": 2, "a": 1})
    assert h({"s": frozenset("xyz")}) == h({"s": frozenset("zyx")})
    assert len({h({"x": ()}), h({"x": frozenset()}), h({"x": {}})}) == 3
    assert h({"x": {"a": 1}}) != h({"x": [["a", 1]]})
    assert h({"x": b"ab"}) != h({"x": "b'ab'"}) and h({"x": 1}) != h({"x": 1.0})
    with pytest.raises(TypeError, match="no canonical form"):  # planted: a value outside the form
        h({"x": object()})
    with pytest.raises(ValueError, match="float"):
        h({"x": float("nan")})


def test_the_provenance_follows_the_kind_and_is_one_of_four():
    assert ex.entry(replace(E, kind="landing")).env.provenance == "landed"
    assert ex.entry(E).env.provenance == "observed"
    with pytest.raises(ValueError, match="provenance"):  # planted: an undeclared provenance
        ex.entry(E, provenance="byoo")

"""byoo's base at run time: decide on the metrics and their reads, the persisted entry (E4e), and the
domain events raised from observation's reports (S5)."""

from dataclasses import dataclass, field, fields, replace
from typing import ClassVar

import pytest
from functional import base as ex
from functional import byoo
from functional.base import (
    ALLOWED,
    BASE,
    Act,
    Event,
    HeldState,
    Permissible,
    Refusal,
    Ruling,
    Shock,
)
from functional.evaluate import Evaluator
from functional.examples import eligibility, game, minimal, traceability
from functional.examples.letters import K_EXT, LOG, Office
from functional.model import Binding
from support.record import record, run

U = Act("write", "c1", {"text": "t"})


class Measured(tuple):
    """A game's metrics value, which carries the reads it relied on."""

    reads: ClassVar = {"tokens": {("c2", "text"): 4}, "positions": {"c2": None}}


def checks(**given):
    return {"move": U, "metrics": None} | {p: ALLOWED for p in ex._CHECKS} | given


def test_decide_refuses_on_a_metrics_refusal_last_in_the_order():
    bad = ex.refused([("malformed measure output", "missing parts")])  # planted: a malformed output
    d = ex.decide(checks(metrics=bad))["decision"]
    assert d == Refusal(
        U, (("metric evaluation", ("malformed measure output",), ("missing parts",)),)
    )
    state = ex.refused([("not admissible", "has_text")])
    d = ex.decide(checks(state=state, metrics=bad))["decision"]
    assert [c for c, _, _ in d.refusals] == ["state check", "metric evaluation"]


def test_decide_merges_the_metrics_and_the_estimate_s_reads_into_the_permissible_decision():
    state = Ruling("allowed", reads={"positions": {"c1": None}, "tokens": {("c1", "text"): 0}})
    rule = Ruling(
        "allowed", reads={"tokens": {("c1", "note"): 2}}
    )  # the estimate's, via its verdict
    d = ex.decide(checks(state=state, rule=rule, metrics=Measured((1.0,))))["decision"]
    assert isinstance(d, Permissible) and d.metrics == (1.0,)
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


V1_HASH = "c9372540392177e4213ec9a64ece7b5beaf83d507fe679cb549cfd5461adad89"  # pinned before schema


def test_an_entry_of_schema_1_keeps_its_hash_and_id():
    z = ex.entry(Event("k", "c", 3, None, None, {"a": 1}))
    assert (z.env.hash, z.env.id) == (V1_HASH, "z-" + V1_HASH[:16])


def test_raising_the_schema_changes_the_hash_and_the_id(monkeypatch):
    monkeypatch.setitem(ex.COVERED, 2, (*ex.COVERED[1], "schema"))  # planted: a later version
    z1, z2 = ex.entry(E), ex.entry(E, schema=2)
    assert z2.env.hash != z1.env.hash
    assert z2.env.id != z1.env.id
    assert ex.intact(z2)


def test_an_altered_schema_fails_intact(monkeypatch):
    monkeypatch.setitem(ex.COVERED, 2, (*ex.COVERED[1], "schema"))
    z = ex.entry(E, schema=2)
    assert not ex.intact(replace(z, env=replace(z.env, schema=1)))


@dataclass(frozen=True)
class Wider(ex.Envelope):
    extra: str = ""


@dataclass(frozen=True)
class WiderDeclared(Wider):
    covered_extra: ClassVar[tuple[str, ...]] = ("extra",)


def _widened(kind, extra):
    z = ex.entry(E)
    return kind(**{f.name: getattr(z.env, f.name) for f in fields(ex.Envelope)}, extra=extra)


def test_a_subclass_field_it_does_not_declare_leaves_h_unmoved():
    assert ex._h(_widened(Wider, "x"), {}) == ex._h(_widened(Wider, "y"), {})


def test_a_subclass_field_it_declares_moves_h():
    assert ex._h(_widened(WiderDeclared, "x"), {}) != ex._h(_widened(WiderDeclared, "y"), {})


def _versions_without_schema(covered):
    return [v for v, names in covered.items() if v >= 2 and "schema" not in names]


def test_every_version_from_2_covers_schema(monkeypatch):
    assert _versions_without_schema(ex.COVERED) == []
    monkeypatch.setitem(ex.COVERED, 2, ex.COVERED[1])  # planted: a version that omits it
    assert _versions_without_schema(ex.COVERED) == [2]


def result_or_kind(f):
    """What f returns, or the kind of what it raises: so a crash is an unequal result_or_kind, not an error."""
    try:
        return f()
    except Exception as x:  # noqa: BLE001
        return type(x)


def test_an_unknown_schema_is_not_intact():
    z = ex.entry(E)
    assert result_or_kind(lambda: ex.intact(replace(z, env=replace(z.env, schema=99)))) is False


def test_an_unknown_schema_is_not_built():
    assert result_or_kind(lambda: ex.entry(E, schema=99)) is ValueError


@pytest.mark.parametrize(
    ("value", "ok"),
    [((), True), ((ex.entry(E),), True), ((E,), False), ([ex.entry(E)], False)],  # planted: raw
)
def test_entries_are_tuples_of_entries(value, ok):
    assert ex.CONFORMS[byoo.Entries](value) is ok


def test_a_metrics_refusal_after_an_ended_action_is_not_evaluated():
    bad = ex.refused([("malformed measure output", "missing parts")])
    d = ex.decide(checks(intake=ex.refused([("malformed draft", "write")]), metrics=bad))[
        "decision"
    ]
    assert [c for c, _, _ in d.refusals] == ["intake"]
    assert d.skipped[-1] == ("metric evaluation", "an earlier stage ended the action")


def test_the_metrics_port_never_takes_an_allowed_ruling():
    with pytest.raises(
        TypeError, match="allowed"
    ):  # planted: an allowed ruling on the metrics port
        ex.decide(checks(metrics=ALLOWED))
    for t in (byoo.MetricVector, byoo.Estimate):
        assert not ex.CONFORMS[t](ALLOWED) and ex.CONFORMS[t](ex.SKIPPED)


TAMPERS = {
    "case": "c2",
    "n": 4,
    "actor": ex.Who("ben"),
    "roles": frozenset(),
    "versions": {"metric": "2"},
    "kind": "actuation",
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
    assert ex.entry(replace(E, kind="actuation")).env.provenance == "actuated"
    assert ex.entry(E).env.provenance == "observed"
    with pytest.raises(ValueError, match="provenance"):  # planted: an undeclared provenance
        ex.entry(E, provenance="byoo")


@dataclass
class Reporting(Office):
    """A rig whose adapters report each outside change to a request since they last looked."""

    seen: dict = field(default_factory=dict)
    sent: list = field(default_factory=list)

    def observation(self, i):
        out, world = super().observation(i), i["world"]
        # the action ended: no system of record is read (W-13); report next time
        if out["reports"] is None:
            return out
        changed = [k for k, (_, t) in world.items() if k[1] in K_EXT and self.seen.get(k, t) != t]
        self.seen |= {k: t for k, (_, t) in world.items()}
        reports = tuple(ex.Report("request amended", c, {k: world[c, k][0]}) for c, k in changed)
        self.sent.append(reports)
        return out | {"reports": reports}


AMEND = [("rae", "open", "c1", {"request": "A letter for a grant"}),
         ("rae", "submit", "c1", None, Shock({("c1", "request"): "An amended request"})),
         ("dov", "write", "c1", {"draft": {"purpose": "Why"}})]  # fmt: skip


def _amend(office, binding=None):
    resolutions = [{"request": {"credential": f"tok-{w}", "draft": Act(a, c, p or {})},
              "disturbance input": {"disturbance": (s or [Shock()])[0]}, "receipt input": {"receipts": ()}}
             for w, a, c, p, *s in AMEND]  # fmt: skip
    x0 = {"world": {}, "held": HeldState({"c1": None})}
    return run(binding or office.binding(), x0, resolutions, **BASE)


def test_an_outside_change_observation_reports_raises_an_e_d_event_a_c_k6_rule_persists(
    monkeypatch,
):
    loud = Reporting()
    r = _amend(loud)
    report = ex.Report("request amended", "c1", {"request": "An amended request"})
    assert loud.sent == [
        (),
        (),
        (report,),
    ]  # observation reports it on W-53 the resolution after it actuated
    (z,) = [
        z for z in record(loud, r.values) if z.env.kind == report.kind
    ]  # the event keeps it whole
    assert (z.env.case, z.env.n, z.env.actor, z.env.roles) == ("c1", 2, None, None)
    assert z.payload == report.change and z.env.provenance == "observed"
    assert all(z.env.kind != report.kind for s in loud.stores.values() for z in s)  # N_D lacks it
    monkeypatch.setitem(LOG, report.kind, "case log")  # a C-K6 rule names the E_D kind
    quiet = Reporting()
    _amend(quiet)
    (z,) = [z for z in quiet.stores["case log"] if z.env.kind == report.kind]
    assert z.payload == {"request": "An amended request"}


def test_an_event_raised_from_an_adapter_s_report_is_persisted_with_the_adapter_provenance():
    (e,) = ex.reported((ex.Report("request amended", "c1", {"request": "r"}),), 3)
    assert ex.entry(e).env.provenance == "observed"  # C-B3.2: an adapter observed it, not R-8's
    assert ex.entry(e, {"request": "r", "seen": 1}).env.provenance == "observed"
    (clash,) = ex.reported((ex.Report("actuation", "c1"),), 3)  # an E_D kind named as a base kind
    assert ex.entry(clash).env.provenance == "observed"
    same = Event(clash.kind, clash.case, clash.n, None, None, clash.payload)  # the base's actuation
    assert ex.entry(same).env.provenance == "actuated" and same != clash
    assert ex.entry(e, provenance="reported").env.provenance == "reported"  # an explicit one wins
    for kind, want in [
        ("actuation", "actuated"),
        ("measurement", "actuated"),
        ("decision", "observed"),
    ]:
        assert ex.entry(replace(E, kind=kind)).env.provenance == want
    assert ex.entry(E) == ex.entry(E, E.payload)  # unchanged for every other event


def _ask(who, action, case, params=None):
    draft = Act(action, case, params or {})
    return {
        "request": {"credential": who, "draft": draft},
        "disturbance input": {"disturbance": Shock()},
        "receipt input": {"receipts": ()},
    }


GAMES = {
    "minimal": (minimal.Desk, {"world": {}, "held": HeldState({"c1": None})},
                _ask("tok-ana", "write", "c1", {"text": "A first draft"})),
    "letters": (Office, {"world": {}, "held": HeldState({"c1": None})},
                _ask("tok-rae", "open", "c1", {"request": "A letter for a grant"})),
    "game": (game.Floor, game.x0(), _ask("tok-ana", "take", "c1")),
    "eligibility": (eligibility.Board, eligibility.initial(), _ask("tok-oto", "a_y", None)),
}  # fmt: skip


@pytest.mark.parametrize("name", GAMES)
def test_every_game_raises_one_e_d_event_per_report_and_none_once_the_action_ended(name):
    deployment, x0, given = GAMES[name]
    binding = deployment().binding()
    report = ex.Report("outside change", None, {"note": "planted"})

    def observation(i):
        out = binding.binds["observation"](i)
        return out if out["reports"] is None else out | {"reports": (report,)}

    reporting = Binding(binding.filling, binding.by, {**binding.binds, "observation": observation})
    ev = Evaluator(reporting, **BASE)
    _, out = ev.resolve(x0, given)
    assert out["observation.reports"] == (report,)
    assert [e for e in out["raise events.events"] if e.reported] == list(ex.reported((report,), 0))
    unknown = {**given, "request": {**given["request"], "credential": "tok-nobody"}}
    _, out = ev.resolve(
        x0, unknown
    )  # identify refuses, so observation reads nothing and reports nothing
    assert out["observation.reports"] is None
    assert not any(e.reported for e in out["raise events.events"])


MEASURERS = {
    "letters": (Office, {"world": {}, "held": HeldState({"c1": None})}, "tok-dov"),
    "game": (game.Floor, game.x0(), "tok-cy"),
    "eligibility": (eligibility.Board, eligibility.initial(), "tok-oto"),
    "traceability": (traceability.Office, {"world": {}, "held": HeldState({"c1": None})}, "tok-eli"),
}  # fmt: skip


@pytest.mark.parametrize("name", MEASURERS)
def test_every_game_with_an_assessment_raises_its_decision_and_one_assessment_event(name):
    deployment, x0, who = MEASURERS[name]
    after, out = Evaluator(deployment().binding(), **BASE).resolve(x0, _ask(who, "a_y", None))
    events, o = out["raise events.events"], out["actuate.move_result"]
    assert [e.kind for e in events] == ["decision", "measurement"]  # no actuation event (spec 2.4)
    (m,) = events[1:]
    assert m.case is None and m.payload == {"move_result": o, "y": after["held"].y}  # y⁺


@pytest.mark.parametrize(
    ("value", "ok"),
    [((), True), (None, True), ((ex.Report("k", "c1"),), True),
     ((E,), False),  # planted: a raw event where a report belongs
     ([ex.Report("k", "c1")], False),  # planted: a list in place of a tuple
     (ex.Report("k", "c1"), False)],
)  # fmt: skip
def test_the_reports_port_takes_only_a_tuple_of_reports_or_none(value, ok):
    assert ex.CONFORMS[byoo.Reports](value) is ok


@pytest.mark.parametrize("name", GAMES)
def test_every_game_s_reads_carry_their_token_source_and_time(name):
    deployment, x0, given = GAMES[name]
    ev = Evaluator(deployment().binding(), **BASE)
    x1, _ = ev.resolve(x0, given)
    again = _ask("tok-dov", "write", "c1", {"draft": {}}) if name == "letters" else given
    _, out = ev.resolve(x1, again)  # read at index 1, so a time left at 0 shows; the write reads ξ̂
    reads = out["observation.observation"].values()
    assert reads and all(r.source and r.time == x1["held"].n == 1 for r in reads)
    with pytest.raises(TypeError):  # planted: a read with no source or time
        ex.Read(None, 0)


@pytest.mark.parametrize(
    ("value", "ok"),
    [({}, True), (None, True), ({("c1", "text"): ex.Read("t", 1, "documents", 0)}, True),
     ({("c1", "text"): ("t", 1)}, False)],  # planted: a value and token, no read
)  # fmt: skip
def test_the_observation_port_takes_only_reads(value, ok):
    assert ex.CONFORMS[byoo.Observation](value) is ok


def test_the_first_unknown_mark_among_a_metrics_input_values_is_by_case_then_fact():
    a, b = (ex.UnknownFact(f"an unknown fact: no record of {k!r}") for k in "ab")
    assert ex.unknown_input({"c2": {"a": a}, "c1": {"z": 1.0, "b": b}}) is b
    assert ex.unknown_input({"c1": {"a": None}}) is None

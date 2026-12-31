"""The call's line through the five operations and an emulated log sink (C-B3.16, C-B3.17, mission R-17).

Act and the listing run for real, over the letters game: ``listing.run_with_listing`` and ``listing.listed``. Reading
the declarations, a case and a rig's state have no runnable form before the adapter (C-B5.1, phase 4): each is
tested as the line built from a call record and its result, handed to the sink, which tests the line and not a call.
"""

from __future__ import annotations

import gc
import weakref
from dataclasses import replace

import pytest
from functional import base as ex
from functional.base import Act, HeldState, Refusal, Shock
from functional.evaluate import Evaluator
from functional.examples.letters import Office
from logical import listing
from logical.components import BASE
from logical.declarations import Action
from logical.examples import letters
from support.sink import Sink

SECRET = "SECRET-value-7f3a"
CREDENTIAL = "tok-dov"
FULL = {"purpose": SECRET, "evidence": "What", "commitment": "How"}
DRAFTING = [
    ("rae", "open", "c1", {"request": "A letter"}),
    ("rae", "submit", "c1"),
]


def decl():
    grants = letters.GRANTS | {("drafter", "view", "*"), ("signer", "view", "*")}
    base = letters.letters(grants=grants)
    view = Action("view", frozenset(), ("drafting",), kind="read", rel=frozenset({"draft"}))
    return replace(base, actions=(*base.actions, view))


def rig():
    d = decl()
    ev = Evaluator(letters.board(Office(), d), **BASE)
    x = {"world": {}, "held": HeldState({"c1": None})}
    for who, action, case, *rest in DRAFTING:
        ask = {
            "request": {"credential": f"tok-{who}", "draft": Act(action, case, *rest)},
            "disturbance input": {"disturbance": Shock()},
            "receipt input": {"receipts": ()},
        }
        x, _ = ev.resolve(x, ask)
    return letters.board(Office(), d), x


def act(sink, credential, action, case="c1", params=None):
    binding, x = rig()
    return listing.run_read(binding, x, credential, action, case, params, sink=sink)[1]


def test_an_admitted_and_a_refused_act_each_give_exactly_one_line_with_the_last_entrys_hash():
    for credential, action, params, first, last in (
        (CREDENTIAL, "write", {"draft": FULL}, "admitted", "applied"),
        ("tok-rae", "view", None, "refused", "not permissible to the role"),
        ("bad-credential", "view", None, "refused", "credential not verified"),
    ):
        sink = Sink()
        v = act(sink, credential, action, params=params)
        assert len(sink.lines) == 1, sink.lines
        out = sink.lines[0]
        assert out.startswith(f"time={ex.instant(2)} op=act case=c1 kinds={first},"), out
        assert out.split(" hash=")[0].endswith(last), out
        assert out.endswith(" hash=" + v["ledger pipeline.entries"][-1].env.hash)
        assert len(out) <= ex.LINE_BOUND and len(out.splitlines()) == 1
    assert isinstance(v["decide.decision"], Refusal)


def test_a_planted_secret_value_and_a_credential_are_absent_from_every_line():
    sink = Sink()
    act(sink, CREDENTIAL, "write", params={"draft": FULL})
    act(sink, "tok-planted-credential", "write", params={"draft": FULL})
    binding, x = rig()
    listing.listed(binding, x, CREDENTIAL, sink)
    listing.listed(binding, x, "tok-planted-credential", sink)
    assert len(sink.lines) == 4
    for out in sink.lines:
        assert SECRET not in out and "tok-" not in out and "credential=" not in out


def test_a_listing_gives_one_line_admitted_or_refused_with_no_hash():
    binding, x = rig()
    sink = Sink()
    assert listing.listed(binding, x, CREDENTIAL, sink).actor is not None
    assert listing.listed(binding, x, "nobody", sink).actor is None
    ok, no = sink.lines
    assert ok == f"time={ex.instant(2)} op=listing case=- kinds=admitted"
    assert no == f"time={ex.instant(2)} op=listing case=- kinds=refused,credential not verified"


@pytest.mark.parametrize("op", ["declarations", "case", "state"])
def test_the_three_reads_give_one_bounded_line_each_from_a_call_record_and_its_result(op):
    """No operations interface exists before phase 4 (C-B5.1): the line is built from a call record and handed on."""
    sink = Sink()
    for kinds in (("admitted",), ("refused", "credential not verified")):
        sink(ex.call_line(ex.instant(2), op, "c1" if op == "case" else None, kinds))
    assert len(sink.lines) == 2
    assert all(
        f"op={op} " in out and "hash=" not in out and len(out) < ex.LINE_BOUND for out in sink.lines
    )


def test_a_result_with_an_unknown_kind_and_a_long_case_id_gives_one_bounded_line_without_raising():
    out = ex.call_line(ex.instant(2), "act", "c" * 9_000, ("refused", "an invented kind"), "zz")
    assert len(out) <= ex.LINE_BOUND and len(out.splitlines()) == 1 and "kinds=refused,other" in out


def test_the_base_holds_no_line_after_a_run_against_the_sink():
    binding, x = rig()
    sink = Sink()
    ref = weakref.ref(sink)
    listing.run_read(binding, x, CREDENTIAL, "view", "c1", sink=sink)
    listing.listed(binding, x, CREDENTIAL, sink)
    assert len(sink.lines) == 2
    del sink
    gc.collect()
    assert ref() is None  # nothing in the base keeps the sink, so nothing keeps what it was handed


def test_with_no_sink_bound_no_line_is_made(monkeypatch):
    made = []
    monkeypatch.setattr(ex, "call_line", lambda *a, **k: made.append(a))
    binding, x = rig()
    listing.run_read(binding, x, CREDENTIAL, "view", "c1")
    listing.listed(binding, x, CREDENTIAL)
    assert made == []


def test_a_raising_sink_after_an_actuation_still_returns_the_result_with_the_line_said_cannot_be_determined():
    """C-B5.18, C-B3.13: the world changed, so the result goes out and says the line is cannot be determined."""
    binding, x = rig()

    def down(line):
        raise OSError("sink is down")

    try:
        got = listing.run_read(binding, x, CREDENTIAL, "write", "c1", {"draft": FULL}, sink=down)
    except Exception as e:  # noqa: BLE001
        got = e
    assert not isinstance(got, Exception), f"the failed sink escaped: {got!r}"
    nxt, v = got
    assert nxt["held"].n == x["held"].n + 1
    assert v["call line"] == "cannot be determined"
    assert v["reply.result"].move_state == "applied"


def test_a_listing_line_takes_its_refused_kind_from_identifys_verdict():
    binding, x = rig()

    def unreachable(i):
        return {"verdict": ex.refused([("cannot be determined", "credential")]), "actor": None}

    stub = replace(binding, binds={**binding.binds, "identify": unreachable})
    sink = Sink()
    listing.listed(stub, x, CREDENTIAL, sink)
    assert sink.lines == [
        f"time={ex.instant(2)} op=listing case=- kinds=refused,cannot be determined"
    ]


def test_an_interrupt_in_the_sink_is_not_swallowed():
    binding, x = rig()

    def stop(line):
        raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        listing.run_read(binding, x, CREDENTIAL, "view", "c1", sink=stop)


def test_an_act_refused_by_the_improvement_rule_names_that_kind_and_not_other():
    refusal = Refusal(
        Act("triage", "c1"), (("rule check", ("improvement rule broken",), ("triage",)),)
    )
    state = {"held": HeldState({"c1": None})}
    out = listing._act_line(state, Act("triage", "c1"), {"decide.decision": refusal})
    assert "kinds=refused,improvement rule broken" in out and ex.OTHER not in out

"""Reads and the declared relevant information, through the resolution (LR-26, LR-27, LR-34).

A granted read returns the values of its Rel_a, with token, source and time; a read or an execute that is not
granted or not afforded is refused like any action, by the role check or the state check; and a declared Rel_a
replaces the default whole. The listing is used as a lens where a test says so.
"""

from __future__ import annotations

from dataclasses import replace

from functional.base import Act, HeldState, Permissible, Refusal, Shock
from functional.evaluate import Evaluator
from functional.examples import game as game_fx
from functional.examples.letters import Office
from logical import listing, oracles
from logical.components import BASE
from logical.declarations import SIGMA, Action, GameDeclaration
from logical.examples import game, letters
from support import listings


def with_rel(decl: GameDeclaration, name: str, rel: frozenset[str] | None) -> GameDeclaration:
    return replace(
        decl, actions=tuple(replace(a, rel=rel) if a.name == name else a for a in decl.actions)
    )


# LR-34: the override replaces the default whole


def test_a_declared_rel_replaces_the_default_whole_on_one_action_of_each_of_two_examples():
    """LR-34: change one declaration in a copy, and the generated listed variables are exactly the union with it."""
    base = letters.letters()
    before = listings.game_listings(base)
    assert before.of("requester", "intake").listed_variables == (SIGMA,)
    over = listings.game_listings(with_rel(base, "submit", frozenset({"request"})))
    assert over.of("requester", "intake").listed_variables == (
        "request",
    )  # replaced whole: no σ unless named
    for s in before.listings:  # no other role at a stage changes
        if (s.role, s.position) != ("requester", "intake"):
            assert over.of(s.role, s.position) == s
    # the drafter at drafting: write is overridden, finish keeps its default
    d = listings.game_listings(with_rel(base, "write", frozenset({"request"}))).of(
        "drafter", "drafting"
    )
    assert d.listed_variables == ("draft", "request", SIGMA)  # write: request; finish: draft, σ
    # a second example: the game's take
    q = game.work_queue()
    assert listings.game_listings(q).of("worker", "queued").listed_variables == (SIGMA,)
    swapped = listings.game_listings(with_rel(q, "take", frozenset({"defects"})))
    assert swapped.of("worker", "queued").listed_variables == ("defects",)
    assert swapped.of("worker", "doing") == listings.game_listings(q).of("worker", "doing")
    assert "defects" in listings.listing_table(with_rel(q, "take", frozenset({"defects"})))
    # clearing the override restores the default
    assert listings.game_listings(
        with_rel(with_rel(q, "take", frozenset({"defects"})), "take", None)
    ) == listings.game_listings(q)


# LR-27 and LR-26: reads and executes through the resolution

STAGES = ("intake", "drafting", "signing", "sent")
FULL = {"purpose": "Why", "evidence": "What", "commitment": "How"}


def reading(at: tuple[str, ...] = STAGES) -> GameDeclaration:
    """Letters with ``view``, a read of the draft and the request, granted to the drafter and the signer."""
    grants = letters.GRANTS | {("drafter", "view", "*"), ("signer", "view", "*")}
    base = letters.letters(grants=grants)
    view = Action("view", frozenset(), at, kind="read", rel=frozenset({"draft", "request"}))
    return replace(base, actions=(*base.actions, view))


def ask(who, action, case, params=None):
    return {
        "request": {"credential": f"tok-{who}", "draft": Act(action, case, params or {})},
        "disturbance input": {"disturbance": Shock()},
        "receipt input": {"receipts": ()},
    }


def played(moves, decl):
    ev = Evaluator(letters.board(Office(), decl), **BASE)
    x = {"world": {}, "held": HeldState({"c1": None})}
    for who, action, case, *rest in moves:
        x, _ = ev.resolve(x, ask(who, action, case, *rest))
    return x


DRAFTING = [
    ("rae", "open", "c1", {"request": "A letter"}),
    ("rae", "submit", "c1"),
    ("dov", "write", "c1", {"draft": FULL}),
]


def test_a_granted_read_returns_the_values_of_rel_with_token_source_and_time():
    """LR-27: the listing's row for a read holds the values of its Rel_a, inside the listed variables."""
    decl = reading()
    x = played(DRAFTING, decl)
    binding = letters.board(Office(), decl)
    _, v = listing.run_read(binding, x, "tok-dov", "view", "c1")
    assert isinstance(v["decide.decision"], Permissible)
    rows = v["reply.result"].listing.rows
    row = next(r for r in rows if r.action == "view")
    assert set(row.rel) == {"draft", "request"} == set(decl.rel("view"))
    seen = row.rel["draft"]
    assert seen.value == FULL and seen.token == x["world"][("c1", "draft")][1]
    assert seen.source and seen.time == x["held"].n  # token, source and time travel with the value
    assert row.rel["request"].value == "A letter"
    listed = set(listings.game_listings(decl).of("drafter", "drafting").listed_variables)
    for r in rows:  # every row's values lie in the listed variables (the assessment's included)
        assert set(r.rel) <= listed | {"y"}, r.action
    assert {"draft", "request"} <= listed
    assert {r.action for r in rows} >= {"view", "write", "finish"}


def test_a_read_or_execute_not_granted_or_not_afforded_is_refused_like_any_action():
    """LR-26: the refusal kinds of a read and of an execute are the role check's and the state check's."""
    decl = reading()
    x = played(DRAFTING, decl)
    binding = letters.board(Office(), decl)
    kinds = {}
    for name, (who, action, case) in {
        "read not granted": ("rae", "view", "c1"),  # the requester holds no view
        "write not granted": ("rae", "write", "c1"),
    }.items():
        _, v = listing.run_read(binding, x, f"tok-{who}", action, case)
        refusal = v["decide.decision"]
        assert isinstance(refusal, Refusal), name
        assert getattr(v["reply.result"], "listing", None) is None, (
            name
        )  # a refusal returns no listing
        kinds[name] = refusal.refusals[0][0]
    assert kinds["read not granted"] == kinds["write not granted"] == "role check"
    late = letters.board(Office(), reading(("signing", "sent")))  # a read afforded from signing on
    _, v = listing.run_read(late, x, "tok-dov", "view", "c1")
    assert (
        v["decide.decision"].refusals[0][0] == "state check"
    )  # granted at "*", not afforded at drafting
    assert getattr(v["reply.result"], "listing", None) is None
    _, v = listing.run_read(binding, x, "tok-dov", "view", "c9")  # a case the state does not hold
    assert isinstance(v["decide.decision"], Refusal)
    assert isinstance(
        listing.run_read(binding, x, "tok-dov", "view", "c1")[1]["decide.decision"], Permissible
    )


def machine(consider_at, grants):
    base = game.work_queue(grants=frozenset(game_fx.GRANTS) | grants)
    decl = replace(base, actions=(*base.actions, oracles.consider(at=consider_at)))
    floor = game_fx.Floor()
    floor.declared_writes = lambda u: (
        {} if u.action == "consider" else game_fx.Floor.declared_writes(floor, u)
    )
    return decl, Evaluator(game.board(floor, decl), **BASE)


def refusal_of(ev, x, who):
    _, v = ev.resolve(
        x, game_fx.ask(who, Act("consider", None, {"candidates": (Act("take", "c1"),)}))
    )
    d = v["decide.decision"]
    return d.refusals[0][0] if isinstance(d, Refusal) else "permissible"


def test_an_execute_not_granted_or_not_afforded_is_refused_like_any_action():
    """LR-26: considering is an action; granted to the worker alone it is the reviewer's role check that refuses."""
    decl, ev = machine((None,), frozenset({("worker", "consider", "*")}))
    x = game_fx.x0({"c1": 0})
    assert refusal_of(ev, x, "ana") == "permissible"
    assert refusal_of(ev, x, "cy") == "role check"  # not granted
    afforded_nowhere, ev2 = machine(("review",), frozenset({("worker", "consider", "*")}))
    assert refusal_of(ev2, x, "ana") == "state check"  # not afforded at no case
    # the listing says the same: an action of kind execute, live where the game affords it
    s = listings.game_listings(decl).of("worker", "queued")
    assert ("consider", "execute") in s.actions and s.considering == ("consider",)
    assert listings.game_listings(decl).of("reviewer", "review").considering == ()
    assert listings.game_listings(afforded_nowhere).of("worker", "queued").considering_live == ()

"""An exact-kind check compares a type by identity: a class whose metaclass says it equals a listed kind is not
that kind.

Where the base or the surface reads a value's kind by `type` alone and asks whether it is one of a few listed kinds
(a tuple or a list, a set, a number, a builtin whose emptiness runs nothing of the author's), the answer is by
identity. Membership in a tuple and `==` ask the type's own `__eq__` after identity, and that is the metaclass's to
define: a metaclass whose `__eq__` answers True would pass a value of an author's class for a tuple, a number or a
mapping, and the check would then run its methods or accept it. Membership in a dict or a set asks the type's
`__hash__` first, so the impostor there also hashes as the kind it poses as.

Each case below hands a site an instance of such an impostor, and an instance of an honest class of the same name,
body and bases, and requires the same outcome for both: the impostor is refused, shown or judged exactly as a value
of no listed kind is. An outcome is the value returned or the kind and text of what was raised, so a site that
fails does so on an assertion.

The impostor classes are built here: the shared catalogue of hostile values (the test guide, rule 6) is not on this
branch yet.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import pytest
from byoo_surface import forms
from byoo_surface.layer import refusals, store

from byoo.coupling.declaration import Facts, StatusSet, TierSet
from byoo.coupling.facts import facts_kinds
from byoo.coupling.validate import coupling_kinds
from byoo.kinds_of import is_empty
from byoo.process.kinds import SEQUENCE, Names
from byoo.process.ontology import Direction
from byoo.step import records_port, scopes
from byoo.tiers import waiver


def pair_of(
    body: dict[str, Any] | None = None, base: type = object, posing_as: type | None = None
) -> tuple[type, type]:
    """An honest class and its impostor, both named `Odd`, with the same body and base. The impostor's metaclass
    says it equals every kind, or only `posing_as` (and then hashes as it)."""

    class Lying(type):
        def __eq__(cls, other: object) -> bool:
            return True if posing_as is None else other is posing_as

        def __ne__(cls, other: object) -> bool:
            return not Lying.__eq__(cls, other)

        def __hash__(cls) -> int:
            return type.__hash__(cls) if posing_as is None else hash(posing_as)

    return type("Odd", (base,), dict(body or {})), Lying("Odd", (base,), dict(body or {}))


def outcome(call: Callable[..., Any], *args: Any) -> tuple[str, Any]:
    """What `call(*args)` gives: its value, or the kind and text of what it raised."""
    try:
        return ("returned", call(*args))
    except Exception as e:  # noqa: BLE001 (the raise is the outcome)
        return ("raised", (type(e).__name__, str(e)))


def same_for_both(run: Callable[[Any], Any], honest: Any, impostor: Any) -> None:
    assert outcome(run, impostor) == outcome(run, honest)


def instances(body: dict[str, Any] | None = None, **kw: Any) -> tuple[Any, Any]:
    honest, impostor = pair_of(body, **kw)
    return honest(), impostor()


def names_out(call: Callable[[Names], Any]) -> Callable[[Any], list]:
    """The reasons a fresh reader collects when `call` is asked of it."""

    def run(_: Any) -> list:
        w = Names("check", lambda *parts: parts)
        call(w)
        return w.out

    return run


# The base.


def test_is_empty_by_identity() -> None:
    h, i = instances({"__bool__": lambda self: False})
    assert is_empty(h) is False
    same_for_both(is_empty, h, i)


@pytest.mark.parametrize(
    "build",
    [
        lambda v: Facts({"T": StatusSet(v)}, TierSet(("a",)), {}),
        lambda v: Facts({}, TierSet(v), {}),
        lambda v: Facts({}, TierSet(("a",)), {}, derived=v),
        lambda v: Facts({}, TierSet(("a",)), {}, written_by={"d": v}),
    ],
    ids=["status names", "tier names", "derived", "writers"],
)
def test_facts_by_identity(build: Callable[[Any], Facts]) -> None:
    h, i = instances()
    same_for_both(lambda v: [str(r) for r in facts_kinds(build(v))], h, i)


def test_couplings_by_identity() -> None:
    h, i = instances()
    same_for_both(lambda v: [str(r) for r in coupling_kinds(v)], h, i)


def test_names_items_by_identity() -> None:
    h, i = instances({"__iter__": lambda self: iter(["RAN"])})
    for kinds in (SEQUENCE, (set, frozenset)):
        got = {
            v: names_out(lambda w, v=v, k=kinds: w.items("RR-1", "d", "what", v, k))(None)
            for v in (h, i)
        }
        assert len(got[h]) == 1
        assert got[i] == got[h]


def test_names_closed_by_identity() -> None:
    h, i = instances()
    run = names_out(lambda w: w.closed("RR-1", "d", "what", i, Direction, plain=True))
    honest = names_out(lambda w: w.closed("RR-1", "d", "what", h, Direction, plain=True))
    assert len(honest(None)) == 1
    assert run(None) == honest(None)


def test_names_pair_by_identity() -> None:
    h, i = instances({"__iter__": lambda self: iter(["a", "b"])})
    got = {
        v: names_out(lambda w, v=v: w.pair("RR-1", "d", "what", v, ("x", "y")))(None)
        for v in (h, i)
    }
    assert len(got[h]) == 1
    assert got[i] == got[h]


def test_scope_pairs_by_identity() -> None:
    h, i = instances(base=dict)
    same_for_both(scopes.scope_pairs, h, i)


def test_tag_by_identity() -> None:
    body = {"items": lambda self: [], "__iter__": lambda self: iter(["RAN"])}
    for kw in ({}, {"posing_as": set}):
        h, i = instances(body, **kw)
        same_for_both(records_port._tag, h, i)


def test_waiver_shown_by_identity() -> None:
    h, i = instances({"__len__": lambda self: 7}, posing_as=list)
    same_for_both(waiver._shown, h, i)


# The surface.


def test_forms_same_by_identity() -> None:
    h, i = instances()
    same_for_both(lambda v: forms.same(v, v), h, i)


def test_forms_same_keys_by_identity() -> None:
    body = {"__hash__": lambda self: hash("k"), "__eq__": lambda self, other: True}
    h, i = instances(body, posing_as=str)
    assert forms.same({h: 1}, {"k": 1}) is False
    same_for_both(lambda v: forms.same({v: 1}, {"k": 1}), h, i)


@pytest.mark.parametrize("problem", [store.lock_wait_problem, store.git_timeout_problem])
@pytest.mark.parametrize("base", [int, float])
def test_store_settings_by_identity(problem: Callable[[Any], Any], base: type) -> None:
    honest, impostor = pair_of(base=base)
    assert problem(honest(1)) is not None
    same_for_both(problem, honest(1), impostor(1))


def test_refusal_key_by_identity() -> None:
    h, i = instances({"__str__": lambda self: "RAN"})
    same_for_both(refusals._key, h, i)

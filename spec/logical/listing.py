"""Listing evaluation, the closed loop's block, and the reads it serves (WP14d, FA-1, I-3 to I-5).

The operators' loop is the system's: ``spec/logical`` runs it, so that a granted read returns its rows. Only
section 4's step alone null-fills ``reply.listing`` (FR-48's third case); the loop feeds it on CL-5, at the
same index and for the actor processed (I-4).

:func:`evaluate` is listing evaluation: from the held state and the world carried in and the actor's credential
it computes the actor's rows, one for each case's action that is afforded (Aff_P) and granted to the actor's
roles (Gamma), and for the measurement where the actor holds it, each with its parameters' names and the values
of its Rel_a: the seat's panel values. It reads through the instance's sensor (the one observe is bound to) and
writes nothing. :func:`run_with_listing` is one slice of the loop, the step with CL-5 fed, and :func:`run_read`
drives one read through it. A read is an action like any other: its role check, state check and refusals are
the step's, and a refusal returns no listing (I-3).

A row's Aff_S, which observe computes from a proposal's parameter values, is not read: rows are for the actor's
parameters unknown (G-11), and the step's own check of a proposal still refuses what Aff_S does not afford.
"""

from __future__ import annotations

import copy
from collections.abc import Callable, Mapping

from functional import base as ex
from functional.base import PERMIT, Act, Shock
from functional.evaluate import Evaluator

from logical import binding as bound
from logical import components
from logical.components import Row, Rows
from logical.declarations import A_Y, SIGMA

BLOCK = "listing evaluation"
"""The closed loop's block this module is (spec 5.2): its output is CL-5's source."""

__all__ = ["BLOCK", "Row", "Rows", "evaluate", "run_read", "run_with_listing"]


def _value(
    k: str,
    case: str | None,
    positions: Mapping[str, ex.Pos | None],
    held: ex.HeldState,
    seen: Mapping,
) -> object:
    if k == SIGMA:
        return dict(positions) if case is None else positions[case]
    return held.y if k == "y" else seen.get((case, k))


def _reading(observe: Callable) -> Callable:
    """The filling of observe that a listing reads through, leaving every sensor's memory as it is (I-5).

    A look at a sensor is not free: it consumes the news (W-53), a clock counts its reads, a fault keeps what it
    froze or draws from its generator. The simulator's observe is :func:`logical.binding.observe` over its
    sensors, so the listing reads through that same filling over copies of them, which share the plant they
    read and keep their memory apart: the originals are never looked at. A filling not made by it (a real
    source's) is the caller's own, and is read as given.
    """
    code, cells = getattr(observe, "__code__", None), getattr(observe, "__closure__", None)
    if code is None or cells is None or code.co_filename != bound.observe.__code__.co_filename:
        return observe
    kept = dict(zip(code.co_freevars, (c.cell_contents for c in cells), strict=True))
    if not {"decl", "sensors", "afforded"} <= kept.keys():
        return observe
    shared = {id(s.plant): s.plant for s in kept["sensors"] if getattr(s, "plant", None)}
    apart = tuple(copy.deepcopy(s, dict(shared)) for s in kept["sensors"])
    return bound.observe(kept["decl"], apart, kept["afforded"])


def evaluate(binding: components.Declared, state: Mapping[str, object], credential: str) -> Rows:
    """The listing of the actor holding ``credential``, on the state carried in: listing evaluation.

    Parameters
    ----------
    binding
        A board's binding (:func:`logical.components.board`), which keeps the class's declarations and
        the bound identify and observe slots.
    state
        The loop's state: ``held`` (sigma, y, n) and ``world``.
    credential
        The credential of the actor processed at this index (psi_n): the listing is that actor's (I-4).

    Returns
    -------
    Rows
        The actor's rows, with its identity; none, and no actor, for a credential identify does not verify.
    """
    d, held, world = binding.decl, state["held"], state["world"]
    who = binding.binds["identify"]({"credential": credential, "after": PERMIT})
    if who["verdict"].status != "permit":
        return Rows(None, held.n, ())
    roles = components.role_assignment(d)({"actor": who["actor"]})["roles"]
    observe, rows = _reading(binding.binds["observe"]), []
    for case in sorted(held.sigma):
        at = held.sigma[case]
        stage = at.stage if at else None
        for a in d.actions:
            if not (d.holds(roles, a.name, stage) and a.afforded_at(at)):
                continue
            sensed = observe(
                {"proposal": Act(a.name, case), "after": PERMIT, "held": held, "world": world}
            )
            seen = sensed["observation"] or {}
            vals = {k: _value(k, case, held.sigma, held, seen) for k in sorted(d.rel(a.name))}
            rows.append(Row(a.name, case, tuple(sorted(a.params)), vals))
    if d.metric is not None and d.holds(roles, A_Y, None):
        vals = {k: _value(k, None, held.sigma, held, {}) for k in sorted(d.rel(A_Y))}
        rows.append(Row(A_Y, None, (), vals))
    return Rows(who["actor"], held.n, tuple(rows))


def run_with_listing(
    binding: components.Declared,
    state: Mapping[str, object],
    credential: str,
    draft: Act,
    shock: Shock | None = None,
) -> tuple[dict[str, object], dict[str, object]]:
    """One step of the loop: the step on ``draft``, with CL-5 feeding ``reply.listing`` the actor's listing.

    Returns
    -------
    tuple
        The next state and every port's value, as :meth:`functional.evaluate.Evaluator.step` gives them.
    """
    shown = evaluate(binding, state, credential)
    base = {**components.BASE["base"], "reply": lambda i: components.reply({**i, "listing": shown})}
    ev = Evaluator(binding, **{**components.BASE, "base": base})
    given = {
        "request": {"credential": credential, "draft": draft},
        "disturbance input": {"disturbance": shock or Shock()},
    }
    return ev.step(state, given)


def run_read(
    binding: components.Declared,
    state: Mapping[str, object],
    credential: str,
    action: str,
    case: str | None = None,
    params: Mapping[str, object] | None = None,
    shock: Shock | None = None,
) -> tuple[dict[str, object], dict[str, object]]:
    """One read through the step with the listing fed: a granted read returns its rows (I-5).

    A read lands and writes nothing and moves no case (I-2); refused, it returns no listing (I-3).
    """
    return run_with_listing(binding, state, credential, Act(action, case, params or {}), shock)

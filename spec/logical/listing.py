"""Listing evaluation, the closed loop's block, and the reads it serves (WP14d, FA-1, I-3 to I-5).

The players' loop is the game's: ``spec/logical`` runs it, so that a granted read returns its rows. Only
section 4's resolution alone null-fills ``reply.listing`` (FR-48's third case); the loop feeds it on CL-5, at the
same index and for the actor processed (I-4).

:func:`evaluate` is listing evaluation: from the held state and the world carried in and the actor's credential
it computes the actor's rows, one for each case's action that is afforded (Aff_P) and granted to the actor's
roles (Gamma), and for the assessment where the actor holds it, each with its parameters' names and the values
of its Rel_a: the listing's values. It reads through the rig's sensor (the one observation is bound to) and
writes nothing. :func:`run_with_listing` is one slice of the loop, the resolution with CL-5 fed, and :func:`run_read`
drives one read through it. A read is an action like any other: its role check, state check and refusals are
the resolution's, and a refusal returns no listing (I-3).

Rows are for the actor's parameters unknown (G-11): a row is the resolution's check of the action proposed with no
parameter values. Aff_S, which observation computes for that move, feeds its state check, so a row's verdict
reflects it. For a write whose values come from its parameters the rule is not evaluated: the row has no
values to forecast, so it has no estimate, its ``unevaluated`` names the rule check, and its verdict covers the grant and the guards only (the
parameterised listing form, boundaries row 3, is physical); the resolution's own check of a real move still decides.
"""

from __future__ import annotations

from collections.abc import Callable, Collection, Mapping

from functional import base as ex
from functional.base import ALLOWED, Act, Shock
from functional.evaluate import Evaluator

from logical import components
from logical.components import Row, Rows
from logical.declarations import A_Y, SIGMA, GameDeclaration, Play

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


def _reading(observation: Callable) -> Callable:
    """The filling of observation that a listing reads through, leaving every sensor's memory as it is (I-5).

    A look at a sensor is not free: it consumes the news (W-53), a clock counts its reads, a fault keeps what it
    froze or draws from its generator. The binding's observation (:func:`logical.binding.observation`) offers ``apart``
    when every sensor offers a copy of its own: an equivalent filling over copies of its sensors, which share the
    world they read and keep their memory apart, so the originals are never looked at. Each row takes its own
    reading, so each starts from the sensors' state the resolution finds (a seeded generator is not advanced by the row
    before). A filling with no ``apart`` (one whose sensors offer no copy) is the caller's and is read as given.
    """
    apart = getattr(observation, "apart", None)
    return apart() if callable(apart) else observation


def _plays(d: GameDeclaration, roles: Collection[str], stage: str | None) -> tuple[Play, ...]:
    """The plays whose address a row meets, all of them in declared order: by role and stage alone (C-B5.3)."""
    return tuple(p for p in d.playbook if p.meets(roles, stage))


def _checked(
    binding: components.Declared,
    u: Act,
    who: Mapping[str, object],
    roles: object,
    sensed: Mapping[str, object],
) -> tuple[
    ex.Permissible | ex.Refusal, tuple[tuple[str, str], ...], ex.Estimated | None, tuple[str, ...]
]:
    """The resolution's own checks on the move ``u``, intake aside, up to decide: its decision, warnings, estimate.

    Each block is the binding's filling of it, run on the sensed belief and not re-implemented: role check, state
    check, then for a write with a rule the measure inputs, the oracle calls, the metric evaluation and the rule check,
    except a write whose values come from its parameters: a row has none, so the rule is not evaluated for it (the
    verdict covers the grant, the identity and the guards, and the fourth value names the rule check) and no measure or metric block is run. An execute is not run, since a
    run is the oracle's. The assessment's metrics go to the decision, as in the resolution. The move has no
    parameter values (G-11), so intake, which checks them, is not run; the resolution's intake still checks a real one.
    """
    fills, d = binding.filling.fills, binding.decl

    def run(block: str, given: Mapping[str, object], null: Mapping[str, object]) -> Mapping:
        fill = fills[block]
        return fill(given) if callable(fill) else null

    ins = {"move": u, "positions": sensed["positions"], "roles": roles}
    role = run("role check", ins, {"verdict": ALLOWED})["verdict"]
    state = run("state check", {**sensed, "move": u, "row": True}, {"verdict": ALLOWED})["verdict"]
    after = ex.ended(role, state) or ALLOWED
    a = d.action(u.action)
    estimate = rule = metrics = None
    parameterised = a is not None and a.kind == "write" and bool(a.values)
    if u.action == A_Y or (a is not None and a.kind == "write" and a.rule and not parameterised):
        q = run("measure inputs", {**ins, "after": after, **sensed}, {"questions": None})[
            "questions"
        ]
        raw = binding.binds["oracle calls"]({"questions": q})["raw"]
        out = run("metric evaluation", {"raw": raw}, {"estimate": None, "metrics": None})
        estimate, metrics = out["estimate"], out["metrics"]
        if u.action != A_Y:
            rule = run("rule check", {"move": u, "estimate": estimate}, {"verdict": ALLOWED})
            rule = rule["verdict"]
    decided = components.BASE["base"]["decide"](
        {
            "move": u,
            "intake": ALLOWED,
            "identity": who["verdict"],
            "role": role,
            "state": state,
            "rule": ALLOWED if rule is None else rule,
            "metrics": metrics,
        }
    )["decision"]
    unevaluated = ("rule check",) if parameterised and a.rule else ()
    return (
        decided,
        state.warnings,
        estimate if isinstance(estimate, ex.Estimated) else None,
        unevaluated,
    )


def evaluate(binding: components.Declared, state: Mapping[str, object], credential: str) -> Rows:
    """The listing of the actor holding ``credential``, on the state carried in: listing evaluation.

    Parameters
    ----------
    binding
        A board's binding (:func:`logical.components.board`), which keeps the game's declarations and
        the bound identify and observation slots.
    state
        The loop's state: ``held`` (sigma, y, n) and ``world``.
    credential
        The credential of the actor processed at this index (psi_n): the listing is that actor's (I-4).

    Returns
    -------
    Rows
        The actor's rows, with its identity; none, and no actor, for a credential identify does not verify.
    """
    return _evaluated(binding, state, credential)[0]


def _evaluated(
    binding: components.Declared, state: Mapping[str, object], credential: str
) -> tuple[Rows, ex.Ruling]:
    """:func:`evaluate`'s rows with identify's verdict, which a listing's line takes its refused kinds from."""
    d, held, world = binding.decl, state["held"], state["world"]
    who = binding.binds["identify"]({"credential": credential, "after": ALLOWED})
    if who["verdict"].status != "allowed":
        return Rows(None, held.n, ()), who["verdict"]
    roles = components.role_assignment(d)({"actor": who["actor"]})["roles"]
    observation, rows = binding.binds["observation"], []
    for case in sorted(held.sigma):
        at = held.sigma[case]
        stage = at.stage if at else None
        for a in d.actions:
            if not (d.holds(roles, a.name, stage) and a.afforded_at(at)):
                continue
            sensed = _reading(observation)(
                {"move": Act(a.name, case), "after": ALLOWED, "held": held, "world": world}
            )
            seen = sensed["observation"] or {}
            vals = {k: _value(k, case, held.sigma, held, seen) for k in sorted(d.rel(a.name))}
            u = Act(a.name, case)
            verdict, warnings, estimate, skipped = _checked(binding, u, who, roles, sensed)
            row = Row(
                a.name,
                case,
                tuple(sorted(a.params)),
                vals,
                verdict,
                warnings,
                estimate,
                skipped,
                _plays(d, roles, stage),
            )
            rows.append(row)
    if d.metric is not None and d.holds(roles, A_Y, None):
        vals = {k: _value(k, None, held.sigma, held, {}) for k in sorted(d.rel(A_Y))}
        u = Act(A_Y, None)
        sensed = _reading(observation)({"move": u, "after": ALLOWED, "held": held, "world": world})
        verdict, warnings, estimate, skipped = _checked(binding, u, who, roles, sensed)
        plays = _plays(d, roles, None)
        rows.append(Row(A_Y, None, (), vals, verdict, warnings, estimate, skipped, plays))
    return Rows(who["actor"], held.n, tuple(rows)), who["verdict"]


def run_with_listing(
    binding: components.Declared,
    state: Mapping[str, object],
    credential: str,
    draft: Act,
    shock: Shock | None = None,
    sink: Callable[[str], None] | None = None,
) -> tuple[dict[str, object], dict[str, object]]:
    """One resolution of the loop: the resolution on ``draft``, with CL-5 feeding ``reply.listing`` the actor's listing.

    ``sink``, if given, is handed the call's one line (:func:`functional.base.call_line`) as the last step, once the
    resolution has its values (C-B5.18, C-B3.16); the base reads nothing back and keeps no line (C-B3.17). With none
    bound no line is made.

    Returns
    -------
    tuple
        The next state and every port's value, as :meth:`functional.evaluate.Evaluator.resolve` gives them.
    """
    shown = evaluate(binding, state, credential)
    base = {**components.BASE["base"], "reply": lambda i: components.reply({**i, "listing": shown})}
    ev = Evaluator(binding, **{**components.BASE, "base": base})
    given = {
        "request": {"credential": credential, "draft": draft},
        "disturbance input": {"disturbance": shock or Shock()},
        "receipt input": {"receipts": ()},
    }
    out = ev.resolve(state, given)
    if sink is not None:
        try:
            sink(_act_line(state, draft, out[1]))
        except Exception:  # noqa: BLE001  the world may have changed: the result still goes out, with the line's outcome beside it (C-B5.18, C-B3.13)
            out[1]["call line"] = "cannot be determined"
    return out


def _act_line(state: Mapping[str, object], draft: Act, values: Mapping[str, object]) -> str:
    """The act's line: its kinds from the decision and the move's state, and the hash of the last entry made."""
    decision = values["decide.decision"]
    if isinstance(decision, ex.Refusal):
        kinds = ("refused", *(k for _, ks, _ in decision.refusals for k in ks))
    else:
        reply = values["reply.result"]
        move = getattr(reply, "move_state", None)
        kinds = (reply.decision_state, *([move] if move else []))
    entries = values.get("ledger pipeline.entries") or ()
    return ex.call_line(
        ex.instant(state["held"].n),
        "act",
        draft.case,
        kinds,
        entries[-1].env.hash if entries else None,
    )


def listed(
    binding: components.Declared,
    state: Mapping[str, object],
    credential: str,
    sink: Callable[[str], None] | None = None,
) -> Rows:
    """The listing of :func:`evaluate`, with the call's one line handed to ``sink`` as the last step (C-B3.16).

    A credential identify does not verify gives a refused line, an actor's listing an admitted one; the listing
    makes no entry, so its line has no hash. With no ``sink`` nothing is made and nothing kept (C-B3.17). The
    refused kinds are identify's own. The listing actuates nothing, so a failing sink is not guarded here: C-B5.18's "the
    result still says what happened" has no actuation to protect, and the phase 4 adapter maps its failure.
    """
    rows, verdict = _evaluated(binding, state, credential)
    if sink is not None:
        kinds = ("admitted",) if rows.actor else ("refused", *verdict.kinds)
        sink(ex.call_line(ex.instant(state["held"].n), "listing", None, kinds))
    return rows


def run_read(
    binding: components.Declared,
    state: Mapping[str, object],
    credential: str,
    action: str,
    case: str | None = None,
    params: Mapping[str, object] | None = None,
    shock: Shock | None = None,
    sink: Callable[[str], None] | None = None,
) -> tuple[dict[str, object], dict[str, object]]:
    """One read through the resolution with the listing fed: a granted read returns its rows (I-5).

    A read actuates and writes nothing and moves no case (I-2); refused, it returns no listing (I-3).
    """
    return run_with_listing(
        binding, state, credential, Act(action, case, params or {}), shock, sink
    )

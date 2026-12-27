"""Section 4.8's minimal class, reduced to declarations and slot content (WP14d-U6b).

The functional example (:mod:`functional.examples.minimal`) hand-writes a body for each concrete block. Here the
class declares the same domain and process, and nothing else: the actions with their parameters, where they
are afforded, what they write and their guards; the stages' write scopes; the position map tau; the two named
conditions; E_P's one kind. The base components compute every block from them, and :func:`board` assembles
the binding. The instance's slots (authority, adapters, systems, store) are the functional example's
:class:`~functional.examples.minimal.Desk`, which are bound slots.
"""

from __future__ import annotations

from collections.abc import Mapping

from functional import base as ex
from functional.base import Pos
from functional.examples.minimal import Desk

from logical import components
from logical.declarations import Action, ClassDecl, Condition, EventKind

K_PHI = {"has_text": frozenset({"text"}), "too_long": frozenset({"text"})}
"""The variables each condition reads (C-K2)."""
SCOPE = {"drafting": {"text"}, "review": {"note"}, "accepted": set()}
"""The write scope of each stage, which has no AICC step."""


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """tau_a: write keeps or starts a draft, or submits it; decide accepts it or sends it back."""
    if action == "write":
        submit = at and at.stage == "drafting" and p.get("submit")
        return Pos("review") if submit else Pos("drafting")
    return Pos("accepted", status="closed") if p.get("verdict") == "accept" else Pos("drafting")


def write_values(p: Mapping[str, object]) -> dict[str, object]:
    """write declares the text it is given."""
    return {"text": p["text"]} if "text" in p else {}


def decide_values(p: Mapping[str, object]) -> dict[str, object]:
    """decide declares the note, and the text to the value of ``edit``."""
    return {"note": p.get("note", ""), **({"text": p["edit"]} if "edit" in p else {})}


def has_text(x: ex.Belief) -> bool | None:
    """The case's text is not empty; cannot be determined if it was not observed."""
    r = x.observation.get((x.case, "text"))
    return None if r is None else bool(r.value)


def too_long(x: ex.Belief) -> bool | None:
    """The case's text runs over 280 characters."""
    r = x.observation.get((x.case, "text"))
    return None if r is None else len(str(r.value)) > 280


GUARDS = {"decide": (("MUST", has_text),), "write": (("SHOULD NOT", too_long),)}
"""guard(a): pairs of a strength and a condition."""


def review(guards: Mapping | None = None, coupled: bool = True) -> ClassDecl:
    """The class's declarations; guards default to :data:`GUARDS`, and to none when not ``coupled``."""
    guards = (GUARDS if coupled else {}) if guards is None else guards
    named = {phi.__name__: phi for g in guards.values() for _, phi in g}
    conditions = tuple(Condition(n, f, K_PHI.get(n, frozenset())) for n, f in named.items())

    def guarded(action: str) -> tuple[tuple[str, str], ...]:
        return tuple((s, phi.__name__) for s, phi in guards.get(action, ()))

    actions = (
        Action(
            "write",
            frozenset({"text", "submit"}),
            (None, "drafting"),
            write_values,
            guards=guarded("write"),
        ),
        Action(
            "decide",
            frozenset({"verdict", "note", "edit"}),
            ("review",),
            decide_values,
            guards=guarded("decide"),
        ),
    )
    return ClassDecl(
        "document review",
        actions,
        tau,
        SCOPE,
        conditions,
        events=(EventKind("stage entered", stage=True, fields=("stage",)),),
        off=() if coupled else ("C-K2",),
        token_reads="class",
    )


def board(desk: Desk) -> components.LoopBinding:
    """The desk's slots on the board of the declarations in ``desk.review``."""
    return components.board(
        desk.review,
        sensors=desk.observe,
        actuators=desk.land,
        custodian=components.Custodian(desk.identify, desk.persist if desk.verbose else None),
    )

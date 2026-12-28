"""The sensor-anomaly class, reduced to declarations and slot content (WP14d-U7b, R-2, R-3).

A surprising reading is handled by the process declarations alone: the conditions ``anomalous``,
``corroborated`` and ``contradicted`` over the observation's records, the guards that use them, the
affordances (accept and flag at monitoring, confirm and reject at corroborating) and the position map. No
anomaly machinery is added: ``flag`` is afforded where a reading is anomalous, ``confirm`` and ``reject``
where a second sensor corroborates or contradicts it, and E_P's ``flagged`` and the logged per-read tuples
of E_D's ``reading reported`` (the class function ``reads_logged``, flagged F-3) record it. The metric
part is null. The instance's slots (authority, the two sensors' adapters, systems, store) are the
functional example's :class:`~functional.examples.sensing.Post`, which are bound slots.
"""

from __future__ import annotations

from collections.abc import Mapping
from functools import partial
from types import SimpleNamespace

from functional import base as ex
from functional.base import Pos
from functional.examples.sensing import ACCEPTABLE_RANGE, PLAUSIBLE, Post

from logical import components
from logical.declarations import (
    Action,
    Condition,
    DeclaredReads,
    EventKind,
    GameDeclaration,
    LogRule,
    Roles,
)

K_PHI = {"anomalous": frozenset({"reading_a", "accepted"})}
K_PHI["corroborated"] = frozenset({"reading_a", "reading_b"})
K_PHI["contradicted"] = K_PHI["corroborated"]
"""The variables each condition reads (C-K2)."""
MOVES = {"accept": "monitoring", "flag": "corroborating", "confirm": "monitoring"}
MOVES["reject"] = "monitoring"
AT = {"accept": ("monitoring",), "flag": ("monitoring",), "confirm": ("corroborating",)}
AT["reject"] = ("corroborating",)
"""Aff_P: the stage each action is afforded at, and tau's target in :data:`MOVES`."""
WR = {"accept": frozenset({"accepted"}), "confirm": frozenset({"accepted"})}
"""Wr(a): ``accepted``, whose value delta sets to reading_a; ``flag`` and ``reject`` write nothing."""
SCOPE = {"monitoring": {"accepted"}, "corroborating": {"accepted"}}
"""The write scope of each stage, which has no AICC step."""


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """tau_a: each action leads to one stage."""
    return Pos(MOVES[action])


def anomalous(x: ex.Belief) -> bool | None:
    """reading_a differs from accepted by more than the plausible change."""
    v = [(r := x.observation.get((x.case, k))) and r.value for k in ("reading_a", "accepted")]
    return None if None in v else abs(v[0] - v[1]) > PLAUSIBLE


def corroborated(x: ex.Belief) -> bool | None:
    """reading_b lies within the acceptable range of reading_a."""
    v = [(r := x.observation.get((x.case, k))) and r.value for k in ("reading_a", "reading_b")]
    return None if None in v else abs(v[0] - v[1]) <= ACCEPTABLE_RANGE


def contradicted(x: ex.Belief) -> bool | None:
    """reading_b lies outside the acceptable range of reading_a."""
    v = [(r := x.observation.get((x.case, k))) and r.value for k in ("reading_a", "reading_b")]
    return None if None in v else abs(v[0] - v[1]) > ACCEPTABLE_RANGE


GUARDS = {
    "accept": (("MUST NOT", anomalous),),
    "flag": (("MUST", anomalous),),
    "confirm": (("MUST", corroborated),),
    "reject": (("MUST", contradicted),),
}
"""guard(a): a surprising reading refuses acceptance and affords corroboration."""
MU = {"watch": {"watch officer"}}
GRANTS = frozenset(("watch officer", a, "*") for a in MOVES)
"""mu and Gamma (C-K1): the watch officer is granted every action at every stage."""


def reads_logged(e: ex.Event, positions: Mapping, obs: Mapping) -> dict[str, object]:
    """Log reads the observation (C-K6): each reported read with its value, source and time."""
    return {
        k: (obs[e.case, k].value, obs[e.case, k].source, obs[e.case, k].time) for k in e.payload
    }


def watch() -> GameDeclaration:
    """The class's declarations: the process, the role and the logging policy; the metric null."""
    conditions = (
        Condition("anomalous", anomalous, K_PHI["anomalous"]),
        Condition("corroborated", corroborated, K_PHI["corroborated"]),
        Condition("contradicted", contradicted, K_PHI["contradicted"]),
    )
    actions = tuple(
        Action(
            name,
            at=at,
            wr=WR.get(name, frozenset()),
            guards=tuple((s, phi.__name__) for s, phi in GUARDS[name]),
        )
        for name, at in AT.items()
    )
    return GameDeclaration(
        "sensing",
        actions,
        tau,
        SCOPE,
        conditions,
        roles=Roles(MU, GRANTS),
        ledger=(
            LogRule("decision", "watch log", fields=("proposal",)),
            LogRule("flagged", "watch log", fields=(), sigma=True),
            LogRule("reading reported", "watch log", fields=(), derive=reads_logged),
        ),
        events=(EventKind("flagged", action="flag", fields=("decision",)),),
        sigma_reads="case",
        role_reads=False,
    )


def board(post: Post, decl: GameDeclaration | None = None) -> components.LoopBinding:
    """The post's slots on the board of the declarations in :func:`watch` (or of ``decl``, a variation).

    The adapters' reads are the declarations' (:meth:`~logical.declarations.GameDeclaration.records`), so an action the
    class adds, a read or an execute, is read for as it declares.
    """
    decl = decl or watch()
    own = SimpleNamespace(watch=DeclaredReads(decl), seen=post.seen)
    return components.board(
        decl,
        sensors=partial(Post.observation, own),
        actuators=post.actuate,
        # no persisting hookup is bound by default, as in the functional instance's binding
        custodian=components.Custodian(post.identify, None, post.logging_pipeline),
    )

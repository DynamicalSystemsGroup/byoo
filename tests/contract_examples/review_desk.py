"""The review desk: manuscripts move through staged review, and each collects several referee reports.

A synthetic game played against the specification's contracts as they stand. It fills the world model and the
rules, and the roles, metric, ledger and playbook slots; it declares no coupling, since the specification
holds none. The stages are ``review``, ``revision`` and ``decided``; a case starts at ``review``. The world
holds two variables per manuscript: ``manuscript`` and ``reports``, the referees' verdicts as a tuple whose
entry is ``None`` while that referee's report is outstanding.

The guards read the referees' reports together. ``reports_settled`` cannot be determined while a report is
outstanding or unread. The referee's grant to ``report`` is for the stage ``review`` alone, and the action is
afforded at ``revision`` too, so the same referee is refused there by the roles, not by the rules.

The desk declares a playbook: one play for the referee and one for the editor, each at the stage ``review``.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field

from functional import base as ex
from functional.base import Act, HeldState, Pos, Who
from functional.evaluate import Evaluator
from logical import binding as bd
from logical import components
from logical.components import BASE
from logical.declarations import (
    A_Y,
    Action,
    Condition,
    EventKind,
    GameDeclaration,
    LogRule,
    Metric,
    Metrics,
    Play,
    Roles,
    Undetermined,
    as_real,
    declares,
)
from support.world import Actuator, EmulatedWorld, Sensor

SCOPE = {"review": {"manuscript", "reports"}, "revision": {"reports"}, "decided": set()}
"""The write scope of each stage."""
MU = {"authors": {"author"}, "referees": {"referee"}, "editors": {"editor"}}
GRANTS = frozenset(
    {("author", "submit", None), ("referee", "report", "review")}
    | {("editor", a, "review") for a in ("advise", "request_revision", "decide")}
    | {("editor", A_Y, "*")}
)
"""Gamma: the referee may report at ``review`` only; the editor may not decide at ``revision``."""
TOKENS = {
    "tok-ann": Who("ann", ("authors",)),
    "tok-rae": Who("rae", ("referees",)),
    "tok-ed": Who("ed", ("editors",)),
}
PLAYBOOK = (
    Play("Read the manuscript and give one verdict.", "referee", "review"),
    Play("Decide once every report is in and they agree.", "editor", "review"),
)
"""The desk's plays, each addressed by role and stage."""


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """tau_a: ``request_revision`` sends the case to revision, ``decide`` closes it, the rest stay at review."""
    if action == "request_revision":
        return Pos("revision")
    return Pos("decided", status="closed") if action == "decide" else Pos("review")


def reports_settled(x: ex.Belief) -> bool | Undetermined:
    """Every referee's report is in and they agree; cannot be determined, with the reason, while one is outstanding or unread."""
    r = x.observation.get((x.case, "reports"))
    if r is None or r.value is None:
        return Undetermined("the reports have not been read")
    if None in r.value:
        return Undetermined("a report is outstanding")
    return len(set(r.value)) == 1


def outstanding(cases: Mapping[str, Mapping[str, object]]) -> float | None:
    """The measure: the reports still outstanding over every case; none if a case's reports are unread."""
    if any(c.get("reports") is None for c in cases.values()):
        return None
    return float(sum(v is None for c in cases.values() for v in c["reports"]))  # type: ignore[union-attr]


def desk() -> GameDeclaration:
    """The game's declarations."""
    at_review = ("review",)
    actions = (
        Action("submit", frozenset({"manuscript"}), (None,), declares("manuscript")),
        Action("report", frozenset({"reports"}), ("review", "revision"), declares("reports")),
        Action("advise", frozenset(), at_review, guards=(("SHOULD", "reports_settled"),)),
        Action("request_revision", frozenset(), at_review),
        Action("decide", frozenset(), at_review, guards=(("MUST", "reports_settled"),)),
    )
    return GameDeclaration(
        "review desk",
        actions,
        tau,
        SCOPE,
        (Condition("reports_settled", reports_settled, frozenset({"reports"})),),
        roles=Roles(MU, GRANTS),
        # exact: computed from the state itself, so the range is zero
        metric=Metrics((Metric("reports outstanding", ("reports",), as_real, eps=0.0),)),
        ledger=(
            LogRule("decision", "desk log", fields=("move",)),
            LogRule("stage entered", "desk log", fields=("stage",), sigma=True),
        ),
        events=(EventKind("stage entered", stage=True, fields=("stage",)),),
        playbook=PLAYBOOK,
    )


def identify(i: Mapping[str, object]) -> dict:
    """The authority: a credential in :data:`TOKENS` is verified."""
    if stop := ex.ended(i["after"]):
        return {"actor": None, "verdict": stop}
    who = TOKENS.get(i["credential"])  # type: ignore[arg-type]
    return {
        "actor": who,
        "verdict": ex.ALLOWED if who else ex.refused([("credential not verified", "x")]),
    }


@dataclass
class Log:
    """The ledger store in memory: each ledger entry, by store name."""

    stores: dict[str, list[ex.Entry]] = field(default_factory=dict)
    heads: dict[str | None, str] = field(default_factory=dict)

    def pipeline(self, i: Mapping[str, object]) -> dict:
        """The emulated pipeline links each case's entries: it supplies the predecessor's hash (C-B3.8)."""
        out = []
        for e, payload, stores in i["payloads"]:
            out.append(z := ex.entry(e, payload, predecessor=self.heads.get(e.case)))
            self.heads[e.case] = z.env.hash
            for name in stores:
                self.stores.setdefault(name, []).append(z)
        return {"entries": tuple(out)}


class Desk:
    """The game bound to an emulated world, and the resolutions taken on it one at a time."""

    def __init__(
        self,
        state: Mapping,
        stage: str | None = "review",
        case: str = "m1",
        handler: Callable | None = None,
        decl: GameDeclaration | None = None,
    ) -> None:
        self.decl, self.world, self.log = decl or desk(), EmulatedWorld(state), Log()
        self.binding = bd.bind(
            self.decl,
            [Sensor("world", self.world, procedure="emulated read")],
            Actuator(self.decl, self.world),
            components.Custodian(identify, self.log.pipeline),
            oracle_calls=components.oracle_calls((outstanding,)),
            handler=handler,
        )
        self.ev = Evaluator(self.binding, **BASE)
        pos = None if stage is None else Pos(stage)
        self.x: dict[str, object] = {"world": self.world.snapshot(), "held": HeldState({case: pos})}

    def resolve(self, who: str, action: str, case: str | None = "m1", **params: object) -> dict:
        """One resolution by ``who``: the state moves on, and every block output's value is returned."""
        shock = self.world.disturbance()
        given = {
            "request": {"credential": f"tok-{who}", "draft": Act(action, case, params)},
            "disturbance input": {"disturbance": shock},
            "receipt input": {"receipts": ()},
        }
        self.x, v = self.ev.resolve(self.x, given)
        return v


def refusals(v: Mapping[str, object]) -> tuple:
    """The decision's refusals as (check, kinds, names); empty on a permissible decision."""
    d = v["decide.decision"]
    return d.refusals if isinstance(d, ex.Refusal) else ()


def warnings(v: Mapping[str, object]) -> tuple:
    """The state check's warnings, kind and guard name, on a permissible decision."""
    return v["state check.verdict"].warnings


def reasons(v: Mapping[str, object]) -> dict:
    """The reason each undetermined guard gave, by guard name, on the decision."""
    return dict(v["decide.decision"].reasons)

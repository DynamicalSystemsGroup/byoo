"""The extended fishery's declaration (WP36-E1a; D-2): world model, metrics, roles and rules.

Phase 3 proof, not the base (R-18 as 02:21 reads it).

It extends WP33's fishery (``tests/contract_examples/fishery.py``, imported and not edited) to three cases and six
actors, in ``spec/``'s declaration forms. What those forms cannot hold is held beside them, each naming its gap:

- the roles the part declares (``ROLES``): ``Roles`` has no list of roles (S4 F3);
- the metric vector's version (``VECTOR_VERSION``): ``Metrics`` has no version (S3's note; C-P3.1);
- several rules per action and their binding (``RULES``, ``UNIVERSAL``, ``ENTRIES``): ``Action.rule`` holds one rule,
  and the fourth form is not built (C-P3.5, C-K4.3). Each write's ``Action.rule`` is the universal inform-only rule, so
  ``spec/`` computes the estimate it serves; the application E1b builds judges every bound rule on it;
- the estimate of a move whose writes come from its move update (:func:`after`): ``spec/``'s as-if belief takes only
  the parameter-declared values, so it gives such a move no change (gap E1a-G1, C-K3.6).

`spec/` also assembles a condition over an undeclared kind, a role or nothing, a metric over an undeclared kind, two
metrics of one name and a weighting of the wrong length (gap E1a-G2): the declaration meets those clauses unchecked.

Nothing here runs a node: E1b applies the declaration through it.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from contract_examples import fishery as f
from functional import base as ex
from functional.base import Pos, Who
from logical import components, oracles
from logical.declarations import (
    A_Y,
    Action,
    Condition,
    GameDeclaration,
    Metric,
    Metrics,
    Roles,
    Rule,
    Updates,
    as_real,
)

CASES = ("bay", "cove", "shoal")
FACTS = ("stock", "catch", "quota")
START = {
    "bay": f.START,
    "cove": {"stock": 70.0, "catch": 0.0, "quota": 20.0},
    "shoal": {"stock": 25.0, "catch": 0.0, "quota": 5.0},
}
"""Each case at the start of the season: the bay as WP33's fishery has it, so its fixed sequence still holds."""
RECORDS = {(c, k): v for c, row in START.items() for k, v in row.items()}
TOKENS = dict.fromkeys(RECORDS, 1)
"""Each record's token at the start: the emulated world moves it on every change."""
GAUGES = {
    "sonar": ({"stock_sonar": "stock"}, "echo sounding"),
    "trawl": ({"stock_trawl": "stock"}, "net haul"),
    "tally": ({"catch": "catch", "quota": "quota"}, "landing ledger"),
    "census": ({"stock": "stock"}, "stock census"),
}
"""Each gauge's declared variables, to the fact each reads, and its procedure: the fishery's three, and a census of
the stock itself, which the depletion metric reads where no guard asks the other two."""
ALIAS = f.ALIAS
KINDS = frozenset(FACTS) | {v for reads, _ in GAUGES.values() for v in reads}
FLOOR = 20.0
"""The stock below which the depletion metric counts."""
VECTOR_VERSION = "1"


def restocked(state: Mapping, params: Mapping, time: int) -> dict:
    """A restock's move update: the stock grows by the fish released."""
    return {"stock": state["stock"] + params["amount"]}


def room_to_grow(x: ex.Belief) -> bool | None:
    """The stock after the move stays within the bay's capacity, read on the posterior."""
    return x.after("stock") <= f.CAPACITY


def depletion(cases: Mapping[str, Mapping[str, object]]) -> float | None:
    """The measure: how far the stock lies below ``FLOOR``, the worst over the cases; none if unobserved."""
    stocks = [c.get("stock") for c in cases.values()]
    return None if None in stocks else max([0.0, *(FLOOR - s for s in stocks)])


MEASURES = (f.overcatch, depletion)
UPDATES = Updates(
    {"harvest": f.harvested, "restock": restocked},
    f.grown,
    f.gauged,
    {"harvest": frozenset({"catch", "stock"}), "restock": frozenset({"stock"})},
    {"harvest": frozenset({"catch", "stock"}), "restock": frozenset({"stock"})},
)
SHOWN = Rule("inform only")


@dataclass(frozen=True)
class FourthForm:
    """C-P3.5's fourth form, as WP35-M6 stood it up: held when the weighted change is at most -coefficient * scale."""

    name: str
    nu: tuple[float, ...]
    coefficient: float
    scale: float
    settle_first: bool = True
    judge_in_order: bool = True

    def __post_init__(self) -> None:
        if not (self.coefficient > 0 and self.scale > 0):
            raise ValueError(f"the rule {self.name!r} needs a positive coefficient and scale")


RULES = {
    "overcatch_guard": Rule("directional", (1.0, 0.0)),
    "stock_guard": Rule("directional", (0.0, 1.0)),
    "shown": SHOWN,
    "recovery": FourthForm("recovery", (0.0, 1.0), 0.5, 2.0),
}
UNIVERSAL = ("shown",)
ENTRIES = {"harvest": ("overcatch_guard", "stock_guard"), "restock": ("recovery",)}
"""C-K4's binding: the universal rules, and each action's contextual ones."""

ROLES = ("warden", "skipper", "assessor")
MU = {
    "fisheries-office": frozenset({"warden"}),
    "licence-holder": frozenset({"skipper"}),
    "science-panel": frozenset({"assessor"}),
}
GRANTS = frozenset(
    {
        ("warden", "open_season", None),
        ("warden", "harvest", "open"),
        ("skipper", "harvest", "open"),
        ("*", "restock", "open"),
        ("warden", "close_season", "open"),
        ("assessor", "survey", "*"),
        ("warden", "survey", "closed"),
        ("warden", A_Y, None),
        ("assessor", A_Y, None),
    }
)
"""C-K1's grants (role, action, stage): ``"*"`` for every declared role or every stage, None for no case yet."""
ACTORS = {
    "warden": ("fisheries-office",),
    "skipper-1": ("licence-holder",),
    "skipper-2": ("licence-holder",),
    "scientist": ("science-panel",),
    "harbour-master": ("fisheries-office", "science-panel"),
    "visitor": ("public",),
}
"""What E1b's stand-in authority gives for each verified actor: its claims, never held by the roles part."""


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """The season opens and closes; harvest and restock leave the case open."""
    return Pos("closed") if action == "close_season" else Pos("open")


def _positive(name: str):
    return lambda p: isinstance(v := p.get(name), int | float) and not isinstance(v, bool) and v > 0


def extended() -> GameDeclaration:
    """The extended fishery's declaration."""
    write = {"rule": SHOWN}
    gauges = f.K_PHI["stock_sighted"]
    return GameDeclaration(
        "extended fishery",
        (
            Action("open_season", at=(None,), **write),
            Action(
                "harvest",
                frozenset({"haul"}),
                ("open",),
                wr=frozenset({"catch", "stock"}),
                valid=_positive("haul"),
                guards=(("MUST", "under_quota"), ("MUST", "stock_sighted")),
                update="harvest",
                **write,
            ),
            Action(
                "restock",
                frozenset({"amount"}),
                ("open",),
                wr=frozenset({"stock"}),
                valid=_positive("amount"),
                guards=(("MUST", "stock_sighted"), ("MUST", "room_to_grow")),
                update="restock",
                **write,
            ),
            Action("close_season", at=("open",), **write),
            Action("survey", at=("open", "closed"), kind="read"),
        ),
        tau,
        {"open": frozenset({"catch", "stock"}), "closed": frozenset()},
        (
            Condition("under_quota", f.under_quota, f.K_PHI["under_quota"], posterior=True),
            Condition("stock_sighted", f.stock_sighted, gauges),
            Condition("room_to_grow", room_to_grow, gauges, posterior=True),
        ),
        roles=Roles(MU, GRANTS),
        metric=Metrics(
            (
                Metric("overcatch", ("catch", "quota"), as_real, 0.0),
                Metric("depletion", ("stock",), as_real, 5.0),
            )
        ),
        sigma_reads="case",
        updates=UPDATES,
        shape=dict.fromkeys(FACTS, float),
    )


def actor(subject: str) -> Who:
    """The verified actor E1b's authority gives for ``subject``."""
    return Who(subject, ACTORS[subject])


def roles_of(who: Who) -> set[str]:
    """The roles an actor holds: the union of the mapping over its claims (``spec/``'s role assignment)."""
    return set(components.role_assignment(extended())({"actor": who})["roles"])


def check_rules(decl, rules=None, universal=None, entries=None) -> None:
    """C-P3.5 and C-K4.3 at assembly: each rule over the declared metrics, each binding to declared names."""
    rules = RULES if rules is None else rules
    universal = UNIVERSAL if universal is None else universal
    entries = ENTRIES if entries is None else entries
    k = len(decl.metric.metrics)
    for name, r in rules.items():
        if r.nu and len(r.nu) != k:
            raise ValueError(f"the rule {name!r} names an absent metric")
    for action, names in entries.items():
        if (a := decl.action(action)) is None:
            raise ValueError(f"an entry names the undeclared action {action!r}")
        if a.kind != "write":
            raise ValueError(f"the action {action!r} is a read, and no rule binds it")
        for n in names:
            if n in universal:
                raise ValueError(f"the rule {n!r} is universal and named in an entry")
    for n in [*universal, *(n for names in entries.values() for n in names)]:
        if n not in rules:
            raise ValueError(f"the binding names the undeclared rule {n!r}")


def rules_for(decl: GameDeclaration, action: str) -> tuple[str, ...]:
    """The rules bound to an action: its entry's, then every universal one; none for a read (a query)."""
    a = decl.action(action)
    return () if a is None or a.kind != "write" else (*ENTRIES.get(action, ()), *UNIVERSAL)


def holds(rule: Rule | FourthForm, delta: tuple) -> bool:
    """Whether a rule holds on the estimate's change: ``spec/``'s three forms, or the fourth."""
    if isinstance(rule, FourthForm):
        return (
            sum(n * x for n, x in zip(rule.nu, delta, strict=True))
            <= -rule.coefficient * rule.scale
        )
    return oracles.rule_holds(rule, delta)


def after(decl: GameDeclaration, cases: Mapping, action: str, case: str, params: Mapping) -> dict:
    """The cases as if the move were actuated: its declared writes, its move update's included (C-P1.9, C-K3.6)."""
    return {**cases, case: {**cases[case], **decl.writes(action, params, cases[case])}}


def metrics(decl: GameDeclaration, now: Mapping, as_if: Mapping | None = None):
    """``spec/``'s metric evaluation on the cases: the assessment, or with ``as_if`` the estimate."""
    held = dict.fromkeys(now)

    def values(cases):
        return {(c, k): v for c, row in cases.items() for k, v in row.items()}

    q = ex.Questions(
        oracles.inputs(decl, held, values(now)),
        None if as_if is None else oracles.inputs(decl, held, values(as_if)),
        {},
    )
    raw = components.oracle_calls(MEASURES)({"questions": q})["raw"]
    out = components.metric_evaluation(decl)({"raw": raw})
    return out["metrics"] if as_if is None else out["estimate"]

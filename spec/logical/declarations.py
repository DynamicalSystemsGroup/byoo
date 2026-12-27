"""What a class declares, in the forms the board fixes (WP14d, D-1, G1).

A class supplies one frozen :class:`ClassDecl` and wires nothing: :mod:`logical.components` computes the
blocks of the board from it alone. Each declaration is a table, a binding of names, a list of kinds, a choice
among the spec's forms, or the content of a policy slot: a named condition, a position map, a conditioning
map. A part left ``None`` is null, and its blocks take their null fillings (spec 2.1, 4.8).

Positions are keyed as Aff_P is: a stage name, a ``(stage, status)`` pair, or ``None`` for no case yet.
"""

from __future__ import annotations

from collections.abc import Callable, Collection, Mapping
from dataclasses import dataclass, field

from functional import base as ex
from functional.base import Pos

A_Y = "a_y"
"""The measurement, which the base supplies with the metric part."""
FORMS = ("elementwise", "directional", "inform only")
"""The rule's three forms (spec 2.3)."""


def nonneg(raw: object) -> float | None:
    """The usual cond_i: a non-negative number, returned as given (its type kept); anything else is malformed (None)."""
    ok = isinstance(raw, int | float) and not isinstance(raw, bool) and raw >= 0
    return raw if ok else None  # type: ignore[return-value]


@dataclass(frozen=True)
class Condition:
    """A named condition phi, a policy slot's content: its map over the belief, K_phi and y.

    ``fn`` returns True, False or None for cannot be determined. ``reads`` is K_phi, the variables it
    reads (C-K2); ``y`` says it reads the values in y (C-K4's condition read), so that its permit reads
    the measurement index.
    """

    name: str
    fn: Callable[[ex.Belief], bool | None]
    reads: frozenset[str] = frozenset()
    y: bool = False


@dataclass(frozen=True)
class Rule:
    """rule(a): one of :data:`FORMS`, with the weights nu for the directional form."""

    form: str
    nu: tuple[float, ...] = ()


@dataclass(frozen=True)
class Action:
    """An action a: its parameters P_a, where it is afforded, what it writes, its guards and its rule.

    ``at`` is Aff_P for this action: the position keys at which it is afforded. ``values`` gives the
    declared write values from the parameters (they form the as-if belief, and Wr when ``wr`` is not
    given); ``wr`` is Wr(a) when the variables are fixed and a system supplies the values. ``valid``
    checks the parameters' values (X_k; a false result is a malformed draft). ``guards`` are pairs of a
    strength (MUST, MUST NOT, SHOULD, SHOULD NOT) and a condition's name.
    """

    name: str
    params: frozenset[str] = frozenset()
    at: Collection[object] = ()
    values: Callable[[Mapping[str, object]], Mapping[str, object]] | None = None
    wr: frozenset[str] | None = None
    valid: Callable[[Mapping[str, object]], bool] | None = None
    guards: tuple[tuple[str, str], ...] = ()
    rule: Rule | None = None

    def declared(self, p: Mapping[str, object]) -> dict[str, object]:
        """The declared write values for the parameters ``p``."""
        return dict(self.values(p)) if self.values else {}

    def written(self, p: Mapping[str, object]) -> frozenset[str]:
        """Wr(a, p), the variables the action writes."""
        return self.wr if self.wr is not None else frozenset(self.declared(p))

    def afforded_at(self, at: Pos | None) -> bool:
        """Aff_P: whether the position affords the action, by (stage, status) or by stage."""
        return (
            at is None
            and None in self.at
            or at is not None
            and ((at.stage, at.status) in self.at or at.stage in self.at)
        )


@dataclass(frozen=True)
class Roles:
    """The role part: mu, the claims to roles, and the grants Gamma (C-K1).

    ``mu`` None is the empty role policy: every verified actor holds the one role ``none``. A grant is
    ``(role, name, stage)``, the stage None for no case yet (the measurement's) and ``"*"`` for every stage.
    """

    mu: Mapping[str, Collection[str]] | None
    grants: frozenset[tuple[str, str, str | None]]


@dataclass(frozen=True)
class Loss:
    """A loss: its input names beta_i (variables of the cases, or ``"σ"`` for positions), cond_i, epsilon_i."""

    name: str
    beta: tuple[str, ...]
    cond: Callable[[object], float | None] = nonneg
    eps: float = 0.0


@dataclass(frozen=True)
class Metric:
    """The metric part: its losses. A rule is each action's; the measurement a_y exists with the part."""

    losses: tuple[Loss, ...]

    @property
    def reads_sigma(self) -> bool:
        """Whether C-K4's binding is present: some loss reads the positions."""
        return any("σ" in loss.beta for loss in self.losses)

    @property
    def variables(self) -> tuple[str, ...]:
        """The variables the losses bind (C-K3), sorted."""
        return tuple(sorted({k for loss in self.losses for k in loss.beta if k != "σ"}))


@dataclass(frozen=True)
class EventKind:
    """An event kind of E_P or E_D, with what raises it and its payload.

    Exactly one trigger: ``stage`` (a landing changes the case's stage), ``action`` (that action
    landed) or ``variable`` (a landed write of that variable). ``fields`` select the payload from the
    context: ``decision``, ``estimate``, ``answer``, ``position``, ``stage`` and the action's parameters.
    ``derive`` is an optional class function from the context to more payload (flagged: F-3).
    ``sensed_for`` names the actions whose proposals make the sensor read the log rules' observed variables
    whether or not a write lands (a variable trigger's conservative read); the default is none, and the
    read then follows the proposal's Wr.
    """

    kind: str
    stage: bool = False
    action: str | None = None
    variable: str | None = None
    fields: tuple[str, ...] = ()
    derive: Callable[[Mapping[str, object]], Mapping[str, object]] | None = None
    sensed_for: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if [bool(self.stage), self.action is not None, self.variable is not None].count(True) != 1:
            raise ValueError(f"event kind {self.kind!r}: declare exactly one trigger")


@dataclass(frozen=True)
class LogRule:
    """The log map for one named kind: its store and its payload.

    ``fields`` select the event's payload (None: all of it; ``proposal`` is also available for an event
    that carries a decision). ``sigma`` adds the case's position before the step as ``from`` (C-K5);
    ``observed`` adds the named variables' observed values (C-K6); ``derive`` is an optional class function
    from the event, the positions and the observation to more payload (flagged: F-3).
    """

    kind: str
    store: str
    fields: tuple[str, ...] | None = None
    sigma: bool = False
    observed: tuple[str, ...] = ()
    derive: Callable[[ex.Event, Mapping, Mapping], Mapping[str, object]] | None = None


@dataclass(frozen=True)
class ClassDecl:
    """A class's declarations: the process and domain, and the optional parts.

    Attributes
    ----------
    name
        The class's name.
    actions
        The actions A with P_a, Aff_P, write declarations, guards and rules.
    tau
        The position maps tau_a, one function ``(action, position, parameters) -> Position``.
    scope
        Sc by stage: the variables a stage lets be written (C-K2).
    conditions
        The named conditions the guards use, each with K_phi.
    roles, metric, logging
        The optional parts; None is null. ``logging`` is the tuple of log rules.
    events
        E_P and E_D, in the order they are raised.
    off
        The couplings null beyond those that touch a null part (``"C-K2"`` is the positions-only class).
    sigma_reads
        ``"all"`` if the checks read every position, ``"case"`` if only the proposal's case.
    token_reads
        ``"action"`` if the state check relies on the records of its action's conditions (K_phi of the
        action's guards), ``"class"`` if on those of every action's: a class whose guard-less actions
        still go stale on a record another action's guard reads (the minimal class).
    not_evaluated
        The reason a rule check gives when the state check refused, so that no estimate was computed.
        The default is the base's wording; a class whose example words it otherwise declares it here.
    measurement_case
        The kind of refusal intake gives the measurement ``a_y`` when it is proposed with a case or
        parameters. The default is the base's ``"malformed draft"``; the work queue's example gives a case
        ``"case not held"``, which is declared here (parameters stay malformed).
    role_reads
        Whether a role check's permit records the position it read (the default, as a grant may name a
        stage). A class whose grants all name every stage (``"*"``) reads none, and declares False.
    """

    name: str
    actions: tuple[Action, ...]
    tau: Callable[[str, Pos | None, Mapping[str, object]], Pos]
    scope: Mapping[str, Collection[str]] = field(default_factory=dict)
    conditions: tuple[Condition, ...] = ()
    roles: Roles | None = None
    metric: Metric | None = None
    logging: tuple[LogRule, ...] | None = None
    events: tuple[EventKind, ...] = ()
    off: tuple[str, ...] = ()
    sigma_reads: str = "all"
    token_reads: str = "action"
    not_evaluated: str = "an earlier check refused"
    measurement_case: str = "malformed draft"
    role_reads: bool = True

    @property
    def coupled(self) -> bool:
        """Whether C-K2 is present: conditions read variables, writes are declared and scoped."""
        return "C-K2" not in self.off

    def action(self, name: str) -> Action | None:
        """The declared action of that name, or None."""
        return next((a for a in self.actions if a.name == name), None)

    def condition(self, name: str) -> Condition:
        """The named condition."""
        return next(c for c in self.conditions if c.name == name)

    def phi_reads(self, action: Action) -> list[str]:
        """K_phi over the action's guards, sorted: nothing with C-K2 null."""
        names = {k for _, n in action.guards for k in self.condition(n).reads}
        return sorted(names) if self.coupled else []

    def phi_reads_all(self) -> list[str]:
        """K_phi over every action's guards, sorted: nothing with C-K2 null."""
        return sorted({k for a in self.actions for k in self.phi_reads(a)})

    def _observed(self, action: Action | None, params: Mapping[str, object] | None) -> set[str]:
        """The variables the log rules observe (C-K6) for events this action can raise.

        A rule's event kind is raised by: an action trigger (that action), a variable trigger (a landed
        write of the variable: with ``params`` its Wr, or the fixed ``wr``, or none for an action that
        declares no write values; unknown, so read, when its values need the parameters),
        a stage trigger (any landing) or no declared kind (an E_B kind, raised by any action).
        """
        kinds = {k.kind: k for k in self.events}
        out: set[str] = set()
        for r in self.logging or ():
            if (k := kinds.get(r.kind)) is None:
                out |= set(r.observed)
            elif action is None:
                continue  # the measurement raises no E_P event
            elif k.stage:
                out |= set(r.observed)
            elif k.action is not None:
                if action.name == k.action:
                    out |= set(r.observed)
            elif action.name in k.sensed_for:
                out |= set(r.observed)
            elif action.wr is not None or params is not None or action.values is None:
                if k.variable in action.written(params or {}):
                    out |= set(r.observed)
            else:
                out |= set(r.observed)
        return out

    def reads(
        self, action: str | None = None, params: Mapping[str, object] | None = None
    ) -> set[str]:
        """The variables a sensor reads: K_phi (all actions' for None), the losses' for a rule's action, and
        the variables the log rules observe for the events the action can raise (C-K6).

        ``params`` make Wr exact for a variable-triggered event; without them it is read when not fixed.
        """
        one = self.action(action) if action else None
        acts = [one] if one else list(self.actions)
        out = {k for a in acts for k in self.phi_reads(a)}
        if self.metric and (action == A_Y or (one and one.rule)):
            out |= set(self.metric.variables)
        if action is None:
            out |= {k for r in self.logging or () for k in r.observed}
        else:
            out |= self._observed(one, params)
        return out

    def records(
        self,
        action: str,
        case: str | None,
        params: Mapping[str, object],
        cases: Collection[str],
    ) -> list[tuple[str, str]]:
        """The records ``(case, variable)`` a sensor reads for a proposal, sorted.

        The variables of K_phi and of the log rules' observation (C-K6) are read on the proposal's case;
        the losses' variables, for the measurement and a rule's action, on every held case in ``cases``.
        """
        one = self.action(action)
        loss = (
            set(self.metric.variables)
            if self.metric and (action == A_Y or (one and one.rule))
            else set()
        )
        near = set(self.phi_reads(one)) if one else set()
        near |= self._observed(one, params) - loss
        return sorted({(case, k) for k in near} | {(c, k) for c in cases for k in loss})

    def writes(self, action: str, params: Mapping[str, object]) -> dict[str, object]:
        """The declared write values (for a system's effect); none with C-K2 null or for no action."""
        a = self.action(action)
        return a.declared(params) if a and self.coupled else {}

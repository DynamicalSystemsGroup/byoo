"""What a game declares, in the forms the board fixes (D-1, G1).

A game supplies one frozen :class:`GameDeclaration` and wires nothing: :mod:`logical.components` computes the
blocks of the board from it alone. Each declaration is a table, a binding of names, a list of kinds, a choice
among the spec's forms, or the content of a function slot: a named condition, a position map, a conditioning
map. A part left ``None`` is null, and its blocks take their null fillings (spec 2.1, 4.8).

Positions are keyed as Aff_P is: a stage name, a ``(stage, status)`` pair, or ``None`` for no case yet.
"""

from __future__ import annotations

from collections.abc import Callable, Collection, Mapping
from dataclasses import dataclass, field

from functional import base as ex
from functional.base import Pos

A_Y = "a_y"
"""The assessment, which the base supplies with the metric part."""
Key = tuple[str, str]
"""A record's key: the case and the variable."""
FORMS = ("elementwise", "directional", "inform only")
"""The rule forms built (spec 2.3): three of C-P3.5's four, which C-K4.3 allows; the fourth is not built."""
KINDS = ("write", "read", "execute")
"""The three kinds of action (FA-1 item 2)."""
LATENCIES = ("immediate", "later")
"""When an execute's result comes (FA-1 item 2): at once, or through a later execute that asks the oracle."""
SIGMA = "σ"
"""The positions, a member of Rel_a beside the variables of K and ``y``."""
_PROBE = object()


def nonneg(raw: object) -> float | None:
    """The usual cond_i: a non-negative number, returned as given (its type kept); anything else is malformed (None)."""
    ok = isinstance(raw, int | float) and not isinstance(raw, bool) and raw >= 0
    return raw if ok else None  # type: ignore[return-value]


@dataclass(frozen=True)
class Undetermined:
    """A guard's verdict when it cannot be determined, with the reason where there is one (C-P2.5, C-K2.8).

    It is neither true nor false: testing it as a truth value raises, so nothing can read it as either. A
    condition may return ``None`` for cannot be determined with no reason.
    """

    reason: str | None = None

    def __bool__(self) -> bool:
        raise TypeError("cannot be determined is neither true nor false")


class OutsideDeclared(ValueError):
    """A move update gave a fact outside the kinds it declares it writes (C-K2.5): the move is not admissible."""


@dataclass(frozen=True)
class Updates:
    """The world model's three updates of the state of play, each possibly empty (C-P1.9).

    ``moves`` are a move's updates, each under a name of the world model's own that an action names (C-K2.5):
    ``(state, parameters, time) -> facts``. ``forecast`` is ``(state, interval) -> facts``, run only where a condition
    reads one. ``observation`` is ``(state, variable, reading) -> facts``, the reading a :class:`~functional.base.Read`
    with its source and time. ``state`` maps a fact to its value; each update returns the facts it touches, and no other
    fact changes. ``writes`` declares the kinds of fact each move update writes, which assembly checks against the
    action's ``wr`` and its step's scope (C-K2.5). ``reads`` declares the prior facts each move update reads (an update
    that reads none declares the empty set); a guard over the posterior state is stale when one of them changes (C-P2.6). The base holds no form of uncertainty about a fact (C-P1.12).
    """

    moves: Mapping[str, Callable[[Mapping, Mapping, int], Mapping]] = field(default_factory=dict)
    forecast: Callable[[Mapping, object], Mapping] | None = None
    observation: Callable[[Mapping, str, ex.Read], Mapping] | None = None
    writes: Mapping[str, frozenset[str]] = field(default_factory=dict)
    reads: Mapping[str, frozenset[str]] = field(default_factory=dict)


@dataclass(frozen=True)
class Condition:
    """A named condition phi, a function slot's content: its map over the belief, K_phi and y.

    ``fn`` returns True, False, or cannot be determined: :class:`Undetermined` with a reason, or None with none. ``reads`` is K_phi, the variables it
    reads (C-K2); ``y`` says it reads the values in y (C-K4's condition read), so that its permissible decision reads
    the assessment index. ``forecast`` names the facts it reads a forecast of, over ``over`` (C-K2.3): no forecast runs
    where it is empty. ``posterior`` says it reads the posterior state (``x.after``), so that the prior facts its action's
    move update reads join its reads (C-P2.6); a condition that does not declare it is given no posterior to read.
    """

    name: str
    fn: Callable[[ex.Belief], bool | Undetermined | None]
    reads: frozenset[str] = frozenset()
    y: bool = False
    forecast: frozenset[str] = frozenset()
    over: object = None
    posterior: bool = False


@dataclass(frozen=True)
class Coupling:
    """A coupling of the slot, an oracle in a slot that answers one named condition of the rules (C-K7).

    ``name`` names it and ``condition`` the condition it answers; ``facts`` maps each fact it reads, by its declared
    name, to that fact's schema, and ``answer`` is its answer's schema, each a test of a value. ``fn`` is what answers,
    free and hidden: given the facts by name, it answers true, false or cannot be determined (C-K7.2).
    """

    name: str
    condition: str
    facts: Mapping[str, Callable[[object], bool] | None]
    answer: Callable[[object], bool] | None
    fn: Callable[[Mapping[str, object]], object]

    def __post_init__(self) -> None:
        """C-K7.4, C-K7.5, at assembly: a schema for each fact and for the answer; a finding names no value."""
        who = f"the coupling {self.name!r}" if isinstance(self.name, str) else "a coupling"
        if not all(isinstance(t, str) and t for t in (self.name, self.condition)):
            raise ValueError(f"{who}: a malformed declaration: it and its condition are named")
        if not isinstance(self.facts, Mapping) or not all(isinstance(k, str) for k in self.facts):
            raise ValueError(f"{who}: a malformed declaration: its facts map each name to a schema")
        for k in [k for k, schema in self.facts.items() if schema is None]:
            raise ValueError(f"{who}: the fact {k!r} has no schema")
        if self.answer is None:
            raise ValueError(f"{who}: its answer has no schema")
        if not all(callable(f) for f in (*self.facts.values(), self.answer, self.fn)):
            raise ValueError(
                f"{who}: a malformed declaration: each schema, and what answers, is callable"
            )


@dataclass(frozen=True)
class Rule:
    """rule(a): one of :data:`FORMS`, with the weights nu for the directional form."""

    form: str
    nu: tuple[float, ...] = ()

    def __post_init__(self) -> None:
        if self.form not in FORMS:
            raise ValueError(f"C-K4.3: the rule form {self.form!r} is not built, only {FORMS}")


@dataclass(frozen=True)
class Hooks:
    """An execute's hooks, the oracle pattern of FA-1 item 3, and the latency it declares.

    *when* is the action's own ``at``, ``guards`` and grants (the existing checks). ``scope`` is
    ``(decl, context) -> Scoped``: what the oracle is given, from the domain and the process state
    (:class:`logical.oracles.Context`), read through measure inputs. ``interpret`` is
    ``(decl, raw) -> Processed result``: the oracle's output in that context, computed by metric evaluation.
    *process*, the oracle call, is bound: the rig's oracles (:func:`logical.components.oracle_calls`).

    ``latency`` is ``"immediate"``, or ``"later"`` for a long-running oracle, which holds its job in the
    custodian-hosted oracle so that a later execute asks it (byoo stores no job results). ``metric`` says the
    scope reads the metric part's variables; ``reads`` names other variables of K it reads.
    """

    scope: Callable[[GameDeclaration, object], object]
    interpret: Callable[[GameDeclaration, object], object]
    latency: str = "immediate"
    metric: bool = False
    reads: frozenset[str] = frozenset()

    def __post_init__(self) -> None:
        if self.latency not in LATENCIES:
            raise ValueError(f"latency {self.latency!r} is not one of {LATENCIES}")


@dataclass(frozen=True)
class Action:
    """An action a: its parameters P_a, where it is afforded, what it writes, its guards and its rule.

    ``at`` is Aff_P for this action: the position keys at which it is afforded. ``values`` gives the
    declared write values from the parameters (they form the as-if belief, and Wr when ``wr`` is not
    given); ``wr`` is Wr(a) when the variables are fixed and a system of record supplies the values. ``valid``
    checks the parameters' values (X_k; a false result is a malformed draft). ``guards`` are pairs of a
    strength (MUST, MUST NOT, SHOULD, SHOULD NOT) and a condition's name.

    ``kind`` is one of :data:`KINDS` (FA-1): ``"write"`` (the default) is today's action; ``"read"`` is a
    lookup of what is held, which writes nothing and moves no case (I-2), so it declares no values, no ``wr``
    and no rule. ``"execute"`` kicks off an oracle's run: it declares ``hooks`` and no write either (I-2).
    ``rel`` is the declared Rel_a, the variables of K, the positions (:data:`SIGMA`) and ``y``
    relevant to taking the action; None takes the default (:meth:`GameDeclaration.rel`), and a declared one
    replaces it whole.
    """

    name: str
    params: frozenset[str] = frozenset()
    at: Collection[object] = ()
    values: Callable[[Mapping[str, object]], Mapping[str, object]] | None = None
    wr: frozenset[str] | None = None
    valid: Callable[[Mapping[str, object]], bool] | None = None
    guards: tuple[tuple[str, str], ...] = ()
    rule: Rule | None = None
    kind: str = "write"
    rel: frozenset[str] | None = None
    hooks: Hooks | None = None
    update: str | None = None

    def __post_init__(self) -> None:
        if self.update is not None and self.kind != "write":
            raise ValueError(f"action {self.name!r}: a {self.kind} has no move update")
        if self.kind not in KINDS:
            raise ValueError(f"action {self.name!r}: kind {self.kind!r} is not one of {KINDS}")
        if self.kind != "write" and (self.values or self.wr is not None or self.rule):
            raise ValueError(f"action {self.name!r}: a {self.kind} writes nothing and has no rule")
        if (self.kind == "execute") != (self.hooks is not None):
            raise ValueError(f"action {self.name!r}: exactly an execute declares hooks")

    def declared(self, p: Mapping[str, object]) -> dict[str, object]:
        """The declared write values for the parameters ``p``: none for a read or an execute."""
        return dict(self.values(p)) if self.values and self.kind == "write" else {}

    def written(self, p: Mapping[str, object]) -> frozenset[str]:
        """Wr(a, p), the variables the action writes: none for a read or an execute."""
        if self.kind != "write":
            return frozenset()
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

    ``mu`` None is the empty roles slot: every verified actor holds the one role ``none``. A grant is
    ``(role, name, stage)``: it names an action and may name a role and a stage. The role ``"*"`` (no role
    named) holds for every declared role, not for an actor holding none; the stage ``"*"`` (no stage named) at
    every stage; the stage None is no case yet (the assessment's).
    """

    mu: Mapping[str, Collection[str]] | None
    grants: frozenset[tuple[str, str, str | None]]

    def allows(self, roles: Collection[str], name: str, stage: str | None) -> bool:
        """Whether a grant of the name at the stage (None: no case) is held by one of ``roles``, or by every role."""
        held = (*roles, "*") if roles else ()  # an actor holding no role is granted nothing
        return any((r, name, s) in self.grants for r in held for s in (stage, "*"))


@dataclass(frozen=True)
class Metric:
    """A metric: its input names beta_i (variables of the cases, or ``"σ"`` for positions), cond_i, epsilon_i.

    The acceptable range ``eps`` has no default: a metric declared without one is refused, naming it (C-P3.3). It is
    ``None`` until declared so that ``cond``, which has a default, can come before it.
    """

    name: str
    beta: tuple[str, ...]
    cond: Callable[[object], float | None] = nonneg
    eps: float | None = None

    def __post_init__(self) -> None:
        if self.eps is None:
            raise ValueError(f"C-P3.3: the metric {self.name!r} declares no acceptable range")


@dataclass(frozen=True)
class Metrics:
    """The metric part: its metrics. A rule is each action's; the assessment a_y exists with the part."""

    metrics: tuple[Metric, ...]

    @property
    def reads_sigma(self) -> bool:
        """Whether C-K4's binding is present: some metric reads the positions."""
        return any("σ" in metric.beta for metric in self.metrics)

    @property
    def variables(self) -> tuple[str, ...]:
        """The variables the metrics bind (C-K3), sorted."""
        return tuple(sorted({k for metric in self.metrics for k in metric.beta if k != "σ"}))


WORKED = ("yes", "no", "cannot be determined")
"""Whether a play worked, where one says (C-P6.4): the base reads none of it."""


@dataclass(frozen=True)
class Play:
    """One item of a playbook (C-P6): guidance for a player, addressed by role and stage.

    ``text`` is nonempty and the base reads nothing else of it. ``role`` and ``stage`` are the play's address,
    each None for any: a play with no role is for every role, one with no stage for every stage. ``worked``, where
    given, is one of :data:`WORKED`; the base never reads it and keeps no record of it.
    """

    text: str
    role: str | None = None
    stage: str | None = None
    worked: str | None = None

    def meets(self, roles: Collection[str], stage: str | None) -> bool:
        """Whether a row of a player holding ``roles``, for a case at ``stage`` (None: no case), meets this address."""
        return (self.role is None or self.role in roles) and (
            self.stage is None or self.stage == stage
        )


@dataclass(frozen=True)
class EventKind:
    """An event kind of E_P or E_D, with what raises it and its payload.

    Exactly one trigger: ``stage`` (an actuation changes the case's stage), ``action`` (that action
    actuated) or ``variable`` (an actuated write of that variable). ``fields`` select the payload from the
    context: ``decision``, ``estimate``, ``move_result``, ``position``, ``stage`` and the action's parameters.
    ``derive`` is an optional game function from the context to more payload (flagged: F-3).
    ``sensed_for`` names the actions whose moves make the sensor read the log rules' observation variables
    whether or not a write actuates (a variable trigger's conservative read); the default is none, and the
    read then follows the move's Wr.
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

    ``fields`` select the event's payload (None: all of it; ``move`` is also available for an event
    that carries a decision). ``sigma`` adds the case's position before the resolution as ``from`` (C-K5);
    ``observation_variables`` adds the named variables' readings (C-K6); ``derive`` is an optional game function
    from the event, the positions and the observation to more payload (flagged: F-3).
    """

    kind: str
    store: str
    fields: tuple[str, ...] | None = None
    sigma: bool = False
    observation_variables: tuple[str, ...] = ()
    derive: Callable[[ex.Event, Mapping, Mapping], Mapping[str, object]] | None = None


ENVELOPE = ("id", "hash", "predecessor")
"""The envelope's own names that a ledger slot cannot declare or derive: the id, the hash and the link."""


def refuse_envelope(kind: str, names) -> None:
    """C-P4.4: a ledger slot can neither name nor break a case's chain, so it declares no link and no hash."""
    if bad := sorted(set(names) & set(ENVELOPE)):
        raise ValueError(
            f"the ledger slot's rule for {kind!r} declares {bad}, which belong to the entry's envelope (C-P4.4)"
        )


@dataclass(frozen=True)
class GameDeclaration:
    """A game's declarations: the process and domain, and the optional parts.

    Attributes
    ----------
    name
        The game's name.
    actions
        The actions A with P_a, Aff_P, write declarations, guards and rules.
    tau
        The position maps tau_a, one function ``(action, position, parameters) -> Position``.
    scope
        Sc by stage: the variables a stage lets be written (C-K2).
    conditions
        The named conditions the guards use, each with K_phi.
    roles, metric, ledger
        The optional parts; None is null. ``ledger`` is the tuple of log rules.
    events
        E_P and E_D, in the order they are raised.
    off
        The couplings null beyond those that touch a null part (``"C-K2"`` is the positions-only game).
    sigma_reads
        ``"all"`` if the checks read every position, ``"case"`` if only the move's case.
    token_reads
        ``"action"`` if the state check relies on the records of its action's conditions (K_phi of the
        action's guards), ``"game"`` if on those of every action's: a game whose guard-less actions
        still go stale on a record another action's guard reads (the minimal game).
    not_evaluated
        The reason a rule check gives when the state check refused, so that no estimate was computed.
        The default is the base's wording; a game whose example words it otherwise declares it here.
    assessment_case
        The kind of refusal intake gives the assessment ``a_y`` when it is proposed with a case or
        parameters. The default is the base's ``"malformed draft"``; the work queue's example gives a case
        ``"case not held"``, which is declared here (parameters stay malformed).
    role_reads
        Whether a role check's allowed ruling records the position it read (the default, as a grant may name a
        stage). A game whose grants all name every stage (``"*"``) reads none, and declares False.
    rule_reads
        Whether a rule check's refusal carries the estimate's reads (the default, as its allowed ruling does). A game
        whose refusal records none declares False.
    updates
        The world model's three updates of the state of play, each possibly empty (:class:`Updates`).
    playbook
        The plays, in declared order, empty by default (C-P6): guidance the listing returns with each row whose
        address a play meets, and nothing the base enforces.
    shape
        The shape of each kind of fact, a type a value is an instance of (C-P1); a kind with none is not checked, and
        none is declared by default. An int counts as a float, a bool is never a number (true is refused under int and
        under float), and None is checked like any value. The state check reads it (C-P1.13): a move giving a fact a
        value of the wrong shape is not admissible, and a condition reading a fact observed with one cannot be
        determined (C-K2.3).
    couplings
        The coupling slot, empty by default (C-K7): each :class:`Coupling` answers one condition the rules name, and
        the guard on that condition reads its answer in place of the condition's own function (C-P2.5).
    """

    name: str
    actions: tuple[Action, ...]
    tau: Callable[[str, Pos | None, Mapping[str, object]], Pos]
    scope: Mapping[str, Collection[str]] = field(default_factory=dict)
    conditions: tuple[Condition, ...] = ()
    roles: Roles | None = None
    metric: Metrics | None = None
    ledger: tuple[LogRule, ...] | None = None
    events: tuple[EventKind, ...] = ()
    off: tuple[str, ...] = ()
    sigma_reads: str = "all"
    token_reads: str = "action"
    not_evaluated: str = "an earlier check refused"
    assessment_case: str = "malformed draft"
    role_reads: bool = True
    rule_reads: bool = True
    updates: Updates = field(default_factory=Updates)
    playbook: tuple[Play, ...] = ()
    shape: Mapping[str, type] = field(default_factory=dict)
    couplings: tuple[Coupling, ...] = ()

    def __post_init__(self) -> None:
        for a in self.actions:
            if a.hooks and a.hooks.metric and self.metric is None:
                raise ValueError(
                    f"action {a.name!r}: its hooks read the metric part, which is null"
                )
            if a.update is not None and a.update not in self.updates.moves:
                raise ValueError(
                    f"action {a.name!r} names the update {a.update!r}, which the world model does not declare"
                )
        self._check_updates()
        self._check_playbook()
        self._check_couplings()
        for r in self.ledger or ():
            refuse_envelope(r.kind, (*(r.fields or ()), *r.observation_variables))
        for c in self.conditions:
            if c.forecast and self.updates.forecast is None:
                raise ValueError(
                    f"condition {c.name!r} reads a forecast and the world model declares none"
                )

    def _check_updates(self) -> None:
        """C-P1.4, C-K2.5, at assembly: an update's name is the world model's own, and its kinds lie within the action's
        writes and its step's scope."""
        roles = {r for rs in ((self.roles.mu if self.roles else None) or {}).values() for r in rs}
        stages = {s[0] if isinstance(s, tuple) else s for a in self.actions for s in a.at} - {None}
        for name in self.updates.moves:
            for part, names in (("role", roles), ("stage", stages | set(self.scope))):
                if name in names:
                    raise ValueError(
                        f"the update {name!r} is named for a {part}: the world model names no {part} (C-P1.4)"
                    )
        for a in self.actions:
            if a.update is None or not self.coupled:
                continue
            if (kinds := self.updates.writes.get(a.update)) is None:
                raise ValueError(f"the update {a.update!r} declares no kinds it writes")
            if a.update not in self.updates.reads:
                raise ValueError(f"the update {a.update!r} declares no facts it reads")
            for k in sorted(kinds - self.wr_of(a)):
                raise ValueError(
                    f"the update {a.update!r} writes {k!r}, which action {a.name!r} does not write"
                )
            for stage in sorted({s[0] if isinstance(s, tuple) else s for s in a.at} - {None}):
                for k in sorted(kinds - set(self.scope.get(stage, ()))):
                    raise ValueError(
                        f"the update {a.update!r} writes {k!r} beyond the scope of step {stage!r}"
                    )

    def _check_playbook(self) -> None:
        """C-P6.2, C-P6.4, C-P6.5, at assembly: a play's text is nonempty, and it names only a declared role and
        stage and one of the three values for whether it worked."""
        roles = {
            r
            for rs in ((self.roles.mu if self.roles else None) or {"": {"none"}}).values()
            for r in rs
        }
        stages = {s[0] if isinstance(s, tuple) else s for a in self.actions for s in a.at} - {None}
        stages |= set(self.scope)
        for i, p in enumerate(self.playbook):
            where = f"the playbook's play {i}"
            if not p.text.strip():
                raise ValueError(f"{where} has an empty text (C-P6.2)")
            if p.role is not None and p.role not in roles:
                raise ValueError(f"{where} names the undeclared role {p.role!r} (C-P6.5)")
            if p.stage is not None and p.stage not in stages:
                raise ValueError(f"{where} names the undeclared stage {p.stage!r} (C-P6.5)")
            if p.worked is not None and p.worked not in WORKED:
                raise ValueError(
                    f"{where} says whether it worked as {p.worked!r}, not one of {WORKED} (C-P6.4)"
                )

    def _check_couplings(self) -> None:
        """C-K7.1, at assembly: a coupling answers a condition the rules name, over facts that condition observes."""
        named = {n for a in self.actions for _, n in a.guards}
        answered: dict[str, str] = {}
        for c in self.couplings:
            if c.condition in answered:
                raise ValueError(
                    f"a malformed declaration: the couplings {answered[c.condition]!r} and {c.name!r} both answer {c.condition!r}"
                )
            answered[c.condition] = c.name
            phi = next((x for x in self.conditions if x.name == c.condition), None)
            if phi is None or c.condition not in named:
                raise ValueError(
                    f"the coupling {c.name!r} answers {c.condition!r}, a condition the rules do not name"
                )
            for k in sorted(set(c.facts) - phi.reads):
                raise ValueError(
                    f"the coupling {c.name!r} reads {k!r}, which its condition {c.condition!r} does not observe"
                )

    def check_grants(self) -> None:
        """C-K1.1, C-K1.3, at assembly: a grant names a declared action and may name a declared role and stage; ``"*"`` is reserved."""
        if (roles := self.roles) is None:
            return
        declared = {
            "role": {r for rs in (roles.mu or {"": {"none"}}).values() for r in rs},
            "action": {a.name for a in self.actions} | {A_Y},
            "stage": {
                s[0] if isinstance(s, tuple) else s
                for a in self.actions
                for s in a.at
                if s is not None
            }
            | set(self.scope),
        }
        for kind, names in declared.items():
            if "*" in names:
                raise ValueError(f"C-K1: {kind} named '*', which is reserved for every {kind}")
        for role, name, stage in roles.grants:
            for kind, named, free in (
                ("role", role, "*"),
                ("action", name, None),
                ("stage", stage, "*"),
            ):
                if named not in (free, None) and named not in declared[kind]:
                    raise ValueError(
                        f"C-K1: grant {(role, name, stage)!r} names undeclared {kind} {named!r}"
                        " (a grant names an action and may name a declared role and stage)"
                    )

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
        if action.update in self.updates.reads and any(
            self.condition(n).posterior for _, n in action.guards
        ):
            names |= self.updates.reads[
                action.update
            ]  # the guard's verdict rests on what the update reads
        return sorted(names) if self.coupled else []

    def rel(self, name: str) -> frozenset[str]:
        """Rel_a, the relevant information of the action (FA-1 item 1; ``a_y`` for the assessment).

        The declared one if the action declares it; else the default: what its guards read (K_phi, and ``y``
        where a condition reads it under C-K4), its writes, and the positions. The assessment's includes ``y``.
        """
        if name == A_Y:
            if self.metric is None:
                raise KeyError(f"{self.name!r} declares no metric part, so no assessment")
            return frozenset({"y", SIGMA})
        if (a := self.action(name)) is None:
            raise KeyError(f"{self.name!r} declares no action {name!r}")
        if a.rel is not None:
            return a.rel
        out = {SIGMA} | set(self.phi_reads(a)) | set(self.wr_of(a)) | self.scope_reads(a)
        if any(self.condition(n).y for _, n in a.guards):
            out.add("y")
        return frozenset(out)

    def scope_reads(self, a: Action | None) -> set[str]:
        """The variables of K an execute's scope reads: its hooks' own, and the metric's for the metric's hooks."""
        if a is None or a.hooks is None:
            return set()
        return set(a.hooks.reads) | (set(self.metric.variables) if a.hooks.metric else set())

    def wr_of(self, a: Action, fault: bool = False) -> frozenset[str] | object:
        """Wr(a) with the parameters unknown: the fixed ``wr``, else the variables its values name. Values that fail
        give none, so what reads Wr reads less (the state check refuses the move); with ``fault`` they give the
        :class:`~functional.base.CodeFailure`, for the state check to read."""
        if not self.coupled:
            return frozenset()
        w = self._probed(a, {} if a.wr is not None or not a.params else None)
        return w if isinstance(w, frozenset) or (fault and w is not None) else frozenset()

    @staticmethod
    def _probed(a: Action, p: Mapping[str, object] | None = None) -> object:
        """Wr(a) with ``p``, by default every parameter the probe, through the boundary (``ex.supplied``); None where the
        probe value cannot be used (a TypeError, ValueError or AttributeError on it)."""
        w = ex.supplied(a.written, dict.fromkeys(a.params, _PROBE) if p is None else p)
        unusable = (TypeError, ValueError, AttributeError) if p is None else ()
        return None if isinstance(getattr(w, "raised", None), unusable) else w

    def holds(self, roles: Collection[str], name: str, stage: str | None) -> bool:
        """Whether a role of ``roles`` is granted the name at the stage (None: no case; ``"*"`` grants count).

        With the role part null every role holds every action and, with a metric part, ``a_y`` (spec 2.5).
        """
        if self.roles is None:
            return name != A_Y or self.metric is not None
        return self.roles.allows(roles, name, stage)

    def listed_variables(self, role: str, stage: str | None) -> frozenset[str]:
        """The part of a listing to be seen: the union of Rel_a over the actions the role is granted at the stage.

        The assessment is granted at no case (its grant names ``None`` or ``"*"``), so it joins every
        stage's listed variables where the role holds it.
        """
        names = [a.name for a in self.actions if self.holds({role}, a.name, stage)]
        if self.metric is not None and self.holds({role}, A_Y, None):
            names.append(A_Y)
        return frozenset().union(*(self.rel(n) for n in names))

    @property
    def has_executes(self) -> bool:
        """Whether the game declares an execute action: the measure and metric blocks are then filled by the hooks (FR-12)."""
        return any(a.kind == "execute" for a in self.actions)

    @property
    def has_reads(self) -> bool:
        """Whether the game declares a read action."""
        return any(a.kind == "read" for a in self.actions)

    def rel_reads(self, action: Action | None) -> set[str]:
        """The variables of K that observation reads for Rel_a: the action's, or every action's for None.

        Only a game declaring a read reads them, since only it has listing rows to fill: a game with no read
        keeps the sensors' reads it always had.
        """
        if not self.has_reads:
            return set()
        acts = [action] if action else self.actions
        return {k for a in acts for k in self.rel(a.name) - {SIGMA, "y"}}

    def phi_reads_all(self) -> list[str]:
        """K_phi over every action's guards, sorted: nothing with C-K2 null."""
        return sorted({k for a in self.actions for k in self.phi_reads(a)})

    @staticmethod
    def _written_for(a: Action, params: Mapping[str, object] | None) -> frozenset[str] | None:
        """Wr(a) for the parameters given, or for any value of them when a row gives none; None: not known.

        Values that fail on the parameters give not known: the sensor reads, and the state check refuses the move.
        """
        given = params or not a.params or a.wr is not None  # else a row: every parameter the probe
        w = GameDeclaration._probed(a, (params or {}) if given else None)
        return w if isinstance(w, frozenset) else None

    def _observation_variables(
        self, action: Action | None, params: Mapping[str, object] | None
    ) -> set[str]:
        """The variables the log rules read from the observation (C-K6) for events this action can raise.

        A rule's event kind is raised by: an action trigger (that action), a variable trigger (an actuated
        write of the variable: with ``params`` its Wr, or the fixed ``wr``, or none for an action that
        declares no write values; unknown, so read, when its values need the parameters),
        a stage trigger (any actuation) or no declared kind (an E_B kind, raised by any action).
        """
        kinds = {k.kind: k for k in self.events}
        out: set[str] = set()
        for r in self.ledger or ():
            if (k := kinds.get(r.kind)) is None:
                out |= set(r.observation_variables)
            elif action is None:
                continue  # the assessment raises no E_P event
            elif k.stage:
                out |= set(r.observation_variables)
            elif k.action is not None:
                if action.name == k.action:
                    out |= set(r.observation_variables)
            elif action.name in k.sensed_for:
                out |= set(r.observation_variables)
            elif action.wr is not None or params is not None or action.values is None:
                written = self._written_for(action, params)
                if written is None or k.variable in written:
                    out |= set(r.observation_variables)
            else:
                out |= set(r.observation_variables)
        return out

    def reads(
        self, action: str | None = None, params: Mapping[str, object] | None = None
    ) -> set[str]:
        """The variables a sensor reads: K_phi (all actions' for None), the metrics' for a rule's action, and
        the variables the log rules read from the observation for the events the action can raise (C-K6).

        ``params`` make Wr exact for a variable-triggered event; without them it is read when not fixed.
        """
        one = self.action(action) if action else None
        acts = [one] if one else list(self.actions)
        out = {k for a in acts for k in self.phi_reads(a)}
        if self.metric and (action == A_Y or (one and one.rule)):
            out |= set(self.metric.variables)
        out |= {k for a in acts for k in self.scope_reads(a)}
        if action is None:
            out |= {k for r in self.ledger or () for k in r.observation_variables}
        else:
            out |= self._observation_variables(one, params)
        if action is None or one:
            out |= self.rel_reads(one)
        return out

    def records(
        self,
        action: str,
        case: str | None,
        params: Mapping[str, object],
        cases: Collection[str],
    ) -> list[tuple[str, str]]:
        """The records ``(case, variable)`` a sensor reads for a move, sorted.

        The variables of K_phi and of the log rules' observation (C-K6) are read on the move's case;
        the metrics' variables, for the assessment and a rule's action, on every held case in ``cases``.
        """
        one = self.action(action)
        metric_variables = (
            set(self.metric.variables)
            if self.metric and (action == A_Y or (one and one.rule))
            else set()
        )
        if one and one.hooks and one.hooks.metric and self.metric:
            metric_variables |= set(self.metric.variables)
        near = set(self.phi_reads(one)) | self.scope_reads(one) if one else set()
        near |= self._observation_variables(one, params) - metric_variables
        near |= self.rel_reads(one) if one else set()
        near_case = (
            {(case, k) for k in near} if case is not None else set()
        )  # no case, no record of it
        return sorted(near_case | {(c, k) for c in cases for k in metric_variables})

    def writes(
        self,
        action: str,
        params: Mapping[str, object],
        state: Mapping[str, object] | None = None,
        time: int = 0,
    ) -> dict[str, object]:
        """The declared write values (for what a system of record applies); none with C-K2 null or for no action.

        The values of the action's parameters (:meth:`Action.declared`), overwritten by the facts its move update
        gives over ``state``, the state of play, at ``time`` (C-P1.9). With no ``state`` it is a query of the
        parameter-declared values, for an action with no move update only: a declared move update never vanishes.

        Raises
        ------
        ValueError
            For an action that names a move update, called with no state of play to apply it to.
        OutsideDeclared
            For an update that gives a fact outside the kinds it declares it writes.
        """
        a = self.action(action)
        if not (a and self.coupled):
            return {}
        out = a.declared(params)
        if a.update is not None and state is None:
            raise ValueError(
                f"the action {action!r} names the move update {a.update!r}, which needs the state of play"
            )
        if a.update is not None:
            given = dict(self.updates.moves[a.update](state, params, time))
            if beyond := given.keys() - self.updates.writes[a.update]:
                raise OutsideDeclared(
                    f"the update {a.update!r} gave {min(beyond)!r}, which it does not declare it writes"
                )
            out |= given
        return out

    def bearing(
        self, reads: Mapping[Key, ex.Read]
    ) -> tuple[dict[Key, ex.Read], tuple[ex.Report, ...]]:
        """The readings with the facts the observation update touches overwritten, and a report of each such change.

        The update is given the case's state of play and each reading in turn (C-P1.9); a fact it names takes its
        value with the reading's token, source and time, and no other fact changes (C-P1.11). Each change is
        reported with the kind observation (C-P1.10). With no update the readings are as they were.
        """
        out, reports = dict(reads), []
        if (update := self.updates.observation) is None:
            return out, ()
        for (case, var), r in sorted(reads.items()):
            state = {v: x.value for (c, v), x in out.items() if c == case}
            given = ex.supplied(lambda *a: dict(update(*a)), state, var, r)
            if ex.unmeasured(
                given
            ):  # an update that fails leaves the reading's fact unknown (C-P2.6, C-K2.3)
                why = f"the observation update failed: {given.reason}"
                mark = ex.UnknownFact(why)
                out[(case, var)] = ex.Read(mark, r.token, r.source, r.time, r.procedure, r.taken_at)
                continue
            if given:
                out |= {
                    (case, k): ex.Read(v, r.token, r.source, r.time, r.procedure, r.taken_at)
                    for k, v in given.items()
                }
                reports.append(ex.Report("observation", case, given))
        return out, tuple(reports)


# Helpers for the content of slots, which the reduced examples share.


def as_real(raw: object) -> float | None:
    """cond_i: a count read as a real; anything but a non-negative number is malformed (None)."""
    return None if nonneg(raw) is None else float(raw)  # type: ignore[arg-type]


def declares(*names: str) -> Callable[[Mapping[str, object]], dict[str, object]]:
    """An action's ``values``: it declares each parameter of the given names that it is given, as itself."""

    def values(p: Mapping[str, object]) -> dict[str, object]:
        return {k: p[k] for k in names if k in p}

    return values


@dataclass(frozen=True)
class DeclaredReads:
    """An adapter's reads, taken from a game's declarations (:meth:`GameDeclaration.records`), not its own tables.

    It stands in for a rig's game object where the rig's sensor asks it what to read: ``reads`` gives
    the records of a move, whatever its action (a read or an execute included).
    """

    decl: GameDeclaration

    def reads(self, u: ex.Act, cases: Collection[str] = ()) -> list[tuple[str, str]]:
        """The records ``(case, variable)`` the move ``u`` reads, on ``cases`` for the metrics'."""
        return self.decl.records(u.action, u.case, u.params, cases)


def with_declared_reads(
    observation: Callable[[Mapping], dict], decl: GameDeclaration, source: str
) -> Callable[[Mapping], dict]:
    """A sensor that also reads what the declarations name: the rig's ``observation`` plus ``decl.records``.

    A record the rig's sensor did not read is read here as the world holds it, from ``source``: an absent one is
    the unknown mark with its reason and token 0 (C-P2.6). A sensor that reads nothing (no move, or the resolution
    ended) still reads nothing.
    """

    def sense(i: Mapping) -> dict:
        out = observation(i)
        if out["observation"] is None:
            return out
        u, held, world = i["move"], i["held"], i["world"]
        near = decl.records(u.action, u.case, u.params, held.sigma)
        more = {
            k: ex.Read(
                *world.get(k, (ex.UnknownFact(f"an unknown fact: no record of {k[1]!r}"), 0)),
                source,
                held.n,
                "declared read",
                ex.instant(held.n),
            )
            for k in near
        }
        return out | {"observation": dict(sorted((more | out["observation"]).items()))}

    return sense

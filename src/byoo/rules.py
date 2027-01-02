"""The rules (WP42, D-4; C-P2): the process a game declares, and its check at assembly.

Two blocks only (C-P2.1): a lifecycle of stages, re-entered at will with no final one, and an AICC loop of steps that
repeat inside one stage (C-P2.2). A case's position is a stage and, inside it, a step with its status (C-P2.3). An
action is afforded at positions and carries its guidance, each item a strength and the condition it names, which
the rules do not define (C-P2.5; base defect 24's field); one afforded at a lifecycle's entry starts a case there
(C-P2.10). An event kind has a name and a payload shape and states no trigger (C-P2.9); a deviation's place is a
name. The rules name no other part's names (C-P2.4): what a condition reads and an action writes are C-K2's.

Every form is a frozen value read by ``type`` alone, so no method of the author's runs; a refusal names declared
names or places, never a value (LR-6). The module imports only the standard library and the seam.
"""

from __future__ import annotations

from dataclasses import dataclass

from byoo.declared import DeclaredNames, Refusal, read_names
from byoo.values import is_name

__all__ = [
    "STRENGTHS",
    "Action",
    "EventKind",
    "Guidance",
    "Lifecycle",
    "Loop",
    "Position",
    "Rules",
    "afforded",
    "names_of",
    "refusals_of",
]

PART = "rules"
STRENGTHS = ("MUST", "MUST NOT", "SHOULD", "SHOULD NOT", "MAY", "MAY NOT")
"""Guidance's strengths (C-P2.5): the first two are guards that refuse, the next two guards that warn and never
block, the last two guide."""
OTHERS = {
    "roles": "role",
    "kinds": "domain kind",
    "world_event_kinds": "domain event kind",
    "metrics": "metric",
    "metric_rules": "metric rule",
    "couplings": "coupling",
}
"""The other parts' names, by their field of ``DeclaredNames``, with the word a refusal gives each (C-P2.4)."""


@dataclass(frozen=True)
class Position:
    """A case's position (C-P2.3): its `stage`, the AICC loop's step inside it (`aicc`, none outside a loop) and
    that step's `status`, one name or none. No other field: the rules declare no per-record status. Where an action
    is afforded, a step or status left none holds at any."""

    stage: str
    aicc: str | None = None
    status: str | None = None


@dataclass(frozen=True)
class Lifecycle:
    """A lifecycle (C-P2.1): its `name`, its `stages`, and the `entry` position a case enters first (C-P2.10)."""

    name: str
    stages: tuple[str, ...]
    entry: Position


@dataclass(frozen=True)
class Loop:
    """An AICC loop (C-P2.1, C-P2.2): the lifecycle `stage` it sits in, and its steps (`aicc`), which repeat."""

    stage: str
    aicc: tuple[str, ...]


@dataclass(frozen=True)
class Guidance:
    """One item of an action's guidance (C-P2.5): its `strength`, one of :data:`STRENGTHS`, and the `condition` it
    names, which the rules do not define."""

    strength: str
    condition: str


@dataclass(frozen=True)
class Action:
    """An action: its `name`, the positions that afford it (`afforded`), and its `guidance`, in declared order."""

    name: str
    afforded: tuple[Position, ...] = ()
    guidance: tuple[Guidance, ...] = ()


@dataclass(frozen=True)
class EventKind:
    """An event kind the process emits (C-P2.9): its `name`, unique in the rules, and its `payload`'s field names,
    in the rules' own terms. It states no trigger, which is the ledger's (C-K5)."""

    name: str
    payload: tuple[str, ...] = ()


@dataclass(frozen=True)
class Rules:
    """The rules: the `blocks` (lifecycles and AICC loops), the `actions`, the `event_kinds` and the deviation
    `places`."""

    blocks: tuple[Lifecycle | Loop, ...]
    actions: tuple[Action, ...] = ()
    event_kinds: tuple[EventKind, ...] = ()
    places: tuple[str, ...] = ()


def _holds(at: Position, position: Position) -> bool:
    want = (position.stage, position.aicc, position.status)
    return (at.stage, at.aicc or position.aicc, at.status or position.status) == want


def afforded(rules: Rules, position: Position) -> tuple[str, ...]:
    """The actions of assembled `rules` afforded at `position`, in declared order: each with an afforded position
    of the position's stage whose step and status are the position's or none."""
    return tuple(a.name for a in rules.actions if any(_holds(at, position) for at in a.afforded))


def names_of(rules: object) -> dict[str, frozenset[str]]:
    """The names `rules` declare, by their field of ``DeclaredNames``; empty for no rules. Never raises."""
    return _Reading(rules).names


def refusals_of(rules: object, names: DeclaredNames) -> tuple[Refusal, ...]:
    """Every refusal of `rules`, in the order read, with each of the other parts' `names` the rules declare
    (C-P2.4); none for no rules (``None``). Never raises on a fault of the rules."""
    reading = _Reading(rules)
    found = reading.found
    for field, word in OTHERS.items():
        for name in sorted(reading.every & getattr(names, field)):
            found.append(Refusal(f"the rules name no {word} (C-P2.4)", PART, (name,)))
    return tuple(found)


def _named(value: object, place: str) -> tuple[str]:
    return (value,) if is_name(value) else (place,)  # type: ignore[return-value]


class _Reading:
    """One reading of the rules: the names declared, every name (payload fields and lifecycles' too), and the
    refusals found, in the order read."""

    def __init__(self, rules: object):
        self.found: list[Refusal] = []
        self.names: dict[str, frozenset[str]] = {}
        self.every: set[str] = set()
        if rules is None:
            return
        if type(rules) is not Rules:
            self.found.append(Refusal("the rules are declared in the rules' form", PART))
            return
        blocks = self._seq("blocks", rules.blocks)
        for k, b in enumerate(blocks):
            if type(b) not in (Lifecycle, Loop):
                self._refuse("a block is a lifecycle or an AICC loop (C-P2.1)", f"blocks[{k}]")
        lives = [(k, b) for k, b in enumerate(blocks) if type(b) is Lifecycle]
        self.stages: set[str] = set()
        self.aicc: dict[str, set[str]] = {}
        self.conditions: set[str] = set()
        own = {k: self._lifecycle(k, b) for k, b in lives}
        if type(rules.blocks) is tuple and not lives:
            self._refuse("the rules declare a lifecycle (C-P2.1)")
        for k, b in enumerate(blocks):
            if type(b) is Loop:
                self._loop(k, b)
        actions = self._actions(self._seq("actions", rules.actions))
        for k, b in lives:
            if self._position(f"blocks[{k}].entry", b.entry):
                names = (*_named(b.name, f"blocks[{k}].name"), b.entry.stage)
                if b.entry.stage not in own[k]:
                    self._refuse("a lifecycle's entry is one of its stages (C-P2.10)", *names)
                elif b.entry.aicc is None and self.aicc.get(b.entry.stage):
                    self._refuse(
                        "a lifecycle's entry names a step of its stage's AICC loop (C-P2.10)",
                        *names,
                    )
                elif not any(_holds(at, b.entry) for a in actions for at in a.afforded):
                    self._refuse("a lifecycle's entry affords a start action (C-P2.10)", *names)
        places = self._read("places", rules.places)
        named = self.every.union(self.stages, self.conditions, places, {a.name for a in actions})
        kinds = self._event_kinds(self._seq("event_kinds", rules.event_kinds), named)
        self.names = {
            "stages": frozenset(self.stages),
            "aicc": frozenset().union(*self.aicc.values()),
            "actions": frozenset(a.name for a in actions),
            "conditions": frozenset(self.conditions),
            "process_event_kinds": kinds,
            "places": places,
        }
        self.every |= set().union(*self.names.values())

    def _refuse(self, check: str, *names: str) -> None:
        self.found.append(Refusal(check, PART, names))

    def _seq(self, place: str, value: object) -> tuple:
        if type(value) is tuple:  # a list is mutable: tuples only
            return value  # type: ignore[return-value]
        self._refuse("a collection is a tuple", place)
        return ()

    def _read(self, place: str, values: object) -> frozenset[str]:
        names, refused = read_names(PART, place, values)
        self.found.extend(refused)
        return names

    def _once(self, name: object, place: str, seen: set[str]) -> bool:
        if not is_name(name):
            self._refuse("a declared name is exact text", place)
        elif name in seen:
            self._refuse("a declared name is declared once", name)  # type: ignore[arg-type]
        else:
            seen.add(name)  # type: ignore[arg-type]
            return True
        return False

    def _lifecycle(self, k: int, b: Lifecycle) -> frozenset[str]:
        self._once(b.name, f"blocks[{k}].name", self.every)
        stages = self._read(f"blocks[{k}].stages", b.stages)
        if type(b.stages) is tuple and not b.stages:
            self._refuse("a block has stages or steps (C-P2.1)", f"blocks[{k}]")
        for name in sorted(stages & self.stages):
            self._refuse("a declared name is declared once", name)
        self.stages |= stages
        return stages

    def _loop(self, k: int, b: Loop) -> None:
        place = f"blocks[{k}]"
        items = self._seq(f"{place}.aicc", b.aicc)
        if type(b.aicc) is tuple and not b.aicc:
            self._refuse("a block has stages or steps (C-P2.1)", place)
        nested = {f"{place}.aicc[{j}]" for j, s in enumerate(items) if type(s) is Lifecycle}
        stage = _named(b.stage, f"{place}.stage")
        if not is_name(b.stage) or b.stage not in self.stages:
            self._refuse("an AICC loop sits inside a lifecycle stage (C-P2.2)", *stage)
        for where in sorted(nested):
            check = "no lifecycle sits inside a step: a nested procedure is two games (C-P2.2)"
            self._refuse(check, *stage, where)
        names, refused = read_names(PART, f"{place}.aicc", items)
        self.found.extend(r for r in refused if r.names[0] not in nested)
        for name in sorted(names & self.stages):
            self._refuse("an AICC step is not a stage (C-P2.2)", name)
        if is_name(b.stage):
            for name in sorted(names & self.aicc.get(b.stage, set())):
                self._refuse("a declared name is declared once", name)
            self.aicc.setdefault(b.stage, set()).update(names)

    def _position(self, place: str, p: object) -> bool:
        """Whether `p`, read at `place`, is a position of the declared stages and their loops' steps."""
        if type(p) is not Position:
            self._refuse("a position is exactly a stage, a step and a status (C-P2.3)", place)
        elif not is_name(p.stage) or p.stage not in self.stages:
            self._refuse("a position names a declared stage", *_named(p.stage, f"{place}.stage"))
        elif p.aicc is not None and (
            not is_name(p.aicc) or p.aicc not in self.aicc.get(p.stage, ())
        ):
            where = _named(p.aicc, f"{place}.aicc")
            self._refuse("a position's step is in its stage's AICC loop (C-P2.2)", p.stage, *where)
        elif p.status is not None and (p.aicc is None or not is_name(p.status)):
            self._refuse(
                "a position's status is one name, its step's: no per-record status (C-P2.3)", place
            )
        else:
            return True
        return False

    def _actions(self, values: tuple) -> list[Action]:
        """The well-formed actions, each with its well-formed positions; the conditions their guidance names."""
        kept: list[Action] = []
        seen: set[str] = set()
        for k, a in enumerate(values):
            place = f"actions[{k}]"
            if type(a) is not Action:
                self._refuse("an action is declared in the rules' form", place)
                continue
            first = self._once(a.name, f"{place}.name", seen)
            at = self._seq(f"{place}.afforded", a.afforded)
            kept_at = tuple(
                p for j, p in enumerate(at) if self._position(f"{place}.afforded[{j}]", p)
            )
            for j, g in enumerate(self._seq(f"{place}.guidance", a.guidance)):
                self._guidance(f"{place}.guidance[{j}]", g)
            if first:
                kept.append(Action(a.name, kept_at))
        return kept

    def _guidance(self, place: str, g: object) -> None:
        if type(g) is not Guidance:
            self._refuse("guidance is a strength and the condition it names (C-P2.5)", place)
            return
        if not (type(g.strength) is str and g.strength in STRENGTHS):
            strengths = f"{', '.join(STRENGTHS[:-1])} or {STRENGTHS[-1]}"
            self._refuse(f"a guidance's strength is {strengths} (C-P2.5)", place)
        if is_name(g.condition):
            self.conditions.add(g.condition)
        else:
            self._refuse("a declared name is exact text", f"{place}.condition")

    def _event_kinds(self, values: tuple, seen: set[str]) -> frozenset[str]:
        """The event kinds' names, each apart from the rules' other names in `seen` (C-P2.9)."""
        seen |= set().union(*self.aicc.values())
        kinds: set[str] = set()
        for k, e in enumerate(values):
            place = f"event_kinds[{k}]"
            if type(e) is not EventKind:
                self._refuse(
                    "an event kind is a name and a payload shape, with no trigger (C-P2.9)", place
                )
                continue
            if self._once(e.name, f"{place}.name", seen):
                kinds.add(e.name)
            self.every |= self._read(f"{place}.payload", e.payload)
        return frozenset(kinds)

"""The kit of the physical level's cases: a game, a binding over the emulated world and a run (test design section 8, flag 1).

The kit gives the cases what they need and nothing more:

* :func:`emulated_bind`, the one of ``support.harness``: it binds as :func:`logical.binding.bind` does over the kit's own fillings and asserts they are;
* :class:`Run`, a game bound to an emulated world with its sensors, an authority and a store, which drives one resolution at a time
  (a draft by an actor, an outside change, the disposition of the systems of record, a later state for the actuation);
* :func:`declaration_lines`, the size of an example's declarations, counted by script;
* :func:`covers`, which names the matrix columns a case exercises, so a script can check them against the design.

Phase 4 binds the same kit to ``src/byoo``; the cases are written against these names alone.
"""

from __future__ import annotations

import ast
from collections.abc import Callable, Collection, Mapping
from dataclasses import dataclass, field, fields, is_dataclass, replace
from pathlib import Path

from functional import base as ex
from functional.base import Act, HeldState, Who
from functional.evaluate import Evaluator
from logical import components, listing
from logical.components import BASE
from logical.declarations import GameDeclaration
from support.harness import emulated_bind
from support.world import Actuator, EmulatedWorld, Sensor

PHYSICAL = Path(__file__).resolve().parent
DESIGN = PHYSICAL.parents[1] / "notes" / "mission-2" / "physical" / "test-design.md"
SPEC_EXAMPLES = PHYSICAL.parents[1] / "spec" / "logical" / "examples"

# Binding.


def authority(tokens: Mapping[str, Who]) -> Callable[[Mapping[str, object]], dict]:
    """The custodian's identify slot over a fixed credential table: a token not in it is not verified."""

    def identify(i: Mapping[str, object]) -> dict:
        if stop := ex.ended(i["after"]):
            return {"actor": None, "verdict": stop}
        who = tokens.get(i["credential"])
        verdict = ex.ALLOWED if who else ex.refused([("credential not verified", "credential")])
        return {"actor": who, "verdict": verdict}

    return identify


@dataclass
class Store:
    """The custodian's storage slots in memory: every persisted entry, and each ledger store's entries."""

    entries: list[ex.Entry] = field(default_factory=list)
    logs: dict[str, list[ex.Entry]] = field(default_factory=dict)

    def persist(self, i: Mapping[str, object]) -> dict:
        made = tuple(ex.entry(e) for e in i["events"])
        self.entries.extend(made)
        return {"entries": made}

    def pipeline(self, i: Mapping[str, object]) -> dict:
        out = []
        for e, payload, stores in i["payloads"]:
            out.append(z := ex.entry(e, payload))
            for name in stores:
                self.logs.setdefault(name, []).append(z)
        return {"entries": tuple(out)}


# A run.


class Run:
    """A game bound to an emulated world, and the resolutions taken on it, one at a time.

    Parameters
    ----------
    decl
        The game's declarations.
    world
        The emulated world (a :class:`support.world.EmulatedWorld` or a subclass of it).
    sensors
        The sensors; none reads every record of the emulated world through one sensor named ``world``.
    tokens
        The authority's credential table, by credential (a credential ``tok-<name>`` is what :meth:`resolve` sends).
    cases
        The held cases' first positions, by case.
    actuator
        The actuate slot; by default the kit's, over ``decl`` and ``world``.
    measures, processes
        The rig's measures and its oracle hooks (:func:`logical.components.oracle_calls`).
    persist, log
        Whether the custodian persists every event, and whether it runs the ledger pipeline.
    afforded
        The Aff_S of the systems of record, which observation reports.
    """

    def __init__(
        self,
        decl: GameDeclaration,
        world: EmulatedWorld,
        sensors: Collection[object] | None,
        tokens: Mapping[str, Who],
        cases: Mapping[str, ex.Pos | None],
        *,
        actuator: Actuator | None = None,
        measures: tuple = (),
        processes: Mapping[str, Callable] | None = None,
        persist: bool = True,
        log: bool = False,
        afforded: Callable[[Act], bool] | None = None,
    ) -> None:
        self.decl, self.world, self.store = decl, world, Store()
        self.sensors = (
            [Sensor("world", world, procedure="emulated read")]
            if sensors is None
            else list(sensors)
        )
        self.binding = emulated_bind(
            decl,
            self.sensors,
            actuator or Actuator(decl, world),
            components.Custodian(
                authority(tokens),
                self.store.persist if persist else None,
                self.store.pipeline if log else None,
            ),
            oracle_calls=components.oracle_calls(measures, processes)
            if measures or processes
            else None,
            afforded=afforded,
        )
        self.ev = Evaluator(self.binding, **BASE)
        self.x: dict[str, object] = {"world": world.snapshot(), "held": HeldState(dict(cases))}
        self.resolutions: list[tuple[Act, dict[str, object]]] = []

    @property
    def held(self) -> HeldState:
        return self.x["held"]  # type: ignore[return-value]

    def position(self, case: str) -> ex.Pos | None:
        return self.held.sigma[case]

    def request(
        self,
        who: str,
        action: str,
        case: str | None = None,
        params: Mapping[str, object] | None = None,
        *,
        outside: Mapping[tuple[str, str], object] | None = None,
        disposition: str = "answer",
        draw: bool = True,
    ) -> dict[str, object]:
        """The resolution's inputs: the actor's credential and draft, and the world's disturbance."""
        draft = Act(action, case, dict(params or {}))
        shock = (
            self.world.disturbance(outside=outside, disposition=disposition)
            if draw
            else ex.Shock(dict(outside or {}), disposition)
        )
        return {
            "request": {"credential": f"tok-{who}", "draft": draft},
            "disturbance input": {"disturbance": shock},
        }

    def resolve(
        self,
        who: str,
        action: str,
        case: str | None = None,
        params: Mapping[str, object] | None = None,
        *,
        late: Mapping[str, object] | None = None,
        **world: object,
    ) -> dict[str, object]:
        """One resolution; the state moves on, and every port's value is returned. ``late`` is the actuation's later state."""
        given = self.request(who, action, case, params, **world)  # type: ignore[arg-type]
        self.x, v = self.ev.resolve(self.x, given, late=late)
        self.resolutions.append((given["request"]["draft"], v))
        return v

    def rows(self, who: str) -> components.Rows:
        """The actor's listing on the state as it stands: its role's rows (the resolution is not taken)."""
        return listing.evaluate(self.binding, self.x, f"tok-{who}")


# Reading a resolution.


def decision(v: Mapping[str, object]) -> object:
    return v["decide.decision"]


def permissible(v: Mapping[str, object]) -> bool:
    return isinstance(v["decide.decision"], ex.Permissible)


def refusals(v: Mapping[str, object]) -> tuple[tuple[str, tuple[str, ...], tuple[str, ...]], ...]:
    """The refusals of a resolution's decision as (check, kinds, names); empty on a permissible decision."""
    d = v["decide.decision"]
    return d.refusals if isinstance(d, ex.Refusal) else ()


def actuated(v: Mapping[str, object]) -> str | None:
    """The kind of actuate's move result (``actuated``, ``no write``, ``stale``, ...), none when nothing reached actuate."""
    out = v["actuate.move_result"]
    return out and out.kind


def event_kinds(v: Mapping[str, object]) -> list[str]:
    return [e.kind for e in v["raise events.events"]]


def untoken(value: object) -> object:
    """A value with every record token zeroed: what is left is a source's representation-free content."""
    if isinstance(value, ex.Read):
        return replace(value, token=0)
    if isinstance(
        value, ex.Entry
    ):  # the hash and id cover the tokens in the payload, so they follow them
        return (replace(value.env, id="", hash=""), untoken(value.payload))
    if is_dataclass(value) and not isinstance(value, type):
        return replace(
            value, **{f.name: untoken(getattr(value, f.name)) for f in fields(value) if f.init}
        )
    if isinstance(value, dict):
        out = {}
        for k, x in value.items():
            if k == "tokens":
                out[k] = dict.fromkeys(x, 0)
            elif (
                isinstance(k, tuple)
                and isinstance(x, tuple)
                and len(x) == 2
                and isinstance(x[1], int)
            ):
                out[k] = (untoken(x[0]), 0)  # a world's (value, token)
            else:
                out[k] = untoken(x)
        return out
    if isinstance(value, tuple):
        return tuple(untoken(x) for x in value)
    return value


# The matrix: which columns a case exercises, and how big an example's declarations are.


def covers(*columns: str) -> Callable:
    """Name the matrix columns (of the design's ``matrix:`` block) the decorated case exercises."""

    def mark(fn: Callable) -> Callable:
        fn.covers = frozenset(columns)  # type: ignore[attr-defined]
        return fn

    return mark


def declaration_lines(path: Path) -> int:
    """The lines of an example module's declarations: its game function and conditions and maps (design 5.1).

    Counted are the physical lines of code of every top-level statement of the module that is not an import, not
    the module's docstring and not ``board`` (the rig's slots), leaving out blank lines, comments, and the
    docstrings of functions and of constants (a string expression statement). A file that holds its declarations
    among test code (EX-7's) marks them with the comment lines ``# declarations`` and ``# end declarations``, and
    only the lines between are counted.
    """
    source = path.read_text()
    lines = source.splitlines()
    skip: set[int] = set()
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Expr)
            and isinstance(node.value, ast.Constant)
            and isinstance(node.value.value, str)
        ):
            skip.update(range(node.lineno, node.end_lineno + 1))
    first, last = 1, len(lines)
    marks = {text.strip(): n for n, text in enumerate(lines, 1) if text.strip().startswith("# ")}
    if "# declarations" in marks:
        first, last = marks["# declarations"], marks["# end declarations"]
    counted: set[int] = set()
    for node in tree.body:
        if isinstance(node, ast.Import | ast.ImportFrom) or (
            isinstance(node, ast.FunctionDef) and node.name == "board"
        ):
            continue
        counted.update(n for n in range(node.lineno, node.end_lineno + 1) if first < n < last)
    code = {
        n
        for n in counted - skip
        if lines[n - 1].strip() and not lines[n - 1].strip().startswith("#")
    }
    return len(code)


def declared_shape(decl: GameDeclaration) -> dict[str, int]:
    """The stages, actions and roles a game declares, by introspection (the design's bound of 5.1)."""
    stages = {
        s if isinstance(s, str) else s[0] for a in decl.actions for s in a.at if s is not None
    }
    roles: set[str] = set()
    if decl.roles is not None:
        roles = {role for role, _, _ in decl.roles.grants} - {"none"}
        roles |= {r for rs in (decl.roles.mu or {}).values() for r in rs}
    return {"stages": len(stages), "actions": len(decl.actions), "roles": len(roles)}


# Entries made under the versions in force (CT-CM-1).


@dataclass
class VersionedStore(Store):
    """:class:`Store` whose entries carry the declarations' versions in force: a mapping a case may change between resolutions.

    A run takes it in place of the kit's store when a case sets ``kit.Store`` to it (``monkeypatch.setattr``); the
    kit's own :class:`Store` is untouched. Each entry is made with a copy of ``versions`` as they stand then.
    """

    versions: dict[str, str] = field(default_factory=dict)

    def persist(self, i: Mapping[str, object]) -> dict:
        made = tuple(ex.entry(e, versions=dict(self.versions)) for e in i["events"])
        self.entries.extend(made)
        return {"entries": made}

    def pipeline(self, i: Mapping[str, object]) -> dict:
        out = []
        for e, payload, stores in i["payloads"]:
            out.append(z := ex.entry(e, payload, versions=dict(self.versions)))
            for name in stores:
                self.logs.setdefault(name, []).append(z)
        return {"entries": tuple(out)}


# A store that declines every append (CT-CU-1).


@dataclass
class DecliningStore(Store):
    """:class:`Store` that declines every append: it keeps nothing, and gives back no entries, as the spec can say it.

    ``declined`` counts the events it was asked to append. The spec's ``Entries`` port holds persisted entries alone
    (``functional.base.CONFORMS``), so a decline is an empty tuple here; the append's outcome naming the store is a
    value the phase-4 code adds. A run takes it in place of the kit's store when a case sets ``kit.Store`` to it.
    """

    declined: int = 0

    def persist(self, i: Mapping[str, object]) -> dict:
        self.declined += len(i["events"])
        return {"entries": ()}

    def pipeline(self, i: Mapping[str, object]) -> dict:
        self.declined += len(i["payloads"])
        return {"entries": ()}

"""A generic evaluator of one resolution and of a trajectory (WP14c, D-5): a binding whose fills are callables.

Each fill takes a mapping from its block's input port names to values and returns a mapping from its
output port names to values. A null-filled block gives its constant, which a caller's table reads from
the null filling's words; the abstract blocks take the base's fills, also the caller's. A
BoundaryAction is not evaluated: its outputs are the resolution's inputs. The blocks run in topological order
of the resolution's wires. The wires across resolutions carry the state, a mapping from each loop's name to the
value its source port gave, into the next resolution. An input whose wire left with a null coupling is not
passed: the block's map is constant in it. Every value is checked against its port's type by a
predicate per type, the nearest in the type's lineage.
"""

from __future__ import annotations

import graphlib
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field
from types import MappingProxyType

from functional.model import (
    Binding,
    DataType,
    DeclarationError,
    Resolution,
    Role,
    SpecError,
    Tier,
    Wire,
    WrongTierError,
    lineage,
)

Fill = Callable[[Mapping[str, object]], Mapping[str, object]]
"""A block's fill at run time: input port names to values, to output port names to values."""


class EvaluationError(SpecError):
    """A binding cannot be evaluated, or a value met during a resolution is not its port's."""


class MissingFillError(EvaluationError):
    """A block to evaluate has no callable fill, or a null filling's words have no value."""


class WrongPortError(EvaluationError):
    """A fill, a resolution's inputs or a state names other ports than those declared."""


class ValueTypeError(EvaluationError, TypeError):
    """A value does not conform to its port's type."""


class ByPort(dict):
    """A null filling's value per output port, for a folded block with several output ports.

    A plain mapping is one value for every port, since a value may itself be a mapping.
    """


@dataclass(frozen=True)
class Run:
    """A trajectory ``x_0, ..., x_N`` and, for each resolution, its outputs by ``"block.port"``."""

    trajectory: tuple[Mapping[str, object], ...]
    outputs: tuple[Mapping[str, object], ...]


class Base(dict):
    """The base's fills of the abstract blocks, with the wrappers it puts around other blocks' fills.

    A caller that hands the evaluator the base hands it the guarantees too: ``around`` is carried with the fills.
    A copy made by ``|``, :meth:`copy`, :meth:`but` or ``Base(b)`` keeps it; ``dict(b)`` and ``{**b}`` give a
    plain dict, which does not.
    """

    def __init__(
        self, fills: Mapping[str, Fill], around: Mapping[str, Callable[[Fill], Fill]] | None = None
    ):
        super().__init__(fills)
        self.around = dict(getattr(fills, "around", {}) if around is None else around)

    def __or__(self, other: Mapping[str, Fill]) -> Base:  # type: ignore[override]
        return Base({**self, **other}, self.around)

    def copy(self) -> Base:  # type: ignore[override]
        """A copy that keeps the wrappers."""
        return Base(self, self.around)

    def but(self, **fills: Fill) -> Base:
        """The same base with some fills replaced; the wrappers stay."""
        return Base({**self, **fills}, self.around)


@dataclass(frozen=True, eq=False)
class Evaluator:
    """One binding, checked once for evaluation, then evaluated one resolution at a time.

    Parameters
    ----------
    binding
        The game's filling and the rig's binding; its reduced resolution is what runs.
    base
        The fills of the abstract blocks, by block name; a :class:`Base` brings its wrappers.
    constants
        The value of each null filling, by its words (:attr:`NullFill.constant`): one value for
        every output port, or a :class:`ByPort` giving one per port.
    conforms
        A predicate per data type; a value conforms to a port when the predicate of the nearest type
        in the port type's lineage holds.
    around
        A wrapper per block, by block name: the fill that runs is the wrapper applied to the fill given
        (the game's, the rig's or the base's), so that what the base guarantees of a block does not depend
        on the filling it is given.

    Raises
    ------
    DeclarationError, WrongTierError
        If ``base`` names a block the resolution lacks, or one that is not abstract.
    MissingFillError
        If a block to evaluate has no callable fill, or a constant fed to one has no value.
    EvaluationError
        If a type the resolution carries has no predicate, or one loop's cross wires leave two ports.
    """

    binding: Binding
    base: Mapping[str, Fill] = field(default_factory=dict)
    constants: Mapping[str, object] = field(default_factory=dict)
    conforms: Mapping[type[DataType], Callable[[object], bool]] = field(default_factory=dict)
    around: Mapping[str, Callable[[Fill], Fill]] = field(default_factory=dict)
    reduced: Resolution = field(init=False)
    """The reduced resolution that runs."""
    order: tuple[str, ...] = field(init=False)
    """Its blocks in topological order of its wires."""
    outputs: tuple[str, ...] = field(init=False)
    """The resolution's outputs: the ControlActions' output ports that feed no wire of the base resolution."""
    _fills: dict[str, object] = field(init=False, repr=False)
    _feeds: dict[str, list[tuple[str, str, object]]] = field(init=False, repr=False)
    _carries: dict[str, str] = field(init=False, repr=False)

    def __post_init__(self) -> None:
        full, resolution = self.binding.filling.base, self.binding.reduce()
        by_name = {b.name: b for b in full.blocks}
        for name in self.base:
            if name not in by_name:
                raise DeclarationError(f"base: resolution {full.name!r} has no block {name!r}")
            if (t := by_name[name].tier) is not Tier.ABSTRACT:
                raise WrongTierError(f"base: block {name!r} is {t}, not abstract")
        given = {**self.binding.filling.fills, **self.binding.binds, **self.base}
        for name, wrap in {**getattr(self.base, "around", {}), **self.around}.items():
            if name not in by_name:
                raise DeclarationError(f"around: resolution {full.name!r} has no block {name!r}")
            if callable(given.get(name)):
                given[name] = wrap(given[name])
        off, kept = self.binding.filling.off, {*resolution.wires, *resolution.cross}
        blocks = {b.name: b for b in resolution.blocks}
        for b in resolution.blocks:
            if b.role is not Role.BOUNDARY and not callable(given.get(b.name)):
                tier = "the base's" if b.tier is Tier.ABSTRACT else f"its {b.tier}"
                raise MissingFillError(f"block {b.name!r} has no callable fill ({tier} slot)")
        feeds: dict[str, list[tuple[str, str, object]]] = {n: [] for n in blocks}
        types = {p.type for b in resolution.blocks for p in (*b.inputs, *b.outputs)}
        for w in (*full.wires, *full.cross):
            if w.target.name not in blocks:
                continue
            if w in kept:
                how = ("carry", w.name) if w in resolution.cross else ("wire", _source(w))
                feeds[w.target.name].append((w.target_port, *how))
            elif not w.leaves_with & off and w.source.name in self.binding.folded:
                value = self._constant(w, given[w.source.name].constant)
                feeds[w.target.name].append((w.target_port, "fixed", value))
        carries: dict[str, str] = {}
        for w in resolution.cross:
            if carries.setdefault(w.name, _source(w)) != _source(w):
                raise EvaluationError(f"loop {w.name!r} leaves two ports")
            types.add(w.source_type)
        for t in types:
            self._predicate(t)
        sorter = graphlib.TopologicalSorter(
            {
                b.name: [w.source.name for w in resolution.wires if w.target is b]
                for b in resolution.blocks
            }
        )
        fed = {_source(w) for w in (*full.wires, *full.cross)}
        outputs = [
            f"{b.name}.{p.name}"
            for b in resolution.blocks
            if b.role is Role.CONTROL
            for p in b.outputs
            if f"{b.name}.{p.name}" not in fed
        ]
        made = {
            "reduced": resolution,
            "order": tuple(sorter.static_order()),
            "outputs": tuple(outputs),
        }
        made |= {"_fills": given, "_feeds": feeds, "_carries": carries}
        for name, value in made.items():
            object.__setattr__(self, name, value)

    def _constant(self, w: Wire, words: str) -> object:
        """The value a null filling gives on the wire's source port: one value, or one per port."""
        if words not in self.constants:
            raise MissingFillError(f"{w.source.name!r}: null filling {words!r} has no value")
        value = self.constants[words]
        if isinstance(value, ByPort):
            extra = set(value) - {p.name for p in w.source.outputs}
            if extra:
                raise WrongPortError(
                    f"{w.source.name!r}: null filling {words!r} names {sorted(extra)}"
                )
            if w.source_port not in value:
                raise MissingFillError(f"{_source(w)}: null filling {words!r} has no value")
            value = value[w.source_port]
        self._conform(_source(w), value, w.source_type)
        return value

    def _predicate(self, t: type[DataType]) -> Callable[[object], bool]:
        for c in lineage(t):
            if c in self.conforms:
                return self.conforms[c]
        raise EvaluationError(f"data type {t.__name__} has no predicate")

    def _conform(self, where: str, value: object, t: type[DataType]) -> None:
        if not self._predicate(t)(value):
            raise ValueTypeError(f"{where}: {value!r} is not a {t.__name__}")

    def _exact(self, who: str, given: object, ports: Mapping[str, type[DataType]]) -> None:
        if not isinstance(given, Mapping) or set(given) != set(ports):
            have = sorted(map(str, given)) if isinstance(given, Mapping) else given
            raise WrongPortError(f"{who}: gives {have!r}, its ports are {sorted(ports)}")
        for name, t in ports.items():
            self._conform(f"{who}.{name}", given[name], t)

    def resolve(
        self,
        x: Mapping[str, object],
        inputs: Mapping[str, Mapping[str, object]],
        late: Mapping[str, object] | None = None,
    ) -> tuple[dict[str, object], dict[str, object]]:
        """Evaluate one resolution.

        Parameters
        ----------
        x
            The state carried in, by loop name.
        inputs
            Each BoundaryAction's outputs, by block name and then port name.
        late
            A later state, read by the Mechanisms' inputs across resolutions in place of ``x``: a run in
            which the Policy-role blocks read one state and the actuation meets a later one. By
            default ``x``. Every other block reads ``x``, so a loop whose source is not a
            Mechanism takes its next value from ``x``.

        Returns
        -------
        tuple
            The next state, by loop name, and every port's value, by ``"block.port"``.
        """
        late = x if late is None else late
        for what, state in (("state", x), ("late state", late)):
            self._exact(what, state, {w.name: w.source_type for w in self.reduced.cross})
        boundary = {b.name for b in self.reduced.blocks if b.role is Role.BOUNDARY}
        if not isinstance(inputs, Mapping) or set(inputs) != boundary:
            raise WrongPortError(f"inputs: the resolution's inputs are {sorted(boundary)}")
        blocks, values = {b.name: b for b in self.reduced.blocks}, {}
        for name in self.order:
            b = blocks[name]
            if b.role is Role.BOUNDARY:
                out = inputs[name]
            else:
                held, args = late if b.role is Role.MECHANISM else x, {}
                for port, kind, ref in self._feeds[name]:
                    if kind == "wire":
                        args[port] = values[ref]
                    elif kind == "carry":
                        args[port] = held[ref]
                    else:
                        args[port] = ref
                out = self._fills[name](MappingProxyType(args))
            self._exact(name, out, {p.name: p.type for p in b.outputs})
            values |= {f"{name}.{p}": v for p, v in out.items()}
        return {n: values[src] for n, src in self._carries.items()}, values


def _source(w: Wire) -> str:
    return f"{w.source.name}.{w.source_port}"


def run(
    binding: Binding,
    x0: Mapping[str, object],
    inputs: Iterable[Mapping[str, Mapping[str, object]]],
    *,
    base: Mapping[str, Fill] | None = None,
    constants: Mapping[str, object] | None = None,
    conforms: Mapping[type[DataType], Callable[[object], bool]] | None = None,
) -> Run:
    """Evaluate a binding over a sequence of resolution inputs.

    Parameters
    ----------
    binding
        The binding to run.
    x0
        The initial state, by loop name.
    inputs
        Each resolution's BoundaryAction outputs, as :meth:`Evaluator.resolve` takes them.
    base, constants, conforms
        As :class:`Evaluator` takes them; each empty by default.

    Returns
    -------
    Run
        The trajectory, ``x0`` first, and each resolution's outputs: the ControlActions' output ports that
        feed no wire of the base resolution, where their blocks are in the reduced resolution.
    """
    evaluator = Evaluator(
        binding,
        {} if base is None else base,
        {} if constants is None else constants,
        {} if conforms is None else conforms,
    )
    trajectory, outputs = [dict(x0)], []
    for given in inputs:
        x, values = evaluator.resolve(trajectory[-1], given)
        trajectory.append(x)
        outputs.append({k: values[k] for k in evaluator.outputs})
    return Run(tuple(trajectory), tuple(outputs))

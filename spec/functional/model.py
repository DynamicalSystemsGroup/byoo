"""The framework of the executable specification (WP14c, D-5): typed blocks, wires, tiers and resolutions.

Every check runs when an object is built, so an ill-formed specification cannot be constructed: a
mistyped wire (R-4), a wrong or missing fill or a type of too low a tier (R-5), and a cycle inside a
resolution or an undeclared wire across resolutions (R-6) each raise a :class:`SpecError`. A binding reduces the resolution
for its game and rig (:meth:`Binding.reduce`), and refuses an input left unfed.
"""

from __future__ import annotations

import graphlib
from collections.abc import Callable, Collection, Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from types import MappingProxyType
from typing import ClassVar, Literal


class SpecError(Exception):
    """Base of every error the framework raises."""


class DeclarationError(SpecError):
    """A type, port, block or resolution is ill-declared, or a name refers to nothing."""


class WireTypeError(SpecError, TypeError):
    """A wire's source type does not conform to its target type."""


class UnfilledSlotError(SpecError):
    """A filling or binding leaves a required slot empty."""


class WrongTierError(SpecError):
    """A filling or binding supplies a slot of another tier, or a block uses a lower-tier type."""


class NullFeedError(SpecError):
    """A null block's output feeds a block that is not null."""


class UnfedInputError(SpecError):
    """A reduced resolution leaves a block's input fed by no wire and folded to no constant."""


class NullPartError(SpecError):
    """A slot is null-filled or dropped while its owner is present, or filled while it is null."""


class CycleError(SpecError):
    """The wires inside one resolution form a cycle."""


class UndeclaredCrossWireError(SpecError):
    """The name of a wire across resolutions is not among those the resolution declares."""


class Tier(StrEnum):
    """Who supplies a type or block: the base for every game, a game, or a rig."""

    ABSTRACT = "abstract"
    CONCRETE = "concrete"
    BOUND = "bound"

    @property
    def rank(self) -> int:
        """2 for abstract, 1 for concrete, 0 for bound: a block may use types of its rank or higher."""
        return {"abstract": 2, "concrete": 1, "bound": 0}[self.value]


class DataType:
    """Base of every type carried on a wire, named by its class, with a tier (abstract by default).

    Types are nominal: a source conforms to a target only if its class is the target's or a subclass.
    A name must be a Python identifier, so that gds-core reads it as one token.
    """

    tier: ClassVar[Tier] = Tier.ABSTRACT

    def __init_subclass__(cls, **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        if not cls.__name__.isidentifier():
            raise DeclarationError(f"data type name {cls.__name__!r} is not an identifier")
        if not isinstance(cls.tier, Tier):
            raise DeclarationError(f"data type {cls.__name__}: tier {cls.tier!r} is not a Tier")


def lineage(t: type[DataType]) -> list[type[DataType]]:
    """A data type and its supertypes, nearest first, ``DataType`` itself left out."""
    return [c for c in t.__mro__ if issubclass(c, DataType) and c is not DataType]


def _duplicates(names: list[str]) -> list[str]:
    return sorted({n for n in names if names.count(n) > 1})


class Role(StrEnum):
    """A block's role in the GDS decomposition, named as gds-core names its classes."""

    BOUNDARY = "BoundaryAction"
    POLICY = "Policy"
    MECHANISM = "Mechanism"
    CONTROL = "ControlAction"


@dataclass(frozen=True)
class Port:
    """A named, typed connection point of a block. A port takes its block's tier."""

    name: str
    type: type[DataType]

    def __post_init__(self) -> None:
        if not (isinstance(self.type, type) and issubclass(self.type, DataType)):
            raise DeclarationError(f"port {self.name!r}: {self.type!r} is not a DataType")


@dataclass(frozen=True, eq=False)
class Block:
    """A computation slot: its GDS role, its tier, its typed ports and the requirements it traces to.

    A port's type must be of the block's tier or higher: an abstract block uses only abstract types.
    A nullable block is dropped when a game or rig leaves it null. A null-filling block stays, and
    takes a :class:`NullFill` when its part is null. Only concrete and bound blocks can be either, and
    none both. Either may name its ``owner``, a part (``"metric"``) or a coupling declaration
    (``"C-K4:rule"``): it is then null exactly when its owner is. Only a BoundaryAction carries the
    disturbance tag. ``around`` is a wrapper the declaration puts around whatever fill the block is given, so
    what a resolution guarantees of a block does not depend on its filling or on the evaluator's arguments.
    Blocks compare by identity.
    """

    name: str
    role: Role
    tier: Tier
    inputs: tuple[Port, ...] = ()
    outputs: tuple[Port, ...] = ()
    trace: tuple[str, ...] = ()
    nullable: bool = False
    null_filling: bool = False
    disturbance: bool = False
    owner: str | None = None
    around: Callable[[Callable], Callable] | None = field(default=None, repr=False)

    def __post_init__(self) -> None:
        for side, ports in (("input", self.inputs), ("output", self.outputs)):
            if dup := _duplicates([p.name for p in ports]):
                raise DeclarationError(f"block {self.name!r}: two {side} ports named {dup[0]!r}")
        for p in (*self.inputs, *self.outputs):
            if p.type.tier.rank < self.tier.rank:
                raise WrongTierError(
                    f"block {self.name!r} is {self.tier}; port {p.name!r} has {p.type.tier} type "
                    f"{p.type.__name__}"
                )
        if self.role is Role.BOUNDARY and self.inputs:
            raise DeclarationError(f"block {self.name!r}: a BoundaryAction has no inputs")
        if (self.nullable or self.null_filling) and self.tier is Tier.ABSTRACT:
            raise DeclarationError(
                f"block {self.name!r}: an abstract block cannot be nullable or null-filled"
            )
        if self.nullable and self.null_filling:
            raise DeclarationError(f"block {self.name!r}: a dropped block takes no null filling")
        if self.owner and not (self.nullable or self.null_filling):
            raise DeclarationError(f"block {self.name!r}: a block that is never null has no owner")
        if self.disturbance and self.role is not Role.BOUNDARY:
            raise DeclarationError(f"block {self.name!r}: only a BoundaryAction is a disturbance")

    def port(self, side: Literal["input", "output"], name: str) -> Port:
        """Look up a port.

        Parameters
        ----------
        side
            ``"input"`` or ``"output"``.
        name
            The port's name.

        Returns
        -------
        Port
            The port of that name on that side.

        Raises
        ------
        DeclarationError
            If the block has no such port.
        """
        for p in self.inputs if side == "input" else self.outputs:
            if p.name == name:
                return p
        raise DeclarationError(f"block {self.name!r} has no {side} port {name!r}")


def _with_coupling(name: str | None) -> frozenset[str]:
    """A coupling declaration with its coupling: ``"C-K4:rule"`` gives it and ``"C-K4"``."""
    return frozenset() if name is None else frozenset({name, name.split(":")[0]})


@dataclass(frozen=True)
class Wire:
    """A data flow from one block's output port to another's input port, type-checked when built.

    A wire with a ``coupling`` (``"C-K2"``, or a declaration of one, ``"C-K4:rule"``) exists only while a
    game leaves that coupling and that declaration non-null.
    """

    source: Block
    source_port: str
    target: Block
    target_port: str
    coupling: str | None = field(default=None, kw_only=True)

    @property
    def leaves_with(self) -> frozenset[str]:
        """The names whose nulling removes the wire: its coupling declaration and that coupling."""
        return _with_coupling(self.coupling)

    def __post_init__(self) -> None:
        a, b = self.source_type, self.target_type
        if not issubclass(a, b):
            raise WireTypeError(
                f"{self.source.name}.{self.source_port}: {a.__name__} -> "
                f"{self.target.name}.{self.target_port}: {b.__name__}"
            )

    @property
    def source_type(self) -> type[DataType]:
        """The type the source port emits."""
        return self.source.port("output", self.source_port).type

    @property
    def target_type(self) -> type[DataType]:
        """The type the target port accepts."""
        return self.target.port("input", self.target_port).type


@dataclass(frozen=True)
class CrossWire(Wire):
    """A named wire from a block's output in one resolution to a block's input in the next."""

    name: str = field(kw_only=True)


@dataclass(frozen=True)
class Resolution:
    """One state update: blocks, the wires between them, and the wires across resolutions it declares.

    Each input port is fed by at most one wire, a wire across resolutions included. Inside a resolution the wires
    must be acyclic. Only wires across resolutions may close a loop, and each must be
    named in ``declared``; with every resolution acyclic, the unrolled trajectory is acyclic too.
    ``couplings`` names each coupling with the two parts it joins; a wire's coupling and a block's
    owner must name one of them, or a part.
    """

    name: str
    blocks: tuple[Block, ...]
    wires: tuple[Wire, ...] = ()
    cross: tuple[CrossWire, ...] = ()
    declared: Collection[str] = frozenset()
    couplings: Mapping[str, tuple[str, str]] = field(default_factory=dict, hash=False)

    def __post_init__(self) -> None:
        if isinstance(self.declared, str):
            raise DeclarationError(
                f"resolution {self.name!r}: declared must be a collection of names"
            )
        object.__setattr__(self, "declared", frozenset(self.declared))
        object.__setattr__(self, "couplings", MappingProxyType(dict(self.couplings)))
        parts = {p for pair in self.couplings.values() for p in pair}
        named = [w.coupling for w in (*self.wires, *self.cross)] + [b.owner for b in self.blocks]
        for name in filter(None, named):
            if name.split(":")[0] not in {*self.couplings, *parts}:
                raise DeclarationError(f"resolution {self.name!r} declares no coupling {name!r}")
        if not self.blocks:
            raise DeclarationError(f"resolution {self.name!r} has no blocks")
        if dup := _duplicates([b.name for b in self.blocks]):
            raise DeclarationError(f"resolution {self.name!r}: two blocks named {dup[0]!r}")
        for w in self.cross:
            if not isinstance(w, CrossWire):
                where = f"{w.source.name}.{w.source_port} -> {w.target.name}.{w.target_port}"
                raise DeclarationError(f"resolution {self.name!r}: {where} is not a CrossWire")
        for w in (*self.wires, *self.cross):
            for b in (w.source, w.target):
                if not any(b is s for s in self.blocks):
                    raise DeclarationError(f"{b.name!r} is not a block of resolution {self.name!r}")
        fed = [(id(w.target), w.target.name, w.target_port) for w in (*self.wires, *self.cross)]
        for key in fed:
            if fed.count(key) > 1:
                raise DeclarationError(
                    f"resolution {self.name!r}: two wires feed {key[1]}.{key[2]}"
                )
        if undeclared := [c.name for c in self.cross if c.name not in self.declared]:
            raise UndeclaredCrossWireError(f"resolution {self.name!r}: undeclared {undeclared}")
        before = {b.name: [w.source.name for w in self.wires if w.target is b] for b in self.blocks}
        try:
            graphlib.TopologicalSorter(before).prepare()
        except graphlib.CycleError as e:
            raise CycleError(
                f"resolution {self.name!r}: " + " -> ".join(reversed(e.args[1]))
            ) from None

    def of_tier(self, tier: Tier) -> list[Block]:
        """The blocks of a tier, in resolution order."""
        return [b for b in self.blocks if b.tier is tier]


@dataclass(frozen=True)
class NullFill:
    """The null filling of one slot: the part's empty declarations, under which the block is constant.

    Parameters
    ----------
    constant
        What the block then outputs, in words.
    """

    constant: str


def _supply(
    resolution: Resolution, who: str, given: Mapping[str, object], tier: Tier
) -> frozenset[str]:
    """Check a filling or binding and return the names of the slots it leaves null."""
    by_name = {b.name: b for b in resolution.blocks}
    for name in given:
        if name not in by_name:
            raise DeclarationError(f"{who!r}: resolution {resolution.name!r} has no block {name!r}")
        if (t := by_name[name].tier) is not tier:
            raise WrongTierError(f"{who!r}: block {name!r} is {t}, not {tier}")
        if isinstance(given[name], NullFill) and not by_name[name].null_filling:
            raise DeclarationError(f"{who!r}: block {name!r} cannot take a null filling")
    nulls = frozenset(b.name for b in resolution.of_tier(tier) if given.get(b.name) is None)
    for name in sorted(nulls):
        if not by_name[name].nullable:
            raise UnfilledSlotError(f"{who!r} leaves {tier} slot {name!r} empty")
    return nulls


def _owned(
    resolution: Resolution, who: str, given: Mapping[str, object], off: frozenset[str], tier: Tier
) -> None:
    """Refuse an owned slot that is null while its owner is present, or filled while it is null."""
    for b in resolution.of_tier(tier):
        null = given.get(b.name) is None or isinstance(given[b.name], NullFill)
        if b.owner and null != bool(_with_coupling(b.owner) & off):
            state = ("null", "present") if null else ("filled", "null")
            raise NullPartError(
                f"{who!r}: {b.name!r} is {state[0]}, its owner {b.owner!r} {state[1]}"
            )


def _no_null_feeds(
    resolution: Resolution, who: str, nulls: frozenset[str], decided: set[Tier]
) -> None:
    """Refuse a wire from a null block into a block that is not null, once the target is decided."""
    for w in (*resolution.wires, *resolution.cross):
        if w.source.name in nulls and w.target.name not in nulls and w.target.tier in decided:
            raise NullFeedError(f"{who!r}: null {w.source.name!r} feeds {w.target.name!r}")


@dataclass(frozen=True)
class Filling:
    """A concrete game's filling of a base resolution: every concrete slot filled, nothing else.

    A nullable slot may be left out or given ``None``: the null part, dropped. A null part must not feed
    an abstract or concrete block that is not null; feeds into bound blocks are checked by the binding.
    A null-filling slot given a :class:`NullFill` is folded to its constant. The game names its null
    parts and null couplings (or coupling declarations) from the resolution's; a coupling that touches a null
    part is null too. The wires of a null coupling leave the resolution, and an owned slot is null exactly
    when its owner is.
    """

    base: Resolution
    by: str
    fills: Mapping[str, object]
    null_parts: Collection[str] = frozenset()
    null_couplings: Collection[str] = frozenset()
    nulls: frozenset[str] = field(init=False, default=frozenset())
    """The concrete slots this game leaves null."""
    folded: frozenset[str] = field(init=False, default=frozenset())
    """The concrete slots this game null-fills."""
    off: frozenset[str] = field(init=False, default=frozenset())
    """The null parts and couplings, with every coupling that touches a null part."""

    def __post_init__(self) -> None:
        object.__setattr__(self, "fills", MappingProxyType(dict(self.fills)))
        base, by, couplings = self.base, self.by, self.base.couplings
        if isinstance(self.null_parts, str) or isinstance(self.null_couplings, str):
            raise DeclarationError(f"{by!r}: null parts and couplings must be collections of names")
        named = [w.coupling for w in (*base.wires, *base.cross)] + [b.owner for b in base.blocks]
        names = {*couplings, *(n for n in named if n and n.split(":")[0] in couplings)}
        parts, cut = {p for pair in couplings.values() for p in pair}, set(self.null_couplings)
        for given, known, what in ((self.null_parts, parts, "part"), (cut, names, "coupling")):
            if unknown := sorted(set(given) - known):
                raise DeclarationError(
                    f"{by!r}: resolution {base.name!r} has no {what} {unknown[0]!r}"
                )
        touched = {c for c, pair in couplings.items() if set(pair) & set(self.null_parts)}
        off = frozenset({*self.null_parts, *cut, *touched})
        nulls = _supply(base, by, self.fills, Tier.CONCRETE)
        _owned(base, by, self.fills, off, Tier.CONCRETE)
        _no_null_feeds(base, by, nulls, {Tier.ABSTRACT, Tier.CONCRETE})
        object.__setattr__(self, "nulls", nulls)
        object.__setattr__(self, "folded", _folded(self.fills))
        object.__setattr__(self, "off", off)


@dataclass(frozen=True)
class Binding:
    """One rig's binding of a game's filling: every bound slot bound, nothing else.

    No null part, the game's or the rig's, may feed a block that is not null.
    """

    filling: Filling
    by: str
    binds: Mapping[str, object]
    nulls: frozenset[str] = field(init=False, default=frozenset())
    """The slots the game and the rig leave null: the dropped blocks."""
    folded: frozenset[str] = field(init=False, default=frozenset())
    """The slots the game and the rig null-fill."""

    def __post_init__(self) -> None:
        object.__setattr__(self, "binds", MappingProxyType(dict(self.binds)))
        nulls = self.filling.nulls | _supply(self.filling.base, self.by, self.binds, Tier.BOUND)
        _owned(self.filling.base, self.by, self.binds, self.filling.off, Tier.BOUND)
        _no_null_feeds(self.filling.base, self.by, nulls, set(Tier))
        object.__setattr__(self, "nulls", nulls)
        object.__setattr__(self, "folded", self.filling.folded | _folded(self.binds))

    def reduce(self) -> Resolution:
        """The reduced resolution: dropped and null-filled blocks out, with their wires and null couplings'.

        Returns
        -------
        Resolution
            The base resolution without the dropped and the folded blocks, the wires into or out of them,
            and the wires of null couplings.

        Raises
        ------
        UnfedInputError
            If a remaining block's input is fed by no remaining wire, no null coupling's wire and no
            folded block: it is then neither fed nor constant.
        """
        base, gone, off = self.filling.base, self.nulls | self.folded, self.filling.off
        every = (*base.wires, *base.cross)
        kept = [
            w
            for w in every
            if not w.leaves_with & off and not {w.source.name, w.target.name} & gone
        ]
        blocks = tuple(b for b in base.blocks if b.name not in gone)
        for b in blocks:
            for p in b.inputs:
                into = [w for w in every if w.target is b and w.target_port == p.name]
                if not any(
                    w in kept or w.leaves_with & off or w.source.name in self.folded for w in into
                ):
                    raise UnfedInputError(f"{self.by!r}: {b.name}.{p.name} is fed by nothing")
        inside = tuple(w for w in kept if not isinstance(w, CrossWire))
        cross = tuple(w for w in kept if isinstance(w, CrossWire))
        return Resolution(
            f"{base.name} reduced", blocks, inside, cross, base.declared, base.couplings
        )


def _folded(given: Mapping[str, object]) -> frozenset[str]:
    return frozenset(n for n, v in given.items() if isinstance(v, NullFill))

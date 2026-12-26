"""The framework of the executable specification (WP14c, D-5): typed blocks, wires, tiers and steps.

Every check runs when an object is built, so an ill-formed specification cannot be constructed: a
mistyped wire (R-4), a wrong or missing fill or a type of too low a tier (R-5), and a cycle inside a
step or an undeclared cross-step wire (R-6) each raise a :class:`SpecError`.
"""

from __future__ import annotations

import graphlib
from collections.abc import Collection, Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from types import MappingProxyType
from typing import ClassVar, Literal


class SpecError(Exception):
    """Base of every error the framework raises."""


class DeclarationError(SpecError):
    """A type, port, block or step is ill-declared, or a name refers to nothing."""


class WireTypeError(SpecError, TypeError):
    """A wire's source type does not conform to its target type."""


class UnfilledSlotError(SpecError):
    """A filling or binding leaves a required slot empty."""


class WrongTierError(SpecError):
    """A filling or binding supplies a slot of another tier, or a block uses a lower-tier type."""


class NullFeedError(SpecError):
    """A null block's output feeds a block that is not null."""


class CycleError(SpecError):
    """The wires inside one step form a cycle."""


class UndeclaredCrossWireError(SpecError):
    """A cross-step wire's name is not among those the step declares."""


class Tier(StrEnum):
    """Who supplies a type or block: the base for every class, a class, or an instance."""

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
    A nullable block is a part a class or instance may leave null; only concrete and bound blocks can
    be. Blocks compare by identity.
    """

    name: str
    role: Role
    tier: Tier
    inputs: tuple[Port, ...] = ()
    outputs: tuple[Port, ...] = ()
    trace: tuple[str, ...] = ()
    nullable: bool = False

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
        if self.nullable and self.tier is Tier.ABSTRACT:
            raise DeclarationError(f"block {self.name!r}: an abstract block cannot be nullable")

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


@dataclass(frozen=True)
class Wire:
    """A data flow from one block's output port to another's input port, type-checked when built."""

    source: Block
    source_port: str
    target: Block
    target_port: str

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
    """A named wire from a block's output in one step to a block's input in the next."""

    name: str = field(kw_only=True)


@dataclass(frozen=True)
class Step:
    """One state update: blocks, the wires between them, and the cross-step wires it declares.

    Each input port is fed by at most one wire, a cross-step wire included. Inside a step the wires
    must be acyclic. Only cross-step wires may close a loop, and each must be
    named in ``declared``; with every step acyclic, the unrolled trajectory is acyclic too.
    """

    name: str
    blocks: tuple[Block, ...]
    wires: tuple[Wire, ...] = ()
    cross: tuple[CrossWire, ...] = ()
    declared: Collection[str] = frozenset()

    def __post_init__(self) -> None:
        if isinstance(self.declared, str):
            raise DeclarationError(f"step {self.name!r}: declared must be a collection of names")
        object.__setattr__(self, "declared", frozenset(self.declared))
        if not self.blocks:
            raise DeclarationError(f"step {self.name!r} has no blocks")
        if dup := _duplicates([b.name for b in self.blocks]):
            raise DeclarationError(f"step {self.name!r}: two blocks named {dup[0]!r}")
        for w in self.cross:
            if not isinstance(w, CrossWire):
                where = f"{w.source.name}.{w.source_port} -> {w.target.name}.{w.target_port}"
                raise DeclarationError(f"step {self.name!r}: {where} is not a CrossWire")
        for w in (*self.wires, *self.cross):
            for b in (w.source, w.target):
                if not any(b is s for s in self.blocks):
                    raise DeclarationError(f"{b.name!r} is not a block of step {self.name!r}")
        fed = [(id(w.target), w.target.name, w.target_port) for w in (*self.wires, *self.cross)]
        for key in fed:
            if fed.count(key) > 1:
                raise DeclarationError(f"step {self.name!r}: two wires feed {key[1]}.{key[2]}")
        if undeclared := [c.name for c in self.cross if c.name not in self.declared]:
            raise UndeclaredCrossWireError(f"step {self.name!r}: undeclared {undeclared}")
        before = {b.name: [w.source.name for w in self.wires if w.target is b] for b in self.blocks}
        try:
            graphlib.TopologicalSorter(before).prepare()
        except graphlib.CycleError as e:
            raise CycleError(f"step {self.name!r}: " + " -> ".join(reversed(e.args[1]))) from None

    def of_tier(self, tier: Tier) -> list[Block]:
        """The blocks of a tier, in step order."""
        return [b for b in self.blocks if b.tier is tier]


def _supply(step: Step, who: str, given: Mapping[str, object], tier: Tier) -> frozenset[str]:
    """Check a filling or binding and return the names of the slots it leaves null."""
    by_name = {b.name: b for b in step.blocks}
    for name in given:
        if name not in by_name:
            raise DeclarationError(f"{who!r}: step {step.name!r} has no block {name!r}")
        if (t := by_name[name].tier) is not tier:
            raise WrongTierError(f"{who!r}: block {name!r} is {t}, not {tier}")
    nulls = frozenset(b.name for b in step.of_tier(tier) if given.get(b.name) is None)
    for name in sorted(nulls):
        if not by_name[name].nullable:
            raise UnfilledSlotError(f"{who!r} leaves {tier} slot {name!r} empty")
    return nulls


def _no_null_feeds(step: Step, who: str, nulls: frozenset[str], decided: set[Tier]) -> None:
    """Refuse a wire from a null block into a block that is not null, once the target is decided."""
    for w in (*step.wires, *step.cross):
        if w.source.name in nulls and w.target.name not in nulls and w.target.tier in decided:
            raise NullFeedError(f"{who!r}: null {w.source.name!r} feeds {w.target.name!r}")


@dataclass(frozen=True)
class Filling:
    """A concrete class's filling of a base step: every concrete slot filled, nothing else.

    A nullable slot may be left out or given ``None``: the null part. A null part must not feed an
    abstract or concrete block that is not null; feeds into bound blocks are checked by the binding.
    """

    base: Step
    by: str
    fills: Mapping[str, object]
    nulls: frozenset[str] = field(init=False, default=frozenset())
    """The concrete slots this class leaves null."""

    def __post_init__(self) -> None:
        object.__setattr__(self, "fills", MappingProxyType(dict(self.fills)))
        nulls = _supply(self.base, self.by, self.fills, Tier.CONCRETE)
        _no_null_feeds(self.base, self.by, nulls, {Tier.ABSTRACT, Tier.CONCRETE})
        object.__setattr__(self, "nulls", nulls)


@dataclass(frozen=True)
class Binding:
    """One instance's binding of a class's filling: every bound slot bound, nothing else.

    No null part, the class's or the instance's, may feed a block that is not null.
    """

    filling: Filling
    by: str
    binds: Mapping[str, object]

    def __post_init__(self) -> None:
        object.__setattr__(self, "binds", MappingProxyType(dict(self.binds)))
        nulls = self.filling.nulls | _supply(self.filling.base, self.by, self.binds, Tier.BOUND)
        _no_null_feeds(self.filling.base, self.by, nulls, set(Tier))

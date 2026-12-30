"""Faults, drift and departure of the emulated world (WP14d-U9, D-4).

A fault (:class:`Stuck`, :class:`Bias`, :class:`Dropout`, :class:`Noise`) is put on one sensor alone, so the
others keep reading the truth. :func:`drifting` is a seeded dynamics for an emulated world, and :func:`departing` a seeded,
bounded deviation of actuated writes from the declared ones: :func:`support.world.emulated_world` has both on by
default.
"""

from __future__ import annotations

import random
from collections.abc import Callable, Collection, Mapping
from dataclasses import dataclass, field, replace
from typing import Protocol

from functional.base import Read
from logical.declarations import Key

# Ready-made options of the emulated world: drift and departure (D-4).


def _numeric(value: object) -> bool:
    return isinstance(value, int | float) and not isinstance(value, bool)


def drifting(
    rates: Mapping[Key, float] | float = 0.0,
    *,
    noise: float = 0.05,
    seed: int = 0,
    lo: float | None = None,
) -> Callable[[Mapping[Key, object], int], dict[Key, object]]:
    """A dynamics that moves domain values each time the world is advanced: a rate and seeded noise.

    Parameters
    ----------
    rates
        The change per advance of the world by ``(case, variable)``; or one rate for every numeric record held.
    noise
        The standard deviation of a Gaussian added to each moved value, from a generator seeded by ``seed``.
    lo
        A floor the moved value does not go below, none for no floor.

    Returns
    -------
    Callable
        ``dynamics(values, t) -> changes``, for :class:`EmulatedWorld`'s ``dynamics``: the moved values of the records
        that move; a record that is not a number does not move.
    """
    rng = random.Random(seed)

    def dynamics(values: Mapping[Key, object], t: int) -> dict[Key, object]:
        moving = {k: r for k, r in rates.items()} if isinstance(rates, Mapping) else None
        out: dict[Key, object] = {}
        for key, value in values.items():
            if not _numeric(value) or (moving is not None and key not in moving):
                continue
            rate = moving[key] if moving is not None else rates
            moved = value + rate + (rng.gauss(0.0, noise) if noise else 0.0)
            out[key] = moved if lo is None else max(lo, moved)
        return out

    return dynamics


def departing(
    fraction: float = 0.05, *, seed: int = 0, variables: Collection[str] | None = None
) -> Callable[[Key, object, object], object]:
    """A deviation by which an actuated write departs from the declared one by a bounded fraction, seeded.

    A declared number ``v`` actuates as ``v * (1 + e)`` with ``e`` uniform on ``[-fraction, fraction]``; a value
    that is not a number, and a variable outside ``variables`` (when given), actuates as declared. The emulated world calls
    a deviation as ``deviation(key, declared, current)``; this one ignores ``current``, the record's present value.

    Raises
    ------
    ValueError
        For a ``fraction`` that is negative.
    """
    if fraction < 0:
        raise ValueError(f"a departure is a non-negative fraction, not {fraction}")
    rng = random.Random(seed)

    def deviation(key: Key, declared: object, current: object) -> object:
        if not _numeric(declared) or (variables is not None and key[1] not in variables):
            return declared
        return declared * (1.0 + rng.uniform(-fraction, fraction))

    return deviation


# Faults, each on one sensor.


class Fault(Protocol):
    """A fault of one sensor: what it makes of a record it read, or none for no read.

    A fault must be deep-copyable: a listing reads through a copy of each sensor, fault state included, so that
    it changes no state (:meth:`support.world.Sensor.apart` refuses a fault that cannot be copied).
    """

    def apply(self, key: Key, record: Read) -> Read | None: ...


def _number(value: object) -> float:
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise TypeError(f"a numeric fault cannot act on {value!r}")
    return value


@dataclass
class Stuck:
    """The sensor freezes at its first look: it keeps the first record it read (with its token), or ``at`` there.

    The freeze is of the first look at each record, not of a time: what the world does afterwards no longer
    reaches the sensor (the read keeps only its resolution's ``time``).
    """

    at: object = None
    held: dict[Key, Read] = field(default_factory=dict)

    def apply(self, key: Key, record: Read) -> Read:
        if key not in self.held:
            self.held[key] = record if self.at is None else replace(record, value=self.at)
        return replace(self.held[key], time=record.time)


@dataclass
class Bias:
    """The sensor reads ``offset`` too high, with the true token."""

    offset: float

    def apply(self, key: Key, record: Read) -> Read:
        return replace(record, value=_number(record.value) + self.offset)


@dataclass
class Dropout:
    """The sensor gives no record: always (``rate`` 1), or with that probability, from a seeded generator."""

    rate: float = 1.0
    seed: int = 0

    def __post_init__(self) -> None:
        if not 0.0 <= self.rate <= 1.0:
            raise ValueError(f"a dropout rate is a probability, not {self.rate}")
        self._rng = random.Random(self.seed)

    def apply(self, key: Key, record: Read) -> Read | None:
        return None if self._rng.random() < self.rate else record


@dataclass
class Noise:
    """The sensor adds Gaussian noise of standard deviation ``sigma``, from a seeded generator."""

    sigma: float
    seed: int = 0

    def __post_init__(self) -> None:
        self._rng = random.Random(self.seed)

    def apply(self, key: Key, record: Read) -> Read:
        return replace(record, value=_number(record.value) + self._rng.gauss(0.0, self.sigma))

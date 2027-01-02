"""Time is a sensor (WP14d-U11, R-17): the clock sensor, the custodian's stamper and the duration form.

byoo holds no clock of its own: :class:`ClockSensor` reads an injectable source as an ISO 8601 instant with offset.
The custodian's :class:`Stamper` builds each persisted entry with that time in its envelope. The functional
:class:`~functional.base.Envelope` has no time field (its index ``n`` is the time of spec 2.4), so the entry's
envelope is a :class:`TimedEnvelope` (one more field, declared covered: C-B3.4, C-B3.14). The time is supplied when
the entry is built, before it is hashed or linked (C-B3.8), and nothing re-hashes a built entry. The stamper gives
the adapters an entry factory, :meth:`Stamper.entry`, so what reaches a store carries the time.

A duration's canonical form is an ISO 8601 duration (``PT45S``): :func:`duration_iso` and :func:`parse_duration`.
"""

from __future__ import annotations

import math
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from datetime import datetime
from typing import ClassVar

from functional import base as ex
from functional.base import Read

from logical.declarations import Key


@dataclass
class ClockSensor:
    """A clock read as a sensor: the instant, ISO 8601 with its offset, from a source the caller injects.

    byoo has no clock: ``source`` is the ontologies' (a test's emulated clock, operation's real one). A game
    binds it through observation like any sensor, reading the variable ``variable`` of any case.
    """

    source: Callable[[], datetime]
    variable: str = "clock"
    name: str = "clock"
    procedure: str = "injected clock"
    world: None = None
    reports: None = None
    count: int = 0

    @property
    def claims(self) -> frozenset[str]:
        return frozenset({self.variable})

    def instant(self) -> str:
        """The source's instant, ISO 8601 with offset; an instant with none is no instant."""
        at = self.source()
        if at.tzinfo is None or at.utcoffset() is None:
            raise ValueError(f"the clock gave {at!r}, which has no offset: ISO 8601 needs one")
        return at.isoformat()

    def read(self, n: int) -> Read:
        """A read at resolution ``n``: each read is a new record, so its token advances."""
        self.count += 1
        instant = self.instant()
        return Read(instant, self.count, self.name, n, self.procedure, instant)

    def sense(self, key: Key, n: int) -> Read | None:
        """As a sensor of observation: the clock for the declared variable, of any case."""
        return self.read(n) if key[1] == self.variable else None

    def news(self, n: int) -> list[Key]:
        return []

    def apart(self) -> ClockSensor:
        """An independent copy with its own count; the source is shared, never copied."""
        return replace(self)


def clock_sensor(source: Callable[[], datetime], variable: str = "clock") -> ClockSensor:
    """The clock sensor over ``source``, which the caller must give."""
    return ClockSensor(source, variable)


@dataclass(frozen=True)
class TimedEnvelope(ex.Envelope):
    """The envelope with the time the custodian's clock sensor read when the entry was built (ISO 8601 with offset)."""

    time: str = ""
    covered_extra: ClassVar[tuple[str, ...]] = ("time",)


class Stamper:
    """The custodian's clock sensor, as an adapter: it builds each entry with the time in its envelope.

    The time is part of the event the base makes (C-B3's envelope table), so it is under H (C-B3.4) and is
    supplied when the entry is built, before it is hashed or linked (C-B3.8): :meth:`entry` reads the clock,
    makes the :class:`TimedEnvelope` and computes H and the id once, through the functional
    :func:`~functional.base.entry`. Nothing re-hashes a built entry (WP27 ruling): :meth:`stamp` returns a
    timed entry as it is and refuses one without a time. The time stamped outside H is the sink's write time,
    which is no envelope field. Adapters make their entries with :meth:`entry`.
    """

    def __init__(self, clock: ClockSensor) -> None:
        self.clock, self._entries = clock, []

    @property
    def entries(self) -> tuple[ex.Entry, ...]:
        """Every entry built, in order."""
        return tuple(self._entries)

    def stamp(self, z: ex.Entry) -> ex.Entry:
        """The entry itself if it carries a time; a built entry without one is refused, never re-hashed.

        Raises
        ------
        ValueError
            For an entry whose envelope has no time.
        """
        if not (isinstance(z.env, TimedEnvelope) and z.env.time):
            raise ValueError(
                "a built entry has no time and is not re-hashed: build it with Stamper.entry"
            )
        return z

    def entry(
        self,
        event: ex.Event,
        payload: Mapping[str, object] | None = None,
        *,
        versions: Mapping[str, str] | None = None,
        provenance: str | None = None,
        predecessor: str | None = None,
        schema: int = 1,
    ) -> ex.Entry:
        """The functional entry of the event, built with the clock's time: the factory an adapter stores through."""
        out = ex.entry(
            event,
            payload,
            versions=versions,
            provenance=provenance,
            predecessor=predecessor,
            schema=schema,
            envelope=TimedEnvelope,
            time=self.clock.instant(),
        )
        self._entries.append(out)
        return out


# A duration's canonical form: ISO 8601, days, hours, minutes and seconds only (years and months vary).

_DURATION = re.compile(
    r"P(?:(?P<d>\d+)D)?(?:T(?:(?P<h>\d+)H)?(?:(?P<m>\d+)M)?(?:(?P<s>\d+(?:\.\d+)?)S)?)?"
)


def duration_iso(seconds: float) -> str:
    """A length of time in seconds as an ISO 8601 duration, in hours, minutes and seconds (``PT1M30S``).

    Raises
    ------
    ValueError
        For a length that is negative or not a finite number.
    """
    if (
        isinstance(seconds, bool)
        or not isinstance(seconds, int | float)
        or not math.isfinite(seconds)
    ):
        raise ValueError(f"a duration is a finite number of seconds, not {seconds!r}")
    if seconds < 0:
        raise ValueError(f"a duration is not negative: {seconds}")
    whole, frac = divmod(round(seconds, 6), 1)
    hours, rest = divmod(int(whole), 3600)
    minutes, secs = divmod(rest, 60)
    s = f"{secs + frac:.6f}".rstrip("0").rstrip(".")
    parts = [f"{hours}H" if hours else "", f"{minutes}M" if minutes else ""]
    parts.append(f"{s}S" if s != "0" or not any(parts) else "")
    return "PT" + "".join(parts)


def parse_duration(text: str) -> float:
    """The seconds in an ISO 8601 duration of days, hours, minutes and seconds (``PT45S``, ``P1DT2H``).

    Raises
    ------
    ValueError
        For text that is not such a duration (years, months and weeks are not a fixed length), or empty
        (``P``, ``PT``).
    """
    m = _DURATION.fullmatch(text) if isinstance(text, str) else None
    if m is None or not any(m.groupdict().values()) or text.endswith("T"):
        raise ValueError(f"{text!r} is not an ISO 8601 duration of days, hours, minutes, seconds")
    d, h, mi, s = (float(m[k] or 0) for k in "dhms")
    return d * 86400 + h * 3600 + mi * 60 + s

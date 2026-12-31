"""Time is a sensor (WP14d-U11, R-17): the clock sensor, the custodian's stamper and the duration form.

byoo holds no clock of its own: :class:`ClockSensor` reads an injectable source as an ISO 8601 instant with offset.
The custodian's :class:`Stamper` stamps each persisted entry's envelope with that time. The functional
:class:`~functional.base.Envelope` has no time field (its index ``n`` is the time of spec 2.4), so the stamp is a
copy of the envelope as a :class:`TimedEnvelope` (one more field) whose hash and id are recomputed over it by the
functional hash; functional is not edited. The stamper gives the adapters an entry factory, :meth:`Stamper.entry`,
so what reaches a store carries the time.

A duration's canonical form is an ISO 8601 duration (``PT45S``): :func:`duration_iso` and :func:`parse_duration`.
"""

from __future__ import annotations

import math
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass, fields, replace
from datetime import datetime
from typing import ClassVar

from functional import base as ex
from functional.base import Read

from logical import components
from logical.declarations import Key

Fill = Callable[[Mapping[str, object]], dict]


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
    """The envelope with the time the custodian's clock sensor stamped (ISO 8601 with offset)."""

    time: str = ""
    covered_extra: ClassVar[tuple[str, ...]] = ("time",)


class Stamper:
    """The custodian's clock sensor, as an adapter: it stamps each entry's envelope with the time and re-hashes.

    Adapters make their entries with :meth:`entry`, so the entry that reaches a store is the stamped one.
    :meth:`stamped` and :meth:`custodian` stamp the entries an adapter made without it (copies: the adapter's
    own store keeps what it stored). An entry already stamped is left as it is.

    Stamping changes an entry's hash. A pipeline that links entries (C-B3.8) therefore links over the stamped
    entries it hands on, and the chain links the stamped hash; :meth:`stamp` carries the predecessor it was given.
    Entries linked first and stamped after break the chain at the second.
    """

    def __init__(self, clock: ClockSensor) -> None:
        self.clock, self._entries = clock, []

    @property
    def entries(self) -> tuple[ex.Entry, ...]:
        """Every entry stamped, in order."""
        return tuple(self._entries)

    def stamp(self, z: ex.Entry) -> ex.Entry:
        """The entry with an envelope that carries the time; its hash and id cover it, so ``intact`` holds."""
        if isinstance(z.env, TimedEnvelope) and z.env.time:
            return z
        env = TimedEnvelope(
            **{f.name: getattr(z.env, f.name) for f in fields(ex.Envelope)},
            time=self.clock.instant(),
        )
        h = ex._h(env, z.payload)
        out = ex.Entry(replace(env, id=f"z-{h[:16]}", hash=h), z.payload)
        self._entries.append(out)
        return out

    def entry(
        self,
        event: ex.Event,
        payload: Mapping[str, object] | None = None,
        *,
        versions: Mapping[str, str] | None = None,
        provenance: str | None = None,
    ) -> ex.Entry:
        """The functional entry of the event, stamped: the factory an adapter stores through."""
        return self.stamp(ex.entry(event, payload, versions=versions, provenance=provenance))

    def stamped(self, fill: Fill) -> Fill:
        """A persistence or pipeline fill whose entries come out stamped."""

        def run(i: Mapping[str, object]) -> dict:
            out = fill(i)
            return out | {"entries": tuple(self.stamp(z) for z in out["entries"])}

        return run

    def custodian(self, c: components.Custodian) -> components.Custodian:
        """The custodian with its storage adapters stamping; the authority is as it was."""
        return components.Custodian(
            c.identify,
            c.pipeline and self.stamped(c.pipeline),
        )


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

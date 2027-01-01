"""The guild's emulated hookups (WP40-G1): the hosted repository, its sensors, its actuator, the clock and the authority.

A phase 3 design test, not phase 5's examples. Shaped by the spike's hookups table (``spike.md``, section 6), with no
network call and no credential (R-9): H1, the host's event deliveries, as a sensor; H2, the contribution-credit tool's
runs, as a sensor whose procedure names the weights it ran under; H4, the host's assignment call, as the kit's
actuator, the host supplying the assignment's time; H6, the host's accounts, as the authority. The emulated host is
the kit's :class:`~support.world.EmulatedWorld` with one derived kind, each account's count of open assignments,
computed across the issues as the host's issue search would (C-P1.8). H3, H5 and H7 are left out of this unit.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta

import declaration as d
from functional import base as ex
from functional.base import ALLOWED, Who
from logical import components
from logical.binding import ClockSensor
from support.world import Actuator, EmulatedWorld, Sensor

CREDIT = d.CREDIT
ISSUES = {"i1": True, "i2": True, "i3": True, "i4": False}
"""The repository's issues, each with whether the host labels it open for claims (designer's choice)."""
ACCOUNTS = {
    "tok-alice": Who("alice", ("contributor",)),
    "tok-bob": Who("bob", ("contributor",)),
    "tok-mia": Who("mia", ("maintainer",)),
    "tok-cy": Who("cy", ("curator",)),
}
"""The host's accounts, each credential to its account and its repository role (H6; names are byoo's own)."""


class Host(EmulatedWorld):
    """The emulated repository: each issue's records, and the derived count of open assignments by account.

    An issue is open on the host until a merged pull request closes it. The derived record's token moves whenever
    an assignee or a merge on any issue moves, so the stale test sees a count that changed.
    """

    def record(self, key):
        if key[1] != "open_claims":
            return super().record(key)
        rows = [(c, v) for (c, v) in self.held() if v in ("claimant", "merged_by")]
        value = lambda c, v: (super(Host, self).record((c, v)) or (None, 0))[0]
        counts = Counter(
            value(c, "claimant")
            for c in {c for c, _ in rows}
            if value(c, "claimant") and value(c, "merged_by") is None
        )
        return dict(counts), sum(super(Host, self).record(k)[1] for k in rows)


@dataclass
class Clock:
    """The emulated clock both the host's assignment times and the clock sensor read."""

    now: datetime = field(default_factory=lambda: datetime(2027, 1, 4, 9, tzinfo=UTC))

    def __call__(self) -> datetime:
        return self.now

    def advance(self, days: int) -> None:
        self.now += timedelta(days=days)


def host() -> Host:
    """The repository at the start: every issue unassigned and unmerged; the credit tool has not run."""
    rows = {"help_wanted": None, "claimant": None, "claimed_at": None, "merged_by": None}
    return Host(
        {
            (i, k): (w if k == "help_wanted" else v)
            for i, w in ISSUES.items()
            for k, v in rows.items()
        }
    )


def merge(world: Host, issue: str, author: str) -> None:
    """The host merges a pull request by ``author`` whose closing keyword closes ``issue``: outside the game."""
    world.put((issue, "merged_by"), author)


def credit_run(world: Host, values: Mapping[str, float]) -> None:
    """The credit tool runs over the repository and publishes each issue's contribution credit: outside the game."""
    for issue, cred in values.items():
        world.put((issue, "cred"), cred)


def events(world: Host) -> Sensor:
    """H1: the host's event deliveries, read back as the issues' records."""
    kinds = ("help_wanted", "claimant", "claimed_at", "merged_by", "open_claims")
    return Sensor(d.REPOSITORY, world, {k: k for k in kinds}, procedure="webhook delivery")


def credit(world: Host, weights: str) -> Sensor:
    """H2: the credit tool's readings, each declaring the weights it ran under."""
    return Sensor(CREDIT, world, {"cred": "cred"}, procedure=d.procedure(weights))


def assignment(decl, world: Host, clock: Clock) -> Actuator:
    """H4: the host's assignment call; the host supplies the time it records the assignment at."""
    return Actuator(decl, world, supply=lambda w, case, a, p: {"claimed_at": clock().isoformat()})


def clock_sensor(clock: Clock) -> ClockSensor:
    return ClockSensor(clock)


def identify(i: Mapping) -> dict:
    """H6's authority: a credential is verified if the host issued it."""
    if stop := ex.ended(i["after"]):
        return {"actor": None, "verdict": stop}
    who = ACCOUNTS.get(i["credential"]) if isinstance(i["credential"], str) else None
    return {
        "actor": who,
        "verdict": ALLOWED if who else ex.refused([("credential not verified", "credential")]),
    }


@dataclass
class Registry:
    """The registry in memory: each entry, each case's entries linked (C-B3.8)."""

    entries: list[ex.Entry] = field(default_factory=list)
    heads: dict[str | None, str] = field(default_factory=dict)
    versions: dict[str, str] = field(default_factory=lambda: {"guild": d.WEIGHTS})
    """The game version in force, carried on each entry (C-B3.3): a revision changes it."""

    def pipeline(self, i: Mapping) -> dict:
        out = []
        for e, payload, _ in i["payloads"]:
            out.append(
                z := ex.entry(
                    e, payload, versions=dict(self.versions), predecessor=self.heads.get(e.case)
                )
            )
            self.heads[e.case] = z.env.hash
        self.entries += out
        return {"entries": tuple(out)}


def custodian(registry: Registry) -> components.Custodian:
    return components.Custodian(identify, registry.pipeline)

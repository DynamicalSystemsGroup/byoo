"""Staleness of interpretations tied to the records they read (F-10, R-15).

An interpretation is a record the installed pairing's marks part gives grounds: the records it rests on
(`Marks.grounds`). `stale` lists, at one version:

- the **orphaned**: an interpretation one of whose grounds is no longer in the state;
- the **drifted**: an interpretation one of whose grounds was changed by an act later than the act that last
  changed the interpretation itself.

Both are read from the store's history, not from anything written into the records: the state at each
version of the history gives the act that last changed each record. A ground changed and changed back has
still drifted, since the interpretation was not looked at again.

The third case, a claim no longer supported while its figures hold, can be judged only where the pairing
states its claims as checkable statements: a marks part with a `claim` function. Then the interpretations
whose claim no longer holds on the state are listed as **unsupported**. Where the pairing states none, the
result says the case is not applicable, and lists none.

The product does not present a stale interpretation as current (`promote.deliverable` reads `stale_of`).

A store offers its history's states through `state_at(instance, version)`; a store that does not offer it
cannot judge drift, and says so.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any

from byoo.step import TrialCopy
from byoo_surface import forms
from byoo_surface.layer.catalogue import GENERIC, Spec
from byoo_surface.layer.flags import Marks, marks_of
from byoo_surface.layer.refusals import answers, stop
from byoo_surface.layer.session import Session
from byoo_surface.layer.store import View

NO_PAST = "surface:no-past"
CLAIMS_STATED = "the pairing states its claims: each is judged on the state"
NO_CLAIMS = (
    "not applicable: the pairing states no claims, so a claim no longer supported while its figures "
    "hold cannot be judged"
)


@dataclass(frozen=True)
class Stale:
    """One stale interpretation: its grounds, those gone from the state, and those changed after it."""

    name: str
    grounds: tuple[str, ...]
    missing: tuple[str, ...]
    changed: tuple[str, ...]


@dataclass(frozen=True)
class StaleRead:
    """The stale interpretations at `version`, and what the surface can say of claims (`claims`)."""

    version: str
    orphaned: tuple[Stale, ...]
    drifted: tuple[Stale, ...]
    unsupported: tuple[str, ...]
    claims: str

    def names(self) -> frozenset[str]:
        """Every interpretation that is not current."""
        return frozenset(
            [x.name for x in self.orphaned]
            + [x.name for x in self.drifted]
            + list(self.unsupported)
        )


def _last_changes(session: Session, version: str) -> dict[str, int]:
    """For each record, the place in the history of the last act that changed it (or removed it)."""
    store = session.surface.store
    state_at = getattr(store, "state_at", None)
    if not callable(state_at):
        raise stop(
            NO_PAST,
            "the store keeps no state by version",
            f"instance {forms.shown(session.instance, forms.NAME_SHOWN)}",
            "a store that reads the state at each version of its history",
        )
    versions: list[str] = []
    for act in store.history(session.instance):
        if not versions or versions[-1] != act.version:
            versions.append(act.version)
    if version in versions:
        versions = versions[: versions.index(version) + 1]
    last: dict[str, int] = {}
    before: Mapping[str, Any] = {}
    for place, v in enumerate(versions, start=1):
        got = state_at(session.instance, v)
        now: Mapping[str, Any] = {} if got is None else got.records
        for name in set(before) | set(now):
            if before.get(name) != now.get(name):
                last[name] = place
        before = now
    return last


def stale_of(session: Session, marks: Marks | None, view: View) -> StaleRead:
    """The stale interpretations of the state `view` holds."""
    version = view.version()
    copy: TrialCopy = session.entry().installed.read_as_declared(view.copy())
    claim = getattr(marks, "claim", None)
    claims = CLAIMS_STATED if callable(claim) else NO_CLAIMS
    if marks is None:
        return StaleRead(version, (), (), (), claims)
    resting = {}
    for name in sorted(copy.records):
        grounds = marks.grounds(name, copy.records[name])
        if grounds is not None:
            resting[name] = tuple(grounds)
    orphaned, drifted, unsupported = [], [], []
    last = _last_changes(session, version) if resting else {}
    for name, grounds in resting.items():
        missing = tuple(g for g in grounds if g not in copy.records)
        changed = tuple(
            g for g in grounds if g in copy.records and last.get(g, 0) > last.get(name, 0)
        )
        if missing:
            orphaned.append(Stale(name, grounds, missing, changed))
        elif changed:
            drifted.append(Stale(name, grounds, missing, changed))
        if callable(claim) and claim(name, copy.records[name], copy) is False:
            unsupported.append(name)
    return StaleRead(version, tuple(orphaned), tuple(drifted), tuple(unsupported), claims)


@answers
def stale(session: Session) -> StaleRead:
    """The orphaned, drifted and unsupported interpretations of the state at one version."""
    entry = session.entry()
    return stale_of(session, marks_of(entry), session.view())


SPECS = (
    Spec(
        GENERIC + "stale",
        "The interpretations at one version whose grounds are gone (orphaned) or changed after them "
        "(drifted), and those whose stated claim no longer holds.",
        (),
        "the stale interpretations, and what can be said of claims",
        False,
        ("generic", "stale"),
    ),
)
"""The generic operation of staleness, the same for every pairing."""

CALLS: dict[str, Callable[[Session, Mapping[str, Any]], Any]] = {
    "stale": lambda s, a: stale(s),
}
"""Each operation of `SPECS`, by its generic name, and the layer call it is."""

__all__ = [
    "CALLS",
    "CLAIMS_STATED",
    "NO_CLAIMS",
    "NO_PAST",
    "SPECS",
    "Stale",
    "StaleRead",
    "stale",
    "stale_of",
]

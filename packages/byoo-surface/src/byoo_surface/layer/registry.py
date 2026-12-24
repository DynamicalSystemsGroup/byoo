"""The installed pairing and the registry lookup (F-1, R-7).

A hosted service runs only the pairings its operator installed. The base's `Pairing` holds the declarations;
to operate one, the surface also needs what the pairing supplies as code beside them, which the base takes as
arguments of its step. `Installed` is that one plain form: the pairing, its operations and judge (and guards,
and whether deciders are enforced), the reader functions by the names the pairing declares, its name and the
versions of its entries (the pairing version), and, optionally, the seeds an instance may start from, the
`params` table (per action, the members of the request's `params` its operation reads, each required or
optional with one plain description: shown by `describe`, never checked before the call), the
when-and-why attributes as the entry states them, the marks part (which records are flags, working material, the deliverable or
interpretations with grounds) and the form part (X_D as the files a store keeps). Every part is data or a function the pairing supplies; the surface interprets
none of them.

The registry maps a name to an installed pairing. It takes an installed pairing, or an entry's bundle of the
base's own types, which the adapter turns into one (`bundle.installed_of`; a malformed bundle stops with the
surface's error naming its part). It is filled from the operator's configuration, a list of
`module:attribute` references read at service start, so the surface names no entry, and is replaced by a
fuller registry through the same lookup. Each installed pairing is run through the base's assembly once
(`byoo.assembly.check`): an accepted one is offered, and a refused one is listed with every reason, unchanged,
and offered for nothing else. A pairing the surface cannot offer (`catalogue.problems`), or one whose declared
readers have no function, is listed the same way with the surface's own reasons.
"""

from __future__ import annotations

import dataclasses
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field
from typing import Any, Protocol

from byoo.assembly import ConcreteTool, Outcome, Pairing, check
from byoo.process import GuardRegistry
from byoo.step import Judge, Judgement, Operation, TrialCopy
from byoo_surface import forms
from byoo_surface.layer import catalogue
from byoo_surface.layer.discover import resolve
from byoo_surface.layer.refusals import NOT_INSTALLED, Stop, SurfaceError, stop
from byoo_surface.layer.store import Form


class Marks(Protocol):
    """The part of an installed pairing that marks records. Each function reads one record of the state
    (its name and its data) and the surface acts on the answer only; the records stay in X_D.

    `flag`: for a flag, its category, the record it is about, its before and its after; else None.
    `working`: for working material, the reason it is not yet part of the deliverable; else None.
    `deliverable`: whether the record is part of what the product presents.
    `grounds`: for an interpretation, the names of the records it rests on; else None.
    A pairing that states its interpretations' claims also supplies `claim(name, record, copy)`: True when
    the claim holds on the state `copy`, False when it does not, None when the record states no claim."""

    def flag(self, name: str, record: Mapping[str, Any]) -> tuple[str, str, Any, Any] | None: ...

    def working(self, name: str, record: Mapping[str, Any]) -> str | None: ...

    def deliverable(self, name: str, record: Mapping[str, Any]) -> bool: ...

    def grounds(self, name: str, record: Mapping[str, Any]) -> tuple[str, ...] | None: ...


@dataclass(frozen=True)
class Installed:
    """A pairing as an operator installs it: the declarations and what the pairing supplies beside them."""

    name: str
    pairing: Pairing
    operations: Mapping[str, Operation]
    judge: Judge
    versions: Mapping[str, str]
    guards: GuardRegistry | None = None
    enforce_deciders: bool = False
    readers: Mapping[str, Callable[[TrialCopy], Any]] = field(default_factory=dict)
    seeds: Mapping[str, Callable[[], TrialCopy]] = field(default_factory=dict)
    attributes: Any = None
    marks: Marks | None = None
    form: Form | None = None
    params: Mapping[str, Mapping[str, Mapping[str, Any]]] = field(default_factory=dict)

    def read_as_declared(self, copy: TrialCopy) -> TrialCopy:
        """`copy` as the pairing reads a state: each status-bearing type's status is read from the field
        the process ontology names for it (PC-3), as the base's step reads it."""
        return TrialCopy(copy.stage, copy.records, self.pairing.process.status_fields())

    def judged(self, candidate: TrialCopy) -> Judgement:
        """The pairing's judgement of `candidate` against no state before, read as declared."""
        return self.judge(TrialCopy(stage="", records={}), self.read_as_declared(candidate))


@dataclass(frozen=True)
class Entry:
    """One installed pairing and what the registry found: the assembly outcome and the surface's own
    reasons; `tool` is the concrete tool when both accept it. A bundle the adapter could not read has no
    `installed` part: it is refused under `label` with the adapter's error as its problem."""

    installed: Installed | None
    outcome: Outcome
    problems: tuple[SurfaceError, ...]
    tool: ConcreteTool | None
    label: str = ""

    @property
    def name(self) -> str:
        return self.installed.name if self.installed is not None else self.label

    @property
    def accepted(self) -> bool:
        return self.tool is not None


def _problems(installed: Installed) -> tuple[SurfaceError, ...]:
    missing = tuple(
        SurfaceError(
            NOT_INSTALLED,
            f"declared reader {forms.shown(r, forms.NAME_SHOWN)} has no function",
            f"installed pairing {forms.shown(installed.name, forms.NAME_SHOWN)}",
            "a function for every reader the pairing declares (PC-11)",
        )
        for r in installed.pairing.readers
        if r not in installed.readers
    )
    return (*catalogue.problems(installed.pairing), *missing)


def _formed(installed: Installed) -> tuple[Installed, tuple[SurfaceError, ...]]:
    """The installed pairing with its named form resolved to the surface's codec, or the one-line refusal of
    a form it cannot resolve (a key no codec has, a missing setting)."""
    from byoo_surface import forms

    if not forms.is_spec(installed.form):
        return installed, ()
    try:
        return dataclasses.replace(installed, form=forms.resolve(installed.form)), ()
    except ValueError as exc:
        return installed, (
            SurfaceError(
                NOT_INSTALLED,
                forms.bounded(str(exc)),
                f"the form part of installed pairing {forms.shown(installed.name, forms.NAME_SHOWN)}",
                f"a form key the surface offers: {', '.join(sorted(forms.CODECS))}",
            ),
        )


def _entry(installed: Installed) -> Entry:
    installed, unformed = _formed(installed)
    outcome = check(installed.pairing)
    found = (*unformed, *_problems(installed))
    tool = ConcreteTool(installed.pairing) if outcome.accepted and not found else None
    return Entry(installed, outcome, found, tool)


def _unread(given: Any, place: int, refused: Stop) -> Entry:
    """A bundle the adapter refused, as a refused entry under its own name (or its place when it has none);
    assembly never ran on it."""
    name = getattr(given, "name", None)
    label = name if isinstance(name, str) and name else f"unnamed bundle {place}"
    return Entry(None, Outcome((), (), None), (refused.error,), None, label)


class Registry:
    """The registry lookup: installed pairings by name, each checked once by assembly."""

    def __init__(self, installed: Iterable[Any]):
        from byoo_surface.layer.bundle import as_installed  # the adapter reads this module's form

        self._entries: dict[str, Entry] = {}
        for place, given in enumerate(installed, start=1):
            try:
                entry = _entry(as_installed(given))
            except Stop as refused:  # listed as refused, the other entries still served
                entry = _unread(given, place, refused)
            if entry.name in self._entries:
                raise ValueError(
                    f"two installed pairings named {forms.shown(entry.name, forms.NAME_SHOWN)}"
                )
            self._entries[entry.name] = entry

    @classmethod
    def load(cls, references: Iterable[str]) -> Registry:
        """A registry of the installed pairings the operator's references name: `module:attribute`, or the name
        of an installed entry (`discover.resolve`)."""
        found = [resolve(ref) for ref in references]
        return cls(found)

    def form_of(self, name: str) -> Form | None:
        """The form part of the installed pairing called `name`, or None (none installed, or no form)."""
        entry = self._entries.get(name)
        return None if entry is None or entry.installed is None else entry.installed.form

    def entries(self) -> tuple[Entry, ...]:
        return tuple(self._entries.values())

    def lookup(self, name: str) -> Entry:
        """The entry called `name`, accepted or not; `surface:not-installed` when there is none."""
        entry = self._entries.get(name)
        if entry is None:
            raise stop(
                NOT_INSTALLED,
                f"no installed pairing is called {forms.shown(name, forms.NAME_SHOWN)}",
                "the registry",
                f"one of: {forms.bounded(', '.join(self._entries) or 'none installed')}",
            )
        return entry

    def accepted(self, name: str) -> Entry:
        """The entry called `name` when it is offered; else `surface:not-installed` with every reason."""
        entry = self.lookup(name)
        if not entry.accepted:
            raise stop(
                NOT_INSTALLED,
                f"installed pairing {forms.shown(name, forms.NAME_SHOWN)} is refused",
                "the registry",
                "a pairing that assembly and the surface accept",
                detail={
                    "assembly": entry.outcome,
                    "surface": entry.problems,
                },
            )
        return entry

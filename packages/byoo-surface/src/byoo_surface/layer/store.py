"""The store protocol: what the layer asks of whatever holds an instance (IF-5 and beyond it).

The base asks a store for the trial port (`TrialPort`: copy, version, replace, trajectory, process records).
The layer asks for that through a **view**: `Store.open(instance)` returns a `TrialPort` pinned to the version
it first reads (by `version()` or `copy()`, whichever comes first). Its reads give the state, X_P and the
trajectory at that version, never the live ones, and its `replace()` writes only if the instance is still at
that version (a conditional write), else raises `VersionMoved` and writes nothing. One view serves one surface
operation and is then dropped. `replace()` is the store's one write entry for state, X_P and the trajectory
(R-3); after a write, `written` holds the version it made.

A view also offers `replace_whole(copy, records, entries)`: one conditional write of a whole set of
landings (each landing's records are the attachments its entry names, in order), making one version for the
whole set, or `VersionMoved` and nothing written (the work on sets, design 7.3).

A view also carries the operation's `Intent`, set by the layer before the step or the admission runs and read
by `replace()`: what the call cannot carry in its arguments.

The **version** is the value the step compares: it changes with every act, never repeats, and is the same for
every writer. The **digest** is the base's own `state_version` over the stage and X_D: equal for equal states.

Beside the state, a store keeps side data that is not state and never moves the version: the instance's
settings (its installed pairing and pairing version), the history of acts by version, and the trial table.
A store also reads the state (stage and X_D) as it was at any version of its history (`state_at`).
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, Protocol, runtime_checkable

from byoo.kinds_of import kind_among
from byoo.step import ProcessRecord, TrajectoryEntry, TrialCopy, TrialPort
from byoo.step.state import state_version
from byoo_surface import forms
from byoo_surface.layer.refusals import BAD_ARGUMENTS, stop

LIMIT_VARIABLES = {
    "file_bytes": "BYOO_SURFACE_FILE_BYTES",
    "expanded_values": "BYOO_SURFACE_EXPANDED_VALUES",
    "lock_wait": "BYOO_SURFACE_LOCK_WAIT",
}
"""The environment variables that give a store its read limits, by setting (the command line and the MCP entry
point read them)."""
LOCK_WAIT = 10
"""How many seconds a reader waits on a ref lock another git process holds, by default (`lock_wait`)."""
LOCK_WAIT_MAX = 3600
"""The longest wait the setting `lock_wait` takes."""
CALL_VALUES_VARIABLE = "BYOO_SURFACE_CALL_VALUES"
"""The environment variable that gives a store the most values one call's arguments hold (`call_values`)."""
CALL_VALUES = 100_000
"""How many values (containers and scalars, the arguments themselves among them) one call's arguments may
hold, by default (`call_values`)."""
CALL_VALUES_MAX = 10**9
"""The largest number the setting `call_values` takes."""
GIT_TIMEOUT_VARIABLE = "BYOO_SURFACE_GIT_TIMEOUT"
"""The environment variable that gives a store its wall-clock limit on one git process (`git_timeout`)."""
GIT_TIMEOUT = 60
"""How many seconds one git process the store starts may run, by default (`git_timeout`)."""
GIT_TIMEOUT_MAX = 3600
"""The longest limit the setting `git_timeout` takes."""


def lock_wait_problem(value: Any) -> str | None:
    """Why `value` cannot be the setting `lock_wait`, or None: a number of seconds from 0 (do not wait) to
    `LOCK_WAIT_MAX`."""
    # NaN fails the comparison
    ok = kind_among(type(value), (int, float)) and 0 <= value <= LOCK_WAIT_MAX
    if ok:
        return None
    return forms.fitted(
        "the store setting `lock_wait` is ",
        value,
        f", not a number of seconds from 0 to {LOCK_WAIT_MAX}",
        setting=True,
    )


def call_values_problem(value: Any) -> str | None:
    """Why `value` cannot be the setting `call_values`, or None: a whole number from 1 to `CALL_VALUES_MAX`."""
    if type(value) is int and 1 <= value <= CALL_VALUES_MAX:
        return None
    return forms.fitted(
        "the store setting `call_values` is ",
        value,
        f", not a whole number from 1 to {CALL_VALUES_MAX}",
        setting=True,
    )


def git_timeout_problem(value: Any) -> str | None:
    """Why `value` cannot be the setting `git_timeout`, or None: a number of seconds above 0 up to
    `GIT_TIMEOUT_MAX`."""
    # NaN fails the comparison
    ok = kind_among(type(value), (int, float)) and 0 < value <= GIT_TIMEOUT_MAX
    if ok:
        return None
    return forms.fitted(
        "the store setting `git_timeout` is ",
        value,
        f", not a number of seconds above 0 up to {GIT_TIMEOUT_MAX}",
        setting=True,
    )


SETTING_VARIABLES = {
    **LIMIT_VARIABLES,
    "git_timeout": GIT_TIMEOUT_VARIABLE,
    "call_values": CALL_VALUES_VARIABLE,
}
"""Every environment variable that gives a store a setting, by setting: the read limits, `git_timeout` and
`call_values`."""
_SECONDS = {
    "lock_wait": (lock_wait_problem, f"a number of seconds from 0 to {LOCK_WAIT_MAX}"),
    "git_timeout": (git_timeout_problem, f"a number of seconds above 0 up to {GIT_TIMEOUT_MAX}"),
}


def _parsed(setting: str, text: str) -> int | float | None:
    if setting in _SECONDS:
        if not re.fullmatch(r"[0-9]{1,4}(\.[0-9]{1,6})?", text):
            return None
        value: int | float = float(text) if "." in text else int(text)
        return None if _SECONDS[setting][0](value) is not None else value
    if not re.fullmatch(r"[0-9]{1,20}", text):
        return None
    if setting == "call_values":
        return None if call_values_problem(int(text)) is not None else int(text)
    return None if forms.limit_problem(setting, int(text)) is not None else int(text)


def limits_from(environ: Mapping[str, str]) -> dict[str, int | float]:
    """The read-limit settings the environment gives, by setting (none set: none). A variable that is not a
    whole number in decimal digits from 1 to its setting's largest (for `lock_wait`, a number of seconds from 0
    to `LOCK_WAIT_MAX`, with at most six decimals; for `git_timeout`, above 0 up to `GIT_TIMEOUT_MAX`) is
    refused naming the variable."""
    out: dict[str, int | float] = {}
    for setting, variable in SETTING_VARIABLES.items():
        text = environ.get(variable)
        if text is None:
            continue
        value = _parsed(setting, text)
        if value is None:
            if setting in _SECONDS:
                wanted = _SECONDS[setting][1]
            elif setting == "call_values":
                wanted = f"a whole number from 1 to {CALL_VALUES_MAX}"
            else:
                wanted = f"a whole number from 1 to {forms.LIMIT_MAX[setting]}"
            raise stop(
                BAD_ARGUMENTS,
                forms.fitted(f"`{variable}` is ", text, f", not {wanted}"),
                f"environment variable `{variable}`",
                f"{wanted}, in decimal digits",
            )
        out[setting] = value
    return out


def apply_limits(store: Any, limits: Mapping[str, int | float], where: str) -> None:
    """Give `store` the read limits `limits` (from `limits_from`); none given asks nothing of it. A store that
    takes no limits is refused naming the variables set."""
    if not limits:
        return
    setter = getattr(store, "set_limits", None)
    if setter is None:
        named = ", ".join(f"`{SETTING_VARIABLES[k]}`" for k in sorted(limits))
        raise stop(
            BAD_ARGUMENTS,
            f"{named} set, and the store takes no read limits",
            where,
            "a store that takes read limits (the git store), or the variables unset",
        )
    setter(**limits)


class VersionMoved(Exception):
    """The instance is no longer at the version the view was pinned to; nothing was written. `held`, when the
    store gives it, says on one line what another process holds that stopped the write, and how to clear it."""

    def __init__(self, *args: Any, held: str | None = None):
        super().__init__(*args)
        self.held = held


@dataclass
class Intent:
    """What an operation tells the store's write entry beyond `replace`'s arguments: the settings of an
    instance being started, written with its first state."""

    settings: Mapping[str, Any] | None = field(default=None)


@dataclass(frozen=True)
class Act:
    """One act in an instance's history: the version it made, and the action, actor, role and time."""

    version: str
    action: str
    actor: str | None
    role: str | None
    at: str


@runtime_checkable
class View(TrialPort, Protocol):
    """A trial port pinned to one version of one instance, for one surface operation."""

    intent: Intent
    written: str | None

    def replace_whole(
        self,
        copy: TrialCopy,
        records: Sequence[ProcessRecord],
        entries: Sequence[TrajectoryEntry],
    ) -> None:
        """One conditional write of a whole set: one version for every landing, or `VersionMoved`."""
        ...


class Store(Protocol):
    """What the layer asks of a store."""

    def open(self, instance: str) -> View:
        """A fresh view of `instance`; an instance never written reads as empty, at its first version."""
        ...

    def settings(self, instance: str) -> Mapping[str, Any] | None:
        """The instance's settings, or None when it was never started."""
        ...

    def history(self, instance: str) -> tuple[Act, ...]:
        """The acts of the instance in order, each with the version it made."""
        ...

    def state_at(self, instance: str, version: str) -> TrialCopy | None:
        """The stage and X_D as they were at `version` of the history (a fresh copy), or None when
        `version` is no version of it."""
        ...

    def keep_trial(self, instance: str, handle: str, kept: Mapping[str, Any]) -> None:
        """Keep (or update) a trial under its handle; side data, never state."""
        ...

    def kept_trial(self, instance: str, handle: str) -> Mapping[str, Any] | None: ...

    def kept_trials(self, instance: str) -> tuple[tuple[str, Mapping[str, Any]], ...]: ...


class Form(Protocol):
    """X_D as files and back (an installed pairing's `form` part): deterministic, and `read(write(r)) == r`
    for the records it writes. Paths are relative and use `/`."""

    def read(self, files: Mapping[str, bytes]) -> dict[str, dict[str, Any]]: ...

    def write(self, records: Mapping[str, Mapping[str, Any]]) -> dict[str, bytes]: ...


def digest(copy: TrialCopy) -> str:
    """The base's own value for a state: equal for equal stage and X_D."""
    return state_version(copy.stage, copy.records)

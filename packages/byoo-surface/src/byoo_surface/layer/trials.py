"""The trial table: a trial kept between the trial call and the landing call.

Over a remote transport the two calls are two requests, perhaps a day apart. The layer keeps each trial it
issues in the store's side data under an unguessable handle, with the action and parameters, the bound actor
and role, the time and the `Trial`'s fields as plain data. A landing names the handle; the layer rebuilds the
`Trial` and passes it to `Step.land`. The client never sends a trial's version, so a trial cannot be forged to
satisfy a second act (PC-30). A handle is not bound to the identity that made it: the base does not ask that
the second act be by the trial's maker, and the surface adds no such rule. Keeping or dropping a trial never
moves the version: a trial is not a step of the trajectory (MX-9). A kept trial is marked with the version
it landed at, once it lands.
"""

from __future__ import annotations

import secrets
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from byoo.step import Finding, Trial
from byoo_surface import forms
from byoo_surface.layer.refusals import NO_TRIAL, data, stop
from byoo_surface.layer.store import Store

LANDED = "landed"


@dataclass(frozen=True)
class Kept:
    """A kept trial: its handle, who made it in which role and when, the trial, and the version it landed
    at (None until it lands)."""

    handle: str
    actor: str | None
    role: str | None
    at: str
    trial: Trial
    landed: str | None = None


def _plain(trial: Trial) -> dict[str, Any]:
    return {
        "action": trial.action,
        "params": data(trial.params),
        "touched": sorted(trial.touched),
        "changes": {k: [data(b), data(a)] for k, (b, a) in trial.changes.items()},
        "stage": list(trial.stage),
        "written": sorted(trial.written),
        "findings": [data(f) for f in trial.findings],
        "pending_attachments": list(trial.pending_attachments),
        "version": trial.version,
    }


def _trial(d: Mapping[str, Any]) -> Trial:
    return Trial(
        action=d["action"],
        params=dict(d["params"]),
        touched=frozenset(d["touched"]),
        changes={k: (b, a) for k, (b, a) in d["changes"].items()},
        stage=(d["stage"][0], d["stage"][1]),
        written=frozenset(d["written"]),
        findings=tuple(Finding(**f) for f in d["findings"]),
        pending_attachments=tuple(d["pending_attachments"]),
        version=d["version"],
    )


def _kept(handle: str, d: Mapping[str, Any]) -> Kept:
    return Kept(handle, d["actor"], d["role"], d["at"], _trial(d["trial"]), d.get(LANDED))


def keep(
    store: Store, instance: str, actor: str | None, role: str | None, at: str, trial: Trial
) -> Kept:
    """Keep `trial` under a new handle."""
    handle = secrets.token_urlsafe(24)
    plain = {"actor": actor, "role": role, "at": at, "trial": _plain(trial)}
    store.keep_trial(instance, handle, plain)
    return _kept(handle, plain)


def kept(store: Store, instance: str, handle: str) -> Kept:
    """The trial kept under `handle`; `surface:unknown-trial` when there is none."""
    got = store.kept_trial(instance, handle)
    if got is None:
        raise stop(
            NO_TRIAL,
            "no trial is kept under the handle given",
            f"instance {forms.shown(instance, forms.NAME_SHOWN)}",
            "the handle a trial of this instance returned",
        )
    return _kept(handle, got)


def mark_landed(store: Store, instance: str, handle: str, version: str) -> None:
    """Mark the trial kept under `handle` as landed at `version`."""
    got = store.kept_trial(instance, handle)
    if got is not None:
        store.keep_trial(instance, handle, {**got, LANDED: version})


def all_kept(store: Store, instance: str) -> tuple[Kept, ...]:
    return tuple(_kept(h, d) for h, d in store.kept_trials(instance))

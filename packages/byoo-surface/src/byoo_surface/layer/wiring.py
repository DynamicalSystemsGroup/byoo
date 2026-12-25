"""The generic operations joined: every module's own operations (`SPECS`) and the layer call each one is
(`CALLS`), as one list the catalogue offers and the dispatcher runs (R-5, R-6).

The parts are snapshot and return (`snapshot`), versioned pairings and migrate (`migrate`), the work on
sets (`bulk`, `flags`, `promote`, `staleness`), the data product (`product`), and the core's (`catalogue.GENERIC_SPECS` and
`operations.GENERIC`). Each is read where its module states it, at call time, so an operation a module
gains on a running service is offered at once. `joined` refuses a list in which an operation has no call, a call has no operation, or two
operations share a name, so no operation is offered that the dispatcher cannot run and none is dropped.

Each generic operation that may change state is one of two kinds. An **admission** is an act no
process declares, admitted through MX-8's routine; `ADMISSIONS` names the act it is, which the operator's
grant covers (OP-2, `identity`). A **landing through the step** runs the pairing's declared actions through
the base's step, which decides who may act (`THROUGH_STEP`). Every other generic operation only reads.
"""

from __future__ import annotations

from collections import ChainMap
from collections.abc import Callable, Mapping
from typing import Any

from byoo_surface import forms
from byoo_surface.layer import (
    bulk,
    catalogue,
    flags,
    migrate,
    operations,
    product,
    promote,
    snapshot,
    staleness,
)
from byoo_surface.layer.catalogue import Spec

_SOURCES = (
    (snapshot, "SPECS", snapshot, "CALLS"),
    (migrate, "SPECS", migrate, "CALLS"),
    (bulk, "SPECS", bulk, "CALLS"),
    (flags, "SPECS", flags, "CALLS"),
    (promote, "SPECS", promote, "CALLS"),
    (product, "SPECS", product, "CALLS"),
    (staleness, "SPECS", staleness, "CALLS"),
    (catalogue, "GENERIC_SPECS", operations, "GENERIC"),
)
"""Where each module states its operations and calls, in the order offered: the core's last, so an operation
the core gains later is offered last."""


def parts() -> tuple[tuple[tuple[Spec, ...], Mapping[str, Callable[..., Any]]], ...]:
    """Each module's operations and calls as they stand now (read at call time, never a stored copy)."""
    return tuple((getattr(sm, sa), getattr(cm, ca)) for sm, sa, cm, ca in _SOURCES)


def specs() -> tuple[Spec, ...]:
    """Every generic operation as the modules state them now, in the order offered."""
    return tuple(s for part, _ in parts() for s in part)


PARTS = parts()
"""Each module's operations and calls as loaded."""

ADMISSIONS = {"start": "start", "snapshot": "snapshot", "return": "return", "migrate": "migrate"}
"""The generic operations that are admissions, and the act each is admitted as."""

THROUGH_STEP = frozenset({"bulk-land", "signoff", "promote"})
"""The generic operations that land the pairing's declared actions through the base's step."""


def problems(specs: tuple[Spec, ...], calls: Mapping[str, Callable[..., Any]]) -> tuple[str, ...]:
    """What keeps `specs` and `calls` from being one list: each as a sentence (empty when nothing does)."""
    out = []
    names = [s.source[1] for s in specs]
    for s in specs:
        if s.source[0] != "generic" or not s.name.startswith(catalogue.GENERIC):
            out.append(
                f"{forms.shown(s.name, forms.NAME_SHOWN)} is not stated as a generic operation"
            )
        if s.source[1] not in calls:
            out.append(f"{forms.shown(s.name, forms.NAME_SHOWN)} has no layer call")
    out += [
        f"two generic operations are named {forms.shown(n, forms.NAME_SHOWN)}"
        for n in sorted(set(names))
        if names.count(n) > 1
    ]
    out += [
        f"the layer call {forms.shown(c, forms.NAME_SHOWN)} has no operation"
        for c in calls
        if c not in names
    ]
    return tuple(out)


def joined(
    specs: tuple[Spec, ...], calls: Mapping[str, Callable[..., Any]]
) -> tuple[tuple[Spec, ...], dict[str, Callable[..., Any]]]:
    """`specs` and `calls` as one list, or `ValueError` naming every problem."""
    found = problems(specs, calls)
    if found:
        raise ValueError(forms.bounded("; ".join(found)))
    return specs, dict(calls)


SPECS, _ = joined(
    specs(),
    {name: call for _, part in PARTS for name, call in part.items()},
)
CALLS: Mapping[str, Callable[..., Any]] = ChainMap(*(part for _, part in PARTS))  # type: ignore[arg-type]
"""Every generic operation, and the layer call each one is: read through to each module's own `CALLS`, so
the call run is always the module's own. `SPECS` is the list as loaded, checked whole by `joined`;
`specs()` is the list now, which the catalogue offers and the dispatcher reads."""

__all__ = [
    "ADMISSIONS",
    "CALLS",
    "PARTS",
    "SPECS",
    "THROUGH_STEP",
    "joined",
    "parts",
    "problems",
    "specs",
]

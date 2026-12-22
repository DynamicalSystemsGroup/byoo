"""The generic operations joined: every module's own operations (`SPECS`) and the layer call each one is
(`CALLS`), as one list the catalogue offers and the dispatcher runs (R-5, R-6).

The parts are the core's (`catalogue.GENERIC_SPECS` and `operations.GENERIC`), snapshot and return
(`snapshot`), versioned pairings and migrate (`migrate`), and the work on sets (`bulk`, `flags`, `promote`,
`staleness`). `joined` refuses a list in which an operation has no call, a call has no operation, or two
operations share a name, so no operation is offered that the dispatcher cannot run and none is dropped.

Each generic operation that may change state is one of two kinds. An **admission** (OD1) is an act no
process declares, admitted through MX-8's routine; `ADMISSIONS` names the act it is, which the operator's
grant covers (OP-2, `identity`). A **landing through the step** runs the pairing's declared actions through
the base's step, which decides who may act (`THROUGH_STEP`). Every other generic operation only reads.
"""

from __future__ import annotations

from collections import ChainMap
from collections.abc import Callable, Mapping
from typing import Any

from byoo_surface.layer import (
    bulk,
    catalogue,
    flags,
    migrate,
    operations,
    promote,
    snapshot,
    staleness,
)
from byoo_surface.layer.catalogue import Spec

PARTS: tuple[tuple[tuple[Spec, ...], Mapping[str, Callable[..., Any]]], ...] = (
    (catalogue.GENERIC_SPECS, operations.GENERIC),
    (snapshot.SPECS, snapshot.CALLS),
    (migrate.SPECS, migrate.CALLS),
    (bulk.SPECS, bulk.CALLS),
    (flags.SPECS, flags.CALLS),
    (promote.SPECS, promote.CALLS),
    (staleness.SPECS, staleness.CALLS),
)
"""Each module's operations and calls, in the order offered."""

ADMISSIONS = {"start": "start", "snapshot": "snapshot", "return": "return", "migrate": "migrate"}
"""The generic operations that are admissions (OD1), and the act each is admitted as."""

THROUGH_STEP = frozenset({"bulk-land", "signoff", "promote"})
"""The generic operations that land the pairing's declared actions through the base's step."""


def problems(specs: tuple[Spec, ...], calls: Mapping[str, Callable[..., Any]]) -> tuple[str, ...]:
    """What keeps `specs` and `calls` from being one list: each as a sentence (empty when nothing does)."""
    out = []
    names = [s.source[1] for s in specs]
    for s in specs:
        if s.source[0] != "generic" or not s.name.startswith(catalogue.GENERIC):
            out.append(f"`{s.name}` is not stated as a generic operation")
        if s.source[1] not in calls:
            out.append(f"`{s.name}` has no layer call")
    out += [
        f"two generic operations are named `{n}`" for n in sorted(set(names)) if names.count(n) > 1
    ]
    out += [f"the layer call `{c}` has no operation" for c in calls if c not in names]
    return tuple(out)


def joined(
    specs: tuple[Spec, ...], calls: Mapping[str, Callable[..., Any]]
) -> tuple[tuple[Spec, ...], dict[str, Callable[..., Any]]]:
    """`specs` and `calls` as one list, or `ValueError` naming every problem."""
    found = problems(specs, calls)
    if found:
        raise ValueError("; ".join(found))
    return specs, dict(calls)


SPECS, _ = joined(
    tuple(s for part, _ in PARTS for s in part),
    {name: call for _, part in PARTS for name, call in part.items()},
)
CALLS: Mapping[str, Callable[..., Any]] = ChainMap(*(part for _, part in PARTS))  # type: ignore[arg-type]
"""Every generic operation, and the layer call each one is: read through to each module's own `CALLS`, so
the call run is always the module's own."""

__all__ = ["ADMISSIONS", "CALLS", "PARTS", "SPECS", "THROUGH_STEP", "joined", "problems"]

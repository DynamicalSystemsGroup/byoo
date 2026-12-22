"""One read of an instance at one state version, through the layer, for a product.

`take(session, deliverable)` reads the state, the trajectory with X_P, the findings and the pairing version
through the layer's own read operations, and keeps the read only when all of them were made at the same
version; if the instance moved between them it reads again (at most `RETRIES` times). The records of the
product are the `Deliverable`'s answer over the records at that version; the findings kept are those about a
record in the product, or about no record of the state.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any

from byoo.step import ProcessRecord, TrajectoryEntry
from byoo_surface.layer import operations as ops
from byoo_surface.layer.refusals import SurfaceError
from byoo_surface.layer.session import Session

RETRIES = 3

Deliverable = Callable[[Session, Mapping[str, Mapping[str, Any]]], Mapping[str, Mapping[str, Any]]]
"""Which records of the state at one version are in the product: given the session and the records at that
version, the records to export. The installed pairing's marks answer it (flags and working material left
out); until they do, `whole_state` keeps every record."""


def whole_state(
    session: Session, records: Mapping[str, Mapping[str, Any]]
) -> Mapping[str, Mapping[str, Any]]:
    """The default deliverable: every record of X_D."""
    return records


class ExportFault(Exception):
    """The product could not be read or written; the previous product stands."""


@dataclass(frozen=True)
class Reading:
    """What a product is built from: everything read at one version of one instance."""

    instance: str
    version: str
    digest: str
    entry: str
    made_under: Mapping[str, str]
    current: Mapping[str, str]
    stage: str
    records: Mapping[str, Mapping[str, Any]]
    held: int
    entries: tuple[TrajectoryEntry, ...]
    process: tuple[ProcessRecord, ...]
    findings: tuple[ops.Reported, ...]


def _got(value: Any) -> Any:
    if isinstance(value, SurfaceError):
        raise ExportFault(f"{value.kind}: {value.found}")
    return value


def take(session: Session, deliverable: Deliverable = whole_state) -> Reading:
    """The instance read at one version, with the deliverable's records."""
    for _ in range(RETRIES):
        state = _got(ops.state(session))
        trajectory = _got(ops.trajectory(session))
        findings = _got(ops.findings(session))
        paired = _got(ops.pairing_version(session))
        if not (state.version == trajectory.version == findings.version):
            continue
        records = {k: dict(v) for k, v in deliverable(session, state.records).items()}
        outside = set(state.records) - set(records)
        kept = tuple(r for r in findings.findings if r.finding.record not in outside)
        return Reading(
            instance=session.instance,
            version=state.version,
            digest=state.digest,
            entry=paired.entry,
            made_under=dict(paired.made_under),
            current=dict(paired.current),
            stage=state.stage,
            records=records,
            held=len(state.records),
            entries=tuple(trajectory.entries),
            process=tuple(trajectory.process_records),
            findings=kept,
        )
    raise ExportFault(f"the instance moved under the read {RETRIES} times")


def tied(reading: Reading) -> tuple[tuple[TrajectoryEntry, tuple[ProcessRecord, ...]], ...]:
    """Each landing with the process records that landed with it, in order: the records X_P holds are
    appended in landing order, as many per landing as the attachment names its entry carries."""
    out = []
    rest = list(reading.process)
    for entry in reading.entries:
        n = len(entry.attachments)
        mine, candidate = tuple(rest[:n]), rest[n:]
        if len(mine) == n and all(
            (r.action, r.actor, r.role, r.at, r.name)
            == (entry.action, entry.actor, entry.role, entry.at, name)
            for r, name in zip(mine, entry.attachments, strict=True)
        ):
            rest = candidate
        else:
            mine = ()
        out.append((entry, mine))
    return tuple(out)


def loose(reading: Reading) -> tuple[ProcessRecord, ...]:
    """The process records tied to no landing by `tied` (none, when X_P and the trajectory agree)."""
    used = {id(r) for _, rs in tied(reading) for r in rs}
    return tuple(r for r in reading.process if id(r) not in used)

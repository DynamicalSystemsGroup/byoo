"""One read of an instance at one state version, through the layer, for a product.

`take(session, deliverable)` reads the state, the trajectory with X_P, the findings and the pairing version
through the layer's own read operations, then asks the deliverable which records are in the product. It
keeps the read only when all of them, the deliverable included, were made at the same version; if the
instance moved between them it reads again, at most `RETRIES` times, then raises `ExportFault`.

**The deliverable** is a callable from the session to the records the product presents at one version: an
object with a `version` and `records`, each record with its `name`, its `record`, whether it is `current`,
and `why` not (the shape of the layer's promotion module, which reads its own view, so its version is checked
here). The product presents exactly the records the deliverable gives, each stated current or not with its
reason: nothing it gives is withheld, and nothing it marks not current is shown as current. A deliverable
that answers a surface error leaves the product not current. Without one (`whole_state`), every record of
X_D is presented, all of them current. The findings kept are those about a record in the product, or about
no record of the state.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any

from byoo.step import ProcessRecord, TrajectoryEntry
from byoo_surface.layer import operations as ops
from byoo_surface.layer.refusals import SurfaceError
from byoo_surface.layer.session import Session

RETRIES = 3


@dataclass(frozen=True)
class Presented:
    """One record as the product presents it: current or not, and why not."""

    name: str
    record: Any
    current: bool
    why: str | None = None


@dataclass(frozen=True)
class Delivered:
    """The records the product presents, read at `version`."""

    version: str
    records: tuple[Presented, ...]


Deliverable = Callable[[Session], Any]
"""From a session, the records the product presents at one version: an object with `version` and `records`
(each with `name`, `record`, `current`, `why`), or a surface error."""


def whole_state(session: Session) -> Delivered:
    """The default deliverable: every record of X_D, all of them current."""
    view = session.view()
    copy = view.copy()
    return Delivered(
        view.version(), tuple(Presented(n, r, True) for n, r in sorted(copy.records.items()))
    )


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
    not_current: Mapping[str, str] = field(default_factory=dict)


def _got(value: Any) -> Any:
    if isinstance(value, SurfaceError):
        raise ExportFault(f"{value.kind}: {value.found}")
    return value


def take(session: Session, deliverable: Deliverable = whole_state) -> Reading:
    """The instance read at one version, with the records the deliverable presents."""
    seen: list[str] = []
    for _ in range(RETRIES):
        state = _got(ops.state(session))
        trajectory = _got(ops.trajectory(session))
        findings = _got(ops.findings(session))
        paired = _got(ops.pairing_version(session))
        if not (state.version == trajectory.version == findings.version):
            seen.append(f"state {state.version}, trajectory {trajectory.version}")
            continue
        given = _got(deliverable(session))
        if given.version != state.version:
            seen.append(f"state {state.version}, deliverable {given.version}")
            continue
        records = {p.name: dict(p.record) for p in given.records}
        not_current = {p.name: p.why or "" for p in given.records if not p.current}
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
            not_current=not_current,
        )
    raise ExportFault(f"the reads disagreed on the version {RETRIES} times: " + "; ".join(seen))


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

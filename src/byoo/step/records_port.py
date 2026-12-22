"""A trial port whose X_P is WP5d's records store (OD3 (b)).

The domain records and the stage are held as the in-memory port holds them; what lands in X_P and the
trajectory are records of the store, appended together and all or nothing (`byoo.records.batch`):

- a signature (an attachment of kind attestation, PC-26) is a `SignOff` with a `Participation` (WP5d's
  kinds): the sign-off holds what it attests (`over`), the content (`note`), the identity (`by`), the role,
  the time, and the action, the attachment's name and, when given, the guidance version (PC-27); the
  participation names the identity and role that signed;
- any other attachment that lands is an `Attached` record (action, name, content);
- each landed action is a `Landed` record (MX-9), with its parameters (`params`, SN-15).

`STEP_KINDS` is the store's kind registry for this: WP5d's five kinds, `SignOff` taking the three optional
fields above, and the two kinds added. A replacement writes the state first and then the records; a failure
in either leaves both as they were. Every record carries `seq`, the place of its landing in the trajectory,
so that the trajectory reads back in the order it was made whatever the times.
"""

from __future__ import annotations

import copy as _copy
import json
from collections.abc import Sequence
from typing import Any

from byoo.records import KINDS, Field, FieldType, KindRegistry, KindSpec, Record, RecordStore
from byoo.records.batch import append_together
from byoo.step.judge import Finding
from byoo.step.state import InMemoryTrialPort, ProcessRecord, TrajectoryEntry, TrialCopy

TEXT = Field(FieldType.TEXT)
SIGNED = "SignOff"
TAKEN = "Participation"
ATTACHED = "Attached"
LANDED = "Landed"


def _kinds() -> KindRegistry:
    specs = []
    for spec in KINDS:
        if spec.name == SIGNED:
            spec = KindSpec(
                SIGNED,
                required=spec.required,
                optional={
                    **spec.optional,
                    "action": TEXT,
                    "name": TEXT,
                    "version": TEXT,
                    "seq": TEXT,
                },
            )
        specs.append(spec)
    specs.append(
        KindSpec(ATTACHED, required={"action": TEXT, "name": TEXT, "content": TEXT, "seq": TEXT})
    )
    specs.append(
        KindSpec(
            LANDED,
            required={"action": TEXT, "seq": TEXT},
            optional={"decider": TEXT, "attachments": TEXT, "findings": TEXT, "params": TEXT},
        )
    )
    return KindRegistry(specs)


STEP_KINDS = _kinds()


class RecordsTrialPort(InMemoryTrialPort):
    """The in-memory port's state, with X_P and the trajectory in a records store whose kinds are
    `STEP_KINDS` (`RecordStore(directory, Declaration(kinds=STEP_KINDS))`)."""

    def __init__(
        self, store: RecordStore, stage: str = "", records: dict[str, dict[str, Any]] | None = None
    ):
        registry = store.declaration.registry
        missing = [k for k in (SIGNED, TAKEN, ATTACHED, LANDED) if k not in registry]
        if missing or "seq" not in registry[SIGNED].fields():
            raise ValueError(
                "the store's kinds are not STEP_KINDS: "
                + (", ".join(missing) or "SignOff without its added fields")
            )
        super().__init__(stage, records)
        self.store = store

    # reads
    def _held(self) -> tuple[Record, ...]:
        return self.store.records()

    def trajectory(self) -> tuple[TrajectoryEntry, ...]:
        rows = sorted((r for r in self._held() if r.kind == LANDED), key=lambda r: r["seq"])
        return tuple(_entry(r) for r in rows)

    def process_records(self) -> tuple[ProcessRecord, ...]:
        rows = sorted(
            (r for r in self._held() if r.kind in (ATTACHED, SIGNED) and r.get("seq")),
            key=lambda r: r["seq"],
        )
        return tuple(_process(r) for r in rows)

    # the replacement
    def replace(
        self, copy: TrialCopy, records: Sequence[ProcessRecord], entry: TrajectoryEntry
    ) -> None:
        stage, held = self.stage, _copy.deepcopy(self.records)
        try:
            self._apply_state(copy)
            append_together(self.store, self._records_of(records, entry))
        except BaseException:
            self.stage = stage
            self.records.clear()
            self.records.update(held)
            raise

    def _records_of(self, records: Sequence[ProcessRecord], entry: TrajectoryEntry) -> list[Record]:
        n = sum(1 for r in self._held() if r.kind == LANDED) + 1
        out: list[Record] = []
        for i, p in enumerate(records, start=1):
            seq = f"{n:08d}.{i:03d}"
            common = {"at": p.at, "by": p.actor, "role": p.role}
            if p.attests:
                off = Record(
                    SIGNED,
                    _given(
                        {
                            **common,
                            "over": p.over,
                            "note": p.content,
                            "action": p.action,
                            "name": p.name,
                            "version": p.guidance_version,
                            "seq": seq,
                        }
                    ),
                )
                out.append(off)
                out.append(
                    Record(TAKEN, {"at": p.at, "signoff": off.id, "who": p.actor, "role": p.role})
                )
            else:
                out.append(
                    Record(
                        ATTACHED,
                        _given(
                            {
                                **common,
                                "action": p.action,
                                "name": p.name,
                                "content": p.content,
                                "seq": seq,
                            }
                        ),
                    )
                )
        landed = {
            "at": entry.at,
            "by": entry.actor,
            "role": entry.role,
            "action": entry.action,
            "seq": f"{n:08d}",
            "decider": entry.decider,
            "attachments": json.dumps(list(entry.attachments)) if entry.attachments else None,
            "findings": json.dumps([_finding_data(f) for f in entry.findings], sort_keys=True)
            if entry.findings
            else None,
            "params": entry.params or None,
        }
        out.append(Record(LANDED, _given(landed)))
        return out


def _given(fields: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in fields.items() if v is not None}


def _finding_data(f: Finding) -> dict[str, Any]:
    return {
        "kind": f.kind,
        "id": f.id,
        "record": f.record,
        "tier": f.tier,
        "sense": f.sense,
        "message": f.message,
        "place": f.place,
        "coupling": f.coupling,
        "status": f.status,
    }


def _entry(r: Record) -> TrajectoryEntry:
    findings = r.get("findings")
    attachments = r.get("attachments")
    return TrajectoryEntry(
        action=r["action"],
        actor=r.get("by"),
        role=r.get("role"),
        decider=r.get("decider"),
        at=r["at"],
        attachments=tuple(json.loads(attachments)) if attachments else (),
        findings=tuple(Finding(**d) for d in json.loads(findings)) if findings else (),
        params=r.get("params") or "",
    )


def _process(r: Record) -> ProcessRecord:
    if r.kind == SIGNED:
        return ProcessRecord(
            name=r["name"],
            content=r.get("note"),
            action=r["action"],
            actor=r.get("by"),
            role=r.get("role"),
            at=r["at"],
            attests=True,
            over=r["over"],
            guidance_version=r.get("version"),
        )
    return ProcessRecord(
        name=r["name"],
        content=r["content"],
        action=r["action"],
        actor=r.get("by"),
        role=r.get("role"),
        at=r["at"],
    )


__all__ = ["STEP_KINDS", "RecordsTrialPort"]

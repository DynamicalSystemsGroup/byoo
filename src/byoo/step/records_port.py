"""A trial port whose X_P is WP5d's records store (OD3 (b)).

The domain records and the stage are held as the in-memory port holds them; what lands in X_P and the
trajectory are records of the store, appended together and all or nothing (`byoo.records.batch`):

- a signature (an attachment of kind attestation, PC-26) is a `SignOff` with a `Participation` (WP5d's
  kinds): the sign-off holds what it attests (`over`), the content (`note`), the identity (`by`), the role,
  the time, and the action, the attachment's name and, when given, the guidance version (PC-27); the
  participation names the identity and role that signed;
- any other attachment that lands is an `Attached` record (action, name, content);
- each landed action is a `Landed` record (MX-9), with its parameters (`params`, SN-15).

`STEP_KINDS` is the store's kind registry for this: WP5d's five kinds, `SignOff` taking the optional fields
above, and the two kinds added. A replacement writes the state first and then the records; a failure
in either leaves both as they were. Every record carries `seq`, the place of its landing in the trajectory,
so that the trajectory reads back in the order it was made whatever the times.

A content (an attachment's `content`, an attestation's `note`, a landing's `params`) reads back equal to the
value given, of the same kind (SN-19). An ordinary text, one a text field of the store takes (non-blank, no
control character the store refuses), is written as it is, byte for byte as before. Any other content (a
mapping, a sequence, a number, a truth value, an empty or blank text, a text with such a control character) is
written as tagged JSON and the record names that field in `typed`: a list is an array, a tuple is
`{"tuple": [...]}`, a set `{"set": [...]}` and a frozenset `{"frozenset": [...]}` with the elements sorted by
their written form, bytes `{"bytes": "<base64>"}`, a mapping is `{"map": [[key, value], ...]}` with its pairs
sorted by the written key (key order is not part of a mapping's equality, and the same mapping writes the same
bytes), an integer of more than 64 bits `{"int": "<hex>"}` (whatever the interpreter's digit limit), and every
other text, number, truth value and none is JSON's own, written in ASCII. A field is read as tagged JSON only when
its record names it in `typed`, a field no record held before; so a text that looks like tagged JSON reads back as
that text, and a record written before reads back as it did. Only the canonical plain copy of a content is read
(`byoo.step.canonical`, the step's boundary); what cannot be copied is refused with PC-25's `DECLARATION_UNMET`
naming the field, and nothing is written.
"""

from __future__ import annotations

import base64
import binascii
import copy as _copy
import json
import re
from collections.abc import Mapping, Sequence
from typing import Any

from byoo.kinds_of import kind_among
from byoo.process import RefusalKind
from byoo.records import (
    KINDS,
    Field,
    FieldType,
    KindRegistry,
    KindSpec,
    Record,
    RecordStore,
    Refused,
    StoreError,
    takes_text,
)
from byoo.records.batch import append_together
from byoo.shown import LISTED, bounded_text, shown_list, sorted_names
from byoo.step.canonical import Uncopyable, canonical
from byoo.step.judge import Finding
from byoo.step.state import InMemoryTrialPort, ProcessRecord, TrajectoryEntry, TrialCopy

TEXT = Field(FieldType.TEXT)
SIGNED = "SignOff"
TAKEN = "Participation"
ATTACHED = "Attached"
LANDED = "Landed"
TYPED = "typed"
"""The field of a record that names its one field written as tagged JSON (absent: every field is as written)."""


def _typed(name: str) -> Field:
    return Field(FieldType.TEXT, choices=frozenset({name}))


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
                    TYPED: _typed("note"),
                },
            )
        specs.append(spec)
    specs.append(
        KindSpec(
            ATTACHED,
            required={"action": TEXT, "name": TEXT, "content": TEXT, "seq": TEXT},
            optional={TYPED: _typed("content")},
        )
    )
    specs.append(
        KindSpec(
            LANDED,
            required={"action": TEXT, "seq": TEXT},
            optional={
                "decider": TEXT,
                "attachments": TEXT,
                "findings": TEXT,
                "params": TEXT,
                TYPED: _typed("params"),
            },
        )
    )
    return KindRegistry(specs)


STEP_KINDS = _kinds()


class RecordsTrialPort(InMemoryTrialPort):
    """The in-memory port's state, with X_P and the trajectory in a records store whose kinds are
    `STEP_KINDS` (`RecordStore(directory, Declaration(kinds=STEP_KINDS))`)."""

    def __init__(
        self,
        store: RecordStore,
        stage: str = "",
        records: dict[str, dict[str, Any]] | None = None,
        status_fields: Mapping[str, str] | None = None,
    ):
        registry = store.declaration.registry
        missing = [k for k in (SIGNED, TAKEN, ATTACHED, LANDED) if k not in registry]
        if missing or any(
            f not in registry[k].fields()
            for k, f in ((SIGNED, "seq"), (SIGNED, TYPED), (ATTACHED, TYPED), (LANDED, TYPED))
        ):
            raise ValueError(
                "the store's kinds are not STEP_KINDS: "
                + (", ".join(missing) or "a kind without its added fields")
            )
        super().__init__(stage, records, status_fields)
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
                            **_written("note", p.content, SIGNED),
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
                                **_written("content", p.content, ATTACHED),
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
            **_written("params", entry.params or None, LANDED),
        }
        out.append(Record(LANDED, _given(landed)))
        return out


def _written(name: str, value: Any, kind: str) -> dict[str, Any]:
    """The fields that hold `value` in field `name`: itself when it is an ordinary text, else its tagged JSON
    and `typed` naming the field; none for None (an absent content). The value is first copied to its
    canonical plain form (`byoo.step.canonical`, as the step copies it), and only the copy is read."""
    if value is None:
        return {}
    where = f"{kind} field `{name}`"
    try:
        plain = canonical(value)
    except Uncopyable as err:
        raise _refused(err.found_at(where), where) from None
    if takes_text(plain):
        return {name: plain}
    return {name: _dumps(_tag(plain)), TYPED: name}


def _dumps(value: Any) -> str:
    return json.dumps(value, ensure_ascii=True, separators=(",", ":"))


_TAKEN = (
    "a content that is a text, a number, a truth value, none, bytes, or a list, tuple, set, frozenset or "
    "mapping of these (with no cycle)"
)
_SMALL_BITS = 64
"""An integer of more bits is written in hexadecimal, `{"int": "<hex>"}`: hexadecimal is written and read
whatever the interpreter's digit limit for decimal text, and a decimal of at most 64 bits (20 digits) is too."""
_HEX = re.compile(r"-?[1-9a-f][0-9a-f]*")


def _tag(value: Any) -> Any:
    """A canonical plain value (builtins only, a tree at most `CONTENT_DEPTH` deep) as tagged JSON."""
    kind = type(value)
    if kind is int and value.bit_length() > _SMALL_BITS:
        return {"int": format(value, "x")}
    if value is None or kind_among(kind, (bool, int, float, str)):
        return value
    if kind is bytes:
        return {"bytes": base64.b64encode(value).decode("ascii")}
    if kind is list:
        return [_tag(v) for v in value]
    if kind is tuple:
        return {"tuple": [_tag(v) for v in value]}
    if kind_among(kind, (set, frozenset)):
        tag = "frozenset" if kind is frozenset else "set"
        return {tag: sorted([_tag(v) for v in value], key=_dumps)}
    pairs = [[_tag(k), _tag(v)] for k, v in value.items()]  # a dict, the copy's one other kind
    return {"map": sorted(pairs, key=lambda pair: _dumps(pair[0]))}


def _refused(found: str, where: str) -> Refused:
    """PC-25's `DECLARATION_UNMET` (PC-32: what lands in X_P), in the store's found, where, required form."""
    return Refused(found, where, _TAKEN, RefusalKind.DECLARATION_UNMET)


def _untag(value: Any) -> Any:
    if isinstance(value, list):
        return [_untag(v) for v in value]
    if isinstance(value, dict):
        if value.keys() == {"tuple"} and isinstance(value["tuple"], list):
            return tuple([_untag(v) for v in value["tuple"]])
        if value.keys() == {"map"} and isinstance(value["map"], list):
            return {_untag(k): _untag(v) for k, v in value["map"]}
        if value.keys() == {"set"} and isinstance(value["set"], list):
            return {_untag(v) for v in value["set"]}  # a set comprehension: no frame of its own
        if value.keys() == {"frozenset"} and isinstance(value["frozenset"], list):
            return frozenset([_untag(v) for v in value["frozenset"]])
        if value.keys() == {"bytes"} and isinstance(value["bytes"], str):
            return base64.b64decode(value["bytes"], validate=True)
        if (
            value.keys() == {"int"}
            and isinstance(value["int"], str)
            and _HEX.fullmatch(value["int"])
        ):
            return int(value["int"], 16)
        raise ValueError(
            bounded_text(
                f"an object that is not a tagged value: {shown_list(sorted_names(value), limit=LISTED)}"
            )
        )
    return value


def _read(r: Record, name: str) -> Any:
    """The content field `name` of a record as it was given: decoded when the record names it in `typed`."""
    value = r.get(name)
    if value is None or r.get(TYPED) != name:
        return value
    try:
        return _untag(json.loads(value))
    except (ValueError, TypeError, binascii.Error) as err:
        raise StoreError(f"record {r.id}: field `{name}` is not tagged JSON ({err})") from None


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
        params=_read(r, "params") or "",
    )


def _process(r: Record) -> ProcessRecord:
    if r.kind == SIGNED:
        return ProcessRecord(
            name=r["name"],
            content=_read(r, "note"),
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
        content=_read(r, "content"),
        action=r["action"],
        actor=r.get("by"),
        role=r.get("role"),
        at=r["at"],
    )


__all__ = ["STEP_KINDS", "RecordsTrialPort"]

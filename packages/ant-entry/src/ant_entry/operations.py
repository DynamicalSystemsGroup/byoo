"""The domain side's operations for ANT's writing actions: plain functions on the step's trial copy.

The step hands each operation a trial copy (`copy.records`, record name -> plain dict) and the request's
parameters, and the operation changes the copy in place (`byoo.step.Operation`). A record in the copy has the
form `cases.py` reads: `{"type": <ant-rdf class local name>, "fields": {<field key>: [values]}, "scope":
{<dimension>: <member or members>}}`, a value being text or `{"@id": <IRI>}`.

- `ingest` writes a batch of candidates (`params["candidates"]`, name -> record). A candidate whose name the
  state already holds is merged into it, field values and scope members unioned: ant-rdf's ingest appends the
  candidate's statements to the perspective's file, and the case is read as the union of its files. A
  candidate of another type than the record it names is an error (a subject of two types is no record).
- `upload` registers an inscription (`params["name"]`, `params["record"]`).
- `create_record` adds one record; a name the state holds is an error.
- `edit_record` replaces the values of the fields given (`params["fields"]`); an empty list removes a field.
- `remove_record` removes one record.

`edit_record` and `remove_record` on a name the state does not hold are refused in a plain text naming the record
(a `ValueError`, which the surface reports with the operation's own message).
- `waive` writes nothing: a waiver lands through the step as a landing of `waive` (its parameters name the
  finding, its justification and expiry land in X_P); the action needs no operation (PC-13), and this no-op
  is kept so that the entry's operations stay one per declared action.

`batch` and `candidate` build the parameters of an ingest. The actions each operation serves are the writing
actions of the process entry (`process.WRITES`), one operation each.
"""

from __future__ import annotations

import copy as _copy
import json
from collections.abc import Iterable, Mapping
from typing import Any

from byoo.shown import quoted


def _key(value: Any) -> str:
    return json.dumps(value, sort_keys=True)


def union(a: Iterable[Any], b: Iterable[Any]) -> list[Any]:
    """The values of `a` and `b`, each once, in a fixed order."""
    held = {_key(v): v for v in (*a, *b)}
    return [held[k] for k in sorted(held)]


def _members(value: Any) -> list[Any]:
    return list(value) if isinstance(value, list | tuple) else [value]


def merge(held: Mapping[str, Any], more: Mapping[str, Any]) -> dict[str, Any]:
    """`held` with `more` merged in: the same type, field values and scope members unioned."""
    if held["type"] != more["type"]:
        raise ValueError(
            f"a candidate of type {more['type']!r} names a record of type {held['type']!r}"
        )
    out = _copy.deepcopy(dict(held))
    fields = out.setdefault("fields", {})
    for key, values in more.get("fields", {}).items():
        fields[key] = union(fields.get(key, []), values)
    scope = out.setdefault("scope", {})
    for dim, member in more.get("scope", {}).items():
        if dim not in scope:
            scope[dim] = _copy.deepcopy(member)
        elif isinstance(scope[dim], list) or isinstance(member, list):
            scope[dim] = union(_members(scope[dim]), _members(member))
        elif scope[dim] != member:
            scope[dim] = union([scope[dim]], [member])
    return out


def ingest(copy, params: Mapping[str, Any]) -> None:
    for name, record in params["candidates"].items():
        held = copy.records.get(name)
        copy.records[name] = _copy.deepcopy(dict(record)) if held is None else merge(held, record)


def upload(copy, params: Mapping[str, Any]) -> None:
    create_record(copy, params)


def create_record(copy, params: Mapping[str, Any]) -> None:
    name = params["name"]
    if name in copy.records:
        raise ValueError(f"record {name!r} exists")
    copy.records[name] = _copy.deepcopy(dict(params["record"]))


def _held(copy, name: Any) -> dict[str, Any]:
    """The record the state holds under `name`; a name it does not hold is refused in a plain text naming it."""
    try:
        return copy.records[name]
    except (KeyError, TypeError):
        raise ValueError(f"no record {quoted(name)} in this state") from None


def edit_record(copy, params: Mapping[str, Any]) -> None:
    fields = _held(copy, params["name"]).setdefault("fields", {})
    for key, values in params["fields"].items():
        if values:
            fields[key] = list(values)
        else:
            fields.pop(key, None)


def remove_record(copy, params: Mapping[str, Any]) -> None:
    _held(copy, params["name"])
    del copy.records[params["name"]]


def waive(copy, params: Mapping[str, Any]) -> None:
    return None


OPERATIONS = {
    "ingest": ingest,
    "upload": upload,
    "create_record": create_record,
    "edit_record": edit_record,
    "remove_record": remove_record,
    "waive": waive,
}
"""Each writing action of the process entry and its operation."""


def iri(value: str) -> dict[str, str]:
    """A value that is an IRI, as a record holds it."""
    return {"@id": value}


def candidate(
    type_: str, fields: Mapping[str, Any], scope: Mapping[str, Any] | None = None
) -> dict[str, Any]:
    """One candidate record: its type (a class local name), its field values (one value or a list) and its
    scope."""
    return {
        "type": type_,
        "fields": {k: union([], _members(v)) for k, v in fields.items()},
        "scope": dict(scope or {}),
    }


def batch(source: str, candidates: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    """The parameters of an ingest: the notes it came from, the candidates, and the records it names."""
    return {
        "source": source,
        "candidates": {n: dict(c) for n, c in candidates.items()},
        "records": sorted(candidates),
    }

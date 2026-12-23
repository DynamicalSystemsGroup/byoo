"""The catalogue rendered as MCP tools, and an outcome rendered as a tool result: plain data, no SDK.

`tool(spec)` renders one operation specification of the layer's catalogue as a tool: its name, a description
(the specification's, with what it returns), an input schema built from its parameters, a hint that says
whether it may change state, and, under `_meta`, the specification itself (its parameters with their kinds
and requirements, what it returns and its source), so that `specs(tools)` reads the catalogue back from a
`tools/list` answer (R-6) and a reference can be rendered from it.

The input schema describes and never gates (design 5.2). Each parameter is a property with its description;
a text or a handle is typed as a string and an object as an object; an attachment is untyped, since the
pairing's step decides what its content may be. No property carries a set of allowed values, a pattern or a
constant, so a value the pairing did not declare still reaches the base and comes back as the base's own
refusal. `required` lists only the parameters the layer itself needs to run a call (such as `mode`): a
declared attachment is never in it, whatever its declared requirement, because the base checks attachments
when an action lands and lists the missing ones at a trial; its requirement is stated in its description and
in `_meta`.

`result(outcome)` renders whatever the layer returned with the layer's one encoder (`refusals.encode`): the
whole encoded object is the structured content, and its JSON text is the content. A base refusal or a surface
error is marked as an error result (`is_error`), with every field it has (kind, found, where, required, and
the rest), never flattened to a message.
"""

from __future__ import annotations

import json
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Any

from byoo_surface.layer import catalogue
from byoo_surface.layer.refusals import RESULT, encode

META = "byoo-surface/operation"
"""The `_meta` key under which a tool carries its operation specification."""

TYPES = {"text": "string", "handle": "string", "object": "object"}
"""The JSON type of each kind of parameter; a kind not listed (an attachment) is left untyped."""


def _property(p: catalogue.Parameter) -> dict[str, Any]:
    need = "required" if p.required else "optional"
    out: dict[str, Any] = {"description": f"{p.description} ({p.kind}, {need})"}
    if p.kind in TYPES:
        out["type"] = TYPES[p.kind]
    return out


def schema(spec: catalogue.Spec) -> dict[str, Any]:
    """The input schema of `spec`: one property per parameter; required only what the layer needs."""
    out: dict[str, Any] = {
        "type": "object",
        "properties": {p.name: _property(p) for p in spec.parameters},
    }
    needed = [p.name for p in spec.parameters if p.required and p.kind != catalogue.ATTACHMENT]
    if needed:
        out["required"] = needed
    return out


def _meta(spec: catalogue.Spec) -> dict[str, Any]:
    return {
        "parameters": [
            {"name": p.name, "kind": p.kind, "required": p.required, "description": p.description}
            for p in spec.parameters
        ],
        "returns": spec.returns,
        "changes_state": spec.changes_state,
        "source": list(spec.source),
        "description": spec.description,
    }


WRITES_FILES = frozenset({("generic", "export")})
"""The operations that change no instance state but write files (the product folder): not read-only for a
client that treats read-only tools as safe to call unasked, and idempotent, since the same state builds the same product."""


def _annotations(spec: catalogue.Spec) -> dict[str, bool]:
    if spec.source in WRITES_FILES:
        return {"readOnlyHint": False, "idempotentHint": True}
    return {"readOnlyHint": not spec.changes_state}


def tool(spec: catalogue.Spec) -> dict[str, Any]:
    """One operation of the catalogue as an MCP tool, in the protocol's field names."""
    return {
        "name": spec.name,
        "description": f"{spec.description} Returns: {spec.returns}.",
        "inputSchema": schema(spec),
        "annotations": _annotations(spec),
        "_meta": {META: _meta(spec)},
    }


def tools(specs: Iterable[catalogue.Spec]) -> list[dict[str, Any]]:
    """The catalogue as tools, in the catalogue's order."""
    return [tool(s) for s in specs]


def spec(listed: Mapping[str, Any]) -> catalogue.Spec:
    """The operation specification a listed tool carries (the inverse of `tool`)."""
    m = listed["_meta"][META]
    return catalogue.Spec(
        listed["name"],
        m["description"],
        tuple(
            catalogue.Parameter(p["name"], p["kind"], p["required"], p["description"])
            for p in m["parameters"]
        ),
        m["returns"],
        m["changes_state"],
        tuple(m["source"]),
    )


def specs(listed: Iterable[Mapping[str, Any]]) -> tuple[catalogue.Spec, ...]:
    """The catalogue read back from a `tools/list` answer."""
    return tuple(spec(t) for t in listed)


@dataclass(frozen=True)
class Rendered:
    """A tool result: whether it is an error result, the structured content and its text."""

    is_error: bool
    structured: dict[str, Any]
    text: str


def _written(value: Any) -> Any:
    """`value` (decoded JSON) with each lone surrogate in a text written as its escape (`\\ud800`): a text that
    UTF-8 cannot encode never reaches the transport."""
    if isinstance(value, str):
        return value.encode("utf-8", "backslashreplace").decode("utf-8")
    if isinstance(value, dict):
        return {_written(k): _written(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_written(v) for v in value]
    return value


def result(outcome: Any) -> Rendered:
    """What the layer returned, as a tool result: the encoded object whole, an error when not a result."""
    encoded = _written(json.loads(json.dumps(encode(outcome), default=str)))
    return Rendered(
        encoded["outcome"] != RESULT,
        encoded,
        json.dumps(encoded, ensure_ascii=False, sort_keys=True),
    )

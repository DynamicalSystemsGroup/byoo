"""The Turtle product: the records and the provenance of one reading, in byoo's own terms.

A small writer of its own, so its bytes are fixed by this module alone: three prefixes in a fixed order, one
block per subject, subjects and their statements in a fixed order (records by id, fields by name, landings
and their attachments in trajectory order, findings in the layer's order), and no blank node: every node is
named from the instance and the ids it carries, percent-encoded.

The terms (`urn:byoo:surface:`):

- the product (`Product`): `instance`, `stateVersion`, `digest`, `entry`, `madeUnder` and `current` (the
  pairing version, as JSON), `stage`, `recordsInState`, `recordsInProduct`;
- each record of the product (`Record`): `id`, and one `field` per field, each with its `name` and `value`
  as the record holds it (a status is a field like any other, stated as it is);
- each landing of the trajectory (`Landing`): `position`, `action`, `actor`, `role`, `decider`, `at`,
  `attachmentNames` (JSON), `findingCount`, and `attached`: each process record that landed with it, with
  its `position`, `name`, `content`, `action`, `actor`, `role`, `at`, `attests`, `over` and
  `guidanceVersion`; a process record tied to no landing is a `Loose` record with the same terms;
- each finding of the state (`Finding`): `position`, `kind`, `findingId`, `record`, `tier`, `sense`,
  `message`, `place`, `waived`, `waiver`.

A value that is text is a plain literal; a whole number, a number and a truth value are typed with XML
Schema; anything else (a list, a mapping, none) is canonical JSON typed `rdf:JSON`. A term with no value
(no decider, no actor) is left out.
"""

from __future__ import annotations

import json
import math
from collections.abc import Iterable, Mapping
from typing import Any
from urllib.parse import quote

from byoo.step import ProcessRecord
from byoo_surface.export.reading import Reading, loose, tied
from byoo_surface.layer.refusals import data

TERMS = "urn:byoo:surface:"
RDF = "http://www.w3.org/1999/02/22-rdf-syntax-ns#"
XSD = "http://www.w3.org/2001/XMLSchema#"
PREFIXES = (("by", TERMS), ("rdf", RDF), ("xsd", XSD))
FORM = "text/turtle"
NAME = "product.ttl"

_ESCAPES = {"\\": "\\\\", '"': '\\"', "\n": "\\n", "\r": "\\r", "\t": "\\t"}


def _q(text: str) -> str:
    return quote(str(text), safe="")


def _string(text: str) -> str:
    out = []
    for ch in text:
        if ch in _ESCAPES:
            out.append(_ESCAPES[ch])
        elif ord(ch) < 0x20 or ord(ch) == 0x7F or 0xD800 <= ord(ch) <= 0xDFFF:
            out.append(f"\\u{ord(ch):04X}")
        else:
            out.append(ch)
    return '"' + "".join(out) + '"'


def canonical(value: Any) -> str:
    """`value` as canonical JSON: sorted keys, no spaces, non-ASCII kept."""
    return json.dumps(data(value), sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def literal(value: Any) -> str:
    """`value` as a Turtle literal."""
    if isinstance(value, str):
        return _string(value)
    if isinstance(value, bool):
        return f'"{"true" if value else "false"}"^^xsd:boolean'
    if isinstance(value, int):
        return f'"{value}"^^xsd:integer'
    if isinstance(value, float):
        if math.isnan(value):
            text = "NaN"
        elif math.isinf(value):
            text = "INF" if value > 0 else "-INF"
        else:
            text = repr(value)
        return f'"{text}"^^xsd:double'
    return _string(canonical(value)) + "^^rdf:JSON"


def node(reading: Reading, *parts: Any) -> str:
    """The name of a node of the product: the instance and the parts, each percent-encoded."""
    tail = "".join(f":{_q(p)}" for p in parts)
    return f"<{TERMS}x:{_q(reading.instance)}{tail}>"


def _block(subject: str, kind: str, statements: Iterable[tuple[str, str]]) -> str:
    lines = [f"{subject} a by:{kind}"]
    lines.extend(f"    by:{p} {o}" for p, o in statements)
    return " ;\n".join(lines) + " .\n"


def _known(pairs: Iterable[tuple[str, Any]]) -> list[tuple[str, str]]:
    return [(p, literal(v)) for p, v in pairs if v is not None]


def _attached(subject: str, kind: str, position: int, r: ProcessRecord) -> str:
    return _block(
        subject,
        kind,
        _known(
            [
                ("position", position),
                ("name", r.name),
                ("content", r.content),
                ("action", r.action),
                ("actor", r.actor),
                ("role", r.role),
                ("at", r.at),
                ("attests", r.attests),
                ("over", r.over or None),
                ("guidanceVersion", r.guidance_version),
            ]
        ),
    )


def _records(reading: Reading, records: Mapping[str, Mapping[str, Any]]) -> list[str]:
    blocks = []
    for rid in sorted(records):
        fields = records[rid]
        subject = node(reading, "record", rid)
        names = sorted(fields)
        refs = [("field", node(reading, "record", rid, "field", f)) for f in names]
        blocks.append(_block(subject, "Record", [("id", literal(rid)), *refs]))
        for f in names:
            blocks.append(
                _block(
                    node(reading, "record", rid, "field", f),
                    "Field",
                    [("name", literal(f)), ("value", literal(fields[f]))],
                )
            )
    return blocks


def render(reading: Reading) -> bytes:
    """The Turtle product of `reading`, as UTF-8 bytes."""
    head = "".join(f"@prefix {p}: <{iri}> .\n" for p, iri in PREFIXES)
    blocks = [
        _block(
            node(reading),
            "Product",
            _known(
                [
                    ("instance", reading.instance),
                    ("stateVersion", reading.version),
                    ("digest", reading.digest),
                    ("entry", reading.entry),
                    ("stage", reading.stage),
                    ("recordsInState", reading.held),
                    ("recordsInProduct", len(reading.records)),
                ]
            )
            + [
                ("madeUnder", literal(dict(reading.made_under))),
                ("current", literal(dict(reading.current))),
            ],
        )
    ]
    blocks.extend(_records(reading, reading.records))
    for n, (entry, records) in enumerate(tied(reading), start=1):
        subject = node(reading, "landing", f"{n:06d}")
        attached = [
            ("attached", node(reading, "landing", f"{n:06d}", "attached", f"{k:03d}"))
            for k in range(1, len(records) + 1)
        ]
        blocks.append(
            _block(
                subject,
                "Landing",
                _known(
                    [
                        ("position", n),
                        ("action", entry.action),
                        ("actor", entry.actor),
                        ("role", entry.role),
                        ("decider", entry.decider),
                        ("at", entry.at),
                        ("findingCount", len(entry.findings)),
                    ]
                )
                + [("attachmentNames", literal(list(entry.attachments)))]
                + attached,
            )
        )
        for k, r in enumerate(records, start=1):
            blocks.append(
                _attached(
                    node(reading, "landing", f"{n:06d}", "attached", f"{k:03d}"), "Attached", k, r
                )
            )
    for k, r in enumerate(loose(reading), start=1):
        blocks.append(_attached(node(reading, "loose", f"{k:06d}"), "Loose", k, r))
    for k, got in enumerate(reading.findings, start=1):
        f = got.finding
        blocks.append(
            _block(
                node(reading, "finding", f"{k:06d}"),
                "Finding",
                _known(
                    [
                        ("position", k),
                        ("kind", f.kind),
                        ("findingId", f.id),
                        ("record", f.record),
                        ("tier", f.tier),
                        ("sense", f.sense),
                        ("message", f.message),
                        ("place", f.place),
                        ("waived", got.waived),
                        ("waiver", got.waiver),
                    ]
                ),
            )
        )
    return (head + "\n" + "\n".join(blocks)).encode("utf-8")

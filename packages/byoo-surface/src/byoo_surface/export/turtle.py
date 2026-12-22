"""The Turtle product: the records and the provenance of one reading, in byoo's own terms, serialised by
rdflib's own Turtle writer (the stable tool the workspace already locks).

The graph is built with rdflib's terms and written by its Turtle serialiser, which escapes every literal and
writes subjects, predicates and objects in sorted order, so the bytes depend on the triples alone. The
prefixes are bound by name on a graph that binds none of its own (`by`, `rdf`, `xsd`), so no generated prefix
appears. There is no blank node: every node is named here, from the instance and the ids it carries, each
percent-encoded so that any id forms a valid IRI (rdflib does not check the IRIs it is given). Since the
serialiser sorts, nothing depends on the order the triples are added in or the records were written in.

The terms (`urn:byoo:surface:`):

- the product (`Product`): `instance`, `stateVersion`, `digest`, `entry`, `madeUnder` and `current` (the
  pairing version, as JSON), `stage`, `recordsInState`, `recordsInProduct`;
- each record of the product (`Record`): `id`, `isCurrent` and, when it is not current, `whyNotCurrent` (as
  the deliverable presents it), and one `field` per field, each with its `name` and `value` as the record
  holds it (a status is a field like any other, stated as it is);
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
from collections.abc import Iterable
from typing import Any
from urllib.parse import quote

from rdflib import RDF, XSD, Graph, Literal, Namespace, URIRef

from byoo.step import ProcessRecord
from byoo_surface.export.reading import Reading, loose, tied
from byoo_surface.layer.refusals import data

TERMS = "urn:byoo:surface:"
BY = Namespace(TERMS)
PREFIXES = (("by", BY), ("rdf", RDF), ("xsd", XSD))
FORM = "text/turtle"
NAME = "product.ttl"

Triple = tuple[URIRef, URIRef, URIRef | Literal]


def canonical(value: Any) -> str:
    """`value` as canonical JSON: sorted keys, no spaces, non-ASCII kept."""
    return json.dumps(data(value), sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def literal(value: Any) -> Literal:
    """`value` as an rdflib literal."""
    if isinstance(value, str):
        return Literal(value)
    if isinstance(value, bool):
        return Literal("true" if value else "false", datatype=XSD.boolean)
    if isinstance(value, int):
        return Literal(str(value), datatype=XSD.integer)
    if isinstance(value, float):
        if math.isnan(value):
            text = "NaN"
        elif math.isinf(value):
            text = "INF" if value > 0 else "-INF"
        else:
            text = repr(value)
        return Literal(text, datatype=XSD.double)
    return Literal(canonical(value), datatype=RDF.JSON)


def node(reading: Reading, *parts: Any) -> URIRef:
    """The name of a node of the product: the instance and the parts, each percent-encoded."""
    tail = "".join(f":{quote(str(p), safe='')}" for p in parts)
    return URIRef(f"{TERMS}x:{quote(reading.instance, safe='')}{tail}")


def _about(subject: URIRef, kind: str, pairs: Iterable[tuple[str, Any]]) -> list[Triple]:
    """The subject's type, and a statement per pair whose value is not None (a node is kept as it is)."""
    out: list[Triple] = [(subject, RDF.type, BY[kind])]
    for p, v in pairs:
        if v is None:
            continue
        out.append((subject, BY[p], v if isinstance(v, URIRef) else literal(v)))
    return out


def _attached(subject: URIRef, kind: str, position: int, r: ProcessRecord) -> list[Triple]:
    return _about(
        subject,
        kind,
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
        ],
    )


def triples(reading: Reading) -> list[Triple]:
    """Every statement of the product of `reading`."""
    out = _about(
        node(reading),
        "Product",
        [
            ("instance", reading.instance),
            ("stateVersion", reading.version),
            ("digest", reading.digest),
            ("entry", reading.entry),
            ("stage", reading.stage),
            ("recordsInState", reading.held),
            ("recordsInProduct", len(reading.records)),
            ("madeUnder", dict(reading.made_under)),
            ("current", dict(reading.current)),
        ],
    )
    for rid in sorted(reading.records):
        fields = reading.records[rid]
        subject = node(reading, "record", rid)
        out += _about(
            subject,
            "Record",
            [
                ("id", rid),
                ("isCurrent", rid not in reading.not_current),
                ("whyNotCurrent", reading.not_current.get(rid)),
            ],
        )
        for f in sorted(fields):
            field = node(reading, "record", rid, "field", f)
            out.append((subject, BY.field, field))
            out += _about(field, "Field", [("name", f)])
            out.append((field, BY.value, literal(fields[f])))  # a value of none is stated, as JSON
    for n, (entry, records) in enumerate(tied(reading), start=1):
        subject = node(reading, "landing", f"{n:06d}")
        out += _about(
            subject,
            "Landing",
            [
                ("position", n),
                ("action", entry.action),
                ("actor", entry.actor),
                ("role", entry.role),
                ("decider", entry.decider),
                ("at", entry.at),
                ("findingCount", len(entry.findings)),
                ("attachmentNames", list(entry.attachments)),
            ],
        )
        for k, r in enumerate(records, start=1):
            each = node(reading, "landing", f"{n:06d}", "attached", f"{k:03d}")
            out.append((subject, BY.attached, each))
            out += _attached(each, "Attached", k, r)
    for k, r in enumerate(loose(reading), start=1):
        out += _attached(node(reading, "loose", f"{k:06d}"), "Loose", k, r)
    for k, got in enumerate(reading.findings, start=1):
        f = got.finding
        out += _about(
            node(reading, "finding", f"{k:06d}"),
            "Finding",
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
            ],
        )
    return out


def graph(reading: Reading) -> Graph:
    """The product of `reading` as an rdflib graph, with its prefixes bound and no other."""
    g = Graph(bind_namespaces="none")
    for prefix, namespace in PREFIXES:
        g.bind(prefix, namespace, override=True, replace=True)
    for t in triples(reading):
        g.add(t)
    return g


def render(reading: Reading) -> bytes:
    """The Turtle product of `reading`, as UTF-8 bytes, written by rdflib."""
    return graph(reading).serialize(format="turtle", encoding="utf-8")

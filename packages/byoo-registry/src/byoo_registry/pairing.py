"""The pairing `agentic-glossary`: byoo's agentic process imposed on the glossary knowledge complex.

What the two entries declare, brought together, and what the pairing adds beside them:

- the agentic process over the glossary's record types (`agentic_entry.process.ontology(written=...)`): each
  record the actions write is a draft until the chief engineer, a person, accepts it with his acceptance;
- the name map (PC-35), whose tier part reads the process's tiers as the glossary's: a `block` is a
  `problem` (kcg refuses the change), a `gap` a `warning` (kcg reports it and refuses nothing), so a warning
  may be waived with a justification;
- the sign-off coupling (`SIGN_OFF`, CC-4), the one law of X_P over X_D: a canonical definition (a face) is
  explicit only on a person's attestation. While a face is a draft, `GLO-SIGNOFF` holds as the glossary states
  it, so an explicit face that carries no sign-off is refused. The chief engineer's `accept` of a face is its
  sign-off: the operation makes it explicit, and his acceptance, an attestation, lands in X_P with who and
  when. From `accepted` the law silences `GLO-SIGNOFF`, since the sign-off the domain would hold in
  `signedOffBy` and `signedOffAt` is held in X_P. A ladder, not CC-3's threshold, since the law relaxes the
  constraint at the top status rather than adding it there (docs/registry/registry.md);
- the operations of the writing actions, on records held as plain dicts: `{"type": <the glossary's type key>,
  "status": <the process's status>, <field key>: <a text, or a list of texts>}`;
- the judge: each whole state through the glossary entry's findings, each graded by the base's evaluator under
  the pairing's couplings (`ConcreteTool.evaluator()`, CC-7), judged whole (OD5 (a));
- the seed `lanterns`, the glossary entry's worked data, each face it shows signed off seeded as accepted.

`BUNDLE` is what the name `agentic-glossary` stands for in the entry-point group `byoo_surface.entries`.
"""

from __future__ import annotations

import functools
import hashlib
import json
from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from importlib.metadata import version
from typing import Any

from agentic_entry import process
from glossary_entry import domain, worked
from rdflib import Graph, Literal, URIRef
from rdflib.namespace import RDF, SH, XSD

from byoo.assembly import ConcreteTool, Pairing
from byoo.assembly.pair import NameMap, PairDeclaration
from byoo.coupling import Coupling, Rung
from byoo.coupling import Finding as Held
from byoo.process import REQUIRED_KEYS
from byoo.step import (
    COMPLETENESS_RULE,
    CONSTRAINT,
    COUPLING_CONSTRAINT,
    Finding,
    NoSuchRecord,
    TrialCopy,
    WholeJudge,
)

NAME = "agentic-glossary"
DOMAIN = domain.declaration()
TYPES = tuple(t.key for t in DOMAIN.types)
PROCESS = process.ontology(written=TYPES)
(_SCHEME,) = PROCESS.status_schemes
FACE = "canonical-definition"
EXPLICIT = "explicit"

NAMES = NameMap(tiers={"block": "problem", "gap": "warning"})
"""The name map: the process's tiers read as the tiers the glossary's rules carry. Record types need no entry:
the process writes the glossary's own type keys."""

SIGN_OFF = Coupling(
    "SIGNOFF-BY-ATTESTATION",
    "ladder",
    "GLO-SIGNOFF",
    FACE,
    "a face is explicit only on a person's attestation: the chief engineer's acceptance, landed in X_P, is "
    "its sign-off",
    ladder=(Rung(process.DRAFT, "block"), Rung(process.ACCEPTED, None)),
)


def _new(copy: TrialCopy, params: Mapping[str, Any]) -> None:
    name = params["record"]
    if name in copy.records:
        raise ValueError(f"the state already holds a record named {str(name)[:200]!r}")
    copy.records[name] = {
        **dict(params.get("fields", {})),
        "type": params["type"],
        _SCHEME.status_field: _SCHEME.initial,
    }


def _held(copy: TrialCopy, name: Any) -> dict[str, Any]:
    try:
        return copy.records[name]
    except (KeyError, TypeError):
        raise NoSuchRecord(name) from None


def _revise(copy: TrialCopy, params: Mapping[str, Any]) -> None:
    held = _held(copy, params["record"])
    for key, value in params["fields"].items():
        if key in ("type", _SCHEME.status_field):
            raise ValueError(f"`{key}` is not revised by a field: it is the record's own")
        if value in (None, [], ""):
            held.pop(key, None)
        else:
            held[key] = value


def _retire(copy: TrialCopy, params: Mapping[str, Any]) -> None:
    _held(copy, params["record"])
    del copy.records[params["record"]]


def _accept(copy: TrialCopy, params: Mapping[str, Any]) -> None:
    held = _held(copy, params["record"])
    held[_SCHEME.status_field] = params["to"]
    if held.get("type") == FACE:
        held["provenance"] = EXPLICIT


OPERATIONS = {
    "add_entry": _new,
    "revise_entry": _revise,
    "retire_entry": _retire,
    "accept": _accept,
}
"""One operation per action that changes X_D; `approve` and `waive` append to X_P only and need none (PC-13)."""

PAIRING = Pairing(
    process=PROCESS,
    domain=DOMAIN,
    tiers=process.TIERS,
    pair=PairDeclaration(
        operations=frozenset(OPERATIONS), couplings=(), names=NAMES
    ),  # red: a stub
)

# ---- the graph the glossary's checks read, and the judge -----------------------------------------------

_REFERENCES = {f.key for t in DOMAIN.types for f in t.fields if f.target is not None}
_TYPED = {
    p: dt
    for prop in domain.SHAPES.objects(None, SH.property)
    if (p := domain.SHAPES.value(prop, SH.path)) is not None
    and (dt := domain.SHAPES.value(prop, SH.datatype)) not in (None, XSD.string)
}
"""The predicates whose values the published shapes ask of another datatype than a text (kc:uri, xsd:anyURI)."""


def graph_of(records: Mapping[str, Mapping[str, Any]]) -> Graph:
    """The graph of a state's records, in the complex's written form, as the glossary's checks read it."""
    g = Graph()
    for name, rec in records.items():
        s = URIRef(name)
        g.add((s, RDF.type, domain.CLASS_OF[rec["type"]]))
        for key, value in rec.items():
            predicate = domain.FIELD_PREDICATES.get(key)
            if predicate is None:
                continue  # the type and the status: no statement of the complex
            for v in value if isinstance(value, list) else [value]:
                if key in _REFERENCES:
                    g.add((s, predicate, URIRef(v)))
                else:
                    g.add((s, predicate, Literal(v, datatype=_TYPED.get(predicate))))
    return g


@functools.cache
def evaluator():
    """The base's evaluator over the pairing's couplings (built once)."""
    return ConcreteTool(PAIRING).evaluator()


def findings(copy: TrialCopy, graded_by=None) -> tuple[Finding, ...]:
    """The glossary's findings on a whole state, each graded by an evaluator of the base (the pairing's unless
    another is given): a finding a law governs names the law and the status it read, and one the law silences is
    not found."""
    ev = graded_by or evaluator()
    out = []
    for f in domain.findings(graph_of(copy.records)):
        rule = domain.REGISTRY.rules[f.rule]
        kind = COMPLETENESS_RULE if rule.kind.startswith("completeness-") else CONSTRAINT
        graded = ev.evaluate([Held(f.rule, f.record)], copy.status_of)
        if not graded:
            continue
        (g,) = graded
        found = Finding(kind, f.rule, f.record, f.tier, f.sense, f.message, f.place)
        if g.law is not None:
            law = {"id": g.law, "tier": g.tier, "coupling": g.law, "status": g.status}
            found = replace(found, kind=COUPLING_CONSTRAINT, **law)
        out.append(found)
    return tuple(sorted(out, key=lambda f: (f.id, f.record, f.place or "", f.message)))


def judge(given: Pairing = PAIRING) -> WholeJudge:
    """The step's judge under the couplings of `given`: each whole state through `findings`, judged once."""
    held: dict[str, tuple[Finding, ...]] = {}
    graded_by = functools.cache(lambda: ConcreteTool(given).evaluator())

    def findings_of(copy: TrialCopy) -> tuple[Finding, ...]:
        key = hashlib.sha256(json.dumps(copy.records, sort_keys=True).encode()).hexdigest()
        if key not in held:
            held[key] = findings(copy, graded_by())
        return held[key]

    return WholeJudge(findings_of)


def seed() -> TrialCopy:
    """The glossary entry's worked data as records; a face the data shows explicit (signed off) is accepted."""
    records = {}
    for r in domain.records(worked.graph()):
        values = {k: list(v) if isinstance(v, tuple) else v for k, v in r.values.items()}
        top = r.type == FACE and values.get("provenance") == EXPLICIT
        status = process.ACCEPTED if top else _SCHEME.initial
        records[r.id] = {**values, "type": r.type, _SCHEME.status_field: status}
    return TrialCopy("", records)


# ---- the bundle ------------------------------------------------------------------------------------------

QUESTIONS = dict(
    zip(
        REQUIRED_KEYS,
        (
            "who acts, agents or people",
            "what a decision must carry to be admitted",
            "how deep review goes",
            "what is signed and by whom",
        ),
        strict=True,
    )
)
"""Each required attribute key (PC-33) and the question it answers, in the words the other entries use."""


def _row(description: str, required: bool = True) -> dict[str, Any]:
    return {"required": required, "description": description}


_RECORD = _row("the record, by its name (an IRI, as the complex names an element)")
PARAMS = {
    "add_entry": {
        "record": _RECORD,
        "type": _row(f"the record's type, one of {', '.join(TYPES)}"),
        "fields": _row("an object of field key to a text, or to a list of texts", required=False),
    },
    "revise_entry": {
        "record": _RECORD,
        "fields": _row("an object of field key to its new value; an empty value removes the field"),
    },
    "retire_entry": {"record": _RECORD},
    "accept": {"record": _RECORD, "to": _row(f"the status it moves to, `{process.ACCEPTED}`")},
    "waive": {
        "rule": _row("the rule of the finding excused"),
        "record": _row("the record of the finding excused"),
    },
}
"""The members of a request's `params` each action reads: the operations above, and `waive`'s waiver rule."""


@dataclass(frozen=True)
class Bundle:
    """The parts of the pairing an operating surface installs: each a base type, plain data or a function."""

    name: str
    pairing: Pairing
    operations: Mapping[str, Any]
    judge: Any
    versions: Mapping[str, str]
    seeds: Mapping[str, Any] = field(default_factory=dict)
    attributes: Any = None
    params: Mapping[str, Mapping[str, Mapping[str, Any]]] = field(default_factory=dict)


BUNDLE = Bundle(
    name=NAME,
    pairing=replace(PAIRING, pair=PairDeclaration(operations=frozenset(OPERATIONS))),  # red: a stub
    operations=OPERATIONS,
    judge=judge(),
    versions={
        "byoo-registry": version("byoo-registry"),
        "byoo": version("byoo"),
        "process": f"{PROCESS.name} {PROCESS.version}",
        "domain": f"{DOMAIN.name} {DOMAIN.version}",
    },
    seeds={"lanterns": seed},
    attributes={
        QUESTIONS[a.key]: {"answer": a.answer, "cites": tuple((c.kind, *c.names) for c in a.cites)}
        for a in PROCESS.attributes
    },
    params=PARAMS,
)

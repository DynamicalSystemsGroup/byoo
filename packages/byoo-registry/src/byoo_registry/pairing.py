"""The pairing `agentic-glossary`: byoo's agentic process imposed on the glossary knowledge complex.

What the two entries declare, brought together, and what the pairing adds beside them:

- the agentic process over the glossary's record types (`agentic_entry.process.ontology(written=...)`): each
  record the actions write is a draft until the chief engineer, a person, accepts it with his acceptance;
- the name map (PC-35), whose tier part reads the process's tiers as the glossary's: a `block` is a
  `problem` (kcg refuses the change), a `gap` a `warning` (kcg reports it and refuses nothing), so a warning
  may be waived with a justification;
- the sign-off coupling, the law of X_P over X_D that holds the human checkpoint: a canonical definition (a face)
  is explicit, and signed off, only by a person's acceptance. It has two halves. Below `accepted`, a face that is
  explicit or carries `signedOffBy` or `signedOffAt` is a hard finding of the pairing's judgement (`UNATTESTED`,
  `unattested`), which the base refuses as outside the state space (DC-16): so no agent writes a sign-off, by a
  new entry or a revision, and the only path to one is `accept`, which the process lets only the chief engineer
  decide, carrying his acceptance (an attestation that lands in X_P, PC-21, PC-26). From `accepted`, a CC-3
  threshold (`SIGN_OFF`, graded by the base's evaluator) puts `GLO-SIGNOFF` in force as the glossary states it,
  so an accepted face carries both sign-off fields; the operation of `accept` writes them, with the status, in
  the person's one step (R-N7). An accepted face is not revised at all (the process's lock);
- the operations of the writing actions, on records held as plain dicts: `{"type": <the glossary's type key>,
  "status": <the process's status>, <field key>: <a text, or a list of texts>}`, a list only where the glossary
  allows several values: a single-valued field holding a list is a hard finding (`SINGLE-VALUED`), and every value
  is read by its members, as the graph reads it (`members`). The two checks below the threshold are a
  `Checkpoint`, read through the name map, so that a second pairing of the glossary reuses them;
- the judge: each whole state through the glossary entry's findings, each graded by the base's evaluator under
  the pairing's couplings (`ConcreteTool.evaluator()`, CC-7), judged whole (OD5 (a));
- the seed `lanterns`, the glossary entry's worked data, each face it shows signed off seeded as accepted;
- the deciders enforced (PC-12): `accept` by any role but the chief engineer is refused, and the trajectory records
  his acceptance's decider as enforced, not claimed.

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
from byoo.coupling import Coupling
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
    "SIGNOFF-FROM-ACCEPTANCE",
    "threshold",
    "GLO-SIGNOFF",
    FACE,
    "from the chief engineer's acceptance a face carries the sign-off he gave, as the glossary requires",
    threshold=process.ACCEPTED,
)
UNATTESTED = "SIGNOFF-ONLY-BY-ACCEPTANCE"
"""The coupling's other half: no face is explicit or signed off below `accepted` (`unattested`)."""
SIGNATURE = ("signedOffBy", "signedOffAt")
SINGLE_VALUED = "SINGLE-VALUED"
"""The finding of a field the glossary declares single-valued (`sh:maxCount 1`) holding anything but one value."""
SINGLE = frozenset(
    key
    for key, predicate in domain.FIELD_PREDICATES.items()
    for prop in domain.SHAPES.subjects(SH.path, predicate)
    if (most := domain.SHAPES.value(prop, SH.maxCount)) is not None and int(most) == 1
)
"""The field keys whose predicate the published shapes declare `sh:maxCount 1`."""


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
        held.update(
            {f: params[k] for f, k in zip(SIGNATURE, ("by", "at"), strict=True) if k in params}
        )


def members(value: Any) -> list[Any]:
    """The values a field holds, as `graph_of` reads them: a list's members, else the one value."""
    return value if isinstance(value, list) else [value]


def explicit(rec: Mapping[str, Any]) -> bool:
    """Whether a record's graph states it explicit: `explicit` among its provenance's values (`members`)."""
    return EXPLICIT in members(rec.get("provenance"))


def _scalar(value: Any) -> bool:
    return value is None or isinstance(value, str | int | float | bool)


@dataclass(frozen=True)
class Checkpoint:
    """The sign-off coupling's checks below its threshold, under the names a pairing gives them, so that a second
    pairing of the glossary reuses them: the record type signed (`face`, as the records name it), the status order
    (`statuses`, upward) and the status the person's act reaches (`threshold`), the process's tier of a finding
    (`tier`), the person's act a finding's message names (`by`) and the single-valued fields (`single`)."""

    face: str
    statuses: tuple[str, ...]
    threshold: str
    tier: str
    by: str
    single: frozenset[str] = SINGLE

    @classmethod
    def of(cls, coupling: Coupling, names: NameMap, statuses, by: str, tier: str = "problem"):
        """The checkpoint of a pairing's threshold `coupling`, its status type and the domain's `tier` read through
        the pairing's name map: a hard finding is the glossary's `problem`."""
        face = names.record_types.get(coupling.status_type, coupling.status_type)
        (own,) = [t for t, d in names.tiers.items() if d == tier]
        return cls(face, tuple(statuses), coupling.threshold, own, by)

    def below(self, status: Any) -> bool:
        """Whether `status` is below the threshold (one not in the order is)."""
        return status not in self.statuses[self.statuses.index(self.threshold) :]

    def plural(self, copy: TrialCopy) -> tuple[Finding, ...]:
        """Each single-valued field a record holds as a list (or another collection): hard, on the field. Its graph
        may be one value's, but the state space holds one value there, so a list is outside it."""
        out = []
        for name, rec in copy.records.items():
            for key in sorted(k for k in self.single.intersection(rec) if not _scalar(rec[k])):
                message = (
                    f"`{key}` holds one value, as the glossary declares it (sh:maxCount 1), "
                    "not a list or other collection"
                )
                out.append(
                    Finding(CONSTRAINT, SINGLE_VALUED, name, self.tier, "hard", message, key)
                )
        return tuple(out)

    def unattested(self, copy: TrialCopy) -> tuple[Finding, ...]:
        """Each face that is explicit or carries a sign-off while its status is below the threshold: hard, on the
        field."""
        out = []
        for name, rec in copy.records.items():
            status = copy.status_of(name)
            held = [k for k in SIGNATURE if rec.get(k)]
            held = ["provenance", *held] if explicit(rec) else held
            if rec.get("type") == self.face and self.below(status) and held:
                said = f"it holds {', '.join(held)} at status {status}"
                message = f"a face is explicit or signed off only by {self.by}; {said}"
                law = {"coupling": UNATTESTED, "status": status}
                found = (COUPLING_CONSTRAINT, UNATTESTED, name, self.tier, "hard", message, held[0])
                out.append(Finding(*found, **law))
        return tuple(out)


CHECKPOINT = Checkpoint.of(SIGN_OFF, NAMES, _SCHEME.values, "a person's acceptance")
"""`agentic-glossary`'s checkpoint: a face below `accepted`, found at the process's `block`."""
unattested = CHECKPOINT.unattested
plural = CHECKPOINT.plural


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
    pair=PairDeclaration(operations=frozenset(OPERATIONS), couplings=(SIGN_OFF,), names=NAMES),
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
            for v in members(value):
                if key in _REFERENCES:
                    g.add((s, predicate, URIRef(v)))
                else:
                    g.add((s, predicate, Literal(v, datatype=_TYPED.get(predicate))))
    return g


@functools.cache
def evaluator():
    """The base's evaluator over the pairing's couplings (built once)."""
    return ConcreteTool(PAIRING).evaluator()


def findings(
    copy: TrialCopy, graded_by=None, checkpoint: Checkpoint = CHECKPOINT
) -> tuple[Finding, ...]:
    """The glossary's findings on a whole state, each graded by an evaluator of the base (the pairing's unless
    another is given): a finding a law governs names the law and the status it read, and one the law silences is
    not found; with the checks of `checkpoint` (the pairing's unless another is given)."""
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
    out += checkpoint.unattested(copy) + checkpoint.plural(copy)
    return tuple(sorted(out, key=lambda f: (f.id, f.record, f.place or "", f.message)))


def judge(given: Pairing = PAIRING, checkpoint: Checkpoint = CHECKPOINT) -> WholeJudge:
    """The step's judge under the couplings of `given` and the checks of `checkpoint`: each whole state through
    `findings`, judged once."""
    held: dict[str, tuple[Finding, ...]] = {}
    graded_by = functools.cache(lambda: ConcreteTool(given).evaluator())

    def findings_of(copy: TrialCopy) -> tuple[Finding, ...]:
        key = hashlib.sha256(json.dumps(copy.records, sort_keys=True).encode()).hexdigest()
        if key not in held:
            held[key] = findings(copy, graded_by(), checkpoint)
        return held[key]

    return WholeJudge(findings_of)


def seed() -> TrialCopy:
    """The glossary entry's worked data as records; a face the data shows explicit (signed off) is accepted."""
    records = {}
    for r in domain.records(worked.graph()):
        values = {k: list(v) if isinstance(v, tuple) else v for k, v in r.values.items()}
        top = r.type == FACE and explicit(values)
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
    "accept": {
        "record": _RECORD,
        "to": _row(f"the status it moves to, `{process.ACCEPTED}`"),
        "by": _row("for a canonical definition: who signs it off (signedOffBy)", required=False),
        "at": _row(
            "for a canonical definition: when it is signed off (signedOffAt)", required=False
        ),
    },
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
    enforce_deciders: bool = False


BUNDLE = Bundle(
    name=NAME,
    pairing=PAIRING,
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
    # a claimed decider is never checked; enforced, accept by any role but the person's is refused (PC-12)
    enforce_deciders=True,
)

"""ant-rdf's own checks, re-stated for the oracle: the reference side of the comparison. Not a test module.

ant-rdf's `ant verify` (`src/ant_rdf/verify.py` at commit d71b34e, `run_verify`, lines 73-130) does two things
that this module re-states in byoo's environment, with byoo's pySHACL (no ant-rdf environment is installed and
nothing is run inside its clone):

1. It loads the data into an rdflib `Dataset` and the Tier-1 and Tier-2 shapes (`ant-shapes-core.ttl`,
   `ant-shapes-warnings.ttl`; `graph.load_shapes`, which also names a translation shapes file that does not
   exist at that commit and is skipped) into another, and runs pySHACL on the data's default graph with
   `inference="none"`, `advanced=False`, no ontology graph and no meta-SHACL (lines 99-107). Each result is
   reported by its named parent shape (`_named_parent_shape`, lines 342-349); `sh:Info` results are dropped
   (`_classify_results`, lines 304-339).
2. It checks cross-references (`_check_crossrefs`, lines 352-381, over the list of lines 43-65): for each listed
   property, an object that is an IRI, is not a subject of any triple, and starts with `https://w3id.org/ant`
   is a Violation on the subject.

Waiver suppression (lines 115-116) does not apply: no case holds a waiver. The Tier-3 lint runs only with
`--lint` and is not part of the default run.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

from rdflib import Dataset, Graph, Namespace, URIRef
from rdflib.namespace import RDF, SH

ANT = Namespace("https://w3id.org/ant#")
ANT_PREFIX = (
    "https://w3id.org/ant"  # verify.py line 370: a dangling reference is flagged only under it
)

CROSSREF_PROPERTIES = tuple(
    ANT[name]
    for name in (
        "participatesIn", "hasMoment", "characterizes", "withinNetwork", "perPractice",
        "isPunctualizationOf", "speaksFor", "enrols", "translates", "inscribes", "drawsOn",
        "manifestsAs", "correspondsTo", "internalizes", "tracesToPassage", "readsSameProgramAs",
        "authoredUnder", "hasProgram", "opposes", "waivesForTarget", "waivedBy",
    )
)  # fmt: skip
"""verify.py `_CROSSREF_PROPERTIES`, lines 43-65, in its order."""

CROSSREF = (
    "(cross-graph reference resolution)"  # verify.py line 379: the source named for such a finding
)


@dataclass(frozen=True)
class Reported:
    """One finding as ant-rdf reports it: severity, focus, source (a named shape or the cross-reference check),
    and for the comparison the result path (a shape) or the property and the value (a cross-reference)."""

    severity: URIRef
    focus: str
    source: str
    path: URIRef | None
    value: object = None


def _named_parent(shapes: Graph, child) -> URIRef | None:
    if isinstance(child, URIRef):
        return child
    for parent in shapes.subjects(SH.property, child):
        if isinstance(parent, URIRef):
            return parent
    return None


def shacl(data: Graph, shape_files: Iterable[Path]) -> list[Reported]:
    """pySHACL as `ant verify` runs it, over the given (unmodified) shape files."""
    from pyshacl import validate

    ds = Dataset()
    for t in data:
        ds.default_graph.add(t)
    shapes = Dataset()
    for f in shape_files:
        shapes.parse(f, format="turtle")
    _, report, _ = validate(
        data_graph=ds.default_graph,
        shacl_graph=shapes,
        ont_graph=None,
        inference="none",
        debug=False,
        meta_shacl=False,
        advanced=False,
    )
    out = []
    for res in report.subjects(RDF.type, SH.ValidationResult):
        severity = report.value(res, SH.resultSeverity) or SH.Violation
        if severity not in (SH.Violation, SH.Warning):
            continue  # sh:Info is skipped (verify.py lines 336-338)
        focus = report.value(res, SH.focusNode)
        source = report.value(res, SH.sourceShape)
        named = _named_parent(shapes, source) if source is not None else None
        out.append(
            Reported(
                severity,
                str(focus) if focus is not None else "?",
                str(named) if named is not None else str(source),
                report.value(res, SH.resultPath),
            )
        )
    return out


def crossrefs(data: Graph) -> list[Reported]:
    """`_check_crossrefs`: dangling references within ant-rdf's namespace, one Violation per triple."""
    subjects = {s for s in data.subjects() if isinstance(s, URIRef)}
    out = []
    for prop in CROSSREF_PROPERTIES:
        for s, o in data.subject_objects(prop):
            if not isinstance(o, URIRef) or o in subjects or not str(o).startswith(ANT_PREFIX):
                continue
            out.append(Reported(SH.Violation, str(s), CROSSREF, prop, o))
    return out


def verify(data: Graph, shape_files: Iterable[Path]) -> list[Reported]:
    """Everything `ant verify` reports on `data` by default (Violations and Warnings)."""
    return shacl(data, shape_files) + crossrefs(data)

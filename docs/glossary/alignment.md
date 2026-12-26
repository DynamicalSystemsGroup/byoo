# The glossary entry and the published schema

The glossary entry (`packages/glossary-entry`) carries the glossary knowledge complex's published schema, version
1: `glossary/kc/ontology.ttl` and `shapes.ttl` of `glossary-complex` at commit `5216ac9b`, copied unedited into
`glossary_entry/published/` (with `SOURCE.md`, the note of source, commit and digests), and the rules the
complex's tool, `kcg`, holds in its code. This record lists every element of the two files and every rule of the
code, and says what became of it. `tests/glossary/` reads the tables below: an element of the published schema
that no row lists fails, and so does a row that names no element.

**How it is carried.** Each concrete class is a record type that keeps the complex's IRI: the vertices
`audience`, `term`, `source`, the edges `trusts`, `uses`, `definition` and the face `canonical-definition`. An
edge or a face is a record whose boundary is the reference field `boundedBy`, reaching the types the tool joins
it to. A field's key is the local name of its predicate. The published shapes are run as published, through the
base's conform route, each with one `conform:rule` added, apart from `kcs:FaceShape`'s closed triangle, which the
entry checks in code as `kcg` does (below); the entry judges a record graph read with the published
ontology's statements, so that a shape on `kc:Edge` reaches a `trusts` edge. The rules are in
`glossary_entry/domain/rules.ini`, each with its kind, tier (`problem` or `warning`, `kcg check`'s two), sense and
locality; tests compare the findings with the published shapes run as `kcg` runs them.

## The published schema

| Element | Status | Entry | Reason |
|---|---|---|---|
| `<https://w3id.org/kc>` | not carried | | the core ontology's header; the entry's own header (`glossary.ttl`) names the domain and its version, `1+5216ac9b.1` |
| `kc:Element` | not carried | | abstract: no record is only an element; `kcs:ElementShape` reaches every type through the published subclass statements |
| `kc:Vertex` | mapped | `audience`, `term`, `source` | abstract: each concrete vertex class is a record type |
| `kc:Edge` | mapped | `trusts`, `uses`, `definition` | abstract: each concrete edge class is a record type; its OWL restriction (two boundary vertices) is `GLO-EDGE`'s |
| `kc:Face` | mapped | `canonical-definition` | abstract: the one concrete face class is a record type; its OWL restriction (three boundary edges) is `GLO-FACE`'s |
| `kc:Complex` | not carried | | an instance's state is the complex: no record stands for it, and its closure is `GLO-CLOSURE` |
| `kc:hasElement` | not carried | | membership: an element is in the complex when it is a record of the state |
| `kc:boundedBy` | carried | `boundedBy` | |
| `kc:uri` | carried | `uri` | |
| `glossary:audience` | carried | `audience` | |
| `glossary:term` | carried | `term` | |
| `glossary:source` | carried | `source` | |
| `glossary:trusts` | carried | `trusts` | |
| `glossary:uses` | carried | `uses` | |
| `glossary:definition` | carried | `definition` | |
| `glossary:canonical_definition` | carried | `canonical-definition` | |
| `glossary:name` | carried | `name` | |
| `glossary:url` | carried | `url` | |
| `glossary:retrieved` | carried | `retrieved` | |
| `glossary:license` | carried | `license` | |
| `glossary:license_page` | carried | `license_page` | |
| `glossary:definition_text` | carried | `definition_text` | |
| `glossary:locator` | carried | `locator` | |
| `glossary:provenance` | carried | `provenance` | its comment's allowed values are the value set |
| `glossary:signedOffBy` | carried | `signedOffBy` | |
| `glossary:signedOffAt` | carried | `signedOffAt` | |
| `glossarys:audienceShape` | carried | `GLO-AUDIENCE-FORM` | |
| `glossarys:audienceShape / glossary:name` | carried | `GLO-AUDIENCE-FORM` | |
| `glossarys:termShape` | carried | `GLO-TERM-FORM` | |
| `glossarys:termShape / glossary:name` | carried | `GLO-TERM-FORM` | |
| `glossarys:sourceShape` | carried | `GLO-SOURCE-FORM` | |
| `glossarys:sourceShape / glossary:name` | carried | `GLO-SOURCE-FORM` | |
| `glossarys:sourceShape / glossary:url` | carried | `GLO-SOURCE-FORM` | |
| `glossarys:sourceShape / glossary:retrieved` | carried | `GLO-SOURCE-FORM` | |
| `glossarys:sourceShape / glossary:license` | carried | `GLO-SOURCE-FORM` | |
| `glossarys:sourceShape / glossary:license_page` | carried | `GLO-SOURCE-FORM` | |
| `glossarys:definitionShape` | carried | `GLO-DEFINITION-FORM` | |
| `glossarys:definitionShape / glossary:definition_text` | carried | `GLO-DEFINITION-FORM` | |
| `glossarys:definitionShape / glossary:locator` | carried | `GLO-DEFINITION-FORM` | |
| `glossarys:canonical_definitionShape` | carried | `GLO-PROVENANCE` | |
| `glossarys:canonical_definitionShape / glossary:provenance` | carried | `GLO-PROVENANCE` | |
| `glossarys:canonical_definitionShape / glossary:signedOffBy` | carried | `GLO-PROVENANCE` | |
| `glossarys:canonical_definitionShape / glossary:signedOffAt` | carried | `GLO-PROVENANCE` | |
| `glossarys:trustsShape` | not carried | | it states no constraint, only its target; the type is carried |
| `glossarys:usesShape` | not carried | | it states no constraint, only its target; the type is carried |
| `kcs:ElementShape` | carried | `GLO-ELEMENT-URI` | |
| `kcs:ElementShape / kc:uri` | carried | `GLO-ELEMENT-URI` | |
| `kcs:EdgeShape` | carried | `GLO-EDGE` | |
| `kcs:EdgeShape / kc:boundedBy` | carried | `GLO-EDGE` | |
| `kcs:EdgeShape sparql` | carried | `GLO-EDGE` | |
| `kcs:FaceShape` | carried | `GLO-FACE` | |
| `kcs:FaceShape / kc:boundedBy` | carried | `GLO-FACE` | |
| `kcs:FaceShape sparql` | carried | `GLO-FACE` | carried as a code rule: the closed triangle is checked in code as `kcg` checks it (`src/kcg/conformance.py:57-68`; `domain.closed_triangle`), and the shapes run leave this constraint out; the published shape is the oracle, finding for finding (`tests/glossary/test_glossary_faceshape.py`) |
| `kcs:ComplexShape` | mapped | `GLO-CLOSURE` | it judges a `kc:Complex`, and no record stands for the complex: the base's checker of reference resolution states the closure over the boundary of each element (AD-1) |
| `kcs:ComplexShape sparql` | mapped | `GLO-CLOSURE` | as for the shape |

## Rules held in kcg's code

`kcg` at `5216ac9` holds these rules in `src/kcg/`, not in the published shapes. A carried one cites its lines at
the head of its note in `rules.ini`, and `tests/glossary/test_glossary_code_rules.py` refuses a case of each.

| Lines | Rule | Status | Reason |
|---|---|---|---|
| `src/kcg/ops.py:117-118, 130-131, 144-145` | `GLO-EDGE-ENDS` | carried | the tool joins only an audience and a source by `trusts`, an audience and a term by `uses`, a term and a source by `definition`; no kind of the base checks a boundary's types, so the entry supplies the check (`CHECKS`) under the kind `edge-ends` |
| `src/kcg/schema.py:61-65` | `GLO-FACE-SIDES` | carried | a face's boundary is one edge of each type; the same check as `GLO-EDGE-ENDS` |
| `src/kcg/ops.py:252-257` | `GLO-SIGNOFF` | carried | an explicit face carries `signedOffBy` and `signedOffAt`, and a face not explicit carries neither; a presence that depends on another field's value is no kind of DC-10, so it is a recorded `exception` with its check supplied |
| `src/kcg/schema.py:34-47, src/kcg/ops.py:229-235` | `GLO-EDGE-ONCE` | carried | an edge is determined by its two vertices: the base's `identity-unique` over `boundedBy`, per type (two types cannot share a pair once `GLO-EDGE-ENDS` holds) |
| `src/kcg/schema.py:57-72, src/kcg/ops.py:236-241` | `GLO-FACE-ONCE` | carried | a face is determined by its three edges: `identity-unique` over `boundedBy` |
| `src/kcg/ops.py:93-94` | `GLO-SOURCE-LICENSE` | carried | the tool refuses a source without its licence facts; the published shape makes `license` optional, so the rule is the code's (`field-presence`) |
| `src/kcg/ops.py:146-147` | `GLO-DEFINITION-CITED` | carried | the tool refuses a definition without its text and a locator; the published shape makes both optional (`field-presence`) |
| `src/kcg/ops.py:278-290` | `GLO-GAP` | carried | a `uses` edge in no face is a gap, which the tool reports and does not refuse: a `warning` (`completeness-coverage`), waivable where the pairing makes it so |
| `src/kcg/ops.py:151-157, 258-269` | — | not carried | a definition's text is checked word for word against a copy of the source's text, a file of the tool's workspace (`sources/<id>.txt`) and no record; its warning when there is no copy goes with it |
| `src/kcg/ops.py:51-68` | — | not carried | faces are inferred, never made by hand, and only a person makes one explicit (`src/kcg/schema.py:55`): who may land or attest a face is the process's, for the pairing's coupling |
| `src/kcg/ids.py:17-52` | — | not carried | an element's ID is built from what it joins; the entry identifies a record by its IRI and does not check its spelling, and `GLO-EDGE-ONCE` and `GLO-FACE-ONCE` hold what the IDs protect |
| `src/kcg/ops.py:242-251` | — | not carried | the topology and the attribute files agree: the tool's written form, two files per element; the entry reads one graph |
| `src/kcg/conformance.py:57-68` | — | not carried | the tool's native closed-triangle check, its faster equal of the published SPARQL constraint: no rule of its own but a way to check a published one, which the entry follows for `kcs:FaceShape sparql` under `GLO-FACE` (above) |

## The allowed differences

The entry's findings equal the published shapes run as `kcg` runs them (`src/kcg/conformance.py:94-96`: the
ontology as `ont_graph`, RDFS inference), apart from these.

| Difference | What | Why |
|---|---|---|
| `AD-1` | `kcs:ComplexShape` reports the complex; `GLO-CLOSURE` reports each element whose boundary reaches no record, and an element left out of `kc:hasElement` but present is no finding | the complex is the instance's state, so membership is being a record of it |
| `AD-2` | a finding of a rule of the code (above), which the published shapes do not hold | the rules of the tool are carried as rules |
| `AD-3` | a published finding on a node that its `rdf:type` does not make an instance of the shape's target, but RDFS inference over a property's domain or range does (an audience with a `definition_text` is judged as a definition) | the entry types a record by its `rdf:type` alone; the conform route runs no inference |

## Vocabulary collisions

Words of the glossary that the base (`src/byoo`) or the surface (`packages/byoo-surface`) also uses, with the
ruling. The list is `GLOSSARY_COLLISIONS` in `scripts/check_vocabulary.py`; `tests/test_check_vocabulary.py` pins
it equal to this table and checks that each word is used by the base or the surface, and that a `declared` word is
a name of the entry. A `declared` word is not scanned. The glossary's other words (its record types, fields,
values, tiers and the extras of `glossary_entry/vocabulary.py`) are read from the entry and scanned.

| Word | Kind | Ruling |
|---|---|---|
| `name` | declared | The base's own word for the name of a thing it holds (a type's, a role's, a record kind's field). The glossary's field is a vertex's name: the same plain sense, no glossary concept. |
| `term` | declared | The base's word for a term of an RDF graph (`conform._term`, the canonical form's language and datatype). The glossary's record type is a word to be defined; the two do not meet. |
| `source` | declared | The base's status source and actor source, and the source of a name map's entry, as for ANT. |
| `uses` | declared | The base's word for the scope dimensions a type uses (DC-7, `ScopeDeclaration.uses`). The glossary's edge is an audience's use of a term. |
| `definition` | declared | The definition the domain loader reads of a type or a field (`skos:definition`). The glossary's edge is a source's definition of a term: the same plain sense, held as data. |
| `bounded by` | declared | The base's bounded texts ("bounded by what it is made of"). The glossary's field is the boundary of an element of the complex. |
| `problem` | declared | The store's problems (`records.store.Problem`) and `check`'s exit word. The glossary's tier is `kcg check`'s problems; a pairing maps it to its process's tiers. |
| `warning` | declared | The SHACL severity word the conform adapter reads. The glossary's tier is `kcg check`'s warnings. |
| `url` | declared | The surface's hosted service URL and the identity provider's URLs. The glossary's field is where a source is found. |
| `audience` | declared | The surface's token audience (OpenID Connect). The glossary's vertex is a group of readers. |
| `provenance` | declared | The surface's product export ("the records and provenance as Turtle"). The glossary's field is whether a face was inferred or made explicit. |
| `explicit` | declared | The surface's YAML writer ("an explicit key"). The glossary's value is a face a person has signed off. |
| `sign-off` | base word | The base's own word: the records' `SignOff` (PC-26), a person's attestation. The glossary's sign-off is the same concept, so the entry does not list it as its word; the pairing joins the two. |

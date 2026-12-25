# ANT's domain entry: the alignment to ant-rdf

ANT's domain entry (`packages/ant-entry/src/ant_entry/domain/`) is ant-rdf's core vocabulary and its Tier-1 and Tier-2 shapes, conformed to byoo's domain contract. This note says how the table is read and what changed. The table itself is `alignment.tsv`, beside this note: one row per term, read by `tests/ant/test_alignment.py` and `tests/ant/test_oracle.py`. ant-rdf is cited at commit `d71b34e`, from the snapshot in `packages/ant-entry/src/ant_entry/cases/`.

## The table

| Column | What it holds |
|---|---|
| `term` | the term as a CURIE (`ant:`, `rdfs:`, `dcterms:`, `sh:`), the ontology IRI, a file of ant-rdf, or an allowed difference `AD-n` |
| `kind` | `ontology`, `class`, `object-property`, `datatype-property`, `individual`, `annotation`, `shape`, `module`, `check`, `severity` or `difference` |
| `status` | **carried** (the same IRI and sense), **mapped** (carried in a changed form, the change stated), or **not carried** (the reason stated) |
| `entry` | the ids of the entry's elements the term became: `type:<key>`, `field:<key>`, `edge:<slug>`, `value:<field>` (a member of that field's value set, or the set), `rule:<id>`, `tier:<tier>`, `meta:name` and `meta:version`; `-` when not carried |
| `how_or_why` | how a mapped term changed, or why a term is not carried |

The rows cover every class, property and named individual of `ontology/material-semiotics-core.ttl`, its ontology IRI, every named shape of the three files of `ontology/shapes/` (the lint included), the PROV module, ant-rdf's cross-reference check, its three severities and the seven allowed differences. Every term the worked cases use (their predicates, their types and the members of the value sets they name) is carried or mapped. The tests fail on a term with no row, on a used term that is not carried, and on an id that names nothing in the entry or names an element that does not mean the term.

## What changed, in brief

- **Carried terms keep ant-rdf's IRIs.** A class is a record type; a property is a field keyed by its local name, naming its predicate (`entry:predicate` in `ant.ttl`). Labels, comments and sources are copied verbatim (CC0).
- **One type per record, no inheritance.** The four Callon moments, the two inscription subclasses and the anti-program are record types of their own. The fields a superclass is the domain of are optional on them. ant-rdf validates direct types only (`advanced=False`, no inference), so a shape on a superclass never reached a subclass, and its findings are unchanged.
- **Values, not records.** The role classes are members of the value set of `assignsRole`. The three statuses are members of the value set of `hasStatus`, a claim the domain holds about a translation that gates nothing. The three kinds of durability are members of the value set of `hasDurability`. The holder of a perspective is a text field: agents are not records.
- **Edge types are held as reference fields** (DC-6 allows it). The sixteen edge types are the object properties between records, with their end pairs from ant-rdf's domains and ranges (subclasses included). Two are symmetric in ant-rdf (`readsSameProgramAs`, `correspondsTo`); the loader's edge type has no slot for symmetry, so the shapes list both directions, as ant-rdf's own do.
- **Rules.** Each carried shape is one rule (`rules.ini`), run by byoo's conform route over ant-rdf's own shape with only its `conform:rule` added. ant-rdf's cross-reference check in code is five completeness rules of reference resolution, run by the base's checker. ant-rdf's `sh:Violation` is `tier-1` (hard) and `sh:Warning` is `tier-2` (soft).
- **Not carried.** `ant:Scope`, `ant:Analysis` and `ant:AnalysisReport` (act artefacts that are stubs); `ant:ConstraintWaiver`, its five properties and its shape (a waiver is a process record, DC-13); the two bare role shapes (they need a resource typed twice); the Tier-3 lint (it judges the ontology, not records); and the PROV module (optional, unused by the cases).

## Allowed differences

`tests/ant/test_oracle.py` compares the entry's findings with what `ant verify` reports on the same data, as multisets of (rule, record, tier, place). Every difference must be one of these, each a row of the table, and each is shown to occur on a seeded graph. None occurs on the worked cases.

Issued: AD-1 to AD-7. Withdrawn: none.

| Id | Difference | Who reports it |
|---|---|---|
| AD-1 | a finding of a shape not carried (the waiver shape, the two bare role shapes) | ant-rdf |
| AD-2 | a reference to an IRI outside ant-rdf's namespace that no triple describes | the entry |
| AD-3 | a reference whose value is not an IRI (a literal or a blank node) | the entry |
| AD-4 | a reference on a subject that is no record (untyped, of a type not carried, or of two carried types), or that the record's type does not declare | ant-rdf |
| AD-5 | a dangling value of a waiver property (`waivesForTarget`, `waivedBy`) | ant-rdf |
| AD-6 | a reference to a subject that is no record (it has triples, but no carried type or two) | the entry |
| AD-7 | a reference reaching a record of a type the field's target does not list (an `ANT-REF-*` rule; ant-rdf's shapes carry no class constraint and its cross-reference check asks only existence) | the entry |

AD-2, AD-3 and AD-6 come from one rule of the base: a reference must reach a record (DC-4). ant-rdf asks only that the value, if it is an IRI in its own namespace, be the subject of some triple. AD-4 is the converse: the entry reads a record's fields from its one declared type. AD-7 comes from DC-4's other half, a reference reaching a record of the wrong type, judged by the base's checker of reference resolves (the `ANT-REF-*` rules, WP6b-1). Those rules declare `existence = elsewhere` (DC-9), so a value that reaches no record is found by the `ANT-XREF-*` rule of its field alone: one finding, as in ant-rdf. A blank value (an empty literal, or one of white space only) is the exception: the `ANT-XREF-*` rule reads it as absent and the `ANT-REF-*` rule reports it, still one finding; ant-rdf checks only IRIs, so like any literal it is AD-3.

## Needs

What ANT needs and the base lacks is in `needs.md`, beside this note.

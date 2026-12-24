# Source of the published schema

`ontology.ttl` and `shapes.ttl` are byte-for-byte copies of the glossary knowledge complex's published schema
(version 1), taken by absolute path from a read-only clone:

| | |
|---|---|
| Repository | `github.com/DynamicalSystemsGroup/glossary-complex` |
| Commit | `5216ac9b7cad148fce3642a57a14a14eb20da0b9` (20 Nov 2026) |
| Files | `glossary/kc/ontology.ttl` (blob `0ef193fd`), `glossary/kc/shapes.ttl` (blob `703e2bd8`) |
| SHA-256 | `ede3457c06fbbc85b1fa48df1b283bbc437316e612bcd5133ab84b075d400fee` (ontology), `f595739224edcee346612b3475d2e63c81055d6a496dea1f910aa1e45b36a98a` (shapes) |
| Written by | `knowledgecomplex` 0.2.0's `SchemaBuilder.dump_owl` and `dump_shacl` for `kcg.schema.build_corpus_schema` (`src/kcg/workspace.py`, lines 67-69) |
| Licence | none is stated in the source repository at that commit; copying is allowed (below) |

They are not edited. The entry reads them as they are: `glossary_entry.domain` builds its conformed shapes from
`shapes.ttl` by adding a `conform:rule` to each carried shape and leaving out the shapes it does not carry, and a
test compares the result with this copy. `docs/glossary/alignment.md` lists every element of the two files and
what became of it.

## The basis for copying

The source repository has no licence file. The ACE ruled that copying is allowed, on the chief engineer's word,
recorded verbatim in `work-packages/MISSION-decisions.md` (the row as it stands there):

| Mon 21 Dec 2026, 19:14 | Glossary knowledge complex in byoo (chief engineer, verbatim) | "glossary complex you can copy freely, the main thing is the schema. you can also see it in use in one of our other working sessions, where i am using it to organize a lit review for my knowledge commons paper. its a bit ad hoc but if we had byoo ready i would have used that to impose a process ontology in addition to the glossary knowledge complex schema" | WP6b may copy glossary-complex freely, with its schema as the main thing. His literature review for the knowledge-commons paper is a real use and a motivating case: the glossary schema plus a process ontology imposed on top. It is an input to WP6b's pairings and to the literature-review persona of amendment 2, if that is approved. The review's own content lives in another private repository and is not copied without his word; its form may be followed |

WP6b's scope (`work-packages/WP6b-scope-of-work.md`, "Findings and inconsistencies seen", note 6) records the same:
the 19:14 word covers the schema. The definitions in the complex's primer data are not copied here, and they keep
their own sources' licences (OD7).

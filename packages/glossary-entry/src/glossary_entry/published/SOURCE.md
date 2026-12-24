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
| Licence | none is stated in the source repository at that commit |

They are not edited. The entry reads them as they are: `glossary_entry.domain` builds its conformed shapes from
`shapes.ttl` by adding a `conform:rule` to each carried shape and leaving out the shapes it does not carry, and a
test compares the result with this copy. `docs/glossary/alignment.md` lists every element of the two files and
what became of it.

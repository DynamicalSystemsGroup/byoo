# The glossary's locality

The record of WP6b-2 R-7 (B3; OD5 (a), default 9), rendered by
`tests/glossary/test_glossary_locality.py`, which compares it byte for byte apart from the seconds and the
bound's verdict (`BYOO_WRITE_LOCALITY=1` writes it; `BYOO_FULL=1` times the synthetic graph). Counts, rule
ids and times only; all data are synthetic.

## The rules

Each locality is declared in `glossary_entry/domain/rules.ini`. Over a region a rule is run by its published
shape through `conform`, by the base's checker of its kind, or by the check the entry supplies, which the
entry's route (`glossary_entry.locality`) runs over the region the same way. GLO-FACE is run by both: its
property shape as published, its closed triangle in code (B3c).

| Rule | Kind | Locality | Run by |
| --- | --- | --- | --- |
| `GLO-AUDIENCE-FORM` | written-form | record | shape |
| `GLO-TERM-FORM` | written-form | record | shape |
| `GLO-SOURCE-FORM` | written-form | record | shape |
| `GLO-DEFINITION-FORM` | written-form | record | shape |
| `GLO-PROVENANCE` | value-in-set | record | shape |
| `GLO-ELEMENT-URI` | written-form | record | shape |
| `GLO-EDGE` | reference-cardinality | neighbourhood 1 | shape |
| `GLO-FACE` | reference-cardinality | neighbourhood 2 | shape and entry |
| `GLO-CLOSURE` | completeness-reference-resolution | neighbourhood 1 | base |
| `GLO-EDGE-ENDS` | edge-ends | neighbourhood 1 | entry |
| `GLO-FACE-SIDES` | edge-ends | neighbourhood 1 | entry |
| `GLO-SIGNOFF` | exception | record | entry |
| `GLO-EDGE-ONCE` | identity-unique | neighbourhood 2 | base |
| `GLO-FACE-ONCE` | identity-unique | neighbourhood 2 | base |
| `GLO-SOURCE-LICENSE` | field-presence | record | base |
| `GLO-DEFINITION-CITED` | field-presence | record | base |
| `GLO-GAP` | completeness-coverage | neighbourhood 1 | base |

In all: 5 neighbourhood 1, 3 neighbourhood 2, 9 record; no global rule.

## The worked data

`glossary_entry/worked/lanterns.ttl` (lantern making, invented): 26 records:
2 audience, 4 canonical-definition, 4 definition, 3 source, 4 term, 3 trusts, 6 uses.
Judged whole, its findings are those its ledger plants (`worked/planted.tsv`), each soft:

| Rule | Record | Tier |
| --- | --- | --- |
| `GLO-GAP` | `aud-buyers__uses__t-wick` | warning |
| `GLO-GAP` | `aud-makers__uses__t-mantle` | warning |

Region equals whole on 54 of 54 judgements: each record just written and the complex read from
nothing, both ways. Median region of a record just written, records within 0 hops: 2, 1 hops: 27, 2 hops: 27.

## The neighbour seeds

An edit to a neighbour only breaks the rule on an untouched record, the stated hops from what the edit touched.
Lower: the seed judged with the rule's reach one hop lower (it misses the break, or still equals).

| Rule | Declared | Seed | Hops | Region equals whole | Lower |
| --- | --- | --- | --- | --- | --- |
| `GLO-EDGE` | neighbourhood 1 | vertex-untyped | 1 | both ways | misses it |
| `GLO-CLOSURE` | neighbourhood 1 | vertex-statements-removed | 1 | both ways | misses it |
| `GLO-EDGE-ENDS` | neighbourhood 1 | vertex-retyped | 1 | both ways | misses it |
| `GLO-FACE-SIDES` | neighbourhood 1 | edge-retyped | 1 | both ways | misses it |
| `GLO-FACE` | neighbourhood 2 | triangle-opened | 1 | both ways | equals |
| `GLO-EDGE-ONCE` | neighbourhood 2 | edge-moved-onto-another | 2 | both ways | misses it |
| `GLO-FACE-ONCE` | neighbourhood 2 | face-moved-onto-another | 2 | both ways | misses it |
| `GLO-GAP` | neighbourhood 1 | face-statements-removed | 1 | both ways | misses it |

Seen and not changed (the declarations are B2's): `GLO-FACE` declares a reach its seed does not need;
lowered one hop, it still equals the whole there. A wider reach is never wrong, only slower.

## The hub

Every element is a member of the complex (`kc:hasElement`), so the complex is one hop from every record: a
rule of reach 2 reads the whole complex, and a change that adds a record touches the complex, so even reach 1
does. The timed change (a term added), with the records within each reach:

| Graph | Records | Touched | Region |
| --- | --- | --- | --- |
| worked data | 26 | 2 | 0 hops: 2, 1 hops: 28, 2 hops: 28 |
| synthetic | 1000 | 2 | 0 hops: 2, 1 hops: 1002, 2 hops: 1002 |

## Times

The change timed is a term added. Whole: the state after it judged by `domain.findings`. Region: the change
judged by `locality.judge_region`. FaceShape: GLO-FACE alone over the whole state, its property shape through
`conform` and its closed triangle in code, as `kcg` checks it (B3c; as the published SPARQL it took about half a
second a face). Coupling: `GLO-PROVENANCE` and `GLO-SIGNOFF` judged whole and graded by the base's evaluator
under a stand-in threshold law (the pairing's coupling is B4's). The synthetic graph repeats the worked data; on
it the whole runs, FaceShape and the coupling run side by side in worker processes, and the region route alone
after.

| Graph | Records | Faces | Whole | Region | FaceShape | per face | Coupling |
| --- | --- | --- | --- | --- | --- | --- | --- |
| worked data | 26 | 4 | 0.06 s | 0.10 s | 0.01 s | 0.001 s | 0.01 s |
| synthetic | 1000 | 152 | 2.72 s | 3.11 s | 0.13 s | 0.001 s | 0.15 s |

**The bound (default 9).** A whole judgement of the worked data took 0.06 s, under the bound of 10 s for a
command of the finish line. One of the synthetic graph took 2.72 s, under the bound: the clause of 24 Dec 2026,
16:24, which `tests/glossary/test_glossary_faceshape.py` checks in its own run. The hub keeps the region route
from shortening a judgement, and with a fast whole judgement it is not needed for time. The outcome is OD5 (a)'s
default: no locality lever and no coupling locality is built, and couplings are judged whole (FW-22), with this
measurement as the evidence.

# WP6-U1 handoff (paused by the ACE's order)

Branch `WP6-U1`, which is `dev` a3384668 plus U0 (c00380c9). The pause came during reading and design: **no entry file and no test has been written yet**. Nothing under `src/byoo`, `packages/scat-tools` or the U0 files has been touched. Confidentiality (dsg-ant-private): **none** was read. Only the public ant-rdf was read: the snapshot, plus `src/ant_rdf/verify.py` and `graph.py` (`load_shapes`, `new_dataset`) of the clone, read from outside it, with no command run inside it.

## Done (reading)

Read: the WP6 scope (all of it) and its decisions, `domain-contract.md`, the DC-14 rows of `assembly-checks.md` and `traceability.md` and how `docs/contracts/check.py` judges them (a coverage row must be `deferred` with a reason and an owner, or AX ids; R-15 bans `Actant`, `Tier-1` and similar words in the four contracts), `byoo.domain` (loader, registry, conform, completeness), `byoo.assembly.domain` (check 2), SCAT's `pairing.py`, `tbox.py`, `scat.ttl` and `rules.ini`, `lab_pairing.py`, the snapshot (core TBox, the three shape files, practices, hotel-keys), and `verify.py`.

What `verify.py` does: it runs pySHACL with `inference="none"` and `advanced=False` over core and warnings, loaded into an rdflib `Dataset`, with the data in `ds.default_graph`. It reports by the named parent shape. It drops `sh:Info`. Its cross-reference check is `_check_crossrefs` (lines 39-65 and 352-381): an object IRI of a listed property must be a subject somewhere, and only IRIs under `https://w3id.org/ant` that are not literals are checked.

## Design settled (to build next)

- **Meta-vocabulary namespace** `https://w3id.org/byoo/ant-entry#` (prefix `entry:`), passed to `load_domain`. Carried classes and properties keep ant-rdf's IRIs and carry `entry:key`, `entry:requiredField`/`optionalField`, `entry:EdgeType`, `entry:slug` and `entry:endpointOrder`. There is one field node per field key, `entry:field-<key>`, with `entry:predicate` naming the RDF predicate; the loader ignores that predicate and the record reader uses it. A field key is the predicate's local name (`label`, `description`, `source`, `participatesIn`, ...), so conform's `place` equals the field key. Generate `ant.ttl` once from the snapshot with a scratch script, copying the labels, comments and sources of the carried terms verbatim (CC0), and commit only the `.ttl`.
- **Record types (17, flattened, one type per record, no inheritance; ant-rdf validates direct types only):** actant, network, translation, problematization, interessement, enrolment, mobilization, inscription, immutable-mobile, fluid-object, program-of-action, anti-program, characterization, perspective, practice, black-box, mode-of-ordering.
  - Required fields are the Tier-1 `minCount` ones.
  - Fields whose `rdfs:domain` is a superclass are optional on its subclasses.
- **Mapped to value sets:**
  - `assignsRole`, whose members are the six role-class IRIs.
  - `hasStatus`, whose members are Stabilized, Precarious and Unravelled (a domain value set, G-9).
  - `hasDurability`, whose members are the three Durability subclasses.
  - `perspectiveHeldBy` maps to a text field, because agents are not records.
- **Edge types (DC-6), held as reference fields (allowed by DC-6's note):** enrols, translates, passes-through, speaks-for, corresponds-to, inscribes, draws-on, manifests-as, participates-in, has-program, internalizes, opposes, is-punctualization-of, has-moment, traces-to-passage, reads-same-program-as.
  - Reference-only: characterizes, withinNetwork, perPractice (the n-ary characterization, DC-5), authoredUnder, perspectiveGroundedIn.
- **The module `ant_entry/domain/__init__.py` exports:** DOMAIN, REGISTRY (with tiers `tier-1`/`tier-2`/`tier-3`), SHAPES, NAME/VERSION (read from the ttl's `owl:Ontology`), `declaration()` (a DomainDeclaration built SCAT's way: `declaration_from`, then `replace`), CASES (discovered from `cases/instances/cases/*`, so koi is added by data), `records(graph)`, and `findings(graph, shapes=, registry=)`. `findings` is `conform(...)` over the shape rules plus `run(...)` over the cross-reference rules only.
  - Overrides in the module: identity statements; scopes (case and perspective; practice takes none; inscription and perspective take case only); actant shareable with identity fields label and description; the cardinalities translation.hasMoment = at-least-one and characterization.withinNetwork = at-least-one.
- **Rules (rules.ini; every rule states its locality):**
  - One rule per carried shape, through `conform:rule`: ANT-NETWORK, ANT-ACTANT-IDENTITY (identity-equal-across-scopes), ANT-PERSPECTIVE, ANT-TRANSLATION, ANT-CHARACTERIZATION (reference-cardinality), ANT-CHAR-PRACTICE, ANT-CHAR-INVARIANCE, ANT-TRANSLATION-FRAME, ANT-ACTANT-LABEL, ANT-TRANSLATION-COMPLETENESS (completeness-coverage, count 4), ANT-INSCRIPTION-SOURCE, ANT-TRANSLATION-ANCHORED and ANT-PROGRAM-CARRIED (completeness-connectivity, neighbourhood 1).
  - Cross-reference rules (completeness-reference-resolution, tier-1, hard, neighbourhood 1, run by the base's checker): ANT-XREF-ACTANT, -TRANSLATION (on the 5 translation types), -CHARACTERIZATION, -BLACKBOX and -PROGRAM. Their fields together equal verify.py's list less the two waiver properties.
  - Tier-1 is hard and tier-2 is soft. There are no tier-3 rules, because the lint is not carried.
- **Conformed shapes:** copies of core and warnings with only a `conform:rule` added to each named shape. ConstraintWaiverShape and the two Bare*PatternShape shapes are removed, and lint is not carried. Test: the conformed graph, minus its `conform:rule` triples, is isomorphic to ant-rdf's shapes minus the removed shapes.
- **Oracle (tests/ant/test_oracle.py), parameterised over CASES:**
  - ant-rdf side: unmodified shapes, pySHACL `advanced=False`, `inference="none"`, report by named parent shape, plus `_check_crossrefs` reimplemented (cite verify.py:39-65, 352-381).
  - Both sides are compared as multisets of (source, record, tier, place).
  - The shape-to-rule map comes from `conform:rule`, which must equal the table.
  - Allowed differences, named in the table:
    - OD-1: not-carried shapes.
    - OD-2: a reference value outside the ant namespace (the entry reports it).
    - OD-3: a literal reference value (the entry reports it).
    - OD-4: a reference property on a subject whose one record type does not declare it, or on an untyped or doubly typed subject (ant-rdf reports it).
    - OD-5: the waiver properties.
  - Seeds: one data break per rule on each case (the oracle stays equal and the rule fires), and seeds for OD-1 to OD-4.
  - Mutations: remove a shape and remove an XREF rule, each of which must produce a difference; swap the tier map, which must produce a difference.
  - Expected on hotel-keys: three tier-2 findings (translation/main is unanchored; two programs are carried by no actant) and no tier-1 finding.
  - Still to check empirically: conform's `advanced=True` against ant-rdf's `advanced=False`.
- **Alignment:** `docs/ant/alignment.md` and `docs/ant/alignment.tsv`, with the columns term, kind, status, entry, how_or_why.
  - Rows: every class, property and named individual of the core, the ontology IRI, every shape (lint included), the PROV module, verify.py's check, and the difference rows.
  - Not carried (default 7): Scope, Analysis, AnalysisReport, ConstraintWaiver and its 5 properties, the 3 lint shapes, the 2 Bare shapes, ConstraintWaiverShape, and the PROV module.
- **DC-14:** keep the coverage row `deferred` (check.py requires it), but its reason states that ANT's domain entry declares a name and a version. In traceability, change only the Notes of the DC-14 row. Avoid the R-15 words.

## NEEDS found so far (outcomes proposed)

1. DC-10 has no checkers for reference cardinality, edge ends or identity across scopes. Outcome **(i)** under OD7 (a): the rules run through the conform route, and the gap is already recorded for WP6b and WP7.
2. Scopes (DC-7) are carried by no runtime record. Outcome **(i)** under default 8: they are declared, and judging is over the whole state. Raised for WP6b and WP7.
3. One type per record and no inheritance. Outcome **(i)**: types are flattened, the two multiple-typing shapes are not carried, and the record reader takes one declared type (OD-4).
4. A reference has one target type in the loader and in DomainDeclaration, while DC-4 says "one or more". ANT's `characterizes` reaches actants or translations, and `hasMoment` reaches any of the moments. Outcome **(i)** for WP6: the range class is declared, and findings are unaffected because ANT checks existence only. Raised as an **(ii)** candidate for WP6b.
5. DomainDeclaration has no name or version field (DC-14). Outcome **(i)**: the module exports them beside the declaration. U2 (PC-27) needs to cite them, so this is raised for WP6b.
6. The Tier-3 lint judges the ontology, not records. Not carried. It is an **(ii)** candidate (a new check-2 reason) and is not needed by the oracle, because verify's default run has no `--lint`.
7. Symmetry of an edge type (`readsSameProgramAs`, `correspondsTo`) has no slot in the loader's EdgeTypeDecl. Outcome **(i)**: it is noted in the alignment. The shapes list both directions explicitly.

## Next

Write the tests first (test_domain_entry, test_alignment, test_oracle) and commit them red. Then generate ant.ttl, write the shapes, rules.ini, the module, and the alignment md and tsv. Edit the DC-14 rows. Then run the checks the brief names; scripts/check.sh writes its output under `/private/tmp/claude-501/s/028331487638/scratchpad/wp6-u1/`.

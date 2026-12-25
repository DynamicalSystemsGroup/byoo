# ANT's domain entry: what it needs and the base lacks

Each need found while declaring ANT's domain in byoo's domain contract, with how the entry meets it today. Outcome **(i)**: declared with what the base has, inside the contracts, with no change to the base. Outcome **(ii)**: a candidate for an amendment to the base or the contracts; nothing is built for it here, and the entry works without it. ant-rdf is cited at commit `d71b34e`.

| # | Need | Contract element | How the entry meets it | Outcome |
|---|---|---|---|---|
| N-1 | Checkers for reference cardinality, edge ends and identity equal across scopes. DC-10 says the base provides them; `byoo.domain.registry.CHECKERS` has none of the three, and `run` refuses a rule of such a kind without a supplied checker. ANT states all three as shapes (`ant:CharacterizationShape`, `ant:TranslationShape`, `ant:ActantShape`). | DC-10 | Those rules run through the conform route, over ant-rdf's own shapes. The base's runner is used only for the cross-reference rules, whose kind it checks. | (i) for this entry; the gap between DC-10 and the base stays open (ii) |
| N-2 | Scopes are carried by no record. Check 2 judges scope declarations, but a record of the runner or the step has no scope value, and no checker reads one. ant-rdf runs today as one graph (ADR-0001, decision 5 of ant-rdf). | DC-7 | Case and perspective are declared dimensions and each type states the ones it uses; judging is over the whole state, as ant-rdf does. | (i); per-scope judging is (ii) |
| N-3 | A dimension's members cannot be declared as records of a type. DC-7 allows members "as fixed labels or as records of a declared type"; `DomainDeclaration.dimensions` holds a tuple of labels only. A perspective is a record. | DC-7 | Both dimensions are declared with no listed member; no constraint of ANT names a member, so check 2 has none to judge. | (i); a slot for record-typed members is (ii) |
| N-4 | One type per record and no inheritance. ant-rdf has subclasses, and two warning shapes fire only on a resource typed twice. | DC-1 | Types are flattened; a subject with two carried types is no record (allowed difference AD-4); the two bare role shapes are not carried. ant-rdf validates direct types only, so its findings are unchanged. | (i) |
| N-5 | A reference names one target type in the loader and in the declaration, where DC-4 says "one or more". `ant:characterizes` reaches actants or translations; `ant:hasMoment` reaches any of the moments. | DC-4 | **Closed by WP6b-1 A11** (a defect: the contract and the base disagreed, `WP6b-1-decisions.md` 09:06). A reference's target is one type name or a list of names in order, in the loader (`targetType`), the declaration and check 2 (RR-33 per member); a single name is held and judged as before. The entry declares `characterizes` as (actant, translation) and `hasMoment` as (translation and the four moments). Findings are unchanged (`tests/ant/test_ant_target_list.py`). | closed (the base meets DC-4) |
| N-6 | The declaration has no name or version (DC-14). | DC-14 | The entry's module exports `NAME` and `VERSION`, read from the ontology header of `ant.ttl`, beside the declaration, for a process record to cite. | (i); a slot in the declaration is (ii) |
| N-7 | The Tier-3 lint judges the ontology's own documentation, not records. | DC-9, check 2 | Not carried: ant-rdf's default run has no `--lint`, so the oracle does not need it. | (ii): a check of a domain ontology's documentation would be a new reason of check 2 |
| N-8 | An edge type's symmetry has no slot in the loader's edge type, though DC-6 lists "whether it is symmetric". `ant:readsSameProgramAs` and `ant:correspondsTo` are symmetric. | DC-6 | Noted in the alignment; ant-rdf runs no inference, and its shapes list both directions explicitly, so the conformed shapes do too. | (i); a symmetry slot is (ii) |
| N-9 | A rule stated by a shape that holds more than its kind (a presence beside a cardinality, a value-set field under a reference cardinality). | DC-10 | Each shape is one rule, declared with the kind of its main constraint; the note of the rule and the alignment say what else it holds. | (i) |

## Candidates for an amendment to the base or the contracts (outcome (ii))

For the packages that follow (the registries, the architecture note). None is needed by ANT's entry today; each is what the base or a contract would change to meet the need in the base rather than around it.

| # | What would change | Where |
|---|---|---|
| N-1 | Checkers of reference cardinality, edge ends and identity equal across scopes in the base's registry, or DC-10 corrected to say the conform route provides them | `byoo.domain.registry.CHECKERS`; DC-10 |
| N-2 | A scope value on a record, read by the runner and the step, so that a rule can be judged per scope | DC-7; the record and the step |
| N-3 | Dimension members declared as the records of a type, beside fixed labels | `DomainDeclaration.dimensions`; DC-7 |
| N-5 | A reference with several target types | the loader's field (`targetType`) and the declaration's reference; DC-4 |
| N-6 | A name and a version in the declaration, so that check 2 and a process record can read them there | `DomainDeclaration`; DC-14 |
| N-7 | An assembly reason judging a domain ontology's own documentation (ant-rdf's Tier-3 lint) | check 2 |
| N-8 | A symmetry slot on an edge type | the loader's edge type; DC-6 |

## The pairing and the worked cases: what they need and the base lacks

Found while assembling the pairing, building its broken copies and running the worked cases through the step
(`tests/ant/test_assembly.py`, `test_cases.py`, `test_readings.py`). Same outcomes as above. None blocks a
requirement.

| # | Need | Contract element | How the pairing meets it | Outcome |
|---|---|---|---|---|
| N-10 | RR-47 sees ant-rdf's waiver class only when it is declared as what it is in DC-13's terms (its `waivedBy` a decider, its justification a signature). Carried as an ordinary record type with five text fields, it is accepted by check 2, since the base infers nothing from a name (DC-13, last sentence). | DC-13, AX-14 | The entry carries no waiver class (it is not carried, `alignment.md`). The broken copy declares the decider and the signature and is refused twice with RR-47. A test records that the plain type is not seen. | (i); a slot or a reason that names a waiver in a domain declaration is (ii) |
| N-11 | `byoo.domain.conform` hands the caller's shapes graph to pySHACL, which adds two RDFS axioms to it (`owl:Class rdfs:subClassOf rdfs:Class`, `owl:DatatypeProperty rdfs:subClassOf rdf:Property`). `domain.findings` with its default shapes therefore changes the entry's module graph `domain.SHAPES`. After any such call, `test_domain_entry.py::test_conformed_shapes_differ_from_ant_rdfs_only_by_their_rule_ids` fails. It passes in the directory's order only because no earlier test makes that call. | DC-10 (the conform route); MX-4 | The pairing's judge hands `conform` a copy of the shapes on every call, and a test holds it. The domain entry's default, and the order dependence of that test, are the domain entry's to settle. Settled: `domain.findings` hands `conform` a copy of whatever shapes it judges with, its own or a caller's, and `test_domain_entry.py::test_judging_leaves_the_entrys_graphs_unchanged` holds the entry's shapes and vocabulary graphs, and a caller's shapes, triple for triple. | (i) for the pairing; `conform` validating over a copy of the shapes is (ii) |
| N-12 | Check 3 does not compare the record types an action writes with the domain's types. The process entry writes ant-rdf's class local names (`Actant`), and the domain's type keys are its own (`actant`). | AX-15, PC-13 | The case reader maps the two (`cases.LOCAL`, `cases.TYPE_NAME`). A test asserts that every written type has its domain type, and the step refuses a write of a type the action does not declare. | (i); an RR of check 3 for a written type the domain does not declare, through a declared name map, is (ii) |
| N-13 | A record of the step carries no scope (N-2). | DC-7, DC-8 | The reader keeps each record's scope beside its fields, as plain data the base does not read: the case, and the perspectives whose files state the record. A shared actant is one record that lists both. The readings tests read it, and the judge does not. | (i) |
| N-14 | The `waive` action lands on the step with its justification, and the step reads no tier. Only the waiver desk refuses a tier-1 waiver (the process entry's need in `process.md`, "the waive attachments are not read on the desk's route"). | PC-29 | The worked cases waive through the desk (`ConcreteTool.waiver_desk`). A landed `waive` writes no record, and its justification lands in X_P. | (i); as `process.md` records, (ii) |

## Locality: what it needs and the base lacks

Found while running WP5f's equivalence harness on ANT's rules (`tests/ant/test_locality_ant.py`, R-12). Same
outcomes as above.

| # | Need | Contract element | How the entry meets it | Outcome |
|---|---|---|---|---|
| N-15 | The base's region route judges only the rules a shape states. `byoo.domain.region.judge_region` runs each group of rules of one reach through `conform`, and reads a rule that no shape states as a global rule its pairing runs whole. ANT's five cross-reference rules (`ANT-XREF-*`) are stated by no shape: the base's own checker of their kind runs them (`byoo.domain.run`), and they are declared a neighbourhood of one hop (DC-15). Handed ANT's registry alone, `judge_region` makes none of their findings inside the region and carries those outside it, so its result lacks every cross-reference finding on the region. Its docstring says such a rule's findings are "neither run nor carried", which holds only for a rule declared global. | DC-15, DC-11 | The test runs the five rules over their region in the way `conform` runs a shape (the base's `run` over the records within the rule's reach of the region, keeping the findings on the region), and `judge_region` carries their findings outside it. With that, the region equals the whole on both worked cases, on a seed for each rule and on a neighbour seed for each, and the localities stand as declared. No step judges by region today (the step's judge is whole), so nothing the tool does is affected. | (i) for the entry; the region route running a registry's rules that have a base checker and no shape, over their region, is (ii) |

## Recommendations for the ACE's acceptance

Proposed by WP6-U6 (`work-packages/WP6-review.md`, "The needs table", which gives each reason and the check that
the need is still true on `dev` at `2c9e1cd2`). The ACE decides each at acceptance; these are proposals. The two
needs of the process entry are listed in `process.md` ("NEEDS") and named here P-1 and P-2.

| # | Recommendation |
|---|---|
| N-1 | met by the text of DC-10 (A4, merged at gate #2, `board.md` 22 Dec 04:15): `WP6b-1-decisions.md` Tue 22 Dec 03:28, "N-1's DC-10 text is approved as written: four kinds have a base checker, and the other three are met through the conformance route, with no kind added or removed" |
| N-2 | met by WP6b-A8 and WP6b-A8b (merged 23 Dec 2026, 2dceddab and 73c23f80): a record carries a scope value, one text or, for a shared record, a list of members (DC-7, DC-8), and the step reads one scope; judging a rule per scope stays OD4 (b)'s recorded gap (ACE) |
| N-3 | route to WP7 (D-13) |
| N-4 | no action: faithful to ant-rdf's direct-type validation; no finding changes |
| N-5 | route to WP7 (D-13) |
| N-6 | met by WP6b-1: DC-14 and PC-34, the name and version an entry states in its own declaration (approved at 03:28 in `WP6b-1-decisions.md` as "PC-34 and DC-14 (names and versions, ASM-7)"; A4 merged at gate #2; checked by `tests/assembly/test_versions.py`, A5, merged at gate #4, 22 Dec 09:37) |
| N-7 | route to WP7 (D-13) |
| N-8 | route to WP7 (D-13) |
| N-9 | no action: one shape is one rule, the rest stated in its note |
| P-1 (a ledger-only effect) | met by WP6b-1: PC-13's fifth effect, the action that only appends process records (approved 22 Dec 02:29 as "P-1's effect value" and at 03:28 as "PC-13's fifth effect (P-1)"; `src/byoo/process/ontology.py`), with WP5f's R2 as RR-84, a writing action with no written types (A5, merged at gate #4) |
| P-2 (the desk reading the `waive` declaration) | met by the waiver amendment, one amendment with N-14, SN-6 and SN-14 (OD2 (a), 22 Dec 02:29: "the waiver amendment (P-2, N-14, SN-6, SN-14, SN-15, SN-16)"; PC-29, MX-6, MX-9, RR-85; built by A6 and A6b, `WP6b-1-decisions.md` 04:16 and 08:00, merged at gate #4, 22 Dec 09:37; ANT's `tier-2` is a waiver rule) |
| N-10 | no action: the base infers nothing from a name (DC-13), by design |
| N-11 | closed on the entry side (`63a027f9`); the base side (`conform` validating over a copy of the shapes) met by WP6b-A3 (merged at gate #2, `board.md` 22 Dec 04:15; `tests/domain/test_conform_copy.py`, red at `f620afa4`) |
| N-12 | met by WP6b-1: RR-82, check 3 compares the record types an action writes with the domain's, through the pairing's name map (approved 02:29 and 02:57; 04:42: "RR-82 found a real gap, the one N-12 was written to expose"; A5, merged at gate #4) |
| N-13 | no action: met by the reader; the base-side need is N-2 |
| N-14 | met by the waiver amendment with P-2 (see P-2: approved 22 Dec 02:29; PC-29, RR-85; A6 and A6b, merged at gate #4) |
| N-15 | met by WP6b-A9 (merged at gate #4, 22 Dec 09:37): the region route runs the rules that have a base checker (`tests/domain/test_region_checkers.py`; ANT's own run retired in `tests/ant/test_locality_ant.py`). OD5 (a), 22 Dec 02:29: "A lever is built only if that measurement shows the region check slower than the whole; couplings stay judged whole"; the glossary measurement is WP6b-2's, so the levers have no outcome yet |

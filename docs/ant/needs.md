# ANT's domain entry: what it needs and the base lacks

Each need found while declaring ANT's domain in byoo's domain contract, with how the entry meets it today. Outcome **(i)**: declared with what the base has, inside the contracts, with no change to the base. Outcome **(ii)**: a candidate for an amendment to the base or the contracts; nothing is built for it here, and the entry works without it. ant-rdf is cited at commit `d71b34e`.

| # | Need | Contract element | How the entry meets it | Outcome |
|---|---|---|---|---|
| N-1 | Checkers for reference cardinality, edge ends and identity equal across scopes. DC-10 says the base provides them; `byoo.domain.registry.CHECKERS` has none of the three, and `run` refuses a rule of such a kind without a supplied checker. ANT states all three as shapes (`ant:CharacterizationShape`, `ant:TranslationShape`, `ant:ActantShape`). | DC-10 | Those rules run through the conform route, over ant-rdf's own shapes. The base's runner is used only for the cross-reference rules, whose kind it checks. | (i) for this entry; the gap between DC-10 and the base stays open (ii) |
| N-2 | Scopes are carried by no record. Check 2 judges scope declarations, but a record of the runner or the step has no scope value, and no checker reads one. ant-rdf runs today as one graph (ADR-0001, decision 5 of ant-rdf). | DC-7 | Case and perspective are declared dimensions and each type states the ones it uses; judging is over the whole state, as ant-rdf does. | (i); per-scope judging is (ii) |
| N-3 | A dimension's members cannot be declared as records of a type. DC-7 allows members "as fixed labels or as records of a declared type"; `DomainDeclaration.dimensions` holds a tuple of labels only. A perspective is a record. | DC-7 | Both dimensions are declared with no listed member; no constraint of ANT names a member, so check 2 has none to judge. | (i); a slot for record-typed members is (ii) |
| N-4 | One type per record and no inheritance. ant-rdf has subclasses, and two warning shapes fire only on a resource typed twice. | DC-1 | Types are flattened; a subject with two carried types is no record (allowed difference AD-4); the two bare role shapes are not carried. ant-rdf validates direct types only, so its findings are unchanged. | (i) |
| N-5 | A reference names one target type in the loader and in the declaration, where DC-4 says "one or more". `ant:characterizes` reaches actants or translations; `ant:hasMoment` reaches any of the moments. | DC-4 | The declared range class is the target. Findings are unchanged: ANT checks that a reference exists, not its type, and so does the rule of reference resolution the entry uses. | (i); several target types is (ii) |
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

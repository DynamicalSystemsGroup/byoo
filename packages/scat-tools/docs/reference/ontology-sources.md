# Sources of the ontology's wording

Every term of the ontology has wording, and each piece of wording has a source. This page gives it, one row for each
term: where the wording is adopted or adapted from, why it is ours where it is authored, and whether it was checked
against the source. The ontology file itself holds the model only: the page types, their fields, the edge types and
the value sets.

- **Source**: the published source the wording is adopted or adapted from, with what was and was not reached.
- **Authored**: the reason the term is authored here and not adopted, or how its wording was settled.
- **Verification**: `verified` (checked against the text of the source it cites), `unverified` (adopted wording that
  was not checked against the primary source; the cited secondary source says where it was read) or `authored` (our
  wording, so there is no source text to check).
- **Held in**: where the term lives now. `ontology` is the file `ontology/scat.ttl`. `contracts and code` is the
  page contracts and the constants in `scat_tools.tbox`. `docs` is this page. `dropped` is a term no code reads.

| Term | Held in | Source | Authored | Verification |
|---|---|---|---|---|
| `scat:Addresses` | ontology |  | No usable IRI exists: cds:addresses is bound to cds:Term and lives in one repository; the pair is read (concern, affordance), and the label reads in that direction. | authored |
| `scat:Affordance` | ontology | After Gibson, The Ecological Approach to Visual Perception (1979), p. 119, as quoted by Toyoshima (2017, CEUR Vol-2205). Gibson's book is an image-only scan and was not read directly; the paraphrase and its adaptation to technology are ours. SEBoK Capability is a near match (outcome-centred); WoT td:InteractionAffordance describes a Thing for machine consumers, so it is a pointer only. |  | unverified |
| `scat:Concern` | ontology | ISO/IEC/IEEE 42010 community site, conceptual-model page (first-edition wording: "A Concern is any interest in the system"). The 2022 edition of the standard was unreachable (HTTP 403), so whether it words this the same was not checked. SEBoK has no Concern entry. |  | unverified |
| `scat:Contributor` | ontology |  | A contributor is a page in the knowledge graph where the vault's attribution mode enables attribution; the page's required fields are the organiser's default: type, status and title, nothing else. | authored |
| `scat:EdgeType` | ontology |  | Carries the three edge types as data so no tool keeps a copy. Deliberately not a page type: an edge is no page, so it has no scat:key. | authored |
| `scat:Field` | ontology |  | Needed so required and optional fields, targets and value sets are stated once and a tool can generate models from them. | authored |
| `scat:Heldby` | ontology | The idea that stakeholders hold concerns is ISO/IEC/IEEE 42010's, as shown on its community site (first-edition wording). 42010 publishes no IRI, and prov:wasAttributedTo means authorship, not holding. | Authored IRI and pair direction (stakeholder, concern); the formal name reads inversely, so the definition fixes the direction, and the label gives the plain word. | authored |
| `scat:Index` | contracts and code |  | Bases that the tool generates once, so an index never goes stale. | authored |
| `scat:Narrative` | ontology |  | Authored in SCAT; the one page that replaces the raw and coded pairs, the relation pages and their class pages. Scenario and architecture are the optional kind field, not types of page. | authored |
| `scat:ProvidedBy` | ontology |  | No source found for an affordance-to-technology relation; the pair is read (affordance, technology), and the label reads in that direction. | authored |
| `scat:Stakeholder` | ontology | SEBoK glossary, Stakeholder, entry 1 (v2.14), which credits ISO/IEC/IEEE 15288:2015. Paraphrased. The standard itself was not read. 15288 says "individual or organization"; a collective is our usage. |  | unverified |
| `scat:StatusValues` | ontology |  | The order is carried by skos:memberList so no ordering property is needed. | authored |
| `scat:TableColumn` | contracts and code |  | Carries the column names, their order and the meaning of each cell as data, so the loader reads the table from one place. | authored |
| `scat:Technology` | ontology | SEBoK glossary, System Element (v2.14), which credits ISO/IEC/IEEE 15288:2015. Paraphrased. The standard itself was not read. SEBoK has no Technology entry, so the label "Technology" is ours. |  | unverified |
| `scat:authored` | docs |  | Provenance of authored wording. | authored |
| `scat:carriesStatus` | contracts and code |  | Replaces special-casing in tools; it marks the index, which is not a page of frontmatter. | authored |
| `scat:cellHolds` | contracts and code |  | Says which cell holds what, apart from the column's name in the header row. | authored |
| `scat:column-from` | contracts and code |  |  | authored |
| `scat:column-note` | contracts and code |  | Two narratives telling a pair are two tellings, each with its own note. | authored |
| `scat:column-to` | contracts and code |  |  | authored |
| `scat:column-type` | contracts and code |  | The verb or the slug is accepted so a person writes the plain words. | authored |
| `scat:discouragedField` | dropped |  | Kept from the earlier vocabulary so the reader changes little; the guidance it encoded (a scenario naming a technology) is not a rule now. | authored |
| `scat:done` | ontology |  |  | authored |
| `scat:draft` | ontology |  |  | authored |
| `scat:endpointOrder` | ontology |  | Was the order of a relation page's two endpoint fields; now the order of an edge type's two node types, so tools take it from the TBox. | authored |
| `scat:field-attributed_to` | ontology |  | A narrative's attributed_to links resolve to contributor pages in the knowledge graph; the ontology research's prov:wasAttributedTo sense of who a claim comes from, kept apart from the edge types. | authored |
| `scat:field-description` | ontology |  | An index shows name, short description, link. | authored |
| `scat:field-kind` | ontology |  | One narrative page, with scenario and architecture as an optional mark. | authored |
| `scat:field-status` | ontology |  |  | authored |
| `scat:field-claim_type` | ontology |  | Carried over from the raw scenario and raw architecture to the one narrative page. | authored |
| `scat:field-title` | ontology |  | Frontmatter key; not the file name, whose rule is decided elsewhere. | authored |
| `scat:field-type` | ontology |  | Frontmatter key chosen for tools to dispatch on. | authored |
| `scat:key` | ontology |  | Needed so tools need no other file for names. | authored |
| `scat:mapsTo` | dropped |  | Lets the vault be read as an ABox without a second table. | authored |
| `scat:optionalField` | ontology |  |  | authored |
| `scat:pageDescription` | ontology |  | Distinct from skos:definition, which defines the type itself and may be adopted wording. | authored |
| `scat:requiredField` | ontology |  | The full contract applies at done. | authored |
| `scat:requiredFrom` | contracts and code |  | Needed because type, status and title are required at every status while the rest are required at done. | authored |
| `scat:slug` | ontology |  |  | authored |
| `scat:source` | docs |  | Provenance of adopted wording. | authored |
| `scat:status` | ontology |  | Authored in place of adopting schema:creativeWorkStatus, which schema.org keeps in its pending area and may change; the tools read the key and gain nothing from the adopted IRI, while the instability is a risk. The closeMatch keeps the link for any export. Source for the pending status: schema.org v30.1 as read in the ontology trade study. | authored |
| `scat:stub` | ontology |  |  | authored |
| `scat:tableColumns` | contracts and code |  | Stated so the loader needs no other source. | authored |
| `scat:tableHeading` | contracts and code |  | Stated so the loader needs no other source. | authored |
| `scat:targetType` | ontology |  | Kept from the earlier vocabulary; brought back for attributed_to. | authored |
| `scat:valueSet` | ontology |  | Used for status and claim type (and kind). | authored |
| `scat:verb` | ontology |  |  | authored |
| `scat:verification` | docs |  |  | authored |

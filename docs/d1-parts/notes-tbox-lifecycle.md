# Grep-term notes: TBox and lifecycle (WP1-U4)

Source: scat-tools at ae1ba7d. Paths are relative to the scat-tools root; line numbers are from that hash. No lifecycle.toml exists in the repository at this hash: contracts/lifecycle.md:242 describes it (keys `stage`, `set_by`, at the vault root), and it is created in a vault at runtime. The only toml files are vault configs (scat.toml: `attribution`, `[caps]`) and pyproject.toml.

## Stages (process; contracts/lifecycle.md)
- unknown (the state before any stage is recorded): contracts/lifecycle.md:22, :179
- plan: contracts/lifecycle.md:53
- capture: contracts/lifecycle.md:69
- code: contracts/lifecycle.md:79
- synthesise: contracts/lifecycle.md:101
- analyse: contracts/lifecycle.md:129
- report: contracts/lifecycle.md:142
- validate: contracts/lifecycle.md:158
- transitions L1 to L20: contracts/lifecycle.md:179-198; predicate kinds `person` and `detect`: contracts/lifecycle.md:20, contracts/machine-interface.schema.json:116-135
- stage tools `which_stage`, `set_stage`: contracts/lifecycle.md:50; stage state file `lifecycle.toml`: contracts/lifecycle.md:242
- stage words: `stage`, `transition`, `predicate`, `required_inputs`, `allowed_outputs`, `produced_by`, `review`, `tools`, `prompts`, `skill_sections`, `detects`, `decides`, `set_by`: contracts/lifecycle.md:18-22, :50-198

## Statuses (record status, process; ontology/scat.ttl)
- scat:status (property): ontology/scat.ttl:269
- scat:StatusValues (ordered collection stub, draft, done): ontology/scat.ttl:274
- stub: ontology/scat.ttl:279; page-contracts.md:56-78
- draft: ontology/scat.ttl:283
- done: ontology/scat.ttl:287
- coupling carriers: scat:requiredFrom ontology/scat.ttl:333, scat:requiredField :301, scat:field-status :219, the `Required from` tables in contracts/page-contracts.md:332, :353, :374, :394, :436, :487, :512, severity by status contracts/rule-catalogue.md:64-80, SCAT-DONE-REFUSED contracts/rule-catalogue.md:739
- edge status derived from narratives: contracts/page-contracts.md:266
- status machine independent of stage: contracts/lifecycle.md:8-10, :247

## Roles and actants (process)
- organiser: contracts/lifecycle.md:21; accountable person: contracts/assistant.md:13
- coder: contracts/lifecycle.md:179-198 (`decides`); sets `done`: contracts/assistant.md:9
- setup person: contracts/lifecycle.md:21, :61
- note-taker: contracts/lifecycle.md:74
- reader (of the report): contracts/lifecycle.md:164
- assistant (AI assistant, proposes, never decides): contracts/lifecycle.md:21, contracts/assistant.md:11
- human user, CLI tools, AI assistant (actant types): contracts/assistant.md:3-11
- rule numbering A1 to A29 (permissions): contracts/assistant.md:23-90

## Node types and other page types (domain; ontology/scat.ttl)
- Stakeholder: ontology/scat.ttl:41 (key "stakeholder")
- Concern: ontology/scat.ttl:51
- Affordance: ontology/scat.ttl:61
- Technology: ontology/scat.ttl:72
- Narrative: ontology/scat.ttl:179 (page type, not a node)
- Statement: ontology/scat.ttl:187
- Contributor: ontology/scat.ttl:192
- Link: ontology/scat.ttl:199
- index (type held by the loader, not in the ttl as a class): contracts/page-contracts.md:528, ontology/scat.ttl:4-6

## Edge types (domain; ontology/scat.ttl)
- Heldby (holds) :92; Addresses (is addressed by) :101; ProvidedBy (is provided by) :110
- Reinforces :124; PullsAgainst :134; RaisedBy :145; Threatens :155; UnderminedBy :165
- meta: EdgeType :88; ConflictEdgeType :119

## Fields (scat:Field individuals; ontology/scat.ttl)
- field-type :214; field-status :219; field-title :224; field-description :229; field-claim_type :234; field-kind :239; field-attributed_to :244; field-broader :249; field-narrative :255; field-node :260
- vault config keys `attribution` (required, optional, disallowed) and `[caps]`: contracts/page-contracts.md:574-615, contracts/examples/scat.toml:1-4

## Candidate mechanism terms (generic in the ttl and contracts)
- scat:Field :210, scat:EdgeType :88, scat:key :295, scat:pageDescription :298, scat:optionalField :304, scat:endpointOrder :307, scat:opposes :321, scat:verb :324, scat:slug :327, scat:targetType :330, scat:valueSet :336
- stage/transition/predicate model: contracts/lifecycle.md:12-22
- machine-interface envelope (check, operation, refusal, fix, edit): contracts/machine-interface.md:17-38, contracts/machine-interface.schema.json:15-66, :540-550

## Examples (contracts/examples, ae1ba7d)
- All 20 files have a row (T-206 is README.md): 13 sample pages and 5 Base index files (mixed: the `status` line or column is process, the rest domain), README.md (domain) and scat.toml (domain). No exclusions.
- status lines in sample pages: line 3 of each stakeholder, concern, affordance and technology page and of funders-meeting.md; line 4 of the two narratives that carry `kind`; status columns of the Bases: line 11 of contracts/examples/index/*.base.

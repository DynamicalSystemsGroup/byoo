# G-7 spike outcome (WP3, deliverable D-5)

Status: finding of WP3-U5. Everything here is a finding about the practice of ant-rdf at commit `d71b34e`, which is all that exists. It decides nothing about the ANT process ontology, which is WP6's (mission D-5). The checkout was read, never written.

Evidence is cited as `ant:<path>:<lines>`, meaning the line range of `<path>` in `mzargham/ant-rdf` at `d71b34e`, readable with `git -C <checkout> show d71b34e:<path>`. A path read with `D-1:` is a section of `docs/d1-commonality-variability.md`.

## 1. Question

G-7 of the D-1 record asks for topological completeness: a closure requirement across process records, for example that every attested item names the guidance version it was judged against (D-1 gap G-7, `docs/d1-gaps.csv`; D-1 section 12.1). D-1 left its verdict `unknown` because the evidence for the need came from prior art only, and named what would settle it.

The question of this spike, as WP3 R-13 states it:

1. Does ant-rdf's practice, and so the ANT process ontology to be written, record a confirmation of an ingest batch as an artefact?
2. If it does, does that record name the shapes version the batch was judged against?

The question is asked about ant-rdf at `d71b34e`, and about what the contracts must permit so that the ANT process ontology may record such a confirmation. It is not asked whether the ANT process ontology will record one.

## 2. Method

1. A search of the whole checkout at `d71b34e` (every tracked file, instances and generated pages included) for any record, field or file written at or after a confirmation. Terms searched, case-insensitive: `confirm`, `attest`, `sign-off`, `signature`, `approv`, `review`, `ratif`, `waiver`, `guidance`, `version`, `owl:versionInfo`, `sha256`, `hashlib`. The command was `git grep -n -i -E '<terms>' d71b34e`, with the reading below applied to each hit.
2. A read of the ingest path (`ant:src/ant_rdf/ingest.py`, `ant:src/ant_rdf/cli.py`), the skills (`ant:.claude/skills/ant-ingest/SKILL.md`, `ant:.claude/skills/ant-mgmt/SKILL.md`), the permission list (`ant:.claude/settings.json`), the ontology and shapes files (`ant:ontology/material-semiotics-core.ttl`, `ant:ontology/shapes/ant-shapes-core.ttl`, `ant:ontology/shapes/ant-shapes-warnings.ttl`) and the statements of intent (`ant:ONTOLOGICAL_COMMITMENTS.md`, `ant:FUTURE_WORK.md`, `ant:CLAUDE.md`).
3. The nearest record that does exist, the constraint waiver, was read in full (creator, model, serialiser, shape, loader), because it is the only authored, dated, human-justified record in the process and the one a confirmation would most resemble.
4. A search for versions: where ant-rdf names a version of anything, and whether any shape or record names one.

## 3. Evidence

### 3.1 The ingest path leaves no confirmation artefact

- The notes ingest takes a boolean, not a reference: the command line flag is `--dry-run/--commit`, default dry run (`ant:src/ant_rdf/cli.py:867-878`, flag at line 872). Nothing identifies the review document, the reviewer or the confirmation.
- The review document is written on every run, dry or committing, to `/tmp/ant-review-<stem>.md` unless `--review-out` is given (`ant:src/ant_rdf/ingest.py:126-130`). It is a rendered list of candidates with the date, the mode and a count (`ant:src/ant_rdf/ingest.py:191-217`). It holds no reviewer, no confirmation mark and no version. It is not read back by the commit.
- The dry run returns after the review document (`ant:src/ant_rdf/ingest.py:132-137`). The commit run does not check that a dry run took place or that the review document exists: it parses the notes again, then writes each candidate through the same creators the other front-ends use (`ant:src/ant_rdf/ingest.py:109-117`, `139-152`, `155-164`). The commit run also rewrites the review document, with mode `commit` (`ant:src/ant_rdf/ingest.py:126-129`, `199`).
- The confirmation lives in the skill and the care text: an explicit "yes, commit these" before the commit (`ant:.claude/skills/ant-ingest/SKILL.md:33-38`), the dry run never bypassed (`ant:.claude/skills/ant-ingest/SKILL.md:55`), and the commit command used "only after the ethnographer confirms the review document" (`ant:CLAUDE.md:63-64`). The permission list allows both commands without a gate of its own (`ant:.claude/settings.json:12-13`).
- The statement of intent places content validity with the ethnographer, outside the graph, and says auto-extraction lands as candidates "requiring human confirmation" without saying that the confirmation is stored (`ant:ONTOLOGICAL_COMMITMENTS.md:100-104`, `110`). The deferral text for better parsers repeats the discipline of candidate, review and confirm (`ant:FUTURE_WORK.md:116-124`), and the first lines state a deliberately minimalist first release (`ant:FUTURE_WORK.md:5`).
- The other ingest path, raw uploads, records a sha256 of the file in the inscription's source field (`ant:src/ant_rdf/ingest.py:225-279`, hash at `245` and `264`). That is provenance of a file, written at registration; it is not a confirmation, and it names no shapes.
- The only other trace of a confirmation is git history, which the repository itself describes as the record of who changed what, when and why (`ant:abstract.md:17`). It is not an artefact of the ontology, and it is the repository's, not the model's.

### 3.2 The nearest record, the waiver, is authored and dated and names no version

- A waiver is created by `waive add` with a shape, a target, an author, a justification and an optional expiry; it is stamped with the day (`ant:src/ant_rdf/verify.py:201-232`). It is serialised with the shape, the target, the accountable agent, a date, the justification and the expiry (`ant:src/ant_rdf/serialize.py:143-153`; model `ant:src/ant_rdf/models.py:282-297`).
- Its validity is a structural rule of its own: exactly one shape, one target, one accountable agent, one date and a non-empty justification (`ant:ontology/shapes/ant-shapes-core.ttl:133-174`). The ontology describes it as append-only, with no co-sign and no default expiry (`ant:ontology/material-semiotics-core.ttl:313-317`, `552-587`; `ant:ONTOLOGICAL_COMMITMENTS.md:109`; `ant:adr/0000-foundational-decisions.md:134-138`).
- What it names of the guidance is the shape's identifier, which is a fixed name (for example `ant:TranslationAnchoredShape`, `ant:ontology/shapes/ant-shapes-warnings.ttl:168-171`) and not a version of it. The loader keys a waiver by (shape, target) alone, so a waiver applies to whatever the shape says now (`ant:src/ant_rdf/verify.py:384-404`).
- Refusals and tiers: Tier-1 shapes are not waivable and `waive add` stops with exit code 2 (`ant:src/ant_rdf/verify.py:1-13`, `209-214`). The skill has the scribe record the ethnographer's words verbatim (`ant:.claude/skills/ant-mgmt/SKILL.md:229-237`) and never invent the justification (`ant:.claude/skills/ant-mgmt/SKILL.md:251`).
- Append-only is by convention: the file name is the day and the tail of the target IRI, not the shape, and the file is written with a plain overwrite, so a second waiver for the same target on the same day replaces the first (`ant:src/ant_rdf/verify.py:220-222`, `238-239`, `497-502`; `ant:src/ant_rdf/serialize.py:341-353`).
- No waiver instance is committed at `d71b34e`: no tracked path contains `waivers` outside the generated concept pages (`git -C <checkout> ls-tree -r --name-only d71b34e | grep -i waiv` lists only `wiki/Concept-*.md` pages).

### 3.3 Versions that exist, and those that do not

- The ontology carries a version: `owl:versionInfo "0.1.0-draft"` on the core vocabulary and on the alignment module (`ant:ontology/material-semiotics-core.ttl:28-34`, `ant:ontology/ant-prov-align.ttl:34`), and the package has a version (`ant:src/ant_rdf/__init__.py:10`).
- The three shapes files declare no ontology header and no version: the search for `owl:Ontology`, `owl:versionInfo` and any date or version property in `ontology/shapes/` returns only the lint shapes' targeting of owl classes and properties (`ant:ontology/shapes/ant-shapes-lint.ttl:8-9`, `20-48`), which are not version statements.
- The verification run checks data against whichever shapes are in the working tree (`ant:src/ant_rdf/verify.py:81-107`; run in CI at `ant:.github/workflows/verify.yml:36-39`), and its report names findings, not a shapes version (`ant:src/ant_rdf/verify.py:109-124`).
- No written-at-confirmation field, file or record exists anywhere in the tracked tree: every hit of the search of step 1 is prose, a creator argument, a waiver term or generated pages that restate them.

## 4. Finding

**No confirmation record exists.** At `d71b34e`, ant-rdf's confirmation of an ingest batch is a spoken or typed "yes" in the skill's loop and a command line flag; it leaves no artefact in the graph, the files or the review document. It follows that no record exists that names the shapes version a batch was judged against, and the second half of the question has no subject.

Three observations bear on the finding, stated as observations.

1. **The review document is the nearest artefact and is not one.** It is written to a temporary location by default, it is regenerated by the commit run, and the commit does not refer to it (`ant:src/ant_rdf/ingest.py:126-130`, `139-152`).
2. **The one authored process record, the waiver, shows the pattern a confirmation could take and shows the same gap.** It has an accountable agent, a date and a justification, and it identifies the guidance by a fixed shape name with no version (section 3.2). Whether a record of this kind names a version is therefore, in ant-rdf, not a question of what was forgotten from a confirmation: no record in the process names one, and the shapes are not versioned (section 3.3).
3. **Contradiction of D-1.** None of section 7 of the D-1 record. Its statements that the confirmation "leaves no artefact", that no process state is stored except the waiver and the written Turtle, and its open points, agree with sections 3.1 and 3.2 (`D-1: section 7`). One narrower phrase is imprecise: the G-7 row of `docs/d1-gaps.csv` says "no process records exist to close over (no lifecycle, no signatures ...)", while section 7 and AC-4 of the same record count the waiver as a process record. The reading that fits both is that no lifecycle exists, no confirmation exists, and one process record exists (the waiver), which is signature-shaped (agent, date, justification) and names no version. The G-7 verdict is not changed by this: the closure rule has nothing to close over in ant-rdf for a confirmation, and the single record that exists carries no version to be checked.

The finding is of the first stated form. The forms "a record exists without a version" and "a record exists with a version" are excluded for a confirmation; for the waiver, the fixed-name finding above applies.

## 5. Implication for the contracts

What follows is what the process contract must permit, not what the ANT process ontology must do.

1. **A signature is an optional element of the process contract.** The contract supplies a way for a process ontology to declare that a transition or a record may carry a signature (an accountable identity, a time, and an optional justification). A process ontology that declares none, as ant-rdf today, remains valid. The finding is the reason it cannot be required: the second pairing's source practice has none.
2. **A reference from a signature to the guidance version it was made under is allowed and not required.** A process ontology that declares it may state what the version refers to; one that does not declare it is not rejected. Closure across such references (every signed item names the version it was judged against) is then a declared rule of a pairing's process ontology, evaluated by the base's per-action check or its assembly checks where decidable; it is not a rule of the base. The base states no version scheme.
3. **The waiver is the worked case that stays inside the contract.** It is a record that has an accountable identity, a time and a justification, that changes which results a check reports (AC-4), and that today identifies its guidance by name alone. The contract must let a pairing declare a waiver with or without a guidance version; the choice is the pairing's.
4. **A confirmation that leaves no record is also a valid pairing.** The contract must not make a recorded confirmation a condition of an admissible action, because ant-rdf's practice does not have one. A stricter pairing may require it.
5. **Review artefacts are domain or process content of a pairing, not a base element.** The base needs the mechanism (a signature, an optional reference, a declared closure rule); where a review document is kept, and under what name, is policy.

## 6. Routing

- **G-7 verdict for the breakdown:** update from `unknown` to the finding of section 4: for the ANT pairing, no confirmation record exists at `d71b34e`, so no closure over versioned confirmations can be evidenced from ANT; the need remains evidenced by prior art only (D-1 section 12.1). The need for the optional elements of section 5 is carried by the contract's permission of them, not by a requirement that ANT meets. Owner of the update: the PM of the breakdown at the next revision.
- **Amendment candidate:** none raised by this spike. The base needs no more than the optional signature and optional version reference of section 5, which are contract elements for `PC-`, so no change to the base statement of the mission follows. If WP3's process contract finds that the declared closure rule over signatures cannot be stated without a new base element, that is raised there as an amendment candidate, not here.
- **Open points passed to WP6** (the ANT process ontology is WP6's design call, using this finding):
  - whether the ANT process ontology records a confirmation of a batch as a record, which the finding shows ant-rdf does not today;
  - if it does, whether it names a shapes version, which would need the shapes to carry one first (section 3.3);
  - whether a waiver names a guidance version, and whether append-only is enforced rather than by convention (section 3.2);
  - where the review document is kept, since by default it is a temporary file the commit does not refer to (section 3.1).
- **Not routed:** the commit-gate and the permission list, which D-1 routes to G-11 and AC-7 (`D-1: section 7`).

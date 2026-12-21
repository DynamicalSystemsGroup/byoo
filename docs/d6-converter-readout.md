# Readout for mission D-6 (storage): can SCAT's pages and a Turtle store live together?

| | |
|---|---|
| For | the ACE, to take to the chief engineer, who decides mission D-6. This readout decides nothing. |
| From | WP2b (converter spike), unit U5 |
| Evidence | `spikes/wp2b/results.md`: one run of `spikes/wp2b/run_all.sh`, Sun 20 Dec 2026, byoo commit `6b334922`, Python 3.12.12, rdflib 7.6.0. Every figure below is in that file, or is marked as an estimate with its basis. |
| Words | As in `glossary.yaml`. Words the glossary lacks and this readout uses are listed at the end as proposed additions. |

## 1. Summary in plain words

The question: if the store of record is a Turtle file per scope (the clean set of the WP2 studies), can SCAT's authors keep hand-editing their Markdown pages, with a converter turning pages into the store and back?

What the spike found, on 279 pages in four sample vaults (13, 20, 36 and 210 pages):

1. **The conversion does not change what a page means, and after the first conversion it is stable.** Pages to store to pages, run twice: the second trip changed 0 pages in all four vaults, the second store was byte-identical to the first, and SCAT's own `read_vault` reads the converted pages as the same pages (fields, body, links) in all four. SCAT's own golden check gives the same results on converted pages once line numbers are masked (see 3.3 for the line-number caveat).
2. **It is not byte-exact.** Of 279 pages, 4 came back byte for byte as the author wrote them (all four in the 20-page vault); 275 were rewritten. Every rewrite is a style change in the frontmatter: double quotes dropped from titles and descriptions on 275 pages, and, on 28 more of those pages in the 210-page vault, lists written inline changed to one entry per line. In git that is 275 files changed, 421 lines added and 386 removed (88,280 bytes of diff hunks) on the first conversion, then nothing again.
3. **The Turtle store the converter writes is deterministic**: 1 distinct byte sequence in 5 fresh processes (different `PYTHONHASHSEED`, shuffled read order) on all four vaults. But that store does not yet hold SCAT's tellings (the edge rows of the narratives' tables). SCAT's own RDF export, which does hold them, was not deterministic on the two vaults that have tellings (5 distinct outputs in 5 runs on each), because each telling is written as a blank node. A store that holds tellings needs stable names for them.
4. **What the store does not hold**: page prose (by decision OD2, only a digest is held), comments in the frontmatter, the first of a duplicated key, the alias text of links, the Markdown tables (as tables), and files that are not pages. Status is held as a single fact per page, so a hand edit of `status` overwrites it: no earlier value, no actor, no time.
5. **Process records with several participants (a sign-off, an ANT-style waiver) can be written on a page and survive the round trip** if they are written as a `records:` list in the frontmatter (convention A). Written as table rows in the body (convention B) they lose information on three of four boundary cases.
6. **Effort**: a maintained converter that closes these gaps is about 32 person-days to build (low 19, high 55) and about 10 person-days a year to maintain (low 5, high 20). These are estimates, not measurements. Making it byte-exact would add about 10 more (low 5, high 20).
7. **A further option appears in the evidence** (option iv-a in section 6): pages stay canonical for what authors write; process records (X_P: status changes, sign-offs, waivers) are canonical in the Turtle store and are written by a command, not by hand; the store of structure is a one-way export. It changes 0 existing pages. The measures bear on it but it was not measured end to end.

## 2. What was measured, and on what

Commands and full outputs: `spikes/wp2b/results.md`. All scripts ran with `--frozen` and `rdflib==7.6.0` and exited 0.

| Vault | Pages | Tables (rows) | Golden fixture |
|---|---|---|---|
| contracts examples | 13 | 3 (10) | yes |
| spike | 20 | 0 (0) | no (second route: source against converted) |
| koi | 36 | 9 (28) | yes |
| node-pages (three sub-vaults of 70, each with its own `scat.toml`) | 210 | 72 (291) | yes |

The converter is a throwaway prototype (`spikes/wp2b/convert.py`, 717 lines). It reads pages with `scat_tools.vault.read_vault`, writes a Turtle store holding the frontmatter as typed values in page order, the body links, the digest of each body and process records, and writes pages back: frontmatter from the store alone in one canonical form, bodies copied from the source page and checked against the digest. Bodies are not in the store, by the ACE's OD2 call; section 7 says what holding them would need.

## 3. The measures

### 3.1 Round trip on bytes (R-2)

| Vault | Pages in / out | Byte-identical on first trip | Pages that differ | Second trip: pages changed | Store: triples, bytes |
|---|---|---|---|---|---|
| examples | 13 / 13 | 0 | 13 | 0 | 524, 26,431 |
| spike | 20 / 20 | 4 | 16 | 0 | 786, 36,697 |
| koi | 36 / 36 | 0 | 36 | 0 | 1,475, 76,864 |
| node-pages | 210 / 210 | 0 | 210 | 0 | 10,877, 643,952 |
| all | 279 / 279 | 4 | 275 | 0 | |

No page was unreadable or left unconverted. Byte-exact achievability (the ACE's OD1 question): **not achieved by the spike's converter (4 of 279)**. The classes of difference, from the script's own classification:

| Class | Pages | Lines (removed, added) |
|---|---|---|
| quoting: `title: "X"` written `title: X`, same for `description` | 275 (13, 16, 36, 210) | 358, 358 |
| list style: `attributed_to: ["[[a]]"]` written as a block list | 28, all in node-pages | 28, 63 |
| anything else (whitespace, key order, line endings, blank lines, comments) | 0 | 0 |

Whether a writer that quoted the way each page's author did would come back byte-exact was **not measured**. The 4 identical pages in the 20-page vault show that authors' quoting is mixed, so one fixed rule will not match everyone. Holding the original frontmatter text in the store, or a style-preserving YAML writer (`ruamel.yaml` imported fine in the reuse probe and was not run on SCAT pages), are the two ways in principle; neither was tried. The first would make the store carry a copy of each page's header.

### 3.2 What a SCAT user would see in git on the first conversion

The first conversion is the only one that shows: the second trip changed 0 bytes.

| Vault | Files changed (of pages) | Lines added, removed | Diff bytes (hunks only) | Kind |
|---|---|---|---|---|
| examples | 13 (13) | 23, 23 | 3,330 | quoting |
| spike | 16 (20) | 26, 26 | 3,568 | quoting |
| koi | 36 (36) | 39, 39 | 10,151 | quoting |
| node-pages | 210 (210) | 333, 298 | 71,231 | quoting on 182 pages; quoting plus list style on 28 |
| all (computed from the per-vault rows) | 275 (279) | 421, 386 | 88,280 | |

Example hunks as the script printed them: `-title: "Safety briefing"` / `+title: Safety briefing`; and `-attributed_to: ["[[lab-member-a]]"]` / `+attributed_to:` / `+  - "[[lab-member-a]]"`.

Not in that diff, because the prototype copies bodies from the source: the Markdown tables. If a page writer also regenerated the edge tables from the store, `losses.py` measured what it would change: in the examples 1 of 3 tables comes back byte-identical and 2 of 3 cell for cell, 4 rows spell the edge type differently (the verb, not the slug); in koi 9 of 9 tables are byte-identical; in node-pages 33 of 72 are byte-identical, and 39 tables (81 rows) differ only in column padding. So tables would add, on top of the diff above, roughly 40 re-padded tables and 4 re-spelled rows in these vaults. This was measured as regeneration from a store, not as a diff on written pages.

Inside the store, one thing a user would also notice: the converter's store is far larger than SCAT's own RDF export (524 against 159 triples in the examples, 786 against 54 in spike, 1,475 against 445 in koi, 10,877 against 523 in node-pages; ratios of about 3.3, 14.6, 3.3 and 20.8, computed from the printed figures). It holds every frontmatter field with its order, and the position of each field and link.

### 3.3 Behaviour (R-3)

SCAT's own golden digest was run unchanged on the converted vault and on the source vault. Where a fixture covers the vault, the comparison is against it.

| Vault | Outputs | Differ as is | Differ with line numbers masked |
|---|---|---|---|
| examples | 77 | 0 | 0 |
| spike | 93 | 0 | 0 |
| koi | 186 | 0 | 0 |
| node-pages `disallowed` | 331 | 0 | 0 |
| node-pages `required` | 340 | 44 | 0 |
| node-pages `optional` | 340 | 18 | 0 |

Known caveat, stated plainly: the pass bar the ACE set uses the masked comparison. As is, the outputs that differ are the `evidence:` outputs of pages whose list style changed (44 in `required`, 18 in `optional`): they differ only by line numbers, because writing a list one entry per line moves the lines below it. A user who compares evidence output before and after conversion would see those line numbers move. Meaning (`read_vault`, source against converted) is the same on all 279 pages. The store of converted pages differs from the store of source pages in the node-pages vault by 752 triples, all of the predicate `line` (key positions); on the other three vaults it differs by 0 triples.

The provenance fixture does not apply to a vault round trip (it holds the 48 ontology terms with their sources; no vault page enters it). The analogue the script ran, SCAT's `scat.ttl` (352 triples), is isomorphic after an rdflib re-serialise.

### 3.4 Determinism (R-4)

Each vault's store was written in 5 fresh processes (`PYTHONHASHSEED` 0, 1, 2, 3, 4242), reading pages in a shuffled order.

| Vault | Converter store: distinct byte sequences | Control (SCAT's `rdf.build` with rdflib's serializer): distinct, blank-node triples |
|---|---|---|
| examples | 1 | 5, 60 |
| spike | 1 | 1, 0 |
| koi | 1 | 5, 163 |
| node-pages | 1 | 1, 0 |

The pass (1 distinct) holds for the converter on all four vaults. The converter's store has no blank nodes because it does not write the reification of tellings, so this says nothing about a store that would hold them. The control shows the construct that varies: the 5 distinct outputs occur exactly on the two vaults that have blank-node tellings. A minimal store of tellings with a named identifier per row (`losses.py`) regenerated the tables cell for cell, in row order, for 2 of 3 tables in the examples, 8 of 8 in koi and 23 of 23 in each node-pages sub-vault; the table counts here (3, 8 and 3 times 23) differ from the 3, 9 and 72 tables counted elsewhere in the same output, and I did not reconcile them.

### 3.5 Losses and conventions (R-5)

Occurrences per vault are in the order examples, spike, koi, node-pages. Full table: `results.md`, section 3.

| What the page has | Fate | Occurrences | Convention needed |
|---|---|---|---|
| frontmatter keys with typed values | kept; fields equal after conversion on 13/13, 20/20, 36/36, 210/210 pages | | |
| double-quoted title or description | normalised (written plain) | 23, 26, 39, 270 lines | accept the change, or a quoting rule |
| inline lists | normalised (block lists) | 0, 0, 0, 28 lines | accept the change |
| key order on a page | kept (held per field) | pages off the common order: 2, 2, 0, 40 | none |
| status | kept as X_P: one fact per page, `seq` 1 | 13, 20, 36, 210 | append-only status-change records (see 3.6) |
| status history | lost: a hand edit overwrites the fact; no earlier value, actor or time | not in the sample; shown on a scratch copy | a write path that compares the page with the latest record |
| page bodies (prose) | not held (digest only), by OD2 | 2,573, 316, 21,276, 113,337 bytes | pages stay the home of prose, or hold it (section 7) |
| body links | target, line and column held | 35, 6, 93, 939 | drop line and column: they change on any edit above the link (shown: two lines inserted above 20 links, 21 triples removed and 21 added) |
| link alias text `[[a\|b]]` | lost from the store (stays in the body) | 4, 0, 37, 333 | none while bodies stay on pages |
| edge tables (rows, row order, which verb) | lost from the store | tables 3, 0, 9, 72; rows 10, 0, 28, 291 | a telling record per row with its row number |
| table padding the writer does not use | normalised | 1, 0, 0, 39 tables | accept, or hold raw cell text |
| rows that tell no edge; Statements sections | lost; none in the sample (synthetic probe) | 0, 0, 0, 0 | keep the table on the page |
| non-page files (Obsidian `.base` views, `.gitkeep`) | lost, listed | 5, 0, 10, 18 | blobs, or an exclusion rule |
| nested `scat.toml` | lost | 0, 0, 0, 3 | one store per `scat.toml`, or a config record |
| frontmatter comments; duplicate keys; the key `on`; CRLF and BOM | lost or normalised; none in the sample, shown by synthetic probes | 0 in all | refuse or warn at read |

Not measured, and without an inventory row: links of the form `[[stem#heading]]`, embeds `![[embed]]`, and the keys `tags` and `aliases` (Obsidian conventions). Whether they survive is unknown; the page bodies are copied as they are, so links and embeds in prose are not touched, but keys were not looked at by name.

### 3.6 The n-ary case (R-6)

`nary.py` wrote 11 records (sign-offs with two and with three participants, a status change history, a waiver of ANT's kind with author, justification and expiry) as Turtle process records, round-tripped them store to store (equal, second write byte-identical) and as two page conventions.

| | Convention A: `records:` list in the frontmatter | Convention B: tables in the body, one row per participation |
|---|---|---|
| Page to records, equal | yes | no (differs in an empty `reason`) |
| Page to store to records, equal | yes | no |
| Boundary cases kept (4: text containing `<br>`; sign-off with no participant yet; empty string against absent; a justification that is the word `yes`) | 4 of 4 | 1 of 4 (`yes`) |
| SCAT still reads the page | yes (18 body links, as before) | yes (18 become 36 body links: rows carry links) |
| Hand edits caught | misspelt key, prose date and unlinked person rejected; deleting all signers accepted (a legitimate delete) | prose date, rows that disagree rejected; padding and aliases accepted |

Two facts to carry with it:

- **A flat record cannot say who signed in which role.** With a signer list and a role list in one record, "a author, b reviewer" and "a reviewer, b author" produce the same bytes (True); one record per participation distinguishes them (False). A one-element list comes back as a bare value: the store holds sets of values, so a field's list-ness is not kept.
- **Convention A loses the order of the records as the author listed them.** Page to store to page returns the records in canonical order (kind, name), not the author's order (the script prints `records listed in the canonical order (kind, name) as written: False`). The records are equal as sets; a page whose records are listed in another order would show a reordering in git on its first conversion. This was seen on the scratch page of the n-ary run, not on the sample vaults, whose pages were not given a `records` key.

Status as X_P: a hand edit of `status` is detected by the check "page status equals `to` of the highest-seq status change for the page", and a write path would mint the next record (`seq`, `from`, `to`), taking `by` (the commit author or CLI actor) and `at` (the commit time) from outside the page. This is what makes X_P history part of the trajectory with its actors; without it the history stays in git.

## 4. Effort for a maintained converter (R-7)

All figures are **estimates**, in person-days at the spike's own pace (one engineer who knows `scat_tools`), as low, likely and high. The spike's time was not recorded; the sizes of the scripts are the only measured size (converter 717 lines, measurement scripts 3,772 lines). My basis is that product-quality code with tests is a multiple of spike code; the multiple is a judgement, not a measure.

| Component | Tied to | Low | Likely | High |
|---|---|---|---|---|
| C1 Page reader (adapter on `read_vault`) | Reuse: `read_vault` serves as is (13, 20, 36, 210 pages read, deterministic). Gaps: non-page files 5, 0, 10, 18; nested `scat.toml` 3; unreadable pages | 1 | 2 | 3 |
| C2 Turtle writer (rdflib serializer, ant-rdf's normalisation, stable names for tellings and records) | R-4: 1 distinct on 4 vaults; control 5 distinct on 2 vaults; reuse: rdflib as is for IRI-only graphs, ant-rdf technique | 2 | 4 | 7 |
| C3 Page writer, frontmatter, canonical form | R-2: 358 quoting lines, 28 list-style pages; key order 44 pages; defects (comments, duplicate keys, the key `on`) | 3 | 5 | 8 |
| C4 Table reader and writer (only if edges from tables are to live in the store) | R-5: 72 tables, 291 rows; 39 padding differences; 4 re-spelled rows; tellings regenerate in row order | 5 | 8 | 14 |
| C5 Conventions for n-ary records and status (convention A, status write path, reconciliation check) | R-6: A kept 4 of 4 boundary cases, B 1 of 4; status overwrite | 3 | 5 | 9 |
| C6 Tests: round trip stability, behaviour against the golden digest, determinism across processes, synthetic probes | R-2 to R-4 | 5 | 8 | 14 |
| **Build, structure only** | | **19** | **32** | **55** |
| C7 (optional) Style-preserving writer, to approach byte-exact | R-2: 275 of 279 pages differ; not tried | 5 | 10 | 20 |
| **Maintenance per year** | SCAT page-shape changes, ontology changes, rdflib upgrades | 5 | 10 | 20 |

Assumptions: structure only (OD2 main case); SCAT's page types and table formats change at most a few times a year; one reviewer per change; no new page types beyond today's (affordance, concern, stakeholder, narrative and the others in the vaults). What would make the range wrong: holding prose (section 7); a new page type or table format; Obsidian behaviour (not measured); a store that must hold tellings with identity across edits (the identity rule is a design choice not made here); C4 dropped (then lower by its cost).

What each option needs instead (same unit, same kind of estimate; builds on the components above):

| Option | Needs | Low | Likely | High | Maintenance per year (low, likely, high) |
|---|---|---|---|---|---|
| (i) Turtle canonical, pages by converter | C1 to C6 (above) | 19 | 32 | 55 | 5, 10, 20 |
| (ii) Turtle canonical, no hand-edited pages | one-off import (C1, C2, about half of C6): 3, 6, 10; an authoring command and form for all record types: 5, 10, 18; read-only generated views if wanted: 2, 4, 8 | 10 | 20 | 36 | 3, 6, 12 |
| (iii) Markdown canonical, Turtle as derived export | C1, C2 (with stable names for tellings), the half of C6 that covers determinism and meaning | 6 | 11 | 18 | 2, 4, 8 |
| (iv-a) Markdown for what authors write, process records canonical in the store | (iii) plus C5's record writer and the reconciliation check | 10 | 18 | 30 | 3, 6, 12 |

The (ii), (iii) and (iv-a) rows are rougher than the first: no prototype of an authoring command or a record-only store was built; only the reader, writer and the n-ary and status checks were.

## 5. Reuse that exists (R-8; mission R-12)

From `reuse.py` and `spikes/wp2b/reuse-findings.md`. Nothing is proposed for building that one of these already does well enough.

| Candidate | What it did in the run | Verdict |
|---|---|---|
| rdflib Turtle serializer and parser | Deterministic for IRI-only graphs in any insertion order (1 distinct hash in 5 seeds); not deterministic with several top-level blank nodes (5 distinct); parse then serialize of SCAT's own Turtle is byte-identical | As is for IRI-only graphs; with a wrapper where blank nodes occur |
| rdflib canonicalisation (`rdflib.compare`) | 1 distinct canonical hash in 5 seeds on all four vaults, including the 10-and-28 blank-node vaults | As the "same graph?" oracle; as a label stabiliser, to be confirmed |
| `scat_tools.rdf.export_rdf` | Pages to graph, one way, no bodies: 159, 54, 445, 523 triples; byte-deterministic on spike and node-pages (0 blank nodes), not on examples and koi (5 distinct each) | With a wrapper for blank nodes; not as the converter (lossy, one way) |
| `scat_tools.export.export_edges` | 16 files per vault, deterministic on all four, 0 refused | Reference for table conventions and a behaviour check; not part of the converter |
| `scat_tools.vault.read_vault` | Reads 13, 20, 36, 210 pages (54, 108, 162, 994 frontmatter keys) deterministically; keeps line numbers; does not keep quoting or key text; writes nothing | As the page reader |
| ant-rdf `write_turtle` | Byte-identical to a committed store file after parse and write; deterministic over shuffled records because it sorts lists and uses IRIs for every record | Technique (about five lines of normalisation, sorted lists, an IRI per record), not the code |
| Libraries for frontmatter and tables: python-frontmatter, markdown-it-py, mistune, ruamel.yaml | Imported and run on one line each; not run on SCAT pages | `ruamel.yaml` is the candidate for a style-preserving writer (C7); none writes Markdown tables back |

Nothing covers: the graph-to-pages direction, a table writer, a frontmatter writer that keeps the author's quoting, prose, the n-ary and status conventions, and stable names for tellings.

## 6. Options for D-6 (R-9)

Each option is stated without a lean. The converter's first-conversion diff of section 3.2 applies to (i) and (ii) and to the hybrid (iv-b).

### Option (i): Turtle canonical, pages by converter

- **What an author does differently.** Writes pages as today; a conversion step (a command or a hook) takes the pages into the store, and pages are regenerated from the store. Titles lose their quotes and some lists become block lists the first time; after that nothing changes. Frontmatter comments and duplicate keys are not kept. A hand edit of `status` is a change the store must either refuse or record.
- **What SCAT's users notice on Monday.** 275 of 279 pages in the sample show a diff in git once (421 lines added, 386 removed; sums computed from the per-vault outputs, arithmetic in `results.md`); about 40 tables would also be re-padded if tables are regenerated; SCAT's evidence output shows moved line numbers on 62 outputs in the node-pages vault (44 and 18, 3.3; the sum 62 is computed).
- **What is lost.** Items in 3.5. With prose left on the pages (OD2 main case) the store cannot regenerate a page alone: it needs the page's body. In that reading the store is canonical for fields and records and the page is canonical for prose; that is the hybrid called (iv-b) below.
- **What a reviewer or the engine reads.** The store (Turtle) for structure; the converter's output pages for prose. The engine can read the graph directly.
- **What it costs.** About 32 person-days to build (19 to 55) and 10 a year (5 to 20), plus 10 (5 to 20) for byte-exact.
- **What it makes possible.** Process records in the store (TS-4 R) with n-ary shape native: a sign-off with participants and roles, a waiver with author, justification, expiry; X_P status history as append-only records with actor and time, if the write path exists.

### Option (ii): Turtle canonical, no hand-edited pages

- **What an author does differently.** Stops editing pages. Edits go through a command or form that writes the store; if pages exist at all they are generated, read-only views. Prose must live in the store (section 7), because there is no page to hold it.
- **What SCAT's users notice.** All 279 sample pages stop being the place of work; Obsidian is a viewer. This is the change to SCAT's user-facing behaviour that the mission lists as a non-goal and that WP2 left to the chief engineer.
- **What is lost.** Hand editing, the Obsidian authoring surface; everything in 3.5 that depends on pages (comments, key order as text).
- **What a reviewer or the engine reads.** The store and generated views.
- **What it costs.** About 20 person-days (10 to 36) plus 4 (2 to 7) if prose is held as text, and 6 a year (3 to 12). No authoring command was prototyped, so the build figure is the roughest of the four.
- **What it makes possible.** One writer and no page-to-store converter to maintain after the one-off import; the store can be byte-checked in CI as ant-rdf's is. Process records and X_P history with actor and time would exist only once the authoring command is built; it was not built or prototyped here, so none of this was measured for (ii).

### Option (iii): SCAT's Markdown vault canonical

- **What an author does differently.** Nothing. Pages are written and edited as now. The store is derived, one way (pages to Turtle), for the engine and for review.
- **What SCAT's users notice.** 0 pages rewritten. The derived store is new files, large (10,877 triples, 643,952 bytes for the 210-page vault).
- **What is lost.** Nothing from the pages. In the store: bodies, alias text and table rows unless the export holds tellings. X_P stays one fact per page and history stays in git (3.5): a hand edit of `status` has no actor or time on the page. N-ary process records need convention A on the page (it works; B does not).
- **What a reviewer or the engine reads.** The pages for review; the derived graph for the engine (the vault derives its graph, as today).
- **What it costs.** About 11 person-days (6 to 18) and 4 a year (2 to 8). The one defect to fix is the identity of tellings: `export_rdf` is non-deterministic where they occur (5 distinct outputs of 5 on two vaults).
- **What it makes possible.** The engine gets a graph with no change to how SCAT is written. Not possible without more work: attributable status history; X_P as appended records; a store that is the single record.

### Option (iv): options the evidence shows

Two further options appeared in the evidence. They are stated here as candidates; any lean is in the Recommendation section.

**(iv-a) Pages canonical for what authors write; process records canonical in the store; the structure export is one way.**

- **What an author does differently.** Writes nodes, edges, tables and prose on pages as now. Status changes, sign-offs and waivers are recorded by a command that appends a record to the Turtle store with actor and time; the page's `status` field is checked against the latest record, so a hand edit with no record is reported (`nary.py` section 5 shows the check detecting it).
- **What SCAT's users notice.** 0 existing pages rewritten. A new records file per scope, and one new check.
- **What is lost.** Nothing from pages. Hand edits of status without a record are flagged rather than silently accepted.
- **What a reviewer or the engine reads.** Pages for X_D; the records for X_P; the engine reads one graph made of the derived structure and the records (the merge point of TS-1 is not examined here).
- **What it costs.** About 18 person-days (10 to 30) and 6 a year (3 to 12).
- **What it makes possible.** Process records n-ary in their native shape (a participation per role) and X_P history as part of the trajectory, with no converter back to pages, and no first-conversion diff.
- **What was not measured for it.** The command and the check were not built as a system: only the pieces (the record shape, the reconciliation check on a scratch page). Two clones both appending records, and how the engine merges X_P with X_D, are untested.

**(iv-b) Pages canonical for prose, structure canonical in the store.** This is option (i) with prose left on the pages, which is what the spike's converter is. Same diff and cost as (i); named separately because it is what (i) means under OD2's main case.

## 7. Holding prose in the store: what it would need, and what it costs (OD2)

The store holds each body as a SHA-256 today. Holding it would need:

- The body as a text literal per page, in LF, with a decision on CRLF and BOM (both normalised today; shown on synthetic probes only).
- Links, positions and alias text read from the body rather than held (alias text then comes back; line and column are dropped, because they change on any edit above them).
- A decision on the tables: left as text inside the body (nothing parsed; the edges are read from the body as SCAT does today), or parsed into telling records with row numbers, the verb and padding rules (C4, 5, 8 or 14 days), plus the rows that tell no edge and the Statements sections, whose positions among the prose would also need to be held.
- Size: bodies are 137,502 bytes over the four vaults (2,573 + 316 + 21,276 + 113,337), against 783,944 bytes of store (sum of the four store sizes above): the store would grow by about 18 percent (computed). The behaviour of multi-line literals in rdflib's Turtle output (escapes, line-based diffs in git) was not measured.
- Cost (estimate): 2 to 7 person-days, likely 4, for bodies as text; C4's range on top if tables are parsed.

The practical point: if authors keep editing pages, a copy of the prose in the store is a second copy and the pages stay canonical for it. Prose canonical in the store only works with option (ii), where there is a command or editor in place of the page; that is its main cost.

## 8. What the evidence bears on in the WP2 studies

- **TS-2 B (deterministic Turtle per scope).** Holds for the converter's store (1 distinct on 4 vaults, shuffled order). Does not yet hold for a store with tellings (control: 5 distinct on 2 vaults), which needs stable names. The size of the store is 3.3 to 20.8 times SCAT's own export.
- **TS-3 A (frontmatter with Markdown tables).** The pages keep their meaning through the store (279 of 279) and are stable after one conversion; they are not byte-stable (4 of 279). Tables are the weakest part: not held, and regenerated with about 40 re-padded tables and 4 re-spelled rows in the sample.
- **TS-4 R (process records in the store).** Native for n-ary records (a participation per role distinguishes what a flat record cannot); on pages, convention A carries them and B does not. Status history exists only if a write path mints records; a hand edit of the field otherwise leaves no trace outside git.

I did not recompute the studies' scores.

## 9. Not measured

- Byte-exact round trip with a style-preserving writer or with original text held (3.1); a quoting rule tuned to each vault.
- Whether the first-conversion diff would be smaller with another rule; the 4 identical pages show mixed author style.
- Prose in the store (section 7); the behaviour of long literals in Turtle and in git diffs.
- Tellings in a store with stable names: only a minimal version was written (3.4), and its table counts (3, 8, 3 times 23) were not reconciled with the counts of tables elsewhere (3, 9, 72).
- `[[stem#heading]]` links, `![[embed]]` embeds, and `tags` and `aliases` keys: no inventory rows.
- Obsidian itself: whether a vault of converted pages opens, links and renders the same in the application and its plugins.
- Git behaviour of a large store file under two writers (merge conflicts).
- Two clones appending status records; the merge of X_P with X_D for the engine.
- Time of the spike's own build, and any performance beyond the 210-page vault.
- Anything on vaults other than the four.

A measure that came out differently on different vaults: the list-style diff and the evidence-output movement occur only in the node-pages vault; the quoting diff appears on every vault; determinism of SCAT's own export depends on whether a vault has tellings.

## Recommendation (PM view)

This section is the PM's; the ACE may adopt it or not. It is separate from the options above, which are stated without a lean.

- **Lead candidate: (iv-a).** It is the only option that leaves existing pages and authors' habits untouched (0 pages rewritten) and still gives what the clean set was after for the process side: n-ary records in their native shape and X_P history with actor and time. It is also cheaper than (i) by about 14 person-days likely and has no table or prose conversion to maintain.
- **Fallback: (iii)**, the cheapest, if the chief engineer wants no change to how process state is kept; its cost is that history stays in git and n-ary records ride on convention A.
- **Not recommended now: (i).** For 32 person-days and 10 a year it rewrites 275 of 279 pages once and moves evidence line numbers, to give a store that cannot yet regenerate a page without the page. It would earn its cost only if the engine must read the pages' structure from the store as the single record.
- **(ii) is the cleanest end state and the largest change to SCAT's users.** It is the chief engineer's call because it changes SCAT's behaviour; the evidence adds that its cost is dominated by an authoring command not built here.
- **What would change this view.** The chief engineer requiring one canonical graph for structure and records; evidence from TS-1 that the engine cannot merge X_P and X_D from two sources; a style-preserving writer measured to give a byte-exact round trip at a small cost.
- **Two things I would measure before D-6 closes, each small:** a quoting rule fitted to authors' style (to see how far the first-conversion diff of (i) can fall), and an end-to-end prototype of (iv-a)'s record command and reconciliation check on a scratch vault.

## Proposed glossary additions

Terms this readout uses that `glossary.yaml` lacks: **page** (one Markdown file with frontmatter and body, one node or narrative of a vault); **vault** (a directory of pages with one `scat.toml`); **store** (the Turtle file or files that hold the record in the clean set); **telling** (one row of a narrative's edge table: an edge as one narrative states it, with its row order); **process record** (a record of an action on X_P with actor and time: status change, sign-off, waiver); **first-conversion diff** (what git shows when a vault goes through the converter once).

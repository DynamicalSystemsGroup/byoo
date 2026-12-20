# WP2b results record (D-2)

The printed output of the spike scripts on the sample set of scope R-1, from one run of `spikes/wp2b/run_all.sh`.
This file is the record; the figures in `docs/d6-converter-readout.md` are taken from it.

| Item | Value |
|---|---|
| Date of the run | Sun 20 Dec 2026 (New York) |
| byoo commit (carries `packages/scat-tools`) | `6b334922` (branch `dev` at the start of unit U5) |
| ant-rdf commit (read only) | `d71b34e` |
| Python | 3.12.12 |
| rdflib | 7.6.0 (pinned in every command: `--with rdflib==7.6.0`) |
| pydantic, PyYAML (reuse probe only) | 2.14.4, 6.0.5 |
| Command that produced all of it | `spikes/wp2b/run_all.sh` (exit 0; about 2 min 10 s, the round trip dominates) |
| Exit codes | every script 0; `run_all.sh` 0 |

The same five scripts were first run one by one before `run_all.sh`; the round trip, loss inventory and n-ary
outputs were identical to those below; the determinism script's first-versus-second-run control diff differs
between runs (it shows blank-node labels, which change every process; that is the finding), and its counts are
the same. Paths in the outputs are shown as `<repo>` (the working copy) and `<ant-rdf>`.

## Sample set (R-1)

| Vault | Path | Pages | Note |
|---|---|---|---|
| examples | `packages/scat-tools/contracts/examples` | 13 (14 `.md` files; README is not a page) | has tables (3) and blank-node tellings in SCAT's own export |
| spike20 | `packages/scat-tools/research/toolchain/spike/vault` | 20 | no tables |
| koi36 | `packages/scat-tools/research/range/koi/vault` | 36 | 9 tables |
| node-pages210 | `packages/scat-tools/research/node-pages/vault` | 210 (three sub-vaults of 70: `disallowed`, `optional`, `required`, each with its own `scat.toml`) | 72 tables |

No vault of the default set was left out. Total: 279 pages. The golden fixture `wp42_outputs.json` covers
examples, koi36 and the three node-pages sub-vaults; no golden fixture covers spike20 (the script says so and
uses the second route of R-3: source against converted). The provenance fixture does not apply to a vault round
trip (the script says why).

## Requirement to script map

| Requirement | Check (scope) | Where below |
|---|---|---|
| R-1 sample set | `run_all.sh` prints the set with page counts | section 1 (each vault's header line "pages in N") and the table above |
| R-2 round trip on bytes | `roundtrip.py` counts | section 1 |
| R-3 behaviour | `roundtrip.py` (behaviour lines) | section 1 |
| R-4 determinism across processes | `determinism.py` | section 2 |
| R-5 loss inventory | `losses.py` | section 3 |
| R-6 n-ary case | `nary.py` | section 4 |
| R-8 reuse probe | `reuse.py`, and `reuse-findings.md` | section 5 |
| R-7 effort, R-9 options, R-10 nothing unmeasured | no script: inspection of `docs/d6-converter-readout.md` | the readout (estimates are marked there, with their basis) |
| R-11 boundary, R-12 scripts | git diff and ruff; checked by the unit's acceptance output, not printed here | not in this file |

Reading the first-conversion diff: it is `git diff --no-index` of the source pages against the pages after one
trip, frontmatter only; the converter copies bodies from the source (OD2, structure only), so the diff shows no
table change. The table figures come from `losses.py` ("TABLES").

## Computed figures used in the readout (not printed by any script)

Sums of the per-vault figures printed in section 1 (order: examples, spike20, koi36, node-pages210):

| Figure | Arithmetic | Result |
|---|---|---|
| Pages | 13 + 20 + 36 + 210 | 279 |
| Pages byte-identical on first trip | 0 + 4 + 0 + 0 | 4 |
| Pages that differ | 13 + 16 + 36 + 210 | 275 |
| Lines added in the first-conversion diff | 23 + 26 + 39 + 333 | 421 |
| Lines removed | 23 + 26 + 39 + 298 | 386 |
| Diff bytes (hunks only) | 3,330 + 3,568 + 10,151 + 71,231 | 88,280 |
| Evidence outputs that differ as is | 44 (required) + 18 (optional) | 62 |
| Store bytes | 26,431 + 36,697 + 76,864 + 643,952 | 783,944 |
| Body bytes (loss B1) | 2,573 + 316 + 21,276 + 113,337 | 137,502 (17.5 percent of 783,944) |
| Store against SCAT export, triples | 524/159, 786/54, 1,475/445, 10,877/523 | 3.3, 14.6, 3.3, 20.8 |

## 1. `roundtrip.py` (R-1, R-2, R-3)

The sample set with page counts, the byte-exact and canonical-stability counts, the first-conversion diff as git would show it, meaning kept, and behaviour (SCAT's golden digest) for each vault.

Command:

```
uv run --frozen --package scat-tools --with rdflib==7.6.0 python spikes/wp2b/roundtrip.py
```

Output (exit code is the last line):

```
WP2b-U2 round trip: rdflib 7.6.0, python 3.12.12
== examples  (<repo>/packages/scat-tools/contracts/examples)
pages in 13, out 13, copied as bytes (unreadable) 0, not converted 0; store 524 triples, 26431 bytes, blank nodes 0
files not carried by the store: md not pages 1, other 5
byte-exact on first round trip: 0 of 13 pages identical, 13 differ; scat.toml identical: True
canonical stability (second round trip): 0 of 13 pages change, store 3 identical to store 2: True -> PASS
store of converted pages equals store of source pages: True (0 triples differ; predicates [])
first-conversion diff in git: 13 files changed, +23 -23 lines, 3330 diff bytes (hunks only)
  class quoting: 13 pages, 13 blocks, -23 +23 lines
  pages with exactly [quoting]: 13
  sample, quoting:
    --- a/affordance/safety-briefing.md
    +++ b/affordance/safety-briefing.md
    @@ -4,1 +4,1 @@
    -title: "Safety briefing"
    +title: Safety briefing
meaning (read_vault, source vs converted): SAME (13 vs 13 pages) 
behaviour [examples]: 77 outputs; converted vs source differ: 0 as is, 0 with line numbers masked -> SAME (files-after bytes differ: True); golden fixture (78 keys): source differs 0, converted differs 0

== spike20  (<repo>/packages/scat-tools/research/toolchain/spike/vault)
pages in 20, out 20, copied as bytes (unreadable) 0, not converted 0; store 786 triples, 36697 bytes, blank nodes 0
files not carried by the store: md not pages 0, other 0
byte-exact on first round trip: 4 of 20 pages identical, 16 differ; scat.toml identical: True
canonical stability (second round trip): 0 of 20 pages change, store 3 identical to store 2: True -> PASS
store of converted pages equals store of source pages: True (0 triples differ; predicates [])
first-conversion diff in git: 16 files changed, +26 -26 lines, 3568 diff bytes (hunks only)
  class quoting: 16 pages, 16 blocks, -26 +26 lines
  pages with exactly [quoting]: 16
  sample, quoting:
    --- a/access-cost.md
    +++ b/access-cost.md
    @@ -4,2 +4,2 @@
    -title: "Access cost"
    -description: "Borrowing should stay affordable."
    +title: Access cost
    +description: Borrowing should stay affordable.
meaning (read_vault, source vs converted): SAME (20 vs 20 pages) 
behaviour [spike20]: 93 outputs; converted vs source differ: 0 as is, 0 with line numbers masked -> SAME (files-after bytes differ: True); no golden fixture covers this vault (second route: source vs converted)

== koi36  (<repo>/packages/scat-tools/research/range/koi/vault)
pages in 36, out 36, copied as bytes (unreadable) 0, not converted 0; store 1475 triples, 76864 bytes, blank nodes 0
files not carried by the store: md not pages 0, other 10
byte-exact on first round trip: 0 of 36 pages identical, 36 differ; scat.toml identical: True
canonical stability (second round trip): 0 of 36 pages change, store 3 identical to store 2: True -> PASS
store of converted pages equals store of source pages: True (0 triples differ; predicates [])
first-conversion diff in git: 36 files changed, +39 -39 lines, 10151 diff bytes (hunks only)
  class quoting: 36 pages, 36 blocks, -39 +39 lines
  pages with exactly [quoting]: 36
  sample, quoting:
    --- a/affordance/ask-metagov.md
    +++ b/affordance/ask-metagov.md
    @@ -4,1 +4,1 @@
    -title: "Ask Metagov"
    +title: Ask Metagov
meaning (read_vault, source vs converted): SAME (36 vs 36 pages) 
behaviour [koi]: 186 outputs; converted vs source differ: 0 as is, 0 with line numbers masked -> SAME (files-after bytes differ: True); golden fixture (187 keys): source differs 0, converted differs 0

== node-pages210  (<repo>/packages/scat-tools/research/node-pages/vault)
pages in 210, out 210, copied as bytes (unreadable) 0, not converted 0; store 10877 triples, 643952 bytes, blank nodes 0
files not carried by the store: md not pages 0, other 18
byte-exact on first round trip: 0 of 210 pages identical, 210 differ; scat.toml identical: True
canonical stability (second round trip): 0 of 210 pages change, store 3 identical to store 2: True -> PASS
store of converted pages equals store of source pages: False (752 triples differ; predicates ['line'])
first-conversion diff in git: 210 files changed, +333 -298 lines, 71231 diff bytes (hunks only)
  class quoting: 210 pages, 210 blocks, -270 +270 lines
  class list style (flow vs block): 28 pages, 28 blocks, -28 +63 lines
  pages with exactly [list style (flow vs block) + quoting]: 28
  pages with exactly [quoting]: 182
  sample, quoting:
    --- a/disallowed/affordance/ask-metagov.md
    +++ b/disallowed/affordance/ask-metagov.md
    @@ -4,1 +4,1 @@
    -title: "Ask Metagov"
    +title: Ask Metagov
  sample, list style (flow vs block):
    --- a/optional/narrative/consent-and-ethics-gate.md
    +++ b/optional/narrative/consent-and-ethics-gate.md
    @@ -8,1 +8,2 @@
    -attributed_to: ["[[lab-member-a]]"]
    +attributed_to:
    +  - "[[lab-member-a]]"
meaning (read_vault, source vs converted): SAME (210 vs 210 pages) 
behaviour [disallowed]: 331 outputs; converted vs source differ: 0 as is, 0 with line numbers masked -> SAME (files-after bytes differ: True); golden fixture (332 keys): source differs 0, converted differs 0
behaviour [required]: 340 outputs; converted vs source differ: 44 as is, 0 with line numbers masked -> SAME (files-after bytes differ: True); golden fixture (341 keys): source differs 0, converted differs 44; as is, first differing: ['evidence:ask-metagov', 'evidence:attention-limit-on-participation', 'evidence:auto-expiry-job', 'evidence:closing-the-loop']
behaviour [optional]: 340 outputs; converted vs source differ: 18 as is, 0 with line numbers masked -> SAME (files-after bytes differ: True); golden fixture (341 keys): source differs 0, converted differs 18; as is, first differing: ['evidence:attention-limit-on-participation', 'evidence:closing-the-loop', 'evidence:community-members', 'evidence:digest-email']

provenance fixture: applies to a vault round trip: False (it holds scat:source/authored/verification of 48 ontology terms, compared by its test with the table in docs/reference/ontology-sources.md; no vault page enters it); analogue: scat.ttl (352 triples) isomorphic after rdflib re-serialise: True
PASS BAR (canonical stability, meaning kept, behaviour same with line numbers masked, no warnings) on all vaults: True
behaviour same as is (line numbers not masked) on all vaults: False
wrote <repo>/spikes/wp2b/out/roundtrip.json
##### exit 0
```

## 2. `determinism.py` (R-4)

Five fresh processes per vault, PYTHONHASHSEED 0,1,2,3,4242, shuffled read order; the converter's store, and a control (`scat_tools.rdf.build`).

Command:

```
uv run --frozen --package scat-tools --with rdflib==7.6.0 python spikes/wp2b/determinism.py
```

Output (exit code is the last line):

```
WP2b-U2 determinism: rdflib 7.6.0, python 3.12.12
== examples  (<repo>/packages/scat-tools/contracts/examples), 5 fresh processes
converter store: 1 distinct byte sequence(s) over 5 runs (PYTHONHASHSEED 0,1,2,3,4242) -> IDENTICAL; 524 triples, 26431 bytes, triples with a blank node: 0
control scat_tools.rdf.build: 5 distinct byte sequence(s) over 5 runs (PYTHONHASHSEED 0,1,2,3,4242) -> DIFFERENT; 159 triples, 8244 bytes, triples with a blank node: 60
  diff of the first two distinct outputs (illustration; the labels differ every run):
    --- control-run0.ttl
    +++ control-run1.ttl
    @@ -121,37 +121,2 @@
     [] a rdf:Statement ;
    -    dcterms:source <urn:scat:examples:narrative/saturday-at-the-lending-desk> ;
    -    rdf:object <urn:scat:examples:concern/careful-record-keeping> ;
    -    rdf:predicate scat:Heldby ;
    -    rdf:subject <urn:scat:examples:stakeholder/volunteer-staff> ;
    -    rdfs:comment "Every loan written in the book." .
    -
    -[] a rdf:Statement ;
    -    dcterms:source <urn:scat:examples:narrative/saturday-at-the-lending-desk> ;
    -    rdf:object <urn:scat:examples:affordance/self-checkout> ;
    -    rdf:predicate scat:Addresses ;

== spike20  (<repo>/packages/scat-tools/research/toolchain/spike/vault), 5 fresh processes
converter store: 1 distinct byte sequence(s) over 5 runs (PYTHONHASHSEED 0,1,2,3,4242) -> IDENTICAL; 786 triples, 36697 bytes, triples with a blank node: 0
control scat_tools.rdf.build: 1 distinct byte sequence(s) over 5 runs (PYTHONHASHSEED 0,1,2,3,4242) -> IDENTICAL; 54 triples, 2240 bytes, triples with a blank node: 0

== koi36  (<repo>/packages/scat-tools/research/range/koi/vault), 5 fresh processes
converter store: 1 distinct byte sequence(s) over 5 runs (PYTHONHASHSEED 0,1,2,3,4242) -> IDENTICAL; 1475 triples, 76864 bytes, triples with a blank node: 0
control scat_tools.rdf.build: 5 distinct byte sequence(s) over 5 runs (PYTHONHASHSEED 0,1,2,3,4242) -> DIFFERENT; 445 triples, 26343 bytes, triples with a blank node: 163
  diff of the first two distinct outputs (illustration; the labels differ every run):
    --- control-run0.ttl
    +++ control-run1.ttl
    @@ -327,7 +327,115 @@
     [] a rdf:Statement ;
    +    dcterms:source <urn:scat:koi36:narrative/parts-and-deployment> ;
    +    rdf:object <urn:scat:koi36:affordance/koi-doctrine> ;
    +    rdf:predicate scat:Addresses ;
    +    rdf:subject <urn:scat:koi36:concern/requisite-variety> ;
    +    rdfs:comment "Reading: the worker's reading, standing in for the coder. The doctrine holds the value and separates paradigm from instances; the source does not say it answers the concern." .
    +
    +[] a rdf:Statement ;
    +    dcterms:source <urn:scat:koi36:narrative/self-infrastructuring> ;
    +    rdf:object <urn:scat:koi36:concern/vendor-lock-in> ;
    +    rdf:predicate scat:Heldby ;

== node-pages210  (<repo>/packages/scat-tools/research/node-pages/vault), 5 fresh processes
converter store: 1 distinct byte sequence(s) over 5 runs (PYTHONHASHSEED 0,1,2,3,4242) -> IDENTICAL; 10877 triples, 643952 bytes, triples with a blank node: 0
control scat_tools.rdf.build: 1 distinct byte sequence(s) over 5 runs (PYTHONHASHSEED 0,1,2,3,4242) -> IDENTICAL; 523 triples, 30675 bytes, triples with a blank node: 0

converter store byte-identical across processes on all vaults: True
note: the converter store holds no blank nodes (it does not write the rdf:Statement reification of tellings; the tables are not parsed), so its determinism says nothing about a store that would hold tellings; the control shows that construct is the one that varies, and it would need stable IRIs.
wrote <repo>/spikes/wp2b/out/determinism.json
##### exit 0
```

## 3. `losses.py` (R-5)

The loss inventory, by field and construct, with occurrences per vault (order: contracts examples, spike 20, koi 36, node-pages 210).

Command:

```
uv run --frozen --package scat-tools --with rdflib==7.6.0 python spikes/wp2b/losses.py
```

Output (exit code is the last line):

```
WP2b-U3 losses: structure-only store, canonical-form converter (convert.py), rdflib 7.6.0
  contracts-examples: 13 pages (packages/scat-tools/contracts/examples); frontmatter fields equal after conversion on 13 of 13 pages; 13 pages have frontmatter lines that change
  spike-20: 20 pages (packages/scat-tools/research/toolchain/spike/vault); frontmatter fields equal after conversion on 20 of 20 pages; 16 pages have frontmatter lines that change
  koi-36: 36 pages (packages/scat-tools/research/range/koi/vault); frontmatter fields equal after conversion on 36 of 36 pages; 36 pages have frontmatter lines that change
  node-pages-210: 210 pages (packages/scat-tools/research/node-pages/vault); frontmatter fields equal after conversion on 210 of 210 pages; 210 pages have frontmatter lines that change

LOSS INVENTORY (occurrences per vault: contracts-examples | spike-20 | koi-36 | node-pages-210)

 F1  lost       5 | 0 | 10 | 18        files        non-md files: Obsidian .base views and .gitkeep
       listed in the converter's report, not held; views are regenerable by hand only
       convention: a store of files must either carry them as blobs or exclude them by rule
       example: index/affordance.base
 F2  lost       0 | 0 | 0 | 3          files        nested scat.toml (caps, attribution)
       only the root's scat.toml is held; node-pages/vault is three vaults and its three configs are not held
       convention: one store per scat.toml root, or a config record per root
       example: disallowed/scat.toml
 F3  kept       1 | 0 | 0 | 0          files        md files that are not pages (README)
       listed by path only (pg:nonPage); content not held
       example: README.md
 F4  lost       0 | 0 | 0 | 0          pages        template pages (templates folder)
       lost: not read by SCAT, not held; listed in the converter's report only; none in the sample vaults
       convention: exclude by rule, as SCAT's reader does
       example: synthetic probe template-page
 F5  kept       0 | 0 | 0 | 0          pages        unreadable frontmatter
       held as a digest and copied as bytes (probe bad-yaml); none in the sample
       example: synthetic probe bad-yaml
 E1  normalised 0 | 0 | 0 | 0          files        byte order mark
       normalised: CRLF becomes LF and the BOM is dropped, body too (the digest is of the LF body, so it cannot see it)
       example: synthetic probe bom
 E2  normalised 0 | 0 | 0 | 0          pages        CRLF line endings (whole file)
       normalised: CRLF becomes LF and the BOM is dropped, body too (the digest is of the LF body, so it cannot see it); the body is also rewritten with LF
       example: synthetic probe crlf-file
 E3  kept       0 | 0 | 0 | 0          pages        no final newline
       the body is taken from the source with its end as it is
       example: none in the sample
 E4  normalised 0 | 0 | 0 | 0          pages        tabs, trailing whitespace, blank lines in frontmatter
       dropped by the canonical writer; fields unchanged
       example: synthetic probe trailing-space-blank-line
 K1  kept       6 | 13 | 6 | 7         distinct keys frontmatter keys (distinct) with typed values (str, list, map, date, bool, int, null)
       every key, in page order, with its YAML type; lists and maps indexed; fields equal after conversion on 13/13, 20/20, 36/36, 210/210 pages
       example: see keys table in losses.json (key_types)
 K3  lost       0 | 0 | 0 | 0          pages        keys YAML reads as non-strings (on, yes, no, y, n)
       lost: the key `on` is written back as `true` (PyYAML reads `on` as the boolean True); none in the sample (converter defect, reported not fixed)
       convention: quote such keys, or refuse them at read
       example: synthetic probe boolean-key
 K2  kept       2 | 2 | 0 | 40         pages off the most common order of their type key order within a page
       order is held per field (pg:order); a fixed canonical order would be a normalisation
 Q1  normalised 23 | 26 | 39 | 270     lines        double-quoted values the canonical writer writes plain
       title and description quoting is not preserved where YAML allows plain
       example: affordance/safety-briefing.md: title: "Safety briefing"
 Q2  normalised 0 | 0 | 0 | 0          lines        single-quoted values
       normalised: same fields and body, different bytes (quoting or layout)
       example: synthetic probe single-quoted
 Q3  normalised 0 | 0 | 0 | 28         lines        flow lists written inline (`[a, b]`) or lists indented other than two
       written as block lists indented by two
       example: optional/narrative/consent-and-ethics-gate.md: attributed_to: ["[[lab-member-a]]"]
 Q4  kept       0 | 41 | 0 | 0         lines        list items quoted in the source and quoted again
       link entries such as `"[[x]]"` need quotes in YAML, so the writer quotes them too
       example: access-cost.md:   - "[[reserve-online]]"
 Q5  normalised 0 | 0 | 0 | 0          lines        block scalars and anchors
       normalised: same fields and body, different bytes (quoting or layout) (multi-line text becomes one quoted string with escapes)
       example: synthetic probe block-scalar, anchor-alias
 C1  lost       0 | 0 | 0 | 0          lines        comments in the frontmatter
       YAML comments are not held and are dropped; lost: the comment line is dropped; none in the sample
       convention: keep prose notes in the body, or hold comments as a field
       example: synthetic probes comment-line, inline-comment
 C2  lost       0 | 0 | 0 | 0          pages        duplicate keys
       lost: the first of two `title` values is gone (YAML keeps the last) (YAML keeps the last; the first is gone); none in the sample
       example: synthetic probe duplicate-key
 S1  convention 13 | 20 | 36 | 210     pages        status field as X_P: one fact per page, seq 1
       the field is held as a reference to a px:StatusFact; the lifecycle order (stub < draft < done) lives in the TBox, not the store
       convention: an append-only StatusChange record with seq, from, to, by, at; by and at come from outside the page
       example: status_hand_edit in losses.json
 S2  lost       0 | 0 | 0 | 0          events       status history
       a hand edit overwrites the one fact: the same record is overwritten: seq stays 1, no previous value, no actor, no time
       convention: history stays in git until a write path mints StatusChange records
       example: narrative/funders-meeting.md: status: draft -> status: done (hand edit of the page)
 S3  kept       0 | 0 | 0 | 0          pages        status that is not a string, or outside the lifecycle
       held as an ordinary field (not an X_P fact); a non-string status gets no X_P fact
       convention: decide whether an invalid status is still a process fact
 S4  kept       0 | 0 | 0 | 0          pages        pages with no status
       no fact; a store cannot tell 'not set' from 'not yet read' without the page
 B1  lost       2573 | 316 | 21276 | 113337 bytes        page bodies (prose)
       not held by decision OD2 (structure only): only a SHA-256 is; the pages stay needed to rebuild a page
       convention: pages remain the home of prose; or hold prose in the store (a D-6 hybrid option)
       example: all pages
 B2  kept       35 | 6 | 93 | 939      links        body links read by SCAT
       target, line and column held; the line and column change on any edit above the link
       convention: drop line and column from the store (they derive from the body)
 B3  lost       4 | 0 | 37 | 333       links        links with alias text `[[a|b]]`
       only the target is held; the alias lives in the body
 B4  normalised 0 | 0 | 0 | 0          pages        body CRLF
       normalised: CRLF becomes LF and the BOM is dropped, body too (the digest is of the LF body, so it cannot see it)
 T1  lost       3 | 0 | 9 | 72         tables       Edges told tables
       the converter holds no table content; the edges exist only in the body; SCAT's export holds tellings but not row order (see TR)
       convention: a telling record per row, with row number (see TR)
       example: see tables in losses.json
 T2  lost       10 | 0 | 28 | 291      rows         table rows
       as T1
 T3  normalised 1 | 0 | 0 | 39         tables       table spacing that is not the canonical writer's (aligned columns; `|  |` for an empty note)
       a canonical writer pads one way (single space, `| |` for an empty cell); the author's spacing is not held
       example: disallowed/narrative/a-second-look-at-consent-wording.md: | [[ethnographers]] | holds | [[legitimate-consent-at-forum-scale]] |  |
 T4  convention 1 | 0 | 0 | 0          rows         link alias text in table cells
       a semantic row (node, type, node, note) regenerates without the alias; keep each cell's text as written, or accept normalisation
       convention: store raw cell text, or drop aliases on write
 T5  convention 4 | 0 | 0 | 0          rows         edge type not written as the verb
       the slug and the verb both read; the writer picks the verb
       convention: write the verb; accept the change
 T6  kept       2 | 0 | 0 | 0          rows         escaped pipes in cells
       a note with `|` regenerates with `\|` as SCAT's own writer does
 T7  lost       0 | 0 | 0 | 0          rows         rows that tell no edge (shape, repeats, bad ends)
       no from/type/to to hold; SCAT reports them, the store has no place for them
       convention: keep the table in the page; the store holds only the rows that tell an edge
ST1  lost       0 | 0 | 0 | 0          narratives   Statements sections (paths with verbs and notes)
       lost from the store: only the body links are held, not the path, its verbs or its note; none in the sample vaults
       convention: a Statement record with ordered nodes and types, and the note
       example: synthetic probe statements-section: []

SOURCE FRONTMATTER LINES WITH NO IDENTICAL OUTPUT LINE, BY CAUSE (lines / pages)
  value-double-quoted       23/13  26/16  39/36  270/210
  value-flow                0/0  0/0  0/0  28/28

TABLES: regeneration of well-formed Edges told tables from the store
  contracts-examples: 3 tables, 10 rows, padding {'aligned-columns': 1, 'canonical-spacing': 2}; semantic store: rows 1 byte-identical, 5 padding only; 1 tables byte-identical, 2 cell-for-cell, rows differing {'edge-type-spelling (written as the slug or a variant, not the verb)': 4}; raw-cell store: 2 byte-identical, 3 cell-for-cell of 3
  spike-20: 0 tables, 0 rows, padding {}; semantic store: rows 0 byte-identical, 0 padding only; 0 tables byte-identical, 0 cell-for-cell, rows differing {}; raw-cell store: 0 byte-identical, 0 cell-for-cell of 0
  koi-36: 9 tables, 28 rows, padding {'canonical-spacing': 9}; semantic store: rows 28 byte-identical, 0 padding only; 9 tables byte-identical, 9 cell-for-cell, rows differing {}; raw-cell store: 9 byte-identical, 9 cell-for-cell of 9
  node-pages-210: 72 tables, 291 rows, padding {'canonical-spacing': 33, 'other-spacing': 39}; semantic store: rows 210 byte-identical, 81 padding only; 33 tables byte-identical, 72 cell-for-cell, rows differing {}; raw-cell store: 33 byte-identical, 72 cell-for-cell of 72

WHAT SCAT'S RDF EXPORT HOLDS OF THE TABLES, AND WHAT A STORE OF THEM NEEDS
  packages/scat-tools/contracts/examples: rows 10, edges 9, tellings 10, rows telling no edge 0; export 159 triples with 10 blank-node reifications and no row number; minimal telling store 70 triples / 3954 bytes, 2/3 tables regenerate cell-for-cell in row order, 1 byte-identical
  packages/scat-tools/research/toolchain/spike/vault: rows 0, edges 0, tellings 0, rows telling no edge 0; export 54 triples with 0 blank-node reifications and no row number; minimal telling store 0 triples / 1 bytes, 0/0 tables regenerate cell-for-cell in row order, 0 byte-identical
  packages/scat-tools/research/range/koi/vault: rows 28, edges 27, tellings 28, rows telling no edge 0; export 445 triples with 28 blank-node reifications and no row number; minimal telling store 191 triples / 11450 bytes, 8/8 tables regenerate cell-for-cell in row order, 8 byte-identical
  packages/scat-tools/research/node-pages/vault/disallowed: rows 97, edges 51, tellings 97, rows telling no edge 0; export 1124 triples with 97 blank-node reifications and no row number; minimal telling store 647 triples / 38578 bytes, 23/23 tables regenerate cell-for-cell in row order, 10 byte-identical
  packages/scat-tools/research/node-pages/vault/optional: rows 97, edges 51, tellings 97, rows telling no edge 0; export 1124 triples with 97 blank-node reifications and no row number; minimal telling store 647 triples / 37802 bytes, 23/23 tables regenerate cell-for-cell in row order, 10 byte-identical
  packages/scat-tools/research/node-pages/vault/required: rows 97, edges 51, tellings 97, rows telling no edge 0; export 1124 triples with 97 blank-node reifications and no row number; minimal telling store 647 triples / 37802 bytes, 23/23 tables regenerate cell-for-cell in row order, 10 byte-identical

SYNTHETIC PROBES (no occurrence in the sample vaults; scratch pages through convert.py)
  comment-line               lost: the comment line is dropped
  inline-comment             lost: the trailing comment is dropped
  single-quoted              normalised: same fields and body, different bytes (quoting or layout)
  double-quoted-safe         normalised: same fields and body, different bytes (quoting or layout)
  flow-list                  normalised: same fields and body, different bytes (quoting or layout)
  block-scalar               normalised: same fields and body, different bytes (quoting or layout)
  folded-scalar              normalised: same fields and body, different bytes (quoting or layout)
  duplicate-key              lost: the first of two `title` values is gone (YAML keeps the last)
  quoted-key                 normalised: same fields and body, different bytes (quoting or layout)
  anchor-alias               normalised: same fields and body, different bytes (quoting or layout)
  trailing-space-blank-line  normalised: same fields and body, different bytes (quoting or layout)
  non-ascii                  normalised: same fields and body, different bytes (quoting or layout)
  date-vs-string             kept as is (bytes identical)
  boolean-key                lost: the key `on` is written back as `true` (PyYAML reads `on` as the boolean True)
  yaml-words                 kept as is (bytes identical)
  null-value                 normalised: same fields and body, different bytes (quoting or layout)
  list-indent-4              normalised: same fields and body, different bytes (quoting or layout)
  key-order                  kept as is (bytes identical)
  crlf-file                  normalised: CRLF becomes LF and the BOM is dropped, body too (the digest is of the LF body, so it cannot see it)
  bom                        normalised: CRLF becomes LF and the BOM is dropped, body too (the digest is of the LF body, so it cannot see it)
  no-final-newline           kept as is (bytes identical)
  status-null                normalised: same fields and body, different bytes (quoting or layout)
  bad-yaml                   kept (unreadable page copied as bytes)
  no-closing-fence           kept (unreadable page copied as bytes)
  template-page              lost: not read by SCAT, not held; listed in the converter's report only
  statements-section         lost from the store: only the body links are held, not the path, its verbs or its note

STATUS HAND EDIT (contracts examples, scratch copy)
  narrative/funders-meeting.md: status: draft -> status: done (hand edit of the page)
  status fact before {'status': ['draft'], 'seq': ['1']}, after {'status': ['done'], 'seq': ['1']}
  triples removed ['<urn:scat:v:rec/status/narrative/funders-meeting> <https://w3id.org/byoo/spike/process#status> "draft"']
  triples added   ['<urn:scat:v:rec/status/narrative/funders-meeting> <https://w3id.org/byoo/spike/process#status> "done"']
  the same record is overwritten: seq stays 1, no previous value, no actor, no time
  as an appended record: ['<http://www.w3.org/1999/02/22-rdf-syntax-ns#type> <https://w3id.org/byoo/spike/process#StatusChange>', '<https://w3id.org/byoo/spike/process#by> "(not on the page)"', '<https://w3id.org/byoo/spike/process#from> "draft"', '<https://w3id.org/byoo/spike/process#seq> "2"^^<http://www.w3.org/2001/XMLSchema#integer>', '<https://w3id.org/byoo/spike/process#subject> <urn:scat:v:page/narrative/funders-meeting>', '<https://w3id.org/byoo/spike/process#to> "done"']
  needs: a write path that compares the page's status with the store's latest fact, mints StatusChange(seq+1, from, to) and takes `by` and `at` from outside the page (commit author and time)

BODY EDIT CHURN (koi, scratch copy)
  narrative/self-infrastructuring.md (20 links): two lines inserted before the first body line; no link added, removed or changed: 21 triples removed, 21 added, 0 of the added are not link positions or the body digest

wrote spikes/wp2b/out/losses.json
##### exit 0
```

## 4. `nary.py` (R-6)

The n-ary case: a sign-off with several participants, a waiver of ANT's kind, a SCAT status change; conventions A (frontmatter) and B (body tables).

Command:

```
uv run --frozen --package scat-tools --with rdflib==7.6.0 python spikes/wp2b/nary.py
```

Output (exit code is the last line):

```
WP2b-U3 nary: records through convert.py ProcessRecord, rdflib 7.6.0; vault packages/scat-tools/research/node-pages/vault/required

1. THE RECORDS AS TURTLE (store -> store)
   11 records (Participation, SignOff, StatusChange, Waiver), 59 triples added to the store
   store -> store equal: True; second write byte-identical: True; differences: []
   | @prefix px: <https://w3id.org/byoo/spike/process#> .
   | @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
   | 
   | <urn:scat:required:rec/Participation/s1-two-signers.1> a px:Participation ;
   |     px:of <urn:scat:required:rec/SignOff/s1-two-signers> ;
   |     px:role "author" ;
   |     px:seq 1 ;
   |     px:who <urn:scat:required:page/contributor/lab-member-a> .
   | 
   | <urn:scat:required:rec/Participation/s1-two-signers.2> a px:Participation ;
   |     px:of <urn:scat:required:rec/SignOff/s1-two-signers> ;
   |     px:role "reviewer" ;
   |     px:seq 2 ;
   |     px:who <urn:scat:required:page/contributor/lab-member-b> .
   | 
   | <urn:scat:required:rec/StatusChange/c2-draft-to-done> a px:StatusChange ;
   |     px:at "2026-12-20T10:41:00"^^xsd:dateTime ;
   |     px:by <urn:scat:required:page/contributor/lab-member-a> ;
   |     px:from "draft" ;
   |     px:seq 2 ;
   |     px:subject <urn:scat:required:page/narrative/consent-and-ethics-gate> ;
   |     px:to "done" .
   | 
   | <urn:scat:required:rec/Waiver/w1-practice-not-yet-identified> a px:Waiver ;
   |     px:date "2026-12-20"^^xsd:date ;
   |     px:waivedBy <urn:scat:required:page/contributor/lab-member-a> ;
   |     px:waiverExpires "2027-03-31"^^xsd:date ;
   |     px:waiverJustification "Provisional characterization pending practice identification." ;
   |     px:waivesForTarget <urn:scat:required:page/narrative/consent-and-ethics-gate> ;
   |     px:waivesShape <https://w3id.org/ant#CharacterizationPracticeShape> .
   | 
   | <urn:scat:required:rec/SignOff/s1-two-signers> a px:SignOff ;
   |     px:at "2026-12-20"^^xsd:date ;
   |     px:over <urn:scat:required:page/narrative/consent-and-ethics-gate> .
   | 

2. SEVERAL PARTICIPANTS: FLAT RECORD AGAINST ONE RECORD PER PARTICIPATION
   reading_1: a signs as author, b signs as reviewer
   reading_2: a signs as reviewer, b signs as author
   flat_record_two_lists_same_bytes_for_both_readings: True
   participation_records_same_bytes_for_both_readings: False
   one_element_list_comes_back_as: a bare value (Ref), not a list
   a flat record with signer and role lists cannot say who signed in which role; one record per participation can. A one-element list comes back as a bare value: the store holds a set of values, so a field's list-ness is not kept.

3A. CONVENTION A: records in the frontmatter
   | records:
   |   - kind: SignOff
   |     name: s1-two-signers
   |     over: "[[consent-and-ethics-gate]]"
   |     at: 2026-12-20
   |     participants:
   |       - who: "[[lab-member-a]]"
   |         role: author
   |       - who: "[[lab-member-b]]"
   |         role: reviewer
   |   - kind: SignOff
   |     name: s2-one-person-two-roles
   |     over: "[[consent-and-ethics-gate]]"
   |     at: 2026-12-22
   |     participants:
   |       - who: "[[lab-member-a]]"
   |         role: author
   |       - who: "[[lab-member-a]]"
   |         role: approver
   |       - who: "[[lab-member-b]]"
   |         role: reviewer
   |   - kind: StatusChange
   |     name: c1-stub-to-draft
   |     subject: "[[consent-and-ethics-gate]]"
   |     from: stub
   |     to: draft
   |     by: "[[lab-member-a]]"
   |     at: 2026-12-18T09:00:00
   |     seq: 1
   |     reason: ""
   |   - kind: StatusChange
   |     name: c2-draft-to-done
   |     subject: "[[consent-and-ethics-gate]]"
   |     from: draft
   |     to: done
   |     by: "[[lab-member-a]]"
   page -> records equal: True []
   page -> store -> records equal: True []; page text stable after one write: True; records listed in the canonical order (kind, name) as written: False
   SCAT reads the page: True; model error: None; body links 18 -> 18
   convert.py also holds the `records` key as page-field triples: 244 (a convention reader must lift them out)
   hand edits:
     quoted-date        a date written "2026-12-20" with quotes: same records as the unedited page
     prose-date         a date written 20 Dec 2026: rejected: records[4] w1-practice-not-yet-identified.date: '20 Dec 2026' is not a date (write yyyy-mm-dd)
     typo-key           a field name misspelt (waivedby): rejected: records[4] w1-practice-not-yet-identified: unknown field(s) ['waivedby']
     unlinked-person    a signer written without [[ ]]: rejected: records[0] s1-two-signers.participants[1].who: expected a [[link]], found 'lab-member-b'
     drop-all-signers   both participants of the first sign-off deleted: accepted, records change: record s1-two-signers: differs in participants

3B. CONVENTION B: tables in the body, one row per participation
   | ## Waivers
   | 
   | | waiver | shape | target | waived by | date | justification | expires |
   | |---|---|---|---|---|---|---|
   | | w1-practice-not-yet-identified | https://w3id.org/ant#CharacterizationPracticeShape | [[consent-and-ethics-gate]] | [[lab-member-a]] | 2026-12-20 | Provisional characterization pending practice identification. | 2027-03-31 |
   | | w2-awkward-text | https://w3id.org/ant#CharacterizationPracticeShape | [[consent-and-ethics-gate]] | [[lab-member-b]] | 2026-12-21 | Line one.<br>Line two \| with a bar, café. |  |
   | 
   | ## Sign-offs
   | 
   | | sign-off | over | at | signer | role |
   | |---|---|---|---|---|
   | | s1-two-signers | [[consent-and-ethics-gate]] | 2026-12-20 | [[lab-member-a]] | author |
   | | s1-two-signers | [[consent-and-ethics-gate]] | 2026-12-20 | [[lab-member-b]] | reviewer |
   | | s2-one-person-two-roles | [[consent-and-ethics-gate]] | 2026-12-22 | [[lab-member-a]] | author |
   | | s2-one-person-two-roles | [[consent-and-ethics-gate]] | 2026-12-22 | [[lab-member-a]] | approver |
   | | s2-one-person-two-roles | [[consent-and-ethics-gate]] | 2026-12-22 | [[lab-member-b]] | reviewer |
   | 
   | ## Status changes
   | 
   | | change | page | from | to | by | at | seq | reason |
   | |---|---|---|---|---|---|---|---|
   | | c1-stub-to-draft | [[consent-and-ethics-gate]] | stub | draft | [[lab-member-a]] | 2026-12-18T09:00:00 | 1 |  |
   | | c2-draft-to-done | [[consent-and-ethics-gate]] | draft | done | [[lab-member-a]] | 2026-12-20T10:41:00 | 2 |  |
   page -> records equal: False ['record c1-stub-to-draft: differs in reason']
   page -> store -> records equal: False ['record c1-stub-to-draft: differs in reason']; page text stable after one write: True; records listed in the canonical order (kind, name) as written: False
   SCAT reads the page: True; model error: None; body links 18 -> 36
   hand edits:
     padded-table       columns padded by an editor: same records as the unedited page
     alias-in-link      a signer written [[lab-member-b|Bea]]: same records as the unedited page
     prose-date         a date written 20 Dec 2026: rejected: s1-two-signers.at: '20 Dec 2026' is not a date (write yyyy-mm-dd)
     rows-disagree      the two rows of one sign-off disagree on the date: rejected: sign-off s1-two-signers: its rows disagree on at
     drop-all-signers   both rows of the first sign-off deleted: accepted, records change: record ('SignOff', 's1-two-signers') missing after

4. BOUNDARY CASES (a record the convention must carry unchanged)
   justification holds the characters <br>
       A: equal
       B: differs: record w9: differs in waiverJustification
   sign-off with no participant yet
       A: equal
       B: differs: record ('SignOff', 's9') missing after
   reason is an empty string, not absent
       A: equal
       B: differs: record c9: differs in reason
   justification is the word yes (YAML reads it as a boolean when plain)
       A: equal
       B: equal

5. STATUS ON THE PAGE
   page_status: done
   latest_record_to: done
   page_agrees_with_records: True
   after_hand_edit_to: draft
   hand_edit_without_a_record_is_detected: True
   record_a_write_path_would_mint: {'kind': 'StatusChange', 'name': 'c3-done-to-draft', 'subject': '[[consent-and-ethics-gate]]', 'from': 'done', 'to': 'draft', 'by': 'urn:git:commit-author:placeholder', 'at': '2026-12-20 11:00:00', 'seq': '3'}
   needs_from_outside_the_page: ['by (the commit author or CLI actor)', 'at (the commit time)']
   check: page status == `to` of the highest-seq StatusChange for the page; a mismatch is an unrecorded change

6. VERDICT FROM THE RUNS ABOVE
   A loses nothing on the test set and all boundary cases: True
   B loses nothing on the test set and all boundary cases: False

wrote spikes/wp2b/out/nary.json
##### exit 0
```

## 5. `reuse.py` (R-8)

Reuse probe: what rdflib, scat_tools and ant-rdf did on the sample set, 5 fresh processes each.

Command:

```
uv run --with rdflib==7.6.0 --with pydantic --with pyyaml python spikes/wp2b/reuse.py
```

Output (exit code is the last line):

```
== environment
versions: {'python': '3.12.12', 'rdflib': '7.6.0', 'pydantic': '2.14.4', 'PyYAML': '6.0.5'}
ant-rdf: <ant-rdf> @ d71b34e
byoo HEAD (carries packages/scat-tools): 6b334922
vault examples(contracts): packages/scat-tools/contracts/examples (14 .md files)
vault spike(20): packages/scat-tools/research/toolchain/spike/vault (20 .md files)
vault koi(36): packages/scat-tools/research/range/koi/vault (36 .md files)
vault node-pages(210): packages/scat-tools/research/node-pages/vault (210 .md files)
== rdflib
PROBE rdflib turtle, IRI graph, shuffled insertion raw: DETERMINISTIC  hashes(seeds 0,1,2,3,4242)=653d1cd851543a5f 653d1cd851543a5f 653d1cd851543a5f 653d1cd851543a5f 653d1cd851543a5f
PROBE rdflib turtle, IRI graph, shuffled insertion canon: DETERMINISTIC  hashes(seeds 0,1,2,3,4242)=8eac663af1f5dcd7 8eac663af1f5dcd7 8eac663af1f5dcd7 8eac663af1f5dcd7 8eac663af1f5dcd7
      info: {'triples': 180}
PROBE rdflib turtle, bnodes + rdf:List raw: NONDETERMINISTIC (5 distinct)  hashes(seeds 0,1,2,3,4242)=3c60f1305b4f2575 7ff1ed0a37761994 33ed4cb09d138e76 15b89dc61d9ca511 a1b929f5ec7951a1
PROBE rdflib turtle, bnodes + rdf:List canon: DETERMINISTIC  hashes(seeds 0,1,2,3,4242)=c85bd23651eb6322 c85bd23651eb6322 c85bd23651eb6322 c85bd23651eb6322 c85bd23651eb6322
      info: {'triples': 120}
PROBE rdflib parse(scat ttl) -> serialize raw: DETERMINISTIC  hashes(seeds 0,1,2,3,4242)=95368fd8e3388839 95368fd8e3388839 95368fd8e3388839 95368fd8e3388839 95368fd8e3388839
      info: {'same_as_input': 1, 'triples': 54}
== scat_tools.rdf.export_rdf (raw = bytes written; canon = rdflib.compare canonical N-Triples, sorted)
PROBE scat export_rdf [examples(contracts)] raw: NONDETERMINISTIC (5 distinct)  hashes(seeds 0,1,2,3,4242)=7223f43ae7150b0b 2ff212ce694b0338 c5236b6a9f5788d2 67033286c475d85f 0800bd90599f1c40
PROBE scat export_rdf [examples(contracts)] canon: DETERMINISTIC  hashes(seeds 0,1,2,3,4242)=880b687e7f0bdac1 880b687e7f0bdac1 880b687e7f0bdac1 880b687e7f0bdac1 880b687e7f0bdac1
      info: {'triples': 159, 'bytes': 8244}
PROBE scat export_rdf [spike(20)] raw: DETERMINISTIC  hashes(seeds 0,1,2,3,4242)=95368fd8e3388839 95368fd8e3388839 95368fd8e3388839 95368fd8e3388839 95368fd8e3388839
PROBE scat export_rdf [spike(20)] canon: DETERMINISTIC  hashes(seeds 0,1,2,3,4242)=1dde63ad9ff5ec06 1dde63ad9ff5ec06 1dde63ad9ff5ec06 1dde63ad9ff5ec06 1dde63ad9ff5ec06
      info: {'triples': 54, 'bytes': 2220}
PROBE scat export_rdf [koi(36)] raw: NONDETERMINISTIC (5 distinct)  hashes(seeds 0,1,2,3,4242)=ac228bcc7023903f 77af07de2de60491 6c3191d034b5db5d d623712a166a929b bb66a47edf4e1266
PROBE scat export_rdf [koi(36)] canon: DETERMINISTIC  hashes(seeds 0,1,2,3,4242)=18613da0b63e3dba 18613da0b63e3dba 18613da0b63e3dba 18613da0b63e3dba 18613da0b63e3dba
      info: {'triples': 445, 'bytes': 26343}
PROBE scat export_rdf [node-pages(210)] raw: DETERMINISTIC  hashes(seeds 0,1,2,3,4242)=d5b6d3ca3ae552d1 d5b6d3ca3ae552d1 d5b6d3ca3ae552d1 d5b6d3ca3ae552d1 d5b6d3ca3ae552d1
PROBE scat export_rdf [node-pages(210)] canon: DETERMINISTIC  hashes(seeds 0,1,2,3,4242)=363d0e2085f3e2c1 363d0e2085f3e2c1 363d0e2085f3e2c1 363d0e2085f3e2c1 363d0e2085f3e2c1
      info: {'triples': 523, 'bytes': 29187}
== scat_tools.export.export_edges (CSV + Markdown edge tables, not RDF)
PROBE scat export_edges [examples(contracts)] raw: DETERMINISTIC  hashes(seeds 0,1,2,3,4242)=b85f2f0a907e4989 b85f2f0a907e4989 b85f2f0a907e4989 b85f2f0a907e4989 b85f2f0a907e4989
      info: {'files': 16, 'refused': 0}
PROBE scat export_edges [spike(20)] raw: DETERMINISTIC  hashes(seeds 0,1,2,3,4242)=ab6b3917c0edd97c ab6b3917c0edd97c ab6b3917c0edd97c ab6b3917c0edd97c ab6b3917c0edd97c
      info: {'files': 16, 'refused': 0}
PROBE scat export_edges [koi(36)] raw: DETERMINISTIC  hashes(seeds 0,1,2,3,4242)=e9e263146f01e28f e9e263146f01e28f e9e263146f01e28f e9e263146f01e28f e9e263146f01e28f
      info: {'files': 16, 'refused': 0}
PROBE scat export_edges [node-pages(210)] raw: DETERMINISTIC  hashes(seeds 0,1,2,3,4242)=ab6b3917c0edd97c ab6b3917c0edd97c ab6b3917c0edd97c ab6b3917c0edd97c ab6b3917c0edd97c
      info: {'files': 16, 'refused': 0}
== scat_tools.vault.read_vault (page reader: fields, body, links)
PROBE scat read_vault [examples(contracts)] raw: DETERMINISTIC  hashes(seeds 0,1,2,3,4242)=1f2f8d3f9c279aea 1f2f8d3f9c279aea 1f2f8d3f9c279aea 1f2f8d3f9c279aea 1f2f8d3f9c279aea
      info: {'pages': 13, 'fields': 54}
PROBE scat read_vault [spike(20)] raw: DETERMINISTIC  hashes(seeds 0,1,2,3,4242)=a05ff5d79545866f a05ff5d79545866f a05ff5d79545866f a05ff5d79545866f a05ff5d79545866f
      info: {'pages': 20, 'fields': 108}
PROBE scat read_vault [koi(36)] raw: DETERMINISTIC  hashes(seeds 0,1,2,3,4242)=65361c2d39b8a79e 65361c2d39b8a79e 65361c2d39b8a79e 65361c2d39b8a79e 65361c2d39b8a79e
      info: {'pages': 36, 'fields': 162}
PROBE scat read_vault [node-pages(210)] raw: DETERMINISTIC  hashes(seeds 0,1,2,3,4242)=8639175a1868bd26 8639175a1868bd26 8639175a1868bd26 8639175a1868bd26 8639175a1868bd26
      info: {'pages': 210, 'fields': 994}
== ant-rdf serialize.write_turtle
PROBE ant write_turtle (model objects, shuffled) raw: DETERMINISTIC  hashes(seeds 0,1,2,3,4242)=77cbd6fae882d784 77cbd6fae882d784 77cbd6fae882d784 77cbd6fae882d784 77cbd6fae882d784
      info: {'triples': 63, 'bytes': 2382}
PROBE ant write_turtle (parse committed ttl -> write) raw: DETERMINISTIC  hashes(seeds 0,1,2,3,4242)=0c20b0bd5a4e1c49 0c20b0bd5a4e1c49 0c20b0bd5a4e1c49 0c20b0bd5a4e1c49 0c20b0bd5a4e1c49
      info: {'same_as_committed': 1, 'triples': 30}
== libraries (import check only, via uv run --with; nothing added to the project)
LIB python-frontmatter: importable, ok  sample -> {'a': 1}
LIB markdown-it-py: importable, ok  sample -> 1
LIB mistune: importable, ok  sample -> 'table'
LIB ruamel.yaml: importable, ok  sample -> {'a': 1, 'b': 2}
##### exit 0

run_all: all scripts exited 0
```

# WP2b: Review report (converter spike for mission D-6)

| | |
|---|---|
| **Scope of work** | `work-packages/WP2b-scope-of-work.md` |
| **Scope approval verified** | `work-packages/WP2b-decisions.md`, row "Scope approval (ACE, under the mandate)", Sun 20 Dec 2026 10:41, commit `1a4eecc1` ("WP2b, WP5a, WP5b scopes approved by the ACE under the mandate"). The scope names a verbal approval "quoted verbatim"; the row is the ACE's own summary of its call, not a quotation (see Observations). The ACE holds the gate under the mandate in `driver-log.md` |
| **Work reviewed** | `dev` at `df808e7a` (review branch `WP2b-review`, cut from it). Units U1 to U5 as merged: `spikes/wp2b/*`, `docs/d6-converter-readout.md` |
| **Reviewer** | Fresh-context reviewer. Ran every check below on 20 Dec 2026, rdflib 7.6.0, Python 3.12.12, ant-rdf `d71b34e`. Review only: nothing was repaired and `WP2b-decisions.md` was not edited |
| **Supervisor (accepts)** | mzargham, through the ACE (mandate); the ACE records acceptance in `work-packages/WP2b-decisions.md` |
| **Acceptance record** | Verbal, quoted with the time in `WP2b-decisions.md`, on the ACE's own verification (this review). D-6 itself is the chief engineer's and is not this package's acceptance |

## Run evidence (shared by the items below)

```
$ bash spikes/wp2b/run_all.sh        # real 2:02
WP2b run_all: df808e7a, 2026-12-20, sample set of scope R-1 ...
##### exit 0   (roundtrip.py)   ##### exit 0 (determinism.py)   ##### exit 0 (losses.py)
##### exit 0   (nary.py)        ##### exit 0 (reuse.py)
run_all: all scripts exited 0
$ ./scripts/check.sh; echo $?                 -> "check passed", 0
$ uv run ruff check spikes/wp2b                -> All checks passed!  (exit 0)
$ uv run ruff format --check spikes/wp2b       -> 8 files already formatted  (exit 0)
$ git diff --name-only dev...HEAD              -> (empty, before this report was added)
$ git status --short                           -> clean after all runs (outputs are in git-ignored spikes/wp2b/out/ and .venv/)
```

## Deliverables

| ID | Verdict | Evidence |
|---|---|---|
| D-1 Spike scripts, with `README.md` and `run_all.sh` | PARTLY | Scripts exist and run: `convert.py roundtrip.py determinism.py losses.py nary.py reuse.py run_all.sh` (plus `smoke.sh`, `smoke_records.json`, `reuse-findings.md`). `run_all.sh` ran all five measure scripts, exit 0. **`spikes/wp2b/README.md` does not exist** (`ls spikes/wp2b/README.md`: No such file). The scope lists a README in D-1 as a *(default)* and in the blast radius. Command lines are in `run_all.sh` and in each script's docstring |
| D-2 Measurements record `spikes/wp2b/results.md` | MET | 686 lines; header has date, rdflib 7.6.0, byoo commit `6b334922`, ant-rdf `d71b34e`, Python 3.12.12, pydantic/PyYAML versions, command, exit codes. Printed output of all five scripts under it; a table of computed sums (not printed by any script) is separate and labelled |
| D-3 Readout `docs/d6-converter-readout.md` | MET | 291 lines: the five measures with numbers (sections 3.1 to 3.6), loss inventory (3.5), effort (4), reuse (5), options (6), prose (7), study cells (8), not measured (9), proposed glossary additions. See R-7, R-9, R-10, R-13 for caveats |
| D-4 Package records | PARTLY | `WP2b-decisions.md` exists (ACE). `WP2b-review.md` is this file. The decisions file has no acceptance row yet (expected: acceptance follows this review) |

## Requirements

| ID | Verdict | Evidence |
|---|---|---|
| R-1 Sample set | MET | Run prints `pages in 13` (examples), `20` (spike), `36` (koi), `210` (node-pages; three sub-vaults of 70 with their own `scat.toml`). All four vaults of the default set; none left out (`results.md` says so). Golden fixture `wp42_outputs.json` covers examples, koi and node-pages (`golden fixture (78 keys)`, `(187 keys)`, `(332/341/341 keys)`); spike20: `no golden fixture covers this vault (second route: source vs converted)` |
| R-2 Round trip on bytes | MET | Run output: `byte-exact on first round trip: 0 of 13 / 4 of 20 / 0 of 36 / 0 of 210 pages identical`; `canonical stability (second round trip): 0 of N pages change ... -> PASS` on all four; `copied as bytes (unreadable) 0, not converted 0`. Classes printed: `class quoting`, `class list style (flow vs block): 28 pages` (node-pages only); no other class. Hand diff of two pages: `diff` of source and `out/roundtrip/spike20/pages1/access-cost.md` gives only `title: "Access cost"` to `title: Access cost` and the `description` line; node-pages `optional/narrative/consent-and-ethics-gate.md` gives the title quote change and `attributed_to: ["[[lab-member-a]]"]` to a block list. `pages1` equals `pages2` byte for byte for that page (`cmp`). Byte-exact not achieved (4 of 279), reported as the ACE's OD1 call allows |
| R-3 Behaviour | MET (one named deviation) | `behaviour [examples]: 77 outputs ... differ: 0 as is, 0 with line numbers masked -> SAME`; spike20 93 outputs 0/0; koi 186, 0/0; node-pages `disallowed` 331, 0/0; `required` 340, **44 as is**, 0 masked; `optional` 340, **18 as is**, 0 masked. `golden fixture ... converted differs 44` and `18` as is. Meaning: `SAME` (13, 20, 36, 210 pages). Same as the ACE's OD1 pass bar (masked comparison). The scope names the invocation `roundtrip.py --behaviour <vault>`; **that flag does not exist** (`error: unrecognized arguments: --behaviour`, exit 2); behaviour is printed on every default run. `ttl_provenance_at_wp42.json`: script prints that it does not apply to a vault round trip and runs the analogue (`scat.ttl`), as the scope's fallback allows |
| R-4 Determinism across processes | MET | `converter store: 1 distinct byte sequence(s) over 5 runs (PYTHONHASHSEED 0,1,2,3,4242) -> IDENTICAL` on all four vaults (524, 786, 1475, 10877 triples), each in 5 fresh processes with shuffled read order. Control (`scat_tools.rdf.build`): 5 distinct on examples (60 blank-node triples) and koi (163); 1 on spike20 and node-pages; diff of the first two printed. Note printed by the script: the converter store holds no blank nodes, so it says nothing about a store with tellings |
| R-5 Loss inventory | MET | `losses.py` prints entries F1 to F5, E1 to E4, K1 to K3, Q1 to Q5, C1, C2, S1 to S4, B1 to B4, T1 to T7, ST1, each marked kept / normalised / lost / convention with its convention and per-vault counts, plus 25 synthetic probes, a status hand edit and body-edit churn. Required coverage present: frontmatter keys by type (K1), tables (T1 to T7, TABLES section), bodies and links (B1 to B4), status as X_P (S1 to S4), n-ary record (in `nary.py`, R-6). Three entries checked by hand: Q1 (`title: "Safety briefing"` on the page against plain in the output), B3 alias count (4 in examples; `[[a\|b]]` appears in the source), S2 (script shows `status: draft` overwritten by `done`, seq stays 1). Printed Q1 `23 \| 26 \| 39 \| 270` sums to 358, as the readout says |
| R-6 n-ary case | MET | `nary.py`: 11 records as Turtle, `store -> store equal: True; second write byte-identical: True`. Convention A (frontmatter `records:`): `page -> records equal: True`, `page -> store -> records equal: True`. Convention B (body tables): `equal: False ['record c1-stub-to-draft: differs in reason']`. Boundary cases: A equal 4 of 4, B equal 1 of 4 (`yes`). The ANT-kind waiver (author, justification, expiry) is in both. Status: `hand_edit_without_a_record_is_detected: True`. Waiver shape is modelled on `ant-rdf`'s waiver kind; ant-rdf was read only (see Outside the scope) |
| R-7 Effort | MET | Readout section 4: components C1 to C7 with low / likely / high, each in the "Tied to" column to an R-2 to R-6 figure or an R-8 reuse item (checked: every row cites one). Build 19 / 32 / 55; maintenance 5 / 10 / 20 per year; byte-exact 5 / 10 / 20 more. Assumptions and "what would make the range wrong" stated; it says the figures are estimates, the multiple over spike code is a judgement and the spike's own time was not recorded. Option (ii) cost given (10 / 20 / 36) as the scope asks. Column sums: lows 1+2+3+5+3+5 = 19, likelies 2+4+5+8+5+8 = 32, highs 3+7+8+14+9+14 = 55 (arithmetic agrees) |
| R-8 Reuse | MET | `reuse.py` printed probes for rdflib (IRI graph deterministic, 1 distinct hash; blank nodes with lists 5 distinct raw, deterministic canonical), `export_rdf` (159/54/445/523 triples; raw nondeterministic on examples and koi), `export_edges` (16 files, deterministic, 0 refused), `read_vault` (pages 13/20/36/210; fields 54/108/162/994), ant-rdf `write_turtle` (deterministic; parse then write equals committed file), library imports. Readout section 5 verdicts match the printed probes; it states the "nothing covers" list (mission R-12) |
| R-9 Options plain and complete | MET | Readout section 6 has (i), (ii), (iii), (iv-a), (iv-b), each with what an author does differently, what users notice, what is lost, what the reviewer or engine reads, cost, what it makes possible. Figures spot-checked against the run: 275 of 279 pages; +421 / -386 lines; 62 evidence outputs (44 + 18); 10,877 triples and 643,952 bytes. Option (iv-b) is stated as option (i) with prose left on the pages. Glossary senses: `X_D`, `X_P`, `trajectory` used; "pairing", "state space", "coupling constraint" are not used in the readout |
| R-10 Nothing unmeasured | MET (with caveats) | Five figures traced to this run: 4 of 279 identical; 88,280 diff bytes (3,330+3,568+10,151+71,231, matches the per-vault lines); 752 triples differing, predicate `line` (printed); 20.8 ratio (10,877/523, computed, marked); the effort table (marked estimate). All readout numbers I compared agree with my run. Computed sums are marked as computed in the text and listed in `results.md`. Section 9 lists what was not measured. Caveats under Observations (unreconciled table counts, "not measured" rows) |
| R-11 Boundary | MET | `git diff --name-only dev...HEAD` is empty for the unit work (dev is the base). Over the WP2b commits on `dev` (`git log main..dev --grep='^WP2b'`), files touched: `.gitignore`, `docs/d6-converter-readout.md`, `spikes/wp2b/*`, `work-packages/WP2b-decisions.md`, plus `WP2b-scope-of-work.md`, `WP5a-decisions.md`, `WP5b-decisions.md`, `driver-log.md` (see Outside the scope). `git log main..dev --grep='^WP2b' -- pyproject.toml uv.lock packages src tests scripts glossary.yaml MISSION.md AGENTS.md ORG.md .claude` prints nothing. `git diff --stat -- pyproject.toml uv.lock packages/` after my run: empty. `.gitignore`: WP2b's commits add one line (`spikes/wp2b/out/`, as the scope allows); the `.ruff_cache/` and `.pytest_cache/` lines come from WP0's commit `0a582156`. No spike output committed other than `results.md` (`git status --short --ignored` shows only `.venv/` and `spikes/wp2b/out/`) |
| R-12 Scripts runnable and plain | MET (one note) | All five exit 0 in `run_all.sh`; `run_all.sh` exits non-zero when any script does (read the file). rdflib pinned: `--with rdflib==7.6.0`, and `uv.lock` has `rdflib` version `7.6.0`. Fixed `PYTHONHASHSEED` list 0,1,2,3,4242; ruff check and format check pass (above). Note: `roundtrip.py` exits 0 even when the pass bar is missed, by documented design (docstring: a negative finding is a result), so a failure of the stability bar would not fail `run_all.sh`; the pass bar is in the JSON (`pass_bar_met`) and the printed `-> PASS` |
| R-13 Form | PARTLY | No emoji (grep over readout and scripts: none; the one hit is a deliberate test string in git-ignored `out/losses.json`). No AI attribution: grep for AI co-author trailers, generated-by lines and the assistant's name over the readout, scripts and the WP2b commit messages: none. Proposed glossary additions listed (page, vault, store, telling, process record, first-conversion diff; `grep -ci` in `glossary.yaml` for each: 0, so they are indeed absent). Physical options appear as options. **Departures:** the readout uses first person ("I did not reconcile them", "I did not recompute the studies' scores", "Two things I would measure"), and the recommendation section is headed "Recommendation (PM view)" where the scope's default says "the ACE's view" (it is labelled and kept apart, as the scope asks) |

## Definition of good enough

| Item | Verdict | Evidence |
|---|---|---|
| R-1 to R-13 met, every script run and its output in D-2 | MET with the PARTLY items above | See each row. `results.md` holds all five outputs; its run was at `6b334922`, mine at `df808e7a`; the counts agree (below) |
| Five measures stated, with a number or inventory, on every vault | MET | Round trip, determinism, losses, effort (estimate), reuse: sections 3.1 to 5 of the readout, per vault where the script is per vault |
| D-3 states options (i), (ii), (iii), (iv) or "none found", each with what users would notice, and names the WP2 cells | MET | Section 6 and section 8 (TS-2 B, TS-3 A, TS-4 R) |
| What could not be measured, and measures that differ by vault, are stated with what would settle it | MET | Section 9 and its closing paragraph (list-style diff and evidence movement only in node-pages; export determinism depends on tellings). "What would settle it" is stated for some items (the two proposed measurements, the quoting rule) and left implicit for others (Obsidian, git merge conflicts) |
| The ACE has the readout and records whether it takes it to the chief engineer as written | MET | `WP2b-decisions.md`, 12:51 row: "Taken to the chief engineer as four plain options" |

Definition of good (not a gate): the 210-page vault is in; the effort range is wide (19 to 55, about 3 to 1), which weakens "narrow enough to compare the options by cost"; the readout finds a further option (iv-a) and says so.

## Verification of the readout's key numbers against this run

| Readout figure | This run |
|---|---|
| 279 pages (13, 20, 36, 210) | same |
| 4 of 279 byte-identical (all in spike20) | `4 of 20` in spike20, 0 elsewhere: same |
| Second trip changed 0 pages, second store identical, all four | `0 of N pages change, store 3 identical to store 2: True` on all four: same |
| 275 files, +421 -386 lines, 88,280 diff bytes | per-vault 13/23/3330, 16/26/3568, 36/39/10151, 210/+333 -298/71231: sums agree |
| Quoting 358 lines, 275 pages; list style 28 pages in node-pages | `-23 -26 -39 -270`; `28 pages ... -28 +63`: same |
| Store triples/bytes 524/26,431; 786/36,697; 1,475/76,864; 10,877/643,952 | same |
| 752 triples differ, predicate `line`, node-pages only | same |
| 44 and 18 evidence outputs differ as is, 0 masked | same |
| Determinism: converter 1 distinct on four; control 5 distinct on examples and koi (60 and 163 blank-node triples) | same |
| Reuse: export_rdf 159/54/445/523 triples; read_vault fields 54/108/162/994 | same |
| n-ary: A 4 of 4, B 1 of 4; 11 records, 59 triples | same |
| Losses: Q1 23/26/39/270, B1 2,573/316/21,276/113,337 bytes, T1/T2 tables 3/0/9/72, rows 10/0/28/291, F1 5/0/10/18 | same |

The readout's `results.md` was produced at `6b334922` and my run at `df808e7a`; `git log 6b334922..df808e7a` shows no change to the WP2b scripts except `run_all.sh` (U5). It does show changes under `packages/scat-tools/src/` (guides, `prompts.py`, `tbox.py`) from other packages' commits (WP5b); the printed counts of my run equal `results.md`, so the measures were not affected. Those are not WP2b changes.

## Outside the scope

- **Out-of-scope changes** (files touched by commits whose message begins `WP2b`, not in the blast radius):
  `work-packages/WP2b-scope-of-work.md`, `work-packages/WP5a-decisions.md`, `work-packages/WP5b-decisions.md`, `work-packages/driver-log.md`. They come from the commit `1a4eecc1` (the three scopes approved together) and `7432a255` (the D-6 decision record). Scope documents and driver log are the ACE's own records; none is a spike file. `work-packages/board.md` and `INDEX.md` are in the blast radius but carry no WP2b unit rows (see Observations).
- **Non-goals touched:** none. No change to `packages/scat-tools/`, `pyproject.toml`, `uv.lock`, `src/`, `tests/`, `glossary.yaml`, `MISSION.md`, `AGENTS.md` (git log over those paths for WP2b commits: empty). ant-rdf: read through `reuse.py` (`ant-rdf: /Users/z/Documents/GitHub/ant-rdf @ d71b34e`); no write by the scripts; I did not run `git status` inside ant-rdf. No product code under `src/` or `tests/`. Running `run_all.sh` created `.venv/` and `spikes/wp2b/out/` in the working copy, both git-ignored.

## Observations (not counted as failures)

- **O-1. D-6 is already decided on `dev`.** `WP2b-decisions.md` (12:51 row) and `driver-log.md` record that the readout went to the chief engineer, who chose option (iv-a) ("pages canonical for X_D, process records appended to a Turtle store"), commit `7432a255`. This review was written after that record, so the readout fed D-6 and D-6 is not open on `dev`. The decisions file also records that two measurements from the readout (an end-to-end prototype of the record command and reconciliation check; stable names for tellings) became inputs to WP5 part (d). Nothing in this review depends on the choice.
- **O-2. Unmeasured items the readout lists** (section 9): a byte-exact round trip with a style-preserving writer or held original text (`ruamel.yaml` imported, not run on pages); a quoting rule tuned to each vault; prose in the store and the behaviour of long literals in Turtle and in git diffs; tellings in a store with stable names (only a minimal version); `[[stem#heading]]` links, `![[embed]]` embeds, `tags` and `aliases` keys; Obsidian itself; git behaviour of a large store file under two writers; two clones appending status records and the merge of X_P with X_D; the spike's own build time and performance beyond 210 pages; any vault beyond the four.
- **O-3. Table counts not reconciled.** Readout 3.4 states the minimal telling store regenerated "2 of 3, 8 of 8, 23 of 23 in each node-pages sub-vault" while the tables counted elsewhere are 3, 9, 72, and says it did not reconcile them. In my run the telling-store lines show `8/8` for koi against `9 tables` in the table section; I did not investigate the difference. The shortfall is disclosed, not hidden.
- **O-4. Behaviour as is differs on 62 evidence outputs** (44 `required`, 18 `optional`, line numbers only). The pass bar is the masked comparison; the readout states the caveat plainly (3.3).
- **O-5. Scope mismatches in the checkers' wording.** `roundtrip.py --behaviour <vault>` does not exist; the readout is silent on that. No `README.md`. The effort range is wide.
- **O-6. The decisions file is a summary.** The scope says approvals are quoted verbatim with the time; the ACE's rows are summaries with the time. For the ACE to note or accept; not edited here.
- **O-7. Board.** `work-packages/board.md` line 40 still shows WP2b as `todo` with a "scope drafted" note and has no U1 to U5 rows (checked with `grep -n WP2b`). The scope puts the PM's unit rows in the blast radius. `INDEX.md` has no WP2b row, which the scope says is added when it lands.
- **O-8. Proposed glossary additions** (for the ACE to take or leave; `glossary.yaml` was not touched): **page**, **vault**, **store**, **telling**, **process record**, **first-conversion diff**. Section 3.6 and option (iv-a) also lean on "reconciliation check" and "convention A/B" (spike-local), which the readout does not propose.
- **O-9. Terms.** The readout does not use "pairing", "state space" or "coupling constraint"; the scope required the glossary's words only where used. No misuse found in the sections I read (`X_D`, `X_P`, `trajectory`).
- **O-10. Review scope.** I did not rerun the converter on any vault beyond the sample set, did not run Obsidian, and did not read ant-rdf's waiver instance files beyond what `nary.py` printed. I read `results.md` through section 1 and the readout in full; the R-7 effort lines are inspected for citation, not recomputed except the three column sums.

## Open decisions (for the supervisor)

Each is a gap; none affects a requirement the scope makes a gate except G-1 and G-2, which are partial deliverables of defaults.

- **G-1.** `spikes/wp2b/README.md` is missing (D-1, a default). Options: accept as is (commands are in `run_all.sh` and the scripts' docstrings) / fix before acceptance / follow-up work package.
- **G-2.** `roundtrip.py --behaviour` named in R-3 does not exist; the behaviour check runs on every default run. Options: accept as is / fix before acceptance / follow-up work package.
- **G-3.** Readout form: first person and "PM view" heading (R-13). Options: accept as is / fix before acceptance / follow-up work package.
- **G-4.** Out-of-scope files in WP2b commits (`WP2b-scope-of-work.md`, `WP5a-decisions.md`, `WP5b-decisions.md`, `driver-log.md`) and board/INDEX not updated for WP2b (O-7). Options: accept as is / fix before acceptance / follow-up work package.
- **G-5.** Observations O-1 to O-3, O-5, O-6, O-8 as one item: accept as is, or pick any to act on.

## Gap dispositions

Not yet resolved through the decision loop: the dispositions belong to the ACE, who holds the gate, and are not filled in here.

| Gap | Disposition | Reason or follow-up |
|---|---|---|
| G-1 to G-5 | to be set by the ACE | |

## Recommendation

Facts only, as the ACE asked for no advocacy: every requirement R-1 to R-13 was checked against a fresh run of `run_all.sh` (exit 0), `./scripts/check.sh` (exit 0) and ruff. R-1, R-2, R-4 to R-12 are met; R-3 is met with the `--behaviour` flag absent and 62 evidence outputs differing as is on line numbers only; R-13 is partly met (first person, heading wording). D-1 lacks the README default. The readout's key figures all agree with this run. The disposition of G-1 to G-5 is the ACE's; recommendation after those dispositions: recommend acceptance with the listed gaps noted, if the ACE accepts G-1 to G-4 as they are.

Acceptance is the ACE's act, recorded in `work-packages/WP2b-decisions.md`. This report does not accept the work.

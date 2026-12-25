# WP12: review report (the catalogue outlines)

| | |
|---|---|
| **Scope of work** | `work-packages/WP12-scope-of-work.md` |
| **Scope approval verified** | `work-packages/WP12-decisions.md`, Fri 25 Dec 2026, 13:53: the ACE's approval under the chief engineer's mandate, "as at db38d3ae", committed in 5492bb8e. The scope file is identical at 00129fa0, db38d3ae and HEAD (`git diff --stat` empty; `git log` on the file shows only 00129fa0 and 5492bb8e). |
| **Work reviewed** | `notes/mission-2/research/catalogue/` on `dev`, 5492bb8e..6a825ce3 (WP12-C0 merge bca7d8e2 to WP12-C6 merge 37e2a1e8) |
| **Reviewer** | A fresh acceptance reviewer, read-only, Fri 25 Dec 2026, 14:26 (New York) |
| **Supervisor (accepts)** | `mzargham`; under his mandate the ACE accepts |
| **Acceptance record** | The ACE's acceptance, quoted with its time in `work-packages/WP12-decisions.md` |

Nothing was repaired during the review. The test suite was not run (outside this review's brief). No reference clone or private repository was opened; the five public repositories cited were checked for visibility only, by unauthenticated requests to the GitHub API.

## Deliverables

| ID | Verdict | Evidence |
|---|---|---|
| D-1 | met | `_form.md` (69 lines): purpose, rules for writers, the ten headings in the scope's order, a synthetic illustration. `summary.md` opens with "The outline form", the ten headings stated once, pointing to `_form.md`. |
| D-2 | met | Sixteen files, one per row of `MISSION-2-prior-art.md`'s "Ad hoc instances" table (lines 75 to 90), slugs lower-case and hyphenated: `social-media-engagement`, `social-media-and-brand`, `technology-readiness-documentation`, `glossaries`, `letters-of-support`, `requirements-traceability` (with DEER), `service-delivery-portfolio`, `ai-evaluation`, `civic-claims`, `policy-and-eligibility`, `contracts-and-operations`, `shared-pipelines`, `document-assurance`, `governed-work`, `games-and-education`, `work-packages`. |
| D-3 | met | `pairing-scat.md`, `pairing-ant.md`, `pairing-agentic-glossary.md`; `heavy-glossary` is noted in the last (heading 9), not given its own file, as the scope says. DEER sits in `requirements-traceability.md` with the ADCS demo as its public source. `governed-work.md` is cast as a neighbour, its misfit line stating the custodian level is out of scope. |
| D-4 | met, with observations (G-5) | `summary.md`: one row per outline (19 rows; columns system, process shape, metric vector, persistence points, misfits) and the misfits grouped by primary strain. It runs to 121 lines (about 12.8 KB), more than "one page", and adds a "Lessons for WP13" section. |

## Requirements

| ID | Verdict | Evidence |
|---|---|---|
| R-1 | met, with an observation (G-6) | A script read `_form.md`'s ten heading names from "The ten headings" and, for each of the 19 outlines, listed every `N. **Name.**` heading, its number, its name and the text up to the next heading. Result: all 19 have ten headings numbered 1 to 10 in `_form.md`'s order, none with an empty body; 18 match the names exactly, and `technology-readiness-documentation.md` writes heading 8 as "Persistence points (all inferred)". |
| R-2 | met | `ls` gives 19 outline files beside `_form.md` and `summary.md`. The summary has 19 table rows; the set of files they link equals the set of outline files (`diff` empty). The sixteen match the index's table rows one for one; the three pairings match `docs/registry/registry.md`. |
| R-3 | met | All 19 outlines read in full, including all eleven the index marks wholly private, the five marked part public, and the three pairings. Each names, under heading 2, one authority per kind of fact (marked inferred where the row is silent: `letters-of-support`, `service-delivery-portfolio`, `governed-work`), and under headings 8 and 9 the persistence points (with what a refused confirm leaves) and the surface (operator's view, MCP and command line operations). `pairing-scat` names two authorities by deployment (the vault, or the instance's git store under the surface) and flags the strain under heading 10. Code checks of the pairings, two claims each: (scat) `merge` and `rename` default to `plan: bool = False` at `packages/scat-tools/src/scat_tools/ops/merge.py:527` and `ops/rename.py:210`; records at `<vault>/.byoo/records/` (`scat_tools/records.py`, lines 8 and 111); and `coupling.ini` holds 11 `th-`, 11 `ld-` and 4 `wd-` sections, as stated. (ant) `ingest` is a trial by default (`supports_trial=True, trial_default=True`) and a waiver is "appended to X_P only" (`ant_entry/process.py`, lines 9 to 14 and 111 to 112); the instance's bare git store holds `form/`, `stage` and `records/` (`byoo_surface/stores/git.py`, lines 8 to 15). (agentic-glossary) `accept` carries the acceptance as a person-only attestation that lands (`agentic_entry/process.py`, line 117), and the sign-off fields are written by `accept`'s operation (`byoo_registry/pairing.py`, lines 10 to 17 and 85); `byoo-surface --installed agentic-glossary` is the registry's install line (`docs/registry/registry.md`, line 39). All six claims hold. |
| R-4 | met, with observations (G-3, G-4) | A script parsed the summary's grouped list (each entry's sources after the dash, under its strain heading) and each outline's heading 10 (bullets less "Checked" lines and items stated "not a misfit"; (a), (b) items; the four paragraph-form lines, `glossaries`, `governed-work`, `games-and-education`, `work-packages`, counted by reading). Per outline, outline count = table count = grouped count for all 19; the grouped list carries 40 source-weighted entries, the outlines 40 misfits; no grouped source lacks an outline. Each primary strain matches the part or coupling the outline names (secondary strains as "also"). The five "none" lines (`social-media-engagement`, `social-media-and-brand`, `letters-of-support`, `service-delivery-portfolio`, `civic-claims`) each say what was checked. |
| R-5 | met for what the repository shows; "none opened" not checkable here (G-1); observation G-8 | The index marks eleven systems private and five part private; it names no private repository. Each private outline says "the index's description only" (or, for `work-packages`, the index plus this repository's public `work-packages/README.md` and `ORG.md`) and marks the rest inferred; the five part-public outlines cite only `caie-spec`, `civic-claim-provenance`, `vendor-fraud-review-formal`, `assurances-audits-accountability` and `ADCS-lifecycle-demo`, each returning 200 to an unauthenticated GitHub API request (public), and arXiv:2610.00529, which the index cites. Greps over the folder: `dsg-ant-private`, `dsg-`, `mission-twin`, `glossary-complex`, `gds-core`, `tradespace`, `knowledgecomplex`, `koi`, `~/`, `/Users/`, `.claude`: no match. `governed-` matches only "governed-work" in `governed-work.md` and `summary.md`, the index's own words (line 88). `ant-rdf`, `scat-tools`, `ADCS-lifecycle-demo` occur only in the pairing and DEER outlines, as this repository's packages or the public demo. Quoted passages (20 characters or more): the index's own words, public repositories' words, or `MISSION-2.md`'s; none from a private source. |
| R-6 | met, with observations (G-5, G-7) | Spot checks against `MISSION-2.md`: AICC loops inside stages (G2), one authority per kind of fact and outside change noticed (G3, R-6), the three improvement settings (G4), logs outside the instance (G5), deferred, staged or compensated (R-6), V estimated per trial (R-7), operator reports and declared deviations (R-8), role and state checks independent (R-16), parts never naming each other (R-17), the custodian, the action arena and "being a mission twin" as out of scope (lines 31, 63, 69). The six couplings follow `coupling-hypothesis.md`'s table; separation of duty is future scope there, as `policy-and-eligibility` says. "Lessons for WP13": bullet 1 (a gate on observed state is a MUST guard on a named condition through process–domain; process–metric is for the estimated change in V) agrees with G2, G4, R-4, R-5 and the hypothesis's process–domain and process–metric rows; bullets 3 to 5 agree with G3, R-6, R-7 and G2; bullet 2 agrees with G3 but cites R-1, where R-6 is the requirement that states one declared authority per kind (G-7). No new concept is used as a fit: "case grain", "nesting", "batch-level decision" and similar appear only as named misfits. |
| R-7 | met | `git log --name-only 5492bb8e..HEAD`, commits whose subjects start "notes: WP12" or "WP12" (the two "WP12-Cn" merges checked by `git diff --name-only <merge>^1 <merge>`): every path is under `notes/mission-2/research/catalogue/`. No commit outside WP12 touched the folder. WP12's records elsewhere (`board.md`, `briefs/wp12-outline-brief-common.txt`, the reviewer brief) were written by PM commits with other subjects. |

## Definition of good enough

| Item | Verdict | Evidence |
|---|---|---|
| R-1 to R-7 met | met | The table above. |
| Each check run and its output kept in the PM's report | not checkable from the repository (G-1) | The PM's unit reports are in its sessions. Indirect: the common brief requires each unit to report its self-check and "none opened" (`work-packages/briefs/wp12-outline-brief-common.txt`, lines 24 and 36 to 37); `board.md` (line 462) records the fresh reviews of C1 to C5 as "No leaks and no missing headings". This review re-ran R-1, R-2, R-4, R-5 and R-7. |
| The ACE has read the summary | not checkable by the reviewer (G-2) | The ACE's own act; to be stated in the acceptance record. |

## Outside the scope

- **Out-of-scope changes:** none by WP12 commits (R-7).
- **Non-goals touched:** none built, prototyped or tested; nothing under `src/byoo`, the first mission's packages or the D-1 index. On "resolving a misfit", see G-4: the fix rounds judged several first-draft candidates to be fits in `MISSION-2.md`'s terms.

## Observations (not counted as failures)

- The summary's "Lessons for WP13" is a useful addition beyond D-4 and is consistent with the mission (R-6 row); it also serves as the record of five patterns of correction.
- The paragraph-form heading-10 lines (four outlines) cannot be counted by script; bullets would make R-4 fully mechanical for WP14's fit check.

## Gaps

- **G-1.** R-5's "none opened" for `dsg-ant-private`, and the checks' outputs, are to be kept in the PM's report, which is not in the repository; not checkable here. No catalogue file cites it.
- **G-2.** "The ACE has read the summary" is the ACE's own act and cannot be checked by the reviewer.
- **G-3.** One store holding both domain facts and the event log is flagged as a misfit in `contracts-and-operations` (logging policy, also domain–logging) and in the three pairings (process–logging, G3 and G5), but the same pattern is not flagged in `ai-evaluation` (heading 5: "The record is itself the log"; heading 8: facts, events and attestations all in the record) or `work-packages` (the decisions files are approval records under heading 2 and "the log of record" under heading 8). `requirements-traceability` keeps service-invocation records, a domain kind, with the events in one transaction-log store. Against G5 ("misfits surfaced, not smoothed"), the grouped list may be short by one to three entries under logging policy.
- **G-4.** The fix rounds removed about fifteen first-draft misfit candidates. The summary's lessons record the reasoning for five patterns, but some dropped candidates appear only in git history: `service-delivery-portfolio` (a tracker that records rather than commands), `social-media-engagement` (posting is the person's act, outside byoo), `civic-claims` (a machine actor not distinguished from a person in the role policy), `pairing-agentic-glossary` (a person-only attachment; enforced against claimed deciders), `pairing-ant` and `pairing-scat` (no role policy part; roles inside the process ontology), `policy-and-eligibility` (whether the calculations are an action or a domain function), `requirements-traceability` (four stores, one kind each). Each was judged expressible in `MISSION-2.md`'s terms, which R-4 and R-6 allow, but the non-goal says WP14 decides a misfit, and WP14 cannot see these candidates from the files.
- **G-5.** D-4 asks for one page; the summary is 121 lines (about 12.8 KB). It adds "Lessons for WP13" and "WP14:" notes, and groups "Surface" and "Outside the parts", which are not parts or couplings (the summary explains the latter).
- **G-6.** `technology-readiness-documentation.md` heading 8 reads "Persistence points (all inferred)", a variant of `_form.md`'s heading text (number, order and content are met).
- **G-7.** "Lessons for WP13", bullet 2, cites "G3, R-1" for one authority per kind of fact; R-6 states it, and R-1 does not.
- **G-8.** `letters-of-support` (private) heading 7 says "with SHACL as the conform check", which the index row does not give and the outline does not mark inferred. It reads as the byoo class's own conformance step (byoo's `conform` uses pySHACL, `src/byoo/domain/conform.py`), not a disclosure, but it is the one unmarked detail beyond a private row that the review found.

## Open decisions (for the supervisor)

Each gap, for the ACE under the mandate, with the three dispositions as options: accept as is / fix before acceptance / follow-up work package. G-3 and G-4 bear on G5 and on a non-goal and are asked one by one; G-1, G-2 and G-5 to G-8 can go as one item.

## Gap dispositions

| Gap | Disposition | Reason or follow-up |
|---|---|---|
| G-1 | accept as is | the units' reports to the PM state what each opened; `dsg-ant-private`: none opened; no catalogue file cites it |
| G-2 | met | the ACE read `summary.md` in full on 25 Dec before acceptance |
| G-3 | fixed before acceptance | `ai-evaluation` and `work-packages` now name the one-store misfit (logging policy, also domain–logging), and the summary's line cites all three; `requirements-traceability` keeps its events in separate append-only and transaction-log stores, so it does not share the pattern |
| G-4 | accept as is | the dropped candidates were misreadings of `MISSION-2.md`, corrected at the source; the Lessons for WP13 record the patterns, and git history keeps the drafts; a misfit dropped in error would surface in WP14's fit check |
| G-5 | accept as is | the Lessons section was the ACE's request; "Outside the parts" and "Surface" are defined at the head of the grouped list |
| G-6 | fixed before acceptance | the heading matches `_form.md`; "All inferred" moves into its body |
| G-7 | fixed before acceptance | the citation reads R-6 |
| G-8 | fixed before acceptance | the uninferred "SHACL as the conform check" is removed; the outline stays as thin as its index row |

## Recommendation

Recommend acceptance with the listed gaps noted, once the ACE has disposed G-3 and G-4. All seven requirements pass their stated checks. The blast radius is clean. The confidentiality checks find no private name, path or quote. The misfit bookkeeping is exact: 40 misfits in the outlines, 40 in the grouped list. G-3 is the one finding of substance: a misfit pattern the package flags in four outlines is left unflagged in two or three others. If the ACE has G-3 or G-4 fixed, the skill reruns the whole review; the R-1, R-2, R-4 and R-7 checks are mechanical and quick to repeat.

Acceptance is the ACE's act, recorded in `work-packages/WP12-decisions.md`. This report does not accept the work.

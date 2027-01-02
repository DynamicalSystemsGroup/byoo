# WP40-S4: trace

The firm's research spike, D-1 of WP40 for the firm (`work-packages/WP40-scope-of-work.md`, G1, G2; R-1, R-2). The page is `notes/mission-3/games/firm/spike.md`. Worktree `byoo-wt/WP40-S4`, branch `WP40-S4`, cut from dev at `f36e6d11e`. Times are from `TZ=America/New_York date`.

## What was read

- In the repository: `AGENTS.md`; the briefs `work-packages/briefs/wp40-common.txt` and `wp40-s4-brief.txt`; `WP40-scope-of-work.md`, whole; `WP40-decisions.md` (17:16, 17:17); `MISSION-3-decisions.md`, 11:59 and 16:42 to 16:57, the two 16:50 rows among them; the glossary, whole; `notes/mission-2/architecture/contracts/README.md` (the contract ids) and `bindings.md`, C-B1 (the domain adapter, for the hookups' mapping); the prose check's term and allow files.
- On the web, read between 17:00 and 17:28 on Fri 01 Jan 2027 (S19 at 17:45, for fix round 1): the nineteen sources in the spike's section 1, S1 to S19, each with its link and what of it was read. Six PDFs (S1, S5, S8, S11, S13 and the field sheet S14) were fetched by the web tool and their text extracted with `pdftotext` in the session's scratch folder; nothing fetched entered the repository.
- Tried and not used, since they could not be read: the 1982 Maister article (no public copy found; a document-sharing site's copy was passed over as likely unauthorised), von Nordenflycht (2010) and Greenwood and Empson (2003) at their publishers (403), Greenwood, Hinings and Brown (1990) on an abstract index (bot wall), two City, University of London papers (bot wall), the ABA's own rule pages (403), a 2009 IBM staffing report (no reply), a CORE copy of an engineering-workforce paper (403), the vendor's current benchmarks page (403), the Nobel lecture PDF (403). None is cited.
- No private source, no sign-in, account or credential; no command inside a reference clone; nothing run against a live platform.

## Calls, with their reasons

Made between 17:28 and 17:32.

| Call | Reason |
|---|---|
| Ostrom's elements from Polski and Ostrom's chapter (S1) | It lists the seven situational elements in one place (p. 29) with the seven rule types (p. 24) and the three levels (p. 27); the levels give the fast and slow loops a source. The chapter is on the Ostrom Workshop's own site |
| Greenwood and colleagues through S5 | Their texts were not reachable; S5 is a public discussion paper that states their account, so it is cited as S5's account, marked secondary |
| Maister through S2 (whole) and S3, S4 (secondary) | S2 is Maister's own, free in the journal's archive; the 1982 article and the book are not public, so the leverage, work-type and profitability claims cite practitioners' summaries, marked secondary |
| One state's rules (S9) for the ABA Model Rules | The ABA's pages refused the fetch; North Dakota's court publishes its adopted rules in the same numbering. Rule 1.7 there departs from the Model Rule in paragraph (a) as well as in its consent paragraphs, so it is cited only for its bar and its title |
| Engineering's side from the NCEES Model Law and the federal selection statute | The brief names engineering or law; licensure (responsible charge, seals) and selection by qualifications are engineering's sources for the qualification check and for engagements |
| Product documentation as examples of a kind (S13 to S18) | Hookups need concrete readings and receipts; the LEDES field sheet, an e-billing service's posting errors and a practice-management API's webhook and rate-limit pages give them. The spike names kinds and says so once (R-8) |
| H5's form marked the designer's | No source read gives a conflict check's interface. H4's rate, first marked the designer's, now cites S11, 140.20 (fix round 1) |
| Both *control* and *skill* kept only as names | *control* is Ostrom's element and appears in a quoted definition; *skill* appears only in a quoted rule and as the review's word |
| The sketch's guards, stages and names marked the designer's | A research unit picks no component (default 4); G4 decides them, with the open questions of section 6 |

## The checks' output

Run at 17:33, after `git add`.

- `uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt`: "vocabulary: no listed word in [...] spec, [...] tests, [...] notes/mission-2/architecture/contracts, [...] notes/mission-3, [...] notes/directions (13 terms, 43 allowed hits)", exit 0. Its roots hold the spike; the trace, under `work-packages/`, is not among them.
- By hand, `grep -i -F` of every word in `scripts/vocabulary-prose-terms.txt` over both files: one hit, the substring *Institutional* in S1's title, a cited name and not the listed word (the check matches whole words). The trace: none.
- `uv run --frozen ruff format --check` on both files: "2 files already formatted".
- `uv run --frozen pytest -q tests/scripts/test_no_local_paths.py`: "2 passed".
- Nothing under `spec/`, `tests/`, the contracts, `MISSION-3.md`, the design record, `pyproject.toml` or `uv.lock` is touched.

## Size

The spike is 179 lines and about 4,600 words, and this trace 40: 219 changed lines, under the 600 limit. The brief's 300 to 450 lines are met in substance rather than in line count, since the spike's tables hold one source, element or hookup per line.

## Fix round 1 (PM15's fresh review, F1 to F13)

Made at 17:46. Each old string was checked to occur once before it was replaced. S19 (the API's ETags page) and S11's 140.20 and 150.10 item 14 were read first. The contract clauses the fixes cite (C-P2.5, C-P5.2, C-P5.5, C-B2, C-B4, C-B1.1 to C-B1.4) were read in `parts.md` and `bindings.md` before they were cited. Checks at 17:46, after `git add`: the vocabulary check, "no listed word [...] (13 terms, 43 allowed hits)", exit 0; the hand grep of the listed words as whole words over both files, no hit; `ruff format --check`, "2 files already formatted"; `test_no_local_paths.py`, "2 passed".

## S4a: the primaries

PM15's unit S4a, after the fresh review found section 2.2 resting on two practitioner pages and on Greenwood and colleagues seen only through S5. Read between 17:47 and 17:50 on Fri 01 Jan 2027; edits at 17:50.

**Read and added (S20 to S26).** Maister's "The Anatomy of a Consulting Firm" (2004), "Results and Rewards in the Multi-Group Firm" (1994) and, with Walker, "The One-Firm Firm Revisited" (2006), each whole on the author's site; Levin and Tadelis (2002), its abstract, introduction and section on up-or-out; Felberbauer, Gutjahr and Doerner (arXiv, CC BY 4.0), sections 1, 2, 4.7 and 5, with Heimerl and Kolisch (2010) cited as secondary through it; Gilson and Mnookin (1985) and Hargaden and Ryan (2015), abstracts only, since their full texts refused the fetch.

**Tried and not read, none cited.** Empson (2012) at City, University of London: a bot check, not passed, so Greenwood et al. (1990) and Greenwood and Empson (2003) stay secondary through S5. Harlacher and Reihlen's published version (doi:10.1007/s40685-014-0006-8): the publisher redirects to a sign-in service, not followed; S5 stays the 2013 discussion paper. S6's full text and Gilson and Mnookin's PDF: 403. S7's full text: the page served only the abstract. No copy of unclear provenance was used.

| Call | Reason |
|---|---|
| Section 2.2's leverage and identity paragraphs rest on S20 and S21; S3 and S4 stay only where they add a point the primaries lack, marked secondary | The review's finding. S21 gives the four-factor identity in Maister's words; S20 gives the team structure, targets, pyramid, promotion and growth, and the economics |
| Both typologies kept, the choice left to the game | S20's four practices (pharmacist, nurse, brain surgeon, psychotherapist) are Maister's own; S3's brains, grey hair and procedure are a summary's attribution to his 1982 article, which was not read. Which the game uses is the designer's |
| The sketch's seniority guard and staffing play cite S20's finders, minders and grinders | Maister's own levels of work, read in full |
| Staffing cites S26 for qualifications with efficiencies, capacity per period and outside help as the fallback, and S25 for limits on concurrent assignments | They give the firm's core (assignment by qualification under capacity) a primary source; questions 1 and 2 now ask about efficiencies, concurrent limits and the outside-help fallback against R-4's refusal |
| *skill* kept only as the literature's word | Section 8 avoids *skill* on its own; the spike says "the literature's word" once and otherwise says qualification |

**Checks**, at 17:51 after `git add`: the vocabulary check, "no listed word [...] (13 terms, 43 allowed hits)", exit 0; the hand grep of the listed words as whole words over both files, no hit; `ruff format --check`, "2 files already formatted"; `test_no_local_paths.py`, "2 passed".

## Fix round 2 (PM15's delta review of S4a, A to J)

Made at 17:58, each old string checked once first; bare *skill* and *control* were then reworded wherever they remained, so the S4a row above is corrected: the spike now says *qualification* throughout, and *skill* and *control* appear only in titles, in quoted text and as Ostrom's element *control*. Checks at 17:59 after `git add`: the vocabulary check, "no listed word [...] (13 terms, 43 allowed hits)", exit 0; the hand grep of the listed words and of *skill* and *control*, no hit outside those; `ruff format --check`, "2 files already formatted"; `test_no_local_paths.py`, "2 passed".

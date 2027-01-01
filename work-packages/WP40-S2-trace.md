# WP40-S2: trace of the supply chain's research spike

The unit writes D-1 for the supply chain, `notes/mission-3/games/supply_chain/spike.md` (G1, G2; R-1, R-2), under `work-packages/briefs/wp40-common.txt` and `wp40-s2-brief.txt`. Worked in the worktree `WP40-S2`, on branch `WP40-S2` from dev at `f36e6d11e`, on Fri 01 Jan 2027 from 17:28 to 17:35 (`TZ=America/New_York date`).

**No private source was opened.** Public web pages and open documents only; no reference clone was read or entered; no code was written, no node run, no live platform touched and no credential used. Downloaded PDFs were kept in the session's scratch folder, each in its own directory, and only read as text; none is committed.

## What was read

In the repository: `AGENTS.md`; the two briefs; `work-packages/WP40-scope-of-work.md` whole; `work-packages/WP40-decisions.md` (both rows); `work-packages/MISSION-3-decisions.md`, Fri 01 Jan 2027, 11:59 and 16:42 to the end; `docs/vocabulary/glossary.md` whole; `scripts/vocabulary-prose-terms.txt` and `scripts/vocabulary-prose-allow.txt`; `scripts/check_vocabulary.py`, its docstring; `notes/mission-2/architecture/contracts/adapter.md`, C-B5.5 and C-B5.28 to C-B5.37; `notes/mission-3/closure/README.md`, its table, for the slot names.

On the web, on Fri 01 Jan 2027: the sixteen sources of the spike's section 1, each with its link and how it was read (full text, the sections cited, or abstract only).

Tried and not used:

- The Sterman 1989 *Management Science* full text: MIT DSpace's working-paper PDF answered HTTP 405; a copy on a personal site is a JSTOR scan with no text layer, and its licence is unclear, so it was not read. ST-89 is cited from its abstract only, and its game's parameters from ST-WEB and CDKS.
- MIT DSpace's record of the 1987 working-paper version of Sterman 1989 (<https://dspace.mit.edu/handle/1721.1/2184>): its PDF sits behind a bot check (the fetch answered HTTP 405), which was not passed, so it was not read.
- The University at Albany archive's reprint of Sterman's *Organizational Behavior and Human Decision Processes* paper: a bot check, which was not passed.
- Forrester's 1958 *Harvard Business Review* article: not open. D. C. Lane's 2022 retrospective on *Industrial Dynamics* (University of Reading repository) and a McKinsey essay on the origin of system dynamics did not answer in 30 s. Forrester's work is cited through MM-24.
- The Nobel lecture of Ostrom (nobelprize.org, HTTP 403), the GS1 EPCIS landing page (HTTP 403) and the INFORMS reprint of LPW-MS (HTTP 403). McG-IAD, the EPCIS standard's own PDF and the Stanford and RePEc pages were used instead.
- A course site's copy of LPW-MS and a course site's copy of Ostrom's 2011 article appeared in searches; neither was used, their licences being unclear.

## Calls, each with its reason

1. **McGinnis's list of the seven working components** (participants, positions, actions, information, control, potential outcomes, costs and benefits; McG-IAD 7.2) matches the brief's seven, so it is the list used, with the rule that sets each (7.4).
2. **CDKS carries the genre's set-up** because it is full text, states the standard set-up's lags, costs and sequence with page numbers, and estimates Sterman's ordering rule; ST-WEB, by the same researcher, gives the standard game's demand step, start and results. Where they and WIKI differ (costs, length), the spike says versions differ and cites each.
3. **Page numbers for CDKS are the manuscript's printed numbers**, one less than the PDF's physical pages; MM-24's are the journal's.
4. **Abstract-only sources** (ST-89, CD-06, LPW-MS, CDRS, DR-08) are cited only for what their abstracts say, and marked so in section 1.
5. **The hookups are kinds, with documented examples**: X12's transaction sets (through a public reference of release 8020), AS2's RFC, GS1's EPCIS standard, one carrier's public tracking documentation and one open-source package's stock ledger. Products and platforms are named only as examples of a kind.
6. **Receipt against reading.** The designer's mapping: the AS2 acknowledgment and the 997 are what the order's actuator can report of its own act, so they form the receipt; the 855, 856, carrier status, EPCIS events and stock records are readings. It is marked as the designer's and left as open question 3.
7. **The sketch's names and numbers differ from the beer game's** (four stages named works, hub, depot and shop; lags of 1 and 2 weeks and 3 for the works; demand 6 stepping to 10 in week 4; costs 1 and 3 tokens; 30 weeks; 18 crates at the start), so no published version is copied; all are marked as the designer's.
8. **No component is picked** (default 4): the sequencing question (default 2) and the receipt question go to the game unit as open questions.
9. **Section 8 words.** The domain's names are kept where they are names (the bullwhip effect, system dynamics, Ostrom's *control*, a system of record); *protocol* and a bare *system* were replaced in prose.

## Fix round (PM15's fresh review), 17:44

Thirteen exact replacements in the spike, each old string checked against the file first and found once: the LPW-MS abstract's wording (item 1), DR-08's figures (2 to 4), the 855 as a reading and the AS2 acknowledgment and 997 as the actuator's own (5), move identity marked as the designer's reading with C-B5.26 (6), AS2's appendix A.2 (7), WIKI's version (8), TRACK's fields request (9), Sterman's 1989 medians (10, checked against CDKS's Table 1 on its printed p. 30: α 0.28, β 0.30), the week's turn (11), the inventory position (12), and the designer's reading of the sequencing question (13). The DSpace working paper is added above.

## Checks

Run at 17:44 on the final files, after `git add`:

```text
$ uv run --frozen ruff format --check notes/mission-3/games/supply_chain work-packages/WP40-S2-trace.md
2 files already formatted
$ uv run --frozen ruff check --no-force-exclude notes/mission-3/games/supply_chain
warning: No Python files found under the given path(s)
All checks passed!
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in spec, tests, notes/mission-2/architecture/contracts, notes/mission-3, notes/directions (13 terms, 43 allowed hits)
$ grep -n -i -w -E -f <(grep -v "^#" scripts/vocabulary-prose-terms.txt | sed "/^$/d") notes/mission-3/games/supply_chain/spike.md work-packages/WP40-S2-trace.md || echo "(no hits)"
(no hits)
$ uv run --frozen pytest -q tests/scripts/test_no_local_paths.py
2 passed in 1.33s
$ git diff --cached --stat   (staged fix round, before this block was pasted)
 notes/mission-3/games/supply_chain/spike.md | 26 +++++++++++++-------------
 work-packages/WP40-S2-trace.md              | 25 +++++--------------------
 2 files changed, 18 insertions(+), 33 deletions(-)
```

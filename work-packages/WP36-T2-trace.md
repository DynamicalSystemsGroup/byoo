# WP36-T2 trace: reporting, triage and escalation, traded

Unit T2 of WP36 (`work-packages/briefs/wp36-t2-brief.txt`, under `wp36-common.txt`), on branch `WP36-T2` cut from dev at `b34cda1a8`, in its own worktree. Written from Fri 01 Jan 2027, 08:55 (`TZ=America/New_York date`). Output: `notes/mission-3/closure/trades/t2-incident-reporting.md`. Documents only: no node, no committed code.

## Read

- `AGENTS.md`; `work-packages/briefs/wp36-common.txt`; `work-packages/briefs/wp36-t2-brief.txt`.
- `work-packages/WP36-scope-of-work.md`; `work-packages/WP36-decisions.md`, all rows, and on dev the ACE's row of 08:56 (T2 narrowed); `work-packages/MISSION-3-decisions.md`, rows of 02:21, 02:22, 08:32 and 08:49.
- `notes/consultations/vsm-byoo-substrate.md`, whole.
- `docs/vocabulary/glossary.md`, whole, with section 8 read by eye.
- `notes/mission-3/design/README.md` (Items, Contracts, Studies, Findings, Q4's seam, How to read a study); `notes/mission-2/architecture/contracts/README.md`; C-P3, C-P6 and C-P2.7 in `parts.md`; C-K2.4, C-K4.8 and C-K7 in `couplings.md`; C-B3 in `bindings.md`; C-B5's interface and C-B5.1, C-B5.11, C-B5.13, C-B5.18 in `adapter.md`; F-B34 and F-I4 in `notes/mission-2/architecture/functional.md`; `notes/mission-2/functional/spec.md:274`.
- `spec/functional/base.py` (`Event`, `Report`, `reported`, `PROVENANCES`, `_PROVENANCE`, `entry`); `tests/functional/test_functional_base.py:281`.
- `notes/mission-3/closure/README.md`; `notes/mission-3/closure/trades/` (T1's three pages, for the form); `notes/mission-3/closure/fishery/declaration.py` (roles, grants, actions); `work-packages/briefs/wp36-e2-brief.txt`.
- `MISSION-3.md`, the requirements table (R-8, R-9, R-12, R-15, R-17 to R-19).
- Public web sources, each cited on the page: NIST CSRC's SP 800-61 Rev. 3 page; Google's SRE book, ch. 14; NASA ASRS's immunity page; AHRQ PSNet's primer (by search); ITIL 4 incident management (by search; AXELOS's page cited); Cosmos SDK circuit breaker and upgrade module (by search); OpenZeppelin's utilities page; Chainlink's data-feed selection page. Beer and Medina are cited as publications.

## Calls, each with its reason

1. **"What is reported" for byoo's own things, and *incident* proposed.** The brief and 08:49 make the word his. The stage verbs stay everyday words.
2. **Provenance *reported* is unwired.** `entry` gives *observed* to any event that is not a deviation, an actuation or a computation unless its caller names another (`spec/functional/base.py:844`); no clause says which event is reported. Found by reading, confirmed by the existing test at `test_functional_base.py:281`; no scratch check needed.
3. **Escalation is an actuation.** A write that actuates through a hookup to a recipient's channel reaches the world by the game's own route, with a receipt; it needs no new contract. This is G-3's pick.
4. **One criteria set for the three gaps**, since they are stages of one path; weights 0.30, 0.20, 0.20, 0.15, 0.15.
5. **No old table.** The gaps are new; no past trade scored them. Q4's seam, S6 and S9 stand; nothing is rescored (02:22 (2)).
6. **Narrowed mid-unit (PM15's message, the ACE's row of 08:56).** The first draft also traded the respond stage (a response case, picked A at 4.70). It was cut before commit: respond, recover and learn stay mapped with their marks and "goes to WP37, the response-path sprint". G-3 became triage and escalation. The E item moved from E2 (playbooks) to E3 (hookups), since escalation actuates through one.
7. **Two close calls, reported as such.** G-1 (B 4.35, A 4.25) and G-2 (A 4.10, C 4.05, B 4.00). G-1's leader is A plus one increment, so A is shown either way; G-2's C is that increment, a meaning change, so it goes to him as section 6 item 2.
8. **Fix round after fresh review (PM15's message).** G-2's C rescored on criterion 5 from 3 to 2, on the page's own scale, and the pick moved to A; the meaning change named plainly (section 5, section 6 item 2 and its report mark, section 7); the E item's waits on E4 stated; four accuracy fixes (C-B5.9, the assessment's actuation, adjudication, the ACE's call of 08:49); the distributions labelled with their draws and seed.

## The sweeps (scratch script, not kept)

Seed 4, 20,000 draws each, as the design README's method says.

```
G-1 {'A': '4.25', 'B': '4.35', 'C': '3.65', 'D': '2.50'} leader ['B']
  crit 1 exact crossings vs B [('A', 0.2222), ('C', 1.0), ('D', 0.7544)]
  crit 3 exact crossings vs B [('A', 0.2727)]
  crit 4 exact crossings vs B [('A', 1.0), ('C', 0.5)]
  random weights {'A': '48.3%', 'B': '45.9%', 'C': '5.4%', 'D': '0.3%'}
  cell shifts {'A': '34.9%', 'B': '59.9%', 'C': '5.1%', 'D': '0.0%'}
G-2 {'A': '4.10', 'B': '4.00', 'C': '4.05', 'D': '3.25'} leader ['A']   (rerun after the fix round, C's criterion 5 at 2)
  crit 1 grid flips [(0.334, A -> C), (0.612, C -> D)]; exact A/C 0.3333, C/D 0.6111
  crit 2 exact crossings vs A [('B', 0.1111), ('C', 1.0)]
  crit 3 exact crossings vs A [('B', 0.1111), ('C', 0.1579)]   (the leader below 0.158 is C)
  crit 4 exact crossings vs A [('B', 1.0), ('C', 0.1707), ('D', 0.5405)]
  crit 5 exact crossings vs A [('B', 1.0), ('C', 0.1356)]
  random weights {'A': '49.4%', 'B': '12.6%', 'C': '36.3%', 'D': '1.8%'}
  cell shifts {'A': '31.0%', 'B': '35.7%', 'C': '33.0%', 'D': '0.3%'}
G-3 {'A': '4.40', 'B': '4.80', 'C': '3.25', 'D': '2.50'} leader ['B']
  crit 1 exact crossings vs B [('A', 0.125), ('C', 1.0), ('D', 1.0)]
  crit 3 exact crossings vs B [('A', 0.4286)]
  random weights {'A': '32.8%', 'B': '67.2%', 'C': '0.0%', 'D': '0.0%'}
  cell shifts {'A': '18.7%', 'B': '81.3%', 'C': '0.0%', 'D': '0.0%'}
```

## Checks (Fri 01 Jan 2027, 08:59)

```
$ uv run --frozen ruff format --check notes/mission-3/closure
9 files already formatted
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure
vocabulary: no listed word in notes/mission-3/closure (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.45s
$ grep -rnE '([0-9]{1,3}\.){3}[0-9]{1,3}' notes/mission-3/closure | grep -v '127\.0\.0\.1'
(empty)
$ grep -rnoE 'v0\.[0-9]+\.[0-9]+' notes/mission-3/closure | grep -v 'v0\.38\.17'
(empty)
```

No Python was committed, so `ruff check` has nothing to read. Section 8 read by eye: the one hit for *system* is the proper name "Incident Command System".

After the fix round (09:06) the same five checks gave the same output. *system of record*, on line 28 of the page, is the contracts' precise term.

No private source opened.

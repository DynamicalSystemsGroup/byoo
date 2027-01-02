# WP23: request to the chief engineer, glossary entries

This is the vocabulary package's request to the chief engineer (goal G4): the items he has not ruled, open items only. The page carries one question, on CI/CD and CA/CP; the eight words are listed as open and not asked again. **Answered** (Wed 30 Dec 2026, 09:20, 10:32, 10:41 and 10:43; `WP23-decisions.md`): four entries, CI, CD, CA and CP, approved as drafted and written by U1b; the eight words remain open. The text below is the request as it was put. His answer is recorded, with its time, in `work-packages/WP23-decisions.md`.

## CI/CD and CA/CP

**What the mission says each does and whom it serves.**

- A game is a live application and needs both (`MISSION-3.md` line 22). CI/CD tests each revision of the game's code and hands the adopted version to the custodian's deployment (`MISSION-3.md` lines 22 and 69, G11). CA/CP monitors how the game behaves in play and assesses whether it is achieving governance's goals (`MISSION-3.md` lines 22 and 69, G11).
- CI/CD serves the custodian and is essentially verification: the game is as adopted and runs as written (`MISSION-3.md` lines 22, 176 and 177).
- CA/CP serves the other stakeholders, as their common operating picture, and supports validation: their judgement of whether the game is fit for its purpose at the fieldsite (`MISSION-3.md` lines 22, 176 and 177). The stakeholders table gives that picture to game designers, players and governance (`MISSION-3.md` lines 34 to 36), and gives the custodian CI/CD that hands it adopted versions (`MISSION-3.md` line 37).
- In the template game, CI tests and builds each revision, and CD hands the adopted version to an emulated deployment in test, publishing nothing (`MISSION-3.md` lines 114 and 138, D-13 and R-19). CA/CP on the running deployment reports play against governance's goals: each metric against its acceptable range and whether play is within the envelope where the game has metrics, and its record where it has a ledger, leaving outcomes to adjudication (`MISSION-3.md` lines 69 and 138, R-19).
- A real deployment is the custodian's, and publishing is his; the mission shows both on an emulated deployment (`MISSION-3.md` line 152).

**What the glossary lacks.** `docs/vocabulary/glossary.md` has no entry for CI/CD or for CA/CP, and `MISSION-3.md` never spells out CA/CP: it uses both unexpanded (WP22's Q5, `notes/mission-3/research/README.md`, new-questions table; `notes/mission-3/research/gaps.md`, CI/CD for games, Departs, and CA/CP for games, Departs). The ACE's call of 29 Dec at 21:03 sent this to the vocabulary package as a request to him (`work-packages/WP22-decisions.md`, 21:03 row, item 2; accepted as Q5's home in the 30 Dec 00:36 row).

**Candidates for entries.** These name the words to define and where each would sit; no definition is proposed here.

| Candidate | Glossary section it would sit in, by analogy | Neighbours (`docs/vocabulary/glossary.md`) |
|---|---|---|
| CI/CD | 6. Building and changing a game | *revision*, *deployment*, *verification*, *validation*, *custodian* in sections 1 and 6; the mission ties CI/CD to verification and to the custodian (`MISSION-3.md` lines 22 and 176 to 177) |
| CA/CP | 5. Measuring and recording | *reporting*, *ledger*, *metric*, *envelope*; the mission has CA/CP draw on the metrics, the envelope, the ledger and reporting (`MISSION-3.md` line 69) |

**The question.** Which entries should the glossary hold?

1. Entries for both, as the mission uses them.
2. One entry only (name which).
3. No entry: the mission's sentences suffice.

If he chooses an entry for CA/CP, the expansion of the letters is also his to give; the sources do not give it.

## Still open: the eight words

These were put to him on 29 Dec 2026 and not answered; they stay open and were not asked again (`work-packages/MISSION-3-decisions.md`, row of Tue 29 Dec 2026, 19:52). The glossary text's list of what is still open names them (`work-packages/briefs/wp23-glossary-draft.md`, 'Still open').

- `fault`
- `certainty`
- `mcp`
- `analysis`
- `mode`
- `emulated`
- `questions`
- `case_state`

They stay open until he takes them up.

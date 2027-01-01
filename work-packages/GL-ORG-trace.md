# Trace: GL-ORG, *organisation* in the glossary

Sources: `work-packages/MISSION-2-decisions.md`, Fri 01 Jan 2027 10:19 (his ruling, the entry as proposed) and 10:20 (the wording may be tuned, keeping its anchor); `work-packages/MISSION-3-decisions.md`, the ACE's rows of 10:19 and 10:20. Written Fri 01 Jan 2027, 10:47.

## Where it sits

Section 1, after *participant*. The ruling and the brief say "section 2, beside *participant*", but *participant* has always been in section 1, so both cannot hold. The entry is kept beside *participant*: section 1 is people and responsibilities, and the four roles the entry names (governance, game designer, custodian, player) are the entries that follow it there. Moving it to section 2 is a three-line change (the row, the snapshot and the HOLDS line's section).

## The tuned text

| Word | Everyday sense | byoo's sense | Gap |
|---|---|---|---|
| **organisation** | a group of people arranged for a purpose | What wraps a game and acts on it: its governance, game designer, custodian and players. It is embedded in the world through its participants and the game's hookups, so a game never specifies it fully: the game declares only its own parts and the roles through which players play it. Players act inside the game; the other three act on it from outside, to keep it fit for the organisation and the world | narrower |

## Changes from the 10:19 text, and why

| 10:19 | Tuned | Why |
|---|---|---|
| "through its participants, the people in it, and through the game's hookups" | "through its participants and the game's hookups" | *participant* already says a participant is a person in the world; neighbours do not restate each other |
| "the roles through which the organisation plays it and tends it" | "the roles through which players play it" | *role* is a position in the game held by a player; the other three act on the game from outside, not through its roles (the fresh review) |
| "act on the game from outside it" | "act on it from outside" | Shorter; *it* is the game of the sentence before |
| "to keep it calibrated to the organisation and to the world" | "to keep it fit for the organisation and the world" | *calibration* is a glossary word with a narrower sense (readings true, actuations as asked, metrics comparable); *fit* follows *continuous analysis*, "keeping the game fit for purpose" |

Unchanged: the everyday sense, the gap (*narrower*), the opening "What wraps a game and acts on it" (*people* would be wrong, since a player may be an agent), and the anchor: the four roles named, embedded in the world through participants and hookups, never specified fully by a game, players inside and the other three outside. The definition uses no section 8 word.

## The test

`tests/scripts/test_glossary_rulings.py`: *organisation* in the snapshot's section 1 after *participant* (the total 96 becomes 97), and a HOLDS line on the anchor: "governance, game designer, custodian and players", "participants", "hookups", "never specifies it fully", "inside the game", "from outside". It failed before the entry was added (`'organisation' is 0 rows`, missing entry) and passes after. The glossary's header names where the ruling is recorded.

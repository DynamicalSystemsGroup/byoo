# WP30-U5: trace of the text for 8.2 and 8.3 to his rulings

His rulings on request 8's 8.2 and 8.3 (`notes/mission-3/design/requests/8-sequencing.md`), as contract text for his review (Thu 31 Dec 2026, 14:52). The rulings and the ACE's reading of each are the row of `work-packages/WP30-decisions.md` at 12:58; his words are in `notes/inputs/sequencing-engine.md` and are not repeated here. Each clause's test form is in its contract's last column; this table names what that test varies. Marked **for his explicit sight**: points the text settles that his words leave open.

| Clause | Version | What changed | Ruling | Test form | Sight |
|---|---|---|---|---|---|
| C-B1.5 | C-B1 0.6 to 0.7 | a variable may have several sensors, each reading held apart | 8.2 (c) | two sensors bound to one variable both assemble, each reading held apart | |
| C-P1.9 | C-P1 0.6 to 0.7 | each sensor's reading held apart with its source, procedure and source instant; a guard names the reading it reads; a fusion only where the world model declares one | 8.2 (c), with a declared fusion | no fusion: both readings held, a guard reads the one it names; a fusion: its fact takes the fused value, both readings stay held | **for his explicit sight**: the fusion is an observation update the world model declares (see below) |
| C-B5.34 | C-B5 0.11 to 0.12 | a reading takes the place only of its own sensor's earlier one; the open question (6.8) removed | 8.2 (c) | two sensors' readings in one batch: both held, neither replaces the other | |
| C-B2.6 | C-B2 0.3 to 0.4 | the custodian's bound on a call's wait; a game's shorter one; a longer one refused at assembly naming the bound; expiry is cannot be determined, a late answer discarded | 8.3 (the new option, with (b) and (c)) | stubs answering within, after and never; a shorter and a longer declared bound | **for his explicit sight**: where a game declares its shorter bound is left unnamed (request 8.3 (b) placed it with the oracle's binding) |
| C-B2 Refusals | C-B2 0.3 to 0.4 | the longer bound at assembly; the expiry at run time | 8.3 | as C-B2.6 | |
| C-P4.11 | C-P4 0.4 to 0.5 | the held wait bounded as for a call; the ledger slot declares the shorter one | 8.3 | an earlier request that never comes, under the provisioned and a shorter bound; a longer bound | |
| C-B5.30 | C-B5 0.11 to 0.12 | a request held past its bound leaves the pool refused as cannot be determined, with no sequence index; the open question (6.11) removed | 8.3 | a held request whose earlier one never comes: replied cannot be determined, no sequence index | **for his explicit sight**: no index, as for a refusal at entry, since no batch takes it (C-B5.33) |
| C-B5 Refusals | C-B5 0.11 to 0.12 | the expiry in the pool; the longer bound at assembly | 8.3 | as C-B2.6 and C-B5.30 | |

**The fusion's home and word.** The fusion is in C-P1.9 because the observation update is already the one route by which a reading bears on a fact (C-B1.12), and C-P1.12 keeps the base from combining anything itself: a fusion is the game's update, never the base's. It is called a *fusion*, in its everyday sense, not a *policy*, which the glossary keeps for a player's way of choosing (sections 3 and 8). *Fusion* is not proposed for the glossary.

**Left as they are.** `sequencing.md` is updated where it stated the questions open (E-3, E-7, section 4, section 8), and the design index (`notes/mission-3/design/README.md`) carries the five new Versions. `spec/` follows his review (R-5): binding's refusal of a second sensor and its two pins turn in phase 4, as 8.2 (c) says.

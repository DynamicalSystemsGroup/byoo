# WP29-U1: trace of the contract and glossary text to his rulings

Batch 3 of request 3, as contract and glossary text for his review. The new contract is in `notes/mission-2/architecture/contracts/parts.md`; the edited clause in `adapter.md`. Rulings are cited by time (`MISSION-3-decisions.md`, 30 Dec 2026). Marked **for his explicit sight**: the readings the ACE made and the points that go beyond the options he chose.

## Versions

| Contract | File | Before | After |
|---|---|---|---|
| C-P6 | `parts.md` | (new) | 0.1 |
| C-B5 | `adapter.md` | 0.4 | 0.5 |

## The rulings

| Ruling | Clauses and entries | Note |
|---|---|---|
| 3.1, 14:17 (a playbook is a collection of plays, each relevant at addressable situations) | C-P6 interface, C-P6.1; the glossary's *playbook* | The playbook is one per game, empty by default |
| 3.1, 14:17 (it need not have a play for every situation and may have several for one) | C-P6.6; C-B5.3 | |
| 3.1, 14:17 (a play gives a recommended course of action, how to assess or interpret it, and when it has run its course) | C-P6.2, C-P6.3; the glossary's *play* | The base reads none of it |
| 3.1, 14:17 (whether it worked: yes, no or cannot be determined) | C-P6.4; the glossary's *play* | Written as *coupling* names its three values |
| Glossary ruling, 14:40 (*play* the noun apart from *play* the verb) | The glossary's *play* (section 3), one new entry; *playbook* reworded | The entry names *state of play* and *run of play* as the other sense |
| Glossary ruling, 14:40 (*skill file* allowed only as a play's implementation) | Section 8's row; the glossary's *play*; the checks | Only *skill file* is reclaimed; *skill* alone stays avoided; the row's *say instead* is unchanged (default 6) |
| Request 3's text (C-B5.3 edited to say the guidance stays separate) | C-B5.3, Version 0.4 to 0.5, with its revision line | |

## The ACE's readings (defaults 1, 3, 4, 6)

| Default | Where written | Mark |
|---|---|---|
| 1: a situation is addressed by role and stage, each optional; a condition of the state of play is not used. "Addressable situations" is read in its simplest form, role and stage; a condition key could be added if more is meant | C-P6 interface, C-P6.5, C-P6.8; C-B5.3 | **for his explicit sight** |
| 3: the action's own guidance stays separate from the plays; the listing returns both | C-B5.3 | |
| 4: the base keeps no record of whether a play worked and reads none of whether it worked; "cannot be determined" is the wording for his third value | C-P6.4 | **for his explicit sight** |
| 6: section 8 keeps *skill* avoided and reclaims *skill file* only as a play's implementation | Section 8's row | |

Default 2 (a row of no case meets only plays with no stage) is written in C-B5.3 and is not in the batch's list; it is shown here as part of the same reading of the address. **For his explicit sight.**

## Points beyond the options he chose

| Point | Where | Mark |
|---|---|---|
| A playbook as a collection of plays, not one text per key | C-P6.1; *playbook* | **for his explicit sight** |
| Several plays for one situation, all returned in declared order | C-P6.6; C-B5.3 | **for his explicit sight** |
| Incomplete coverage: no play is required at any address | C-P6.6 | **for his explicit sight** |
| A play's parts: course of action, how to assess or interpret it, when it has run its course | C-P6.3; *play* | **for his explicit sight** |
| Whether a play worked, three-valued, and that a play with none given is not a play that failed | C-P6.4 | **for his explicit sight** |
| The declaration admits no fourth value of whether a play worked, so one planted is refused at assembly (a check beyond "the base reads none of it") | C-P6.4 | **for his explicit sight** |
| The playbook may hold no name of an action, domain kind, metric, ledger trigger or condition of the state of play (the list of what it may not hold) | C-P6.8 | **for his explicit sight** |
| The address names roles and stages that other contracts declare. The README's section 6 says a part refers to no other part; the text keeps the address to names, joined by the base's assembly check and with no coupling, as grants are checked. Another reading adds a coupling | C-P6.5, C-P6.8 | **for his explicit sight** |

## Settled in the text

- **Consistency edits the new part forces**, **for his explicit sight.** `parts.md`'s title and its Contracts row say six parts and list C-P6; `README.md` section 1 says seventeen contracts, adds the C-P6 row and changes the order sentence. Each would otherwise contradict the new contract.
- The Mission 2 records and the root README still say "five parts" (`README.md:8`, `MISSION-2.md`, `terms.md`, `logical.md`, `review-figures.md:11` and `:39`). They are inputs and are left as they stand.
- **The checks.** `SECTION_8` takes the narrowed row's first cell; the entry-name snapshot gains *play*; `AVOID_WORDS` and the vocabulary scripts need no change, since *skill* stays avoided and *skill file* has no code form. A check reads the glossary and the contracts for *skill* and *skill file* (planted cases in `test_glossary_rulings.py`).
- **Version at the merge.** C-B5's Version rises over dev's 0.4; if WP26's or WP27's text lands first, the minor is re-counted at the gate.

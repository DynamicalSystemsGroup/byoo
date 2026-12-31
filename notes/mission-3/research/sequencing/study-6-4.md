# Study 6.4: the covered fields of each version of the entry's byte form

| | |
|---|---|
| **Status** | WP30's study of request 6's question 6.4, part of deliverable D-2 (`work-packages/WP30-scope-of-work.md`; R-2). The question was delegated to the ACE at 07:57 (`work-packages/WP28-decisions.md`, Thu 31 Dec 2026), to be decided on a short study. A recommendation for the ACE's call, recorded in `work-packages/WP30-decisions.md`. No contract, `spec/` file or dependency is edited |
| **Commit read** | `fcdcc322f` on `dev`, 31 Dec 2026. C-B3 (Version 0.5) in `notes/mission-2/architecture/contracts/bindings.md` (last changed at `44a99f738`); the symbols below in `spec/` as merged |
| **Level** | Logical: what the contract states about the byte form, and what it leaves to the code. Nothing physical is chosen |

## Question

Must C-B3's item (b) name the fields that each version of the entry's canonical byte form covers, and their order, or leave them to the code? The question and its three options are request 6's (`notes/mission-3/design/requests/6-phase-3-findings.md`, 6.4), taken exactly: none is added and none dropped.

- **Serves.** C-B3 (Version 0.5): item (b), a canonical byte form for hashing that is the same for every writer and reader and is versioned with the envelope's schema version; C-B3.4, the content hash over that form; C-B3.5, the id from content; C-B3.9, the check over a case's entries; C-B3.14, earlier versions stay readable. Mission R-9 (a ledger that proves which rules applied), F-I8 (the envelope and its schema version readable without the instance running), G7 and R-12 (a thin core).
- **Today.** `spec/functional/base.py::COVERED` lists, per schema version, the envelope fields that H covers; version 1 is the eight fields the envelope had before `schema` was added, so its hashes did not move. `spec/functional/base.py::Envelope` lets a subclass put an extra field under H only by naming it in `covered_extra`, as `spec/logical/clock.py::TimedEnvelope` does for the custodian's time. Item (b) says only that the form is versioned with the schema version.
- **Pins.** `tests/functional/test_functional_base.py::test_an_entry_of_schema_1_keeps_its_hash_and_id` holds version 1's hash and id to a value written before `schema` existed. `tests/functional/test_functional_base.py::test_every_version_from_2_covers_schema` holds that every later list names `schema` itself.
- **Where it came from.** WP28's study S5 (`notes/mission-3/design/trade-studies/ledger.md`), finding 1: the defect was fixed in `spec/` by WP27-U2b, and the contract gap was kept for his sight. S5's Recommendation writes the byte form as seven rules for item (b), its rule 5 saying that the covered fields come "in the order the schema version fixes"; whether that order is stated in the contract or held in the code is this question.
- **Bears on.** 6.5 (a retry after the head moved) and 6.6 (events with no case) edit the same clause; request 6 says so under each.

## Sources

Read on Thu 31 Dec 2026, from 09:05 (`TZ=America/New_York date`). No source is quoted at length; each is described in this file's words. A *transaction* is a signed request to change a shared ledger's state, byoo's nearest word being a move; a *type byte* is the number before a transaction's payload that says which field list the payload uses.

| Id | Source | Link | Publisher or author | Read | Bears on |
|---|---|---|---|---|---|
| E5 | EIP-2718: Typed Transaction Envelope (Final) | https://eips.ethereum.org/EIPS/eip-2718 | Micah Zoltu, Ethereum Improvement Proposals | 2026-12-31 | a type byte before an opaque payload; each type's fields defined by the proposal that adds the type; the type byte recommended as the first signed byte; legacy transactions left valid |
| E6 | EIP-1559: Fee market change for ETH 1.0 chain (Final) | https://eips.ethereum.org/EIPS/eip-1559 | Buterin, Conner, Dudley, Slipper, Norden, Bakhta; Ethereum Improvement Proposals | 2026-12-31 | type 2: its twelve payload fields named in order, and the signed hash over the type byte and the first nine, named |
| E7 | EIP-2930: Optional access lists (Final) | https://eips.ethereum.org/EIPS/eip-2930 | Vitalik Buterin, Martin Swende; Ethereum Improvement Proposals | 2026-12-31 | type 1: adding an access list made a new type with its own named field list and its own signed hash (the type byte and the first eight fields); legacy validity rests on E5 |
| R1 | The ledger sources of WP30's research | `notes/mission-3/research/sequencing/sources-ledgers.md`, "6.4" | byoo, WP30-U2a | 2026-12-31 | EIP-2718 read for 6.4; option (c)'s rule found in no source read |
| R2 | BlockScience's and the mechanism sources of WP30's research | `notes/mission-3/research/sequencing/sources-blockscience.md`, `sources-mechanisms.md` | byoo, WP30-U2b and U2c | 2026-12-31 | both say their sources do not bear on 6.4 |
| S5 | WP28's study of the ledger | `notes/mission-3/design/trade-studies/ledger.md` | byoo, WP28 | 2026-12-31 | finding 1; the seven rules of the byte form; criterion 6 |

E5 to E7 were opened for this study; E5 is the research record's own entry, and E6 is cited there for another point. No other page was opened. No private source was opened.

## Alternatives

All three are own code: no tool is in question, since the byte form is the specification's `canonical` and `entry` whatever is chosen (S5). They are request 6's options; the labels A to C are this study's.

- **A, option (a): the code's list.** Item (b) stays as it is and gains a sentence: the covered fields of each version are the code's, kept with that version, and not stated in the contract. `COVERED` is unchanged and no pin turns.
- **B, option (b): the contract names each version's list.** Item (b) and C-B3.4 name the covered fields and their order as part of each version, version 1 being today's eight; C-B3.14 says an earlier version stays readable by its list. `COVERED` is that list, unchanged for version 1. A new test adds a field under version 2 and finds an entry of version 1 still intact.
- **C, option (c): every field but the hash.** Item (b) and C-B3.4 say that every version covers every field of the envelope but the hash itself, in a fixed order, so adding a field is always a new version and no list is kept. `COVERED` is derived from `Envelope`'s fields; `entry` and `intact` change; the version 1 pin stays and the test of version 2's list is dropped.

## Criteria and weights

| Id | Criterion | Traces to | Weight |
|---|---|---|---|
| 1 | Earlier versions stay intact: after the envelope gains a field, an entry of each earlier version keeps its hash and id and passes the check | C-B3.4, C-B3.9, C-B3.14; mission R-9 | 0.25 |
| 2 | A reader outside byoo recomputes H from the contract alone: which fields, in which order | item (b); C-B3.4; F-I8; mission R-9 | 0.25 |
| 3 | Coverage is never left to chance: a field the envelope gains is under H or visibly left out, and a change of coverage raises the version | C-B3.1, C-B3.4, C-B3.14 | 0.15 |
| 4 | The clause takes the neighbouring rulings and an extended or substituted envelope without a new rule: an id over another set of fields (6.5's option (c)), the custodian's covered time, an envelope substituted under rec 5 | C-B3.5, C-B3.8; the Interface's envelope (rec 5); C-B3.14 | 0.15 |
| 5 | Thin and at parity: the least contract text and `spec/` change, no pin turned, nothing physical | mission G7, R-12; WP30 R-4 | 0.20 |

The weights sum to 1.00.

## Scores

Scale 1 (poor) to 5 (good). Totals are weighted means (maximum 5).

| | A | B | C |
|---|---|---|---|
| 1 | 4: `_h` reads the list for the entry's own version (`spec/functional/base.py::_h`), so a list added for version 2 leaves version 1's hash alone, and the version 1 pin holds it. Not 5: nothing in C-B3 says a written list is never edited, so an edit to version 1's list is caught only by the one pinned value, and C-B3.14 promises "readable", not intact | 5: each version's list is contract text, C-B3.14 gains "readable by its list", and the new test adds a field under version 2 and finds version 1 intact. This is how E6 and E7 work: each type's signed fields are fixed in its own proposal, and legacy transactions stay valid beside them (E5) | 2: a list derived from `Envelope`'s current fields cannot give an earlier version's list once a field is added, unless the code records when each field arrived, which is a list kept in another shape. Version 1 already needs an exception, since it lacks `schema`. Deriving the covered fields from `Envelope`'s own fields is the very defect S5's finding 1 found and WP27-U2b removed |
| 2 | 2: C-B3's table names the envelope's fields but not which are covered nor their order, and the code's fields differ from the table (the index `n` where the table says time; the custodian's time only in `TimedEnvelope`), so a reader must read `COVERED` in Python. Not 1: the repository is public and the list is one literal | 5: the contract holds the names and their order for each version; with S5's seven rules in item (b) the contract alone recomputes H, as E6 and E7 let any client recompute a signed hash from the proposal | 3: the rule gives the set, but the "fixed order" must still be written: the table's order (schema version before the predecessor, versions in force after provenance) is not the code's, and "every field of the envelope" can mean the table's fields or the code's |
| 3 | 3: a field not named in `COVERED` or `covered_extra` is silently outside H (`Envelope`'s docstring; `tests/functional/test_functional_base.py::test_a_subclass_field_it_does_not_declare_leaves_h_unmoved`); only `schema` is guarded, by its pin, and a change of the list is a code change with no contract Version | 4: a field left off a version's list is a visible absence in the contract, and any change is a contract change with its Version raised, which goes to the chief engineer (mission R-15). Not 5: a field the envelope gains is still outside H until someone lists it | 5: every field is covered by rule and nothing can be left out; a new field is a new version by construction |
| 4 | 4: a list in code takes any set, an id's own set (6.5's option (c)) or an extension, with no contract edit. Not 5: the id's set would then be unstated too, so the gap doubles | 4: an id's own set, or an extension such as `TimedEnvelope`'s time, is one more named line in that version. Not 5: an extension made by the custodian through `covered_extra` needs the contract to say that extensions add to the named list, one sentence more | 2: 6.5's option (c) would need a second exception (the id over all but the hash and the predecessor); an envelope substituted under rec 5 (a CloudEvent carrying its own attributes) would put those under H, so two conforming envelopes of one event give two hashes, against item (b); and no subclass field could stay outside H, which removes `covered_extra`'s choice |
| 5 | 5: one sentence in item (b); no `spec/` symbol changes; no pin turns | 4: item (b), C-B3.4 and C-B3.14 gain eight names and a sentence; `COVERED` unchanged; one new test. Not 5: every later version's list is a contract edit through R-15 | 3: the rule is one sentence, but `COVERED`, `entry` and `intact` change, a test is dropped, and the version 1 exception and the per-field marks of criterion 1 must be written |
| **Total** | **3.55** | **4.50** | **2.90** |

## Robustness

Method (rerunnable; the script is in scratch, `/private/tmp/claude-501/s/150571196949/scratchpad/study-6-4/robust.py`, and not kept). The house method of WP28 with its one generator: seed 4, the standard library's `random.Random(seed)` for both draw sets. Single-weight sweeps: each weight x runs across 0 to 1, the others scaled in proportion, w_j (1 - x) / (1 - w_k), and each crossing at which the leader changes is found in closed form from the totals, which are linear in x. Random weights: a fresh `random.Random(4)`; for each of 20,000 draws, `expovariate(1.0)` once per criterion in table order, normalised. Cell shifts: a fresh `random.Random(4)`; for each of 20,000 draws, for each option in table order, for each criterion in table order, `choice((-1, 0, 1))` added and clipped to 1 to 5, at the base weights. Totals are rounded to nine decimals, and a tie among leaders shares the draw equally. Shares are rounded half up from the exact counts (count / 200).

B leads A by 0.95 at the base weights (4.50 against 3.55); C is third at 2.90.

| Criterion (base) | Flip point of the leader (B) |
|---|---|
| 1 (0.25) | none in 0 to 1 |
| 2 (0.25) | none in 0 to 1 |
| 3 (0.15) | above 0.673, C leads |
| 4 (0.15) | none in 0 to 1 (at 1, A and B tie at 4) |
| 5 (0.20) | above 0.590, A leads |

- **Random weights** (20,000 draws, seed 4): A 6.3%, B 92.5%, C 1.3%.
- **Cell shifts** (20,000 draws, seed 4): A 3.2%, B 96.8%, C 0.0%.
- **Counts.** In the weight draws A took 1,258, B 18,491 and C 251. In the cell draws A took 646, B 19,351.5 and C 2.5 (ties share a draw); no share sits on a half.
- **Cells.** No change of one, two or three cells by one point moves the lead. Four do, in one set: A raised on criteria 1 and 2 and B lowered on both (A 4.05, B 4.00); four other sets of four make a tie.
- **What moves the leader.** Criterion 5, thinness, puts A first above 0.590, nearly three times its 0.20: that is the weight at which keeping the contract short outweighs an outside reader and old entries together. Criterion 3, coverage by construction, puts C first above 0.673, more than four times its 0.15. The study does not move the weights.

## Recommendation

**Option (b): C-B3's item (b) names, for each schema version, the envelope fields the hash covers and their order, version 1 being today's eight; C-B3.4 and C-B3.14 say so, and earlier versions stay readable by their lists.** Place: the core. `spec/functional/base.py::COVERED` stays the code's copy of the contract's list and is unchanged for version 1; the version 1 pin stays, and one test adds a field under version 2 and finds an entry of version 1 intact. With S5's seven rules this lets a reader outside byoo recompute H from the contract alone (F-I8), and it is what the production sources do: each new field set is a new type whose signed fields are named in order in its specification, and the old types stay valid beside it (E5 to E7).

**The option that came closest: (a), 3.55.** It trails by 0.95, and no change of three cells puts it first. It would lead if thinness weighed above 0.590, or if four cells moved together: A's criterion 2 raised to 3 (as it would be if F-I8's readers were held to read the public `spec/`) and its criterion 1 to 5 (a list in code held as safe as one in the contract), with B lowered by one on both. Option (c) is strongest only on coverage by construction, and needs that criterion above 0.673; its rule would bring back S5's finding 1, the covered fields read from the code's current fields.

**Machinery, not rules (WP30 R-3).** The covered list is the base's machinery: it belongs to the envelope, which the ledger slot cannot alter (C-P4 (Version 0.3), C-P4.4). No sequencing rule is touched.

**Physical choices.** WP30's scope assigns none to this study; the byte form's physical rules were answered by S5 and are not reopened.

**Bearing on 6.5 and 6.6.** Under (b), 6.5's option (c) would add a second named list per version, the fields the id covers, with no new rule; 6.5's (a) or (b) and any answer to 6.6 leave the list as it is. The design loop (WP30-U3) writes the text of all three into the one clause.

**The ACE's call:** (b), recorded in WP30-decisions.md at 09:19.

### Findings

1. **Option (c)'s wording leaves out the id (the contract incomplete on one point, for U3 if (c) is chosen).** Request 6's (c) says every field of the envelope "but the hash itself"; the id is derived from H (`spec/functional/base.py::entry`), so it cannot be under H. The rule would read "but the id and the hash", as `entry`'s docstring already words it.
2. **C-B3's table and the code's fields differ (for U3's text, whichever option).** The table names a time and a schema version; `Envelope` holds the index `n` as the base's time (spec 2.4) and `schema`, and the custodian's clock time is a covered extension in `TimedEnvelope`. A list in the contract, as (b) writes, must name `n` and say how a covered extension joins a version's list; under (a) the gap stays unstated; under (c) it is the ambiguity of criterion 2.

## Losing options and what would reopen them

- **A, option (a), the code's list.** Reopen if thinness weighs above 0.590, or if the readers F-I8 serves are agreed to read the public `spec/` rather than the contract, which raises A's criterion 2; with A's criterion 1 also at 5 and B lowered on both, A leads (Robustness, four cells).
- **C, option (c), every field but the hash.** Reopen if coverage by construction weighs above 0.673, or if the envelope is frozen so that no field is ever added (then criterion 1's per-field marks are never needed, and the rule is the list); its wording would first need finding 1's fix.

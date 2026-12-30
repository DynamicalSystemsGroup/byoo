# Request 5: the ledger and the logs

| | |
|---|---|
| **Batch** | 5 |
| **Contract area** | the ledger and the logs (C-P4, C-B3) |
| **Sitting** | the second, with requests 2, 3 and 4 |
| **Settles** | Q7, X6, F5 (two questions, 5.1 and 5.2) |

**How to read it.** Each question has one answer: choose one lettered option. Each option is a plain statement of what the base and a game would do, and none is preferred. Where today's behaviour is coherent, one option keeps it and states it in the contract; the options are listed with today's behaviour first and then by how much changes. The evidence is a pinned test that shows today's behaviour, or, for F5, the research record's row and the symbol it names. Under each question, the last label says what a ruling would edit, so that you need not open the records. One Mission 2 title uses a word in another sense. C-B3 is titled *Log store, with the event schema*: its *log* is one store of every event the base makes, ledger entries among them, with a chain over it, whereas the glossary keeps two things apart: the *ledger* is the record of the realisation, which a game fills as a slot (C-P4 is that slot), and the *logs* are the custodian's detailed record of every session and call, which are neither a slot nor a hookup. Question 5.1 is about the ledger's entries and question 5.2 about the logs; where a C-B3 clause is cited it is cited as the Mission 2 text.

### 5.1 What the ledger lets a reader check across entries

**Items.** Q7, X6

**Contract.** C-P4 (Version 0.2) (C-P4.1, what the ledger records; C-P4.4, the ledger slot cannot alter the envelope); C-B3 (Version 0.4) (the envelope; C-B3.8, the link to a predecessor; C-B3.9, verify); `spec/functional/base.py::entry`, `spec/functional/base.py::intact`, `spec/logical/declarations.py::LogRule`.

**Question.** Must a game's ledger let a reader check that its entries are complete and in order, and not only that each one is unaltered?

**Evidence.**
- `tests/contract_examples/test_contract_tender.py::test_q7_an_altered_payload_or_envelope_is_detected`: an entry whose payload or envelope is changed no longer matches its hash, so an alteration of one entry is detected.
- `tests/contract_examples/test_contract_tender.py::test_q7_an_altered_entry_made_again_whole_is_not_detected`: an entry made again whole from altered content carries its own new hash, so the ledger with a false award passes.
- `tests/contract_examples/test_contract_tender.py::test_q7_a_dropped_entry_leaves_the_rest_intact_and_shows_no_gap`: with any entry dropped the rest are intact and nothing shows a gap, since the resolution index skips where a move wrote no entry.
- `tests/contract_examples/test_contract_tender.py::test_q7_a_reordered_entry_leaves_every_entry_intact`: entries in any order are each intact.
- `tests/contract_examples/test_contract_tender.py::test_q7_a_repeated_entry_is_intact_and_has_the_same_id_as_the_first`: an entry repeated is intact and has the same id as the first, so a repeat is not told from the original.
- `tests/contract_examples/test_contract_tender.py::test_q7_no_entry_and_no_log_rule_names_a_predecessor`: no envelope field and no log rule names a predecessor, and `intact` takes one entry, so no check over several is possible.

**Options.** Today's behaviour first, then by how much changes.
- (a) The ledger proves each entry unaltered by its hash, and the contract says that completeness and order are not claimed: a game that needs them keeps a counter in its own payload through a log rule.
- (b) Each entry carries a sequence number for its case in the envelope, and a check over a list of entries says whether the numbers are consecutive, so that a dropped, repeated or reordered entry is shown.
- (c) Each entry carries its predecessor's hash in the envelope, and a check over a list of entries says whether each links to the one before, so that a dropped, repeated, reordered or remade entry is shown, except a remade last entry.
- (d) As (c), and the custodian holds the hash of the latest entry outside the ledger, so that a remade last entry is shown as well.

**What a ruling changes.**
- (a) C-B3.8 and C-B3.9 are reworded so that the link is not claimed for the ledger, and C-P4 says that integrity is per entry; `entry`, `intact` and `LogRule` are unchanged; the six pins stay pins of a stated rule; the glossary is unchanged; it bears on 5.2.
- (b) C-B3's envelope table gains the number and C-P4.4 says it is the base's; `Envelope` gains a field, `entry` sets it and a new function checks a list; the dropped, reordered, repeated and no-predecessor pins turn into checks, and the remade pin stays a pin of a limit; the glossary is unchanged; it bears on 5.2.
- (c) C-B3's envelope table gains the predecessor's hash and C-B3.8 and C-B3.9 move from the store to the entry; `Envelope` and `entry` change and a new function checks a list; the dropped, reordered, repeated and no-predecessor pins turn, and the remade pin turns for every entry but the last; the glossary is unchanged; it bears on 5.2.
- (d) The edits of (c), and C-B3 and C-P4 gain the held hash as the custodian's to keep; the same pins turn and the remade pin turns for every entry; the glossary's *custodian* entry may gain it; it bears on 5.2.

### 5.2 The logs' interface

**Items.** F5

**Contract.** C-B3 (Version 0.4) (the store interface and C-B3.7 to C-B3.13, which treat the base as holding a store); C-P4 (Version 0.2) (C-P4.6, the ledger slot only writes); `spec/logical/components.py::Custodian`, `spec/functional/byoo.py`.

**Question.** Must the base's side of the logs be a store that the custodian binds and that keeps every event whole, or a stream of records with no store of the base's?

**Evidence.**
- `notes/mission-3/research/README.md`, the F5 row: the specification binds a persistence through `Custodian.persist` to a store that keeps every event whole, so the logs still read as a store the custodian binds, while the glossary keeps the logs neither a slot nor a hookup and the mission has the base keep no log store; it is unclear whether the binding is the logs' interface or the ledger's. The symbols are `spec/logical/components.py::Custodian` and the persistence and ledger pipeline rows of `spec/functional/byoo.py`. No example needed it and no test pins it.

**Options.** Today's behaviour first, then by how much changes. Today the custodian is given two bindings, a persistence that takes every event whole and a pipeline that takes the ledger's payloads.
- (a) Both bindings stay, the persistence being the logs' interface and the pipeline the ledger's, and the contract says that each store is the custodian's and that the base keeps none of its own.
- (b) The logs' interface is a stream: the base writes each event as a record, with its envelope and hash, to the custodian's tooling, and the contract has no store interface for the logs; the ledger keeps its pipeline.
- (c) The base has no logs interface beyond one bounded line for each call, the custodian's tooling takes the rest of its record from the calls, the persistence binding is dropped, and the ledger keeps its pipeline.

**What a ruling changes.**
- (a) C-B3's text on the store interface says that the custodian supplies the store and the base keeps none; `Custodian` and `spec/functional/byoo.py` are unchanged; no pin exists to turn, and a test with an emulated log sink is written; the glossary is unchanged; it bears on 5.1.
- (b) C-B3's store interface and C-B3.6 to C-B3.13 move out of the base's contract to the custodian's tooling, and C-B3 keeps the envelope; `Custodian.persist` becomes the stream's writer and the persistence row of `spec/functional/byoo.py` changes; no pin turns; the glossary is unchanged; it bears on 5.1, since the link of C-B3.8 moves with the store.
- (c) C-B3 loses its logs part and keeps the envelope and the ledger's pipeline; `Custodian.persist` and the persistence row of `spec/functional/byoo.py` are removed; no pin turns; the glossary is unchanged; it bears on 5.1.

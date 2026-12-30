# Request 3: the playbooks

| | |
|---|---|
| **Batch** | 3 of 5 |
| **Contract area** | Playbooks: a new playbook contract and the listing's guidance (C-B5.3) |
| **Sitting** | The second, with batches 2, 4 and 5; its key bears on question 1.4 of the first sitting |
| **Settles** | Q9 (3.1) |

**How to read it.** The question has one answer, chosen from lettered options, ordered from the fewest names in the key to the most; that order is not a ranking. The evidence is a test that plays a small example game against the contracts as they stand and pins what happens today, and the last part says, for each option, what a ruling would edit and which pin would turn into a check of the new behaviour. Nothing here changes a contract: each is cited by its id and Version, and the specification by path and symbol. Today the specification has no playbook declaration at all, so no option keeps a behaviour; each option adds a playbook slot with a new contract, and they differ only in the key. In each, the playbook's content stays as the glossary has it, text that a game brings and the base hands over without reading, and the playbook advises and never changes what is admissible or permissible. Mission 2 uses *guidance* in another sense: in C-P2.5 it is the strength a rule carries, from MUST to MAY, and C-B5.3's listing returns that and the state check's result, with no playbook text.

### 3.1 What keys a playbook

**Items.** Q9

**Contract.** None for playbooks: no playbook contract exists, so a contract for them would be new; C-B5 (Version 0.3) (C-B5.3: the listing is a question, not an act, and returns each action the actor's roles hold in every running case with its guidance and the state check's result); `spec/logical/declarations.py::GameDeclaration`, `spec/logical/listing.py`, `spec/logical/components.py::Row`.

**Question.** What must a playbook be keyed by, so that the listing returns it to a player in a given situation?

**Evidence.**
- `tests/contract_examples/test_contract_review_desk.py::test_q9_the_specification_has_no_place_to_declare_guidance_and_the_listing_carries_none` shows that the declaration has no field for guidance and takes none, that the listing's rows carry none, and that the desk's guidance, kept in the example's own module by role and stage, is read by nothing.

**Options.**
- (a) The action: a playbook belongs to one action, and the listing returns it in every row for that action.
- (b) The role and the stage: a playbook belongs to a role at a stage, and the listing returns it in every row for a player holding that role on a case at that stage.
- (c) The role, the stage and the action: a playbook belongs to one action for a role at a stage, and the listing returns it in that row alone.
- (d) The role, the stage and a named condition of the state of play: a playbook belongs to a situation that the game names by a condition, and the listing returns it for a player holding the role on a case at the stage while the condition is met.

**What a ruling changes.**
- (a) A new playbook contract, Version 0.1, and C-B5.3's guidance separated from the playbook's; `GameDeclaration` gains the declaration, `Row` gains the text and `spec/logical/listing.py` fills it; the pin turns, since a place to declare a playbook then exists and the rows carry it; the glossary's *playbook* entry names the key; bears on 1.4: none.
- (b) The same edits with the role and stage as the key; the pin turns as in (a); the glossary's *playbook* entry names the key; bears on 1.4: the stage in the key then sits beside the stage a grant may name.
- (c) The same edits with the role, stage and action as the key; the pin turns as in (a); the glossary's *playbook* entry names the key; bears on 1.4 as (b) does.
- (d) The same edits with a condition in the key, and the new contract cites the rules' conditions; the pin turns as in (a); the glossary's *playbook* entry names the key and *situation* is cited with it; bears on 1.3: what the listing does for a condition that cannot be determined, and on 1.4 as (b) does.

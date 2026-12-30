# Request 3: the playbooks

| | |
|---|---|
| **Batch** | 3 of 5 |
| **Contract area** | Playbooks: a new playbook contract and the listing's guidance (C-B5.3) |
| **Sitting** | The second, with batches 2, 4 and 5; its key bears on question 1.4 as ruled (13:10), and option (d) also on 1.3 as ruled (13:10) |
| **Settles** | Q9 (3.1) |

**How to read it.** The question has one answer, chosen from lettered options, ordered from the fewest names in the key to the most; that order is not a ranking. The evidence is a test that plays a small example game against the contracts as they stand and pins what happens today, and the last part says, for each option, what a ruling would edit and which pin would turn into a check of the new behaviour. Nothing here changes a contract: each is cited by its id and Version, and the specification by path and symbol. No option keeps "no slot": `MISSION-3.md`'s R-4 makes playbooks an optional slot of a game, and R-5 has a query of the listing return the playbook's guidance where there is one. Today the specification has no playbook declaration, so each option adds a playbook slot with a new contract, and the options differ only in the key. Mission 2's *guidance* (terms.md; F-B15, F-B21) is the normative text each action carries, with its strength, and C-B5.3 already has the listing return each action's guidance; so today's contract puts per-action text in the listing, and only the specification lacks it; the glossary's *playbook* is guidance for a situation, not for one action, which is why the key is the question. The options assume that C-B5.3's guidance stays separate from a playbook; whether it stays separate or the playbook replaces it is part of what a ruling settles, and each ruling line says that C-B5.3 is edited to say which. The glossary says a playbook applies "once the state of play, role and stage have narrowed the choices", and the options are not limited to those three names.

### 3.1 What keys a playbook

**Items.** Q9

**Contract.** None for playbooks: no playbook contract exists, so a contract for them would be new; C-B5 (Version 0.3) (C-B5.3: the listing is a question, not an act, and returns each action the actor's roles hold in every running case with its guidance and the state check's result); `spec/logical/declarations.py::GameDeclaration`, `spec/logical/listing.py`, `spec/logical/components.py::Row`.

**Question.** What must a playbook be keyed by, so that the listing returns it to a player in a given situation?

**Evidence.**
- `tests/contract_examples/test_contract_review_desk.py::test_q9_the_specification_has_no_place_to_declare_guidance_and_the_listing_carries_none` shows that the declaration has no field for guidance and takes none, that the listing's rows carry none, and that the desk's guidance, kept in the example's own module by role and stage, is read by nothing.

**Options.** The glossary names the state of play, role and stage and gives no key: (d) uses all three and (b) uses role and stage; (a) and (c) are constructed for this request; the first mission keyed its guidance by record type, kind and topic.
- (a) The action: a playbook belongs to one action, and the listing returns it in every row for that action.
- (b) The role and the stage: a playbook belongs to a role at a stage, and the listing returns it in every row for a player holding that role on a case at that stage.
- (c) The role, the stage and the action: a playbook belongs to one action for a role at a stage, and the listing returns it in that row alone.
- (d) The role, the stage and a named condition of the state of play: a playbook belongs to a situation that the game names by a condition, and the listing returns it for a player holding the role on a case at the stage while the condition is met.

**What a ruling changes.**
- (a) A new playbook contract, Version 0.1, and C-B5.3 edited to say whether its per-action guidance stays separate from the playbook; `GameDeclaration` gains the declaration, `Row` gains the text and `spec/logical/listing.py` fills it; the pin turns, since a place to declare a playbook then exists and the rows carry it; the glossary's *playbook* entry names the key; bears on 1.4 as ruled (13:10): none.
- (b) The same edits with the role and stage as the key; the pin turns as in (a); the glossary's *playbook* entry names the key; bears on 1.4 as ruled (13:10): the role and the stage in the key then sit beside the role and the stage a grant may name, either of which a grant may leave off.
- (c) The same edits with the role, stage and action as the key; the pin turns as in (a); the glossary's *playbook* entry names the key; bears on 1.4 as ruled (13:10), as (b) does.
- (d) The same edits with a condition in the key, and the new contract cites the rules' conditions; the pin turns as in (a); the glossary's *playbook* entry names the key and *situation* is cited with it; bears on 1.3 as ruled (13:10): the listing must decide what it returns to a player while the condition reads cannot be determined, and whether it shows a reason attached to that reading, since the ruling does not fix in the guard what to do on cannot be determined, which may belong to another part; and on 1.4 as ruled (13:10), as (b) does.

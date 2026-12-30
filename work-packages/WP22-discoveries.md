# WP22: discoveries

Every discovery of the research sprint, one row each, kept by the PM from the units' reports (the ACE's call of 29 Dec 2026, 20:16, `WP22-decisions.md`). The last unit writes the index's three tables from this file and assigns ids. Kinds: fault (a contract fault), reuse (a changed reuse decision), question (a new question no item answers). Times are New York.

Count so far: 3 (fault 2, reuse 0, question 1), from U1, subject to its review.

| Kind | Name | Date | Item | Evidence | Proposed home | Unit |
|---|---|---|---|---|---|---|
| fault | guard conditions may be undetermined | 2026-12-29 | rules | `spec/logical/declarations.py` (`Condition.fn` returns True, False or None) and `spec/logical/components.py` (`state_check`) against the glossary (only *coupling* carries three values) and `notes/mission-3/code-inventory.md` section 9 item 2; precedents: FEEL, XACML Indeterminate, Rego undefined | phase 3 (the contract should say whether a rule's condition may be undetermined and what follows); phase 2 can press it | U1 |
| fault | a grant names a stage, so permission reads the state | 2026-12-29 | roles | `spec/logical/declarations.py` (`Roles.grants` is role, action, stage) and `spec/logical/components.py` (`role_check`) against the glossary (admissibility reads the state; permissibility reads who moves) and RS7 item 2 | phase 3 (does permission vary by stage, or does the rules slot alone hold the stage) | U1 |
| question | the world model's laws of motion have no owner in the contract | 2026-12-29 | world model | glossary (*laws of motion* belong to the world model) against `spec/logical/declarations.py` (`Action.values`, `Action.wr`, `GameDeclaration.tau` sit with the actions) and the inventory row for `domain/registry.py` | phase 3 (which slot holds how facts change); phase 2 presses it with a world that changes on its own | U1 |

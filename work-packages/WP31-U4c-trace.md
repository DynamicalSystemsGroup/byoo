# WP31-U4c: trace of the unknown mark at the source

Defect 1 of WP31-U4b, first part: an absent record read through the declared reads is given as `spec/`'s one mark of an unknown fact, not as None with token 0 (C-P2.6). Basis: the ACE's call of Thu 31 Dec 2026, 15:22 in `work-packages/WP31-decisions.md` (the split, the mark's form, absence read on purpose), with the rows of 11:44 (an unknown fact) and 15:00 (every unknown fact goes to its coupling). Contracts: C-P2.6, C-K2.3, C-K7.3. Built Thu 31 Dec 2026, 15:24 to 15:29.

| Change | Where | Basis |
|---|---|---|
| `UnknownFact`, a small frozen type carrying its reason, with a docstring tied to C-P2.6: the one value-level mark of an unknown fact | `spec/functional/base.py` | 15:22 (1), the ACE's call on PM14's (a) |
| `with_declared_reads` gives an absent record as `UnknownFact("an unknown fact: no record of '<fact>'")` with token 0, never None; its docstring says so | `spec/logical/declarations.py` | C-P2.6; 15:22 (1) |
| `_read_value` reads the mark as cannot be determined with the mark's reason, a shape declared or not; the test of "token 0 and None" goes | `spec/logical/components.py` | 15:22 (1); C-K2.3 |
| The state check's stale comment (the sensor's None fixed in a follow-up) goes; it reads the mark through `_read_value` | `spec/logical/components.py` | 15:22 (1) |
| The shape test's assert of the absent quota: the mark with token 0, not None with token 0 | `tests/contract_examples/test_contract_shapes.py` | C-P2.6; 15:22 (1) |
| The coupling test's absent-record fixture: `Read(UnknownFact(...), 0, ...)`, not `Read(None, 0, ...)` | `tests/contract_examples/test_contract_couplings.py` | C-K7.3; 15:00 |
| A new test at the source, coupled and uncoupled, a shape declared and not: the declared reads give the mark with token 0, and the guard is cannot be determined with the mark's reason; a coupled guard's coupling is given it as cannot be determined with the reason, and its answer is the guard's | `tests/contract_examples/test_contract_couplings.py` | C-P2.6, C-K2.3, C-K7.3; 15:22 (1) |
| After the merge of WP31-U4b's fix round (`b5db572c3`), its new test's absent-record fixture: `Read(UnknownFact(...), 0, ...)`, not `Read(None, 0, ...)`, as the other fixture (15:34) | `tests/contract_examples/test_contract_couplings.py` | C-P2.6; 15:22 (1) |
| The examples' anchors into `spec/functional/base.py` and `spec/logical/components.py` follow the lines this unit moved, each still on the same source line (15:34) | `notes/mission-3/examples/` | the anchors check |

## For his design review

| Reading | Note |
|---|---|
| The ACE's reading (2), 15:22: a condition that reads absence on purpose (traceability's absent evidence read as empty; eligibility's test for no change) keeps its verdict by testing for the mark by name. A system of record that answers that it holds no record can be knowledge the game interprets, not an unknown. Absence that no condition tests for reads as cannot be determined, as C-P2.6 says. | Applied in WP31-U4d, to the three Mission 2 example sensors under `spec/functional/examples/`; not built in this unit. As the state check stands, `_read_value` reads the mark as cannot be determined before a condition's function runs (the per-fact loop, `_Prior`, `_facts`), so in the logical layer no condition can test for it by name; U4d needs the ACE's call on how (2) is built there. |

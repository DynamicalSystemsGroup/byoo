# Matrix fragment: WP35-C8d

- **Unit:** C8d: four crashes S2's fresh review reproduced, fixed under the ACE's call of 09:55 (a crash where a rejection belongs is fixed, whoever can reach it). Each block FinalizeBlock raised on is now rejected at ProcessProposal, and the two a client can send are refused at CheckTx too. The test is `tests/test_c8d.py`, one case per crash; no sequence is run, since none sends such a block.
- **O-18 to O-20 have no rows in `WP35-findings.md` on this branch** (S2's writer adds them); they are recorded here alone.
- **Not done here:** the brief's optional widening of C8b's `_valued`, whose except misses OverflowError (a gauge of `10**400` in an attachment, which only a second validator could send); it did not fit the unit's cap and goes to a new unit.

| Clause | What the calls show | Reached by | Status |
|---|---|---|---|
| C-B5.29, C-B3.8 (the record's form) | O-6: a refusal record naming NaN, signed under the key, is forged at `attested`, whose record lists hold strings; before, ProcessProposal accepted it and `_link` raised ValueError | `test_a_block_finalize_raised_on_is_rejected_first[O-6]` | passes |
| C-B1.4 (the records read since the cursor) | O-18: an attachment whose keys are not strings is rejected; before, FinalizeBlock's `sorted` raised TypeError | `[O-18]` | passes |
| C-B5.34 (each request's observation at its own index) | O-19: an attachment with another item between it and its request is rejected; before, M7f's check raised AttributeError | the two `unreachable` and `regrowth` cases | passes |
| C-B5.29 (a signal checked at entry; the outside change is the rig's stand-in for one) | O-20: an outside change whose value is not `{case: {fact: value}}` is refused at CheckTx (code 1) and rejected at ProcessProposal; before, FinalizeBlock raised AttributeError | `[O-20]` | passes |

**Counts:** 4 pass, 0 differs, 0 cannot run.

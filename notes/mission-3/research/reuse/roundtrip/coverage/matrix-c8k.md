# Matrix fragment: WP35-C8k

- **Unit:** C8k: O-29 fixed, and the rig's file with held lines made one of the property test's applications, as C8i left them. The test is two new cases in `tests/test_c8f.py`; the property test is `tests/test_c8e.py`, seed 35, 500 cases. No sequence is run, since none sends such an item.
- **The fix, in `c5.py`:** `_formless` also flags a receipt whose `case` is not text or none. CheckTx refuses it (code 1, "no transaction of a known form"), and ProcessProposal rejects a block that holds it, with or without the clock item. A new `_forged_tx` adds `_formless` to the carrier's check, so PrepareProposal leaves out such an item, an outside change of no form (O-20) included.
- **The paths checked:** on `C5App` and on `C5App` with the clock item: a client's item (CheckTx, then PrepareProposal) and a second validator's raw block (ProcessProposal), each followed by a request. On `Worked` (route choice and stock gauging) nothing raises: WP33's application files every receipt on its one case and reads no receipt case, so it admits such a receipt as before. A receipt's `key` as an object, a list or a huge number raises on neither, since it is only compared.
- **The property test:** a sixth application, the carrier on a rig file that starts with two lines that are not records and one refusal record held. It is not opened first, so its held record is carried in each block the proposer makes.

| Clause | What the calls show | Reached by | Status |
|---|---|---|---|
| C-B5.6 (the case a plain value), C-B5.29 (a signal checked at entry) | O-29: a receipt whose case is `[1]`, then a request, on `C5App`: refused at CheckTx (code 1), left out at PrepareProposal, rejected at ProcessProposal. Before, TypeError (unhashable) in the base's `settle` at FinalizeBlock | `test_a_malformed_item_is_refused_and_dropped_not_raised[O-29 receipt's case]` | passes |
| C-B5.6, C-B5.29 | O-29 on the clock application, a case of `{"a": 1}`: the same. Before, it was proposed | `[O-29 on the clock]` | passes |
| C-B5.29 (a refusal record is not lost), O-4's file | the rig's held lines in the property test: no raise, the held record carried | `test_every_malformed_item_is_refused_or_dropped_never_raised` | passes |

**Counts:** 3 pass, 0 differs, 0 cannot run.

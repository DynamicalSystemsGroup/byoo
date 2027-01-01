# Matrix fragment: WP35-C8f

- **Unit:** C8f: the five crashes C8e's property test found (O-22 to O-26) fixed, and the property test's xfail marker removed; it passes at seed 35, 500 cases. The test is `tests/test_c8f.py`, one case per crash form; no sequence is run, since none sends such an item.
- **The fixes, all in `carrier.py`:** `attested` holds a signed request to an `actor` that is text and `roles` that are a list of text (both present), so such a request is forged at CheckTx, left out at PrepareProposal and rejected at ProcessProposal; `_forged_tx` also holds its `case` to text or none, so CheckTx leaves the case to intake (the review round). `item` reads a TypeError from WP33's decode as no form, `Carrier.check_tx` refuses an item that decode cannot read (code 1), and `tagged_only` leaves out an item of no form. WP33's files are not edited.
- **The halt (O-21):** no bound on an attachment's stamp was added at ProcessProposal: it is not contract-true (the trade is O-21's row in `WP35-findings.md`).

| Clause | What the calls show | Reached by | Status |
|---|---|---|---|
| C-B5.29 (a signal checked at entry; one that fails refused) | O-22: a receipt whose `says` is a list is refused at CheckTx (code 1), left out and rejected; before, TypeError in WP33's decode | `test_a_malformed_item_is_refused_and_dropped_not_raised[O-22 says]` | passes |
| C-B5.2, C-B5.29 (the request waits with its actor and roles) | O-23, O-24: a signed request whose roles are not a list, or with no actor or roles, is forged; before, TypeError in `_identify` and KeyError in `carry` at FinalizeBlock | `[O-23 roles]`, `[O-24 actor gone]`, `[O-24 roles gone]` | passes |
| C-B5.2 (the actor carried) | O-25: a signed request whose actor is not text is forged on `Worked`; before, TypeError in WP33's actuation event at PrepareProposal's copy | `[O-25 actor]` | passes |
| C-B5.6 (the case a plain value), C-B5.29 | O-26: a request whose case is an object is left out at PrepareProposal and rejected at ProcessProposal (`_forged_tx`); at CheckTx it is intake's, code 2 "malformed draft", its refusal record held, as before C8f (the review's F1); before, TypeError in harbour's game code at FinalizeBlock | `[O-26 case]` | passes |
| C-B5.2 (the roles carried) | O-23: a signed request whose roles are not text (`[[1]]`) is forged on tender, a game that reads roles; without `attested`'s roles-of-text line it raised TypeError at FinalizeBlock | `[O-23 roles of text]` | passes |
| C-B5.29 (a refusal record is not lost), O-4's file | O-27: rig-file lines that are not objects, and one with no nonce, are not held, and PrepareProposal and FinalizeBlock run past them; before, TypeError in `carrying` | `test_held_lines_not_records_are_left_out_not_raised_on` | passes |
| C-B5.29, C-B5.6 (the class) | the property test, seed 35, 500 cases, passes with no marker | `test_every_malformed_item_is_refused_or_dropped_never_raised` | passes |

**Counts:** 7 pass, 0 differs, 0 cannot run.

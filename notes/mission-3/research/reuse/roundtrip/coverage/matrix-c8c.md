# Matrix fragment: WP35-C8c

- **Unit:** C8c: O-12 fixed (S2's pick, under the ACE's call of 09:24). `Carrier.tagged_only` now checks the tag before `_past`, as `peeled` and `carrying` already do, so a pooled request whose `until` is not an int is left out of PrepareProposal's request, not raised on. The test is `tests/test_c8c.py`; no sequence is run, since no sequence sends such a request.
- **FinalizeBlock's `_past`, unchanged:** it runs only on committed blocks, each accepted by ProcessProposal's `peeled`, which rejects a forged item (an `until` not an int fails `attested`) before `_past`; a replay re-runs the same blocks. The in-process stand-in (`in_process`) calls no ProcessProposal; its items come through CheckTx or PrepareProposal, which check the tag first. A bool `until` passes `attested` (O-7) and is judged past, with no error.

| Clause | What the calls show | Reached by | Status |
|---|---|---|---|
| C-B5.2 (entry's tag), `profile.md` 2.5 (trigger 1) | a request tagged by the key holder whose `until` is text, none or a list is left out of the proposal as forged, and one whose `until` is a bool as past; before the fix the first raised TypeError in `_past` | `test_a_pooled_request_with_an_instant_not_an_int_is_left_out_not_raised_on` | passes |

**Counts:** 1 pass, 0 differs, 0 cannot run.

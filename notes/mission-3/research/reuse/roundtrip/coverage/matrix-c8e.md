# Matrix fragment: WP35-C8e

- **Unit:** C8e, under the ACE's call widening it: `_valued`'s overflow fixed, and one property test over every decode path, to close the class of malformed-input crashes rather than one more instance. The fixes it finds go to C8f; the test is marked xfail, strict, until then.
- **The overflow:** C8b's `_valued` now reads any failure of the engine's write values as none, as `ex.supplied` reads a code failure (`tests/test_c8d.py`, the last test). Through a block, FinalizeBlock's own resolution refuses a harvest over a gauge of `10**400` first (code failure), so the test is at `_valued`, as the fresh review's probe was.
- **The property** (`tests/test_c8e.py`): stdlib `random`, seed 35, 500 cases, each on a fresh `C5App` (with and without the clock item) or `Worked`. Each case is one to three items: each form's valid item, some made malformed in one place (a wrong type, NaN or inf, a huge int, nesting, a key dropped or added), some reordered; requests and records signed under the key, so the tag is not what refuses them; a request after its attachment. A client's items go through CheckTx, then PrepareProposal's filters, then ProcessProposal and FinalizeBlock on the proposer's block; the same items as a second validator's block go through ProcessProposal and, if accepted, FinalizeBlock. A failure names the seed and case.

| Clause | What the calls show | Reached by | Status |
|---|---|---|---|
| C-B5.34, C-B1.15 (the values an actuation carries) | a gauge no float holds gives write values of none, not OverflowError | `test_write_values_that_overflow_are_carried_as_none` | passes |
| C-B5.29 (checked at entry; a failure refused), C-B5.6 (plain values) | at seed 35, cases 231 and 290 raise; over 40 seeds of 500 cases, the five crashes below | `test_every_malformed_item_is_refused_or_dropped_never_raised` | xfail, strict; C8f |

**The crashes, for C8f** (`KEY` is the run's key; each request otherwise the test's valid one):

1. A receipt whose `says` is a list or an object: TypeError (unhashable) in WP33's `fishery_app.decode`, through `carrier.item`, at CheckTx and ProcessProposal on `C5App` and `Worked`. **A client reaches it.** `C5App(harbour.GAME).check_tx(RequestCheckTx(tx=b'{"receipt": {"key": 0, "says": []}}'))`.
2. A signed request whose `roles` is not a list (none, an int, true): TypeError in `Carrier._identify` (`tuple(roles)`) at FinalizeBlock, and in `Worked`'s PrepareProposal copy. The key holder alone reaches it.
3. A signed request with no `actor` or no `roles`: KeyError in `Carrier.carry` at FinalizeBlock. The key holder alone.
4. A signed request whose `actor` is not a string: TypeError in WP33's `worker_app` event attribute, in `Worked`'s PrepareProposal copy and FinalizeBlock. The key holder alone.
5. A signed request whose `case` is a list or an object: TypeError (unhashable) in harbour's game code at FinalizeBlock on `C5App`. CheckTx refuses it (code 2), so only a second validator's block carrying the key's tag reaches it.

**Also found, a halt, not a raise:** an attachment whose `stamp` is a huge negative int (`-10**400`, or any far below n) makes stock gauging's `carried` (`sequences/stock_gauging.py`, and `tests/contract_examples/stock_gauging.py`) loop once for each resolution between the stamp and n, so FinalizeBlock does not return; a client reaches it on the one-validator rig, with a `record` request carrying a large negative stamp and then a harvest (C8f's review), and so does a second validator's block. The property test does not cover it (it plays no stock gauging, and bounds no time). Reproduced in process: calls 0 to 3 of `stock_gauging.readings` played, with receipts, then the harvest's block with its `stamp` record set to `-10**400` and `changed` naming it; interrupted after more than a minute inside `carried`.

**Counts:** 1 pass, 1 xfail (five crashes), 0 cannot run.

# Matrix fragment: WP35-C7e

- **Unit:** C7e, the domain of entry's tag, from an automated security review of the merged C7c code. Built on `WP35-C7h` (C7d, C7f, C7g and C7h). Both items of the brief are built. (1) Entry's HMAC now covers the item's kind as well as its value: it is taken over the kind, a zero byte and the canonical value (`_canonical(kind, value)`), and checked against the kind the transaction names. So the calls are `tagged_as(key, "request", ...)` at `Entry`, `tagged_as(key, "refusal", ...)` for the records, `signed(key, "refusal", ...)` when a held record is tagged again, and `attested(key, kind, value)` in `forged`. M7a's entry gate tags in the same form: `proofs/credentials_app.py`'s `_canonical` now puts `request` and a zero byte before the value. That module tags and checks only requests, so its `Intake` (used by `c6.entry_gate` and `c6.entered`) and its `Verified` agree with the carrier. (2) `attested` also requires a refusal record to have exactly M3's fields, each of its type (`RECORD`: `r`, `check`, `kinds`, `names`, `case`, `arrived`, `source`, `nonce`, `until`, `tag`; the types compared exactly, so a `bool` is not an `int`). `forged` calls it, so `CheckTx`, `peeled` (ProcessProposal) and the proposal's filters all refuse a malformed record before FinalizeBlock.
- **The gap, as it stood:** a tagged request copied from the pool into `{"refusal": value}` verified, because the tag covered the value alone. `CheckTx` passed it (code 0). When it was finalized, its nonce was spent as a record's, and `_link` raised `KeyError: 'check'` on the missing field. A probe on the code before this unit showed both, 09:40:52.
- **Command:** `uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 pytest notes/mission-3/research/reuse/roundtrip/coverage/tests/test_c7c.py`; the proofs add `--with websockets==17.4`.
- **Runs:** Fri 01 Jan 2027: the probe at 09:40:52; the test first at 09:46:38; the sequences 09:48:06 to 09:49:22; the coverage and round-trip tests 09:47:41 to 09:49:22; the proofs 09:47:41 to 09:52:45. All on CometBFT v0.38.17 with one validator on 127.0.0.1, each node started and stopped by its own PID.

## The summary lines that moved

No summary line moved. Rerun and kept their lines: `c5.py harbour.cases` in both forms, and `c5.py harbour.jobs` ("as it stands" DIFFER, DIFFER, DIFFER, the F-7 instance matrix-c7 records; on the clock item same, same, same); `c6.py replay gating.index` (first run and replay at the same app hash, `2153189bdbfd0856`, which differs from run to run, as in matrix-c7d). `c6.py entry gating.entry`, M7a's entry gate through the node with the new form: 7 calls, 6 differ, all 6 the known spec/ gap (F-4), and no credential in the node's files. On the honest path every item is tagged as its own kind with M3's fields, so neither change alters a line.

## The rows

| Clause | What the calls show | Reached by | Status |
|---|---|---|---|
| C-B5.2 (identity bound to entry by a keyed tag), across kinds | cy's request, tagged by entry, sent again as `{"refusal": value}`: refused at `CheckTx`, code 5, `not from intake`, and its nonce is not spent. The real request sent after it passes `CheckTx` and commits (code 0) | `tests/test_c7c.py::test_a_request_resent_as_a_record_or_a_malformed_record_is_refused_and_the_request_commits`, through the node | passes |
| C-B5.29 and C-B3.8 (the record's form; one refusal, one entry), malformed records | a record one field short (`names`) and one with an extra field (`x`), each tagged as a refusal under the live key: each refused at `CheckTx`, code 5, `not from intake`. A block holding them is rejected by `peeled` | the same test | passes |
| C-B5.2, M7a's entry gate | `Intake`'s tag, in the new form, is accepted by the carrier; with `Intake`'s old form, the carrier refuses a request it tagged (`test_c6.py::test_entry_refuses_identification_before_the_node_and_the_node_refuses_the_form` failed, 09:47:31) | `tests/test_c6.py`; `c6.py entry gating.entry` | passes |

**Notes.** A malformed record is refused with the log of an untagged item, `not from intake`, not with a new log: the brief names none, and a tag over the wrong form is not intake's form. A resent nonce still takes `resent` where the item's nonce is a string the blocks hold. `CheckTx` now checks the nonce's type before looking it up, so a malformed item whose nonce cannot be hashed gets `not from intake` and no longer raises.

**Open (an observation for WP35-findings, not built):** `peeled` builds the set of a proposal's nonces before it checks each item's tag. A proposal holding an item whose nonce cannot be hashed (a list, say) raises `TypeError` in ProcessProposal instead of rejecting. This was already so before the unit. It is reached only through another proposer's block: with one validator, the proposer's own PrepareProposal filters such an item out through `forged`, and `CheckTx` refuses it first. The fix moves the tag and instant check ahead of the nonces and returns early, about four lines. It was left out to stay within the 60-line stop.

## The runs pasted

```text
probe on the code before this unit (09:40:52)
record copy: 0   (CheckTx passed a request copied as a record)
KeyError: 'check'   (FinalizeBlock, in _link)
$ pytest coverage/tests/test_c7c.py::test_a_request_resent_as_a_record_... -q   (the code before, 09:46:38)
E       TypeError: signed() takes 2 positional arguments but 3 were given
$ pytest coverage/tests/test_c6.py -q   (Intake's old form, the carrier's new, 09:47:31)
FAILED test_entry_refuses_identification_before_the_node_and_the_node_refuses_the_form
$ pytest coverage/tests/test_c7c.py test_c7d.py test_c7g.py test_c7f.py test_c6.py test_c7b.py -q   (after, 09:46:39)
26 passed in 46.13s
$ pytest roundtrip/coverage/tests roundtrip/tests -q   (09:47:41)
159 passed in 99.78s (0:01:39)
$ pytest mitigations/proofs roundtrip/tests/test_app.py test_gaps.py test_worker.py -q   (09:47:41)
67 passed in 302.84s (0:05:02)
$ c5.py harbour.cases   (both forms)
10 calls, 2 differ (2 the known spec/ gap, F-4)
  results, app hash, node running: same, same, same
$ c5.py harbour.jobs
6 calls, 0 differ
  as it stands: results, app hash, node running: DIFFER, DIFFER, DIFFER   (F-7, as matrix-c7)
  on the clock item: same, same, same
$ c6.py replay gating.index
13 calls, 7 differ (7 the known spec/ gap, F-4)
  first run app hash 2153189bdbfd0856, 13 results, 9 ledger entries, the last d09b8121dfc1f531
  replay    app hash 2153189bdbfd0856, 13 results, 9 ledger entries, the last d09b8121dfc1f531
  results, ledger, app hash: same, same, same
$ c6.py entry gating.entry
7 calls, 6 differ (6 the known spec/ gap, F-4)
  tok-cy, tok-none, tok-down, tok-bo, tok-ana in the node's files: none
```

**Counts:** 4 sequences run (6 forms); no summary line moved. Of the rows, 3 pass; none differ. Left open: the observation above, for WP35-findings.

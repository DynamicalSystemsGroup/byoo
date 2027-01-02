# Credentials and the block store: G-R2

WP35's mitigation page for G-R2 (unit M7a; `work-packages/WP35-scope-of-work.md`, D-5, G3; R-5 to R-8, R-12), the gap M3 named and placed here under the standing rule of 02:22. Written on Fri 01 Jan 2027 from 03:07 (`TZ=America/New_York date`). The proof ran on WP33's harness, imported and not edited (section 5). No contract is edited (R-8). Every credential and key in the proof is a synthetic test value. The unit's trace is `work-packages/WP35-M7a-trace.md`.

## 1. The gap

**M3's statement** (`refusals.md`, sections 1 and 7, on branch `WP35-M3` until gate pm15-8 merges it). On CometBFT a request's bytes are kept in the block as they were sent. A request that carries its credential would put it in every replica's block store. WP33's requests carry none: its application fills in a fixed value, so the round trip never met the gap. M3 named three options (section 3 takes them up) and traded none.

**Clause by clause.**

| Clause | What it asks | How the node as WP33 drives it fails it |
|---|---|---|
| C-B4.4 | The base keeps no credential; the credential is never held after the call, nor appears in a refusal, event or log | A credential in the request is kept in three of the node's stores (the gap test, section 5): the block store, the consensus write-ahead log and the transaction index. It outlives the call for as long as the node's files do |
| C-B5.29 | The request is checked at entry by intake's form and by identification; "the credential is dropped there", and the request waits with its actor and roles | `CheckTx` cannot change a transaction's bytes (P-1), so the credential is still in the transaction that waits in the mempool and enters the block. Nothing is dropped |
| C-B5.2 | Every operation identifies the credential for that call; no identity, role assignment or session is kept between calls | Holds as a check, but only if the node can reach the authority at the right moment. A replay that verified again would ask the authority about old credentials, whose answer changes (expiry, revocation): the replay would then not rebuild the same state |
| C-B4.1 to C-B4.3 | Three replies from the authority, typed apart; the actor is issuer and subject together | WP33's application never asks an authority; the fishery's rig slot verifies every caller as the warden |
| C-B4.8 | Any authority swaps in; no credential form is assumed | Rules out any mitigation that depends on the credential's form |

## 2. The prior art

Each source was read on Fri 01 Jan 2027, between 03:07 and 03:10.

| # | Source | What it shows |
|---|---|---|
| P-1 | CometBFT v0.38.17, [`spec/abci/abci++_methods.md`](https://github.com/cometbft/cometbft/blob/v0.38.17/spec/abci/abci++_methods.md), `CheckTx`, `PrepareProposal`, `Commit` | `CheckTx` validates and returns a code; its response has no field for the transaction's bytes. `PrepareProposal` may reorder, remove or add transactions, but removing one from the proposal "will not remove `tx` from the mempool", and the page warns that changing transactions breaks a client's trace of its own. `retain_height` lets blocks below a height be removed, and the page warns that data removed by every node is lost for good |
| P-2 | CometBFT v0.38.17, [`config/toml.go`](https://github.com/cometbft/cometbft/blob/v0.38.17/config/toml.go), `[tx_index]`, `[mempool]`, `[consensus]` | The default indexer is `kv`, a key-value store of committed transactions. The mempool's write-ahead log is off by default. The consensus write-ahead log is always written |
| P-3 | Cosmos SDK v0.50.13, [`docs/docs/learn/advanced/01-transactions.md`](https://github.com/cosmos/cosmos-sdk/blob/v0.50.13/docs/docs/learn/advanced/01-transactions.md) | A transaction carries its signers' public keys and signatures inside the bytes that are broadcast and put in blocks. What the chain stores is verifiable by anyone and secret to no one: no bearer secret enters a block |
| P-4 | Envoy, [JWT authentication filter, `JwtProvider`](https://www.envoyproxy.io/docs/envoy/latest/api-v3/extensions/filters/http/jwt_authn/v3/config.proto) (latest docs, unpinned) | A gateway verifies the token and, by default, removes it from the request after a successful verification (`forward` false). It passes the verified claims on in headers (`claim_to_headers`, `forward_payload_header`). The service behind it sees the identity, never the token |
| P-5 | [RFC 6750](https://www.rfc-editor.org/rfc/rfc6750#section-5), section 5 | A bearer token works for whoever holds it. Disclosure and replay are its main threats, and the remedies are to keep it from unintended parties, to keep it out of logs and addresses, and to give it a short life. A short life also means a later re-verification fails |
| P-6 | OWASP, [Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html), "Data to exclude" | Access tokens, passwords and keys should be removed or transformed before anything is recorded |
| P-7 | byoo's own inputs: `../../design/sequencing.md`, E-2; `spec/physical/component_map.py`, `s-authority-state`; M3's `refusals.md`, section 4 | Entry drops the credential and the request waits with its actor and roles. The authority's stand-in is a file of verified claim sets keyed by the credential's digest, and the actor rides in `Who.subject` as `<iss>#<sub>`. A refusal at entry is written to the rig's file and carried by the next block |

**What they teach.** The engine keeps whatever enters a transaction, in more places than the block store (P-1, P-2), and it cannot strip a transaction in flight without breaking its own bookkeeping (P-1). Chains that must authenticate put only non-secret proof in blocks (P-3). Services that need a caller's identity but not the caller's secret get it from a gateway that verifies and forwards the claims (P-4). A bearer credential must be kept from every store (P-5, P-6), and its short life rules out verifying it again on replay (P-5).

## 3. The options

| Option | What it is | C-B4.4 | C-B5.29 (dropped at entry) | Replay from the blocks alone | C-B4.8 | Cost |
|---|---|---|---|---|---|---|
| (a) Identify beside the node (M3's (i)) | Entry asks the authority, drops the credential, and submits a transaction holding the actor, the roles and entry's tag. The node accepts only tagged requests and resolves each as the actor it carries | yes | yes, literally | yes: no authority, no key | yes | 142 lines in the proof (`proofs/credentials_app.py`); one rig key (G-C1) |
| (b) Strip in `PrepareProposal` (M3's (ii)) | The credential travels to the node, `CheckTx` verifies it, and the proposer replaces each request with a stripped copy | no: the original waits in the mempool, is gossiped to any peer and passes the RPC | no: dropped at the proposal, not at entry | yes, if the stripped copy carries the verified actor | yes | the mempool never removes the original (P-1), so the application must track and refuse originals on every recheck; clients lose their transaction's trace |
| (c) Carry it and prune (`retain_height`) | Blocks below a recent height are removed | no: the consensus log and the index keep copies (section 5), and the window before pruning remains | no | no: the blocks are gone; a replay needs a snapshot instead (L-2, M3's heads) | yes | loses replay from blocks and M3's rebuilt heads |
| (d) Encrypt it to the custodian | The block holds the credential encrypted to a custodian key | no: whoever holds the key can read every credential ever sent, so each is held after its call | no | yes, if the actor is also carried | yes | a key that unlocks all history |
| (e) A credential whose exposure is harmless (M3's (iii)) | A signature by the actor's own key over the request (P-3), or a one-use token | yes for a signature, as P-3 | yes | only by trusting the recorded result: keys rotate and tokens expire (P-5) | no: it fixes the credential's form, against C-B4.8 (his, R-15) | every authority must issue keys or one-use tokens |
| (f) Carry a digest of it | The block holds a hash of the credential | no: a low-entropy credential is recovered by guessing, and one digest links every call it made | no | as (a), if the actor is carried | yes | as (a), with a weaker guarantee |

(b) keeps the credential in flight through the node and adds a recheck loop to the mempool. (c) and (d) keep it, or a key to it, after the call. (e) is his and needed only if no gateway may stand beside the node. (f) keeps a function of it, as M3 refused for the refusal record.

**Chosen: (a).** It adopts the gateway pattern (P-4): verify at the edge, remove the credential, forward the verified identity. It follows the chain pattern (P-3): nothing secret enters a block. It needs no change to the engine and no new dependency: the tag is an HMAC from the standard library.

## 4. The mitigation: identification at entry, beside the node

**Entry** runs in the rig's own process beside the node, where the engine receives a call from the adapter. For each call (C-B4.4: "each call asks the authority anew"):

1. Intake's form, then identification (C-B5.7). The authority gives one of its three replies (C-B4.1). Not verified, or cannot be determined, refuses the call at once with its own type (C-B4.2). The credential is not passed to the node, and the refusal holds no credential. The refusal record is M3's: entry appends it to the rig's file and calls the wake, and the next block carries it (`refusals.md`, section 4). `CheckTx` no longer sees identification refusals.
2. A verified identity gives the actor (issuer and subject, `<iss>#<sub>`: C-B4.3) and the roles the declared mapping gives its claims (C-B4.5, C-B4.7). The credential is dropped here (C-B5.29).
3. Entry submits the request: the action, the case, the values and any identity (C-B5.26), the actor, the roles and entry's tag, an HMAC over the rest under the rig's intake key. Nothing else. No credential or digest of one.

**What enters the block:** that request, as submitted. It holds the call's identification result, never its credential.

**Who verifies what.** The authority verifies the credential, at entry, once per call. The node verifies the tag: `CheckTx` refuses an untagged or altered request with code 5, "not from intake", and `ProcessProposal` rejects a block that holds one. A request sent straight to the node's RPC, in WP33's form or with a forged actor or widened roles, goes no further. Resolution reads the carried actor and roles in place of asking the authority: this is "the request waits with its actor and roles" (C-B5.29; `../../design/sequencing.md`, E-2). `FinalizeBlock` may trust the carried actor because an untagged request can be committed only by bypassing `ProcessProposal`, which under one validator only the custodian who runs the node can do. Replay checks no tag, so a block store edited offline is caught only by the engine's own checks: each block's hash links to the next, and the replayed app hash must match the one the next stored block carries.

**What replay needs: the blocks alone.** `FinalizeBlock` checks no tag and asks no authority, so a replay needs neither the key nor the authority. It rebuilds the same state however the authority's answers or the key have changed since. The tag's check sits where the decision is made, at entry to the pool and to the block.

**Reads** (listing, case and rig state: C-B5.2) pass identification at entry in the same way and reach the application as a query with the actor and roles; a query enters no block.

**Several validators** (outside the one-validator bound). A validator that is not beside entry cannot share its HMAC key safely. The tag becomes a public-key signature, Ed25519 as CometBFT's own keys use, with entry's public key in the rig's configuration. That needs a library, so it is a recorded call when it arises (G-C1).

**Each clause, now.** Every clause of section 1's table holds under (a): C-B4.4 by the closed run's empty scan, C-B4.1 to C-B4.3 by entry's unit tests, C-B5.29 and C-B5.2 by entry itself, C-B4.8 because entry passes the credential to the authority unread, and C-B5.16 and C-P4.6 by the replay with no key and no authority (section 5).

**Whether a contract change is needed.** None, and no text is proposed. One reading is for his sight (R-15). The block, and so the node's stores, now keep each call's actor and roles. C-B4.4 says the base keeps no identity or assignment, with the test "Run calls under two identities: afterward the rig holds neither"; C-B5.2 says none is kept between calls, with the test "Two calls under two identities: afterward the rig holds neither". The reading: the block is the call's own record, read by a replay to rebuild that call and by no later call's identification, in the same way the ledger's events carry the actor (C-B3.18). Options for him, today's reading first: (1) the reading as stated, which narrows both tests' "the rig holds neither" to the rig's own state, leaving out the block store; (2) "keeps no identity" covers the block store too, and blocks are pruned once a snapshot holds the state, which gives up replay from blocks (option (c)'s cost, without the credential); (3) the block carries a pseudonymous actor id, a keyed digest of the actor, in place of the actor. Resolution can scope identities by it (C-B5.26), but the rig then keeps the key that maps ids back to actors, itself a store of identities, the roles still sit in the block, and the events the pipeline receives need the actor itself.

## 5. The proof

`proofs/credentials_app.py` builds option (a) on WP33's `FisheryApp`, subclassed with no edit. `Authority` is the file stand-in (P-7). `Intake` is entry. `Verified` refuses untagged requests and resolves each as its carried actor, replacing the rig slot's `identify` with one that reads the block. `proofs/credentials_test.py` was written first and failed (no module), then passed. The node tests run the cached CometBFT v0.38.17 on 127.0.0.1 with one validator. Each node is started and stopped by its own PID (`compare.started`), and each wait is on the node's state, never on a clock.

The tests' docstrings say what each shows. The gap test finds a synthetic credential, sent through WP33's application, in the block and in three stores under the node's home: `data/blockstore.db`, `data/cs.wal` and `data/tx_index.db`. The closed run finds it in no file, as it is or in hex, before and after a restart that rebuilds the same actors and app hash with no key and no authority.

The run of Fri 01 Jan 2027, 03:13, pasted whole:

```text
......                                                                   [100%]
6 passed in 6.08s
```

Run, from the repository's root:

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    pytest notes/mission-3/research/mitigations/proofs/credentials_test.py -q
```

**Since C7b** (WP35-C7c, Fri 01 Jan 2027, run at 07:32). On the coverage harness's carrier, entry's tag also covers a fresh nonce, M1's per-submission nonce (`profile.md`), and the nonces the blocks hold are kept in the state, so a request copied from a block and sent again is refused at `CheckTx`. Entry also submits its refusal record under the tag. A replay still needs the blocks alone: a restart in a new process holding no key rebuilds the same app hash (`../reuse/roundtrip/coverage/matrix-c7c.md`).

**Since C7d** (WP35-C7e, Fri 01 Jan 2027, run at 09:46). Entry's tag now covers the item's kind as well as its value: the HMAC is taken over the kind, a zero byte and the canonical value, and checked against the kind the transaction names. So a tagged request seen in the pool and sent again as a refusal record no longer verifies, and its nonce is not spent. A refusal record must also have exactly M3's fields, each of its type, in `CheckTx` and in `ProcessProposal`. This page's `Intake`, as the coverage harness uses it for M7a's entry, tags in the same form (`../reuse/roundtrip/coverage/matrix-c7e.md`).

**For C6** (identity gating): the gap test and the closed run as matrix rows; then two identities with one subject and two issuers, an identity mapped to two roles, and an unmapped one, each through entry, compared with `spec/` as the actor it carries.

## 6. The clauses touched

Read, not edited: C-B4.1 to C-B4.5, C-B4.7 and C-B4.8; C-B5.2, C-B5.7, C-B5.26 and C-B5.29; C-B3.18; C-B5.16 and C-P4.6 (replay). No contract text is proposed; one reading of C-B4.4 and C-B5.2 is for his sight (section 4).

## 7. New gaps and past trades (the standing rule of 02:22)

**G-C1. The rig gains a secret: entry's tag key.** Without a tag, identification outside the node means trusting whoever can reach its RPC.

| Option | Cost | Fit |
|---|---|---|
| (i) HMAC under a key entry and the application share (the proof) | standard library; the key is delivered as the rig's other secrets are (`notes/mission-2/physical/deployment.md`, gap 14, carried to phase 4) | one validator; the stored tag reveals nothing of the key; a key change does not break replay, since `FinalizeBlock` checks no tag |
| (ii) Ed25519 signature, entry's private key, the public key in configuration | a library (a recorded call); CometBFT's own key type | several validators |
| (iii) No tag; the RPC reachable only by entry (127.0.0.1, as now) | none | anyone on the host can submit any actor; the address is the only guard |

Chosen: (i) now, with the RPC on 127.0.0.1 as WP33 already sets it; (ii) when a second validator is in scope. (iii) is refused: it leaves identity to the host's address.

**G-C2. WP33's application resolves a request that holds a credential and keeps it** (the gap test). It is G-R2 on the harness, not a defect of WP33's fixed sequence, whose requests carry none. C6 gives it a matrix row: on the node with entry, such a request is refused at `CheckTx`.

**Evidence for past trades.** The roles study's criterion 3 (`../../design/trade-studies/roles.md`: byoo keeps no identity, assignment, credential or session; roles from the mapping, call by call) is touched by the engine carrying the actor in each block, not by the role check. On WP33 as it stands no block carries an actor, because the rig slot fixes the warden; under (a) every block does. Every option in that study shares this, so no cell moves and no rescore is asked; the reading goes to him (section 4). WP32's engine trade is not touched: the mitigation changes nothing in the engine.

# The design candidate at the close of phase 3

| | |
|---|---|
| **For** | The chief engineer's read of the design candidate, before the design's acceptance (WP28). |
| **Status** | DRAFT by the ACE, with identity from WP38's synthesis, as he chose (`work-packages/MISSION-3-decisions.md`, 13:17). It gets a fresh review before he reads it. |
| **Replaces** | The 00:37 brief (`whole-design-review.md`), which stays in the history. What changed since, and why, is in section 6. |

## 1. One page

![The design at a glance: governance over the designer and the custodian, over the game, inside the world](figures/design-overview.svg)

**What the figure says.** A game is a declaration that fills slots. Players observe the state of play and choose moves. The base checks each move against rules play cannot change, applies it, records it, and acts on the world through an actuator. The world changes by actuation and by drift; readings bring it back into the state of play. A reporting channel makes the game's behaviour visible to governance, the designer and the custodian. The designer configures and calibrates the game as far as the rules of change allow, the custodian changes the facilities it runs on, and governance keeps the rest. Governance also sees the world directly, not only through the game.

**What is settled.** The functional, logical and physical architecture; every part's trade study; the response paths (section 3 of the 00:37 brief, unchanged); the engine as a slot with two fillings (his ruling of 12:13); the layered governance surface (his ruling of 11:55). The requirements trace (`requirements-trace.md`) shows 6 requirements shown by tests, 10 shown in part and 5 waiting on pieces later phases build (the adapter, the image, the docs site, the template game, the preconfigured games).

**What he is asked.** Sixteen rulings in six groups, in section 2: the engine text and four engine items (2.1); the simple game (2.2); three identity items and two optional clauses (2.3); the mission amendment's content (2.4); the glossary (2.5); and three carried items (2.6). Each has a recommendation, and an answer that takes it changes nothing. Only an answer that picks another option means rework, and only in the clauses it names.

**What stays open after his read.** Phase 4 inputs and later items, in section 4. None blocks the design's acceptance.

**A simple game, as a designer meets it.** `docs/guides/simple-game.md`: a tool library in about 60 lines, with a test. A reader new to byoo read it twice; every part that lost them the first time now reads clearly.

## 2. His choices

### 2.1 The engine as a slot: the clause text

His ruling made the engine a slot: the base alone by default, and CometBFT (an open-source engine that puts requests into an agreed order in blocks) for a game whose ledger slot declares sequencing rules. The proposed text is in `proposals/engine-slot.md`: a sentence for C-P4 (the ledger part), C-B5.23 for the CometBFT filling (one image holding the node beside the game, under one supervisor), and W-1 (a write replies *queued* and settles by a later receipt) limited to the CometBFT filling. On the base alone, today's words stand: each write resolves in its call.

Three wording points come with it, each with the ACE's default:

| Point | Default | Why |
|---|---|---|
| What moves a game onto CometBFT | The rig's binding names the filling. Nothing is inferred from the rules. A rule only CometBFT can honour is refused at assembly on the base filling | As drafted, a game that only restates a rule's default would move onto CometBFT and lose the atomic write |
| Two senses of *null filling* | Call the fillings *the base filling* and *the CometBFT filling*; keep *null* for a single rule's default | The contracts already use *null filling* for one rule's default (C-P4.7) |
| Is the engine a *slot*? | Say the engine is chosen in the rig's binding, with the custodian and the designer; not a slot of the game | In the glossary a slot is a part of the game the designer supplies. His ruling used *slot* loosely; the default keeps its substance and changes only the word |

- **Recommended:** approve the text with the three defaults.
- **Other options:** approve the text and rule any default differently; or hold the text until phase 4.
- **Also carried to phase 4:** the block store's owner; several validators; a game moving between fillings; and the node as a binary, whose pinned build needs his allowance (R-12). The first default also settles the proposal's point 5: a game that needs CometBFT on a rig without it is refused at assembly.

**Four engine items that are his, each with today's text as the other option:**

| Item | What it is | Recommended | Other options |
|---|---|---|---|
| A3 | When the W-1 texts enter the contracts (C-B5.37, C-B5.14, C-B5.35) | With the design's acceptance, in one small text package he reviews, so the accepted design doesn't contradict its engine. Now limited to the CometBFT filling | With the adoption, in phase 4 |
| H13 | A write's lone receipt: a receipt that arrives when no request is waiting | (a) today's text: it waits in the open batch until the next request. This departs from the 00:37 brief, which proposed P-3, option (b) or (c): under the engine-slot ruling the ACE prefers the option proved in WP35 that needs no text | (b) it closes its own batch when nothing is declared; (c) the same, also under a declared rule |
| H15 | A flipped ruling of his: how rules that bound the change of potential combine for writes that settle later. His 31 Dec ruling was "batch only" | (b) the proposed change: a write waits for every earlier queued write on its case before it is judged, so a sequence of bounded moves stays bounded, as his ruling on composition asks. WP35's proof shows "batch only" lets two writes bounded at -1.0 each give -1.5, not -2.0 | (a) batch only, his ruling, standing |
| H16 | The actor and roles kept with a queued move until it settles, so the ledger entry written at its receipt names who made it | (b) kept as the queued move's record, read by no check and no other call, until it settles. Read with 2.3 (c): the actor kept is the claim-free one | (a) nothing kept, and the settled entry names the base as its actor; (c) the actor alone, without the roles |

### 2.2 A game with nothing to act on: no actuator, no invented receipt

A designer's first game should not need test support code. Today the base asks every rig for an actuator, so even a game that never touches the world borrows one. The trade (`proposals/bare-game-actuator.md`) picks: an actuator is required exactly where the game writes to something outside itself or reads its readings. Otherwise the base applies each move itself, once it passes the stale test on the case's position (the check that the facts a move relied on haven't changed since the player looked). An actuator is the hookup that carries a move's write to the outside system. It scored 4.65 and won 82% of random weightings. W-1 reaches only a move that sends a write, so this holds on either filling.

It changes the meaning of three clauses: a new C-B1.17 (when an actuator is required); C-B5.16's second sentence (when a case's position may change); and a new transition in C-B5.25's table of a move's states. A game that writes outside without an actuator is refused at assembly, a second assembly refusal beside 2.1's. The last reaches every game: a move that sends nothing settles at once, not queued for a receipt that can never come. That also removes a defect: the base today settles such a move by inventing a receipt, which the contract forbids.

- **Recommended:** approve the three clauses.
- **Pros:** the simplest game needs nothing from test support; no invented receipts; the stale test moves into the base, where every game gets it.
- **Cons:** a contract change reaching every game; one existing test flips, and the base change is about 40 lines (both phase 4 inputs, section 4).
- **Other options:** D, one actuator per outside system, as sensors already work (4.40, the runner-up; it widens the actuator interface at three times A's lines, for a case no game has yet, as the trade says); B, the base ships a do-nothing actuator by default (3.25; keeps an actuator the game doesn't need); C, today's behaviour, documented (2.40).

### 2.3 Identity: how byoo handles identity without owning it

byoo never owns identity. The custodian binds an authority that verifies each call's credential and answers with an issuer, a subject and claims. The game maps claims to its own roles. The base keeps nothing between calls. The study (`notes/mission-3/identity/synthesis.md`) read eight likely cases against this slot: GitHub first, email, single sign-on, public keys, Trust over IP, agents, anonymous play, one person with several identities. Every case can be taken through a binding the custodian provides, with no contract change; the text below is asked only for (b), (c) and the two optional clauses. 23 stub tests show the cases and picks through the base, with no network and no real credential.

Eleven picks were traded; eight need no contract text. Four moved on review, and each flip is shown with its old table. Three items need him.

**(a) The judgement call: whose identity an action in the world runs under.** The scores can't settle it; his view should.

| Option | Score | Pros | Cons |
|---|---|---|---|
| **Q: the actuator acts as itself, but first asks the outside system whether the player may make the change** | 4.10 | The outside system's own permissions bind, so a player can't cause a change their account couldn't make; no player credential is carried; needs no contract text | One more call per write; only where the outside system offers the check (Kubernetes and GitHub do) |
| B: each actuator declares whether it acts as itself or as its player | 4.05 | The custodian chooses per write, acting as the player by exchanging a token at the moment of acting | Needs contract text; a declaration the base can't verify |
| P: as today, the actuator acts as itself | 4.00 | Simplest; suits rules meant to stand in for direct rights, such as a bot merging once the game's rules are met | A player can cause, through the game, a change their own account couldn't make |

P wins the most random weightings (41%), so this is a three-way close call. **Recommended: Q,** because it answers his point that players can't take actions their identities don't have, without the base holding any player credential. It reaches only games with an actuator: under 2.2 a game that acts on nothing has none.

**(b) A subject never reassigned (C-B4.3).** Today the actor is the issuer and subject together, but nothing says a subject names one holder for good. A handle or address passed to a new holder would hand the old player's moves and answers to a stranger. Pick: the provider's public permanent id (GitHub's numeric id, not the handle), 4.40 against a per-application id at 4.30. This is close (the per-application id wins 58% of random weightings), and it flipped on review, since under MCP each player's own app is the client, so a per-application id would make one person on two apps two players.
- **Recommended:** approve the proposed sentence: never reassigned; a transferable value is never the subject; one subject shared by indistinguishable players is not a reassignment.
- **Con:** it binds authority adapters through conformance, not the base, and an authority keyed by an address (a mail check, for example) can't meet it; such a rig keeps the address as a claim through a broker.
- **Other option:** today's text, with the rule in the custodian's guide only.

**(c) Claims kept out of the record (C-B4.4).** The base today carries every verified claim, an email address included, into each record and the state kept between calls, which the contract's actor row doesn't allow. Pick: record the actor and roles, and drop claims once mapped (4.60 against 4.50, flipped on review). The fix is a phase 4 defect (section 4, item 7).
- **Recommended:** approve the change to C-B4.4 (the base keeps no identity) keeping claims out of payloads, records and kept state, with C-B3's actor sentence, which changes no meaning. Read with H16 in 2.1.
- **Other option:** C-B3's actor sentence only.

**Two optional clauses, each independent:**
- *A record of what was verified at entry.* Today, evidence stays in the authority's log (4.40). A verification record (4.00) leads only if evidence weighs more than a third, which is his reading of R-9's "by whom and why". **Recommended: not now;** the authority's log serves, and the clause can be added if governance needs the evidence in the ledger.
- *A signed request's wire check (C-B5.21).* Where a credential signs its request, the adapter for MCP (the protocol agents use to call tools) checks the signature against the call; a mismatch drops the credential. The scored picks don't need it. **The ACE recommends approving it,** his own reading rather than the trade's: the clause applies only where a credential signs its request, and it serves the public-key and Trust over IP cases he asked about when he commissioned the study (`MISSION-3-decisions.md`, 12:21). The other option is not now, as with the verification record.

**For his information, no text needed:**
- a broker (Keycloak, Dex) where one rig takes several providers, SAML or MCP over HTTP;
- linking one person's identities in the authority, off by default;
- a switch of provider mid-game keeps the old actors, by federation or confirmed links;
- the credential dropped at entry, and entry's check standing while a move waits;
- key rotation through an account subject with a registry of its keys;
- an agent plays as itself by default, or with its principal as the actor where the principal must bound each move (close).

### 2.4 The phase 3 mission amendment

`MISSION-3.md` was written before phase 3's loops. An amendment would bring it in line with what he has ruled since: the organisation around a game; response paths; the layered governance surface; the engine as a slot; R-5 and R-12 read for two fillings; and the non-goals trimmed to match. It adds no requirement he has not given.

- **Recommended:** approve this content; the ACE then drafts the amendment, and he sees its text as one item before the design's acceptance.
- **Other option:** leave the mission as written and let the decisions records carry the changes. Cheaper now, but a reader of the mission alone would miss them.

### 2.5 The glossary: tiers and merges

The review round found near-synonyms, and G-5's newcomer met *base* and *guard* with no entries. The ACE proposes: tier the entries (the words a designer meets first, then the contract vocabulary, then the rest); merge near-synonyms; and add entries for *base* and *guard*, which a designer meets on the first page but which have none.

- **Recommended:** approve the tiers and the two new entries; the merges come as a list to accept or strike.
- **Other option:** leave the glossary flat and link the designer's page to sections, as today.

### 2.6 Three items carried from the 00:37 brief (H17 to H19)

- **H17, the state "as if the action had been actuated" (C-K3.6), used to estimate a move's change before it acts:** today's reading estimates every update move at zero change, so a directional rule can admit a move that raises the potential. WP36-T1 rescored it: the as-if state holds the values actuation writes, 4.55 against 3.00 and 96.8% of random weightings. Recommended: (b), the proposed sentence for C-K3.6. The other option is (a), today's reading.
- **H18, a participant's report, and H19, the word *incident*:** two reviewers recommend (a) for both. For H18 that means a report's entry reads *observed*, as written, with no new mark. For H19 it means no new word. The response-path machinery works either way. The other option for each is the proposed text (a *report* mark with a widened *reported*; a glossary entry for *incident*).

## 3. Defaults he may challenge

Low-level calls made under his mandate, each revisable, listed so he sees them and never has to rule on them. The full list is in `README.md`'s index. This stretch:

- **Recorded readings from the 00:37 brief that stand unless he says otherwise** (each is option (a) of its row there, today's record):
  - the engine: H7, "at once" is the first block after the instant; H14, "its taking" is the move's resolution;
  - the ledger: H1, an anchor stays optional; H2, the principal is not required; H3, the payload is not covered by the commitment; H5, a `derive` raise after the write is a fault in the declaration; H8, a refusal at entry is recorded in the block that carries it;
  - readings and writes: H6, an add-only write carries the token of every record its check read; H11, a fused fact keeps its value after a drop until the next reading; H12, a call's actor and roles in its block are the call's own record;
  - measures: H4, every metric is non-negative, as C-B2.4 and C-P3.3 are written (the other option would bound only a potential);
  - V13, what an observation reads on replay: the reading carried on the request's item, within noise of readings as their own signals (4.30 against 4.25).
- **Two of them come with a sentence offered as option (b), for him to adopt if he wants it:** H9, where today's record is no item bound in the contracts, so an oversize call is a transport failure, and (b) adds a bound to C-B5.6; H10, where today's record is that a fact takes the last reading's source, and (b) writes that into C-P1.9.
- H13, H15 and H16 are not defaults: they stay his (2.1), since they arise on the base filling too for a queued write.
- A reading that never answers leaves the move queued with an unknown status; the base sets no timeout, and a game that wants one writes a guard (C-B5.16).
- A move that only changes its case's stage still passes the stale test before it settles.

## 4. After his read: phase 4 inputs and later items

**Base defects, fixed in phase 4 when base code changes** (deferrals he sees, not hidden):

1. **An invented receipt:** the base settles a move that only changes its case's position with a receipt nothing sent (`actuation_state`). Closed by 2.2.
2. **The stale test outside the base:** the stale test on the position lives only in test support. Closed by 2.2, which moves it into the base.
3. **No record on settling:** a write settled at its receipt writes no ledger entry (`settle`). The contract makes recording the last step on every path, so this is the most serious. Closed by the ledger-entry pick from WP35 (M7c), with the actor from H16 (the actor and roles kept with a queued move until it settles).
4. **A crash on a queued assessment's receipt** (`settle`). Closed in part by 2.2, since an assessment that writes nothing outside the game is no longer queued. One that also writes outside the game still reaches the crash, to confirm in phase 4.
5. **The wrong key:** a move with no identity is keyed by its count, not by its sequence index as C-B1.15 says (`key_of`). No outcome differs today.
6. **A crash on a stamp reading that never answers,** in the emulated world's actuator in test support.
7. **Claims leak into the records:** the contract makes a record's actor the issuer and subject, plus the roles bound. The base also carries every verified claim, an email address included, into each record, the stored decision and the state kept between calls. A reviewer planted an email address and found it in the record, the stored decision, a refusal and the kept state, and under the record's hash. The fix drops claims once they're mapped to roles (WP38-I5c). Part of the text is for him: a proposed change to C-B4.4 keeping claims out of payloads, records and kept state. A claims log, if the custodian wants one, stays in the authority.
8. **Another player's move refused wrongly:** a move by another player that reuses a spent move identity is refused as "not permissible to the role". It should be decided on its merits, since his ruling makes another player's move a different move. The fault was the ACE's reading of 30 Dec, now revised.
9. **Two players can share an actor:** the actor is stored as the issuer and the subject joined by `#` and split at the first `#`, so two different pairs can collide. The fix is an encoding that can't collide; the stubs refuse such an issuer meanwhile.
10. **The simple game's change itself** (from 2.2): about 40 lines in the base; the runner supplying the empty input for a game with no actuator; the one test that flips; and the earlier reading that the custodian always carries the actuator, reopened.
11. **No file authority in the base:** the contract says a file stands in for the identity authority in tests and local use, but the base doesn't build one. The identity stubs implement it from the description (WP38-I5).

**Inputs for the CometBFT filling** (WP35's observations trade, with the list in its mitigations README): six engine-side phase 4 inputs (O-4, O-5, O-8, O-10, O-11, O-13). Three of them make one design point: with several validators, a node must judge another proposer's block as it judges its own intake and reads. Five crashes in the proof harness were fixed in phase 3 (C8c, C8d), and six observations were accepted, each with its reach.

The harness for the CometBFT filling had two further observations, accepted in WP35's trade, each with its reach: a refusal held at a crash is not reloaded on restart, and a log buffer grows with stray receipts until the next request. Neither is a design gap; the design already rebuilds held state from the blocks and the rig's file.

**Play while the ledger is down (H20):** later, with the custodian's operating guide.

**Later items from the review round:** the README refresh; example games without scaffolding; one evidence chain shown end to end; agent liveness; the gap between the model and its readings, for the designer; governance comparing its direct view of the world with the report.

**Backlog:** the guild game test, after the docs revision, beside the fishery.

## 5. Requirements to contracts and tests

`requirements-trace.md` maps each R-n to its contract and the test that shows it. Its test fails any row marked *shown* that cites no test.

## 6. What changed since the 00:37 brief

- **The figure and the layered surface:** section 1, from his markup and his 11:55 ruling, with Zargham and Nabben 2023's constitutional archetype.
- **The engine as a slot:** his 12:13 ruling; the 00:37 brief's engine section is replaced by 2.1.
- **Fewer choices:** about sixty numbered items became sixteen rulings in six groups; items whose recommendation is today's text moved to the index.
- **New since:** 2.2 (from the designer's page) and 2.3 (his identity question).

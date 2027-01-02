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

**What he is asked.** To read the design as a whole and say whether it meets his intent. The ACE has decided the detailed items as revisable defaults, listed plainly in section 2 for his sight. Only the mission amendment's text stays his.

**What stays open after his read.** Phase 4 inputs and later items, in section 4. None blocks the design's acceptance.

**A simple game, as a designer meets it.** `docs/guides/simple-game.md`: a tool library in about 60 lines, with a test. A reader new to byoo read it twice; every part that lost them the first time now reads clearly.

## 2. What the ACE decided, for his sight

He reads the design as a whole. He is not asked to rule on any of this: each item is the ACE's call under his mandate (`MISSION-3-decisions.md`, 15:11), a default that evidence or his word can revise. The full reasoning, options and scores sit in the pages named.

**How the game runs**
- **The engine.** What orders moves is a slot, defined by what any engine in it must do: put moves in one fixed order, settle each write in its call or by a later receipt, and give the same order and results on every replay from the same inputs. The base alone is the default, settling each move in the call that makes it. Games that declare sequencing rules take an adopted engine, tested with CometBFT, where a move replies "queued" and settles when its receipt comes back. The rig's binding says which; nothing is guessed from the rules. (`proposals/engine-slot.md`; the contracts carry it from WP39)
- **Moves that settle later.** Wherever a move is left queued (on CometBFT, and on the base for a write waiting on its receipt), a receipt that arrives with nothing else waiting is handled on its own, rather than waiting for the next request. A move waits for earlier queued moves on the same case before it is judged, so rules that limit a game's overall change still hold across a sequence of moves, as he ruled they should.
- **Who made a queued move.** The player's identity and roles are kept with a queued move until it settles, so the record written then says who made it. Nothing else reads them.
- **No runaway game code.** Each call into a game's own code gets a step limit, the same on every machine, set by the custodian and shortened by the game if it wants. Running out means "cannot be determined"; it never stalls the system. How steps are counted is chosen in phase 4; a sandbox leads, and its binary would need his allowance. (WP35-C8g)

**The simplest game**
- A game that acts on nothing outside itself needs no actuator. The base applies its moves directly, after checking nothing it relied on has changed, and never pretends a receipt came back. (`proposals/bare-game-actuator.md`)

**Identity** (`notes/mission-3/identity/synthesis.md`)
- **byoo never owns identity.** The custodian connects an identity provider; the game maps what the provider vouches for onto its own roles; byoo keeps nothing between calls. All eight likely cases work this way (GitHub, email, single sign-on, public keys, Trust over IP, agents, anonymous play, one person with several identities), shown on 23 stub tests.
- **Players can't do through the game what their own accounts couldn't.** Where a move changes an outside system, the actuator first asks that system whether the player is allowed to make the change. This was a close call among three options.
- **An identity is never handed to someone else.** The provider's permanent id is the identity (GitHub's numeric id, not the handle, which can be renamed).
- **Personal details stay out of the records.** Only the identity and its roles are recorded, not an email address or other claims. The base today leaks them; that is fixed in phase 4.
- **Signed requests are checked.** Where a player's credential signs the request, the signature is checked against the call.

**Words and small readings**
- **Glossary.** Entries are grouped by what a designer meets first (the ACE's call). New entries for *base* and *guard* are drafted for his ruling, since the glossary changes only by his word.
- **Estimates before a move acts** use the values the move will write, so a rule judging a move's effect sees it (H17).
- **A participant's report** is recorded as observed, with no new word for *incident* (H18, H19).

**What stays his:** the mission amendment's text, read together with the two new glossary entries. It brings `MISSION-3.md` in line with what he has ruled since: the organisation around a game, response paths, the layered governance surface, the engine as a slot, and trimmed non-goals. The ACE drafts it and he sees it as one document.

## 3. Readings that stand

Earlier readings, each revisable, listed so he sees them and never has to rule on them. The full list is in `README.md`'s index. This stretch:

- **Recorded readings from the 00:37 brief that stand unless he says otherwise** (each is option (a) of its row there, today's record):
  - the engine: H7, "at once" is the first block after the instant; H14, "its taking" is the move's resolution;
  - the ledger: H1, an anchor stays optional; H2, the principal is not required; H3, the payload is not covered by the commitment; H5, a `derive` raise after the write is a fault in the declaration; H8, a refusal at entry is recorded in the block that carries it;
  - readings and writes: H6, an add-only write carries the token of every record its check read; H11, a fused fact keeps its value after a drop until the next reading; H12, a call's actor and roles in its block are the call's own record;
  - measures: H4, every metric is non-negative, as C-B2.4 and C-P3.3 are written (the other option would bound only a potential);
  - V13, what an observation reads on replay: the reading carried on the request's item, within noise of readings as their own signals (4.30 against 4.25).
- **H9 and H10 stand as today's record, with no sentence added:** H9, no item bound in the contracts, so an oversize call is a transport failure; H10, a fact takes the last reading's source. Each has an optional clarifying sentence in the review round, not adopted.
- A reading that never answers leaves the move queued with an unknown status; the base sets no timeout, and a game that wants one writes a guard (C-B5.16).
- A move that only changes its case's stage still passes the stale test before it settles.

## 4. After his read: phase 4 inputs and later items

**Base defects, fixed in phase 4 when base code changes** (deferrals he sees, not hidden):

1. **An invented receipt:** the base settles a move that only changes its case's position with a receipt nothing sent (`actuation_state`). Closed by the simplest-game change (section 2).
2. **The stale test outside the base:** the stale test on the position lives only in test support. Closed by the simplest-game change (section 2), which moves it into the base.
3. **No record on settling:** a write settled at its receipt writes no ledger entry (`settle`). The contract makes recording the last step on every path, so this is the most serious. Closed by the ledger-entry pick from WP35 (M7c), with the actor from H16 (the actor and roles kept with a queued move until it settles).
4. **A crash on a queued assessment's receipt** (`settle`). Closed in part by the simplest-game change, since an assessment that writes nothing outside the game is no longer queued. One that also writes outside the game still reaches the crash, to confirm in phase 4.
5. **The wrong key:** a move with no identity is keyed by its count, not by its sequence index as C-B1.15 says (`key_of`). No outcome differs today.
6. **A crash on a stamp reading that never answers,** in the emulated world's actuator in test support.
7. **Claims leak into the records:** the contract makes a record's actor the issuer and subject, plus the roles bound. The base also carries every verified claim, an email address included, into each record, the stored decision and the state kept between calls. A reviewer planted an email address and found it in the record, the stored decision, a refusal and the kept state, and under the record's hash. The fix drops claims once they're mapped to roles (WP38-I5c). Part of the text is for him: a proposed change to C-B4.4 keeping claims out of payloads, records and kept state. A claims log, if the custodian wants one, stays in the authority.
8. **Another player's move refused wrongly:** a move by another player that reuses a spent move identity is refused as "not permissible to the role". It should be decided on its merits, since his ruling makes another player's move a different move. The fault was the ACE's reading of 30 Dec, now revised.
9. **Two players can share an actor:** the actor is stored as the issuer and the subject joined by `#` and split at the first `#`, so two different pairs can collide. The fix is an encoding that can't collide; the stubs refuse such an issuer meanwhile.
10. **The simple game's change itself** (section 2): about 40 lines in the base; the runner supplying the empty input for a game with no actuator; the one test that flips; and the earlier reading that the custodian always carries the actuator, reopened.
11. **No file authority in the base:** the contract says a file stands in for the identity authority in tests and local use, but the base doesn't build one. The identity stubs implement it from the description (WP38-I5).
12. **The potential rules' estimate** (E1a-G1, in WP36's closure README): `spec/`'s estimate doesn't work from what a move actually writes, so a potential rule can let a depletion-raising move or a too-small restock slip. The contract text (H17 (b)) is settled, and WP36-E2 shows it working through the node on the rig. Phase 4 brings it into the base.
13. **Declarations not checked at assembly** (E1a-G2, in the same README): `spec/`'s assembly leaves a game's declarations unchecked. It was traded to phase 4 in WP36-T1. It now also covers the open-circuit check's two new refusals (C-B1.18, his ruling of 22:26): a read nothing can supply and a stage no path can reach, built in phase 4 in `spec/`.
14. **The fourth rule form** (WP36 gap 8; whole-design-review PC2): `spec/`'s `Rule` and `FORMS` have no fourth form (C-P3.5), so its contract example is a strict expected failure in `tests/`. The closure rig shows it working. The example's other expected failure, several rules per action (C-K4.3), is the `spec/` lag already counted under other phase 4 inputs, so it isn't counted again here.
15. **A guard reads facts from the move's own case only** (WP40's level 1 reviews): `spec/`'s `GameDeclaration.records` gives a guard only the move's case, though C-P2.6 gives it the whole prior state. So a rule over every case, such as the firm's capacity check, cannot be written directly.
16. **A credential that isn't text crashes instead of being refused** (WP40): `spec/`'s port check raises `ValueTypeError` where C-B4.1 and C-B5.29 give a refusal. It shows in all four level 1 games (guild, crate relay, media outlet, firm) and in `docs/guides/tool_library.py`: a credential of None, a list, a dict or an int raises `ValueTypeError: request.credential` before `play()` runs (WP40-L1b's review).
17. **The stale test reads the world, not the sensor** (WP40): the actuator's stale test reads `world.record`, not the sensor's view, so a derived kind with a nonzero token makes every admitted move stale. A dropout face (WP40-G2.2): a source of record gone dark leaves the decision's token at 0 while the record holds 1, so the stale test fires.
18. **A guard may read the mover's identity** (his ruling on WP40-T1): `spec/`'s `Belief` gains the actor's issuer and subject, and `decide` and the listing pass it. The contract text is applied in phase 3, and the base follows in phase 4.
19. **No execute answer held as a signal** (WP36-E3a; closure README gap 9): `spec/` takes an execute's answer only in the resolution that asks for it, and holds none under the move's identity. C-B2.6, as he ruled on 31 Dec, makes that answer a signal byoo holds whenever it's given (C-B5.34, C-B5.36, C-B5.37), and the contract states the departure. E3a's oracle rows stand in for now, for this reason.
20. **`spec/`'s oracle lags C-B2** (S10 findings 2 and 3; closure README gap 6): there's no signature check at assembly (C-B2.3, which per his ruling checks without calling the oracle); +inf passes `nonneg` (C-B2.4); a wrong output count fails as a `zip` error rather than a refusal; and the estimate's measures have no call bound (C-B2.6). Also (WP36-E5b's review): under an inform-only rule, `spec/logical/components.py`'s `rule_check` turns a malformed measure output into a SHOULD warning, so a −1.0 is admitted with a warning. C-B2.4 refuses malformed output on every call, and C-K4.7's "never refuses" covers a well-formed estimate's verdict only (the ACE's reading, WP36-decisions).
21. **Actuated writes logged as observed** (WP36-E4-G1): `spec/`'s `entry` takes an entry's provenance from the event's kind, so when an actuation raises a kind the game declares, it is logged as observed, against C-B3.2 and C-K6.6. The fishery works around it by giving the provenance "actuated".
22. **A move's update runs again at actuation** (WP40-T5; WP36-E3b-G1): the kit actuator recomputes a move's writes from the world's raw values through `GameDeclaration.writes`, outside the checked boundary. So where no guard reads the posterior, it writes a value no check computed and no shape check saw, and a malformed outside value raises `TypeError` in actuation instead of being refused. `records` leaves the update's reads out in the same case, so a node write's values are left undetermined. T5's pick, for his ruling, closes it.
23. **byoo asks oracles unbidden or asks again** (`work-packages/WP28-oracle-sweep.md`, the `spec/` side): `spec/` keeps no coupling answer (#2); estimate and assessment answers aren't recorded for replay, so each replay asks again (#5); the proposer asks before the decision, also for refused and repeat requests (#7); a re-proposal asks again (#8); the estimate runs before the role check (#10); and a held execute answer has no restart rule (#11). #1 is M7d's lag and #6 is base defect 19. The contract-side items the sweep names are settled in phase 3; an assessment's oracle asked before the role check is a further face (WP40-G2.2).
24. **No guidance in a listing row** (WP36-E5-G1): C-B5.3 gives each listing row its guidance, but `spec/`'s `Action` has no guidance field. Meanwhile the adapter carries the row's reasons.
25. **byoo's own write comes back as an observed change** (WP36-E4-G3): `spec/`'s `logical/binding.py` turns every changed record a sensor returns into a report, and `MoveResult.written` names variables, not tokens, so byoo's own write is logged as observed at the next move and the actuated entry holds the stock the move read (against C-B3.2 and C-K6.6). The fix, settled by WP36-T6's pick (a): the sensor still returns every change (C-B1.4), and the engine sorts a change whose token equals the one byoo holds from its own done receipt as the actuation's, not as drift. That is C-B1's held token, one per record: a later write replaces it, the record's next read clears it, and after a restart it is rebuilt from the receipts. A mismatch or declined receipt is never held. No receipt byoo builds carries the token yet (`spec/`'s Receipt, the worker's, the three hookups), so adding it is conformance to C-B1.
26. **A refusal's text carries an unbounded type name** (WP36-E3a2's review): `spec/`'s refusal for an oracle failure includes the raised exception's type name at any length, while the node caps it at 80 characters, as `assemble` does for an engine's name. The two should agree, with one bound.
27. **No version 2 entry in `spec/`** (WP36-E4b): `COVERED` names version 1 only, and `Envelope` has no sequence fields, so `spec/` builds and checks no version 2 entry (C-B3.14, C-B3.18). The closure registers it for its own runs only (`fishery/sequenced.py`). It sits with the lags in items 20 and 24.
28. **`bind` documents neither `oracle_calls` nor `NullPartError`** (WP40-G0's review): `spec/logical/binding.py`'s docstring leaves both out, so a designer can't bind a metric game, or a ledger's pipeline, from the docs alone. The guide's half is WP40-T6.
29. **An unread metric input reads None, not unknown** (WP40-G2.2's review): `spec/logical/oracles.py`'s `inputs` gives None for a metric input no sensor read. So a measure over a dark source is still called, and answers malformed or code failure, never cannot be determined.
30. **The base's actuator passes no decision token** (WP36-E3c's H3b): in process, `spec/`'s actuator writes through the hookup with no decision token, so the hookup falls back to the latest read's version, with the stale test in the same call. On the base alone against a real platform, a person's change landing between that read and the write is overwritten, the lost update that E3c-G1 closed through the node (C-B1.2). The fix hands the decision's tokens to the actuator, beside items 22 and 25. Its safe side has a liveness cost, which the fix keeps and states. Through the node, one unreadable record strips its metric's tokens, so every write that depends on that metric stays queued until the record reads again (E3c's delta review). That is correct, since no write goes out unchecked. But one bad record stalls every write over its metric, and the custodian's operating guide names it as a cause of held moves.
31. **An update is handed a wrong-shaped fact unchecked** (WP40-G2.3's note 26, confirmed in its fresh review): C-P2.6 as WP28-T2 revised it, with C-P1.13 and C-K2.3, makes an update's read of a fact outside its declared shape *cannot be determined*, so the update is not called and each fact the action writes is unknown with the reason. `spec/logical/components.py` (`prior`, about line 290) checks only for the unknown mark and hands a wrong-shaped value to the update as is. The fix checks each read against its declared shape beside the unknown mark, near item 22.
32. **No deviation in `spec/`** (WP36-E1c-G1, confirmed in its fresh review): C-P4.1's deviation clause has nothing to stand on in `spec/`: no call at a declared place with its rationale, no deviation event, and no rule that a deviation is always logged. The closure stands in for it, and it can only refuse an undeclared place through intake's conformance finding (C-B5.6). The fix follows the design C-B5.13 already fixes: the place takes the position of the action's name, with the same two checks, so an undeclared place is refused as not admissible (C-P2.7, C-B5.13). The deviation is recorded as an event and always logged.
33. **The kinds' fields and the blocks' forms are missing from `spec/`** (the closure's gaps 3 and 4; S1 F2 and S2 F2 (c); WP36-E1c): `GameDeclaration` has no form for kinds with an authority, the refused-confirm status, derived kinds or the version lag (C-P1). It has none for lifecycle and AICC blocks or start actions either (C-P2.1, C-P2.2, C-P2.10). The closure builds them from the contract. This item is the forms. Item 13 is checking them at assembly, built with them.

A fourth WP40 finding, that `spec/` keeps no state of play apart from what is observed, waits on WP40-T2's reading of C-P2.6 against C-P1.11. It joins this list if T2 finds it a `spec/` gap.

**Stand-ins that are not defects** (cited by the closure table; each is by design, his, or a later phase):

- **N1. Emulated platforms** (WP34's conditions; WP40 default 6): the chat, repository and document-store hookups run against emulated platforms shaped by each platform's public interface, not live accounts. Connecting a live account is the custodian's, at deployment.
- **N2. Reported provenance** (H18, his): a report carries the provenance its reporter gives, and byoo does not verify it.
- **N3. The persistence rule** (phase 5's template game): what a game keeps between runs is settled with the template game, not in phase 3.
- **N4. Tamper-evidence beyond the hash chain** (PC3; WP36 default 4): the tree, a signed head and trusted time each need a new dependency or binary. A new binary is his, so the choice comes with its phase.
- **N5. The image is written, not built** (S13; WP36-E5): building the container image needs a builder binary, and a new binary is his. The Containerfile is written and checked.

**Inputs for the engine that settles writes by a later receipt** (WP35's observations trade, with the list in its mitigations README): six engine-side phase 4 inputs (O-4, O-5, O-8, O-10, O-11, O-13). Three of them make one design point: with several validators, a node must judge another proposer's block as it judges its own intake and reads. Six observations were accepted, each with its reach, among them O-3 (a refusal held at a crash is not reloaded on restart) and O-15 (a log buffer grows with stray receipts until the next request); neither is a design gap, since the design rebuilds held state from the blocks and the rig's file. **The clock item** (M5; `mitigations/time.md` section 4; F-7, G-T1): the proposer reads the custodian's clock in PrepareProposal, and at entry for each item's arrival, and records it in a clock item at the head of each block, with a wake so that a batch can close while play is idle. Until it is built, the rules closed by time (C-P4.8's time criteria, C-P4.9, C-P4.11, C-P4.12's declared span) and C-B3.18's arrival instants stand in on block time, which lags by up to the idle spell (WP36-E4b; closure gap 9). Block time is not the design, and N4's signed time is not needed here.

**Other phase 4 inputs:** the four places where `spec/` lags the contracts (WP35's mitigations README, section 7: G-N2, C-K4.3, M7d's listing gap, F-4), and O-21's bound on a game's own timestamps in the contract example's copy of stock gauging (applied in the harness by C8j). The step bound's meter (C-B5.38) is chosen then too, and C8h's build: the proposer records each coupling's answer in the block, and every replay reads the record. A stuck oracle call's thread, and its late answer, are kept for the rig's life (`late`, WP36-E3a2, under S10's pick A), one thread per stuck call. Phase 4's engine bounds them, with a cap past which that oracle answers cannot be determined until calls drain, and what the cap drops is released off the proposer's thread, since releasing it there would run engine code there. (A returned call's objects are released off the proposer's thread in phase 3, in E3a2, except objects in a reference cycle, which Python's cyclic collector frees in whichever thread it runs, and a finalizer that never returns stalls the releaser. No in-process fix closes either; running the engine out of process in phase 4 closes both.)

**Fixed in phase 3, in the proof harness, each test first:** thirteen crashes, O-6, O-12 and O-18 to O-20 (C8c, C8d) and O-22 to O-29 (C8f to C8k); the O-21 halt (C8j); and O-1 (C7e). A property test over every decode path now finds nothing new in 20,000 cases.

**Play while the ledger is down (H20):** no rule, as he answered at 22:26. The engine and the ledger are distinct functions, and whether they fail together is a fact of the physical build. C-B5.18 stands as written, and the custodian's operating guide states it.

**Later items from the review round:** the README refresh; example games without scaffolding; one evidence chain shown end to end; agent liveness; the gap between the model and its readings, for the designer; governance comparing its direct view of the world with the report.

**Design tests (WP40):** four games written against the contracts beside the fishery, each from a research spike and with its action situation and hookups specified: a guild over a GitHub repository, a supply-chain ordering game, a media outlet, and a small professional services firm.

## 5. Requirements to contracts and tests

`requirements-trace.md` maps each R-n to its contract and the test that shows it. Its test fails any row marked *shown* that cites no test.

## 6. What changed since the 00:37 brief

- **The figure and the layered surface:** section 1, from his markup and his 11:55 ruling, with Zargham and Nabben 2023's constitutional archetype.
- **The engine as a slot:** his 12:13 ruling; the 00:37 brief's engine section is replaced by section 2.
- **No rulings asked of him:** about sixty numbered items became one plain list of the ACE's calls, at his direction of 15:10.
- **New since:** the simplest game (from the designer's page), identity (his question), and the step limit on game code (from WP35).

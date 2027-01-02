# C-K7.4: a coupling's fact schema, declared and never applied (C-K7.4 against C-K7.3, C-K7.5 and C-K2.3)

| | |
|---|---|
| **Status** | WP40's D-4 page for one contract silence, for every game that met it (unit L1; `work-packages/WP40-scope-of-work.md`, G5, D-4, R-6, default 7, a contract silent where a game forces an answer; `work-packages/WP40-decisions.md`, Fri 01 Jan 2027, 22:41, 22:43, 23:05 and 23:06). A recommendation. The contract is silent, so the ruling is the ACE's, and it goes to the chief engineer only if filling it changes a contract's meaning (22:43). Its text, proposed in section 7, was applied as written by the ACE's call, 23:20, as C-K7.4 0.6; base defect 35. Written on Fri 01 Jan 2027 from 23:11 (`TZ=America/New_York date`); the trace is `work-packages/WP40-L1-trace.md` |
| **Findings** | The guild's F-27 (WP40-G1.3, `notes/mission-3/games/guild/level3/guild_level3.py`, `standards_met`); the supply chain's note 30 (WP40-G2.3), section 3; the media outlet's coupling `TWO_RECORDS` (WP40-G3.3, as WP40-L3's friction log, section 6, gives it at `2c88a7202`), section 4; and the firm's conflict check (WP40-G4.3, as WP40-L4's trace, "For the PM", gives it at `3016740a6`), section 5 |
| **Read at** | `WP40-G1.3` at `dcfe9e1ca`: C-K7 (Version 0.5) and C-K2 (0.7) in `couplings.md`; C-P1 (0.8) in `parts.md`; C-B2 (0.9) in `bindings.md`, all under `notes/mission-2/architecture/contracts/`; the glossary's *coupling* and *oracle*; trade study S7 (`notes/mission-3/design/trade-studies/coupling-slot.md`); request 6, item 6.7 (`notes/mission-3/design/requests/6-phase-3-findings.md`); `spec/logical/declarations.py::Coupling`, `spec/logical/components.py::_facts` and `::ask` |
| **Ladder** | WP37's (amendments 5 and 6), as WP40 default 8 applies it. This is not a *cannot be said* finding: each game says what it needs at rung 0 (sections 2 to 5). The ladder places only the alternatives that change the contract |

## 1. The silence

A coupling declares a schema for each fact it reads and for its answer. The contract says what the answer's schema does at run time. It says nothing of what the facts' schemas do.

| Clause | What it says now |
|---|---|
| C-K7 Interface | A coupling declares "the facts it reads, each by a declared name, with a schema from the ontology the user brings that says what the fact means and what values it takes". The base offers "the facts each coupling reads, from the state the check reads" |
| C-K7.3 | "A fact unknown in the state the check reads is given to the coupling as cannot be determined, never as false or a default" |
| C-K7.4 | "Each fact a coupling reads and its answer carry a declared schema. A declaration missing one is refused at assembly." Its test form checks only that a schema is present |
| C-K7.5 | "An answer outside its declared schema is a malformed answer"; "a fault in what answers is a code failure". **No sentence covers a fact outside its schema** |
| C-K2.3 | Where an observation gave a fact a value of the wrong shape for its kind (C-P1.13), "a condition that reads it reads as cannot be determined with that reason". This is the world model's shape, not the coupling's schema |
| C-B2.5 | The same two failure types for an oracle's output. No clause covers an oracle's question outside its schema |
| Glossary | *oracle*: "a question in and an answer out, each interpretable through a declared schema or data dictionary that says what it means"; *coupling*: "these values in and one out, with the schemas ... that say what each one means" |

**The design record meant more than the contract says.** Study S7's pick, option A, runs each coupling "through one wrapper that refuses a fact outside its schema". Its finding for him listed as candidate invariant (2): "a fact outside it is refused naming the difference, never its value". Request 6.7's option (b), which he ruled on 31 Dec 2026 at 08:17, states "a declared schema for each fact and the answer" and no run-time effect. C-K7.4 carries that wording, and C-K7.5 the answer's half only. S7 names three things the contract leaves out on purpose: a text form, the comparison of two couplings, and the composition of unknowns. The fact's half is not among them, so no record says it was dropped on purpose.

**What `spec/` does** (at `dcfe9e1ca`). `Coupling.__post_init__` checks at assembly that each schema is present and callable. `_facts` reads each fact through the world model's shape (`_read_value`): an absent record, or a value outside a kind's declared shape, goes to the coupling as cannot be determined. The fact's own schema is never called. `ask` tests the answer against its schema, and nothing else.

## 2. The guild's case

The credit move's MUST guard `standards` is answered by the coupling `standards_met`, which reads the merged change's `checks` (H3, after OpenSSF Scorecard's 0 to 10 checks) and answers whether each reads at least the floor. Its fact schema is "a mapping". The world model declares no shape for `checks`. Probed in G1.3: a `checks` of None and one of a list each reached what answers, which raised. The credit was refused as a code failure naming the coupling (C-K7.5), as if the rule were faulty, when the fault was in the reading.

The designer can say what the guild needs in two ways at rung 0:

- **What answers tests the fact's form** and answers cannot be determined for a value outside it. This is the game as built.
- **The world model declares `checks`'s shape** (C-P1.13), so a value outside it reaches the coupling as cannot be determined (C-K2.3, C-K7.3). This is G1.3's round A reading, which regraded F-27 to *said with effort*.

Either way the declared fact schema does nothing. A designer who reads C-K7.4 expects the base to hold it, writes the same test twice or not at all, and finds out only from a crash. Against the guild's situation this matters: the checks come from outside tools whose caveats say they can report presence, not effectiveness (the spike's H3), and a rule that refuses credit for a reading's fault blames the wrong party.

## 3. The supply chain's case

The crate relay's order-up-to coupling (`supply_chain/level3/crate_relay_l3.py`, as WP40-L2's trace gives it at `e90663c22`, "For L1's page") reads each echelon's books, each fact with a declared schema: a pipeline of whole numbers for a mail or a road, a whole number for a count. Before G2.3's round A, a mail of `()` or a road of `(6, "x")` set from outside reached the rule unchecked. Each is a tuple, so it passes the kind's shape (C-P1.13), and C-K2.3's cannot be determined never caught it. The rule raised, and the order's SHOULD guard warned with a code failure naming the coupling (C-K7.5): what answers was blamed for a value the world gave. Level 3 now tests each fact against its schema inside the answer, and the mail's length by hand, and answers cannot be determined (`test_a_malformed_fact_leaves_the_coupling_undetermined_not_failed`).

The case adds one point. A pipeline's length is not a shape under C-P1.13, and the posterior MUST that checks it runs only at the close. So a coupling's fact schema is the only place an order's check could carry it, if the base applied it. WP40-L2 reads the contract as silent, and reads C-K7.3 and C-K2.3 as asking that a fact outside its schema give cannot be determined, either handed to the coupling as such or with the coupling not called, never a code failure.

## 4. The media outlet's case

The coupling `TWO_RECORDS` (`media_outlet/level3/media_outlet3.py`) answers whether a subscriber's two records agree before a revoke. It declares a schema for each fact: `status` must be one of the game's statuses and `sub` one of the processor's subscription statuses ("active", "trialing" and the rest). `_facts` applies the kinds' declared shapes, so an integer reaches the coupling as cannot be determined, but text outside either schema reaches `reconcile` raw. WP40-L3 probed the game with its own re-test removed: the revoke over `sub="bogus"` was refused as not admissible. **A value outside its declared schema was read as false.** That is what C-K7.3 forbids for an unknown fact, reached here by a malformed one. The game re-tests both facts in what answers and answers cannot be determined, so each fact is tested twice, once by its kind's shape and once by hand.

This case shows the cost of the silence most plainly. The cases give three outcomes of one silence: in the guild a code failure, in the supply chain a code failure blamed on the coupling, and here a false answer.

## 5. The firm's case

The firm's conflict check (`firm/level3/firm3.py`, `conflict_check`) declares schemas for `client`, `adverse` and `matters`, and one for its answer. Only the answer's is applied in play. Its declared `matters` schema is `isinstance(v, Mapping)`, looser than what answers needs: `{"acme": 5}` and `{"acme": "bolting"}` pass it. Before G4.3's round A the first raised and the second was matched by substring, a verdict drawn from a value the schema let through. The coupling now tests that the matters are a mapping of sets of names, and answers cannot be determined otherwise (`test_matters_not_sets_of_names_cannot_be_determined_never_a_substring_match`, `test_the_conflict_check_with_the_matters_unreadable_refuses_never_a_crash`).

So all four games test their facts' form by hand: three re-apply a schema the base carries and never uses, and the firm also needs more than its declared schema says, which (a) alone does not give it.

## 6. The alternatives and the trade

- **(a) Tested and given as cannot be determined.** At the state check the base tests each fact against its schema. A fact outside it goes to the coupling as cannot be determined, with a reason naming the fact and the schema, never the value, as C-K7.3 does an unknown fact. The coupling is still called, and its answer stands.
- **(b) Tested, and the coupling not called.** A fact outside its schema gives the guard cannot be determined at once, naming the fact.
- **(c) Agreed at assembly only.** Assembly checks each fact schema against its kind's declared shape (C-P1.13). At run time only the shape applies, through C-K2.3.
- **(d) As today, worded.** The fact schema documents meaning only. What answers must test its inputs, and its fault is a code failure (C-K7.5).

| Criterion | (a) | (b) | (c) | (d) |
|---|---|---|---|---|
| 1. An unknown or malformed fact never reads as false, and never raises (C-K7.3; the 09:55 rule) | yes | yes | only where a kind declares a shape | no: it rests on what answers; a raise reads as the rule's fault (the guild, the supply chain), and a value outside its schema can give a verdict (the media outlet; the firm, past a loose schema) |
| 2. The refusal names the right party (C-K7.5, C-B2.5) | yes: cannot be determined names the fact | yes | partly, as 1 | no: code failure names the coupling for a fault in the reading |
| 3. The base composes nothing; the answer is the coupling's (C-K7 Interface) | yes: an answer that does not need the fact still stands | no: the base decides for the coupling | yes | yes |
| 4. What answers is free and hidden (a service or a model need not guard its inputs) | yes | yes | partly | no |
| 5. Agrees with C-K2.3's wrong-shaped observation and with `_facts` today | yes: the same path | partly | yes | no |
| 6. Carries what no kind's shape can (the supply chain's pipeline length) | yes | yes | no: only the shape applies | no |
| 7. Change to byoo | C-K7.4's text and test form; `_facts` calls the schema; no read set changes | as (a), and C-K7.3's "given to the coupling" bent | a new assembly check; a schema with no run-time effect stays | none |

**Robustness.** (b) would win only if a coupling must never see an unknown value, but C-K7.3 already gives it one, so (b) undoes a ruled behaviour. (c) would win only if every fact a coupling reads had a declared kind shape; the guild's `checks` has none, and the Interface places the schema with the coupling, from the user's ontology. (d) stands only if a reading's fault may be typed as the rule's, or read as false.

## 7. The pick and the smallest text (applied as written by the ACE's call, 23:20, C-K7.4 0.6)

**(a).** It is the design record's intent (S7's wrapper, invariant (2)) within the ruled refusal types, and it reuses C-K7.3's path, which `_facts` already takes for a kind's shape. It is one of the two readings WP40-L2 offers, and the one that leaves the answer to the coupling.

**C-K7.4** (C-K7, Version 0.5 to 0.6). After "A declaration missing one is refused at assembly.", add:

> At the state check, a fact whose value its schema does not pass is given to the coupling as cannot be determined, with a reason naming the fact and its schema, never the value, as an unknown fact is (C-K7.3); a schema that cannot test a value does not pass it.

Test form, appended: "A recording coupling stub over a fact whose value is outside its schema: it receives cannot be determined for that fact, with a reason naming the fact and no value; over a value inside it: the value."

Trace, appended: "<the ACE's call or his ruling>, WP40-decisions, <time> (`notes/mission-3/games/trades/c-k7-4-fact-schema.md`)". Revision line: "Revision 0.5 to 0.6 (<date>, <whose call>). C-K7.4 and its test form: a fact outside its schema is given to the coupling as cannot be determined."

C-K7.3, C-K7.5, C-K2.3 and the Refusals are unchanged: no new refusal type is added.

**Whose call.** The contract is silent, so the ACE rules (22:43). What moves: no read set changes, but some decisions do. A fact outside its schema, which today reaches what answers, would reach it as cannot be determined, so a refusal typed code failure can become cannot be determined, and a coupling that answered over a malformed value answers over an unknown one. By T5's test (a change that moves a clause's meaning is his, `WP35-decisions.md` 11:22, as `update-inputs.md` section 4 reads it), that may be a change of meaning, and then it goes to him. Against that, the text makes binding a schema the Interface already says "says what the fact means and what values it takes". That reading is the ACE's to make.

**The phase 4 base-defect line, numbered base defect 35:**

> **A coupling's fact schema is never applied** (WP40-L1, C-K7.4): `spec/logical/components.py::_facts` reads each fact through the kind's shape and never calls the fact's declared schema, so a value outside it reaches what answers.

## 8. The games, meanwhile

Each keeps its test of the fact's form in what answers, so no crash or false answer stands. Where the declared schema carries the whole form (the guild, the media outlet), each test stays and passes with the form test removed under C-K7.4 0.6; the firm and the supply chain's empty mail keep their checks. Nothing below level 3 is edited.

## 9. Losing options and what would reopen them

- **(b):** reopened if he rules that a coupling is never called over an unknown fact, which would change C-K7.3 too.
- **(c):** reopened if every fact a coupling reads must be a kind with a declared shape.
- **(d):** not reopened while the 09:55 rule and C-K7.3 stand.

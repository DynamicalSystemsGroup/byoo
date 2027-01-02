# Fresh design review round, 01 Jan 2027, 12:06

Four fresh consultants, each with one lens, read the design at dev after the layered-surface change. The chief engineer's standard for this round: fold the research in while making the design simpler and tighter; keep it easy to design and govern simple games; legibility is critical. Their advice is non-binding. This note records what they found, where they agree, and the ACE's triage. The fresh packet is built from it.

| Lens | What it did |
|---|---|
| A first-time designer | designed a neighbourhood tool library, with a committee that changes the rules, from the docs alone |
| Governance and control | checked every loop in the design figure, and the layered governance surface, against feedback control and the Viable System Model |
| Coherence and simplicity | audited the mission, the brief, the contracts and the glossary for drift, accretion and traceability |
| Software architecture | judged essential against accidental complexity, the engine first |

## Where they agree

1. **The engine should be a slot, not always on** (architecture; coherence; governance's loop-timing point). The sequencing note already says a game with no sequencing rule takes the null filling, each request closing its own batch in arrival order, which is what the base does today (`sequencing.md` section 6). Yet the brief says the engine sequences every move. Declaring the engine a slot, with the base as the default filling and CometBFT as the filling for games that declare sequencing, would:
   - keep a simple game on one process, with no second binary and no block store;
   - confine W-1 (a write replies queued) to games that declare sequencing, so a simple game keeps its atomic write;
   - remove the engine's conflicts with the mission (the non-goal of rebuilding state, R-12's dependencies, R-5's four results) for every game that doesn't use it.

   This reopens A1's reading and A3. It is his, as a flipped recommendation under the standing rule, with the old table kept.
2. **The contracts still contradict the engine they run on** (coherence; governance; architecture). A3 (b), a relaxation, resolves it for games that use the engine.
3. **There is no path for a designer** (first-time designer; coherence):
   - no guide, template or small example, and the examples are test fixtures;
   - a front door (`README.md`) still in Mission 2 vocabulary;
   - no statement of how a committee changes the rules;
   - no mark of what a simple game can skip;
   - near-synonyms that are hard to keep apart.
4. **The packet is not legible in one sitting.** It holds about sixty numbered items; about five are real choices once items whose option (a) is today's text go to an index, and duplicates merge (coherence).
5. **Adoption is a convention, and the design should say so** (governance; first-time designer). Nothing in the base enforces that a revision is adopted before use; the rules of change and the right to merge and release do. Fixed here (below).

## Other findings

- **Contracts that could fold** (coherence). C-K1 to C-K6 join pairs of parent contracts and could fold into them, and C-B4 into C-P5. That takes the count from 18 to about 11 or 12, keeping clause identifiers as aliases. A contract change, so his.
- **The response-path no-change claim** (governance; coherence). WP37's synthesis says nothing changes, yet H18 to H20 add one contract option, one mark and one word. Both reviewers recommend option (a) for H18 and H19; coherence also rates H20 later.
- **The mission was never amended** for the organisation, the response paths, the layered surface or the engine (coherence). This goes into the phase 3 amendment already waiting for him.
- **The engine's open points** (architecture, on WP28-U20's three): count the node as a new binary; restate C-B5.23 as one image with one supervisor; make the block store the custodian's. With the engine as a slot, all three apply only to games that use it.
- **Later:**
  - one evidence chain, not two (L-6);
  - the replay layer (F-13);
  - agent liveness read from the ledger;
  - the designer reading the gap between model and readings;
  - governance comparing its direct view with the report;
  - the README and the example games in glossary vocabulary.

## Fixed in this round (the ACE, under his 11:55 ruling)

- The glossary's *governance surface* now says governance keeps "the rest: the goals, the acceptable ranges, the roles, the resources and the rules of change". Before, roles and resources fell between the layers.
- The brief's "Who changes what" says a revision is not a move: it is proposed, adopted under the rules of change, then put into use. Nothing in the base enforces that order, and with automated delivery the right to merge is part of the governance surface.
- The figure gains the designer's "proposes" arrow to governance, and governance's arrow reads "adopts, adjusts".

## The fresh packet (outline)

1. One page: the figure; what is accepted; the few choices; what stays open.
2. His choices, about five. The first is the engine as a slot (and with it A3's shape and W-1's reach). The others come after it, merged as coherence proposes.
3. Defaults, phase 4 inputs, reopened records and rows to mark seen, moved to an index out of the decision path.
4. A table from each requirement R-n to its contract and test.
5. The designer's page for a simple game, before the design's acceptance.

## Carried into the packet after the round (from WP28-G7's review, 01 Jan 2027)

- **H13, H15 and H16 still stand on both fillings.** A game on the sequencing filling may leave C-P4.8 at its null. A base-filling game with a queued write also has a lone receipt. So their reach is not W-1's alone.
- **What counts as declaring sequencing (G-7 point 4).** As proposed, the C-P4 sentence would move a game that only restates a rule's null, or declares only a shorter bound (C-P4.11) or a span (C-P4.12), onto CometBFT. The ACE's default for the packet: the filling is chosen explicitly in the rig's binding. A rule that only the CometBFT filling can honour is refused at assembly on the base filling. Nothing is inferred from the rules.
- **Two senses of "null filling" (G-7 point 6).** Default: call the fillings *the base filling* and *the CometBFT filling*, and keep *null* for a single rule's null, as C-P4 and C-P4.7 use it.
- **"Slot" for the engine.** The glossary's slot is a game part the designer supplies, but the engine is chosen per rig. Default: say the engine is chosen in the rig's binding, a choice of the custodian with the designer, not a slot of the game. His ruling's substance is unchanged.

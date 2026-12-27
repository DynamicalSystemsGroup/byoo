# Couplings as typed oracles: patterns to borrow

An input to Mission 3's research sprint (phase 1, D-12) and design sprint (phase 3), for the coupling slot and the oracle hookup. It abstracts the patterns of the chief engineer's earlier policy-engine prototype, a private DSG repository, read for understanding on 27 Dec 2026. Nothing here is copied from it: the patterns are restated in byoo's words, and any example is synthetic. The first reading is recorded in `work-packages/MISSION-2-decisions.md` (27 Dec 2026, 13:20).

In the prototype's own terms these are "policies". In byoo's glossary, a *policy* is a player's way of choosing, so here they are couplings: conditions that link facts across slots or players, which the machinery checks.

## Patterns

1. **A typed fact space per kind of thing.** Each kind of thing is a class that declares its space of named facts as a class-level schema, checked when an instance is made. A fact outside the space is refused. This is a parameterised class in the ML-library sense: the schema is fixed by the designer, and instances carry values.
2. **Namespaced features.** A fact is addressed as *kind:fact*. A coupling's input vector is ordered by the declared schema, so the same coupling reads the same features in the same order every time.
3. **Relations as things in their own right.** A relation between things is itself a kind of thing, with typed constituents (for example two players in fixed roles) and facts of its own. This gives cross-player couplings, such as separation of duties, without special machinery.
4. **Write the rule, then fit an estimator to it.** The rule is written as a boolean expression over namespaced facts, and enumerated to its full truth table. A decision tree is then fitted to that table and verified to match it exactly. The result has a `predict` method, so a hand-written rule and a learned estimator meet the same interface. That is the oracle behind the coupling's contract, and it matches the ML-library analogy in `MISSION-3.md`.
5. **Equivalence by truth table.** Two couplings over the same facts are equivalent if their truth tables agree. This catches duplicates, and it checks a revision: governance sees whether a proposed coupling changes any outcome, and which.
6. **Glass box.** A coupling over a few facts can be shown as its truth table or its tree, so a person can read what it does.
7. **A batch over many things, with per-item results.** A set of couplings is applied to many things of one kind at once, with a result for each thing and each coupling. A failure in one coupling does not stop the others.
8. **Load with a schema check and a value check.** Tabular facts are refused if a declared column is missing or a value is not a boolean.

## Where byoo departs

- **Three values, not two.** The prototype treats a missing fact as false. byoo's couplings are three-valued (true, false, cannot be determined), and a fact that cannot be determined never counts as false (R-7). The truth table gains the third value, and the fitted estimator must answer "cannot be determined" where any needed input is undetermined.
- **Parse, never evaluate text.** The prototype runs the written rule through the language's own evaluator. byoo parses it into a syntax tree over the declared facts, and refuses any name outside the schema.
- **Refuse, don't adapt.** Where a fitted tree's features differ from the coupling's schema, the prototype warns and adopts the tree's features. byoo refuses, naming the difference. Where a coupling fails, it returns a typed refusal, not an error string.
- **Size.** A full truth table grows as 2ⁿ (3ⁿ with three values). Couplings stay over a few facts, which also keeps them legible; a larger one needs a different check of equivalence, chosen in the design sprint.
- **An explicit registry.** The prototype finds kinds of thing by inspecting subclasses. byoo declares them in the game, so a game's kinds are what its declaration says.

## For the sprints

- **Research (phase 1):** compare this pattern with existing tools for typed boolean rules and their equivalence, such as decision diagrams and SAT or SMT checks, and with scikit-learn's estimator interface as the oracle contract. Keep the stack lean (G10).
- **Design (phase 3):** the coupling slot's contract carries a typed fact space, three-valued evaluation, a `predict`-style oracle interface that hand-written and learned couplings share, an equivalence check for revisions, and a glass-box rendering.

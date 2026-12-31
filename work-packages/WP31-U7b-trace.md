# WP31-U7b: trace of 7.1's text to his ruling

Request 7's question 7.1, as he ruled it on Thu 31 Dec 2026 at 09:51 (`work-packages/MISSION-3-decisions.md` and `work-packages/WP31-decisions.md`, cited by time; his words are there and are not repeated here), written as contract text for his review (Thu 31 Dec 2026, 10:04). The ACE's reading at 09:51 is request 7's option (d), the fourth form and several rules per action, with his addition that a rule is bound either universally or contextually, both declarable. Nothing under `spec/`, `tests/` or `scripts/` changes: `spec/` follows his sight of this text. Marked **for his explicit sight**: the departures his ruling makes, and the points where the writer read the ruling.

## Versions

| Contract | File | Before | After |
|---|---|---|---|
| C-P3 | `parts.md` | 0.2 | 0.3 |
| C-K4 | `couplings.md` | 0.3 | 0.4 |
| C-B5 | `adapter.md` | 0.9 | 0.10 |

The design record's Contracts table (`notes/mission-3/design/README.md`) follows the three Versions, so that its check stays true.

## The ruling, clause by clause

| Ruling (09:51) | Clauses | Note |
|---|---|---|
| (i) The fourth form: a weighted change at most minus a declared coefficient times a declared scale, so a change of zero is refused | C-P3.5; C-P3's Interface and Refusals; C-K4.3; C-K4.7; C-K4's Refusals | The coefficient and scale are declared positive, as request 7's option (b) states them; without that, zero would not be refused. A rule of the fourth form lacking either is refused at assembly naming the rule |
| (i) A change of zero is refused under the fourth form only | C-P3.5; C-K4.7 | 2.2's admitted change of zero (30 Dec 2026, 14:17) now holds for the elementwise and directional forms, as request 7's option (b) said it would |
| (i) The weighting, coefficient and scale are declared in the vector | C-P3.5; C-P3's Interface; C-K4.4 | The coupling names rules only, never a weighting, coefficient or scale (C-K4.4) |
| (ii) Several rules per action, each with its own weighting, a move admitted only if every one holds | C-P3.5 (several rules over one or more potentials, item 2, 08:32); C-K4's Interface (an entry names one action and one or more rules); C-K4.3; C-K4.7 (refused when any fails, each broken rule named); C-K4's Refusals | |
| His addition: a rule bound universally (every action of the game) or contextually (only the actions it is bound to), both declarable | C-K4's Interface; C-K4.2; C-K4.3; C-K4.5; C-K4.6; C-K4.7 | A universal rule needs no entry per action; a contextual rule binds the actions whose entries name it; an action's rules are its contextual rules and every universal one. **For his explicit sight**: this is his addition at 09:51, beyond request 7's four options, and is said so in C-K4.3's trace and C-K4's Revision line, and in C-P3's Revision line |
| The fourth form departs from mission G4's three settings | C-K4.3 (the coupling now adds no fifth, where it added no fourth); C-P3.5's trace; both Revision lines | **For his explicit sight**: a departure his ruling makes. `MISSION-2.md` (G4) and `MISSION-3.md` are cited, not edited |
| The fourth form beside C-K4.8's reserved setting | C-K4.8 | The acceptable-range gate's further setting stays the chief engineer's at M5; the fourth form is said not to be that gate, as request 7's option (b) set it apart |
| An action may carry several rules (consequence) | C-B5.10 (applies each of the action's rules); the matrix's row 2-3 in `couplings.md` (under which rules, each bound universally or to named actions; it may bind no action) | Wording only. C-B5.10's "the declared rule" assumed one; C-B5 is beyond the brief's list but its singular would contradict C-K4. The matrix row is unversioned data restating C-K4 |

## What is called, and when, under a universal rule (C-K4.5, C-P3.6)

From the text as it stands, with nothing invented: the estimate runs where C-K4 requires one and the state check's first stage allows (C-B5.7, C-B5.10); for a listing, only for actions the role check holds, and whether every row's estimate is computed at once or on request is phase 3's (`adapter.md`, settled point 14). A universal rule binds every action, so each act of any action, once its first stage allows, calls the oracles its estimate needs; a listing calls them as point 14 says. One estimate of the change in V serves all of an action's rules (C-K4's Interface offers the estimate for the one proposed action, and each rule is applied to it). C-K4.5 now says an action is estimated by nothing only where no rule binds it: no entry names it and no rule is universal.

C-P3.6 is not changed. It does not say "estimated by nothing": it says V is computed only where the process calls for it, and its test form's premise, no action requiring an estimate, still reads right, since a universal rule is a call for an estimate on every action and C-K4.5 says when none is made.

## The sequencing engine (WP30's design, read at `WP30-U3a`, `notes/mission-3/design/sequencing.md`)

What was checked: its twelve functions and section 7, the eight rules the ledger slot declares (when a batch closes, what a late item meets, the precedence, the priority among signal kinds, per-actor order, the span of a spent identity, what a player sees of its waiting requests, what a batch's requests read).

- **No collision.** Neither *universal* nor *contextual* appears in it. Its rules are a different kind in a different slot: declared in the ledger slot, naming no role, metric or other part (C-P4.5), reading no payload and no state of play, and bound to no action. An improvement rule is declared in the metric vector, bound to actions by C-K4, and read against the estimate, which reads the state of play. C-K4's Interface says that an improvement rule, universal or contextual, is not one of those sequencing rules.
- **Where they meet.** E-8, a request's resolution, runs the state check, whose second stage is this estimate; E-8 already takes "the metrics through C-K4" as a rule source. C-K4's Interface gains that cross-reference. It names E-8 and the sequencing engine's design without the file's path, since the file is not yet on `dev` and the contracts' pointer check (`tests/scripts/test_record_pointers.py`) refuses a missing file; the path can be added when WP30's design merges.
- **For his explicit sight (observation, not changed).** The ledger slot's eighth rule lets a batch's requests all read the state the batch's signals left. Under it, every move of a batch is estimated from the batch's opening, not from the state its predecessors in the batch leave, so the fourth form's bound (each admitted move lowers the potential by at least the coefficient times the scale, `potentials-check.md`) holds per move against that opening, not along the realised run. Under the null reading, play stays a sequence of unilateral moves, as E-8 says the convergence results assume. This is WP30's to weigh.

## The potentials check's gaps

| Gap | Closed in text by | `spec/` that follows his sight |
|---|---|---|
| P1: rule (ii) not expressible (no coefficient, scale or such form) | C-P3.5 (the fourth form, its coefficient and scale in the vector, zero refused); C-K4.3 (the form admitted); C-K4.7 (its refusal) | `spec/logical/declarations.py::Rule`, `spec/logical/declarations.py::FORMS`, `spec/logical/oracles.py::rule_holds`; the rule (ii) cases of `tests/contract_examples/test_contract_potentials.py` lose their expected-failure mark |
| P2: one action cannot carry a rule for each of two potentials | C-K4's Interface (an entry names one or more rules); C-K4.3; C-K4.7 (refused if any fails, each named); C-P3.5 (several rules, each its own weighting) | `spec/logical/declarations.py::Action`, `spec/logical/oracles.py::rule_verdict`; the both-at-once cases lose their mark. The universal binding has no declaration in `spec/` today: where it is declared is the spec unit's |

Request 7 is not edited: its Ruled row is the records unit's. It cites C-P3 (Version 0.2) and C-K4 (Version 0.3), as asked.

## The writer's readings

| Point | Where | Reason |
|---|---|---|
| A universal rule binds every action the rules declare, a read declared as an action included | C-K4's Interface; C-K4.5 | **For his explicit sight; not settled by the text.** A read declared as an action passes the action contract (C-B5.5, C-K1.7), and its estimate is a change of zero, so a universal rule of the fourth form would refuse every such read. The glossary says a read is a query, not a move, and a rule judges a move's expected change, which suggests a universal rule binds the actions whose calls are moves; the contracts do not say which, so the text states his words (every action) and the question is his |
| A rule both universal and named in an action's entry | C-K4's Interface ("its contextual rules and every universal one") | Not refused and not counted twice in effect: a rule that holds, holds once. The text does not say whether such a declaration is refused at assembly; nothing in the ruling asks for a refusal, so none is added. Flagged |
| One estimate serves all of an action's rules | C-K4.5 | C-K4's Interface offers one estimate for the one proposed action; each rule is applied to it |
| The binding is the coupling's, not the vector's | C-K4's Interface | Binding a rule to actions joins the rules and the metric vector, which is C-K4's (C-K4.1); the vector names no process element (C-P3.7), so a universal rule is declared in the coupling, needing no entry per action |

## Words

*Universal* and *contextual* are his, used in their everyday senses; they are not glossary entries and are not coined as terms. *Bind* is used as a verb in its everyday sense, as the contracts already use it (C-P3.7, K-S3); the glossary's *binding* (what fills a game's slots and hookups for one rig) is not meant. The glossary does not change, as request 7's option (d) said.

## Flagged and not changed

- C-B2's Interface (`bindings.md`, "Not here") says which actions need an estimate "and under which rule" is C-K4's. It reads generically and cites C-K4; C-B2 is being revised by WP31-U7a for 09:51's other ruling, so it is left to avoid two Version raises in flight.
- E-8's rule-source line in the sequencing engine's design could name universal rules; that file is WP30's.
- Request 7's evidence and options cite the contracts as sent; not edited.

## Test forms that become tests after his sight

C-P3.5: the fourth form with coefficient 0.5 and scale 2.0 (changes of -2.0 and -1.0 admitted; -0.75, 0.0 and +1.0 refused); a fourth-form rule without a coefficient, or with a scale of zero, refused. C-K4.3: a universal rule the vector does not declare, refused; two rules in one entry, and a universal rule with no entry, assemble. C-K4.4: a coefficient planted in an entry, refused. C-K4.5: with a universal rule and no entry, every action adds the estimate's calls; two rules add one estimate's calls. C-K4.6: an action bound only by a universal rule has the same rules for two actors. C-K4.7: two directional rules over two weightings, one rising, refused naming it; a universal rule beside a contextual one, refused when either fails, naming it; under the fourth form, an unchanged move refused.

No private source was opened.

# A measure over a window of weeks (C-P3 and C-K3), met in the supply chain

| | |
|---|---|
| **Status** | WP40's D-4 page for one finding met as *cannot be said directly* at level 2 and said at rung 0 at level 3 (unit L2; `work-packages/WP40-scope-of-work.md`, G5, D-4, R-6, defaults 7 and 8; the G2.2 review in `work-packages/WP40-decisions.md`, 21:08, naming this page as owed). It changes no contract and proposes no contract text: it proposes one guide line. Written on Fri 01 Jan 2027 from 23:10 (`TZ=America/New_York date`); the trace is `work-packages/WP40-L2-trace.md` |
| **Finding** | The crate relay's F-5 (`notes/mission-3/games/supply_chain/friction.md`), friction note 6 of WP40-G2.1, G2.2 and G2.3 |
| **Read at** | WP40-G2.3's tip `129c5317f`: C-P1 and C-P3 (Versions 0.8) in `parts.md`; C-K3 (0.4) in `couplings.md`, under `notes/mission-2/architecture/contracts/`; `notes/mission-3/games/supply_chain/level3/crate_relay_l3.py` |
| **Ladder** | WP37's (`WP37-scope-of-work.md`, defaults 5 and 6): rung 0, the machinery as built, with a guide; rung 1, a component filling existing slots; rung 2, a widened contract; rung 3, a new slot. It stops at the first rung that meets the need |

## 1. The need

The genre's central measure is amplification: the ratio of the spread of an echelon's orders to the spread of its customer's, over a run of weeks (CDKS, p. 8, in `notes/mission-3/games/supply_chain/spike.md`, section 2.2). It is a measure of a trajectory, not of a state.

A measure reads the state handed to it by the coupling C-K3, "the state now" or the state as if an action were actuated (C-K3.6), and nothing else (C-K3.5: "The oracle receives its states from the base only, by these bindings"). No clause gives a measure the states of past weeks. So at level 2 the measure could not be written over the state of play, and the README left it out (friction note 6).

## 2. The ladder

**Rung 0: the machinery as built, with a guide.** The window is a fact of the world model. Level 3 declares `order_window` (shape: a tuple), the last 8 weeks of the demand and the four orders. The close's move update, one week of the laws of motion, pushes the week's row and drops the oldest, one line beside the pipelines' own push and pop. The close's posterior MUST, `books_balance`, checks the window's form (8 rows of 5 whole numbers), since its length is not a shape (C-P1.13). The measure `amplification` reads the fact through C-K3's binding and returns the unknown mark for a window missing, malformed or too large to measure. Cost: one fact, about 25 lines, and the window is a written fact kept at a source of record, the order desk. **It meets the need.** The window's value is in the state of play, so the check, the replay and the ledger read it like any other fact.

A second form at rung 0 would be a derived kind (C-P1.8), the window computed by the system of record that keeps the orders. C-P1.8 allows it, but `spec/` has no form for a derived kind (base defect 33), and the game's stand-in world computes nothing, so level 3 uses the written fact.

**Rungs 1 to 3 are not reached.** For the record: at rung 1 a measure keeping its own history would be a store outside the state of play, against C-K3.5 and replay; at rung 2, C-K3 widened to bind a measure input to past states; at rung 3, a slot for trajectories. None is needed while the window can be a fact.

## 3. The pick and what rung 0 owes

**Rung 0, the window as a fact the period's closing move writes.** Nothing in byoo changes. What rung 0 owes is the guide (WP37, default 6): a designer meeting a measure over time will look for a window form in C-P3, find none, and may conclude it cannot be said, as G2.2 did.

**Proposed guide line**, which by the ACE's ruling goes to phase 5's guides and is listed on WP40-K's cross-case page, for the designer's page beside T6's line on metrics (`docs/guides/simple-game.md`, "Roles, metrics and a ledger"):

> A measure reads the state at one time. For one over a window of periods, keep the window as a fact the period's closing move writes, shaped and checked by a posterior guard, and let the measure read it.

## 4. What would reopen it

- A window too long to keep as a fact, where the trajectory lives at a system of record and only a summary is read: the derived kind (C-P1.8) then carries it, once `spec/` has the form (base defect 33).
- A measure over the trajectory of the check itself (each decision's posterior, not the state of play): rung 2, C-K3 widened, with his call if it changes what a measure may read.

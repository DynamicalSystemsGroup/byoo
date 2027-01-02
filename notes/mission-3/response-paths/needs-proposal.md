# What byoo must support under stress: a proposal of needs

**Status.** The list of needs is approved by the chief engineer, with two clarifications
(`work-packages/MISSION-3-decisions.md`, the row of his approval), written into the section that follows. It names
needs, not mechanisms. Research on approaches comes next, then the smallest byoo code, then tests with sample
organisations that exercise each need.

## His clarifications

- **Not everything happens inside the game.** A need may be met outside it. The first loop of governance, for example,
  is the game's continuous analysis and publication reporting out, the game designer adjusting the design, and the
  adjustment reaching the game through the custodian's integration and delivery. That loop already exists in byoo's
  terms (CA/CP, revision, CI/CD).
- **A heavy penalty on change.** Changes that byoo would need in order to support games with these extra kinds of
  policy, or extensions of policy, are penalised heavily. Where possible, each need is met by a way of using the
  machinery already built.

## Frame

A byoo game is part of an organisation, not all of it: its computational policy and ledger machine, built on an
executable specification. byoo supports a need when an organisation can build it from byoo's slots and their
contracts; the organisation keeps what belongs to it (for example the decision to shut down, notice to outside
parties, and the outer limits it answers to). Two constraints hold for every need:

- **The bare game is unchanged.** A game that uses none of this declares nothing new and behaves as today.
- **Smallest set.** Existing slots first, a widened contract next, a new slot last.

The needs follow the chief engineer's layered model: adaptation inside the game, adaptation onto the game, governance
on the designer and custodian, and, inside the game, the nominal situation, the response paths and graceful
degradation. The custodian's own operational safety is added as a level of its own.

## The needs

| # | Need | What it means in play | Whose | Today |
|---|---|---|---|---|
| N1 | **Know the state of play against its envelope** | Play's status against each acceptable range is known continuously, and the record shows it | game; governance reads | covered |
| N2 | **Warn before a limit is crossed** | A grade short of the limit, so that detection and correction happen while play is still inside it | game | in part (a pattern) |
| N3 | **Respond inside the game** | When play deviates, the game's own rules bring it back: who may act, with what, and recovery that stays possible under the fault that called for it | game | in part |
| N4 | **Report and escalate** | Anyone affected can report a problem; it is triaged; whoever can act is reached, and the reach is acknowledged | game, with the organisation | in part (WP36-T2) |
| N5 | **Degrade gracefully** | A safe state defined in advance, reduced service rather than a stop, reachable across the whole game quickly | game; custodian may trigger | in part |
| N6 | **Wind down in order** | Stop admitting, let outstanding actuations settle, close the record provably, hand off | game and custodian; the decision is the organisation's | missing |
| N7 | **Adapt inside the game** | Bounded settings (a quota, a threshold) changed by granted moves, within bounds set from above | game | in part |
| N8 | **Adapt onto the game (release control)** | The designer specifies a change, the custodian enacts it: versioned, with a defined boundary for moves in flight, a way back, and exact replay across it | designer and custodian | in part |
| N9 | **Govern the designer and custodian** | Governance supervises; it adopts or refuses changes, and a dispute between the two is settled by a role the governance game declares, with a record of revisions and proof that what runs is what was adopted | governance | missing as a form |
| N10 | **Keep operating safely as custodian** | Known behaviour when a hookup or the ledger is down; a visible posture (running, reduced, draining); the record's integrity checkable by someone other than the custodian | custodian | in part |
| N11 | **Learn** | What incidents and analysis find feeds back into revisions | designer and governance, through N8 and N9 | in part (by name only) |

"Today" is the reading of the stress review (`notes/consultations/stress-review-adaptive-layers.md`) and the VSM
review (`notes/consultations/vsm-byoo-substrate.md`), not yet tested.

## The plan after his approval

1. **Research approaches for each need:** prior art (WP37's A1 and B1 pages, WP36-T2); for each need, first whether it
   is met by using the machinery as built, inside the game or outside it through the loop above; only then a widened
   contract, then a new slot, each carrying a heavy penalty.
2. **The smallest byoo code:** only what the picks require, as proof code first (phase 3), with any contract text
   proposed to him.
3. **Tests with sample organisations:** each need exercised by at least one scenario on byoo's example games (the
   extended fishery first; the dock gate, the review desk and the tender for variety), including stress scenarios
   (a sensor lost in a collapse, a release while moves are queued, a custodian outage, a bad release, a dispute over the
   pair, an adversarial player at an edge, cascading degradation).

WP37, already running, becomes step 1; its scope would be re-cut around the approved needs.


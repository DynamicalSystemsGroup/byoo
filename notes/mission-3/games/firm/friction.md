# The firm: friction log

| | |
|---|---|
| **Status** | WP40's D-3 for the firm (unit L4; `work-packages/WP40-scope-of-work.md`, G4, D-3, R-5, R-6, R-11, defaults 7, 8 and 15). Written on Fri 01 Jan 2027 from 23:12 (`TZ=America/New_York date`), on branch `WP40-L4`, cut from WP40-G4.3's tip `b67c5c960`; the trace is `work-packages/WP40-L4-trace.md` |
| **Sources** | The spike ([`spike.md`](spike.md)); the friction notes and "Left for the friction log" of the level traces (`work-packages/WP40-G4.1-trace.md`, which carries the paused G4 commit `a7796a41f`'s notes, `WP40-G4.2-trace.md` and `WP40-G4.3-trace.md`); the [README](README.md); `WP40-decisions.md`'s rows for T1 to T6 and the firm's reviews (18:47, 21:11, 22:41, 23:03); the candidate's base defects (`notes/mission-3/design/candidate.md`, section 4) |
| **Contracts** | Level 3 is written against C-P1 0.8, C-P2 0.11, C-P3 0.8, C-P4 0.11, C-P5 0.2, C-P6 0.1, C-K1 0.2, C-K2 0.7, C-K3 0.4, C-K5 0.3, C-K7 0.5, C-B1 0.8, C-B2 0.9 and C-B4 0.2 |

**How to read it.** A row's kind is one of four (default 7): *said plainly*, *said with effort*, *cannot be said*, and *defect*, where the contract contradicts itself or the glossary, or is silent where the game forces an answer. The kind judges the contract (the ACE's rule, relayed by PM15). Where the contract says a thing plainly and `spec/` lags, the row is said plainly or said with effort, by what the designer had to do, and the base defect's number is in "where it went". *Defect* is kept for the contract itself failing. *Cannot be said* is kept for a finding that needs rung 2 or 3, a contract change; one met at rung 0 or 1 is said with effort, with its rung (the ACE's rule). Each row is given its final state at the highest level that met it; its history is kept only where it matters. The judgement is made against the spike's action situation, Ostrom's unit of analysis, as distinct from byoo's *situation*: a small engineering or law practice, with partners, staff and clients, a practice-management system as the system of record, and work assigned from above (spike, sections 3 to 5). F1 to F8 are the second 16:50 row's eight concepts, in the spike's numbering.

## 1. Findings

| Id | What the designer tried to say | Clause | Kind | Judgement in context | Where it went |
|---|---|---|---|---|---|
| L4-1 | Refuse an assignment past the assignee's free hours. This reads every item's holder and hours, and at level 3 also the firm's matters, the calendar's date and the board's licences | C-P2.6 (the whole prior state), against `spec/`'s `GameDeclaration.records` (the move's case only) | said with effort | Fit in the contracts, but costly in `spec/`. Level 1 put the holder in the stage, one stage per person. Level 2 has the records derive `staff` onto every item's case. Level 3 derives four kinds that way, and carries each engagement on its items, not on a case of its own. The core holds at every level. But the derived kinds are the largest single cost in the firm's code, and the engagement's placement is forced, not chosen | Base defect 15 |
| L4-2 | Keep who holds an item as a fact a move writes, in a bare game | C-P1.9, C-P1.11, C-P2.6 (the prior is what was observed) | said with effort | Level 1's holder note (the G4.1 review's gap (a)) was a misreading. The prior is observed, so a fact a move writes is read back through a sensor, one kit sensor per game (T2). For the firm the sensor alone would not have been enough, since capacity was still blocked by L4-1. Fit: the reading is deliberate, and it suits a firm whose system of record keeps the holder (F7) | [`trades/c-p2-6-prior.md`](../trades/c-p2-6-prior.md) (T2), cited |
| L4-3 | Who holds an item, at level 1 | C-P2.3, C-P2.4 | said with effort | A position has no holder, and should not, since C-P2.4 keeps domain facts out of the process. So stages named `with <person>` multiply, each listed in `at` and `scope`, and a new person is a revision. Level 1 only: level 2 moves the holder into the records. Fit for a simplistic level with three people, not for a firm's roster | Section 4 (L4-12) |
| L4-4 | Name the guard that refused a move; refuse a move its item's stage does not afford | C-P2.5, C-K2.3, C-P2.8 | said plainly | Each refusal names its guard (`qualified`, `has_capacity`). Assigning an item already held, or done, is not afforded, with no guard. Carried unchanged to level 3 | — |
| L4-5 | Partners assign from above, and staff cannot | C-K1.4, C-K1.5, C-P5.4, C-P5.5 | said plainly | A stage-scoped grant (partner, `assign`, open) says it with no guard. The firm's hierarchy needs no role hierarchy, which C-P5.5 leaves out. One odd reading: a move off its stage is refused for the role before affordance is checked, so `release` on an open item reads "not permissible". That is what C-K1.5 says. At level 1, with no roles slot, anyone with a card may assign (C-B4) | — |
| L4-6 | "Only the assignee delivers"; "the reviewer is not the assignee" | C-P2.6 0.9, C-K2.3 0.7, C-B5.8, C-B5.9; C-K1.4 | said with effort | Cannot be said at C-P2.6 0.8: a guard saw no actor, and C-K1.4's grant names no parameter or case. T1 met it at rung 2a, and his ruling was applied in T4, so the contracts now say it plainly. `spec/`'s `Belief` has no actor yet. Levels 2 and 3 check the reviewer the caller names, marked *said so*, with two `gap` tests that each turn by adding one guard. Fit in the contracts. Meanwhile the game trusts a name the caller can misstate, which a firm's separation of review cannot accept | Base defect 18; [`trades/c-p2-6-actor.md`](../trades/c-p2-6-actor.md) (T1), cited |
| L4-7 | Every agent acts inside a scope a person granted (F5) | C-P5.5 (no delegation); C-K1.4 | said with effort (rung 0) | Not as a grant: a grant names a role, an action and a stage, and C-P5.5 has no delegation. It can be said as a fact in the records that a person's move writes, read by a MUST over the actor's subject, with no contract change, once `spec/` follows C-P2.6 0.9. Not built: every player in the firm game is a person | [`trades/c-p5-5-granted-scope.md`](../trades/c-p5-5-granted-scope.md), new; its listing is base defect 18 |
| L4-8 | An override kept, with its reason (F5) | C-P2.5, C-P4, C-K5 | said with effort (rung 1) | At level 3, `suits_level` is a SHOULD, and a partner who passes it gives an optional `reason`, which rides in the firm record with the move. To require a reason would take a MUST over the same test and the parameter, which a condition can read; the designer left it free. The two MUSTs R-4 requires cannot be overridden, as the spike's question 3 expected | — |
| L4-9 | The records win over the game; two partners on one person's last free hours | C-B1.2 to C-B1.4; WP40 default 2 | said plainly | An outside change between check and write leaves the move stale (F7). Two partners are played in arrival order on the base filling: the second is refused for capacity or found stale, and the two are never both admitted (spike, question 5). No sequencing rule is declared and no node is run | — |
| L4-10 | Measures naming their outcomes; one record for partners, reviewer and staff | C-P3, C-K3.1, C-K3.3, C-P4, C-K5 | said plainly | Utilisation (level 2) and the cost of inaction (level 3) each name what they stand for. One ledger rule sends each decision, with the move's note, to the firm record (F1, F3, F4) | — |
| L4-11 | A metric over a roster the records cannot give | C-B2.5, C-P3; `spec/logical/oracles.py`'s `inputs` | said plainly | The same unreadable roster is *cannot be determined* to the guards and *malformed measure output* to the metric (the level 2 and level 3 tests), since `spec/` hands the measure None. The contract types it plainly, and the designer did nothing beyond it; the wrong type is base defect 29's face. Fit enough, since both refuse. But a partner is told the measure is malformed when it is the records that are | Base defect 29 |
| L4-12 | Add level 2 to level 1 | C-K3.1, C-K3.3, C-P2.4; F7 | said with effort (R-11) | Level 2 replaces level 1's lifecycle rather than extending it. A metric binds kinds and names no stage, so utilisation cannot read hours held in stage names, and the holder belongs in the system of record. No line of level 1 is edited, and its roster and work list are reused; its rules are not. Level 3 extends level 2: its `tau` wraps level 2's | Section 4 |
| L4-13 | Reuse the level below's binding | the guide's `rig()` shape (`docs/guides/simple-game.md`); not a contract | said with effort | Level 2 writes level 1's reply line again (8 lines), since it lives inside `rig()`'s closure. Level 3 reuses level 2's `said` whole, but rewrites `Firm.__init__` and `identify` (25 lines), since level 2 binds its records and credentials inline | Section 4 |
| L4-14 | The conflict check (H5) before an engagement opens | C-K7.1 to C-K7.3, C-K7.5 | said plainly | A coupling over the move's client and parties and the firm's matters answers `conflict_free`, a MUST. It needs `posterior=True` to read the move's own client. It settles the spike's question 10: a coupling over facts the records bring in, not an oracle | — |
| L4-15 | Declare the shape of the matters the conflict check reads | C-K7.4 (0.5) | defect (contract silent) | C-K7.4 0.5 required the fact schemas at assembly but said nothing of what they do in play, and `spec/` tests only the answer against its schema (`components.py`, `ask`). So `conflict_check` tests the matters' shape itself, and answers cannot be determined. The guild and the supply chain met the same silence. The ACE filled it as C-K7.4 0.6: a fact its schema does not pass reaches the coupling as cannot be determined | [`trades/c-k7-4-fact-schema.md`](../trades/c-k7-4-fact-schema.md) (L1's), cited; C-K7.4 0.6; base defect 35 (`spec/` applies no fact schema) |
| L4-16 | The staffing and deadline plays, shown to partners | C-P6.1 to C-P6.7 | said plainly | Three plays, addressed by role and stage, reach a partner's listing and no staff row. The base enforces none of them | — |
| L4-17 | Licences from a second system of record, the board | C-B1 ("any number of adapters"); the kit's actuator | said with effort | The kit's one actuator tests every token a check read against one world (`world.record`). So the practice records answer `licences` with the board's record and token, or else every assignment is stale. Level 2's derived `staff` met the same trap (the G4.1 review's item (d)), and the records answer it at `world.record` themselves. This is kit note (a) | Base defect 17 |
| L4-18 | Billing while the intake is down | C-B1.14 | said plainly | `bill` stays queued, and no receipt is invented | — |
| L4-19 | A posting the intake declines with a numbered error (S16) | C-B1.7, C-B5.27 | said with effort (rung 0), not exercised | The decline can come back as a late receipt, and its error number as a billing record a sensor reads. Not built, since the `billable` guard and the computed total leave no such error reachable. This is kit note (b), which is not a kit gap | — |
| L4-20 | Warn inside the deadline band, and respond to it | C-P2.5 | said plainly | A SHOULD NOT (`near_deadline`, three days) warns `not met`, naming the guard. The response inside the game is `release`, a partner's move. These are N2's and N3's shapes (`notes/mission-3/response-paths/synthesis.md`) | — |
| L4-21 | A deadline's cost of inaction, rising as the deadline nears (F2's time) | C-P1 (laws of motion), C-K4 | said with effort | The spike's sketch has a law of motion over time. But the firm's time is the calendar's date, a record that changes from outside, not the resolution's index. So it is said as a second metric over positions, hours, due dates and `today`, with the designer's weights. Fit: a partner sees the cost, though nothing in play moves by it | — |
| L4-22 | Weigh utilisation and the cost of inaction together | C-P3.8 | said plainly, not used | A potential is allowed, not required. The sources keep the measures apart, as a scorecard with judgement beside it (S21; F3), so none is provided | — |
| L4-23 | A malformed amount from an outside change (hours, time, a rate, a status) | C-K2.3, C-B5.9, C-K7.5 | said plainly | A condition whose reading fails is cannot be determined, with its reason (C-K2.3: "an answer malformed or failed"), which refuses a MUST (C-B5.9). A coupling that raises is a code failure, so the conflict check answers cannot be determined instead. The game's own derivations (summing hours) guard with `_amount`. The overflow of `math.isfinite` on `10**400` is base defect 34's pattern | Base defect 34 (the `spec/` face), cited |
| L4-24 | A credential that is not text | C-B4.1, C-B5.29 | said plainly | The contract gives a refusal. `spec/` raises `ValueTypeError` before `play()` at every level instead, and the designer can do nothing about it in the game | Base defect 16 |
| L4-25 | A case given as a list; a move admitted but never applied | C-B5.25 (how a move ends); the guide's `play()` (amendment 2) | said plainly | The contract says how a move ends; the fault was the designer's page. The firm's copy of `play()` crashed on a case given as a list (G4.1's round B), and the same page read "admitted" for a move never applied (the ACE, 18:46). Fixed in the guide, test first, and taken into level 1 | WP40-T3 and T3b (`work-packages/WP40-T3-trace.md`), taken in by WP40-L1b |
| L4-26 | Build and deploy level 1 | the guide's path (default 17) | said plainly; phase 4 waits | 1 file, 127 lines and 4 commands from an empty folder, beside the fishery's contract example at 2 files, 314 lines and 4 commands. `PYTHONPATH` and `--project` stand in for an installed package | [`level1/DEPLOY.md`](level1/DEPLOY.md) |

**Sum of the rows by kind:** 26 rows: 14 said plainly, 11 said with effort, 0 cannot be said, 1 defect (a contract silence, L4-15).

## 2. The shape of allocation

The firm assigns from above (16:51, 16:52): a partner picks the item and the person, and the game checks the person. The contracts carry this shape most directly of the two shapes:
- **Who may assign** is the role check. A grant of `assign` to the partner role, at the stage `open`, says it with no guard (C-K1.5), and the check reads nothing of the state of play (C-P5.4). The firm's hierarchy lives wholly in the grants, so the absence of role hierarchy (C-P5.5) costs nothing.
- **Whether this assignment fits** is the state check: MUST guards over facts the records bring in. These are qualifications and free hours (the core, from level 1), the board's licence (level 3), and, as warnings, the level of work and the deadline band. The two checks commute and stay apart (C-B5.8).
- **The assignee is a parameter, not the actor.** So the firm's core needed no actor in a guard at level 1, where the guild's claim needs the claimant, who is the actor (`trades/c-p2-6-actor.md`). In the firm the actor matters only for separations: the assignee delivering, the reviewer not being the assignee (L4-6), and a granted scope (L4-7). The spike's question 4, a partner assigning to themself, is not built. Under C-P2.6 0.9 it would be a guard of the same form.
- **Capacity is a constraint over the whole firm,** though each assignment is checked one item at a time. The contracts give a guard the whole prior state (C-P2.6); `spec/` does not (L4-1). Concurrent assignments are kept safe by the conditional write (L4-9), with no sequencing rule.
- **Not a move: a staffing plan weighing every item at once.** The base plays requests one at a time in arrival order, and the staffing play guides partners (C-P6). No source in the spike asks the game to assign in batches, and F8 keeps it out.

**Judgement.** Fit for a small firm. The core is 127 lines at level 1, and the refusals R-4 requires are plain MUSTs with named refusals. Allocation from above strains only where the firm's constraints span cases (base defect 15) and where a separation of duty names the actor (base defect 18). Both are `spec/`'s, not the contracts'.

## 3. The two 16:50 rows, concept by concept

The first row names the firm's traditional features; the second gives F1 to F8. *Level* is where the concept was first carried.

| Concept | State at level 3 | Level | Why |
|---|---|---|---|
| Partners and staff (first row); people with qualifications, roles and capacity (F2) | carried | 1, with roles at 2 | R-4's two refusals (L4-4) |
| Hierarchy (first row); authorities, each role's scope (F2) | carried | 2 | Stage-scoped grants per role (L4-5) |
| Allocation policies (F2) | carried | 1 | Partners assign under two MUSTs; level 3 adds a licence MUST and two warnings |
| The decision cadence (F2) | left out for simplicity | — | The base filling plays requests in arrival order, and no source asks for more (L4-9) |
| Time: deadlines and the cost of inaction (F2) | carried | deadlines 1; the cost 3 | At levels 1 and 2 a deadline is a fact only. At level 3 the cost is a metric, not a law of motion (L4-21) |
| Money: fees and engagements (F2); billing (first row) | carried | 3 | Each item carries its engagement's client, adverse parties and rate; `bill` posts time recorded at the rate (L4-18) |
| Money: commitments and acceptance criteria (F2) | left out for simplicity | — | Criteria would be per engagement, which no hookup in the spike holds, and the reviewer's note carries the judgement. One hourly rate per item leaves no other fee basis to commit to |
| Relationships: clients and outside authorities (F2) | carried | 3 | Clients through the conflict check (L4-14); the board as an outside authority (L4-17). The client is not a player (spike, question 7) |
| The tools the work depends on (F2) | carried | 2 (H1); 3 (H2 to H5) | The practice records, the billing intake, the calendar, the board and the conflict check, each emulated |
| Purpose and measures, each naming its outcome (F1); utilisation (first row) | carried | 2 | Utilisation and the cost of inaction (L4-10) |
| Recalibrating the measures (F1) | left out for simplicity | — | A revision under the rules of change, outside play |
| Qualitative substance: judgement of quality, intent (F3) | carried beside the numbers | 2 | The reviewer's note (level 2) and the override's reason (level 3) ride in the firm record as text, never scored. The client relationship has no note of its own, since the game has no client move |
| One record for partners, reviewer and staff (F4) | carried | 2 | The firm record, one ledger store (L4-10) |
| Every actor inside a scope a person granted (F5) | left out for simplicity | — | Every player in the firm game is a person. Said with effort at rung 0, as a records fact with a guard over the actor, once `spec/` follows base defect 18 (L4-7) |
| An override kept, with its reason (F5) | carried | 3 | A SHOULD, with the reason in the record (L4-8) |
| Client work, the fast loop (F6; first row) | carried | 1 | Play: the work item's lifecycle |
| Partnership decisions, the slow loop (F6; first row) | left out for simplicity | — | Revisions under the rules of change (spike, section 5) |
| Systems of record keep their authority (F7) | carried | 2 | Stale on outside change (L4-9); at level 3, committed hours are derived from the items on every read. What play does when time recorded and committed hours disagree is left out: no source says |
| Complexity kept to what the purpose needs (F8) | carried | 1 | The levels. Left out as the sketch listed: partners' pay, up-or-out, several offices, trust accounting |

## 4. The levels' change (R-11)

Each level lives in its own folder and imports the one below. The lines are `git diff --stat` over each level's commits, in this worktree:

```text
$ git diff --stat ea5ae787c^ e695cb6b7 -- notes/mission-3/games/firm/level1     # G4.1, its rounds and L1b
 4 files changed, 277 insertions(+)
$ git diff --stat d5085fbba^ 435c33cbb -- notes/mission-3/games/firm/level2     # G4.2 and round A
 3 files changed, 471 insertions(+)
$ git diff --stat d5085fbba^ 435c33cbb -- notes/mission-3/games/firm/level1     # no output
$ git diff --stat 4f538e97d^ 354ee5482 -- notes/mission-3/games/firm/level3     # G4.3, rounds A and B, and its README fix
 3 files changed, 623 insertions(+)
$ git diff --stat 4f538e97d^ 354ee5482 -- notes/mission-3/games/firm/level1 notes/mission-3/games/firm/level2   # no output
```

| Level | Files | Lines added | Lines of the level below edited |
|---|---|---|---|
| 1, simplistic | `firm.py` (127), tests (8 + 98), `DEPLOY.md` (44) | 277 | — (cut from G4's 560 lines, default 18) |
| 2, pragmatic | `firm2.py` (305), tests (9 + 157) | 471 | 0 |
| 3, exhaustive | `firm3.py` (366), tests (9 + 248) | 623 | 0 |

The README's section for each level is beside these counts. Level 3's figures are those of G4.3's tip `354ee5482`, after its README fix: 366, 9 and 248 lines, 623 in all, 42 cases; this worktree, cut at `b67c5c960`, has 2 test lines fewer.

No level edits the one below, so no row is an edit forced on a lower level. Two rows are changes forced in a level's own file:
- **Level 2 replaces level 1's lifecycle** rather than extending it (L4-12). Level 1's stage per person cannot carry the metric or the records' authority.
- **Each level rewrites part of the binding below:** 8 lines at level 2 and 25 at level 3 (L4-13).

Level 3's change is the largest and fits its purpose, since it is where the spike's hookups and money enter. Level 2's replacement of level 1's rules is the one place where a level could not grow as a small change to the one below.

## 5. Pages written or cited (R-6)

- **Written:** [`trades/c-p5-5-granted-scope.md`](../trades/c-p5-5-granted-scope.md), for L4-7. It stops at rung 0, with a guide line and no contract text.
- **Cited:** [`trades/c-p2-6-actor.md`](../trades/c-p2-6-actor.md) (T1) for L4-6, [`trades/c-p2-6-prior.md`](../trades/c-p2-6-prior.md) (T2) for L4-2, and [`trades/c-k7-4-fact-schema.md`](../trades/c-k7-4-fact-schema.md) (L1's) for L4-15. WP40-T3's trace is cited for L4-25.
- **Base defects cited, with no page:** 15 (L4-1), 16 (L4-24), 17 (L4-17), 18 (L4-6, L4-7), 29 (L4-11), 34 (L4-23) and 35 (L4-15). No new `spec/` defect is found.

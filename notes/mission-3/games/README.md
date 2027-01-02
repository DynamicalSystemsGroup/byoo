# The games: the cross-case page

| | |
|---|---|
| **Status** | WP40's D-5 (`work-packages/WP40-scope-of-work.md`, frozen at amendment 2: D-5, D-6, R-7, R-11, defaults 5, 9, 10 and 17), written by unit WP40-K for PM15 on Fri 01 Jan 2027 from 23:27 (`TZ=America/New_York date`). The trace is `work-packages/WP40-K-trace.md` |
| **Read from** | The friction logs at their final tips: the guild's (WP40-L1, `1789872be`), the supply chain's (L2, `55a46ce67`), the media outlet's (L3, `4c57c84c7`) and the firm's (L4, `25d04f596`); the level 3 games at G1.3b's final tip (`ea51072a1`), G2.3 (`129c5317f`), G3.3 (`696cb2530`) and G4.3 (`354ee5482`); G0's deploy record (`fishery/DEPLOY.md`); WP36's extended fishery (`notes/mission-3/closure/fishery/`); `WP40-decisions.md` |
| **What it is** | A phase 3 design test of the contracts, not phase 5's examples (R-9). The games' code lives in each game's folder, runs on emulated platforms, and makes no network call |

Ostrom's *action situation* is used here only as her name for her unit of analysis. byoo's *situation* keeps its glossary sense: what one player faces at one moment. Ostrom's terms and the domains' are used as their names.

## 1. The five cases (R-7, R-20)

The form is the phase 2 record's Diversity table (`notes/mission-3/examples/README.md`), with two columns added, tradition and shape of allocation (default 9). Each slot cell gives the level that first fills it, or *empty*. The last column names the nearest other case, in place of phase 2's nearest example under `spec/`.

| Case | World model | Rules | Roles | Metrics | Ledger | Playbooks | Couplings | Tradition | Shape of allocation | Nearest other case |
|---|---|---|---|---|---|---|---|---|---|---|
| fishery | Stocks in three bays that regrow by their own law between moves, each read by several gauges, with the season's running catch beside a quota | A haul is admitted only while the catch after it stays within the quota and the gauges sight fish; the season opens and closes | L3 | L1 | L3 | L3 | L3 | Commons oversight | A common pool taken by hauls under a quota bound, by licensed users | supply chain: both move stock by laws of motion, but the supply chain's rules govern each echelon's own order, not a shared take |
| guild | Issues of a repository, each open or held by a claimant, with credit readings and a reserve's pool | A claim is afforded only on an unheld issue and under a claim limit; credit comes only from a reading, never from the claimant | L2 | L3 | L2 | L3 | L3 | Platform-native contribution | From below: contributors claim work, and the game checks the claim and credits it | firm: both allocate work items, but the guild's taker is the mover |
| supply chain | Four echelons with stock, backlog and fixed delays in the mail, on the road and in production, moved by a weekly close | Each echelon places its own order once a week; the week closes only when all have ordered, by the timekeeper's move | L2 | L2 | L3 | L3 | L3 | Stocks, flows and delays | Goods by the laws of motion: no player assigns anything to another | fishery, as above |
| media outlet | Issues and posts through a staged lifecycle, with a subscription list, a payment processor and a feed as systems of record | Each action is open at one stage; a review carries a judgement in words on four principles, and a score is refused | L2 | L2 | L2 | L3 | L3 | Qualitative work | Effort split by position between an editorial and a marketing loop, judgements beside the numbers | firm: both carry a person's words in the ledger, but the outlet assigns no work |
| firm | Work items on a roster of people with qualifications, capacity and hours, in practice records, with engagements and licences | A partner assigns; an assignment past the assignee's qualifications or free hours is refused | L2 | L2 | L2 | L3 | L3 | The guild's traditional counterpart: project management in a professional firm | From above: partners assign, and the game refuses an assignment past a person's qualifications or capacity | guild, as above |

**Game profiles.** At level 1 the four new games are bare games, the world model and the rules alone. The fishery's level 1, its contract example, also fills metrics, so it is permissionless and memoryless. At level 2 the guild fills roles and the ledger and is unquantified; the supply chain fills roles and metrics and is memoryless; the media outlet and the firm fill roles, metrics and the ledger. At level 3 all five fill every slot, couplings included.

**No two cases share both world model and rules.** The five world models are distinct kinds of thing: a regrowing stock, repository issues, a delayed chain, a publishing lifecycle, a roster. Their rules differ too: a bound on a running total, a first claim under a limit, one order a week, an action open at one stage, a refusal past qualifications and capacity. The two closest pairs differ in one column each at the least. The fishery and the supply chain both move stock by laws of motion, under different rules. The guild and the firm both allocate work items, over different world models and in opposite directions.

## 2. The fishery situated (default 10)

The fishery has no spike and no friction log (WP36 builds and runs it). Its action situation, in Ostrom's seven working components from the common-pool resource literature, is mapped below onto byoo's slots, as the spikes map theirs. The sources were read on Fri 01 Jan 2027:

| Id | Source | Link | Read |
|---|---|---|---|
| F-S1 | McGinnis, M. D., *Updated Guide to IAD and the Language of the Ostrom Workshop*, version 2h, 21 Sep 2020 | <https://mcginnis.pages.iu.edu/iad_guide.pdf> | sections 7 (pp. 11–12), 8.2.4 (pp. 14–15), 15.2 (p. 19) and 17 (pp. 22–24); 2027-01-01 |
| F-S2 | Schlager, E. and Ostrom, E., "Property-Rights Regimes and Natural Resources: A Conceptual Analysis", working paper R92-7 (published in *Land Economics* 68(3), 1992) | [Digital Library of the Commons](https://dlc.dlib.indiana.edu/dlcrest/api/core/bitstreams/120981f9-4a44-48e2-b930-1c7e726b2eb8/content) | the whole working paper, the Maine lobster case especially; 2027-01-01 |
| F-S3 | FAO, *Fisheries Management*, Technical Guidelines for Responsible Fisheries No. 4 (1997) | [section 1](https://www.fao.org/4/W4230E/w4230e05.htm), [section 3](https://www.fao.org/4/W4230E/w4230e07.htm) | sections 1 and 3; 2027-01-01 |

| Component (Ostrom) | In the fishery | byoo slot | Source |
|---|---|---|---|
| **Participants** | Licensed skippers who take fish; the fisheries office that opens and closes the season; a science panel that surveys; the public, with no right to fish | Roles (C-P5), each verified actor's claims mapped by the authority (C-B4): `warden`, `skipper`, `assessor`; an unmapped visitor holds none | F-S1 7.2; F-S2 (users and authorities); F-S3 1.2 (the management authority and interest groups) |
| **Positions** | Bundles of rights: a skipper holds access and withdrawal, an authorized user's bundle; the office holds management; a harbour master holds two positions | Grants of (role, action, stage) (C-K1); one actor mapped to two roles | F-S1 15.2.2; F-S2 (the bundles, authorized user to owner) |
| **Actions** | Open and close the season; haul; restock; survey; assess | The world model's actions and the season's stages (C-P1, C-P2) | F-S3 3.1.1 (time restrictions), 3.1.3 (catch controls) |
| **Control** (Ostrom's term) | A haul moves the catch and the stock at once; the stock regrows by its own law between moves, beyond any player's control; each haul takes from what others can take | The haul's move update (C-P1.9); the regrowth as the world's own dynamics and the game's forecast; the quota guard over the posterior catch (C-P2.6) | F-S1 8.2.4 (c), the appropriation externality |
| **Information** | The stock is known only through gauges that differ in procedure and time, and catches must be monitored, since fishers have reason to misreport | Sensors, each reading with its source, procedure and time (C-B1.5): two gauges, a tally and a census; survey as a read action | F-S3 3.1.3 (iv), monitoring the catches; F-S1 17.2.4, monitoring |
| **Costs and benefits** | A haul is the skipper's benefit; overcatch and depletion are everyone's cost, the dissipation of the resource's rent | Metrics with ranges (C-P3): `overcatch` (0.0) and `depletion` (5.0); directional and fourth-form rules over them (C-K4) | F-S1 8.2.4 (d), rent dissipation; F-S3 1.3.1 (iii), harvest no more than net growth replaces |
| **Outcomes** | Over-exploitation when nothing bounds the take; a sustained stock when appropriation rules restrict time and quantity | The ledger's entries (C-P4); the metric vector and its acceptable ranges, judged at each assessment | F-S1 8.2.4 (h), the tragedy, and 17.2.2 (A), appropriation rules restricting time and quantity |

Two levels of choice sit above the table. The operational rules (the quota, the season) are changed by collective choice (F-S2), which byoo holds as a revision of the game, not as a move. The Maine legislature's closed season for Monhegan waters (F-S2), recognising the lobstermen's territory, is the kind of rule the fishery's season stands for *(the designer's reading)*.

**Its levels.** Level 1 is the contract example, `tests/contract_examples/fishery.py`: one bay, three facts, the quota guard and the one metric. G0 deployed it on the standard rig path in 2 files, 314 lines and 4 commands, 45 of the lines written beside the copy (`fishery/DEPLOY.md`). Level 3 is WP36's extended fishery (`notes/mission-3/closure/fishery/`). It has three bays, four gauges, six actors in three roles, two metrics, several rules per action with a fourth form, two couplings, six plays and a ledger with its pipeline. It runs through the CometBFT node on the actuator worker. Its season of 17 calls matches the base but for the one rule `spec/` cannot hold, and for the two refusals at entry, a known `spec/` gap. A replay of the stored blocks rebuilds results, ledger and app hash with no sensor read (WP36's README, E1b's run of 17:09). Level 2 is noted, not built.

## 3. Contracts and slots exercised (default 5)

Each cell names where the case first exercises the contract, as a level folder under this page's folder, or a named test. The fishery's level 1 is `tests/contract_examples/fishery.py` (*example*), and its level 3 files are in `notes/mission-3/closure/fishery/` (*closure*).

| Slot, contract | Fishery | Guild | Supply chain | Media outlet | Firm |
|---|---|---|---|---|---|
| World model, C-P1, C-K2 | example | `guild/level1/` | `supply_chain/level1/`, `test_the_works_production_takes_three_weeks` | `media_outlet/level1/` | `firm/level1/` |
| Rules, C-P2 | example, the quota guard | `guild/level1/`, first claim by affordance | `supply_chain/level1/` | `media_outlet/level1/` | `firm/level1/`, `qualified`, `has_capacity` |
| Roles, C-P5, C-K1, C-B4 | closure, `declaration.py` | `guild/level2/` | `supply_chain/level2/`; the timekeeper in `level3/` | `media_outlet/level2/` | `firm/level2/` |
| Metrics, C-P3, C-K3 | example, `overcatch` | `guild/level3/` | `supply_chain/level2/`; the window in `level3/` | `media_outlet/level2/` | `firm/level2/`; the cost of inaction in `level3/` |
| Rules over metrics and the potential, C-K4, C-P3.8 | closure, `applied.py`, `slots.py` | `guild/level3/`, inform only | `supply_chain/level3/`, a potential no rule binds | none (its row 28) | none (L4-22) |
| Ledger, C-P4, C-K5, C-K6, C-B3 | closure, `ledger.py` | `guild/level2/`, the registry | `supply_chain/level3/`, an account per echelon | `media_outlet/level2/`, the desk log | `firm/level2/`, the firm record |
| Playbooks, C-P6 | closure, `slots.py`, six plays | `guild/level3/`, six | `supply_chain/level3/`, two | `media_outlet/level3/`, seven | `firm/level3/`, three |
| Couplings, C-K7 | closure, `slots.py` | `guild/level3/`, the standards floor | `supply_chain/level3/`, the order-up-to rule | `media_outlet/level3/`, two records reconciled | `firm/level3/`, the conflict check |
| Sensors and actuator, C-B1 | example, three gauges | `guild/level2/` (H1, H2, H4, H6); `level3/` (H3, H5, H7) | one kit sensor in `level1/`; four in `level2/`; six in `level3/` | `media_outlet/level2/`, three systems of record | `firm/level2/`, the records; `level3/`, four more |
| Oracle, C-B2 | closure, `oracle.py` | the metrics' `oracle_calls`, `guild/level3/` | the same, `supply_chain/level2/` | the same, `media_outlet/level2/` | the same, `firm/level2/` |
| Resolution and late receipts, C-B5 | closure, `test_applied.py` | `test_a_distribution_settles_at_the_reserves_late_receipt_h5` | `test_a_weeks_orders_land_in_any_order_with_the_same_state` | `test_a_failed_send_waits_queued_and_the_platforms_retry_settles_it_by_a_late_receipt` | `test_two_partners_on_the_last_free_hours_one_is_refused_or_stale_never_both` |
| Engine slot | the sequencing filling, closure `applied.py`, `sequenced.py` | the null filling | the null filling | the null filling | the null filling |

No new game declares a sequencing rule, so none needed the node (default 2). None declares a response path: the supply chain leaves them out for want of a source, and the firm's warning and release take the shapes of response paths N2 and N3 without declaring one.

## 4. The levels climb (R-11)

**Level 1, from an empty folder to a game answering its first move** (G0's table, `fishery/DEPLOY.md`; steps counted alike: make the folder, copy in, enter it, run):

| Case | Files | Lines | Written beside the copy | Steps |
|---|---|---|---|---|
| guild | 1 | 93 | 0 | 4 |
| firm | 1 | 127 | 0 | 4 |
| media outlet | 1 | 145 | 0 | 4 |
| supply chain | 1 | 212 | 0 | 4 |
| fishery (contract example) | 2 | 314 | 45 | 4 |

Each new game carries its `rig()` in its one file. The fishery's deployer writes one, with an oracle for its metric, the part T6's guide sentence now names.

**Each level's change.** Lines added are code, tests and the deploy record, with each game's README section beside. The figures are the logs', save the guild's level 3, rerun at `ea51072a1`, and the fishery's, counted on dev.

| Case | Level 1 added | Level 2 added | Level 3 added | Lines of the level below edited | Restated in a level's own file |
|---|---|---|---|---|---|
| fishery | 269, the contract example | not built | 3,144 in 13 files; README 510 | 0: the example's last change is WP27's | none |
| guild | 204; README 47 | 501; README 74 | 853; README 95 | 0 | the rig, about 45 lines at level 2 and 35 at level 3 |
| supply chain | 392; README 78 | 450; README 87 | 552; README 106 | 0 | none: rules replaced by name in the declaration |
| media outlet | 304; README 59 | 463; README 91 | 654; README 105 | 0 (1 README line) | about 8 lines at level 2, 40 at level 3 |
| firm | 277 | 471 | 623 | 0 | 8 lines at level 2 and 25 at level 3; level 2 replaces level 1's lifecycle |

No level forced an edit on the one below. Level 1 of each new game was edited once from outside the levels, by WP40-L1b, to copy in the guide's fixed `play()` (T3). The costs of climbing are in the levels' own files: a rig written again (guild 13, firm L4-13, media 18), and the firm's lifecycle replaced, since a metric binds kinds and names no stage (L4-12). The guild's level 3 passes the scope's 550-line estimate, an overrun recorded by the ACE at 23:26.

## 5. The friction, counted

By tonight's two rules (the ACE, 23:14 and 23:23): the kind judges the contract, so a `spec/` lag under a plain contract is said plainly or with effort, with its base defect named; and *cannot be said* is kept for a finding that needs rung 2 or 3. A finding met at rung 0 or 1 is said with effort (rung n).

| Case | Rows | Said plainly | Said with effort | Cannot be said | Defect |
|---|---|---|---|---|---|
| guild | 34 | 17 | 16 | 0 | 1 |
| supply chain | 29 | 11 | 17 | 0 | 1 |
| media outlet | 31 | 14 | 16 | 0 | 1 |
| firm | 26 | 14 | 11 | 0 | 1 |
| **all four** | **120** | **56** | **60** | **0** | **4** |

The fishery has no log (default 10); G0's deploy met base defect 28.

**What the sums show together.**

- **Where the contracts carry these games plainly.** Affordance, stage-scoped grants, MUST and SHOULD guards with named refusals, and the base filling's arrival order carry all four games' cores. The guild's first claim, the firm's two refusals, the supply chain's commuting orders and the outlet's staged review need no guard beyond what the rules slot gives. Metrics over cases, playbooks as guidance and couplings answering guards were each a few lines. No game needed a sequencing rule.
- **Where they strain.** The 60 rows said with effort gather in three places. First, `spec/` lags under plain contracts, 25 of the 60: a guard sees only its move's case (15), no actor (18), the stale test reads the world (17), an unread input is None (29), provenance is wrong (21). Second, time and aggregates. A measure reads one moment, so the supply chain's window becomes a fact the close writes, the guild's credit across contributors a derived kind (its intervals left out), and the firm's calendar a second metric. Third, the levels' layout: a rig written again at each level.
- **Why.** The contracts judge one move against the state of play at one index. What spans cases or weeks has to be brought into that state first, as a derived kind, a fact the close writes, or a record a sensor reads. That is carried, at some cost in lines, and it is where a designer feels the contracts.
- **The four defects are one silence.** C-K7.4 declared a coupling's fact schemas and said nothing of what they do in play. Each game met it differently: a code failure, a code failure blamed on the coupling, a false answer, a substring verdict. The ACE filled it as C-K7.4 0.6 (section 6).
- **None cannot be said.** The one finding that needed a contract change, a guard seeing who moves, was traded by T1 at rung 2a and landed by T4 before the logs were written. So the guild's row 4 and the firm's L4-6 now read said with effort, waiting on base defect 18. Rows that name a rung: the guild 1 (row 6, rung 0), the supply chain 1 (F-5, rung 0), the media outlet 13 (rung 0), the firm 3 (L4-7 and L4-19 at rung 0, L4-8 at rung 1).

**By shape of allocation.** From below (the guild) and from above (the firm) are both carried. Each puts the allocation in a move and its guards. The guild's one missing check is the claimant as the mover, and the firm's is a separation of duty, both base defect 18. The supply chain puts allocation in the laws of motion, where no actor appears. The outlet puts it in where actions are open. The fishery bounds a common take by a guard over the posterior catch.

## 6. Contract changes landed

| Change | Text | Versions | Row |
|---|---|---|---|
| T1, then T4 | A guard may read the mover's verified identity (issuer and subject), never its claims or roles; the glossary's *rules* follows. His ruling, option A, rung 2a | C-P2 0.8 to 0.9, C-K2 0.6 to 0.7, C-B5 0.22 to 0.23 | `WP40-decisions.md` 18:43, 18:55; `MISSION-3-decisions.md` 18:54 |
| T2 | The prior is what was observed; a fact a move writes is read back through a sensor. Deliberate, not a gap; C-P1.11 worded as the ACE's call | C-P1 0.7 to 0.8 | 18:59, 19:00, 19:03 |
| T3 and T3b | The designer's page: `play()` says how a move ends, and refuses a case given as a list (amendment 2); not contract text | — | 18:49, 18:56, 19:21 |
| T5 | A move's update runs at the decision over its declared reads, and actuation writes exactly what was checked, pick (a). His ruling, applied by WP28-T2 | C-P2 0.9 to 0.10, C-B5 0.24 to 0.25 (`WP28-T2-trace.md`) | 19:19, 19:21, 19:27; `MISSION-3-decisions.md` 19:30 |
| T6 | The designer's page names the part a metric or a ledger binds (`oracle_calls`, the custodian); not contract text | — | 21:03, 21:08, 21:09 |
| C-K7.4 0.6 | A fact its schema does not pass reaches the coupling as cannot be determined. The ACE's fill of a silence, for his sight | C-K7 0.5 to 0.6 | 23:20 |

## 7. Guide lines for phase 5

These go to phase 5's guides. None is applied here.

| Guide line | Source row | Page |
|---|---|---|
| For a measure over a window of weeks, keep the window as a fact the period's closing move writes, shaped by a posterior guard, and let the measure read it | the supply chain's F-5; `WP40-decisions.md` 23:14 | `trades/c-p3-window.md` |
| A coupling's answer schema admits *cannot be determined*; one that admits only true and false turns it into a malformed answer | the supply chain's F-22; 22:40, 23:14 | `supply_chain/friction.md` |
| A stage moved by a reading is a declared move guarded by that reading, with a play saying who makes it | the guild's row 6 (F-7); 23:20, 23:23 | `trades/c-p2-stage-by-reading.md` |
| A scope one player grants another is a fact in the game's records, with grant and withdraw moves and a MUST guard over the actor | the firm's L4-7; 23:23 | `trades/c-p5-5-granted-scope.md` |
| A measure with no input to read returns the base's unknown mark, not None | the media outlet's row 15 | `media_outlet/friction.md` |

## 8. `spec/` lags by base-defect number

Each number is in `notes/mission-3/design/candidate.md` section 4, for phase 4. Rows are the logs' ids.

| Base defect | Games and rows |
|---|---|
| 3 | guild 34 |
| 8 | media outlet 9 |
| 10 | media outlet 11 |
| 12 | guild 21 |
| 13 | supply chain F-18; media outlet 32 |
| 15 | guild 33; media outlet 4; firm L4-1 |
| 16 (widened 23:26) | guild 12; media outlet 13; firm L4-24 |
| 17 | supply chain F-13; media outlet 4; firm L4-17 |
| 18 | guild 4, 33; firm L4-6, L4-7 |
| 21 | guild 27; supply chain F-20; media outlet 2 |
| 22 | guild 23; supply chain F-8 |
| 23 | supply chain F-16 |
| 25 | supply chain F-19 |
| 28 | the fishery's deploy (G0, 21:03) |
| 29 | guild 20; supply chain F-15; media outlet 15; firm L4-11 |
| 30 | guild 11 |
| 31 | guild 32; supply chain F-24 |
| 33 (widened 23:20) | guild 5; supply chain F-10 |
| 34 | supply chain F-29; firm L4-23; in the guild's and the outlet's own code (not rows) |
| 35 | guild 22; supply chain F-28; media outlet 26b; firm L4-15 |
| 36 | guild 31 |

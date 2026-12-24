# TS-E1: the trade study of WP6e's test plan

| | |
|---|---|
| **Question** | WP6e cannot run all 14 scenarios and meet all 29 criteria at the size the chief engineer accepts. Which test plans are worth choosing between, what does each one relax, and what does each relaxation cost in use? |
| **Asked by** | The chief engineer, 24 Dec 07:44 (`work-packages/WP6e-decisions.md`): "you are missing an option. you didn't do a trade off study. [...] use something like our tradespace package [...] to determine the tradeoffs so we can me informed choices about how we relax and what we prioritize" |
| **Status** | Options for the chief engineer's choice (OD1 of `work-packages/WP6e-scope-of-work.md`). The study chooses nothing and recommends no option over another. WP6e's approval waits on his choice |
| **Tool** | tradespace 0.3.0, from PyPI (equal to the tradespace repository's `main`, tag v0.3.0; the ACE's row of 24 Dec 07:51), run in the study's own environment through `uv run --with`. It is not a byoo dependency. Its documentation was read as published with the 0.3.0 distribution |
| **Files** | this study; `ts_e1_scoring.py` (the scoring script); `ts_e1_designs.csv` (every design and its metrics); `ts_e1_pareto.svg` (the chart, drawn by the script); `ts_e1_fit.json` (the tradespace fit) |
| **Inputs, all frozen or recorded** | the coverage matrix of `docs/user-testing/scenarios.md` section 8.1 (read by the script); `docs/user-testing/criteria.md`; `work-packages/future-work.md`; the WP6e and WP6b-2 scopes; `work-packages/MISSION-decisions.md`; the review and merge record in git, `board.md`, `driver-log.md`, `WP6b-1-decisions.md`, `WP6f-review.md` |

## In five minutes

**What trades.** Three things pull against each other: how many of the 29 criteria a plan covers (weighted by what your own use needs), how many blocking findings it is expected to leave standing at its last pass, and how long it takes before you can start your own walk. The fit names these three as the contending set (a trilemma) in its one-term fit and in eight of its nine three-term regions; the ninth (equal tier weights, term 0) is a dilemma of coverage against standing findings alone. **Agent-days do not trade on their own**: they rise and fall with the hours to first use, so cutting agent-days and cutting time are one choice, not two.

**What buys what.** More scenarios buy coverage. More passes buy certainty (fewer blocking findings left standing) at the price of time. Every knee of the study sits on this pattern: at one pass the knee is wide (22 criteria), at two and three passes it is the same six-run set (20 criteria) judged more times.

**The five options** (section 7 has each in full):

- **A Own use**: SC-3.1 and SC-4.2, two passes. 10 criteria, about 4 agent-days, no product work. Proves your set-operate-produce-maintain use and nothing-forced on the agentic kind; relaxes UC-2 to UC-7, UC-9 to UC-11, UC-14, UC-15, UC-17 to UC-23 and UC-29 (19 criteria: collective and hosted use, the first-user runs, SCAT, the light process, the operator's audit, the tool maker and migration).
- **B Breadth**: nine runs, one pass. 22 criteria, about 8 agent-days, one product unit (FW-20). The most coverage per agent-day, but the most blocking findings left standing (about 1.4 expected), since nothing is re-run.
- **C Balanced**: six runs, two passes. 20 criteria, about 9 agent-days, FW-20. The two-pass knee. Relaxes UC-5 to UC-7, UC-19, UC-21 to UC-23, UC-28 and UC-29 (9 criteria: the first-user runs, SCAT, the assembly refusal, batch sign-off and promotion, stale interpretations, every path and migration).
- **D Certainty**: the same six runs, three passes. About 12 agent-days; halves C's standing findings.
- **E All 29**: thirteen runs, two passes. About 24 agent-days, of which 9 are product work (FW-9, SCAT's coding actions through byoo, is 6 of them). Every criterion run, none relaxed.

**One thing to know about the drafted lean scope** (SC-F.1 heavy and light, SC-3.1, two passes): it is dominated on the study's four metrics at the base weights, by option A. A covers two more criteria for less, because SC-4.2 carries UC-8, UC-16 and UC-28 for fewer success tests than the two first-user runs carry UC-5. The result is fragile: the lean scope is still dominated with UC-5 at weight 6 (against 3), but not at weight 7, and it is on the Pareto set in 1.2% of 1,000 random weightings. Against it, A gives up three things the metrics do not show. Both of A's runs are agentic-on-glossary (SC-4.2 on its fallback pairing), so under A no user test exercises the heavy or the light kind, or the SCAT or ANT entries. It drops the first-user half of mission R-16 on all three kinds (UC-5) and R-15's one instance per kind. And it drops the dry-run of your walk on the kind you choose, unless that kind is agentic-on-glossary. Keeping UC-5 (mission R-16) on top of A costs about 2 agent-days; the study does not make that choice.

**How firm this is.** The weights, the rate of blocking findings and the decay per pass are judgements (marked in section 8). Option E is Pareto-optimal under every weighting tried; A, C and D in about a third of random weightings, B in about a fifth. If a fix round does not lower the next pass's findings at all (decay 1), extra passes buy nothing and only one-pass plans stay efficient. Section 6 has the numbers.

**Two weaknesses to weigh.** First, **the block rate comes from code reviews: no user-test pass has run yet**, so the expected blocking findings are borrowed from another kind of work. The review re-ran the study with q1 at 1.5 and 3.0 (against 0.468): the options and the knees are unchanged, and the Pareto set is 444 and 438 designs. Second, **hours to first use are a lower bound**. In the record, real time ran about 1.2 to 2 times the model's figure (section 3), so A's 5.6 hours become about 6.7 to 11.7 and E's 16.4 about 18.6 to 31.4. Under every one of those corrections A to E stay on the Pareto set and the lean scope stays dominated; the knees do not depend on hours. With a 3-hour gate, D reaches first use later than E.

## 1. The question and what is held fixed

WP6d's 14 scenarios carry the success tests of all 29 criteria (32 tests: UC-1 has four acts). WP6e's lean scope runs three of them for at most two passes. The question is not how to drop criteria but which plans are efficient, and what each leaves unclaimed. A criterion a plan does not run is **relaxed**: it is not run, so not claimed (WP6e's rule, G4), and it is not changed (criteria V-6).

Held fixed in every design, so left out of the comparison:

- **WP6b-2** (approved; about 5 agent-days by its default 12) builds the agentic and glossary entries and the one pairing agentic-on-glossary that SC-3.1, SC-3.3, SC-F.1/agentic and the agentic fallbacks run on. It is a precondition of WP6e in every design. Hours to first use are counted from its landing.
- **The frozen inputs**: no criterion, scenario, persona or protocol changes (WP6e R-2).
- **SC-3.1 runs on agentic-on-glossary** and so gives UC-5 its agentic kind (the ACE's ruling of 23 Dec 20:58).
- **SC-4.1 and SC-4.2 run on their fallback pairing**, agentic-on-glossary (WP6d's fallback rule), so they need no new pairing. If the matrix accepts agentic-on-SCAT as it stands, the first pairing applies at no cost; if it needs a name map, that is one more FW-20 unit.

## 2. Designs and the pruning rules

A **design** is a set of runs and a number of passes (1 to 3). The runs are WP6d's 13 persona scenarios and SC-F.1 split by process kind (`F.h`, `F.l`, `F.a`): 16 runs, so 65,535 non-empty sets. A pass is one run of every scenario in the set by fresh synthetic users (criteria V-4).

**Coverage** follows criteria V-2 with its coverage conditions: a criterion is covered when a run in the set carries its success test (the matrix of `scenarios.md` 8.1), and

- UC-1 needs all four acts in one instance (criteria 1.2): SC-1.2 or SC-3.1;
- UC-4 needs a hosted run of UC-1a to 1d (SC-1.2 or SC-3.1), the hosted run of UC-3 (SC-3.2) and the local twin (SC-3.3) (`scenarios.md` 8.4);
- UC-5 needs a first-user run of each process kind: F.h, F.l, and F.a or SC-3.1 (the ACE's ruling of 23 Dec 20:58). On the strict reading (F.a itself), any plan that keeps UC-5 adds F.a: 6 success tests, about 0.5 agent-days a pass.

**Pruning rules.**

- **R1. The plan tests the end use.** The set holds SC-1.2 or SC-3.1, so UC-1 (the chief engineer's 19:16 end use, the top criterion) is carried. A plan without it answers a different question.
- **R2. No run that adds nothing.** A set in which some run can be removed without losing a covered criterion is dropped: removing that run lowers every cost and changes no coverage, so the set is dominated whatever the weights.
- **Product work is carried as cost, never skipped.** A scenario that needs product work not yet built is run only with that work, which is added to the design's cost: running it without would fail certainly (B-1). The rule for each unit is in the table below; where the size is the author's judgement it is marked (J).

<!-- designs:begin -->
| Scenario | Success tests carried | Product work it needs (units) |
|---|---|---|
| SC-1.1 | 5 | FW-9 (6) |
| SC-1.2 | 11 | FW-9 (6) |
| SC-1.3 | 6 | FW-9 (6) |
| SC-2.1 | 11 | none |
| SC-2.2 | 6 | FW-18v (1), SN-13 (1) |
| SC-3.1 | 11 | none |
| SC-3.2 | 7 | FW-20 (1) |
| SC-3.3 | 6 | none |
| SC-4.1 | 7 | none |
| SC-4.2 | 10 | none |
| SC-5.1 | 7 | none |
| SC-5.2 | 7 | none |
| SC-5.3 | 3 | none |
| SC-F.1/agentic | 6 | none |
| SC-F.1/heavy | 6 | none |
| SC-F.1/light | 6 | none |

| Product work | Units | Rule |
|---|---|---|
| FW-9 | 6 | FW-9: 10 SCAT coding actions at U24b's 2 per unit, plus 1 for the codec (J) |
| FW-20 | 1 | FW-20 for one pairing (heavy-glossary), as WP6b-2's B4 builds one (J) |
| FW-18v | 1 | FW-18's version resolution for an ANT revision, one unit (J) |
| SN-13 | 1 | SN-13: the ANT entry states its claims, so UC-23's third case runs (J) |

Sets of the 16 runs: 65535. Rule R1 (UC-1 carried) keeps 49152. Rule R2 (no run that adds nothing) keeps 6912. Times 1 to 3 passes: **20736 designs**.
<!-- designs:end -->

`ts_e1_designs.csv` has one row per kept set (its id is the bit set of the runs, in the order of the table above, `D` and four hex digits); the design with `n` passes is that id with `p<n>`. Each row records the product work the set pulls in (column `work`) and, for each pass count, the agent-days, standing blocking findings, hours to first use and whether the design is on the Pareto set.

## 3. The metrics and their sources

Per design, with `t_s` the success tests run `s` carries and `n` the passes:

- **Criteria covered**: raw, of 29; and **weighted**, the sum of the covered criteria's weights (below; they sum to 1).
- **Agent-days**: product work + binding (one unit per three scenarios, plus SC-1.1's reference run sized as one more run) + `n` passes of `sum(t_s)/23` units + one fix unit per expected blocking finding of every pass but the last + one records unit; one unit is one agent-day.
- **Expected blocking findings**: in pass `k`, `q1 * sum(t_s)/23 * decay^(k-1)`. A unit's worth of judging (23 success tests) in a first pass blocks with probability `q1`, a block rate from the review record (its two ends are a first-review rate and a per-round failure rate, section 8); each fix round lowers the next pass's rate by the decay. The design's **standing** findings are those of its last pass (they stand when it ends, criteria V-1); the total found over all passes follows from the same formula.
- **Product work pulled in**: the units of the work its scenarios need, in agent-days.
- **Hours to first use**: wall-clock hours until the last pass ends, when the chief engineer's walk can start (the walk is dry-run in the last pass, WP6e D-3): product work, a gate, binding, the passes (each the longer of its longest run and its load over the units run at once), and a fix round and a gate between passes. **Calendar** to the end of WP6e adds the records unit, a constant 2.3 hours, so it ranks the designs exactly as hours to first use do.

**Hours to first use are a lower bound.** The model assumes one unit per agent-day, four units at once, a 52-minute gate and no rework beyond the expected fix units. The record shows more, on every one of these:

| Model assumes | The record shows |
|---|---|
| a gate takes 52 minutes | full gates took about 71 minutes (g23, 03:38 to 04:49) |
| a gate passes once | most gates from g21 to G38 needed a re-run or re-gate; the G36 to G38 chain took about 3 hours for one merge |
| a unit takes the median, 138 minutes | the upper quartile is 223 minutes |
| fix units only for expected blocking findings | WP6b-1 took about 39 review rounds for 9 units |
| nothing else on the path | Linux CI time is not modelled (CI joined the gate on 24 Dec) |

The review's recomputation with these puts the hours about 1.2 to 2 times higher (A: 5.6 becomes 6.7 to 11.7; E: 16.4 becomes 18.6 to 31.4). A to E stay on the Pareto set and the lean scope stays dominated in every case, and the knees do not depend on hours. The order of first use can change: with a 3-hour gate, D (20.7 hours) reaches first use after E (20.6).

<!-- rates:begin -->
| Rate | Value | Source |
|---|---|---|
| Success tests judged per unit | 23 | WP6e U2: three runs carrying 6+6+11 |
| Scenarios bound per unit | 3 | WP6e U1 binds three |
| Agent-days per unit | 1.0 | WP6b-2 default 12: 5 units, 5 agent-days |
| Hours per unit (wall clock) | 2.30 | median of 61 unit merges, 22-24 Dec |
| Hours per gate | 0.87 | driver-log 23 Dec 00:05 |
| Units run at once | 4 | driver-log 20 Dec 09:00 (low end of 4 to 8) |
| q1, low record | 0.167 | WP8-CI1: 1 of 6 first reviews blocked |
| q1, high record | 0.769 | WP6b-1 22 Dec 13:43: 30 failed of 39 rounds |
| q1, used | 0.468 | judgement: the midpoint (swept) |
| Decay per pass | 0.5 | judgement: midpoint of 0 and 1 (swept) |

| Criterion | Tier | Weight | Basis |
|---|---|---|---|
| UC-1 | 3 | 0.057 | 19:16 set, operate, produce, maintain |
| UC-2 | 3 | 0.057 | 19:21 DEER and CA/CP; 19:19 maintained collectively |
| UC-3 | 3 | 0.057 | 19:19 built and maintained collectively |
| UC-4 | 3 | 0.057 | 19:19 hosted; local an option, not a requirement |
| UC-5 | 3 | 0.057 | 19:27 onboarding materials; mission R-16 |
| UC-6 | 2 | 0.038 | mission definition of good |
| UC-7 | 1 | 0.019 | one persona's bar |
| UC-8 | 3 | 0.057 | 19:29 leaving statuses at draft is a success |
| UC-9 | 1 | 0.019 | one persona's bar |
| UC-10 | 1 | 0.019 | one persona's bar |
| UC-11 | 1 | 0.019 | one persona's bar |
| UC-12 | 3 | 0.057 | 19:14 a lit review with a process imposed on the glossary |
| UC-13 | 3 | 0.057 | 19:14 and 19:16 a useful data product a reader can trust |
| UC-14 | 1 | 0.019 | one persona's bar |
| UC-15 | 1 | 0.019 | one persona's bar |
| UC-16 | 1 | 0.019 | one persona's bar |
| UC-17 | 2 | 0.038 | the bring-your-own claim (R-3, R-5) |
| UC-18 | 1 | 0.019 | one persona's bar |
| UC-19 | 1 | 0.019 | one persona's bar |
| UC-20 | 1 | 0.019 | one persona's bar |
| UC-21 | 1 | 0.019 | one persona's bar |
| UC-22 | 1 | 0.019 | one persona's bar |
| UC-23 | 1 | 0.019 | one persona's bar |
| UC-24 | 2 | 0.038 | criteria.md 1.1, All |
| UC-25 | 2 | 0.038 | criteria.md 1.1, All |
| UC-26 | 2 | 0.038 | criteria.md 1.1, All |
| UC-27 | 2 | 0.038 | criteria.md 1.1, All |
| UC-28 | 2 | 0.038 | criteria.md 1.1, All |
| UC-29 | 2 | 0.038 | criteria.md 1.1, All |
<!-- rates:end -->

**The weights** are tiers, each criterion's basis cited: **3** for what the chief engineer said he needs (his rows of `MISSION-decisions.md`, 21 Dec 19:14 to 19:29, and mission R-16); **2** for a criterion every persona carries (`criteria.md` 1.1, row "All") or one resting on the mission's definition of good (UC-6) or its bring-your-own claim (UC-17); **1** for one persona's bar. The ratio 3 : 2 : 1 is the author's judgement, swept in section 6.

## 4. The Pareto set

A design is on the Pareto set when no other design is at least as good on all four of weighted coverage, agent-days, standing blocking findings and hours to first use, and better on one. The chart (`ts_e1_pareto.svg`, drawn by the script) shows the Pareto set by pass count, with the hull of coverage per agent-day for each pass count and the options circled.

![The Pareto set of TS-E1](ts_e1_pareto.svg)

<!-- pareto:begin -->
Pareto set: **442 designs** of 20736 (144 with 1 pass, 144 with 2 passes, 154 with 3 passes). For each pass count, the hull of coverage per agent-day, cheapest first; the knee (the vertex farthest above the chord) in bold; every vertex is in the Pareto set:

| Design | Runs | Passes | Criteria (of 29) | Weighted | Agent-days | Of which product work | Standing blocking findings | Hours to first use |
|---|---|---|---|---|---|---|---|---|
| D0020p1 | 3.1 | 1 | 7 | 0.321 | 1.8 | 0 | 0.22 | 1.9 |
| D0220p1 | 3.1 4.2 | 1 | 10 | 0.434 | 2.6 | 0 | 0.43 | 2.6 |
| D0620p1 | 3.1 4.2 5.1 | 1 | 12 | 0.491 | 3.2 | 0 | 0.57 | 3.4 |
| D06e0p1 | 3.1 3.2 3.3 4.2 5.1 | 1 | 16 | 0.679 | 5.4 | 1 | 0.83 | 6.6 |
| D05e8p1 | 2.1 3.1 3.2 3.3 4.1 5.1 | 1 | 20 | 0.736 | 6.1 | 1 | 1.00 | 6.7 |
| D07e8p1 | 2.1 3.1 3.2 3.3 4.1 4.2 5.1 | 1 | 21 | 0.774 | 6.9 | 1 | 1.20 | 6.9 |
| **Dc7e8p1** | 2.1 3.1 3.2 3.3 4.1 4.2 5.1 F.h F.l | 1 | 22 | 0.830 | 8.1 | 1 | 1.44 | 7.2 |
| Dd7e8p1 | 2.1 3.1 3.2 3.3 4.1 4.2 5.1 5.3 F.h F.l | 1 | 23 | 0.849 | 8.6 | 1 | 1.51 | 7.3 |
| Dd7f8p1 | 2.1 2.2 3.1 3.2 3.3 4.1 4.2 5.1 5.3 F.h F.l | 1 | 25 | 0.906 | 11.1 | 3 | 1.63 | 7.5 |
| Dd7fdp1 | 1.1 1.3 2.1 2.2 3.1 3.2 3.3 4.1 4.2 5.1 5.3 F.h F.l | 1 | 29 | 1.000 | 18.5 | 9 | 1.85 | 10.9 |
| D0020p2 | 3.1 | 2 | 7 | 0.321 | 2.5 | 0 | 0.11 | 4.3 |
| D0220p2 | 3.1 4.2 | 2 | 10 | 0.434 | 3.9 | 0 | 0.21 | 5.6 |
| D02e0p2 | 3.1 3.2 3.3 4.2 | 2 | 14 | 0.623 | 7.0 | 1 | 0.35 | 10.1 |
| D06e0p2 | 3.1 3.2 3.3 4.2 5.1 | 2 | 16 | 0.679 | 8.1 | 1 | 0.42 | 10.5 |
| **D05e8p2** | 2.1 3.1 3.2 3.3 4.1 5.1 | 2 | 20 | 0.736 | 9.3 | 1 | 0.50 | 11.1 |
| Dc5e8p2 | 2.1 3.1 3.2 3.3 4.1 5.1 F.h F.l | 2 | 21 | 0.792 | 11.2 | 1 | 0.62 | 11.7 |
| Dd5e8p2 | 2.1 3.1 3.2 3.3 4.1 5.1 5.3 F.h F.l | 2 | 22 | 0.811 | 11.9 | 1 | 0.65 | 11.8 |
| Dd7e8p2 | 2.1 3.1 3.2 3.3 4.1 4.2 5.1 5.3 F.h F.l | 2 | 23 | 0.849 | 13.3 | 1 | 0.75 | 12.3 |
| Dd7f8p2 | 2.1 2.2 3.1 3.2 3.3 4.1 4.2 5.1 5.3 F.h F.l | 2 | 25 | 0.906 | 16.3 | 3 | 0.81 | 12.6 |
| Dd7fdp2 | 1.1 1.3 2.1 2.2 3.1 3.2 3.3 4.1 4.2 5.1 5.3 F.h F.l | 2 | 29 | 1.000 | 24.3 | 9 | 0.93 | 16.4 |
| D0020p3 | 3.1 | 3 | 7 | 0.321 | 3.1 | 0 | 0.06 | 6.6 |
| D0220p3 | 3.1 4.2 | 3 | 10 | 0.434 | 5.0 | 0 | 0.11 | 8.0 |
| D02e0p3 | 3.1 3.2 3.3 4.2 | 3 | 14 | 0.623 | 8.8 | 1 | 0.17 | 12.9 |
| D06e0p3 | 3.1 3.2 3.3 4.2 5.1 | 3 | 16 | 0.679 | 10.3 | 1 | 0.21 | 13.4 |
| **D05e8p3** | 2.1 3.1 3.2 3.3 4.1 5.1 | 3 | 20 | 0.736 | 11.9 | 1 | 0.25 | 14.3 |
| D15e8p3 | 2.1 3.1 3.2 3.3 4.1 5.1 5.3 | 3 | 21 | 0.755 | 12.7 | 1 | 0.26 | 14.6 |
| Dd5e8p3 | 2.1 3.1 3.2 3.3 4.1 5.1 5.3 F.h F.l | 3 | 22 | 0.811 | 15.3 | 1 | 0.33 | 15.8 |
| Dd7e8p3 | 2.1 3.1 3.2 3.3 4.1 4.2 5.1 5.3 F.h F.l | 3 | 23 | 0.849 | 17.2 | 1 | 0.38 | 16.8 |
| Dd7f8p3 | 2.1 2.2 3.1 3.2 3.3 4.1 4.2 5.1 5.3 F.h F.l | 3 | 25 | 0.906 | 20.5 | 3 | 0.41 | 17.4 |
| Dd7fdp3 | 1.1 1.3 2.1 2.2 3.1 3.2 3.3 4.1 4.2 5.1 5.3 F.h F.l | 3 | 29 | 1.000 | 29.2 | 9 | 0.46 | 21.6 |
<!-- pareto:end -->

Reading the hulls: the first steps (SC-3.1, then SC-4.2, then SC-5.1) buy the most per agent-day; SC-3.2 with SC-3.3 (collective use and the hosted twin, which together also complete UC-4) is the next large step; SC-2.1 and SC-4.1 follow; the two first-user runs (UC-5) and SC-5.3 come late, and SC-2.2, SC-1.1 and SC-1.3 last, because they pull in product work (FW-18, SN-13 and FW-9).

## 5. What tradespace finds

The fit (`ts_e1_fit.json`, made by `--fit`) uses all designs, with the four metrics conditioned to larger-is-better by `LogAffinePreconditioner`.

<!-- fit:begin -->
tradespace 0.3.0, `uv run --frozen --with 'tradespace==0.3.0' python docs/user-testing/studies/ts-e1/ts_e1_scoring.py --fit`, on all 20736 designs; metrics weighted coverage, agent-days, standing blocking findings, hours to first use, conditioned by LogAffinePreconditioner (orientation [1, -1, -1, -1]); temperature 15.37 (select_temperature, 10% of designs above).

| Fit | Exponents | Contending set | Share | Pareto design nearest the balanced point |
|---|---|---|---|---|
| 1 term, 3:2:1 | [0.357, 0.0, 0.369, 0.275] | weighted coverage, standing blocking findings, hours to first use (trilemma) | 1.0 | - |
| 3 terms, 3:2:1, term 0 | [0.307, 0.0, 0.635, 0.058] | weighted coverage, standing blocking findings, hours to first use (trilemma) | 0.449 | D0261p3 |
| 3 terms, 3:2:1, term 1 | [0.426, 0.0, 0.295, 0.28] | weighted coverage, standing blocking findings, hours to first use (trilemma) | 0.391 | D05e9p1 |
| 3 terms, 3:2:1, term 2 | [0.344, 0.0, 0.381, 0.275] | weighted coverage, standing blocking findings, hours to first use (trilemma) | 0.161 | D1528p2 |
| 3 terms, 1:1:1, term 0 | [0.293, 0.0, 0.667, 0.04] | weighted coverage, standing blocking findings (dilemma) | 0.511 | D12e1p3 |
| 3 terms, 1:1:1, term 1 | [0.462, 0.0, 0.279, 0.259] | weighted coverage, standing blocking findings, hours to first use (trilemma) | 0.357 | D07f8p2 |
| 3 terms, 1:1:1, term 2 | [0.321, 0.0, 0.414, 0.265] | weighted coverage, standing blocking findings, hours to first use (trilemma) | 0.132 | D1528p2 |
| 3 terms, 9:3:1, term 0 | [0.341, 0.0, 0.436, 0.222] | weighted coverage, standing blocking findings, hours to first use (trilemma) | 0.42 | D00f0p3 |
| 3 terms, 9:3:1, term 1 | [0.556, 0.0, 0.231, 0.213] | weighted coverage, standing blocking findings, hours to first use (trilemma) | 0.36 | Dd5f8p2 |
| 3 terms, 9:3:1, term 2 | [0.407, 0.0, 0.314, 0.279] | weighted coverage, standing blocking findings, hours to first use (trilemma) | 0.22 | D01e0p1 |

Near-frontier association, one term (order as the metrics): [[1.0, -0.639, -0.551, -0.395], [-0.639, 1.0, -0.242, 0.92], [-0.551, -0.242, 1.0, -0.542], [-0.395, 0.92, -0.542, 1.0]].

Term of each option in the three-term fit, at three tier weightings: A Own use 3:2:1 term 2, 1:1:1 term 2, 9:3:1 term 0; B Breadth 3:2:1 term 1, 1:1:1 term 1, 9:3:1 term 1; C Balanced 3:2:1 term 2, 1:1:1 term 2, 9:3:1 term 2; D Certainty 3:2:1 term 2, 1:1:1 term 2, 9:3:1 term 0; E All 29 3:2:1 term 1, 1:1:1 term 1, 9:3:1 term 1; WP6e draft 3:2:1 term 2, 1:1:1 term 2, 9:3:1 term 0.
<!-- fit:end -->

**Which metrics trade.** In the one-term fit and in eight of the nine three-term regions, the contending set is weighted coverage, standing blocking findings and hours to first use: a trilemma. The ninth, term 0 at equal tier weights (1 : 1 : 1), is a dilemma: coverage against standing findings, with hours to first use near zero weight (0.04). Agent-days carry a zero exponent in every fit, at every weighting tried: they never bind. Near the frontier they move with hours to first use (association 0.92 in the conditioned metrics, where both point the same way), so they are not a separate axis of choice.

**Where the knees are.** The three-term fit splits the frontier into three regions. One leans on standing findings (its exponent on them is about 0.64: plans with three passes), one leans on coverage (about 0.43: wide plans, one pass), and one balances the three. The options fall into them: B and E in the coverage region; A, C and D in the balanced region at the base weights, with A and D moving to the findings region when tier 3 weighs far more (9 : 3 : 1). The study's own hull knees (section 4) sit where the regions say: the one-pass knee is a wide plan, the two- and three-pass knees are the same narrower set.

**What the fit cannot show.** Near a frontier some negative association appears among the contending metrics by construction (tradespace's closure note), so the association matrix is read only together with the exponents. The designs are a full enumeration, not a sample, and the metrics are computed from stated rates, so the fit describes the model's trade space, not observed plans.

## 6. Sensitivity of the knees

<!-- sensitivity:begin -->
Tier weights swept (tier 3 : tier 2 : tier 1): the knee for each pass count, and whether each option stays in the Pareto set:

| Weights | Knee, 1 pass | Knee, 2 passes | Knee, 3 passes | A Own use | B Breadth | C Balanced | D Certainty | E All 29 |
|---|---|---|---|---|---|---|---|---|
| 1 : 1 : 1 | D15e8p1 | D15e8p2 | D15e8p3 | no | no | yes | yes | yes |
| 2 : 1 : 1 | Dd5e8p1 | D15e8p2 | D15e8p3 | yes | no | yes | yes | yes |
| 3 : 2 : 1 | Dc7e8p1 | D05e8p2 | D05e8p3 | yes | yes | yes | yes | yes |
| 5 : 2 : 1 | Dc5e8p1 | Dc5e8p2 | Dc5e8p3 | yes | yes | yes | yes | yes |
| 9 : 3 : 1 | Dc6e0p1 | Dc6e0p2 | Dc6e0p3 | yes | yes | no | no | yes |
| 1 : 2 : 3 | D15a8p1 | D15a8p2 | D15a8p3 | no | no | no | no | yes |
| 3 : 1 : 0.01 | Dc6e0p1 | Dc6e0p2 | Dc2e0p3 | yes | yes | no | no | yes |

Random weights per criterion (Dirichlet(1), 1000 draws, seed 0). Share of draws in which each option is in the Pareto set: A Own use 36.1%; B Breadth 19.3%; C Balanced 33.7%; D Certainty 33.2%; E All 29 100.0%.
- Knee with 1 pass: D15e8p1 8.6%; D05e8p1 7.1%; D15a8p1 4.0%; D07e8p1 3.9%.
- Knee with 2 passes: D05e8p2 8.4%; D15e8p2 7.2%; D1528p2 4.1%; D11e8p2 3.8%.
- Knee with 3 passes: D05e8p3 7.1%; D15e8p3 6.0%; D1528p3 4.5%; D11e8p3 4.1%.

Findings model swept (q1, the pass-1 rate per unit of judging; the decay per pass), base weights: whether each option stays in the Pareto set, and the knees:

| q1 | Decay | Knees (1, 2, 3 passes) | A Own use | B Breadth | C Balanced | D Certainty | E All 29 |
|---|---|---|---|---|---|---|---|
| 0.167 | 0.0 | Dc7e8p1, D05e8p2, D05e8p3 | yes | yes | yes | no | yes |
| 0.167 | 0.5 | Dc7e8p1, D05e8p2, D05e8p3 | yes | yes | yes | yes | yes |
| 0.167 | 1.0 | Dc7e8p1, D05e8p2, D05e8p3 | no | yes | no | no | no |
| 0.468 | 0.0 | Dc7e8p1, D05e8p2, D05e8p3 | yes | yes | yes | no | yes |
| 0.468 | 0.5 | Dc7e8p1, D05e8p2, D05e8p3 | yes | yes | yes | yes | yes |
| 0.468 | 1.0 | Dc7e8p1, D05e8p2, D05e8p3 | no | yes | no | no | no |
| 0.769 | 0.0 | Dc7e8p1, D05e8p2, D05e8p3 | yes | yes | yes | no | yes |
| 0.769 | 0.5 | Dc7e8p1, D05e8p2, D05e8p3 | yes | yes | yes | yes | yes |
| 0.769 | 1.0 | Dc7e8p1, D05e8p2, D05e8p3 | no | yes | no | no | no |
<!-- sensitivity:end -->

**Reading.** The knees move with the weights: with every criterion equal (1 : 1 : 1) the knee adds SC-5.3; with tier 3 dominant (9 : 3 : 1) it becomes SC-3.1, SC-3.2, SC-3.3, SC-4.2, SC-5.1 and SC-F.1 heavy and light: the use path, collective use and the first-user runs. Under random weights no single design is the knee more than about one time in ten, so the knee is a region, not a point; the options sit in it. The findings model does not move the knees at all, but it decides whether extra passes are worth anything: with no decay (decay 1) only one-pass plans stay efficient, and with full decay (decay 0) a third pass adds nothing over the second.

## 7. The options

Each option is a hull vertex of section 4: B, C and D are the knees for one, two and three passes at the base weights; A is the first vertex beyond SC-3.1 alone (the steepest step of every hull); E is the end of the two-pass hull. The drafted lean scope is shown beside them for reference.

<!-- options:begin -->
| Option | Design | Runs | Passes | Criteria (of 29) | Weighted | Agent-days | Of which product work | Standing blocking findings | Hours to first use | Pareto |
|---|---|---|---|---|---|---|---|---|---|---|
| A Own use | D0220p2 | 3.1 4.2 | 2 | 10 | 0.434 | 3.9 | 0 | 0.21 | 5.6 | yes |
| B Breadth | Dc7e8p1 | 2.1 3.1 3.2 3.3 4.1 4.2 5.1 F.h F.l | 1 | 22 | 0.830 | 8.1 | 1 | 1.44 | 7.2 | yes |
| C Balanced | D05e8p2 | 2.1 3.1 3.2 3.3 4.1 5.1 | 2 | 20 | 0.736 | 9.3 | 1 | 0.50 | 11.1 | yes |
| D Certainty | D05e8p3 | 2.1 3.1 3.2 3.3 4.1 5.1 | 3 | 20 | 0.736 | 11.9 | 1 | 0.25 | 14.3 | yes |
| E All 29 | Dd7fdp2 | 1.1 1.3 2.1 2.2 3.1 3.2 3.3 4.1 4.2 5.1 5.3 F.h F.l | 2 | 29 | 1.000 | 24.3 | 9 | 0.93 | 16.4 | yes |
| WP6e draft | Dc020p2 | 3.1 F.h F.l | 2 | 8 | 0.377 | 4.5 | 0 | 0.23 | 6.4 | no, dominated |

| Option | Criteria it relaxes | Product work it pulls in | To meet all 29 at its pass count |
|---|---|---|---|
| A Own use | UC-2, UC-3, UC-4, UC-5, UC-6, UC-7, UC-9, UC-10, UC-11, UC-14, UC-15, UC-17, UC-18, UC-19, UC-20, UC-21, UC-22, UC-23, UC-29 | none | Dd7fdp2: add 1.1 1.3 2.1 2.2 3.2 3.3 4.1 5.1 5.3 F.h F.l; product work FW-18v, FW-20, FW-9, SN-13; +20.4 agent-days, +10.8 hours |
| B Breadth | UC-6, UC-7, UC-19, UC-21, UC-22, UC-23, UC-29 | FW-20 | Dd7fdp1: add 1.1 1.3 2.2 5.3; product work FW-18v, FW-9, SN-13; +10.4 agent-days, +3.7 hours |
| C Balanced | UC-5, UC-6, UC-7, UC-19, UC-21, UC-22, UC-23, UC-28, UC-29 | FW-20 | Dd7fdp2: add 1.1 1.3 2.2 4.2 5.3 F.h F.l; product work FW-18v, FW-9, SN-13; +15.1 agent-days, +5.3 hours |
| D Certainty | UC-5, UC-6, UC-7, UC-19, UC-21, UC-22, UC-23, UC-28, UC-29 | FW-20 | Dd7fdp3: add 1.1 1.3 2.2 4.2 5.3 F.h F.l; product work FW-18v, FW-9, SN-13; +17.3 agent-days, +7.3 hours |
| E All 29 | none | FW-18v, FW-20, FW-9, SN-13 | Dd7fdp2: add nothing; product work none; +0.0 agent-days, +0.0 hours |
| WP6e draft | UC-2, UC-3, UC-4, UC-6, UC-7, UC-8, UC-9, UC-10, UC-11, UC-14, UC-15, UC-16, UC-17, UC-18, UC-19, UC-20, UC-21, UC-22, UC-23, UC-28, UC-29 | none | Dd7fdp2: add 1.1 1.3 2.1 2.2 3.2 3.3 4.1 4.2 5.1 5.3; product work FW-18v, FW-20, FW-9, SN-13; +19.8 agent-days, +9.9 hours |
<!-- options:end -->

**What each relaxation costs in use.** A relaxed criterion is a claim the chief engineer cannot make after WP6e; the work still exists, untested. One line each, with what running it needs:

| Criterion | If relaxed, he cannot claim | Run by (needs) |
|---|---|---|
| UC-2 | that an agent's proposal, a person's sign-off, a contradicting judgement and republication work as one cycle on a shared product (DEER, CA/CP) | SC-3.2 (FW-20) |
| UC-3 | that two writers on one hosted instance are kept apart and the refused one knows what to do | SC-3.2 (FW-20) |
| UC-4 | that hosted is first-class: one plan must run collective use hosted and replay a run locally with equal results | SC-3.2 and SC-3.3, with SC-1.2 or SC-3.1 |
| UC-5 | that a first user gets from the onboarding alone to a data product on the heavy and the light kinds (mission R-16) | F.h and F.l |
| UC-6, UC-7 | that SCAT's coders notice nothing, and that heavy coding works through byoo (today byoo's heavy path offers only `stub` and `set_status`) | SC-1.1 (FW-9 and SCAT's reference runs) |
| UC-8 | that leaving everything at draft never blocks work (his 19:29 correction) | SC-4.2, SC-2.1 or SC-1.2 |
| UC-9 to UC-11 | that the light process's confirmation, several perspectives and findings by tier work for the ethnographer | SC-2.1 |
| UC-14, UC-15 | that an operator can show why each decision was made, and that agents propose while people decide | SC-4.1 |
| UC-16 | that the trajectory is legible and append-only | SC-4.1 or SC-4.2 |
| UC-17, UC-18 | that a tool maker reaches a working tool of their own from the documents alone (the bring-your-own claim) | SC-5.1 or SC-5.2 |
| UC-19 | that an assembly refusal teaches what to change | SC-5.3 |
| UC-20 | that a prepared set can be brought in without overwriting reviewed work | SC-3.3 |
| UC-21, UC-22 | that a batch can be signed off in one act, and the reviewed part promoted without working material | SC-1.3 (FW-9) |
| UC-23 | that hand-written interpretations do not go stale unseen | SC-2.2 (SN-13 for the third case) |
| UC-28 | that the process's rule holds on every path (command line, MCP, script, outside edits) | SC-4.2 |
| UC-29 | that the scheme can change and the data migrate without loss, with a snapshot to return to | SC-2.2 (FW-18's version resolution) |

### Option A Own use

SC-3.1 and SC-4.2, two passes. It proves the chief engineer's own use on the agentic kind (set, operate, produce, maintain, UC-1), the literature review on the glossary (UC-12, UC-13), nothing forced (UC-8) and one rule on every path (UC-28). It also covers the trajectory (UC-16) and the five criteria every persona carries besides migration (UC-24 to UC-28). It relaxes 19 criteria: collective and hosted use (UC-2 to UC-4), the first-user runs (UC-5), SCAT (UC-6, UC-7), the light process (UC-9 to UC-11), the operator's audit (UC-14, UC-15), the tool maker (UC-17 to UC-19), bringing in a prepared set (UC-20), batch sign-off and promotion (UC-21, UC-22), stale interpretations (UC-23) and migration (UC-29). It dominates the drafted lean scope on the study's four metrics at the base weights (still at UC-5 weight 6, not at 7; the lean scope is on the Pareto set in 1.2% of 1,000 random weightings), but it gives up what the metrics do not show. Both of A's runs are agentic-on-glossary (SC-4.2 on its fallback pairing), so no user test exercises the heavy or the light kind, or the SCAT or ANT entries. It drops the first-user half of mission R-16 on all three kinds (UC-5) and R-15's one instance per kind. It drops the dry-run of the chief engineer's walk on the kind he chooses, unless he chooses agentic-on-glossary. Meeting all 29 from here adds eleven runs and all four product items: about 20 more agent-days and 11 more hours.

### Option B Breadth

SC-2.1, SC-3.1, SC-3.2, SC-3.3, SC-4.1, SC-4.2, SC-5.1, SC-F.1 heavy and light, one pass. It covers 22 criteria, every one of tier 3 among them, and pulls in one product unit (FW-20, the heavy-glossary pairing for SC-3.2). Its cost is certainty: with no second pass, about 1.4 blocking findings are expected to stand at its end, and WP6e's scope would then take them to the chief engineer rather than re-run. It relaxes UC-6, UC-7, UC-19, UC-21 to UC-23 and UC-29. All 29 from here adds SC-1.1, SC-1.3, SC-2.2 and SC-5.3 with FW-9, FW-18's version resolution and SN-13: about 10 more agent-days.

### Option C Balanced

SC-2.1, SC-3.1, SC-3.2, SC-3.3, SC-4.1, SC-5.1, two passes: the two-pass knee. 20 criteria; FW-20. It relaxes UC-5 (no first-user runs; adding F.h and F.l costs about 2 agent-days and keeps the plan on the hull), UC-28 (no every-path run), and UC-6, UC-7, UC-19, UC-21 to UC-23, UC-29. All 29 from here: about 15 more agent-days.

### Option D Certainty

The same six runs as C, three passes: the three-pass knee. Its standing findings are half of C's (about 0.25 against 0.5) for about 2.6 more agent-days and 3 more hours. It relaxes what C relaxes. It is worth its third pass only if a fix round really lowers the next pass's findings (section 6: at decay 0 or 1 it leaves the Pareto set).

### Option E All 29

Thirteen runs (SC-1.1, SC-1.3, SC-2.1, SC-2.2, SC-3.1, SC-3.2, SC-3.3, SC-4.1, SC-4.2, SC-5.1, SC-5.3, SC-F.1 heavy and light), two passes. Nothing relaxed. It pulls in all four product items: FW-9 (SCAT's coding actions through byoo, 6 units), FW-20 (1), FW-18's version resolution (1) and SN-13 (1). About 24 agent-days and 16 hours to first use; about 0.9 blocking findings expected to stand after the second pass. SC-1.2 is not needed (SC-3.1 carries UC-1 and UC-13, SC-2.1 and SC-4.2 carry UC-8), and SC-5.2 is not needed beside SC-5.1. It is Pareto-optimal under every weighting tried; with three passes it is about 29 agent-days.

## 8. What is a judgement, not a sourced number

All are the study author's, swept or bounded where the table says:

1. **The tier weights 3 : 2 : 1** (the tiers' membership is sourced; the ratio is not). Swept over seven ratios and 1,000 random weightings.
2. **q1 = 0.468**, the midpoint of two recorded block rates of different kinds: 1/6 is a first-review rate (WP8-CI1: 1 of 6 first reviews blocked, `board.md`); 30/39 is a per-round failure rate, not a first-review rate (WP6b-1's record of 22 Dec 13:43: 9 units merged against "about 30" failed review rounds, so about 30 failed of 39 rounds of every kind). The second is an approximate count and counts re-reviews, so it bounds the rate from above. Swept over both ends. Using code-review rates for user-test runs is itself a judgement: no user-test pass has run yet.
3. **The decay per pass, 0.5**, the midpoint of 0 and 1. Swept over both ends.
4. **The sizes of the product work**: FW-9 as 6 units (10 actions at U24b's 2 per unit, plus the codec), FW-20 per pairing as 1 unit (as B4), FW-18's version resolution and SN-13 as 1 unit each.
5. **Which scenarios need which work**: SC-1.3 needs FW-9 (its flags change coded narratives); SC-2.2 needs FW-18's version resolution and SN-13; SC-4.1 and SC-4.2 run on their fallback pairing with no work.
6. **The unit transfers**: that a pass's judging costs one unit per 23 success tests (the WP6e scope's sizing of U2, not a measurement), that binding costs one unit per three scenarios (as U1), that one unit is one agent-day (WP6b-2's planning rate; the measured wall-clock median is 2.3 hours), and four units at once (the low end of the recorded 4 to 8).

Sourced numbers: the success tests per scenario (the matrix), the unit wall-clock median (138 minutes, from git, reproducible from `ffac3545`: every first-parent merge commit of `dev` that has a second parent, whose subject's first 50 characters match `WP6f|WP6b|WP8|TI-` and whose committer date is 22, 23 or 24 Dec (local time, -0500); 61 merges. For each, the minutes from the author time of the oldest commit in `m^1..m^2` to the merge's committer time; the median is the 31st of the 61 sorted values; quartiles 87 and 223), the gate time (52 minutes, `driver-log.md` 23 Dec 00:05), and the two block rates.

## 9. Reproduce

From the repository root, in byoo's own environment (standard library only):

- `uv run --frozen python docs/user-testing/studies/ts-e1/ts_e1_scoring.py --check`: regenerates every marked block, the design table and the chart, diffs them with the committed files, and reads `ts_e1_fit.json` back to check it was made on the same designs (a SHA-256 of the design table) and the same Pareto set; exit 1 on any difference (about 30 seconds). `--write` writes them; no argument prints the blocks.
- `uv run --frozen --with 'tradespace==0.3.0' python docs/user-testing/studies/ts-e1/ts_e1_scoring.py --fit`: the tradespace fit, written to `ts_e1_fit.json` (about 90 seconds). Rerun it after any change to the designs or their metrics, or `--check` fails.
- The test `tests/user_testing/test_ts_e1_study.py` runs `--check`.

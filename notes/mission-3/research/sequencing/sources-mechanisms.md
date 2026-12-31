# Sources by kind: games that estimate, and mechanism and market design

This file is one of the research loop's source kinds for the sequencing engine (`work-packages/WP30-scope-of-work.md`, D-2 and R-2). It reads public work on games and mechanisms that elicit information or estimate a hidden state, on potential games and their convergence results, and on the mechanism and market design that BlockScience and the Dynamical Systems Group have published. It reads them for four things the unit's brief draws from the direction (`notes/inputs/sequencing-engine.md`, 08:04, 08:17 and 08:32): what order of observations and moves a game that estimates needs, what a batch means for price discovery, how the order of moves changes the result, and how several sensors for one variable bear on estimation (6.8). It chooses nothing and writes no contract text; the findings and 6.4's study are U2d's, and the design is U3's.

Words. byoo's own text is in the glossary's words (`docs/vocabulary/glossary.md`), with *signal* and *verdict* in the sense ruled at 08:28 (`work-packages/WP28-decisions.md`): a signal is anything that reaches the core from its subsystems, and a player's request is the controlled input, not a signal. Where a source uses a blockchain word, it is glossed once in byoo's words. Where a source's own term is one the glossary avoids (*scoring rule*, *market maker*, *subsidy*), it is used only to describe that source. *Envelope* is not used. In byoo's text a game of this kind is "a game that estimates".

## 1. Sources

All were read on Thu 31 Dec 2026 (the date from `TZ=America/New_York date`). Where only an abstract page could be read, the row says so, and the file cites nothing beyond it.

| Id | Source | Link | Publisher or author | Date read | What it bears on |
|---|---|---|---|---|---|
| M1 | *Logarithmic Market Scoring Rules for Modular Combinatorial Information Aggregation* (working paper, January 2002) | https://mason.gmu.edu/~rhanson/mktscore.pdf | Robin Hanson, George Mason University | 31 Dec 2026 | A game that estimates by serial reports, each taken against the last; the cost depends only on the first and last report; order and attribution |
| M2 | *Strictly Proper Scoring Rules, Prediction, and Estimation* (JASA 102(477), 2007) | https://sites.stat.washington.edu/raftery/Research/PDF/Gneiting2007jasa.pdf | Tilmann Gneiting and Adrian E. Raftery | 31 Dec 2026 | Why a report must be fixed before the value that resolves it is read; honest reports as the best reply |
| M3 | *Eliciting Informative Feedback: The Peer-Prediction Method* (draft of 15 June 2004; Management Science 51(9), 2005) | https://nmiller.web.illinois.edu/documents/research/elicit.pdf | Nolan Miller, Paul Resnick and Richard Zeckhauser | 31 Dec 2026 | Several reports of one hidden value kept apart and checked against each other; simultaneous and sequential variants; what is revealed when |
| M4 | *An Optimization-Based Framework for Automated Market-Making* (arXiv:1011.1941, 8 Nov 2010) | https://arxiv.org/abs/1011.1941 | Jacob Abernethy, Yiling Chen and Jennifer Wortman Vaughan | 31 Dec 2026 | Path independence: the state after a set of trades does not depend on their order, while each trader's cost does; a quote computed from the state alone |
| M5 | *An Introduction to the Kalman Filter* (TR 95-041, updated 5 Apr 2004) | https://techreports.cs.unc.edu/papers/95-041.pdf | Greg Welch and Gary Bishop, University of North Carolina at Chapel Hill | 31 Dec 2026 | The forecast and correction cycle of a recursive state estimate; several readings for fewer state variables, each with its own noise (6.8) |
| M6 | *Potential Games* (Games and Economic Behavior 14, 1996, pp. 124 to 143, DOI 10.1006/game.1996.0044; read in a course copy of the article) | https://tildesites.bowdoin.edu/~mirfan/files/3210/Monderer_Shapley_1996_Potential%20Games.pdf | Dov Monderer and Lloyd S. Shapley | 31 Dec 2026 | Improvement paths with one deviator at each move; finite improvement; the approximate property for a strict margin (item 2, 08:32) |
| M7 | *Cooperative Control and Potential Games* (IEEE Trans. SMC-B 39(6), 2009) | https://authors.library.caltech.edu/16311 | Jason R. Marden, Gürdal Arslan and Jeff S. Shamma | 31 Dec 2026 | Distributed control as a potential game; one player updates at a time, or a chosen group; restricted, state-dependent action sets |
| M8 | *From Nash to Lyapunov* (1 Oct 2018) | https://blog.block.science/from-nash-to-lyapunov/ | BlockScience blog | 31 Dec 2026 | Legal action sets shape what can be reached; a potential that falls in expectation; convergence without best replies |
| M9 | *Sensor Networks and Social Choice* (research proposal, 30 Jul 2018) | https://raw.githubusercontent.com/BlockScience/conviction/master/social-sensorfusion.pdf | Michael Zargham, in BlockScience's public `conviction` repository | 31 Dec 2026 | Social choice as sensor fusion; conviction voting as a per-block estimate with decay, then a decision; recompute on call |
| M10 | *From Curved Bonding to Configuration Spaces* (WU Vienna, Institute for Cryptoeconomics, working paper 7385, 2019); abstract page only | https://ideas.repec.org/p/wiw/wus051/7385.html | Michael Zargham, Jamsheed Shorish and Krzysztof Paruch | 31 Dec 2026 | A mechanism enforced on every action fixes the reachable states, so a property of them holds for every order of actions |
| M11 | *Exploring Complex Systems Modeling with MAIDs, GDS & cadCAD* (28 Oct 2024) | https://blog.block.science/complex-systems-modeling-maids-gds-cadcad/ | BlockScience blog | 31 Dec 2026 | The entry point he named; read in detail by U2b. Here only for its framing of GDS as a frame for mechanism design and of admissible actions |
| M12 | *The High-Frequency Trading Arms Race: Frequent Batch Auctions as a Market Design Response* (draft of 17 Sep 2013; QJE 130(4), 2015) | https://conference.nber.org/conf_papers/f69665.pdf | Eric Budish, Peter Cramton and John Shim | 31 Dec 2026 | Serial processing against batch processing; batch length, uniform clearing, rationing, priority only across batches, disclosure after each batch |
| M13 | *Flash Boys 2.0: Frontrunning, Transaction Reordering, and Consensus Instability in Decentralized Exchanges* (arXiv:1904.05234, 10 Apr 2019); abstract page only | https://arxiv.org/abs/1904.05234 | Philip Daian, Steven Goldfeder, Tyler Kell, Yunqi Li, Xueyuan Zhao, Iddo Bentov, Lorenz Breidenbach and Ari Juels | 31 Dec 2026 | How position within a block changes a trade's result, and the auction for that position |
| M14 | CoW Protocol documentation: *Batch auctions* and *Competition rules* | https://docs.cow.fi/overview/batch-auctions ; https://docs.cow.fi/cow-protocol/reference/core/auctions/competition-rules | CoW DAO | 31 Dec 2026 | A production batch auction on public chains: a snapshot of orders, uniform prices per direction, a settlement deadline in blocks, a denylist |
| M15 | *Augur: a Decentralized Oracle and Prediction Market Platform (v2.0)* (arXiv:1501.01042v3, 30 Nov 2020) | https://arxiv.org/abs/1501.01042 | Jack Peterson, Joseph Krug, Micah Zoltu, Austin K. Williams and Stephanie Alexander, Forecast Foundation | 31 Dec 2026 | A game that estimates whose resolving fact arrives through a staged, deadlined report, with dispute windows before finality |

Not used: the arXiv abstract of *Multi Agent Influence Diagrams for DeFi Governance* (arXiv:2402.15037) was opened, but its abstract says nothing on order, information or timing, and its full text was not read; U2b reads MAIDs from the post's own citations. No public DSG or BlockScience paper on mechanism design with MAIDs was found; *Generalized Dynamical Systems Part I* (https://ideas.repec.org/p/wiw/wus051/8671.html) is read by U2b.

## 2. How each source works

Each source is read on R-2's seven dimensions. *Pending moves* is the pool of requests received and not yet sequenced; *ordering* is how they are put in one order; *sizing* is how many are taken together; *observations* is how outside facts clear; *identities and replay* is how a request is named and kept from acting twice; *finality* is when a result can no longer change; *permissioning* is who may act. Blockchain words, glossed once: a *transaction* is one signed request to a chain (byoo's move or query); a *block* is a batch of transactions the chain fixes in one order at once; the *mempool* is the pool of transactions received and not yet in a block; a *nonce* is a per-account counter that orders an account's transactions and stops a replay; *finality* is the point after which an entry cannot be undone.

### M1 Hanson's market scoring rule

| Dimension | How it works |
|---|---|
| Pending moves | Not addressed: each report is taken as it comes. |
| Ordering | Strictly serial. Reports are made one at a time, and each is paid the scoring rule's value at the new report less its value at the report it replaces (section "Market Scoring Rules"). A report is therefore a move taken against the current state, the last report. |
| Sizing | One report at a time. The total paid over any number of reports telescopes to the value at the last report less the value at the first, so the sponsor's worst case does not grow with the number of reports or reporters. |
| Observations | The outside fact (which event happened) is read once, after the reports, and only then are reports paid. No outside fact is taken in between reports; each reporter brings its own information into its report. |
| Identities and replay | Not addressed beyond attribution: each report is paid to the one who made it, relative to the one before. |
| Finality | A report is fixed when the next one replaces it; payments are final when the event is resolved. |
| Permissioning | Anyone may change the current report; the paper treats the sponsor's subsidy as the price of that openness. |

The order of reports changes who is paid what but not the sponsor's total, which depends only on the first and last report.

### M2 Gneiting and Raftery's proper scoring rules

A *scoring rule*, in the source's term, pays a forecaster by the forecast it issued and the value that later materialises; it is *proper* when an honest forecast pays best in expectation.

| Dimension | How it works |
|---|---|
| Pending moves | Not addressed. |
| Ordering | One forecast, then one materialised value: the forecast must be issued before the value it is judged against is known, or the rule elicits nothing. |
| Sizing | Not addressed for sequencing; the paper averages a forecaster's results over many cases for comparison. |
| Observations | The materialised value is the outside fact; it clears after the forecast it judges and before the forecast is paid. |
| Identities and replay | Not addressed. |
| Finality | The forecast is fixed when issued; its result is fixed when the value materialises. |
| Permissioning | Not addressed. |

The paper also notes that fitting a forecast's parameters by a proper scoring rule generalises maximum likelihood (its section 9), so one rule can both reward an honest report and fit a forecast to readings.

### M3 Miller, Resnick and Zeckhauser's peer prediction

| Dimension | How it works |
|---|---|
| Pending moves | In the base mechanism every rater announces before any announcement is revealed; the center holds all of them until the last arrives. |
| Ordering | Two variants. Simultaneous: all announcements are collected, then revealed, then paid. Sequential (section 2.4): each rater's report is checked against a later rater's, so a report can be paid only after its reference rater has reported. |
| Sizing | The simultaneous variant takes all raters of one item as one batch; the sequential variant takes them one at a time. |
| Observations | There is no outside fact: the hidden value (a product's type) is never read. Each report is paid by how well its implied belief predicts another rater's report, through a proper scoring rule. |
| Identities and replay | Each rater is known to the center, which assigns each a reference rater; who reported what must be kept apart for the payment to work. |
| Finality | A report's payment is fixed once its reference rater's report is in. |
| Permissioning | The center chooses the raters; honest reporting is an equilibrium only among them. |

Several readings of one hidden value are here kept apart with their sources, and the combining is done by the mechanism's rule, after all are in.

### M4 Abernethy, Chen and Wortman Vaughan's cost-function market maker

| Dimension | How it works |
|---|---|
| Pending moves | Not addressed. |
| Ordering | Trades are taken one at a time, each priced against the quantities sold so far. Path independence (their Condition 1) requires that buying a bundle in two parts costs the same as buying it at once, which implies a cost function whose difference prices each trade (their Theorem 1). |
| Sizing | Any bundle, any split: the state after a set of trades is their sum, whatever their order. |
| Observations | The outcome is read at the end, and each security pays by it. |
| Identities and replay | Not addressed. |
| Finality | Not addressed beyond the final payout. |
| Permissioning | Any trader may ask the price of any bundle, and the price is computed from the current state alone. |

The state update commutes (the sum of the bundles), while each trader's cost depends on the trades before it. Order changes attribution, not the end state.

### M5 Welch and Bishop's filter

| Dimension | How it works |
|---|---|
| Pending moves | Not addressed. |
| Ordering | A fixed cycle at each period: a forecast that carries the estimate forward under the dynamics and the last controlled input, then a correction by the readings of that period (Figure 1-1). |
| Sizing | All readings of one period are taken in one correction; the reading vector may have more entries than the state has variables, related to the state by a declared matrix. |
| Observations | Each reading carries its own declared noise; the correction weighs it by that noise, trusting a precise reading more. The paper does not say how a controlled input is chosen. |
| Identities and replay | Not addressed. |
| Finality | The corrected estimate of a period is the prior of the next; nothing is revised later in the basic form. |
| Permissioning | Not addressed. |

For 6.8, several sensors may read one variable, each held as its own entry with its own noise, and the combining is the correction's, declared with the dynamics.

### M6 Monderer and Shapley's potential games

| Dimension | How it works |
|---|---|
| Pending moves | Not addressed. |
| Ordering | An improvement path is a sequence in which exactly one player deviates at each move, and that player strictly gains (section 2). Every finite ordinal potential game has the finite improvement property: every such path ends, and it ends at an equilibrium (Lemma 2.3, and the remark after it). |
| Sizing | One deviation per move. Simultaneous deviations by several players are outside the result. |
| Observations | Not addressed. |
| Identities and replay | The deviator of each move is named, since the gain is measured on its own payoff. |
| Finality | A maximal path ends at an equilibrium, from which no single deviation gains. |
| Permissioning | A fixed set of players. |

With a strict margin, every path whose every move gains more than the margin is finite in a bounded potential game (Lemma 4.2, the approximate property), and it ends near an equilibrium. The source's potential rises along a path; byoo's improvement rule is written as a fall (C-P3.5), so the sign is reversed; the source's gain is strict and deterministic and its margin is on the deviator's payoff (equal to the potential's change in an exact potential game), while C-P3.5 admits a zero change and 08:32 speaks of an expected one. Whether the chief engineer's coefficient (08:32) is such a margin is the design loop's reading.

### M7 Marden, Arslan and Shamma on distributed control as a potential game

| Dimension | How it works |
|---|---|
| Pending moves | Not addressed. |
| Ordering | In spatial adaptive play and its restricted variant, at each period one player is chosen at random and may change its action, and all others repeat theirs (section III). A group variant chooses a group, which changes its actions together (section V). |
| Sizing | One player, or one declared group, per period. |
| Observations | Each player's choice reads the current joint action; sensor coverage is one of the paper's applications. |
| Identities and replay | Not addressed. |
| Finality | The process settles into a distribution over joint actions that favours a high potential (Theorem 3.1), under the restricted sets' conditions. |
| Permissioning | Each player's allowed actions depend on its previous action (restricted action sets), and convergence needs every action to be reachable by a chain of allowed ones (Assumption 3.2). |

The convergence result is stated for a declared update order (one at a time, or a declared group), and for action sets that depend on the state.

### M8 BlockScience, *From Nash to Lyapunov*

| Dimension | How it works |
|---|---|
| Pending moves | Not addressed. |
| Ordering | Not addressed as a schedule: the post combines every agent's individual downhill move into one update of the whole, and says nothing on their order or timing. |
| Sizing | Not addressed. |
| Observations | Not addressed. |
| Identities and replay | Not addressed. |
| Finality | Convergence is argued for a potential that falls in expectation (a super-martingale), so agents need not play best replies, and convergence is to a neighbourhood of equilibrium. |
| Permissioning | Legal action sets fix what can be reached whatever agents intend; a chain accepts only valid transactions, which is how it enforces them. |

The post ties the potential game to the control engineer's Lyapunov function, and it places the designer's lever in the legal action sets.

### M9 Zargham, *Sensor Networks and Social Choice*

| Dimension | How it works |
|---|---|
| Pending moves | Not addressed. |
| Ordering | Two functions per period: a local estimate from the state and each agent's preference, then a global decision from the state and all estimates (section 2.1). |
| Sizing | One block is one period: conviction for a choice is the last period's conviction times a decay factor, plus the tokens staked on it now (section 2.2). |
| Observations | The proposal treats agents' stakes as what a sensor network fuses, with the chain in the sensor's place. It calls agents' actions signals, which differs from byoo's ruled sense, where a player's request is the controlled input. |
| Identities and replay | Per account: each agent's holdings and choice enter its own term. |
| Finality | No one-shot vote: the decision may change in any period, so an attack must be sustained, not launched once. |
| Permissioning | Token holders; vote buying and collusion are the named threats. |

A chain runs no code between calls, so the per-block decay cannot be iterated each block; the proposal suggests recomputing on each preference update or paying a caller to update (section 2.4).

### M10 Zargham, Shorish and Paruch, bonding curves (abstract)

| Dimension | How it works |
|---|---|
| Pending moves | Not addressed in the abstract. |
| Ordering | Not addressed as a schedule: the abstract's claim is that a property holding across the configuration space holds for every sequence of agents' actions. |
| Sizing | Not addressed. |
| Observations | Not addressed. |
| Identities and replay | Not addressed. |
| Finality | Not addressed. |
| Permissioning | The mechanism is enforced on every action, without assuming agents' utilities. |

The abstract describes configuration spaces as proper subsets of the state space, achievable under the designed mechanisms, and speaks of invariant properties of conservation functions; the glossary's nearest word is *reach*.

### M11 BlockScience's post on MAIDs, GDS and cadCAD

Read in detail by U2b; here only two points of framing. The post presents GDS as a template for dynamical systems shaped by decisions, in which what matters is which actions are feasible and admissible rather than an assumed behaviour, and it calls GDS suited to enforceable contracts and mechanism design. It leaves the order of decisions within a period, and how partial state updates are sequenced, to the workshops' titles. On the seven dimensions it is not addressed here, and U2b's file reads its citations.

### M12 Budish, Cramton and Shim's frequent batch auctions

| Dimension | How it works |
|---|---|
| Pending moves | During a batch interval, orders arrive and may be changed or withdrawn; none is visible to other traders until the auction is run (section 7.1). |
| Ordering | Within a batch, none: all orders are taken together and clear at one price where supply meets demand. Ties at that price are rationed, and the suggested rule fills orders from earlier batches first and pro rata within the last batch filled, so time priority counts only across batches. In the continuous book they compare, orders are processed serially in arrival order, and "somebody is always first". |
| Sizing | A batch length chosen by the exchange (the draft's example is one second); the paper leaves its calibration open. |
| Observations | The outside fact in the paper is a move in a correlated price. In the serial book, many traders act on the same fact at once, and the first message to arrive takes the stale quote; in the batch, those who see the same fact together compete on price, not speed. |
| Identities and replay | Not addressed. |
| Finality | Each batch's result is fixed and announced at its end, with the aggregate supply and demand, so that all know period t's state before acting in t+1. |
| Permissioning | Not addressed. |

The paper leaves open the batch length, tick sizes, circuit breakers and what is disclosed after each batch, and offers its tie rule as a simple suggestion, which marks them as the market designer's choices.

### M13 Daian and others, *Flash Boys 2.0* (abstract)

| Dimension | How it works |
|---|---|
| Pending moves | Bots see pending trades before they are in a block. |
| Ordering | A transaction's position in a block decides how it executes against others; bots bid up fees for earlier positions (priority gas auctions). |
| Sizing | Not addressed in the abstract. |
| Observations | Not addressed in the abstract. |
| Identities and replay | Not addressed in the abstract. |
| Finality | The abstract argues that fees paid for ordering can reward miners for undoing blocks, a systemic risk to the chain's agreement on order. |
| Permissioning | Open: anyone may submit and bid. |

Where order is decided by whoever controls a block's content, the value of that order goes to them.

### M14 CoW's batch auctions

| Dimension | How it works |
|---|---|
| Pending moves | An auction is a snapshot of eligible orders, including orders left unfilled by earlier auctions. |
| Ordering | Within a solution, every order trading the same pair in the same direction gets the same price; solvers propose solutions and the documentation describes how compatible ones are chosen. Within a settlement, an order's declared pre-hooks run before its funds are taken and post-hooks after its proceeds are paid. |
| Sizing | One auction per snapshot; the pages read state no batch duration. |
| Observations | Reference prices convert each solution's surplus to one unit; where they come from is not on the pages read. |
| Identities and replay | Not on the pages read. |
| Finality | A settlement must be included in a block no later than an absolute block number given to the chosen solver (one block on Ethereum mainnet, more on other chains); a solver that misses it can be denylisted. |
| Permissioning | Solvers are bound by rules that CoW DAO enforces socially, with penalties and slashing for systematic violation; traders are open. |

This is the nearest production analogue to a batch declared as a rule: the snapshot, the uniform price per direction and the deadline are each stated as the mechanism's rules.

### M15 Augur's prediction market and its reporting

| Dimension | How it works |
|---|---|
| Pending moves | Orders wait in the trading contracts' book until matched. |
| Ordering | Markets pass through stages: pre-reporting (trading), designated reporting, open reporting, dispute rounds, waiting, fork, finalised. Trading comes before the event's end; the report comes after. |
| Sizing | Reporting runs in consecutive seven-day dispute windows; fees are pooled per window. |
| Observations | The outcome is the outside fact. A designated reporter, named by the market's creator, has 24 hours after the event's end; if it does not report, anyone may, and the creator's bond goes to the first public reporter. Each report can be disputed by a growing bond. |
| Identities and replay | Not addressed on the pages read. |
| Finality | A market is final when a dispute round passes without a successful dispute; a large enough dispute splits the reputation token into one version per outcome. |
| Permissioning | The designated reporter is a role the creator assigns; open reporting and disputing are open to holders of the reputation token. |

The deadline on the outside report is the market's declared rule, and its expiry passes the question to another reporter rather than ending it. The chain world calls Augur an oracle; in byoo's words its report of what happened is a reading of the world, since an oracle's answer is not outside data about the world.

### Across the sources: the four reads

**The order of observations and moves in a game that estimates.** Two orders appear, and they do not conflict. A game that tracks a hidden state (M5, M9) corrects its estimate by the period's readings before carrying it forward (M5) or before deciding (M9), so the readings clear before anything reads the estimate. A game that elicits reports (M1, M2, M3, M15) needs each report fixed before the fact that judges it is read, so the resolving fact arrives after the reports it judges. Both hold at once if every observation clears before the moves that come after it, and a fact that judges an earlier move simply arrives as a later observation. What pays or judges a report is then the game's metrics or laws of motion, not the order. In Augur (M15) the stages make this explicit: trading before the event's end, the report after it, payment after finality.

**What a batch means for price discovery.** M12 is the clearest: a batch turns a race on speed into competition on price, because all who see the same outside fact in one interval are taken together at one price, with priority only across batches and the result announced before the next interval. M14 runs the same idea in production, with the batch as a snapshot of orders and a deadline in blocks. The serial alternative is M1: a market scoring rule takes one report at a time, each against the last. M4 shows what survives batching in such a market: the end state of a set of trades is their sum, whatever their order, while each trader's cost is not. So a game that declares a batch with uniform treatment needs a declared combining rule (a clearing), and a game that declares serial treatment needs a declared order.

**How the order of moves changes the result.** The sources separate four layers. The end state may not depend on order at all: M4's path independence, and M10's claim that a property enforced on every action holds for every sequence of actions. Attribution does depend on order: who is paid what in M1 and M4. Admissibility depends on order where what a player may do depends on the state: M7's restricted action sets, and in byoo the state check and the stale test, under which a move admissible first may be inadmissible second (the reading of 6.3 at 07:57). And the value of acting first on a shared outside fact goes to whoever is first under serial processing (M12), or to whoever controls a block's content (M13). Convergence results for potential games are stated for one deviator per move (M6) or a declared group (M7), so the order is part of what such a result assumes.

**Several sensors for one variable.** M5, M3 and M9 each have several sources bearing on one hidden value. Each keeps every source's report apart with what it needs to weigh or check it (M5's declared noise per entry, M3's rater per report, M9's holdings per account), and each combines them by a declared rule after the period's or the batch's reports are in. None combines them by arrival order.

## 3. What machinery and what rule

R-3 tags each mechanism as machinery every game shares or as a rule a game declares through the ledger slot. The reason column says why, from the sources.

| Mechanism | Sources | Machinery or rule | Why |
|---|---|---|---|
| Holding received moves until they are taken in | M3, M12, M14 | Machinery | Every source that batches holds requests first; none makes holding itself a choice. What is held, and for how long, is the rule below. |
| Batch length, or the size of a block | M9, M12, M14, M15 | Rule | Budish and others leave its calibration open; CoW sets deadlines per chain; Augur fixes seven days; conviction voting uses one block. Each is the mechanism designer's choice. |
| Order within a batch: arrival order, one at a time at random, a declared group, or all at once at one price | M1, M6, M7, M12, M13 | Rule | The sources show each as a design choice with different results: serial processing rewards speed (M12, M13), uniform clearing removes it (M12, M14), and convergence results assume one deviator or a declared group per move (M6, M7). |
| Ties and rationing within a batch, and priority across batches | M12 | Rule | The paper offers one rule and calls it a suggestion. |
| Observations taken into the state of play before the moves that read them | M5, M12 | Machinery | R-3 fixes it in the base. The filter corrects before the next controlled input, and the batch auction announces each batch's result before the next. |
| The resolving fact read after the report it judges | M1, M2, M3, M15 | Rule, inside the machinery above | A report must be fixed before the fact that judges it is read. This is not a different order: the fact clears before the moves that come after it, and the report was an earlier move. When the resolving fact is due is the game's (Augur's stages). |
| What a player may see while a batch is open | M12 | Rule | Sealed until the end is the paper's choice against spoofing; the continuous book shows each change. The listing's content mid-batch is a declared choice. |
| A deadline on an outside reply (a reading or an oracle's answer), and what follows its expiry | M14, M15 | Rule | CoW's settlement deadline and Augur's 24 hours are each declared; Augur escalates to another reporter, CoW denylists. |
| The check that a move does not raise a declared potential, or lowers it by a margin | M6, M7, M8 | Machinery that applies a rule | The base evaluates an improvement rule today (C-P3.5, C-B5.10). The potential, the margin and whether any rule applies are the game's (08:32). |
| The update order that a potential-based rule's convergence assumes | M6, M7 | Rule | One deviator per move, or a declared group; a game that relies on the result declares the order its proof needs. |
| How several readings of one variable are combined | M3, M5, M9 | Rule | The filter's combining is declared with its dynamics; peer prediction's is the mechanism's; conviction voting's estimate and decision are declared functions. In byoo it is the observation update of the world model (C-P1). |
| Carrying each reading's source and time with it | M3, M5 | Machinery | Both the filter and peer prediction need each reading's source to weigh or check it; an observation already carries its source and time into the state of play (C-B1.12). |
| The pricing function, scoring rule or bonding curve | M1, M2, M4, M10 | Rule | Each is the game's laws of motion and metrics, not sequencing: a game declares it in its world model. |
| Recording who made each move and what state it was taken against | M1, M4, M6 | Machinery | Payment in M1 and M4 depends on the predecessor state; M6's path names the deviator. The ledger records both (C-B3). |
| A time-driven update between moves (decay per block) | M9 | Rule, run by machinery | The decay is the game's forecast by its laws of motion; the base runs a forecast only where a check asks (C-P1), which matches the recompute on call that M9 proposes for a chain. |
| When a result becomes final | M12, M14, M15 | Rule for an outside fact; machinery for a move | A move's final states are the base's (C-B5.25); when an outside fact stops being disputable is the game's (Augur's windows). |

## 4. Bearing on the folded questions

Each question is taken as request 6 states it (`notes/mission-3/design/requests/6-phase-3-findings.md`). Today's byoo behaviour comes first, then the options the sources suggest, by how much changes. No option is preferred.

### 6.3 A spent identity repeated by another actor (an input)

**Today.** Another verified actor naming a spent identity is refused at the role check as not permissible to the role and sees nothing of the first move (WP27, 20:09 and 20:14; `spec/functional/base.py::decide`; `tests/functional/test_move_identity.py`). The ruling at 07:57, an input here, scopes a move identity by its actor, so that identity from another actor becomes a new move, decided on its merits.

**Evidence.** In M1 and M4 a move's payment is fixed by who made it and the state it was taken against; in M6 each move of an improvement path names its one deviator; in M3 each report is tied to its rater for the check against another. None of these sources treats one actor's report as a repeat of another's.

**Options it suggests.** (a) As the 07:57 input: the identity is scoped by its actor, and the ledger records the actor with each move. (b) As (a), and a game that estimates may also declare, through the ledger slot, that a report of one actor is checked against another's (M3), which reads the record and changes no identity.

### 6.6 Events with no case

**Today.** A list of entries with no case passes as one chain, and C-B3.8 says only that the case fixes the chain.

**Evidence.** In M12 each batch's clearing and its announced aggregate belong to the batch, not to any one order; in M9 the per-block decay belongs to no voter; in M15 a dispute window's fee pool belongs to the window. Each source has events whose owner is a batch or a period, not a single case.

**Options it suggests.** (a) As today: case-less events form one chain, which would hold batch and period events with the base's own. (b) Case-less events form one chain per kind, so that batch results and the base's own events are kept apart. (c) A batch or period is itself the key of its events' chain, which adds a key beside the case; this is the largest change and reads the sizing rule above.

### 6.8 One sensor for a variable, or several

**Today.** Binding refuses a second sensor for a variable; two sensors reading one record do so under two variables (the fishery example's pins).

**Evidence.** M5's reading vector may be longer than its state, each entry with its own declared noise, and the combining is the correction's. M3 keeps each rater's report apart with its source and combines them only by the mechanism's rule, after all are in. M9 fuses many agents' stakes per period through a declared estimate, then decides. In all three, several sources bear on one hidden value, each kept apart until a declared rule combines them.

**Options it suggests.** (a) As today: one sensor per variable, and a game that fuses readings declares one variable per sensor and a derived fact computed by its observation update, which is today's two-variable pattern. (b) Several sensors per variable, each reading held apart with its source, procedure and time, and a guard names the reading it reads. (c) Several sensors per variable, and the observation update reads all of a variable's readings of a resolution at once and writes the one fact, as M5's correction does; the combining is the game's.

### 6.11 A deadline for an oracle's call

**Today.** The base sets no bound, and `Hooks` declares only immediate or later.

**Evidence.** M15 declares a 24-hour window for the designated reporter and seven-day dispute windows, and on expiry passes the question to open reporting rather than closing it. M14 gives the chosen solver an absolute deadline in blocks and denylists a solver that misses it. M12's batch length is a deadline on every order in the batch. Each source declares its deadline as a rule of the mechanism. Of the three, only CoW's solvers work something out, which is nearest to byoo's oracle; Augur's report is a reading of the world in byoo's words, and M12's orders are moves, so their bearing on an oracle's call is by analogy.

**Options it suggests.** (a) As today, and the contract says a deadline is the custodian's to enforce on the hookup. (b) The game declares a deadline with the oracle's binding, and an expiry reads as cannot be determined. (c) As (b), and the game also declares what follows an expiry (asking another oracle, or waiting for the next batch), as M15 does; this adds a declared fallback to the binding.

### 6.12 What a tool of the adapter is

**Today.** No adapter is built; the listing's rows are one per action and case, and an estimated row is a call to an oracle.

**Evidence.** In M4 any trader may ask the price of any bundle, and the price comes from the current state alone, with no outside call. In M12 nothing of a batch's orders is shown while it is open; the aggregate is announced after. A view's cost and content depend on the mechanism: a quote from the state is free, and what is shown mid-batch is a declared choice.

**Options it suggests.** (a) An entry is one action in one case, and each fetch costs one listing, oracle calls included. (b) An entry is an action with the case as an argument, and each fetch costs one listing. (c) The list is from the declarations alone with no oracle call, and the rows with their verdicts and estimates are a separate call; under a batch rule, what a row shows while a batch is open is the game's declared choice (M12).

### Not borne on by these sources

6.2, 6.4, 6.5, 6.9, 6.10 and 6.13: the sources say nothing on refusal content, the ledger entry's byte form, a retry after the chain's head moved, how long an identity is remembered, what an actuation carries, or the word for a ledger event's wrapper.

## 5. For the design loop

- Take: clear a resolution's observations before its moves, and announce each batch's result before the next batch's moves are decided (M5's forecast and correction cycle; M12's disclosure at each batch's end).
- Take: batch length, order within a batch, ties and what is shown mid-batch as rules the game declares through the ledger slot, with the base only holding, cutting and applying (M12, M14).
- Take: where a game declares a potential-based admissibility rule, apply moves one at a time against the state the last one left, or as a group the game declares, because the convergence results assume one deviator or one declared group per move (M6, M7).
- Take: carry each reading's source and time with it into the state of play, and leave any combining of readings to the game's observation update (M3, M5).
- Avoid: letting arrival order alone decide who acts first on an outside fact that many players see at once, unless the game declares it, since serial order gives the first arrival a rent (M12, M13).

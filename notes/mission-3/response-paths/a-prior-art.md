# Path A's prior art: a response that acts on the game

WP37's D-1 page for path A (unit A1; `work-packages/WP37-scope-of-work.md`, G1, R-3, with amendments 1 and 2; `work-packages/MISSION-3-decisions.md`, Fri 01 Jan 2027, 08:56). Written on Fri 01 Jan 2027 from 09:06 (`TZ=America/New_York date`). Path A is a response or playbook whose target is the game itself: pausing a stage or an action, freezing a role, changing a setting within its bounds, an emergency revision, or a return to an earlier game version. Under amendment 2 it serves L3, release control on the game's state, and the custodian's acts on the game under L1. This page reads the prior art; A2 trades it. Nothing here is weighed or picked.

Prior art's names (halt, circuit breaker, pause guardian, incident, height) are used only as its names. For byoo's own things the page uses the glossary's words (`docs/vocabulary/glossary.md`), and *response* as an everyday word; it proposes no term. T2's prior art (`notes/mission-3/closure/trades/t2-incident-reporting.md`, section 1) is cited, not surveyed again (default 4). The unit's trace is `work-packages/WP37-A1-trace.md`.

## The five questions, and what byoo has today

Each source is read against G1's five questions, shortened below as:

- **Who:** who may act: governance, the custodian, or a role in the game.
- **In or out:** a move in the game (guarded, in the ledger), or an act on the deployment outside it.
- **Recursion:** a game whose world model is another game's declaration (the VSM report's G1 (b), `notes/consultations/vsm-byoo-substrate.md`; default 5).
- **Sequencing:** how the response meets moves already admitted or queued, and whether they become stale.
- **Replay:** how replay stays exact, with the game version in force at each resolution index.

What byoo affords today, for reading the sources against:

- *In the game.* A role's grant names an action and may name a stage (C-K1.3), so a granted write that moves a case to a stage where an action has no grant pauses that action for that case: the fishery's `close_season`, granted to the warden at *open* (`notes/mission-3/closure/fishery/declaration.py`). A write may change a fact within what admissibility allows; the fishery's `quota` is a fact, though no action writes it yet. Admissibility never depends on who is moving (glossary *rules*), and a grant holds no condition (C-K1.1, C-K1.3), so today a role's permission is withdrawn only by moving the case's stage, which leaves a grant with no stage in force (C-P5.4), or by a guard on a switch fact where the role's actions are its alone.
- *Beside the game.* A coupling answers a check and reaches no actuator (C-K7.7); a play is guidance and reaches no check (C-P6.7).
- *Outside the game.* A revision is adopted under the rules of change, which governance sets and play cannot change, and the custodian puts the adopted version into use (glossary *revision*, *rules of change*, *custodian*). A declaration changes only with a new game version, and the base adds no change at run time (`notes/mission-3/design/sequencing.md`, section 8; C-P4.7). The core offers five operations and no other (C-B5.1).
- *Replay.* The version in force is recorded with what runs under it (C-P1.6), and every event carries the versions in force (C-B3.3). A queued move is applied or becomes stale, and a later receipt settles it before the next move on its case is checked (C-B5.25, C-B5.27).

## 1. Chain governance

Chains are the nearest prior art: a replicated ledger whose rules must change while play runs, with exact replay demanded by every node.

### 1.1 Halts and restarts outside the chain

**What it does.** When a chain cannot go on, its validators stop and restart it by agreement outside the chain. Solana's guide has them pick the last optimistically confirmed slot, make a snapshot there with a hard fork, and restart with `--wait-for-supermajority` at that slot and an expected bank hash; stake of validators that do not return may be deactivated in a new snapshot (Anza, *Restarting a cluster*, [docs.anza.xyz/operations/guides/restart-cluster](https://docs.anza.xyz/operations/guides/restart-cluster)). Ethereum's 2016 DAO fork moved funds by an irregular state change at block 1,920,000, adopted by the clients that chose it (Ethereum Foundation blog, 20 July 2016, [blog.ethereum.org/2016/07/20/hard-fork-completed](https://blog.ethereum.org/2016/07/20/hard-fork-completed)).

- **Who:** the validators' hosts, coordinated off chain; no role on the chain.
- **In or out:** out. The restart is an act on the deployment; the chain records only its result.
- **Recursion:** none.
- **Sequencing:** everything after the chosen slot is dropped; transactions in flight are lost and must be sent again.
- **Replay:** exact only with the fork's slot and hash known to every replayer, a fact kept outside the chain's own rules.

**Takes; leaves.** byoo can take the rule that a restart names its point (a resolution index) and the state hash there. It leaves the off-chain coordination and the dropped tail: in byoo an applied move is final (C-B5.25) and its entry chained (C-B3.8), and the DAO fork shows what an irregular state change costs in external legitimacy.

### 1.2 Upgrades at a height

**What it does.** The Cosmos SDK's upgrade module schedules a `Plan` (name, height, info) through a governance proposal carrying `MsgSoftwareUpgrade`. At the height the old binary stops the state machine, saves the plan and exits; the new binary runs the upgrade handler registered under the plan's name (`SetUpgradeHandler`), which migrates state. A node on the new binary too early panics. `MsgCancelUpgrade`, also by proposal, removes a plan, and the module advises a height far enough away to leave time for a cancelling vote; `query upgrade applied` reports the block at which a past upgrade ran (Cosmos SDK, *x/upgrade*, [docs.cosmos.network/sdk/latest/modules/upgrade/README.md](https://docs.cosmos.network/sdk/latest/modules/upgrade/README.md)). Beneath it, CometBFT applies consensus parameter updates returned for block H to block H+1, and validator updates over H+1 to H+3 (CometBFT, *ABCI++ methods*, [github.com/cometbft/cometbft/blob/v0.38.x/spec/abci/abci++_methods.md](https://github.com/cometbft/cometbft/blob/v0.38.x/spec/abci/abci++_methods.md)).

- **Who:** governance, by proposal and vote; validators' hosts then swap the binary (often with Cosmovisor).
- **In or out:** both. Scheduling is a move in the chain, in its ledger; the binary swap is an act on the deployment that the chain's halt forces.
- **Recursion:** in practice: the governance module's state holds a plan over the chain's own code. It is one chain, not two.
- **Sequencing:** a fixed boundary. Every block below the height runs the old rules and every block from it the new; a change decided at H applies from H+1, never inside a block.
- **Replay:** exact by height ranges: each range replays with the binary in force there, and the applied-upgrade record says where the ranges meet.

**Takes; leaves.** byoo can take the boundary (a revision in force from a named resolution index, decided before it), the record of where each version began, a handler that maps the state of play from one version to the next, and a cancel path that needs time. It leaves the forced halt: byoo's custodian puts versions into use and need not stop play to do so.

### 1.3 The Cosmos SDK's circuit module

**What it does.** The circuit module disables named message types, or all of them, instead of halting the chain. An account holds one of four levels: none, some messages (the type URLs listed), all messages, or super admin, which may also grant levels. `MsgAuthorizeCircuitBreaker` grants or revokes a level and is sent by the module authority (the governance module account by default) or a super admin; `MsgTripCircuitBreaker` disables a type URL; `MsgResetCircuitBreaker` enables it again. The state is two maps, the accounts' permissions and the disabled list. A transaction is refused at an ante decorator and again at the message router, which also catches messages nested inside others (Cosmos SDK, *x/circuit*, [pkg.go.dev/cosmossdk.io/x/circuit](https://pkg.go.dev/cosmossdk.io/x/circuit)).

- **Who:** accounts granted a level, under governance's authority; scoped by message type.
- **In or out:** in: each trip and reset is a transaction, in the ledger, checked like any other.
- **Recursion:** none.
- **Sequencing:** a trip applies to every transaction ordered after it; one already in the mempool is refused when it is delivered.
- **Replay:** exact: the disabled list is chain state, so replay reproduces every refusal.

**Takes; leaves.** This is a drop-in form: the functional slot (disable named actions), the contract (authorize, trip, reset; levels scoped by action; a disabled list checked before the action runs) and a build. byoo can take all three as a shape. It leaves the super-admin level, which grants authority from inside play and so touches the rules of change.

### 1.4 Pause guardians and timelocks

**What it does.** OpenZeppelin's `Pausable` adds a paused flag, modifiers that let a function run only when not paused (or only when paused), and events on each change (cited by T2, section 1). Compound III names a pause guardian beside the governor: either may pause supply, transfer, withdraw, absorb and buying collateral, each by its own flag, for a vulnerability no one foresaw (Compound, *Governance*, [docs.compound.finance/governance](https://docs.compound.finance/governance/)). OpenZeppelin's `TimelockController` holds every governance action for a minimum delay between scheduling and execution, with proposer, executor and canceller roles (OpenZeppelin, *Governance*, [docs.openzeppelin.com/contracts/5.x/api/governance](https://docs.openzeppelin.com/contracts/5.x/api/governance#timelockcontroller)).

- **Who:** a named guardian, one account, for the fast narrow act; governance, behind a delay, for everything else.
- **In or out:** in: pausing is a call on the contract, in the chain's ledger.
- **Recursion:** the timelock is a contract whose target is other contracts' settings: a small step towards recursion.
- **Sequencing:** a pause refuses calls ordered after it; the timelock's delay lets participants see a change coming and act before it applies.
- **Replay:** exact, since the flags are state.

**Takes; leaves.** byoo can take the split: a fast, narrow, reversible response for a named role, and a slow, broad one for governance behind a visible delay. Whether the fast role may also resume, or only governance, is left for A2.

### 1.5 Emergency shutdowns

**What it does.** Maker's Emergency Shutdown Module lets any holder deposit MKR, which is burned; once the deposits reach a threshold set by governance, the module calls `End.cage()`, which freezes the contracts, fixes collateral prices and opens a settlement in which holders redeem. It cannot be undone (Maker, *ESM, detailed documentation*, [docs.makerdao.com/smart-contract-modules/shutdown/emergency-shutdown-module](https://docs.makerdao.com/smart-contract-modules/shutdown/emergency-shutdown-module), which now redirects; source, [github.com/makerdao/esm](https://github.com/makerdao/esm)).

- **Who:** any stakeholder willing to burn stake; no role is needed, and cost is the guard.
- **In or out:** in: the trigger and the freeze are transactions.
- **Recursion:** none; the settlement is a last stage of the same contracts.
- **Sequencing:** every later call meets the frozen state; only settlement actions remain.
- **Replay:** exact.

**Takes; leaves.** byoo can take the last stage: a shutdown that moves every case to a stage where only settling actions are granted, declared in advance. It leaves the burn as the guard, which suits a permissionless game more than a permissioned one.

## 2. Runtime assurance and the Simplex architecture

**What it does.** ASTM F3269-21 sets out run-time assurance for aircraft functions too complex to verify at design time: a safety monitor watches the complex function and, at the edge of a safe region, a switch hands over to a recovery function that is simple enough to assure; an input manager conditions what both receive (ASTM, *F3269-21*, [store.astm.org/f3269-21.html](https://store.astm.org/f3269-21.html)). The Simplex architecture, its source, was built for upgrading the software that steers a process while it runs: the new controller drives the process, a verified safety controller stands by, and a decision module switches back when the state approaches the boundary of the region from which the safe one can recover (D. Seto, B. Krogh, L. Sha and A. Chutinan, "The Simplex architecture for safe on-line control system upgrades", *Proc. American Control Conference*, 1998, doi:10.1109/ACC.1998.703255; L. Sha, "Using simplicity to control complexity", *IEEE Software* 18(4), 2001).

- **Who:** the monitor, by a rule fixed at design time; no person decides in the moment.
- **In or out:** in, in the source's terms: the switch is part of the assured design. In byoo's terms it is a change of the game version in force, so out, unless both versions sit inside one game.
- **Recursion:** yes, in shape: the monitor and switch act on which controller is in force, not on the process.
- **Sequencing:** the switch happens at a sample boundary, early enough that the recovery function still has room.
- **Replay:** the sources set no record format; replay would need which controller was in force at each step, and why each switch happened.

**Takes; leaves.** byoo can take a fallback game version held ready and known good, a switching condition declared in advance over the envelope, and the rule that the fallback is simpler than what it replaces. A return to an earlier version is exactly Simplex's move. It leaves the automatic switch for now: in byoo, putting a version into use is the custodian's, and adopting one is governance's under the rules of change.

## 3. Supervisory control (Ramadge and Wonham)

**What it does.** A discrete event process's events are split into controllable and uncontrollable ones. A supervisor watches the event string and, after each, enables or disables controllable events only; it can never prevent an uncontrollable one. A specification can be enforced exactly when it is controllable, and there is a unique least restrictive supervisor for the rest, the supremal controllable sublanguage (P. J. Ramadge and W. M. Wonham, "Supervisory control of a class of discrete event processes", *SIAM J. Control Optim.* 25(1), 1987, doi:10.1137/0325013; "The control of discrete event systems", *Proc. IEEE* 77(1), 1989). Later work splits supervisors into modules and layers, and asks when a high-level supervisor acting on an abstraction stays consistent with the layer below (W. M. Wonham and K. Cai, *Supervisory Control of Discrete-Event Systems*, Springer, 2019; H. Zhong and W. M. Wonham, "On the consistency of hierarchical supervision in discrete-event systems", *IEEE Trans. Automatic Control* 35(10), 1990).

- **Who:** the supervisor, a separate component; the theory does not say who writes it.
- **In or out:** beside the process: it acts only by disabling events, so the process it supervises is unchanged.
- **Recursion:** yes: hierarchical supervision is a supervisor over an abstraction of a supervised process, and consistency between the layers is the theorem to prove.
- **Sequencing:** the supervisor decides between events; an event already under way is not recalled.
- **Replay:** the closed loop is the product of the process and the supervisor, so replay needs both, with the supervisor's state at each event.

**Takes; leaves.** byoo's split maps closely: players' moves are controllable, signals (readings, receipts, answers) are not, and a response can withdraw permissions but not stop the world. The least restrictive rule suggests that a pause withdraws only what the hazard needs. byoo leaves the synthesis of supervisors, which needs a finite-state description of play that the designer need not give.

## 4. Market circuit breakers

**What it does.** US equity markets halt all listed stocks for 15 minutes when the S&P 500 falls 7% or 13% from the prior close before 3:25 p.m., and for the rest of the day at 20%. Limit up, limit down sets a price band for each stock; a stock at its band enters a limit state, and if it does not move back within 15 seconds, trading pauses for five minutes, which the listing market may extend, and every other market must observe. Trading reopens by an auction at the listing exchange (FINRA, *Guardrails for market volatility*, [finra.org/investors/insights/guardrails-market-volatility](https://finra.org/investors/insights/guardrails-market-volatility); the LULD plan, [luldplan.com](https://www.luldplan.com/)). After the fact, trades that are clearly erroneous may be broken or adjusted under published criteria (FINRA Rule 11890, [finra.org/rules-guidance/rulebooks/finra-rules/11890](https://www.finra.org/rules-guidance/rulebooks/finra-rules/11890)).

- **Who:** the rules, approved in advance by the regulator; the listing exchange declares the pause and may extend it. Discretionary regulatory halts exist beside them.
- **In or out:** in: thresholds, durations and reopening are market rules, and the pause is a state every market reads.
- **Recursion:** none; the plan sits over many markets, one level up.
- **Sequencing:** orders outside the band are not executed; during a pause orders wait, and the reopening auction settles them together. A pause near the close turns into the closing procedure.
- **Replay:** exact from the published rules and the consolidated record; broken trades stay in the record as broken.

**Takes; leaves.** byoo can take a response declared in full before it is needed (trigger, duration, who may extend, how play resumes), a pause with a set length rather than an open one, and a defined treatment of what waited. Breaking trades after the fact is left: in byoo an applied move is final (C-B5.25), its entry is chained (C-B3.8) and its actuation done. The nearest form is a later move whose writes reverse it, which is what a broken trade kept in the record already is.

## 5. Ostrom: graduated sanctions and conflict resolution

**What it does.** Long-lived commons share design principles (E. Ostrom, *Governing the Commons*, Cambridge University Press, 1990, ch. 3; restated and tested by M. Cox, G. Arnold and S. Villamayor Tomás, "A review of design principles for community-based natural resource management", *Ecology and Society* 15(4):38, 2010, [ecologyandsociety.org/vol15/iss4/art38](https://www.ecologyandsociety.org/vol15/iss4/art38/)). Among them: sanctions graduated to the seriousness and repetition of the breach, applied by monitors accountable to the users (5); rapid, low-cost local arenas for resolving conflicts (6); collective-choice arrangements that let those affected change the rules (3); and nested enterprises, with rule-making at several levels (8). Her later framework separates operational rules, the collective-choice rules that change them, and the constitutional rules that change those (E. Ostrom, *Understanding Institutional Diversity*, Princeton University Press, 2005).

- **Who:** monitors accountable to the users, and local arenas the users can reach.
- **In or out:** in: sanctions are rules; changing rules is a level above play.
- **Recursion:** yes, and central: rules at one level are what the level above acts on.
- **Sequencing:** graduated: a first step is light and quick, heavier steps follow repetition.
- **Replay:** not addressed; the record is the community's.

**Takes; leaves.** byoo can take graduation (the lightest response first, a heavier one only if the situation persists), a response that targets one role or case before the whole game, a low-cost arena for contesting a response (adjudication, under the rules of change), and the three levels, which match play, revision and the rules of change. It leaves the social machinery that makes sanctions accepted.

## 6. Incident practice

T2 has surveyed NIST SP 800-61, SRE incident command, ITIL 4, voluntary reporting and Beer's channel (T2, section 1). For path A its sources add three points. NIST's containment strategies are chosen in advance, with criteria such as the need to preserve evidence and the time the strategy takes (SP 800-61 Rev. 2, section 3.3.1, since superseded by Rev. 3, [csrc.nist.gov/pubs/sp/800/61/r2/final](https://csrc.nist.gov/pubs/sp/800/61/r2/final)). SRE command gives only its operations role the right to change the running service, and hands command over explicitly (T2, section 1). Kill switches, long-lived toggles the operations side flips at run time, are one form of such a change, kept few and visible (P. Hodgson, *Feature Toggles (aka Feature Flags)*, martinfowler.com, 2017, [martinfowler.com/articles/feature-toggles.html](https://martinfowler.com/articles/feature-toggles.html)).

- **Who:** one named role changes the service; others advise and communicate.
- **In or out:** out: the service is changed from outside, by configuration or release.
- **Recursion:** none.
- **Sequencing:** contain first, then remove the fault, then restore; a rollback is the usual first response.
- **Replay:** the timeline and the postmortem, outside the service.

**Takes; leaves.** byoo can take responses chosen in advance with their criteria, one role that acts on the game while others advise, and the rule that the first response is the one easiest to undo. It leaves toggles outside the declaration, which byoo's replay could not see.

## 7. The rest of R-3's list, as it bears on path A

- **Ashby's ultrastability** (W. R. Ashby, *Design for a Brain*, 2nd ed., Chapman and Hall, 1960). When an essential variable leaves its limits, step functions change the parameters of the main loop until it is stable again. It is path A in its purest form: a second, slower loop that acts on the game's settings, triggered by the envelope. Who: the slower loop, declared in advance; in or out: beside the main loop; recursion: yes, a loop over the main loop's settings; sequencing: it acts after the essential variable leaves its limits; replay: not addressed. byoo can take the trigger over the envelope and the slower loop; it leaves the random search.
- **Beer's algedonic channel** (T2, section 1). The higher level may change the lower one's limits or resources once an alert persists: a path A response that follows escalation. T2 picked the reporting side; the response side is this path's.
- **Mode logic and degraded modes** (N. Leveson, L. D. Pinnel, S. D. Sandys, S. Koga and J. D. Reese, "Analyzing software specifications for mode confusion potential", *Workshop on Human Error and System Development*, Glasgow, 1997). A mode change alters what inputs mean; confusion arises when a change is silent or indirect. byoo can take a response that is announced to every player it affects, and visible in the listing. Degraded modes inside the game are path B's.
- **Control barrier functions** (A. D. Ames and others, "Control barrier functions: theory and applications", *European Control Conference*, 2019, [arxiv.org/abs/1903.11199](https://arxiv.org/abs/1903.11199)). A filter changes each input as little as needed to stay in a safe set: envelope maintenance inside the game, read on B1's page.

## 8. Across the sources

| Source | Who | In or out | Recursion | Sequencing | Replay |
|---|---|---|---|---|---|
| Halt and restart (1.1) | validators' hosts | out | none | tail dropped | fork point kept outside |
| Upgrade at a height (1.2) | governance, then hosts | both | one chain over its code | boundary at H; H+1 | ranges by version |
| Circuit module (1.3) | granted levels, under governance | in | none | after the trip | state |
| Pause guardian, timelock (1.4) | guardian; governance behind a delay | in | timelock over settings | after the pause; delay before change | state |
| Emergency shutdown (1.5) | any stakeholder, at a cost | in | none | last stage | state |
| Runtime assurance, Simplex (2) | a declared monitor | in the design | monitor over versions | at a step, with room left | not set; a switch log needed |
| Supervisory control (3) | a supervisor | beside | layered supervisors | between events | product of both |
| Market circuit breakers (4) | the rules; the listing market | in | none | waiting orders, auction | record; breaks kept |
| Ostrom (5) | accountable monitors | in; rules a level up | levels of rules | graduated | not addressed |
| Incident practice (6) | one operations role | out | none | contain first | timeline outside |

**What recurs.** The fast response is narrow, declared in advance, named by action or role, and easy to undo; the broad one goes through governance behind a delay. Every in-chain form keeps its state in the ledger, so replay is exact without a record kept outside. A change of rules applies from a boundary, never inside a step, and the record says where each version began.

## 9. Best practices by level (amendment 2)

For the synthesis's coverage table. Each row names a practice and its sources; nothing is weighed. L2 is listed only where a path A source bears on it; B1 carries it.

**L1, the custodian's.**

| Practice | Sources |
|---|---|
| Stop play, or one hookup, when it cannot go on safely; restart at a named point with its state hash | 1.1, 1.2 (the halt at a height), 6 |
| Put an adopted version into use at a declared boundary; keep the old one to hand | 1.2, 2, 6 |
| Restore a known-good version, then find the fault | 2, 6 |
| Secure and replace hookups and credentials; withdraw an actor's access outside the game | 1.1 (stake deactivated), 6 |
| Keep the record of where each version began and why each stop happened | 1.2, 2, 6 |

**L2, the game's behaviour** (as path A's sources bear on it).

| Practice | Sources |
|---|---|
| Refuse a named action while a declared condition holds, automatically | 2, 3, 4 |
| Graduate the response to the severity and persistence of what happened | 4, 5, 7 (Ashby, Beer) |
| Announce a change of mode to every player it affects | 4, 7 (mode logic) |

**L3, release control on the game's state.**

| Practice | Sources |
|---|---|
| A narrow pause of named actions, granted to a named role, reversible, in the ledger | 1.3, 1.4, 4 |
| A settlement stage declared in advance, reached by a declared trigger | 1.5, 4 (the closing procedure) |
| A change of a setting within bounds set in advance, as a move | 1.4, 7 (Ashby) |
| A versioned change in force from a declared resolution index, decided before it, with a cancel path and a delay | 1.2, 1.4 (timelock) |
| A state mapping from one version to the next, run once at the boundary | 1.2 (handlers) |
| A fallback version held ready, simpler than what it replaces, with its switching condition declared | 2 |
| Replay at the version in force: each event names it, and the record says where each range began | 1.2, 2; byoo's C-P1.6, C-B3.3 |
| Moves waiting at a change settled by a declared rule (applied, stale, or settled together) | 1.2, 4 |
| The response contestable afterwards, by a low-cost arena | 5 |

## 10. Candidate alternatives for A2

Grouped as amendment 1 asks, for each kind of response: (i) the existing slots unchanged; (ii) an extension of a named existing slot; (iii) a new slot. Drop-in forms from the prior art are noted. Nothing is weighed or picked, and no candidate is presumed (default 5). Amendment 2's criteria (minimality, the bare game unchanged) are A2's to apply. Candidates that change a contract's or the glossary's meaning are his (G4; D-3's proposed text): 2 (ii) touches C-K1.3, C-P5.4 and the glossary's *rules* and *role*; 4 (iii) and 5 (iii) the glossary's *custodian*, who puts a version into use; 4 (ii) and 5 (ii), where a version takes force at a declared resolution index, C-P1.6 and `sequencing.md` section 8.

**1. Pause an action or a stage.**
- (i) A granted write moves a case to a stage where the action has no grant (the fishery's `close_season`). For the whole game, a pause move on each case, or a switch every case's guard observes, with a MUST guard on the paused actions; since a move's writes are scoped to its case (C-K2.7), whether one move can set it for every case is A2's to settle. *Couplings* as they are: a C-K7 coupling answers that MUST guard over the switch fact, and stays unable to write (C-K7.7).
- (ii) *Rules:* a declared list of actions the game may disable at run time, checked before admissibility, with the action that trips and resets it granted by C-K1.
- (iii) A response slot holding declared switches, their scopes and who may flip them. Drop-in form: the Cosmos SDK's circuit module (functional slot, contract of authorize, trip and reset by scoped levels, and a build); `Pausable` for the per-action flag.

**2. Freeze a role.**
- (i) By stage: a granted write moves the case to a stage where the role has no grant; a grant with no stage, such as `survey` at `"*"`, is not withdrawn so. Or, where the role's actions are its alone, a guard on a switch fact over those actions (kind 1); a guard cannot name the role, since admissibility never depends on who is moving. Outside the game, the custodian withdraws the actor's access at identification, an existing L1 act, not a move.
- (ii) *Roles:* a grant that may be suspended at run time by a granted action, which C-K1.1, C-K1.3, C-P5.4 and C-P5.5 forbid today.
- (iii) The response slot of 1, scoped by role as well as by action.

**3. Change a setting within its bounds.**
- (i) The setting is a fact of the world model (as the fishery's `quota`), written by a granted action whose stage scope includes it, with admissibility holding it within bounds; a move, in the ledger, replayed like any other.
- (ii) *Rules:* declared settings with bounds set on the governance surface, each writable only by a named role; the bounds change only by revision.
- (iii) A settings slot whose values are versioned apart from the declaration. Drop-in form: a module's parameters changed only by its authority, as the circuit module's authority is governance by default.

**4. An emergency revision.**
- (i) A new game version adopted under the rules of change and put into use by the custodian, outside play; replay by the versions each event carries (C-P1.6, C-B3.3).
- (ii) *Rules (the rules of change):* a declared fast path, narrow in what it may change, with a delay, a cancel path and an expiry, and a boundary at a declared resolution index.
- (iii) Recursion: a game whose world model is this game's declaration, whose moves propose and adopt revisions, and whose actuation puts a version into use through the custodian's deployment (the VSM report's G1 (b)). Drop-in form: the upgrade module (a plan of name, index and information; a handler that maps the state; a cancel; the record of where each version began).

**5. Return to an earlier version.**
- (i) The custodian puts the earlier version back into use, as any revision; the state of play is carried or mapped by hand.
- (ii) *Rules (the rules of change):* a declared return path, naming the version and the state mapping, adopted faster than a new revision because it is known good.
- (iii) A fallback slot: a known-good version held ready beside the one in force, with its switching condition declared over the envelope. Drop-in form: ASTM F3269's monitor, switch and recovery function; Simplex.

**6. Shut down to settlement.**
- (i) A settlement stage that every case may enter by a granted write, in which only settling actions are granted.
- (ii) *Rules:* a declared condition that starts the move of every case to that stage at once; *roles:* the start granted to a role, or open to any player at a declared cost.
- (iii) As 1's response slot, with a last, irreversible switch. Drop-in form: Maker's Emergency Shutdown Module.

**Across the kinds, for A2's sequencing and replay questions.** Moves queued at a response: applied under the version in force when they were admitted, made stale, or settled together at reopening (1.2, 4). A response that breaks past moves (the DAO fork, broken trades) is not a candidate: an applied move is final (C-B5.25), its entry is chained (C-B3.8) and its actuation done; the nearest form is a later move whose writes reverse it. *Playbooks* carry no candidate as a slot, since a play reaches no check (C-P6.7); a play for the role that runs each response stays available under (i) for every kind.

# WP37 — Scope of work: a research sprint on response paths

| | |
|---|---|
| **Status** | DRAFT for the ACE (Fri 01 Jan 2027, 08:58, by a scope agent for PM15). Approved only by the recorded act below. Nothing in this package is executed before then |
| **Supervisor (accountable)** | mzargham |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP37-decisions.md` (not yet written) |
| **Acceptance record** | The ACE's acceptance in `WP37-decisions.md` |
| **Mission** | `MISSION-3.md`, phase 3, R-15, R-18; `MISSION-3-decisions.md`, Fri 01 Jan 2027: 08:56 (WP37, the source of this scope), 08:49 (incident reporting and response, WP36-T2), 02:22 (new gaps traded; past trades reopened on evidence), 02:21 (the closure; R-18's reading); 31 Dec 2026, 19:33 (adopt over invent); `WP36-decisions.md`, 08:56 (T2 narrowed). Inputs: T2's page (`notes/mission-3/closure/trades/t2-incident-reporting.md`, on branch WP36-T2); the VSM report (`notes/consultations/vsm-byoo-substrate.md`, G1's recursion option and section 6, question 1 (c)); the contracts (`notes/mission-2/architecture/contracts/`); the design record's studies (`notes/mission-3/design/trade-studies/`); the closure's extended fishery (`notes/mission-3/closure/fishery/`, from E1a) |

## Purpose

When play leaves its envelope, or a disturbance threatens to push it out, something must answer. This sprint finds how byoo answers, along two paths: a response that acts on the game itself (path A), and the game's own rules bringing play back within its envelope (path B). Each path's alternatives are read against prior art, traded in the design record's form, and picked; each pick is shown working on the extended fishery through the engine, or the reason it cannot be shown yet is named. It is a package of its own so that WP36's closure stays convergent (08:56).

## Goals and non-goals

- **G1. Path A, a response that acts on the game.** A response or playbook whose target is the game: for example pausing a stage or an action, freezing a role, changing a parameter within its bounds, an emergency revision, or a return to an earlier version. Its questions answered: who may do it (governance, the custodian, a role in the game); whether it is a move in the game (guarded, in the ledger) or an act on the deployment outside it; whether it is a game whose world model is another game's declaration (the VSM report's recursion option); how it is sequenced with moves already admitted or queued (stale or not); and how replay stays exact (the version in force at each resolution index). Traded and picked.
- **G2. Path B, envelope maintenance inside the game.** The paths by which play returns within its envelope through the game's own rules. Candidates: couplings (a permission that holds only while a metric is in range, C-K7); the potential rules; a stage for recovery; plays for an addressable situation, with a role that runs them; degraded modes. Traded and picked.
- **G3. The picks shown working.** Each pick exercised in the extended fishery through the node, or the reason it cannot be shown yet.
- **G4. Text for him.** Where a pick changes a glossary term or a contract's meaning, the proposed text, for his review (R-15; a new term is a glossary ruling and his, 08:49).
- **Not:**
  - the rig's CI/CD and CA/CP themselves (phase 5's template game); the VSM report's other findings;
  - the reporting side (detect, report, triage and escalate), which T2 keeps (WP36-decisions, 08:56);
  - a change to a contract, `spec/`, `tests/`, the glossary, the design record, the closure's files, `MISSION-3.md`, `pyproject.toml` or `uv.lock`: a needed change is proposed text;
  - any binary beyond CometBFT v0.38.17; any address beyond 127.0.0.1; a live platform workspace or credential;
  - an outward act.

## Deliverables

All paths are under `notes/mission-3/response-paths/` *(default 1)* unless named otherwise.

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **Prior art, one page per path**, `a-prior-art.md` and `b-prior-art.md`: each source on the row's list read from public sources, with what byoo could take and what it leaves; T2's prior art cited, not repeated | G1, G2 |
| D-2 | **The trades, one page per path**, `a-trade.md` and `b-trade.md`, in the design record's form: the question, sources, alternatives, criteria traced to the mission's requirements and contract clauses, weights, scores, a sweep of the weights, the pick, and the losing options with what would reopen them | G1, G2 |
| D-3 | **The synthesis**, `synthesis.md`: the two picks and how they meet (a path A response that path B's rules cannot reach, and the reverse); each glossary term or contract-meaning change as proposed text, with the clause it touches; each past trade reopened, marked for the packet | G3, G4 |
| D-4 | **The runs**, `fishery/`: each pick exercised on the closure's extended fishery through the node, with tests, one command, and its output pasted whole in `fishery/README.md`; or the reason a pick cannot be shown yet | G3 |
| D-5 | **The records**: `work-packages/WP37-decisions.md`, `WP37-progress.md`, one trace per unit, `board.md`, and WP37's row in `INDEX.md` | G1–G4 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **The design record's form.** Each D-2 page has every section a study in `notes/mission-3/design/trade-studies/` has; every criterion names the requirement or contract clause it traces to; the sweep is reproducible from the page | Inspection against a study page's sections; a fresh review recomputes the totals and the sweep |
| R-2 | **The row's questions answered.** D-2 for path A answers each of G1's five questions; D-2 for path B takes each of G2's candidates as an alternative or rules it out with its reason | Cross-check of D-2 against the 08:56 row |
| R-3 | **Prior art read, not adopted wholesale.** D-1 covers each source on the row's list: runtime assurance and the Simplex architecture (ASTM F3269); supervisory control (Ramadge and Wonham); control barrier functions; Ashby's ultrastability and Beer's algedonic channel; mode logic and degraded modes in safety-critical work; Ostrom's graduated sanctions and conflict-resolution mechanisms; incident practice (NIST SP 800-61, SRE incident command); chain governance (halts, upgrades at a height, the Cosmos SDK's circuit module, pause guardians, emergency shutdowns); market circuit breakers (limit up, limit down). Public sources only; a private repository is read for understanding, never named or quoted | Cross-check of D-1 against the list; a fresh review of the citations; `tests/scripts/test_no_local_paths.py` |
| R-4 | **Text for him (R-15).** Every change to a glossary term or a contract's meaning that a pick needs is in D-3 as proposed text, marked for his review; a reopened trade names its evidence, keeps the old table and marks a flip for the packet (02:22) | D-3 against D-2's picks; a fresh review |
| R-5 | **Shown working, or the reason.** Each pick is exercised by a named test whose requests pass through the CometBFT node, compared with the base line by line where `spec/` covers it, in WP33's form. For example, B: the stock below its range switches off harvest by a coupling; A: a response changes a quota through a versioned change, and replay is exact at each resolution index. A pick not shown names what it waits on | D-4's pasted output; the one command |
| R-6 | **Proof, not base (R-18, as 02:21 reads it).** The code lives under `notes/mission-3/response-paths/`, says in its README that it is phase 3 proof, and imports WP33's harness and the closure's fishery rather than copying or editing them | The README; a fresh review |
| R-7 | **Untouched.** Contracts, `spec/`, `tests/`, the glossary, the design record, the closure and the lock are unchanged | `git diff --exit-code <merge base> -- notes/mission-2 notes/mission-3/design notes/mission-3/closure spec tests scripts docs/vocabulary MISSION-3.md pyproject.toml uv.lock` passes, where `<merge base>` is `git merge-base origin/dev HEAD` |
| R-8 | **The allowed machinery only.** CometBFT v0.38.17 from WP33's cache; one validator; 127.0.0.1; emulated platforms; no credential; no new binary | The traces; `grep -rnE '([0-9]{1,3}\.){3}[0-9]{1,3}' notes/mission-3/response-paths \| grep -v '127\.0\.0\.1'` is empty, and `grep -rnoE 'v0\.[0-9]+\.[0-9]+' notes/mission-3/response-paths \| grep -v 'v0\.38\.17'` is empty |
| R-9 | **Method.** Test first; units of about 600 lines or fewer, fix rounds of 60 or fewer, each reviewed fresh; glossary words, with prior art's names (incident, circuit breaker, halt) used only as its names; no AI attribution; record times from `date` | The units' reviews; `ruff format --check` and `ruff check --no-force-exclude` on the folder; `scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt` on it |

## Definitions

- **Good:** he reads one synthesis and sees how a game answers when play leaves its envelope, from inside by its own rules and from outside on the game, why each pick won, what it asks of him, and a run that shows it.
- **Good enough:**
  - each path has its alternatives traded in the design record's form (D-1, D-2) and a pick;
  - each pick is shown working in the extended fishery through the node, or the reason it cannot be shown yet is named (D-4);
  - every glossary term and contract-meaning change is proposed text for him (D-3);
  - R-1 to R-9 hold, and a fresh review bounded to them finds no open defect;
  - `scripts/check.sh --full` and CI on `dev` are green.
- **Done:** good enough, **no open item unresolved**, and the ACE's acceptance recorded.

## Units (the PM's call), sized first

| Unit | Work | Size |
|---|---|---|
| A1 | path A's prior art (D-1) | about 300 lines |
| A2 | path A's alternatives and trade (D-2) | about 300 |
| B1 | path B's prior art (D-1) | about 300 |
| B2 | path B's alternatives and trade (D-2) | about 300 |
| S | the synthesis and its proposed text (D-3) | about 350 (amendment 1) |
| F1 | path B's pick through the node (D-4) | about 300 |
| F2 | path A's pick through the node (D-4) | about 300 |

Documents first. A1 and B1 may start on approval, side by side: they touch no node. A2 follows A1, and B2 follows B1; each takes T2's page as an input once it is merged (its respond, recover and learn rows, left unpicked for WP37). S follows A2 and B2. F1 follows B2, and F2 follows A2; both wait for WP35's coverage gate and WP36-E1b's merge, and never run nodes on the harness while a WP35 C unit does. F1 waits for WP36-E2's couplings as well; where a pick rests on any other part a later WP36 E unit delivers, the F unit waits for it or names it as the reason (G3). A finding of an F unit that changes a pick or its proposed text is fixed forward into D-3 by the PM. The PM closes the records after the last unit. Each unit stops at 600 lines, and each fix round at 60; a round sized over 60 goes to the ACE first.

**Blast radius.** Writes: `notes/mission-3/response-paths/`; `work-packages/WP37-*.md`, `board.md`, `briefs/`, `INDEX.md` (WP37's row only). Outside the repository: WP33's cache and per-run temporary folders. Not: anything R-7 names, WP33's harness and the closure's fishery (imported, not edited), `.github/`.

## Agent's defaults (approved or changed as one decision; each is a revisable default)

1. The pages live in their own folder, `notes/mission-3/response-paths/`, beside `closure/` and `research/`, since they are neither a study nor a closure trade.
2. The design record's form is that of `notes/mission-3/design/trade-studies/` (question, sources, alternatives, criteria and weights, scores, robustness, recommendation, losing options).
3. The runs live in `response-paths/fishery/` and extend the closure's declaration by import, so WP36's E units and WP37 never edit the same file; a closure row for them is WP36's call.
4. T2's prior art is cited in D-1, not surveyed again.
5. Recursion (a game whose world model is another game's declaration) is one alternative for path A, scored like the others, not presumed.
6. A new word a pick needs (for example for a degraded mode or a response) is proposed in D-3 and not used as a byoo term before his ruling.

## Open decisions

None at the problem level: the 08:56 row settles the problem. The Agent's defaults list goes to the ACE as one item at the gate.

## Amendments

1. **The picks framed as slots** (the ACE, on his direction; `WP37-decisions.md`, Fri 01 Jan 2027, 09:02). The response operators, internal (path B) and external (path A), are slots: new ones, or extensions of existing ones.
   - **D-2:** for each operator the alternatives are (i) the existing slots unchanged, (ii) an extension of a named existing slot (couplings, playbooks, rules or roles), and (iii) a new slot. All three are scored.
   - **D-3:** the synthesis proposes the picked slot in drop-in form: the functional slot and its place in the game profile (must, should or may); the logical contract clauses by number, with test forms; and the physical build an F run fills. The slot, game-profile and clause text are for him.
   - **D-4:** the F runs fill that slot through the node.
   - **Size:** S may grow to about 350 lines. Nothing else changes.
2. **The objective: the smallest set of affordances at three levels** (the ACE, on his direction; `WP37-decisions.md`, Fri 01 Jan 2027, the row after amendment 1).
   - **Good:** the smallest set of affordances with which best practice for effective and safe behaviour can be built at three levels: L1, the custodian's; L2, the game's behaviour (path B); L3, release control on the game's state (path A).
   - **D-1:** each prior-art page lists its sources' best practices by level (L1, L2, L3).
   - **D-2:** two heavily weighted criteria. *Minimality:* fewer slots, clauses and terms win, and reusing a slot beats a new one at equal coverage. *The bare game unchanged:* a new affordance is "may" in the game profile unless shown otherwise.
   - **D-3:** a coverage table, with each level's best practices from D-1 as rows and the game designer, the custodian, the players and governance as columns. Each cell names the affordance that builds the practice, or reads "not buildable". The pick is the smallest set with no "not buildable" cell, or the gaps are named.
   - **Scope:** CI/CD and CA/CP themselves stay out; their affordances in the base are in.
   - **T2:** its picks are read against this objective at its merge review; T2 is not changed now.
3. **Withdrawn** (`WP37-decisions.md`, 09:12). The envelope pattern and the framing of amendment 3 are research input only: A2, B2 and S may draw on them and score any part they judge a real alternative.
4. **The trades re-cut around his approved needs** (the ACE, on his approval; `WP37-decisions.md`, Fri 01 Jan 2027, 09:38; the needs in `notes/mission-3/response-paths/needs-proposal.md`).
   - **D-2:** one trade per group of needs, not per path. A2 takes N7, N8, N9 and N11 (adaptation onto the game and its governance); B2 takes N1 to N6 (inside the game); N10 is split between them by where each part lands. Each need's first alternative is *the machinery as built*, inside the game or outside it through the loop he named: the game's continuous analysis and publication reporting out, the designer adjusting, and the change returning through the custodian's integration and delivery. A widened contract and a new slot follow.
   - **Criteria:** *change to byoo* is weighted heaviest, counted by the clauses, slots and terms changed, and a need met with no change scores full marks on it. It supersedes amendment 2's minimality criterion; *the bare game unchanged* stays.
   - **D-3:** maps each need to its pick; the coverage table's rows become N1 to N11.
   - **D-4:** the runs become tests with sample organisations: at least one scenario per need on the example games (the extended fishery first), with the stress review's scenarios as the stress set.
   - **Inputs**, as research input and not requirements: the stress review (`notes/consultations/stress-review-adaptive-layers.md`), whose order the trades follow (the coverage of each need by the machinery as built first, then a trade only of what it cannot meet), and the VSM review (`notes/consultations/vsm-byoo-substrate.md`).
   - Units, sizes and stops are unchanged.
5. **A ladder for each need** (the ACE, on his direction; `WP37-decisions.md`, the row after amendment 4). Each need climbs the ladder and stops at the first rung that meets it: (0) the machinery as built; (1) components and plugins that fill existing slots through their present contracts and extend along the slots' lines, with no base change; (2) a widened contract; (3) a new slot. *Change to byoo* counts base changes only: contracts, slots, glossary terms and `spec/`. Rung 1 scores full marks on it and is judged on its own size and its reuse across games. D-3 names, for each rung-1 pick, the slot it fills and the clauses it relies on; D-4's sample organisations exercise those components.
6. **Guides at rung 0; players' acts declared in the game** (the ACE, on his direction; `WP37-decisions.md`, the row after amendment 5).
   - Rung 0 includes user documentation: the machinery as built plus a guide for a real activity of governance, the game designer or the custodian. D-3 names the guide, its role and the activity.
   - Anything a player does, a provisioned agent acting as a player included, is declared in the game (roles, grants, rules, plays). A pick that leaves a player's act to documentation does not meet its need.
   - A component that fills none of the game's slots is judged as (a) declared in the game, where a player acts through it; (b) the custodian's hookup or binding under an existing contract, with a custodian's guide; or (c) the organisation's. Otherwise it climbs the ladder with its cost shown. A pick that drops to rung 0 is marked.

# WP38 — Scope of work: the identity slot study

| | |
|---|---|
| **Status** | DRAFT for the ACE (Fri 01 Jan 2027, by PM15). It is approved only by the recorded act below, and nothing in it is executed before then |
| **Supervisor (accountable)** | mzargham |
| **Approval record** | The ACE's approval under the chief engineer's mandate, quoted with its time in `work-packages/WP38-decisions.md` (not yet written) |
| **Acceptance record** | The ACE's acceptance in `WP38-decisions.md` |
| **Mission** | `MISSION-3.md`, phase 3, R-15, R-16, R-18; `MISSION-3-decisions.md`, Fri 01 Jan 2027: 12:21 (WP38, the source of this scope), 12:13 (the engine is a slot), 02:22 (new gaps traded; past trades reopened on evidence); 31 Dec 2026, 19:33 (adopt over invent). Inputs: the contracts C-B4 (identity and role authority, `notes/mission-2/architecture/contracts/bindings.md`), C-P5 (roles) and C-B5's identification at entry (C-B5.2, C-B5.10, C-B5.28, C-B5.29); WP35-M1's credentials page (`notes/mission-3/research/mitigations/credentials.md`); the packet's H16 (a queued move's actor and roles); WP37's synthesis (the provisioned agent declared in the game, its provisioning the custodian's) |

## Purpose

Players play as themselves, and cannot take actions their identities lack. Inside the game this holds today: the authority vouches, the game maps claims to roles, and the base keeps nothing (C-B4.4). There is a gap at actuation, where a provisioned actuator acts under its own identity. Identity is a slot. This study shows that the slot handles the likely cases of identity without preordaining an identity model. Where a case forces a choice, the study trades the options with explicit pros and cons and scores, and keeps the old tables.

## Goals and non-goals

- **G1. The cases, each shown handled or its gap named.** Each likely case is read against the slot's clauses: GitHub as the first identity of record (a stable numeric subject, the handle as a claim, organisation and team claims), email, single sign-on (OIDC and SAML), public keys with rotation, Trust over IP (DIDs, verifiable credentials, a trust registry), agents with principals, anonymous and permissionless play, and one person with several identities. Each case is handled as built, handled by a binding the custodian provides, or a gap that goes to a trade.
- **G2. The four trades, and the cross-cutting questions.** Each has options, explicit pros and cons and scores, with old tables kept.
  1. Several authorities and identity linking: a broker (Keycloak, Dex) against a binding that holds several authorities against one authority per rig.
  2. Evidence: the credential dropped at entry (today) against keeping the signed request or presentation against keeping its hash.
  3. How an agent's principal reaches the role check.
  4. The identity an actuation runs under: provisioned (today) against delegated by token exchange against declared per actuator.
  - The cross-cutting questions: stable subjects, revocation and expiry in the middle of a case (with H16), and key rotation.
- **G3. Shown on stubs.** The cases and picks are exercised through the base with the file authority, and by a GitHub authority adapter on stubs.
- **G4. Text for him, and the packet's item.** Where a pick changes a contract's meaning, the study gives proposed clause text for his sight (R-15). It also gives lines for the custodian's guide, and one identity item for the fresh packet.
- **Not:**
  - an identity model chosen for games: the slot stays open, and a recommendation says what the custodian or the game declares, never what every game must use;
  - a real sign-in, account, credential or live workspace; a call to any network service;
  - a change to a contract, `spec/`, `tests/`, the glossary, the design record, the closure's files, `MISSION-3.md`, `pyproject.toml` or `uv.lock`: a needed change is proposed text only;
  - a new runtime dependency, or any binary (a broker is read from its documentation, not run);
  - a private source: WP34's conditions hold (reference clones are read-only; private repositories are read for understanding only and never named; confidential specifications are not opened);
  - an outward act.

## Deliverables

All paths are under `notes/mission-3/identity/` *(default 1)* unless named otherwise.

| ID | Deliverable | Serves |
|---|---|---|
| D-1 | **The cases**, `cases.md`: each case's standards and tools, read from public documentation, with a paper test against the slot's clauses (C-B4.1 to C-B4.n, C-P5, C-B5.2, C-B5.10, C-B5.28, C-B5.29). The verdict is handled as built, handled by the custodian's binding, or a gap, with the trade it goes to | G1 |
| D-2 | **The trades**, one page each (`t1-authorities.md`, `t2-evidence.md`, `t3-agent-principal.md`, `t4-actuation.md`), in the design record's form: the question, sources, options with explicit pros and cons, criteria traced to requirements and clauses, weights, scores, a sweep of the weights, the pick, and the losing options with what would reopen them. The cross-cutting questions are answered where they bear: stable subjects and linking in T1, revocation, expiry and rotation in T2 with H16 | G2 |
| D-3 | **The stubs**, `proofs/`: tests through the base with the file authority, one or more per case the paper test calls handled, and a GitHub authority adapter on stubs (numeric subject, handle as claim, organisation and team claims, a rejected and an unreachable authority). Each has one command, with its output pasted whole in `proofs/README.md` | G3 |
| D-4 | **The synthesis**, `synthesis.md`: each case and trade to its pick; the proposed clause text for his sight, each with the clause it touches and a test form; lines for the custodian's guide; the fresh packet's identity item, drafted with today's text first and no lean; each past trade reopened, marked for the packet | G4 |
| D-5 | **The records**: `work-packages/WP38-decisions.md`, one trace per unit, `board.md`, and WP38's row in `INDEX.md` | G1 to G4 |

## Requirements

| ID | Requirement | Checked by |
|---|---|---|
| R-1 | **The design record's form.** Each D-2 page has every section a study in `notes/mission-3/design/trade-studies/` has. Every criterion names the requirement or clause it traces to, every option lists its pros and cons, and the sweep is reproducible from the page | Inspection against a study page; a fresh review recomputes the totals and the sweep |
| R-2 | **Every case read.** D-1 holds each of the eight cases of the 12:21 row, each with its public sources, its paper test against named clauses, and its verdict; every gap goes to one of the trades or is traded on its own page | Cross-check of D-1 against the 12:21 row |
| R-3 | **The slot not preordained.** No pick requires one identity model of every game: each says what the authority binding, the custodian or the game declares, and which cases it leaves open | A fresh review of D-2 and D-4 |
| R-4 | **Text for him (R-15).** Every change to a contract's meaning that a pick needs is proposed text in D-4, with its clause and a test form, for his sight; a reopened trade names its evidence, keeps the old table and marks a flip | D-4 against D-2; a fresh review |
| R-5 | **Shown on stubs.** Each case the paper test calls handled, and each pick where it can be shown, has a named test through the base with the file authority or the GitHub adapter on stubs; where one cannot be shown, the reason is named | `proofs/README.md`; the tests run in the gate |
| R-6 | **Proof, not base (R-18).** The code lives under `notes/mission-3/identity/proofs/`, says in its README that it is phase 3 proof, and imports `spec/` and its file authority rather than copying or editing them | The README; a fresh review |
| R-7 | **Untouched.** Contracts, `spec/`, `tests/`, the glossary, the design record, the closure and the lock are unchanged | `git diff --exit-code <merge base> -- notes/mission-2 notes/mission-3/design notes/mission-3/closure spec tests scripts docs/vocabulary MISSION-3.md pyproject.toml uv.lock` is empty |
| R-8 | **No network, credential or new dependency.** The stubs make no network call and hold no real credential; no package is added | A fresh review of `proofs/`; R-7's diff on `pyproject.toml` and `uv.lock`; the tests pass with the network off *(default 4)* |
| R-9 | **Method.** Test first; units of about 600 lines or fewer, fix rounds of 60 or fewer, each reviewed fresh; glossary words, with standards' names (DID, OIDC, SAML, verifiable credential) used only as their names; no AI attribution; record times from `date` | The units' reviews; `ruff format --check`; the vocabulary check |

## Definitions

- **Good:** he reads one synthesis and sees that the identity slot takes each likely case, what each trade chose and why, what it asks of him, and stubs that show it, with no identity model imposed on a game.
- **Good enough:**
  - each of the eight cases is read, with a verdict (D-1);
  - the four trades, and the cross-cutting questions, are traded in the design record's form with a pick (D-2);
  - the cases called handled and the picks are shown on stubs, or the reason is named (D-3);
  - every contract-meaning change is proposed text for him, and the packet's identity item is drafted (D-4);
  - R-1 to R-9 hold, and a fresh review bounded to them finds no open defect;
  - `scripts/check.sh --full` and CI on `dev` are green.
- **Done:** good enough, **no open item unresolved**, and the ACE's acceptance recorded.

## Units (the PM's call), sized first

| Unit | Work | Size |
|---|---|---|
| I1 | the cases: sources and paper tests (D-1) | about 500 lines |
| I2 | T1, several authorities and linking, with stable subjects (D-2) | about 400 |
| I3 | T2, evidence, with revocation, expiry mid-case (H16) and key rotation (D-2) | about 450 |
| I4 | T3, the agent's principal, and T4, the actuation's identity (D-2) | about 550 |
| I5 | the stubs: the cases through the base with the file authority, and the GitHub adapter on stubs (D-3) | about 550 |
| S | the synthesis, proposed text, the guide's lines and the packet's item (D-4) | about 350 |

I1 starts on approval. I2, I3 and I4 follow I1 and may run side by side, since they write different pages. I5 follows I1, and adds a stub for each pick once its trade is merged, in a second unit if it passes 600. S follows I2 to I5. Each unit is reviewed fresh and merged through a gate. WP38 runs beside the critical path, and does not wait on WP35's coverage gate.

**Blast radius.** Writes: `notes/mission-3/identity/`; `work-packages/WP38-*.md`, `board.md`, `briefs/`, `INDEX.md` (WP38's row only). Not: anything R-7 names.

## Agent's defaults (approved or changed as one decision; each is a revisable default)

1. The pages live in their own folder, `notes/mission-3/identity/`, beside `response-paths/` and `closure/`.
2. The design record's form is that of `notes/mission-3/design/trade-studies/`, with a pros and cons list added for each option, as the 12:21 row asks.
3. The stubs' tests live beside the proof, in `proofs/tests/`, and the gate runs them, as it runs the coverage tests; they are not added to `tests/`.
4. R-8's "network off" is checked by a test fixture that fails any socket connection attempt.
5. The broker option of T1 is read from the documentation of Keycloak and Dex only; neither is run.
6. GitHub is read as the first identity of record from its public OIDC and REST documentation: the numeric user id as the subject, the login as a claim, and organisation and team membership as claims. The adapter's stub answers in that shape.
7. The fresh packet's identity item is drafted in D-4 and handed to the ACE, who builds the packet.

## Open decisions

None at the problem level: the 12:21 row settles the problem. The Agent's defaults list goes to the ACE as one item at the gate.

## Amendments

None.

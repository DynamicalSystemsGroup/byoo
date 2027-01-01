# T1c: verified claims in the record

| | |
|---|---|
| **Status** | WP38's trade T1c, a page of deliverable D-2 (`work-packages/WP38-scope-of-work.md`, G2; R-1, R-3, R-4, R-9), written by unit I5c under `work-packages/briefs/wp38-i5c-brief.txt`, on the ACE's call of Fri 01 Jan 2027, 13:28 (`work-packages/WP38-decisions.md`); its trace is `work-packages/WP38-I5c-trace.md`. A recommendation for the ACE; nothing here is adopted. Written on Fri 01 Jan 2027 from 13:31 (`TZ=America/New_York date`) |
| **Input** | I5's email test (branch `WP38-I5`, `notes/mission-3/identity/proofs/tests/test_identity_cases.py`): a verified address held as a claim is on the actor of every event, though the subject is opaque. It qualifies the reading of case 4.2 in `cases.md` and T1's Q3 criterion M3 (`t1-authorities.md`): an opaque subject keeps a personal address out of events only if the claims stay out too |
| **Read at** | The branch `WP38-I5c`, cut from `gate-pm15-22` at `d9363b796` with `dev` merged in (`dbe64ab07`); the contracts as merged in `notes/mission-2/architecture/contracts/` |

## Question

What does the record keep of a verified identity's claims once the mapping has turned them into roles?

- **What the contract says.** C-B3's bundle field *actor* is "the verified identity (issuer and subject) and the roles bound for the call"; C-B4.3 makes the actor the issuer and subject together; item (b) of C-B3 covers the actor and the roles bound, and names no claims. The claims are in C-B4's reply ("issuer and subject together, with claims or groups") because the mapping reads them (C-B4.5, C-B4.7; C-P5's mapping); the bundle records the roles they gave. C-B4.4 is not broken by the ledger as such: an entry handed to the pipeline is not kept by the base (C-B3.17).
- **What `spec/` does.** `spec/functional/base.py::Who` holds the subject (`<iss>#<sub>`, PD-7 in `spec/physical/trace.py`) and the claims. Identify's actor is that value, `spec/logical/components.py::raise_events` puts it on every event, and `spec/functional/base.py::entry` writes it as the envelope's actor, which the hash covers (`COVERED`, version 1). Checked for this page, three more places carry it: an admitted decision holds the actor in `Permissible.actor`, and `canonical` serialises every field, so the decision in the payload carries the claims as well; `HeldState.spent` keeps that decision while its identity is held, so the claims sit in working state between calls, where C-B5.36 keeps the actor only as a key, never a credential, a role or a session; and a refusal's event carries every claim, unmapped ones included, though the refusal names none (C-B4.6). The field is `repr=False`, so a check by `repr` does not see it.
- **The reading.** Today's `spec/` departs from C-B3's actor: the contract allows issuer, subject and roles, and `spec/` adds the claims inside the actor field. It departs from C-B5.36 too, whose test allows actors only as keys: the claims are held in `spent` as a value. The fix is a base defect for phase 4, not a contract change. One phrase is open: C-B4 and C-B3 both say *the verified identity*, once with claims and once without; a sentence closing it is proposed under Recommendation with no change of meaning, and a wider one to C-B4.4, a change of meaning, for the payload, line and working state.
- **Elsewhere.** The engine's identification at entry already submits the actor and roles and no claims (`notes/mission-3/research/mitigations/credentials.md`, section 4), and its replay reads the carried roles. H16 asks whether a queued move keeps its actor and roles until its receipt (`notes/mission-3/design/whole-design-review.md`); it is his, and not decided here.

## Sources

- I5's test above; cases S-9 (OIDC Core, section 5.7: an address may change and pass to another person, and is not a unique identifier), cited by its number in `cases.md`, section 3.
- Contracts read, not edited: C-B3's interface, item (b), C-B3.1, C-B3.3, C-B3.16, C-B3.17; C-B4's interface, C-B4.3 to C-B4.8 (`bindings.md`); C-B5.2, C-B5.29, C-B5.36 (`adapter.md`); C-P5's interface, C-P5.2, C-P5.4 (`parts.md`). Mission R-9, R-17. The roles study (`notes/mission-3/design/trade-studies/roles.md`): the roles a call holds are the union of the mapping over the claims, computed per call.
- `spec/` read at the symbols above; the payload finding was confirmed by serialising a decision with a planted address. No new public page, no tool installed, and no sign-in or credential used.

## Alternatives

| Id | Option | Concretely |
|---|---|---|
| A | **Actor and roles** (the ACE's (a)) | The record carries the issuer and subject and the roles bound; the claims are dropped once mapped, at entry, with the credential (C-B5.29) |
| K | **Declared claims kept** (the ACE's (b)) | The rig's authority binding declares the claim names kept in the record, none by default; each kept claim rides in a declared, covered extension of the bundle |
| T | **As today** (the ACE's (c)) | Every verified claim rides inside the actor, in the envelope, the decision's payload and the spent identities |
| D | **A digest of the claims** | The record carries actor, roles and a keyed digest of the claim set, so a claim set shown later can be matched to the entry |
| L | **The authority's log** | The record as A; where audit of the mapping is wanted, the custodian keeps the claims in the authority's own log, in its tooling (R-17), joined to the ledger by issuer, subject and time. The base writes no claim anywhere, its line included (C-B3.16) |

- **A.** Pros: exactly C-B3's actor and C-B4.3; no personal value beyond the subject the binding declares; matches the engine's design; a claim change no longer makes one player two actor values. Cons: whether an identity held the claims behind its roles cannot be shown from the record; a claim a game wants on record (a licence number) must come as a move's value.
- **K.** Pros: the default is A; a game or custodian that needs a claim on record declares it. Cons: a new bundle part and declaration, text for his sight; a declared claim may be personal; the list is in the provider's claim names, so a swap of authority revises it (C-B4.8); H16's option (b) would keep the declared claims across calls.
- **T.** Pros: nothing to build; roles can be recomputed from the claims and the mapping named in the versions in force. Cons: departs from C-B3's actor; an address reaches every entry, and the hash covers it, so it cannot be removed without breaking the chain; a refusal's event carries the unmapped claims; claims stay in working state between calls (C-B4.4); a player whose claims change is a new actor value.
- **D.** Pros: no claim value in the record; binds each entry to the claim set it was decided on. Cons: an unkeyed digest of a guessable set (an address and its domain) is confirmed by guessing, so it needs a key the custodian holds and rotates; a canonical form of claim sets to build; useless without the claims kept somewhere else, as L keeps them; a new bundle field, text for his sight.
- **L.** Pros: the record as A; the personal values stay where the custodian governs their retention and removal; no base code. Cons: only where the authority keeps such a log; the join by issuer, subject and time is the custodian's, and the file authority keeps none.

## Criteria and weights

Weights are points out of 100.

| Id | Criterion | Traces to | Weight |
|---|---|---|---|
| K1 | The bundle's actor is C-B3's, issuer and subject with the roles bound, with no new contract text | C-B3's actor, C-B3.1, C-B4.3; R-15 | 20 |
| K2 | No personal value in the record or the working state beyond the declared subject | C-B4.4, C-B4.6, C-B5.36; cases 4.2; T1's M3 | 20 |
| K3 | By whom, and replay: the role check rebuilt from the record alone | mission R-9; C-P5.4; C-B3.3; `credentials.md` section 4 | 15 |
| K4 | The mapping can be audited: the roles shown to be what the claims gave | C-B4.5, C-B4.7; C-P5's mapping | 15 |
| K5 | Least kept across calls, under either reading of H16 | H16; C-B5.2; C-B5.29 | 10 |
| K6 | Declared by the binding or the custodian; no identity model imposed | WP38 R-3; C-B4.8 | 10 |
| K7 | Adopted and light | `MISSION-3-decisions.md`, 31 Dec 2026, 19:33; R-18 | 10 |

## Scores

Scale 1 (poor) to 5 (good). Totals are weighted means (maximum 5).

| | A | K | T | D | L |
|---|---|---|---|---|---|
| K1 | 5: exactly C-B3's actor | 3: a declared extension, text for his sight | 1: claims inside the actor, covered by the hash | 3: a new field, text for his sight | 5: as A |
| K2 | 5: the subject alone | 4: none by default; a declared claim may be personal | 1: every claim, in every entry and in working state | 4: no value; a keyed digest needs its key kept | 5: none in the base; the authority's log is the custodian's |
| K3 | 5: roles, action and stage suffice (C-P5.4); the engine replays from carried roles | 5: as A | 4: as A, but one player reads as several actor values when claims change | 5: as A | 5: as A |
| K4 | 3: the custodian may keep the authority's log under A as under L | 3: for the declared claims | 5: roles recomputable from the entry | 4: matched against a claim set shown from elsewhere | 3: where the authority logs, by a join |
| K5 | 5: actor and roles, M7c's sentence as proposed | 4: the declared claims also | 2: every claim kept, today in the spent identities | 4: the digest also | 5: as A |
| K6 | 4: nothing to declare; a claim on record only as a move's value | 5: the binding declares | 3: every rig records every claim | 4: the custodian's key | 4: the custodian's choice |
| K7 | 5: the engine's design; a small `spec/` fix | 3: a declaration, an assembly check, a list revised on a swap | 5: nothing to build | 2: a canonical form and a key, own code | 4: adopted where the authority logs |
| **Total** | **4.60** | **3.80** | **2.75** | **3.75** | **4.50** |

### Before the review (at `c998b4b9b`), kept: the rows that differ; every other row is as above

| | A | K | T | D | L |
|---|---|---|---|---|---|
| K4 | 2: roles and the mapping's version only | 3 | 5 | 4 | 3 |
| **Total** | **4.45** | **3.80** | **2.75** | **3.75** | **4.50** |

The review found A's K4 and L's scored unalike: L was credited with a log that A does not preclude. With A's K4 at 3, the lead flips from L (4.50, over A's 4.45) to A.

## Robustness

Method as in T1 (`t1-authorities.md`, Robustness), computed with `tests/scripts/trade_study_checks.py` (`breakpoints`, `draws`) and checked with its `number_problems` and `form_problems`. Seed 4, `random.Random(4)` fresh for each draw set; single-weight sweeps across 0 to 100 with the others scaled in proportion; random weights and cell shifts, 20,000 draws each, a tie sharing the draw.

A leads at 4.60, then L 4.50, K 3.80, D 3.75 and T 2.75.

| Criterion (base) | Flip point of the leader (A) |
|---|---|
| K1 (20) | none |
| K2 (20) | none |
| K3 (15) | none |
| K4 (15) | above 54.05, D leads; above 57.50, T leads |
| K5 (10) | none |
| K6 (10) | above 50.00, K leads |
| K7 (10) | none; at 0, A and L tie |

- **Random weights** (20,000 draws, seed 4): A 94.6%, K 2.5%, T 1.7%, D 1.3%, L 0.0%.
- **Cell shifts** (20,000 draws, seed 4): A 56.1%, K 1.6%, T 0.0%, D 1.5%, L 40.8%.
- **What the lead rests on.** A and L are one design in the base and differ only in K7, where L's log costs the custodian upkeep; A leads L on K7 alone, and no single weight puts L ahead. K, D and T lead only at three to five times their base weights (K4, K6), and together in under 6% of either draw set.

## Recommendation

**A: the record carries the actor (issuer and subject) and the roles bound, and the claims are dropped once mapped, at entry, with the credential.** Nothing of the claims is written, kept or logged by the base. Where the mapping must be audited, the custodian may keep the claims in the authority's own log: a line in the custodian's guide, which S gathers.

- **Declared.** The authority binding declares the subject (T1's Q3); the game declares the mapping (C-P5); the custodian chooses whether the authority logs. No identity model is imposed (WP38 R-3): a game that wants a claim on record takes it as a move's value, and a game of indistinguishable players has nothing to drop.
- **T1 and case 4.2.** With this fix, T1's M3 and case 4.2's reading hold as written: an opaque subject keeps a personal address out of events and blocks. Today's `spec/` does not meet them, and Q3's ranking is unchanged, since every subject carried the same claims.
- **Phase 4 inputs (a `spec/` departure).** `spec/functional/base.py`: `Who` feeds the envelope's actor in `entry`, `Permissible.actor` carries the claims into the decision's payload and into `HeldState.spent`, and `spec/functional/base.py::repeat_events` puts identify's actor on a repeat's decision event; `spec/logical/components.py`: `raise_events` passes identify's actor to every event, the refusal's included. The record's actor becomes the issuer and subject, with PD-7's open item (`d8-issuer-in-who`, `spec/physical/trace.py`: the issuer a field of its own); the claims stay on identify's output to `role_assignment`. A test by serialisation, not `repr`, shows it.
- **Proposed text to C-B3's actor, for his sight (no change of meaning).** The row reads today, less its trailing trace: "The verified identity (issuer and subject) and the roles bound for the call; for the base's own events, the base; where no identity was verified, that it was not. Never the credential." Proposed: add "Never the claims or groups: they are dropped once mapped to roles (C-B4.5, C-B5.29)."
- **Proposed text to C-B4.4, for his sight (a change of meaning).** Add: "The claims or groups are held only while the call's roles are mapped, and appear in no event, payload, line or working state." Test form, added to C-B4.4's: a stub authority returns a verified identity with a planted address among its claims, mapped and unmapped, for an admitted move, a refused one and a repeat of a spent identity; no serialised event or payload, line or held state of the run contains the address, and each event's actor is the issuer and subject, its roles the mapped roles.

## Losing options and what would reopen them

- **L (the authority's log).** The same design in the base; second by 0.10, led before the review. Reopen where a game requires the mapping audited from the record's side, so that the log is part of the design rather than the custodian's choice.
- **K (declared claims kept).** Reopen if a game must show a claim on record that no move can carry, such as a clearance its regulator wants beside each move; then a declared extension (item (b)) would be proposed for his sight. It leads where K6 is weighted above 50.00.
- **D (a digest).** Reopen where the claims are kept elsewhere and an entry must be matched to them without a join by time; it adds a key to hold. It leads where K4 is weighted above 54.05.
- **T (as today).** Reopen only if every claim is to be on record, which C-B3's actor would then need to say; it leads only where K4 is weighted above 57.50.

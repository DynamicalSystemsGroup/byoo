# Interface contracts: conventions

| | |
|---|---|
| **Status** | WP14 unit U1 (deliverable D-1 of `work-packages/WP14-scope-of-work.md`; serves WP14 G3), under mission D-3 (`MISSION-2.md`). The version of each contract is its Version line; a proposal for the chief engineer's architecture review at M5. |
| **Level** | Functional and logical. A contract states what crosses a boundary, what must always hold and what is refused. It chooses no library, format, engine or SDK line and no canonical byte form (WP14 R-3). |
| **Frame** | A minimum viable product that the chief engineer can use to instantiate MCP servers as executable SOPs; a core as small and simple as it can be made (directions 55 to 57). A contract adds no part, coupling, block or term the architecture lacks (direction 57; WP14 R-4). |
| **Written against** | `notes/mission-2/architecture/`: `functional.md` (F-ids), `logical.md` (LB, OB, LR), `coupling-analysis.md` (CA-ids), `terms.md`, the seven trade-study recommendations ("rec 1 to 7") and items (a) to (d) of `work-packages/WP13-decisions.md`, 26 Dec, 04:10. |

**How to read it.** "Mission R-n" and "mission Gn" are `MISSION-2.md`'s; "WP14 R-n", "WP14 D-n" and "WP14 default n" are the scope's. Terms are used in the sense of the approved glossary (`docs/vocabulary/glossary.md`), and `terms.md` is where the older words came from; where a contract needs a word that glossary lacks, the writer reports it and does not coin it. The first mission's surface is named only as that package; nothing Mission 2 delivers takes its name (direction 55).

## 1. The ids

Eighteen contracts: sixteen, one per clause of mission D-3 (WP14 R-1), C-P6, added for the playbook slot (WP29), and C-K7, added for the coupling slot (WP31). The ids are fixed here (WP14 default 2); U2 to U4 cite them and write their own units.

| Id | Contract | File | Unit |
|---|---|---|---|
| C-P1 | The base with the world model | `parts.md` | U1 |
| C-P2 | The base with the rules | `parts.md` | U1 |
| C-P3 | The base with the metric vector | `parts.md` | U1 |
| C-P4 | The base with the ledger slot | `parts.md` | U1 |
| C-P5 | The base with the roles slot | `parts.md` | U1 |
| C-P6 | The base with the playbook slot | `parts.md` | WP29-U1 |
| C-K1 | Role–process coupling | `couplings.md` | U2 |
| C-K2 | Process–domain coupling, with what each stage and step may write | `couplings.md` | U2 |
| C-K3 | Domain–metric coupling | `couplings.md` | U2 |
| C-K4 | Process–metric coupling | `couplings.md` | U2 |
| C-K5 | Process–ledger coupling | `couplings.md` | U2 |
| C-K6 | Domain–ledger coupling | `couplings.md` | U2 |
| C-K7 | The base with the coupling slot | `couplings.md` | WP31-U1 |
| C-B1 | Domain adapter | `bindings.md` | U3 |
| C-B2 | Oracle | `bindings.md` | U3 |
| C-B3 | Ledger, with the event schema | `bindings.md` | U3 |
| C-B4 | Identity and role authority | `bindings.md` | U3 |
| C-B5 | MCP and command-line adapter: the operations interface (LB13) and the action contract it exposes | `adapter.md` | U4 |

The parts run in the mission's order (world model, rules, metric vector, ledger slot, roles slot), then the playbook slot; the couplings in the order of `coupling-analysis.md` 2.1 and `logical.md` 1.3, then the coupling slot. The game-level matrix is U2's, in `couplings.md`. An invariant's id is its contract's id and a number: C-P3.2.

## 2. The contract form

Every contract has a heading `## C-xn Name` and these five labelled fields, each at the start of a line in bold, in this order (WP14 R-2).

| Field | What it holds |
|---|---|
| **Interface.** | What is declared or offered across the boundary, what the base requires and what it offers, at the functional or logical level, and what is left to another contract by id. |
| **Invariants.** | A table: id, the invariant, its trace, its test form. Each invariant is one sentence that is true of every conforming game or rig. |
| **Version.** | `major.minor` (section 3). |
| **Rests on.** | The F-, LB, OB, LR and CA- ids, the recommendations (rec n) and items (a) to (d) the contract depends on, so that a change at M5 finds it (section 4). |
| **Refusals.** | The refusal types (section 5) the contract can produce, each with where it arises: assembly or run time. |

- **Trace.** Each invariant traces to a mission goal or requirement, an F-id, an LB, OB, LR or CA- id, a direction, or a recorded call (a rec or an item). An invariant with no trace is removed.
- **Test form.** Each invariant carries, in the last column, what a later test would do: the fixture, what it varies, and what it asserts, in plain words and with no tool or framework named. The suite itself is phase 4's. An invariant with no test form is a defect.
- **Cite, do not copy.** A contract names another by id (C-K2) and states nothing of what it holds. It names no library, format or engine unless the mission names it (MCP, SysML v2, SQLite, MongoDB, RDF; the MCP SDK, mission R-12) or a WP13 study chose it and says why, and it then says which. Rec 4 lends vocabulary only: `gds-core`'s words enter through `terms.md`'s mapping, never its structure.
- **No physical choice.** Where a contract needs a form that phase 3 chooses, it says that one exists and what it must carry. That a canonical byte form for hashing exists and is versioned with the envelope is item (b); its form is phase 3's.

## 3. The version rule (WP14 default 3)

- A version is `major.minor` and starts at 0.1.
- Before 1.0 every change raises the minor (0.1 to 0.2), whether it alters an invariant or clarifies one; the revision row says which. The major counts from 1.0, which the ACE sets when the review closes (M5); until then no contract is 1.0.
- A contract's version is changed only with its text, in the same commit.

## 4. The change rule (WP14 R-11, G3)

- **Before M5.** A contract changes only through a unit of this package: its own unit, or U5r for the rows of U5's revision table (the fit check's revisions, each with its version raised). No unit writes another's file otherwise.
- **At M5.** A change by the chief engineer to a recommendation re-opens the contracts that name that rec in "Rests on". They are revised by a revision unit, recorded by the ACE as an amendment in `work-packages/WP14-decisions.md`, and re-reviewed fresh before the review closes (WP14 default 7). The table that names the contracts each rec touches is U6's (WP14 D-7); this file states the rule only.
- **After M5.** A change to any contract goes back to the chief engineer (mission R-13).

The recommendations are the ACE's calls, held to M5; a contract that rests on one is provisional exactly as far as that rec is.

## 5. Refusal types

The shared names a contract uses. They are `functional.md` F-B20's closed set, as `logical.md` LB3 holds it, with the role and authority refusals of mission R-16. A contract names a type as written here and invents none.

| Type | What it is | Arises |
|---|---|---|
| Conformance finding | A declaration or state does not meet a rule; never mistaken for a bug (F-B8). It names the check, the kind and the declared names involved, never the offending value (LR-6) | Assembly mostly; also a malformed intake |
| Not admissible | A MUST or MUST NOT broken, including a write beyond the stage and step (F-B17) | Run time, the state check |
| Not afforded | The action's affordance does not hold | Run time, the state check |
| Stale | Not a refusal: a move's final state, reached only from queued, when the state a check read has changed since, at actuation (F-B19), or its write was declined as compensated (C-B5.25) | Run time, actuation |
| Improvement rule broken | The estimate fails one or more of the action's rules, each named (F-B18; C-K4.7) | Run time, the estimate |
| Malformed measure output | Not a finite, non-negative vector of the declared length (F-B29) | Run time |
| Malformed answer | A coupling's answer outside its declared schema: C-B2.5's malformed output for an oracle in a slot, named under the extension rule below for his ruling of 31 Dec 2026, 09:51 (F-B20's malformed oracle output; C-K7.5) | Run time |
| Cannot be determined | An oracle, a system of record or the authority cannot say; apart from a conformance finding and from malformed output (F-B29, F-I7) | Run time |
| Code failure | A fault in code, never a finding (F-B8) | Run time |
| Not permissible to the role | The roles slot does not grant the action to any of the actor's roles, including an identity that maps to no role (item (a)) | Run time, the role check |
| Credential not verified | The authority does not verify the credential | Run time, identification |
| Authority unreachable | The authority cannot be reached: cannot be determined | Run time, identification |
| Warning (not a refusal) | A SHOULD or SHOULD NOT departure; the action is admitted with it (F-B15) | Run time, the state check |

**Extension.** U2 to U4 may extend the list only where a clause traces to an F-id, a mission R-n or a recorded call, and they say so in the contract that needs it. Gap known now, for the unit that meets it: the ledger's pipeline definitively declining or erroring on an append (named for M5 in C-B3). The kind of a malformed intake is settled: a conformance finding (C-B5.6; the table above).

## 6. Holds for every contract

- A part refers to no other part and no coupling; a coupling refers to its two parts and to nothing else (F-B2, mission R-17). A contract that would break this is wrong.
- Each part and game declaration carries a label, a name and a version, read once at assembly (LB1), and the versions in force are recorded with what runs under them (F-B35).
- Nothing in a contract assumes a representation, an MCP or command-line adapter or a local store (F-B4, F-B27, mission G1).

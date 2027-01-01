# WP38-I4: trace

T3, how an agent's principal reaches the role check, and T4, the identity an actuation runs under: two pages of D-2 (`work-packages/WP38-scope-of-work.md`, G2; R-1, R-3, R-4, R-9). The pages are `notes/mission-3/identity/t3-agent-principal.md` and `notes/mission-3/identity/t4-actuation.md`. Worktree `byoo-wt/WP38-I4`, branch `WP38-I4`, cut from WP38-I1 after its review round, at `e6909e1d8`. Times are from `TZ=America/New_York date`.

## What was read

- `AGENTS.md`; the brief, `work-packages/briefs/wp38-i4-brief.txt`; `WP38-scope-of-work.md`, whole; `WP38-decisions.md`; `WP38-I1-trace.md`; `MISSION-3-decisions.md`, the rows of 12:21 and 31 Dec 19:33; `MISSION-3.md`, R-6, R-9, R-10, R-15.
- I1's `cases.md`, whole; WP37's `notes/mission-3/response-paths/synthesis.md`, whole.
- The contracts: C-B1's interface and C-B1.1 to C-B1.16, C-B3's bundle (the actor field), C-B4 whole (`bindings.md`); C-P5.1 to C-P5.6 (`parts.md`); C-B5.2, C-B5.5, C-B5.21, C-B5.26, C-B5.27, C-B5.29, C-B5.34 (`adapter.md`).
- `notes/mission-3/design/trade-studies/roles.md` (the form) and `actuator.md` (its finding 2, now C-B1.15); `notes/mission-3/design/whole-design-review.md`, H16; `notes/mission-3/research/mitigations/credentials.md`, sections 1 to 3; `notes/mission-3/research/hookup-layer/README.md`, criterion 2, and `platforms.md`, S-A2.
- The glossary: *agent*, *principal*, *player*, *assistant*, *identity*, *actuation*, *hookup*, *binding*, *custodian*, and section 8.
- `tests/scripts/trade_study_checks.py` and `test_trade_study_numbers.py`.
- Public documentation, read on Fri 01 Jan 2027 between 12:36 and 12:43: RFC 8693; GitHub's page on authenticating a GitHub App on behalf of a user; Kubernetes' user impersonation page (its audit example read at the page's end); AWS IAM's page on source identity. MCP's authorization page, the VC Data Model 2.0 and RFC 6750 are cited as I1 and WP35 read them, not re-read.

No private source was opened or named, and no command was run inside a reference clone. No sign-in, account or credential was used. The only network use was reading public documentation.

## Calls, with their reasons

| Time | Call | Reason |
|---|---|---|
| 12:43 | T3 splits delegation in two (C, the principal as actor; D, the agent as actor) and adds E, an acting party carried | The brief's third option leaves open which party the binding reports as the subject; E is the only form that puts both in the record, and it is the contract-changing one, scored so its cost shows |
| 12:44 | T3's pick is A and C together, both bindings, no text | A leads by 0.05 and the cell draws favour C; both need no contract change, so what the pick asks of him does not depend on the close call |
| 12:45 | T4's D2 is scored as required of every actuator, and B as D2's mechanism per actuator with a declaration | "Delegated by token exchange" taken as an option for the base would impose it on every hookup; taken per actuator it is the brief's third option, which then needs only a declaration |
| 12:46 | T4's pick B gets proposed text: C-B1's interface and a new C-B1.18 (G5b proposes a C-B1.17), with its test form | The declaration is a new item on C-B1's assembly face, a change of meaning under R-15; the default stays today's |
| 12:47 | Whether the ledger entry names the identity an actuation ran under is left open, not proposed | It would touch C-B3's bundle; the declaration is readable at assembly, which meets the criterion without it |
| 12:48 | Sweeps and draws computed with `breakpoints` and `draws` from `trade_study_checks.py`; both pages run through `number_problems` and `form_problems` | The brief's scoring checks; the repository's tests bind only S1 to S13, so the pages were checked directly (clean), and a planted wrong total, flip and share were each caught |

## Scores

- **T3.** A 4.10, C 4.05, E 3.75, D 3.55, B 3.00. Flips of A: criterion 1 above 31.91 (E); 2 above 23.81 (C); 3 below 6.85 (E); 4 below 10.53, 5 below 5.26, 6 above 14.29, 7 below 5.26 (C). Random weights A 59.3%, C 22.9%, E 17.8%; cell shifts C 45.2%, A 38.5%, E 9.3%, D 7.0%.
- **T4.** B 4.05, P 4.00, D2 3.60, D1 2.85. Flips of B: criterion 1 below 10.53 (P), above 41.38 (D2); 2 below 15.79 (P), above 44.83 (D2), above 54.29 (D1); 4 above 14.29 (P); 5 above 12.20 (P); 6 below 4.23 (D2); 3 and 7 none. Random weights P 62.6%, B 24.9%, D2 10.2%, D1 2.3%; cell shifts B 58.2%, P 34.7%, D2 7.1%.

## Size

`t3-agent-principal.md` 138 lines, `t4-actuation.md` 139, this trace 35: 312 lines, under the brief's 550 and its 600. The pages' lines are long; their text is about the size the brief sized.

## The review's fix round

PM15's fixes after a fresh review that failed T4 alone, at 13:00. F2: RFC 8693's `subject_token` is required and `may_act` is a claim in it, so D2's and B's mechanism is reworded: the actuator presents a subject token naming the player, one it is trusted to mint, or an RFC 7523 JWT grant (U-6, read at 12:58), or impersonates per request, and which actuator may name which player is the custodian's rule. F3: P's gain is on criteria 4 and 5 only, and one fair cell flips the lead. F4 and F5: the proposed text names a token service the system of record trusts, and the test form lists each write's declared identity. F6: the invariant is renumbered C-B1.18, since G5b proposes a C-B1.17. F7: "the 12:21 row". F8: sources cited from I1 and WP35 are marked not re-read. F9 and F10: T3 names C's per-call form (criterion 2 at 5 puts C at 4.25) and the agent holding its principal's token; T3's pick stands. No number in either table moved.

## WP38-I4b: option Q

PM15's unit after the review, from 13:02. T4 gains option Q, provisioned with the player's standing checked: the actuator acts under its own identity and first asks the system of record whether the player may make the write, declining if not, as a stronger rule of the custodian's under C-B1.9. Read at 13:02: Kubernetes' authorization page (SubjectAccessReview, any user), GitHub's repository-permission read for a user, and the impersonation page's constrained impersonation (beta since v1.36). Q is scored against its neighbours, not copied: 3, 3, 5, 4, 5, 5, 4, total 4.10, the same as the reviewer's reading. The first table is kept as the reading before the review, with the flip from B (4.05) to Q (4.10). New numbers: Q 4.10, B 4.05, P 4.00, D2 3.60, D1 2.85. Flips of Q: criterion 1 above 19.05 (B), above 41.38 (D2); 2 below 11.11 (P), above 46.67 (D2), above 54.29 (D1); 4 above 18.18 (P); 5 below 7.69 (B); 6 below 2.86 (D2); 3 and 7 none. Random weights P 41.1%, Q 30.9%, B 16.8%, D2 9.2%, D1 2.1%; cell shifts Q 38.9%, B 37.7%, P 20.3%, D2 3.0%. The pick is Q, with no contract text and no third value for B's declaration, since a declared check would be a label the base cannot verify; B's text is kept, not proposed, for its reopen.

# WP38-I3: trace

Trade T2, evidence, with revocation and expiry mid-case and key rotation: D-2 of WP38 (`work-packages/WP38-scope-of-work.md`, G2; R-1, R-3, R-4, R-9). The page is `notes/mission-3/identity/t2-evidence.md`. Worktree `byoo-wt/WP38-I3`, branch `WP38-I3`, at `578b25ce0` (I1 after its review round, merged with `dev`). Times are from `TZ=America/New_York date`.

## What was read

- `AGENTS.md`; the brief, `work-packages/briefs/wp38-i3-brief.txt`; `WP38-scope-of-work.md`, whole; `WP38-decisions.md`; `WP38-I1-trace.md`.
- The input, `notes/mission-3/identity/cases.md`, whole, and its verdict table.
- The contracts: C-B4, its interface and C-B4.1 to C-B4.8; C-B3's interface (the bundle, item (b), declared extensions), C-B3.1, C-B3.4, C-B3.8, C-B3.13, C-B3.18; C-B1.15 (`bindings.md`); C-B5.2, C-B5.5, C-B5.9, C-B5.16, C-B5.21, C-B5.26, C-B5.28, C-B5.29, C-B5.34 to C-B5.36 (`adapter.md`); C-P2.6, C-P4.10, C-P4.11, C-P5.4 (`parts.md`); C-K1.4, C-K1.5, C-K2.7, C-K4.6 (`couplings.md`).
- `notes/mission-3/design/whole-design-review.md`, H16 and its summary line (read, not decided); `notes/mission-3/research/mitigations/credentials.md` (WP35-M7a), whole; `entries.md`, section 7 (M7c's sentence).
- The design record's form: `notes/mission-3/design/trade-studies/roles.md`, whole, and `metrics.md`, its head; the scoring checks, `tests/scripts/trade_study_checks.py` and `test_trade_study_numbers.py`.
- `MISSION-3.md`, requirements R-1 to R-21.
- Public documentation, read on Fri 01 Jan 2027 between 12:38 and 12:46: RFC 9449 (DPoP), RFC 7662 (introspection), OpenID CAEP 1.0 (Final), W3C Bitstring Status List v1.0, W3C DID Core v1.0 (sections 9.6 to 9.8, 9.16, B.11, B.12), MCP's transports page (revision 2025-06-18), RFC 9421 (re-read). I1's sources S-13, S-14 and S-16 are cited as read there. For the review's fix round, RFC 9701 (JWT Response for OAuth Token Introspection) was read at 12:57. CAEP 1.0's page shows Standards Track status, from the OpenID Shared Signals Workgroup, published 29 Aug 2025; the page cites it as Final, the name in its address.

No private source was opened or named, no confidential specification was opened, and no command was run inside a reference clone. No sign-in, account or credential was used; the only network use was reading public documentation.

## Calls, with their reasons

| Time | Call | Reason |
|---|---|---|
| 12:44 | A fourth option, D (entry's verification record), added to the brief's three | The brief asks for at least the three; a record of what was checked, with no credential, is the adopted gateway pattern M7a cites (its P-4) and is the option between keeping nothing and keeping the credential |
| 12:44 | M7a's (e) and (f) carried, not reopened | Same forms, another purpose (evidence, not transport); their verdicts bear on criteria 1 and 4 |
| 12:45 | The cross-cutting questions traded under the Recommendation, as third-level sections with their own tables | The design record's form allows exactly eight second-level headings; each sub-trade's numbers are checked by the same functions on an extract (below) |
| 12:46 | The signature over the call answered as a placement, unscored, with a reading of C-B5.21 for his sight | The sources (RFC 9421 1.2, RFC 9449 4.3) put the check of the signed parts with whoever holds the request, the adapter, and the signature with the authority; no option changes the evidence scores. Proposed text is given in case he reads C-B5.21 narrowly |
| 12:47 | D's cell on criterion 1 scored 4, not 5 | Under D the event carries binding-supplied content, so a careless binding could leak; under A nothing from the binding enters the event. This moved D from 4.25 to 4.00 and removed two flip points; the page was recomputed |
| 12:47 | Revocation: R1 picked; H16 shown to hold under each of his options | A guard cannot read the actor (C-P2.6), so no game-level refusal of a revoked actor exists; closing the wait needs new machinery (R3), which is his |
| 12:48 | Key rotation: K2 as the binding's default, K3 where players hold DIDs | C-B4.3 already leaves the subject to the binding; the base needs nothing (R-3) |

## The numbers, recomputed

Each table was checked with the repository's functions (`form_problems`, `number_problems` in `tests/scripts/trade_study_checks.py`) by a script kept in scratch, not committed: the whole page (form and the main trade), then each sub-trade's criteria, scores, sweep and share lines extracted under the headings the checks read. All four runs returned no problem. The page lies outside `notes/mission-3/design/`, so `test_trade_studies` and `test_trade_study_numbers` do not read it; they were run to show the record they guard is unchanged.

## Size

`t2-evidence.md` 217 lines (long table rows), this trace under 45: about 260 lines, under the brief's 450 and the 600 stop.

## The review's fix round

PM15's fixes after a fresh review that passed with no pick or total moved, applied as given: D's record holds no value that authorises a call and no digest of the credential (Alternatives and the proposed text); the drop on failure is new under either reading of C-B5.21, and the test form says the authority stub is unchanged; H16's options hold because none asks the authority again at settlement; M7a's choice stands, with its reading of (e) differing from B's literal one; pros and cons for the authority handed the call; source E-10 and the signed-record variant of D; and the evidence weight falling to 0.256 with D's cell on 1 at 5. The numbers were rerun on the page and both extracts.

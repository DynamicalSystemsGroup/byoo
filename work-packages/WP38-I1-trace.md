# WP38-I1: trace

The identity cases, D-1 of WP38 (`work-packages/WP38-scope-of-work.md`, G1; R-2, R-3, R-9). The pages are `notes/mission-3/identity/cases.md` and `notes/mission-3/identity/README.md`. Worktree `byoo-wt/WP38-I1`, branch `WP38-I1`, from `dev` at `02140f787`. Times are from `TZ=America/New_York date`.

## What was read

- `AGENTS.md`; the brief, `work-packages/briefs/wp38-i1-brief.txt`; `WP38-scope-of-work.md`, whole; `WP38-decisions.md`, every row; `MISSION-3-decisions.md`, the rows of 12:13 and 12:21.
- The contracts: C-B4, its interface, C-B4.1 to C-B4.8, refusals and points 2, 13 and 17 (`bindings.md`); C-P5, its interface and C-P5.1 to C-P5.6 (`parts.md`); C-B5's sequencing interface, C-B5.2, C-B5.5, C-B5.10, C-B5.26, C-B5.28, C-B5.29 and C-B5.34 (`adapter.md`).
- `notes/mission-3/research/mitigations/credentials.md`, whole; `notes/mission-3/design/whole-design-review.md`, H16; `notes/mission-3/response-paths/synthesis.md`, the provisioned agent's rows; `notes/mission-3/research/slots.md`, the roles entry; `notes/mission-2/game-variants.md`, the roles row.
- `spec/`: `physical/component_map.py` (`b-identify`, `s-authority-state`), `physical/replaces.yaml` (`s-authority-state`), `physical/trace.py` (PD-7, `d8-issuer-in-who`), `functional/examples/game.py` (`identify`).
- The glossary: *identity*, *player*, *agent*, *principal*, *assistant*, *role*, *permissionless*, *session*, *call*, *query*, and section 8.
- Public documentation, twenty sources, each read on Fri 01 Jan 2027 before 12:30 (the page's section 3, with links): GitHub's REST pages for users, organisation members, teams and rate limits, its username-change page, its OAuth app authorization page and its Actions OIDC page; Dex's GitHub connector; OpenID Connect Core 1.0; the SAML V2.0 Technical Overview; Keycloak's Server Administration Guide (table of contents and concepts only); RFC 9421, RFC 7517, RFC 7638, RFC 8693 and RFC 9576; W3C DID Core 1.0 and VC Data Model 2.0; ToIP's Trust Registry Query Protocol v2.0; MCP's authorization page, revision 2025-06-18.

No private source was opened or named, no confidential specification was opened, and no command was run inside a reference clone. No sign-in, account or credential was used. The only network use was reading public documentation.

## Calls, with their reasons

| Time | Call | Reason |
|---|---|---|
| 12:30 | One common walk (section 2), and per case only what differs | Eight cases through the same steps would repeat six clauses eight times; the brief's clauses are all in the walk, and C-B5.10 and C-B4.8 are named under a case only where it bears on them |
| 12:30 | GitHub read as OAuth 2.0 with REST for a person, OIDC only through a broker (Dex) | S-3 names no ID token for a person's sign-in; S-7's OIDC tokens are issued per workflow job. Default 6 holds in shape (numeric subject, login, organisation and team claims) with this correction, reported as a finding |
| 12:31 | The MCP audience rule (S-19) sent to T1 | A GitHub token is not issued for the game; a broker issuing tokens for the game as audience is T1's first option |
| 12:31 | A signature over the call sent to T2 | C-B4's interface gives the authority the credential alone; keeping the signed request is T2's second option |
| 12:32 | Anonymous play's shared or per-call subject sent to T1's stable subjects, not a new trade | It is a question of what the subject is and how long it lasts; no trade outside T1 to T4 was needed (R-2) |
| 12:32 | The trust registry read as vouching for issuers, never for a game's role | C-B4's interface: the authority names no role of the game |
| 12:33 | Identification with no roles slot (C-B5.2 against R-10) named as a reading for the synthesis | It bears on a contract's meaning (R-15), which is S's to propose, not I1's |

## Size

`cases.md` 199 lines, `README.md` 3, this trace under 40: about 240 lines, under the brief's 500.

## The review's fix round

PM15's fixes after a fresh review that passed: F1, the membership's `billing_manager` role; F2, the actor in events cited as C-B3.1 and C-B1.15; F3, the address in events and blocks sent to T1's stable subjects; F4, the rate limit shared with the person's other use; F5, identification at entry (C-B5.29); F6, a signed access token checked as the ID token is; F7 and F8, C-B4.3's test form and C-P5.5's future scope; and the optional note that nothing records an agent's move made with its principal's credential, for T3. In the email row the trade cell keeps stable subjects with the address, as one T1 entry.

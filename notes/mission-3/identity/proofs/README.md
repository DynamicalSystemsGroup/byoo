# The identity stubs

WP38's deliverable D-3 (`work-packages/WP38-scope-of-work.md`, G3; R-5, R-6, R-8), written by unit I5 under `work-packages/briefs/wp38-i5-brief.txt` and completed by I5b (the GitHub adapter); their traces are `work-packages/WP38-I5-trace.md` and `work-packages/WP38-I5b-trace.md`. Written on Fri 01 Jan 2027 from 13:10 (`TZ=America/New_York date`).

**This is phase 3 proof, not the base** (R-6, R-18). The code imports `spec/` (its functional base, logical components and evaluator) and the emulated world of `tests/support`; it copies and edits neither. The file authority is the one exception to importing: `spec/` describes it (`spec/physical/component_map.py`, `s-authority-state`; PD-7) but builds no code for it, and its unit test, UT-15, is planned. So `file_authority.py` writes it to that description: verified claim sets keyed by the credential's digest, read on every call and never written, an unreadable file being the authority unreachable, and the actor `<iss>#<sub>`. It is an assertion, not an authentication.

- `file_authority.py`: the file authority, and the custodian's identify slot over any authority.
- `github.py`: a GitHub authority adapter over a transport the custodian supplies; the tests bind a stub of GitHub's REST answers.
- `rig.py`: a desk of cases through the base: `take` (worker), `flag` (assistant, the agent's role), `close` (warden).
- `tests/`: the cases, the picks, and R-8's check. The tests live here, not in `tests/` (default 3). `conftest.py` refuses every network connection and name lookup with an audit hook while a test runs (default 4). No package is added.

## The command, and its output

```
uv run --frozen pytest notes/mission-3/identity/proofs/tests -q -rA -p no:cacheprovider
```

```
............x...........                                                 [100%]
==================================== PASSES ====================================
=========================== short test summary info ============================
PASSED notes/mission-3/identity/proofs/tests/test_identity_cases.py::test_oidc_a_mapped_group_grants_its_role_and_only_that_role
PASSED notes/mission-3/identity/proofs/tests/test_identity_cases.py::test_oidc_unknown_and_unreachable_are_refused_with_different_types
PASSED notes/mission-3/identity/proofs/tests/test_identity_cases.py::test_oidc_another_provider_changes_the_mapping_alone
PASSED notes/mission-3/identity/proofs/tests/test_identity_cases.py::test_several_identities_one_subject_two_issuers_are_two_actors
PASSED notes/mission-3/identity/proofs/tests/test_identity_cases.py::test_email_the_verified_address_is_a_claim_never_the_actor
PASSED notes/mission-3/identity/proofs/tests/test_identity_cases.py::test_public_keys_an_account_subject_keeps_the_actor_across_rotation
PASSED notes/mission-3/identity/proofs/tests/test_identity_cases.py::test_public_keys_the_key_as_subject_splits_the_actor
PASSED notes/mission-3/identity/proofs/tests/test_identity_cases.py::test_trust_over_ip_an_unrecognised_issuers_claim_grants_nothing
PASSED notes/mission-3/identity/proofs/tests/test_identity_cases.py::test_agents_the_principals_credential_makes_the_principal_the_actor
PASSED notes/mission-3/identity/proofs/tests/test_identity_cases.py::test_anonymous_a_pseudonym_per_player_keeps_move_identities_apart
PASSED notes/mission-3/identity/proofs/tests/test_identity_cases.py::test_anonymous_one_shared_subject_collides_the_gap_named
PASSED notes/mission-3/identity/proofs/tests/test_identity_cases.py::test_a_claim_set_the_actor_cannot_carry_is_a_code_failure
PASSED notes/mission-3/identity/proofs/tests/test_identity_github.py::test_github_a_verified_caller_numeric_subject_login_org_and_team_claims
PASSED notes/mission-3/identity/proofs/tests/test_identity_github.py::test_github_a_rejected_credential_is_not_verified
PASSED notes/mission-3/identity/proofs/tests/test_identity_github.py::test_github_an_unreachable_authority_cannot_be_determined
PASSED notes/mission-3/identity/proofs/tests/test_identity_github.py::test_github_a_rate_limit_403_is_told_apart_from_a_refusal
PASSED notes/mission-3/identity/proofs/tests/test_identity_github.py::test_github_through_the_base_a_team_claim_maps_and_refusals_keep_their_types
PASSED notes/mission-3/identity/proofs/tests/test_identity_github.py::test_t1_q3_a_handle_given_up_and_taken_again_is_two_subjects
PASSED notes/mission-3/identity/proofs/tests/test_identity_network.py::test_r8_a_network_connection_is_refused
PASSED notes/mission-3/identity/proofs/tests/test_identity_picks.py::test_t2_a_the_credential_is_not_kept_after_entry
PASSED notes/mission-3/identity/proofs/tests/test_identity_picks.py::test_t2_r1_a_queued_move_keeps_the_actor_bound_at_entry
PASSED notes/mission-3/identity/proofs/tests/test_identity_picks.py::test_t3_a_an_agent_plays_as_its_own_player_under_its_own_role
PASSED notes/mission-3/identity/proofs/tests/test_identity_picks.py::test_t3_c_a_delegated_token_names_the_principal_and_its_act_claim_is_mapped_or_ignored
XFAIL notes/mission-3/identity/proofs/tests/test_identity_cases.py::test_another_actors_move_naming_a_spent_identity_is_decided_on_its_merits - spec/ refuses another actor's move naming a spent identity; C-B5.26 decides it on its merits: phase 4 base defect
23 passed, 1 xfailed in 0.21s
```

## Case or pick, test and clauses

| Case or pick | Test | Clauses | Result |
|---|---|---|---|
| 4.1 GitHub | `test_github_a_verified_caller_numeric_subject_login_org_and_team_claims` | C-B4.1, C-B4.3, C-B4.7 | passed |
| 4.1 GitHub | `test_github_a_rejected_credential_is_not_verified` | C-B4.1, C-B4.2 | passed |
| 4.1 GitHub | `test_github_an_unreachable_authority_cannot_be_determined` | C-B4.1, C-B4.2 | passed |
| 4.1 GitHub | `test_github_a_rate_limit_403_is_told_apart_from_a_refusal` | C-B4.2 | passed |
| 4.1 GitHub | `test_github_through_the_base_a_team_claim_maps_and_refusals_keep_their_types` | C-B4.2, C-B4.5, C-B4.8, C-B5.2 | passed |
| T1's Q3 | `test_t1_q3_a_handle_given_up_and_taken_again_is_two_subjects` | C-B4.3 (T1's proposed test form), C-B5.26 | passed |
| 4.3 OIDC | `test_oidc_a_mapped_group_grants_its_role_and_only_that_role` | C-B4.1, C-B4.5, C-B4.7, C-P5 | passed |
| 4.3 OIDC | `test_oidc_unknown_and_unreachable_are_refused_with_different_types` | C-B4.1, C-B4.2, C-B5.2 | passed |
| 4.3 OIDC | `test_oidc_another_provider_changes_the_mapping_alone` | C-B4.8 | passed |
| 4.8 Several identities | `test_several_identities_one_subject_two_issuers_are_two_actors` | C-B4.3, C-B5.26 | passed |
| 4.2 Email | `test_email_the_verified_address_is_a_claim_never_the_actor` | C-B4.3, C-B4.7 | passed |
| 4.4 Public keys; T2's K2 | `test_public_keys_an_account_subject_keeps_the_actor_across_rotation` | C-B4.3, C-B5.26 | passed |
| 4.4 Public keys; T2's K1 (losing) | `test_public_keys_the_key_as_subject_splits_the_actor` | C-B4.3, C-B5.26 | passed |
| 4.5 Trust over IP | `test_trust_over_ip_an_unrecognised_issuers_claim_grants_nothing` | C-B4.6, C-B4.7 | passed |
| 4.6 Agents, the principal's credential | `test_agents_the_principals_credential_makes_the_principal_the_actor` | C-B4.3, C-B4.5 | passed |
| 4.7 Anonymous, a pseudonym each | `test_anonymous_a_pseudonym_per_player_keeps_move_identities_apart` | C-P5, C-B4.3, C-B5.26 | passed |
| 4.7 Anonymous, the gap | `test_anonymous_one_shared_subject_collides_the_gap_named` | C-B5.26 | passed |
| The actor's form (PD-7) | `test_a_claim_set_the_actor_cannot_carry_is_a_code_failure` | C-B4.1, C-B4.3 | passed |
| C-B5.26, another actor's move | `test_another_actors_move_naming_a_spent_identity_is_decided_on_its_merits` | C-B5.26 | xfailed (strict) |
| R-8 | `test_r8_a_network_connection_is_refused` | R-8 | passed |
| T2's A | `test_t2_a_the_credential_is_not_kept_after_entry` | C-B4.4, C-B5.29 | passed |
| T2's R1 | `test_t2_r1_a_queued_move_keeps_the_actor_bound_at_entry` | C-B5.29, C-B5.16 | passed |
| T3's A | `test_t3_a_an_agent_plays_as_its_own_player_under_its_own_role` | C-B4.3, C-B4.4, C-B4.5 | passed |
| T3's C | `test_t3_c_a_delegated_token_names_the_principal_and_its_act_claim_is_mapped_or_ignored` | C-B4.3, C-B4.7, C-P5 | passed |

## The GitHub adapter

The subject is the numeric `id` of `GET /user`, the login a claim (`login:<login>`), each active organisation membership a claim (`org:<org>`, and `org:<org>:admin` for its admins; a pending one is not membership), and each team a claim (`team:<org>/<slug>`), from GitHub's REST pages for users, organisation members and teams (`cases.md`, S-1, S-4, S-5). A 401 is not verified. A dropped connection, a server error, and a rate limit cannot be determined (C-B4.2). GitHub's page [Rate limits for the REST API](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api) (`cases.md`, S-6) documents what tells a rate limit apart from a refusal. A primary limit is a 403 or 429 whose `x-ratelimit-remaining` header is `0`, with `x-ratelimit-reset` giving when the window resets. A secondary limit is a 403 or 429 whose error message says a secondary rate limit was exceeded, with a `retry-after` header only where GitHub gives one. So the adapter reads a 429, or a 403 with either header or a message naming a rate limit, as a busy authority, and any other 403 as a refusal. List answers are read as one page; a real adapter follows the `link` header.

## Not shown here, and why

- **4.3 SAML, T1's Q1 (a broker) and Q2 (linking in the authority), T1b's M (the old actors kept by mapping or federation).** Each needs a broker, or a binding holding several verifiers and their links, which the stubs lack. The file authority can only show the result (two credentials, one claim set), as the K2 test does, not the making of the link.
- **T4's Q** (the actuator checks the player's standing, then acts as itself). It needs a system of record that answers whether the player may write. The emulated world's actuator answers nothing of the kind, and the test kit binds no other actuator.
- **C-B5.28** (arrival and source instant). The draft carries no source instant, and the stub has no clock, so expiry judged at arrival is not shown.
- **C-B5.26, another actor's move naming a spent identity, decided on its merits** (the ACE's revised reading, `work-packages/WP38-decisions.md`, Fri 01 Jan 2027, 13:38). `spec/`'s `decide` refuses it outright as not permissible to the role, a phase 4 base defect, so the tests assert only that the other actor never gets the first actor's held decision, and `test_another_actors_move_naming_a_spent_identity_is_decided_on_its_merits` expects the decision on the merits as a strict xfail, which flips when the base is fixed.
- **C-B5.5** (an execute's held answer). The desk declares no execute and binds no oracle; the actor-scoped refusal is shown through C-B5.26 alone.
- **What a verifier checks** (4.4's signature over the call, 4.5's DID resolution, status and trust registry). The file authority stands in for a verifier's result only.

## Findings

The verified claims ride with the actor: in `spec/` as built, an event carries the actor with every claim, so a verified address held as a claim reaches every event and entry of the player's moves, though the subject is opaque. I5c trades it as a phase 4 base defect.

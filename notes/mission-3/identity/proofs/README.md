# The identity stubs

WP38's deliverable D-3 (`work-packages/WP38-scope-of-work.md`, G3; R-5, R-6, R-8), written by unit I5 under `work-packages/briefs/wp38-i5-brief.txt`; its trace is `work-packages/WP38-I5-trace.md`. Written on Fri 01 Jan 2027 from 13:10 (`TZ=America/New_York date`).

**This is phase 3 proof, not the base** (R-6, R-18). The code imports `spec/` (its functional base, logical components and evaluator) and the emulated world of `tests/support`; it copies and edits neither. The file authority is the one exception to importing: `spec/` describes it (`spec/physical/component_map.py`, `s-authority-state`; PD-7) but builds no code for it, and its unit test, UT-15, is planned. So `file_authority.py` writes it to that description: verified claim sets keyed by the credential's digest, read on every call and never written, an unreadable file being the authority unreachable, and the actor `<iss>#<sub>`. It is an assertion, not an authentication.

- `file_authority.py`: the file authority, and the custodian's identify slot over any authority.
- `rig.py`: a desk of cases through the base: `take` (worker), `flag` (assistant, the agent's role), `close` (warden).
- `tests/`: the cases, the picks, and R-8's check. The tests live here, not in `tests/` (default 3). `conftest.py` refuses every network connection and name lookup with an audit hook while a test runs (default 4). No package is added.

## The command, and its output

```
uv run --frozen pytest notes/mission-3/identity/proofs/tests -q -rA -p no:cacheprovider
```

```
................                                                         [100%]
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
PASSED notes/mission-3/identity/proofs/tests/test_identity_network.py::test_r8_a_network_connection_is_refused
PASSED notes/mission-3/identity/proofs/tests/test_identity_picks.py::test_t2_a_the_credential_is_not_kept_after_entry
PASSED notes/mission-3/identity/proofs/tests/test_identity_picks.py::test_t2_r1_a_queued_move_keeps_the_actor_bound_at_entry
PASSED notes/mission-3/identity/proofs/tests/test_identity_picks.py::test_t3_a_an_agent_plays_as_its_own_player_under_its_own_role
PASSED notes/mission-3/identity/proofs/tests/test_identity_picks.py::test_t3_c_a_delegated_token_names_the_principal_and_its_act_claim_is_mapped_or_ignored
16 passed in 0.22s
```

## Case or pick, test and clauses

| Case or pick | Test | Clauses | Result |
|---|---|---|---|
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
| R-8 | `test_r8_a_network_connection_is_refused` | R-8 | passed |
| T2's A | `test_t2_a_the_credential_is_not_kept_after_entry` | C-B4.4, C-B5.29 | passed |
| T2's R1 | `test_t2_r1_a_queued_move_keeps_the_actor_bound_at_entry` | C-B5.29, C-B5.16 | passed |
| T3's A | `test_t3_a_an_agent_plays_as_its_own_player_under_its_own_role` | C-B4.3, C-B4.4, C-B4.5 | passed |
| T3's C | `test_t3_c_a_delegated_token_names_the_principal_and_its_act_claim_is_mapped_or_ignored` | C-B4.3, C-B4.7, C-P5 | passed |

## Not shown here, and why

- **4.1 GitHub, and T1's Q3 test form** (a handle given up and taken again: two subjects). The GitHub adapter on a stub of its REST answers is drafted, and this unit split at it to stay within its size; it follows in I5b.
- **4.3 SAML, T1's Q1 (a broker) and Q2 (linking in the authority), T1b's M (the old actors kept by mapping or federation).** Each needs a broker, or a binding holding several verifiers and their links, which the stubs lack. The file authority can only show the result (two credentials, one claim set), as the K2 test does, not the making of the link.
- **T4's Q** (the actuator checks the player's standing, then acts as itself). It needs a system of record that answers whether the player may write. The emulated world's actuator answers nothing of the kind, and the test kit binds no other actuator.
- **C-B5.28** (arrival and source instant). The draft carries no source instant, and the stub has no clock, so expiry judged at arrival is not shown.
- **C-B5.5** (an execute's held answer). The desk declares no execute and binds no oracle; the actor-scoped refusal is shown through C-B5.26 alone.
- **What a verifier checks** (4.4's signature over the call, 4.5's DID resolution, status and trust registry). The file authority stands in for a verifier's result only.

# Run record: SC-F.1/light, pass 1

Bound before the run (protocol 5.1, steps 1 to 3): E-1, E-2, E-4 and the start check of E-9. Every other field
is the run's. The user's brief is `briefs/SC-F.1-light-U.txt` beside this record.

## E-1 Identity of the run (filled before the run)

- Run: persona P2 (first user, "has not used byoo before"), scenario SC-F.1/light (versions personas.md cd8d32d2, scenarios.md 0ad1ccdf), pass 1, date bound Fri 25 Dec 2026, 04:06 New York; run date <date>
- Pairing: process light (0.1.0+d71b34e at start / <at end>; the instance reports the name only, ant light process); domain ant (0.1.0-draft+d71b34e.1 at start / <at end>; the instance reports ANT domain entry (ant-rdf core vocabulary, conformed) 0.1.0-draft+d71b34e.1); the registry entry `ant`, the pairing the onboarding's path uses and the matrix assembles (docs/registry/matrix.md); no fallback needed
- Surface: operating surface
- Form: hosted (the disposable environment, `deploy/disposable/up.sh --entries ant`: instance `ant-1`, served over HTTP to a client in another process that shares no store with it); as recorded by the instance <at the run>
- Real or synthetic run: synthetic
- Start state: the user holds a client, an identity and the onboarding as a document; no instance exists (instance `ant-1` was never started)
- Start check (protocol 5.1, step 2): no "tests only if" condition of scenarios.md section 8.5 concerns a criterion SC-F.1 carries (UC-5, UC-1a, UC-24, UC-25, UC-26, UC-27); none to check. The onboarding exists (docs/guide/light.md, commit 0cdb44ea); this pass is diagnostic for UC-5 unless it is the last (criteria V-3)

| id | kind | role | class | client |
|---|---|---|---|---|
| ana | person | ethnographer | synthetic person | U's own client in the sandbox: the operating surface's tools over MCP, at the service's address with ana's bearer value (test identity `synthetic:Ana`, bound with test: true in deploy/disposable/operator/bindings-entries.json) |

## E-2 What the user read (filled before the run)

Documents given (with versions), nothing else: the onboarding and the documents it points to.

- docs/guide/light.md (commit 0cdb44ea, blob fea181f40a1af6e95ac7611cbc5c157237ba9d30), given as `documents/guide/light.md`: the onboarding, light-process path
- docs/guide/heavy.md (commit 0cdb44ea, blob 9c92b45dc6bf4ec74879756755cfeee34ffda863), given as `documents/guide/heavy.md`: the onboarding, heavy-process path (its part on who may do what)
- docs/guide/user.md (commit ca755a2f, blob a9ae08648e85613a504fb9179e9026d4969bbdea), given as `documents/guide/user.md`: the user guide
- docs/reference/ant.md (commit b6423a94, blob 4489361a6990a73e27cbc81c03f970e10ba9e190), given as `documents/reference/ant.md`: the reference, ANT

Documents opened (the user's list, after the run): <list>

## E-3 The operation log

Not recorded yet: the run fills it (protocol 6.1), in the table below.

Per actor, in the order the instance accepted the calls. The class is the identity's class from E-1.

| actor | n | time | identity | role | class | path | request | result or refusal | records touched | state version produced |
|---|---|---|---|---|---|---|---|---|---|---|
| <actor> | <n> | <time> | <identity> | <role> | <class> | <path> | <request> | <result, or refusal: kind, found, where, required> | <status, stage> | <state version> |

Evaluator's coordination and probes (marked as such): <...>

## E-4 Hashes (filled before the run)

State none <end>; trajectory none <end> (start: no instance exists, instance `ant-1` never started); snapshots <hash, state version>; base code not recorded (no maker writes ontologies in this run)

## E-5 The exported product

<reference>, states state version <v>

## E-6 Findings

| id | criterion | E-3 entries | user's words | class and rule (triager) | disposition (triager, later) |
|---|---|---|---|---|---|
| <id> | <UC-n> | <entries> | <words> | <class, rule> | <disposition> |

## E-7 Verdict per success test

| criterion | verdict | evidence entries | note |
|---|---|---|---|
| UC-<n> (<part>) | <pass / fail / not tested> | <entries> | <note> |

## E-8 The measures

M-1 <...>; M-2 <...>; M-3 <...>; M-4 <...>; M-5 <...>; M-6 <...>

## E-9 No private content

No private content used: the data are public. Data source: the example data the onboarding supplies: the `ant` entry's seed `hotel-keys`, the public actor-network case of ant-rdf at d71b34e (CC-BY-4.0, credited to its authors) (start check, protocol 5.1 step 3).

## E-10 Recorded statements

| id | time | by | kind | text |
|---|---|---|---|---|
| <id> | <time> | <identity or role> | <kind> | <text> |

Entries chosen by the evaluator after the run: <entries, time chosen>

Fresh session start: <time; what the fresh user was given; nothing carried over>

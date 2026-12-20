# The assembly checks (fixture)

Reference counts: 3 requirements, 3 reasons, 3 instances and 1 advisory observations.

## The requirements

| ID | Check | Tests | Elements | Reasons | Needed by | D-1 seams |
|---|---|---|---|---|---|---|
| AX-1 | 1, process ontology | The status set is well formed | PC-1, PC-2 | RR-1 | both | X-1 |
| AX-2 | 2, domain ontology | Types are well formed | DC-1 | RR-2 | both | C-022 |
| AX-3 | 3, pair | The default holds | CC-1 | RR-3 | both | X-1 |

## The rejection reasons

| ID | Check | Requirement | Elements | Found | Where | Required |
|---|---|---|---|---|---|---|
| RR-1 | 1 | AX-1 | PC-2 | a status set with no order | the set | a total order |
| RR-2 | 2 | AX-2 | DC-1 | two types with one key | the second type | unique keys |
| RR-3 | 3 | AX-3 | CC-1 | a coupling with no reason | the coupling | a reason |

## The broken instances

| ID | Triggers | Check | Name | Description |
|---|---|---|---|---|
| BI-1 | RR-1 | 1 | status set with no order | A status type with values s0, s1, s2 given as a bare list and no order among them. |
| BI-2 | RR-2 | 2 | repeated type key | A domain ontology that declares two record types with the key T1 and nothing else wrong. |
| BI-3 | RR-2 | 2 | coupling with no reason | A threshold coupling with all its parts and no stated reason, in a pair that is otherwise fine. |

## Advisory observations (not rejections)

| ID | Observation | Where | Why advisory | Instance |
|---|---|---|---|---|
| AN-1 | a declared role that nothing uses | the role | harmless | a role R4 used nowhere |

## Coverage: every element of the three contracts

| Element | Contract | Covered by | Deferral reason | Owner |
|---|---|---|---|---|
| CC-1 | coupling | AX-3 | | |
| DC-1 | domain | AX-2 | | |
| PC-1 | process | AX-1 | | |
| PC-2 | process | AX-1 | | |

## Worked example

A tiered finding with a waiver.

# Interface contracts: the four outside bindings

| | |
|---|---|
| **Status** | WP14 unit U3 (deliverable D-4 of `work-packages/WP14-scope-of-work.md`; serves WP14 G2 and G6), under mission D-3. The version of each contract is its Version line; a proposal for the chief engineer's architecture review at M5. |
| **Contracts** | C-B1 domain adapter, C-B2 oracle, C-B3 log store with the event schema, C-B4 identity and role authority. The form, the version rule, the change rule and the refusal types are in `README.md` of this folder; the parts these bindings serve are C-P1, C-P3, C-P4 and C-P5 in `parts.md`, cited by id. |
| **Not here** | C-B5, the MCP and command-line adapter with the operations interface and the action contract (`adapter.md`): the order of the checks, what an action does when a binding refuses, and the form of "stale" at actuation are cited there by id. The couplings (`couplings.md`). |

**How to read it.** Each contract has the five fields of `README.md` section 2; the last column of an invariant table is its test form. A binding is a part's drop-in interface to one kind of outside system of record (`coupling-analysis.md` section 3; F-I2): it swaps on its own, and the core needs no library of any representation, provider or store (F-B3, F-B4). Declarations are read once at assembly (LB1); an outside system of record is called only at run time, except one probe call to an oracle (C-B2). Refusals name the check, the kind and the declared names and never copy a value (LR-6). Where a word is not in the approved glossary (`docs/vocabulary/glossary.md`; `terms.md` is where the older words came from), the section "Gaps and terms" says so; none is coined.

## C-B1 Domain adapter

**Interface.**

- The adapter binds the world model to one system of record (LR-1); a game may hold any number of adapters and one world model. At assembly it declares, for each kind it serves, what the system of record affords (read, write, observation; F-I3), each write's consistency scope and whether it can resume observation.
- It offers the base four calls (rec 2, `domain-interface.md` D1):
  - **read**: a record's value with its version token, its source (a label), the sensor's declared procedure and the time the sensor took it (F-B22; C-B1.5);
  - **resumable observation**: given a cursor, the records changed since it, each with its new token, and a new cursor; or "cannot say, re-read", on which the base re-reads the records it holds a token for;
  - **conditional write**: a value, the token the check read for every record in the write's scope, the write's declared refused-confirm outcome (C-P1.3), and the move's identity where it has one, passed on unchanged (C-B5.26); the receipt is done (with the new token), mismatch (with the current token) or declined (with the outcome left); a write may end with no receipt, or with one that arrives later (C-B1.14);
  - any call may answer unreachable (cannot be determined).
- **Version token.** Opaque, per record (grain of notice G-key), compared for equality only. Where a system of record offers none, the adapter may compute one from a content digest of the read value. byoo adds nothing to a system of record it does not own (F-I3): a version column or trigger is its owner's choice.
- **Consistency scope.** The set of kinds of record one write checks and changes as one. The adapter declares it per declared write; the write is actuated whole or leaves its declared outcome.
- **The custodian's.** The custodian owns the hookups and secures them; it may enforce stronger rules than these clauses, and the base requires none (C-B1.9).
- **Left out.** LB12 also lists "conform" and "read as if an action had landed"; rec 2 gives neither an adapter side, a gap (section "Gaps and terms"). Per-field notice is not offered: a kind needing it compares two reads in its own terms (rec 2; point 12 is U5's).

**Invariants.**

| Id | Invariant | Trace | Test form |
|---|---|---|---|
| C-B1.1 | A read returns an opaque token per record; the token differs after any change to that record, by anyone, and is the same while it is unchanged. | rec 2; F-B19, F-B23; LR-4; mission R-6 | Read a record twice: equal tokens. Change it from outside, then by byoo's own write: each time a read gives a different token. A token that does not change after a change is a failure. |
| C-B1.2 | No write is unconditional: every write carries the tokens its check read, and a mismatch on any refuses the write, writes nothing and returns the current token; the base then finds the move stale (C-B5.14). An identity passed with a write adds no way round a token. | rec 2; F-B19, F-B23; mission R-5, R-6, G3; his rulings, 30 Dec 2026, 14:30 (4.3, 4.4) | Read, change the record outside, write with the old token: a mismatch receipt, the outside value remains. Write with the current token: done. Write with an identity and an old token: a mismatch all the same. The interface has no call without a token. |
| C-B1.3 | Outside change is noticed per record and never overwritten: observation after it returns the changed record and its new token, and no other record. | F-B23; mission G3, R-6; rec 2 | Change one of three records outside, then call the observation: that record alone is returned. A later write holding the old token is refused (C-B1.2). |
| C-B1.4 | Observation resumes from a cursor and returns every record changed since, or says "cannot say, re-read"; it never returns a partial list as complete. | rec 2; F-B23, F-I7 | A fixture that keeps no change history: the reply is "cannot say"; the base re-reads and finds the change. A fixture that keeps one: the list is complete, tested with an outside change in the gap. |
| C-B1.5 | Every observation carries the system of record's declared name as its source, a label the base takes as given and checks no proof of; the sensor's declared procedure (C-B1.13); and the time the sensor took it. It enters the state of play beside the index of the resolution that read it, which is a different time. The interface needs no path or handle from the system of record. | F-B22; LR-4; rec 2; his rulings, 30 Dec 2026, 14:17 (4.1), 14:30 (4.2) | Every read and observed record has its source, its procedure and its time. Two sensors reading one record under different procedures give readings that differ in procedure and in time. A stub that omits one is a code failure of the adapter. A false reading under the records' name is taken for the records. |
| C-B1.6 | Each declared write names a consistency scope, and a write touching a kind outside its scope is refused at assembly; a scope's tokens are all checked together, and a mismatch on one refuses the whole write. | rec 2; F-B25; L4 | A write over two kinds with one outside its scope: refused naming the kind. A two-record write with the second record changed outside: a mismatch receipt and the move found stale, and the system of record is as the write's declared outcome says. |
| C-B1.7 | When the system of record declines a write, the adapter leaves exactly the outcome the write declared (deferred, staged or compensated), and says which; no other outcome exists. The base reads deferred and staged as the move still queued and compensated as the move found stale (C-B5.15). | F-B25; mission R-6; C-P1.3; L4; his ruling, 30 Dec 2026, 14:30 (4.4) | A stub that declines, under each declared value: the adapter reports that value and the system of record is unchanged, held or restored as it says. A receipt with another value is a code failure. The move's state follows the outcome as C-B5.15 says. |
| C-B1.8 | An adapter serves one system of record and writes a kind only where the world model names it that kind's one authority; a copy changes only by a declared write. | F-B5, F-B24; LR-1 to LR-3; L2 | Two adapters named for one kind: refused at assembly (C-P1.2). A write for a kind the other adapter is authority for: refused not afforded. |
| C-B1.9 | The adapter acts only through its declared affordances; a read, write or call not declared is refused as not afforded, and byoo administers no system of record. The custodian owns the hookups and secures them: it may enforce stronger rules than the base's, such as a proof of a source, and the base neither requires nor checks one. | F-I3, F-B24; mission G3; his ruling, 30 Dec 2026, 14:30 (4.2) | Ask an adapter to write a kind declared read-only: refused not afforded; the system of record is untouched. Bind a sensor whose readings carry no proof: it assembles and reads. A stronger rule of the custodian's, in a stub outside the base, refuses a reading and changes no result of the base. |
| C-B1.10 | The interface assumes no local store: a remote adapter passes the same tests as a local one, and an unreachable system of record answers cannot be determined, never stale and never a guess. | F-B27, F-I7; mission R-6 | Run one suite on a local and a remote stub: same results. Take the stub down: read, observation and write each answer cannot be determined. |
| C-B1.11 | The interface adds nothing to the core: no representation's library is needed to assemble or run a game on a stub adapter. | F-B4, F-B40; OB1; mission R-2, direction 57 | Assemble and run a fixture game on a stub adapter with every representation package absent: passes. |
| C-B1.12 | An observation the adapter returns (C-B1.3, C-B1.5) enters the state of play only through the world model's observation update (C-P1.9): it overwrites the facts that update touches and no other, carries its source and time, and is recorded with the kind observation (C-P1.10). A record the update does not name changes no fact. | F-B22, F-B23; C-P1.9, C-P1.11; his ruling, 30 Dec 2026, 13:33 (1.1) | Return one changed record: the facts its update names take its value, the others are unchanged, and the record carries the adapter's source and time and the kind observation. Return a record no update names: no fact changes. |
| C-B1.13 | Each sensor declares its procedure, a name; a sensor with none is refused at assembly as a conformance finding naming the sensor. | his ruling, 30 Dec 2026, 14:17 (4.1); the ACE's reading (default 8); C-P3.3 (the same form of refusal) | A sensor declaring no procedure: refused naming the sensor, never a value. A sensor declaring one assembles. |
| C-B1.14 | A write may end with no receipt, or with one that arrives after the resolution that sent it. The adapter answers cannot be determined where it cannot say, and invents no receipt; a late receipt is given to the base as an input of a later resolution (C-B5.27). | his ruling, 30 Dec 2026, 14:30 (4.5); C-B1.10 | A stub that drops a receipt: cannot be determined, no receipt made up. The same stub delivers it at a later resolution: the base receives it as that resolution's input. |

**Version.** 0.4.

**Revision 0.3 to 0.4 (30 Dec 2026, his rulings 14:17 and 14:30, 4.1 to 4.5).** C-B1.5 (4.1, 4.2); C-B1.9 (4.2); C-B1.2 (4.3, 4.4); C-B1.7 (4.4); C-B1.13 and C-B1.14 added (4.1; 4.5); Interface (the read, the conditional write and its receipt, the custodian's).

**Rests on.** F-B3, F-B4, F-B5, F-B19, F-B22 to F-B25, F-B27, F-B40, F-I3, F-I7; LB12, OB1; LR-1 to LR-4; `coupling-analysis.md` section 3; rec 2 (every invariant; the grain G-key); the catalogue Lessons L2 to L4 as `domain-interface.md` cites them. Points 12 and 18 are named below.

**Refusals.** At assembly, conformance findings: a write whose kind is outside a declared scope; a write with no scope; a kind with no adapter that affords it; a sensor with no declared procedure (C-B1.13). At run time: not afforded; cannot be determined (unreachable). A token mismatch is a receipt, not a refusal: the base finds the move stale (C-B1.2; the contract form is C-B5's, point 1). A fault in the adapter, such as a reply outside the interface or a refused-confirm outcome other than the declared, is a code failure. A write the system of record declines for another reason is not a refusal: it leaves the outcome the write declared (deferred, staged or compensated), named on the result (C-B1.7, C-B5.15).

## C-B2 Oracle

**Interface.**

- An oracle is a callable taking a batch of states and returning an array of shape `(n_states, k)`: row i is the measures for state i; k is the number of metrics the vector's declaration gives that oracle; each measure is finite and non-negative, smaller being better (rec 3, `oracles.md` O1).
- **Declaration side.** Names, version and acceptable range belong to the metric vector's declaration (C-P3.4), with the measure input names; the domain–metric coupling says which state feeds each input (C-K3). The oracle needs no byoo metadata and MAY report names or a version, which must then match the declaration.
- **Assembly.** The base inspects that a call exists and takes a batch, compares any reported names and version with the declaration, and calls the oracle once on a probe batch of states, checking its shape. The source of the probe batch is a gap.
- **Run time.** Each call's output is checked for shape, finiteness and sign. An oracle has three kinds of answer, typed apart: a value; "cannot be determined", a result that is neither a value nor a fault (the oracle, its engine or its network cannot say); a fault.
- **Not here.** Which actions need an estimate and under which rule is C-K4's; the improvement rules and the estimate are LB9's (C-P3.5); when the oracle is called is the process's (C-P3.6).

**Invariants.**

| Id | Invariant | Trace | Test form |
|---|---|---|---|
| C-B2.1 | An oracle takes a batch of states and returns one row per state in the batch's order, with k finite, non-negative measures per row, smaller being better. | rec 3; F-B29; mission R-7 | Call a conforming stub on batches of one, two and three states: n rows of k, each row answering its own state (state-dependent stub values). |
| C-B2.2 | An oracle written outside byoo drops in unchanged: it carries no byoo metadata, and the declaration supplies names, version and acceptable range. | rec 3; F-B29; mission R-7, G1 | Bind a plain callable with no attribute of byoo's: assembles and runs. |
| C-B2.3 | Assembly refuses a missing call, a signature that does not take a batch, a probe output of the wrong shape and reported names or version that differ from the declaration, each as a conformance finding naming the oracle and the metric. | rec 3; F-B6, F-B29; C-P3.4; mission R-7, R-5 | One stub per fault: each refused with its kind, naming the oracle and never an output value. A conforming stub reporting nothing assembles. |
| C-B2.4 | At run time the base refuses output that is not finite, not non-negative or not of the declared length as malformed measure output, on every call. | F-B29; mission R-7 | Stubs returning a not-a-number, a negative value, one column too many and one too few: each refused with that type; a conforming call passes. |
| C-B2.5 | "Cannot be determined", malformed output and a code failure are three types, and each is told apart on the same oracle: a typed result, an output that fails the checks, and a raised fault. | F-B8, F-B20, F-I7; mission R-5 | One stub with three modes: each mode gives its own type. A stub that times out or is unreachable gives cannot be determined, never a fault. Each of the three is an answer and none is a reading (C-B2.8). |
| C-B2.6 | A heavy, slow or remote engine binds as an oracle through this interface alone; its latency is physical and its failures are typed as in C-B2.5. | F-I2; mission G1; `oracles.md` criterion 6 | Bind a stub that answers late and one that never answers: the first passes unchanged, the second gives cannot be determined. |
| C-B2.7 | The oracle sees only the batch it is given: no part, coupling, actor or role reaches it, and nothing it is given is a means to act on the world (C-B2.8). | F-B2; CA-9; mission R-17; his ruling, 30 Dec 2026, 14:35 (4.6) | Run the oracle stub with the actor, the role and the case varied and the batch fixed: output unchanged; the call has no argument for them, and none that names an actuator or a system of record. |
| C-B2.8 | **An oracle in the glossary's sense** (a machine outside the game that answers a question the game cannot answer by querying itself; not the older sense of this contract's title): the base holds that it never acts on the world by routing alone. An answer is never written as a reading or an observation and is wired to no actuator. That is the whole of the base's hold: what the machine behind an oracle does is the custodian's provisioning, and the base watches none of it. | his ruling, 30 Dec 2026, 14:35 (4.6); glossary *oracle*; C-B2.5, C-B2.7 | Over the wiring: no path leads from an oracle's answer to an observation or to an actuator. A binding that offers an oracle as a sensor or as an actuator cannot be built or is refused by the assembly check that already exists; this clause adds no refusal. An oracle stub that writes to a system of record on its own: the base neither sees nor refuses it. |

**Version.** 0.2.

**Revision 0.1 to 0.2 (30 Dec 2026, his ruling 14:35, 4.6).** C-B2.8 added (the title is kept; the clause reads *oracle* in the glossary's sense); C-B2.5 and C-B2.7 refer to it.

**Rests on.** F-B2, F-B6, F-B8, F-B20, F-B29, F-B30, F-I2, F-I7; LB9, OB2; CA-9; rec 3 (the interface; names, version and acceptable range in the declaration); rec 1 (the vector apart from the oracles, via C-P3.1). Point 19 is named below.

**Refusals.** At assembly, conformance findings: no call, a signature that does not take a batch, a probe output of the wrong shape, reported names or version that differ. At run time: malformed measure output; cannot be determined; code failure. Improvement rule broken arises from the estimate, in C-K4.

## C-B3 Log store, with the event schema

**Interface.**

- **Two faces.** The **event schema**: the envelope every event carries and its schema version. The **store interface**, through which the base writes (LB10, OB3). The ledger slot declares neither (C-P4.4).
- **The envelope**, at the logical level. The base builds it and the event's content hash; the ledger slot cannot alter it (rec 5; C-P4.4). Rec 5 recommends CloudEvents as the study's choice (`logging-form.md` D), byoo's fields as extensions, a recommendation and not a requirement: any envelope carrying the same fields may be substituted.

| Field | What it holds |
|---|---|
| id | Derived from the event's content (LB10) |
| case; time | The case the event concerns; when the base made the event, and for an observed or reported event the time observed or reported where it differs (`logging-form.md`, two clocks). They fix the partition |
| actor | The verified identity (issuer and subject) and the roles bound for the call; for the base's own events, the base; where no identity was verified, that it was not. Never the credential. Trace: CA-14; `logging-form.md` D |
| schema version | The envelope's version, independent of the store; it also versions the canonical byte form of the hash |
| content hash | Built by the core over the envelope (not the hash, not the link) and the payload |
| provenance kind | Actuated, observed, reported (with evidence) or deviation (F-B34) |
| versions in force | The name and version of each part and of the game, and of the metric vector for a computation (point 4, C-B3.3). Trace: F-B30, F-B35; mission R-7 |
| kind and payload | The event kind (a name unique in its declaring part, C-P1.5, C-P2.9) and a payload in the world model's or the rules' terms, opaque to the store. Trace: `coupling-analysis.md` 6 question 3; F-C1, F-C2 |

- **One system of record, two bindings.** A log store and a domain adapter (C-B1) are two bindings that may name one system of record. Its own record stays the domain fact; the base's log stays a copy, never read back as the fact (C-K6.7).
- **The store interface** (`logging-form.md`, common to all four options): append one event; read by case and time range, bounded to partitions; verify a partition; list partitions; declare and apply retention to whole partitions; seal a closed partition; refuse any rewrite or delete outside retention. A store declares at assembly which of these it supports; the base assumes none that is not declared.
- **The link** (rec 5, a close call: D leads A by 0.10). The store links each event in a partition to its predecessor by hash. Invariants marked **(chain)** fall away if the chain is dropped at M5; verify then checks content hashes only.
- **Clause, item (b).** A canonical byte form for hashing exists, is the same for every writer and reader of a store, and is versioned with the envelope's schema version. Its form, and the hash itself, are phase 3's (D-4, point 16); this contract chooses none.
- **Clause, item (c).** A chain starts at a partition's first event; no chain can be added to a log's past (held for the chief engineer with the cut).

**Invariants.**

| Id | Invariant | Trace | Test form |
|---|---|---|---|
| C-B3.1 | Every event carries every envelope field, built by the base whatever the ledger slot says; an event missing one is refused at append. | F-B32, F-B34; LB10; C-P4.4; rec 5 | Run a fixture under two ledger slot declarations: every event has every field. Append an event with a field removed: refused as a conformance finding naming the field. |
| C-B3.2 | The provenance kind is one of actuated, observed, reported or deviation, and tells them apart. | F-B34; mission R-8 | One event of each kind: each reads back its kind. A fifth value: refused. |
| C-B3.3 | Each event carries the versions in force of the game's declarations, and of the vector for a metric computation, so that one event read alone names them. | F-B30, F-B35; mission R-7; point 4; F-I8 | Assemble the game at two versions and run: events name each. Read one event with the rest of the log removed: its versions are readable. |
| C-B3.4 | The content hash is built by the core over a canonical byte form that exists and is versioned with the schema version: equal content gives an equal hash and a changed field a different one. | rec 5; item (b); F-B32 | Build the hash of one event twice: equal. Change one field or the payload: different. Raise the schema version in a fixture: the form's version moves with it. |
| C-B3.5 | An event's id derives from its content, and an event appended twice is stored once. | LB10; `logging-form.md` (id and source) | Append one event twice: one stored, the second acknowledged as the same. |
| C-B3.6 | No event is updated or deleted except by retention of whole partitions; any other change is refused as not admissible. | F-B32; mission R-9 | Ask a stub for an update and a delete of an event: each refused not admissible; a retention pass removes whole partitions only. |
| C-B3.7 | Partitioning by case and time is fixed by the base; a store declares it holds partitions and applies retention to whole ones, and a store that cannot is refused at assembly. | F-B32; C-P4.3; mission R-9 | A stub that declares no partitions: refused naming the store and the capability. A conforming stub: events of two cases land in two partitions; retention leaves no partial partition. |
| C-B3.8 | **(chain)** The store links each event in a partition to its predecessor's hash, in append order, one writer at a time per partition (a reading of `logging-form.md` D, "head hash the only writer state" and RS4 finding 10 as the study cites it, confirmed by the ACE at the WP14 acceptance); each partition's chain starts at its own first event. | rec 5; `logging-form.md` D; item (c) | Append three events: each links to the one before. Retain away the first partition: the next still verifies. |
| C-B3.9 | Verify checks every event's content hash in a partition and, with a chain, each link; a failure names the partition and the position of the first failure and never the content. | rec 5; F-B32; LR-6 | Alter the middle event in a stub: verify names that position. An unaltered partition verifies. Without a chain, an altered hash-and-content pair is the case verify cannot catch (point 16's anchor). |
| C-B3.10 | A read is by case and time range and bounded to partitions, never the whole log; every event read carries its envelope and schema version, readable without the rig running. | F-I8, F-B33; mission R-9 | Read a range: only its partitions are touched. Read events from a file with the rig stopped: every field is readable. |
| C-B3.11 | **(chain)** An append needs only a partition's head, not its history, so working state and response time stay flat as the log grows. | F-B33, F-B28; C-P4.6; mission R-9 | Append to a partition holding ten and then ten thousand events: same working state, flat time. |
| C-B3.12 | Retention is declared per store, applied only to whole sealed partitions, and applying it is itself logged. | F-B32; C-P4.3; mission R-9 | Apply retention to an open and a sealed partition: only the sealed one goes, and a retention event is logged. |
| C-B3.13 | A store that cannot be reached, or whose append has an unknown outcome, answers cannot be determined, never a silent drop; a retry of the same event is safe (C-B3.5). What the action does then is C-B5's. | F-I7, F-B31; C-B3.5 | Fail a stub mid-append, then retry: the event is stored once. A stub that is down, or fails after accepting: the reply is cannot be determined. |
| C-B3.14 | The schema version is the envelope's and independent of the store; an envelope change raises it, and events of earlier versions stay readable. | F-B32, F-I8; `logging-form.md` L6; mission R-9 | Write events at two versions to one store and read both. Swap the store: the schema version is unchanged. |
| C-B3.15 | The store reads no payload; it treats it as opaque, and the same interface serves a local and a remote store. | F-B3, F-B27; mission R-17 | Append events of two kinds: both read back byte for byte. Run one suite on a local and a remote stub: same results. |

**Version.** 0.4.

**Rests on.** F-B3, F-B27, F-B28, F-B30 to F-B35, F-C4, F-I7, F-I8; LB10, OB3; CA-14 and `coupling-analysis.md` 6 question 3 (event kinds; versions); rec 5 (the envelope and the store interface; the chain is a close call held to M5); items (b) and (c). Points 4 and 16 are settled or named here.

**Refusals.** At assembly, conformance findings: a store that does not declare partitions or retention by whole partition. At append: a conformance finding for an event missing an envelope field; not admissible for an update or a delete. At verify: a conformance finding naming the partition and position. At run time: cannot be determined for a store that is unreachable or an append whose outcome is unknown (a reading of F-I7, safe to retry by C-B3.5); a store that definitively declines or errors on an append has no type, a gap named for M5: F-B20's set has none that fits (a conformance finding is a rule not met by a declaration or state, F-B8; not admissible is a MUST broken; a code failure is a fault in code), and none is coined here.

## C-B4 Identity and role authority

**Interface.**

- The authority is the upstream service that verifies a credential. The base offers it a credential, a plain value the actor presents, and gets exactly one reply (rec 7, `role-policy-authority.md` A):
  - a **verified identity**: issuer and subject together, with claims or groups;
  - **not verified**;
  - **cannot be determined** (the authority cannot be reached or cannot say).
- The game declares the mapping from claims or groups to its roles (C-P5). The base applies it: the roles bound for the call are the declared roles the identity's claims or groups map to. The authority names no role of the game.
- The base keeps no identity, assignment, credential or session (F-B36). It authenticates no one itself; a file stands in for the authority in tests and local use. Which authority a rig binds is rig-level (`coupling-analysis.md` section 3).
- **Point 2, settled.** More than one role may be bound in a call: every role the mapping gives is bound, the caller selects none, and the role check allows an action when the role–process coupling grants it to any of them (C-P5.4, F-B14). There is no session and no activation of a role.
- **Clause, item (a) and point 13.** An identity that maps to no declared role is bound to no role, and its action is refused as not permissible to the role; it is not refused as not verified.
- When the authority is consulted is C-B5's and `coupling-analysis.md` section 4's: first, and a refusal here ends the action.

**Invariants.**

| Id | Invariant | Trace | Test form |
|---|---|---|---|
| C-B4.1 | The authority gives exactly one of: a verified identity with claims or groups, not verified, cannot be determined. | rec 7; F-B36, F-B20; mission R-16 | A stub for each reply: the base continues, refuses credential not verified, refuses authority unreachable. A reply of any other shape is a code failure of the authority adapter. |
| C-B4.2 | The two refusals are typed apart: an unreachable authority is never reported as not verified, nor the reverse. | F-B20, F-I7; mission R-5, R-16; `role-policy-authority.md` D | One stub that is down and one that rejects the credential: each gives its own type. |
| C-B4.3 | The actor is the verified identity: issuer and subject together, never the subject alone. | `role-policy-authority.md` (users); mission R-16 | Two identities with one subject and two issuers: two actors, each bound to its own roles. |
| C-B4.4 | The base keeps no identity, assignment, credential or session: each call asks the authority anew, and the credential is never held after the call nor appears in a refusal, event or log. | F-B36; C-P5.2; LR-6; mission G9, R-16 | Run calls under two identities: afterward the rig holds neither. Search every refusal and event of the run for the credential: absent. |
| C-B4.5 | The roles bound for a call are exactly the declared roles the claims or groups map to, by name as the mapping declares them; any number may be bound, none is selected by the caller, and the action is permissible when any granted role holds. | F-B14, F-B38; C-P5.3, C-P5.4; rec 7; point 2 | An identity mapped to two roles, the action granted to one: allowed. Granted to neither: refused not permissible to the role. A caller naming a role in the call changes nothing. |
| C-B4.6 | An identity whose claims or groups map to no declared role is bound to no role and refused as not permissible to the role; it is not refused as not verified, and the refusal names no claim value. | item (a); point 13; F-B20; mission R-16; LR-6 | A stub returning a verified identity with unmapped claims: refused not permissible to the role. The same identity with one mapped claim: allowed as that role. |
| C-B4.7 | The mapping matches claims or groups by name as declared; a claim the mapping does not name is ignored, and nothing is inferred: no hierarchy, attribute or delegation. | F-B38; mission G9; C-P5.5 | An identity with extra claims: same roles as without them. A claim that would imply a role in a hierarchy: no role added. |
| C-B4.8 | Any authority swaps in with no code change; the interface assumes no provider, protocol or credential form, and only the mapping is revised if claim names differ. | F-B37, F-B3; mission R-16, R-17 | Swap a stub for another with different claim names: the mapping alone changes, and the same suite passes. |

**Version.** 0.1.

**Rests on.** F-B3, F-B12, F-B14, F-B20, F-B36 to F-B38, F-C5, F-I2, F-I7; LB11, OB4; `coupling-analysis.md` sections 3 and 4; rec 7 (the typed interface; claims or groups mapped by the game; core RBAC); item (a). Points 2, 13 and 17 are settled or named here.

**Refusals.** At run time, at identification: credential not verified; authority unreachable (cannot be determined); and, at the role check, not permissible to the role (including an identity with no role). At assembly, a conformance finding for the mapping is C-P5's.

## Points settled, and points named

| Point | Verdict or clause | Reason | Trace |
|---|---|---|---|
| 2 | All mapped roles are bound for a call; none selected by the caller (C-B4.5) | Core RBAC grants an action to one of the actor's roles; a chosen role would be a session, and none is kept | F-B14, F-B36, F-B38; rec 7; `role-policy-authority.md` sessions |
| 4 | Versions in force are carried on each event (C-B3.3), and no separate versions event | One event then names its versions with no lookup, which retention of whole partitions would otherwise break, and a consumer reads it offline | F-B35, F-I8, F-B32; `coupling-analysis.md` 6 question 3 |
| 13 | An identity mapping to no role: not permissible to the role (C-B4.6) | Item (a); the mission's types already cover it | item (a); mission R-16 |
| 16 | Named: a canonical byte form exists and is versioned (C-B3.4); the form, the hash, the chain's size and any outside anchor | The logical need is a form shared by writer and reader and a way to tell an altered log; the choice is physical | Home: phase 3 (D-4); item (b) |
| 17 | Named: a credential reaches the base as a plain value with the call (C-B4); how it travels, and an HTTP layer if the SDK is not used | The authority interface assumes no transport | Home: phase 3 (D-4); C-B5 |
| 18 | Named: every adapter needs a per-record token or a digest, and either resumable observation or "cannot say" (C-B1.1, C-B1.4); Flexo's commit mapping, MongoDB's behaviour and outside change in an RDF store are unrun | The interface is met by a system of record that cannot notice; what each system of record can do is evidence | Home: phase 3 prototype |
| 19 | Named: assembly needs a signature, names and one probe call (C-B2.3); whether that refuses enough wrong oracles | The contract states what is refused, not how strong the check is | Home: phase 3 prototype |

## Gaps and terms

**Gaps, named and not filled.**

- The as-if read and "conform" of LB12 have no adapter side in rec 2 (C-B1).
- A write the system of record declines for a reason other than a token mismatch is a declared outcome, not a refusal type: deferred, staged or compensated, named on the result (C-B1.7, C-B5.15).
- The source of the oracle's probe batch (C-B2): the game author, or states built from the declared input names. Home: point 19.
- The time slice of a partition, and who sets its length (C-B3): C-P4.3 fixes partitioning and declares retention, and neither states the slice.
- Events that belong to no case (for example a refusal at identification before a case is named): their partition is not stated (C-B3).
- The refusal type for a log store that definitively declines or errors on append: none in `README.md` section 5's set (F-B20), and none fits. An unreachable store, or an append of unknown outcome, is read as cannot be determined (C-B3.13). Named for M5.

**Terms not in `terms.md` or `MISSION-2.md`**: consistency scope; canonical byte form (item (b)'s own words); partition head; probe batch; seal (a partition); capability (a store's declared one); content digest; the role among the actor's envelope fields.

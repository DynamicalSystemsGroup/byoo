# The records store

The mechanism of the process records (X_P) in `src/byoo/records/`: status changes, sign-offs with their
participations, waivers and renamings, held in an append-only store of one file per record under a directory
the caller names (WP5d, TS-5: layout L3, serialisation W1, interface I4). WP5d-U6 writes the full reference
(each kind, its fields, the append rules, the read interface, the merge behaviour); this file starts it with
the design decisions of the core.

## Design decisions of the core

**`Renaming`, with `how` = `carries` or `retires`.** The kind that records a name change is `Renaming`, and its
`how` is `carries` (the new name continues the old name's history) or `retires` (the old name's records stay as
history and the new name reads its own). The scope's table says `Rename` with `how` = rename or merge. The
vocabulary script (`scripts/check_vocabulary.py`) rejects `rename` and `merge` in declared names and string
values of the base, because they are SCAT tool names. A pairing maps its own operations onto the two ways
(SCAT: rename is `carries`, merge is `retires`). The constants are `CARRIES` and `RETIRES`.

**Two ids for a waiver.** The domain waiver, `byoo.tiers.Waiver` (WP5c), has an `id` of its own: a sha256 over
its six fields. The store's record id is another function of the same content: 32 hex digits of sha256 over
the kind and every field of the record, the actor and the time among them, and it names the file
(`<id>.ttl`). They are two names for one record. `RecordLedger.append` returns the waiver's own id, as the
`WaiverLedger` interface and its contract suite require; the store's id is what `RecordStore` returns and
what other records (`after`, `signoff`) cite. So `store.get(waiver.id)`, asked with the waiver's own id, returns
`None`: ask the store with its record id, or ask the ledger.

**Instants are written in one form.** A record's `at` and a waiver's `expires` are written as typed
`xsd:dateTime` in the `+00:00` form, which rdflib reads back unchanged, so that a value read back equals the
value written and the id recomputes. `RecordStore` converts any aware instant (`Z`, `+05:00`, any offset) to
that form and refuses only a naive instant (no offset) and one below the second. `RecordLedger` converts
nothing: it refuses any instant that is not already in the `+00:00` form to the second, because converting would
give back a waiver that is not equal to the one appended (and whose own id differs). A caller must normalise a
`tiers.Waiver` before handing it to the ledger.

**Read order is `(at, id)`, and nothing else.** The store lists records by their instant and then their id. The id
derives from the content, so the order is total and a function of the records alone: the same in every clone,
after a restart, whatever order the records were appended in and whatever modification times the files carry (a
clone resets them). The waiver ledger lists by `(at, id)` too (`records()`, `query()`, iteration), with the waiver's own id (the one
`append` returns, as `tests/tiers/ledger_contract.py` states since WP5c-F3). The store and the ledger agree on
`at` and can differ only among records of one instant, because the waiver's id and the record id are different
hashes. Two stores holding the same records list them identically, and records of one instant come out in id
order, not append order. The difference is observable, not only cosmetic: `apply_waivers` takes the latest
waiver by `max` over the ledger's order, so among waivers of one instant it names the first listed, the one
with the lowest waiver id, in every clone, while a reader taking the last of `store.records()` could name
another. Same-instant tie-breaking is by the waiver's id for "which waiver counts" and by record id for the
store's listing; both are deterministic and the same in every clone, and the ledger is the one that answers
"latest applicable". (ACE decision A; `tests/tiers/ledger_contract.py` states the same rule since WP5c-F3.)

**`via` is inside the id.** `via`, where an actor's name came from (flag, environment, git configuration,
operating system user), is an optional common field and part of the hashed content, like every field. Records
that differ only in `via` are two records, so one id never has two byte sequences.

**`SignOff.constraint`.** A sign-off is `over` a subject, and optionally also over a constraint of it (the
table's "a constraint and a subject"). The optional `constraint` is a field like any other, so it is part of
the id: a sign-off with a constraint and one without are two records.

## Reconciliation, the status reader and the joined graph (WP5d-U5)

`src/byoo/records/{reconcile,port,view}.py`. They read the records and the vault's pages and decide nothing:
they report. None imports a pairing or `byoo.domain` (R-14); the pages come through a `PagePort`
(`pages() -> {name: status or None}`, or the mapping itself) and the pairing declares the initial status.

**One load per run, no index.** `reconcile.check(store, pages, initial)` calls `store.records()` once, builds
every finding from that tuple, and keeps nothing between runs. `JoinedGraph.from_store` does the same. A
reader that needs many answers in a run takes the loaded tuple (`RecordStatusReader(records)`); given a store
it loads once per read. The measured cost, and why no index is built, are in `docs/records-measurements.md`.

**Findings.** `Finding(kind, subject, records, found, where, required, fix)`; `fix` is a tuple of
`Fix(action, subject, to)` and `as_data()` gives plain dicts (sorted, so the same data gives the same bytes).
Findings come sorted by `(subject, kind)`.

| kind | when | fix options (`action`) |
|---|---|---|
| `unrecorded-status` | a page `status` is not the `to` of the head of its name; with no status change, not the initial status the pairing declares (no declared initial status: not reported) | `record-status` (to the page's status), `restore-page-status` (to the head's `to`, or the initial status) |
| `orphan-record` | status changes of a name that is no page of the vault, after renamings | `append-renaming`, `restore-page` |
| `fork` | two or more heads in the history of one name, reported even when the page agrees with one head | `append-status-change-after-heads` |

A vault with no store (`store` is None, or its directory does not exist) gives `()`, prints nothing and creates
nothing. A page with no `status` is not judged. A store with an altered or unreadable file raises `StoreError`
(its integrity is `verify()`'s, not a finding of this module). The check never writes: fixes are data for the
command and the pairing to apply.

**The rename chain (`reconcile.Names`).** `Renaming` records apply in `(at, id)` order to a table of names. A
`carries` renaming makes every name that read as the old name read as the new, so `a` to `b` to `c` resolves
`a` to `c`, and a renaming back to an earlier name terminates. A `retires` renaming leaves the old name's
records as its own history (not an orphan) and the surviving name reads only its own. Nothing is rewritten.
`heads_of(records, name)` is the head of a name with renamings resolved: it is what `after` of a new status
change under the new name must list; a change that lists none forks with the old head, and is reported so.

**A status change under a renamed name (WP5d-F1).** The store reads a subject's history through the `carries`
renamings, with `reconcile.heads_of` and `reconcile.Names` (no second implementation). `RecordStore.status_change`
takes the heads of the subject's resolved name, so after `a` to `b` to `c` a change under `c` lists the head of
`a`'s history in `after`; the caller names `from`, which must be that head's `to` (the store fills nothing in; see
the `from` paragraph below). The append check accepts an `after` that names a
change under any earlier name in the chain, and still refuses an `after` that omits a head, or names a record
that is no status change of the subject. A name a `carries` renaming left (here `a` and `b`) takes no further
status change: the store refuses it with `Refused` whose `cause` is `SUBJECT_CARRIED_AWAY`
(`"subject-carried-away"`) and whose `detail` is `{"subject": <name>, "carried_to": <name that carries it>}`; it
writes nothing. The refusal is typed `RefusalKind.NOT_ADMISSIBLE` (PC-14), since a status change under a name that has been carried away has no subject in the current state, so it is not admissible; `Refused.refusal` is the PC-25 `Refusal` for it. A `retires` renaming changes
none of this: the retired name keeps its own history and may take status changes under it, and the surviving
name reads only its own. A fork stays a fork: two changes that follow the same head (two clones) are reported
until one change follows every head, and a `status_change` under the fork's name, with `from` naming the `to` of
one head, does that.

**The `from` of a status change, and the store verified on every append (WP5d-F2).** A status change names the
status it moves from (`from`) unless it is the subject's first record (the adoption baseline, R-8). `from` is never
filled in by the store: it is checked against the subject's current heads, read through the `carries` chain. A
given `from` must be the `to` of one head, or the change is refused with `from-not-head` (a stale `from`); a
subject that has a head takes no change without one, or it is refused with `from-missing`, through
`status_change`, `append` and `append_record` alike. Each refusal is `Refused`, `RefusalKind.NOT_ADMISSIBLE`, writes
nothing, and carries a `cause`: `FROM_NOT_HEAD` (`"from-not-head"`, `detail` `{"subject", "from", "heads"}`, with
`heads` the heads' `to` values, none for a first record that was given a `from`) or `FROM_MISSING`
(`"from-missing"`, `detail` `{"subject", "heads"}`). With a fork (two or more heads) the change follows every head
(`after` lists them all, as the append check requires), and `from` may name the `to` of any one of them.

Every append, of any kind, first loads and verifies the whole store (one load per append, no cache beyond the
reader's own) and raises `StoreError` for an altered, unreadable or foreign file before it checks a reference, runs
a hook or writes: tampering stops all appends, not only those of kinds that read other records.

**The status reader (`port`).** `RecordStatusReader.read_status(subject)` is the `to` of the head, or the
declared fallback; `read_status_marked` returns `StatusRead(status, "record" | "fallback")`, because the
`StatePort` method returns a bare string and a fallback must not pass for a recorded status. A fork raises
`ForkFound` (a `ForkError`) whose `.finding` is the fork's finding. `RecordsStatePort(reader, inner)` is a full
`StatePort` whose status is the records' and whose stage, record types and role are the inner port's.

**The joined graph (`view`).** `JoinedGraph(name_of=..., status_predicate=...)`: the pairing supplies how an
export node is named and which predicate holds a page's status; `load_export(graph)` and `load_records(records)`
take the export and the records in any order and in pieces; the graph is built when asked for. Each record
that names a page (`subject`, or a sign-off's `over`) gets `record b:about node`, through the rename chain.
`pages_at_status(s, with_record="Waiver")` is the question of R-11 (b); `query(sparql)` is any other.
A name that the export does not bear (a page of a type it does not write as a node) or bears twice is not
joined and is listed by `unjoined()`.

**What WP5d-U5 covers of U1's two findings, and what it does not** (`WP5d-decisions.md`, 17:55 row: U1's findings
on contributor pages and page-status conflicts stay with U5; the findings are in `spikes/wp5d/README.md` and
`results.md`, Q1a, Q6h and the flags).

*Contributor pages* (6 of 210 pages of the sample have no node in the export, so a record about one has nothing
to join to). Covered: a name that records give and the export does not bear (or bears twice) is not joined, stays
a name, and is listed by `JoinedGraph.unjoined()`; reconciliation does not depend on the export, so such a page
is checked against its records like any other. Not covered: the export writing a node for the type (that is the
pairing's export, not this module), and any query by status over those pages (no node, so no status in the graph).

*Page-status conflicts* (two clones set one page's status; U1 Q6h). What happens is git's: different statuses
conflict on the page's `status:` line and a person resolves the page by hand, while the records merge and fork. Covered:
the fork is reported (`fork`, naming both heads, whether or not the page agrees with one of them), and it is
reported again after the page is resolved until a status change follows both heads; a page that disagrees with
the one head after the resolution is `unrecorded-status`. Not covered: (1) detecting an unresolved conflict in the
page (markers in the frontmatter): the base never reads a page, so what the pages port hands over decides what
is seen; a raw marker string as the `status` is reported as an unrecorded status, a `None` is not judged, and neither
is named as a conflict. (2) Two heads with the same `to` (the same status set in both clones) are a fork like any
other; U1's `same_to` flag is not carried as data in the finding (the `found` text lists the `to` values). (3) Clock
skew between clones changing how two concurrent renamings resolve (`(at, id)` order; U1 did not measure it).

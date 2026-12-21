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

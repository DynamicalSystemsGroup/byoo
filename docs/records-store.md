# The records store

The mechanism of the process records (X_P) in `src/byoo/records/`: status changes, sign-offs with their
participations, waivers and renamings, held in an append-only store of one file per record under a directory
the caller names (WP5d, TS-5: layout L3, serialisation W1, interface I4). The first sections state the design
decisions of the core, then reconciliation and the status reader (WP5d-U5); the last section is the reference
of the command (WP5d-U6), whose subcommands, flags, actor sources and exit codes `tests/records/test_reference_doc.py`
checks against the kind registry and the command.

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
the one head after the resolution is `unrecorded-status`. Not covered: (1) naming an unresolved conflict in the page (markers in the frontmatter) as a conflict: the base never
reads a page, so what the pages port hands over decides what is seen, and the base names no conflict. What it does
with a raw marker string, exactly: (i) a marker handed over as a page's `status` is reported as one `unrecorded-status`
finding (it is the `to` of no record), and the fix that finding offers, to record that status, is refused when the
pairing declares a status set; a `None` is not judged. (ii) Offered instead as a record's `to`, a marker is refused with its reason (found,
where, required) wherever the pairing declares a status set (SCAT does), because it is no member of the set; a base with
no declared set holds statuses as opaque strings and accepts it. Offered as `from`, it is refused wherever the `to` of no
current head matches it. The base holds no policy, and declaring the set is the pairing's. Pinned by
`tests/records/test_raw_marker_status.py` (WP5d-U10). SCAT's adapter does name a page with markers (`conflict-markers`,
below). (2) Two heads with the same `to` (the same status set in both clones) are a fork like any
other; U1's `same_to` flag is not carried as data in the finding (the `found` text lists the `to` values). (3) Clock
skew between clones changing how two concurrent renamings resolve (`(at, id)` order; U1 did not measure it).

## The command (WP5d-U6)

`python -m byoo.records` is a thin shell over a Python API in `byoo.records.command` (TS-5 decision I4: the API is
the contract, the command a shim). A pairing's write path calls the functions; a person, a script or a hook runs
the command. Both meet the same typed refusals, and `tests/records/test_command.py` has a parity test: the command
and `append_kind` write the same bytes for the same record. There is no `scat records` command (decision I4);
SCAT's write path calls the API.

| API (`byoo.records`) | What it does |
|---|---|
| `init_store(vault)` | make `<vault>/.byoo/records/` and the empty-store marker; idempotent; returns an `InitResult` |
| `has_store(vault)` | whether the store's directory exists |
| `append_kind(vault, kind, fields, declaration=, actor=, clock=, hooks=)` | append one record of `kind` through `RecordStore`; refuses a vault with no store; returns `Appended(record, new)` |
| `check_store(vault, since=, pages=, initial=, declaration=)` | the store's integrity, the findings, and what is gone since an earlier copy; returns a `CheckResult` |
| `subcommand_name(kind)`, `subcommand_names(registry)` | the subcommand a kind has, and all of them |
| `command.main(argv, env=, git_config=, os_user=, clock=, stdout=, stderr=, declaration=, pages=, initial=)` | the command, with every source injectable; returns the exit code |

The command reads no page. `check` judges what the records decide alone (the store's integrity and forks); a
pairing's own wrapper that holds a page port calls `main(..., pages=, initial=)` or `check_store(..., pages=,
initial=)` to get the whole reconciliation of the section above. Adopting the pages of a vault that already has
statuses (one baseline status change for each page not at the initial status) is the pairing's, not the base's.

### The interface in brief

- **Exit statuses 0 to 6** (table below): ok, a `check` finding, usage, a refused append, a store error, no store,
  an unusable `--since`.
- **Subcommands are derived from the kind registry**: `init`, `check`, and one kebab-case subcommand per kind
  (`StatusChange` is `status-change`), with one flag per field. A kind a pairing adds has its subcommand with no
  change to the command. The usage text and `--help` list every subcommand and every exit status.
- **`status-change --from` is required except for a subject's first record**: the store refuses a missing `from`
  (`not-admissible`, `from-missing`) and a `from` that is no head's `to` (`from-not-head`), each exit 3, nothing
  written. The command never fills it in; for a fork, any one head's `to` is accepted.
- **A sign-off with participations is two or more commands**: `sign-off` prints the record id, and each
  `participation` takes it as `--signoff` (copy the id from the printed line).
- **An append is refused before `init`** (exit 3, nothing created): a vault opts in to records by `init`.
- **`check` without a pages port judges the store's integrity and forks only**, not pages: the command reads no
  page. A pairing's wrapper supplies the pages.
- **`check` on a vault with no store says so and exits 5**; on an empty store it prints `ok: 0 records (empty store)`
  and exits 0.
- **`check --since <git ref>` outside a git repository, or with a ref that does not exist, is refused with its own
  status, 6**, a typed message and no other output.

### Subcommands

The subcommands are derived from the kind registry (`KINDS`, or the registry of the `Declaration` a pairing
passes): `init`, `check`, and one per kind, named from the kind (`StatusChange` is `status-change`). A kind has
one flag per field, `--actor` for `by`, and `--vault`; a field that is required is a required flag. Two fields are
no flag: `via` (the command records where the actor came from; the caller does not say) and a status change's
`after` (the store computes it from the heads of the subject's history, so a change made by the command never
forks, and through a `carries` renaming it follows the old name's head). A set of ids, where a kind has one, is a
repeatable flag. A kind a pairing adds has its subcommand and flags with no change here. `--vault` is the vault's
directory (default: the current directory); the store is `<vault>/.byoo/records/`.

| Subcommand | Kind | Flags | Required |
|---|---|---|---|
| `init` | none | `--vault` | none |
| `check` | none | `--since`, `--vault` | none |
| `status-change` | StatusChange | `--actor`, `--at`, `--from`, `--note`, `--reason`, `--role`, `--subject`, `--to`, `--vault` | `--subject`, `--to` |
| `sign-off` | SignOff | `--actor`, `--at`, `--constraint`, `--note`, `--over`, `--role`, `--vault` | `--over` |
| `participation` | Participation | `--actor`, `--at`, `--note`, `--role`, `--signoff`, `--vault`, `--who` | `--signoff`, `--who`, `--role` |
| `waiver` | Waiver | `--actor`, `--at`, `--constraint`, `--expires`, `--justification`, `--note`, `--role`, `--subject`, `--vault` | `--constraint`, `--subject`, `--justification` |
| `renaming` | Renaming | `--actor`, `--at`, `--from`, `--how`, `--note`, `--role`, `--to`, `--vault` | `--from`, `--to`, `--how` |

A `participation` cites its sign-off by the id the `sign-off` subcommand printed. `--how` is `carries` or
`retires`. `--expires` is an instant later than `--at`. The usage text (`--help`) lists every subcommand, because
it is built from the same registry.

**`init`** makes `<vault>/.byoo/records/` and the empty-store marker `.byoo-store` in it. It is idempotent: on a
store that exists it changes nothing and says so; on a directory that holds records but no marker it adds the
marker and leaves the records. It records nothing and reads no page. **An append to a vault with no store is
refused** (`found: no store`, `required: a store: run init`) and creates nothing, because a vault opts in to
records by `init`, not by its first append.

**`check`** loads all records once and prints, one line each: a problem of the store (`altered`, `unreadable` or
`foreign`: a file whose content does not give the id it is named by, that does not parse, or that is no record id's
name), then each finding with its fix options (`  fix: <action> <subject> (to <status>)`), then, with `--since`,
each record of the earlier copy that is `removed` or `changed` (`since: removed: <id>`). With a problem in the
store its records are not read, so no finding is made until the problem is cleared. `--since` takes a directory
holding an earlier copy of the store, or a git ref of the vault's repository (`HEAD~1`, a branch, a tag) whose
committed `.byoo/records/` is that copy. A value that is neither a directory nor a usable ref is refused with
exit status 6, one line on standard error and nothing on standard output:
``unusable `--since` [<cause>]: found: ...; where: `--since`; required: ...``, where `<cause>` is
`not-a-git-repository` (the vault is in no git repository), `no-such-ref` (it is in one, and no commit has that
name, or the value begins with a hyphen), `git-unavailable` (git cannot be run) or `git-failed` (a git call failed
on a ref that exists). Status 6 is distinct from status 3, the refused append. There is no time form: a record is
found missing by comparison with a copy, not by a clock.

### Actor and time

The actor is the first of these that gives a non-blank name; the sources after it are not asked. The source's
name is recorded as the record's `via` (and is part of its id), and printed.

| `via` | Source |
|---|---|
| `flag` | `--actor` |
| `env` | the environment variable `BYOO_ACTOR` |
| `git` | `git config user.name` in the vault's directory, with `user.email` as `Name <email>` when there is one |
| `os` | the operating-system user |

When none gives a name, a kind the pairing's `Declaration` marks as requiring an actor is refused (`actor-missing`)
and any other kind is recorded with no `by` and no `via`. A kind the pairing marks as not recorded has neither,
whatever the sources say.

The time is, in order, `--at`, the environment variable `BYOO_NOW`, then the machine clock. Whatever its source it
is written in UTC as `YYYY-MM-DDTHH:MM:SS+00:00`: an instant given with `Z` or another offset is converted, and one
below the second or with no offset is refused (`below the second`, `no UTC offset`), as `RecordStore` does.

### What it prints

On a successful append, one line on standard output:
`appended <Kind> <id> by <actor> via <source> at <time>`, or `already held <Kind> <id> ...` when a byte-identical
record was already in the store (the same record appended twice is one file). On a refusal, one line on standard
error: `refused [<kind>, <cause>]: found: ...; where: ...; required: ...`, where `<kind>` is the PC-25 kind of the
refusal (`not-admissible`, `actor-missing`, ...) and `<cause>` its cause when it has one (`subject-carried-away`);
a refusal of a malformed field has no PC-25 kind and prints `record` in its place. A store problem prints
`store error: ...`. A refused append writes nothing.

### Exit codes

| Code | Meaning |
|---|---|
| 0 | ok: appended, initialised, or `check` found nothing |
| 1 | `check` found a problem in the store, a finding, or a record removed or changed since the earlier copy |
| 2 | a usage error: no subcommand, an unrecognised one, a missing required flag (the status argparse uses) |
| 3 | refused: a typed refusal (the line above); nothing was written |
| 4 | a store error: an append meets an altered, unreadable or colliding file (every append verifies the store first), or a store cannot be made |
| 5 | `check` on a vault with no store: `no records store has been initialised in <vault>`; nothing is created |
| 6 | `check --since` names no usable earlier copy: no such ref, no git repository, or git cannot be run |

Every append, whatever the kind, verifies the store first (WP5d-F2): an altered, unreadable or colliding file stops
it with status 4, `store error: ...` on standard error, nothing written. `tests/records/test_command.py` appends each
kind of the registry to an altered store and to an unaltered one. `check` finds an altered file as well (status 1).

### The empty store and no store

A vault with no store and a vault with an empty store are told apart by the directory: `init` makes
`<vault>/.byoo/records/` and the marker file `.byoo-store` in it. Git does not track an empty directory, so the
marker is what carries an opted-in vault with no records through a clone. The marker is not a record: the store
reads only `*.ttl` files, so it lists no records, `verify` finds no problem in it, the waiver ledger lists nothing
for it, and reconciliation finds nothing. What `check` prints:

| The vault | `check` prints | Exit |
|---|---|---|
| no `.byoo/records/` directory | `no records store has been initialised in <vault>` (and it creates nothing) | 5 |
| a store with no records (after `init`) | `ok: 0 records (empty store)` | 0 |
| a store with records and nothing to report | `ok: <n> records` (`ok: 1 record` for one) | 0 |

Mission R-7 has SCAT's own reconciliation check say nothing in a vault with no store (so that a vault that has not
opted in sees no change); that is the pairing's check. This command is the explicit tool, and the ACE decided that
it says so and exits with a status of its own (5), so that a script that runs `check` on a vault where `init` was
forgotten is not told all is well.

With `--since` and no store, the comparison is still made: the no-store line is printed, then an earlier copy that
held records reports every record `removed`, and the status is 5.

## SCAT's adoption (WP5d-U7)

`packages/scat-tools/src/scat_tools/records.py` is SCAT's adapter to the base; nothing of SCAT is in `src/byoo`.
A vault opts in by adoption and until then every function below leaves it as it is (no directory is made, no byte
of a page, result or schema changes).

**How a person runs it.** There is no `scat records` command (decision I4). Adoption is a Python function,
`scat_tools.records.adopt(vault)`, and the command a person types is the pairing's wrapper of the base's command:
`python -m scat_tools.records init --vault <vault>` makes `<vault>/.byoo/records/` and the empty-store marker and
records one baseline status change for each page whose `status` is not the initial status (`stub`, from the process
instance's declaration), with no `from`, the reason `adopted`, the actor and the time. It rewrites no page and is
idempotent: a page that has a record is left, so a second run adds nothing. A page whose status is outside the set
is printed as skipped and stays a finding of `check`. Adopt once, in one clone, and commit the records: two clones
that adopt the same page make two baselines, a fork. If it happens, one status change per affected page that follows both heads clears the fork
(`status-change --from <either baseline's status> --to <the page's status>`; the store's fork rule lets `from` name any head's `to`). `python -m scat_tools.records check --vault <vault>` is the
base's `check` with the vault's pages read, so it also names a page whose status disagrees with its records, a
record of a page that is gone, a fork, and a page with conflict markers; its other subcommands (`status-change`,
`renaming`, ...) are the base's, with SCAT's status set. The same calls are `adopt`, `reconcile(vault)`, `main(argv)`. Run it in the project environment, e.g. `uv run python -m scat_tools.records ...`.

**One store per vault root.** The store is `<vault root>/.byoo/records/`: a dot directory, which `read_vault` skips,
so `read_vault` gives the same answer with and without it. A vault with its own `scat.toml` has its own store, so
the three sub-vaults of `node-pages` have three, and a page name is joined per vault. The actor is the first of
`BYOO_ACTOR`, the git configuration of the vault's folder, the operating-system user (the order of the command);
the time is `BYOO_NOW` or the clock. A SCAT status change and a renaming require an actor.

**The write path.** After `set_status` has written the page, a vault with a store gets one StatusChange: `from` is
the page's earlier status when the subject already has a record, and absent for its first record (the store refuses
any other, `from-missing` and `from-not-head`); the first record of a page that was above the initial status with no
record says in its `note` which status had none. `rename` appends a Renaming that `carries` and `merge` one that
`retires` (a rename carries the history to the new name; a merge leaves the folded name's records as its own
history and the surviving page reads its own). A refused or unchanged operation and a `plan` append nothing, and
the result of a successful operation is the one a vault with no store gives.

**Order of writes: the page first, then the record.** Confirmed, not reversed (the scope's default). A page write
that fails leaves no record of a change that did not happen; an append that fails after the page was written is
reported in the operation's result (a refusal naming the page, the store and the exact command to record it, with
the changed files still listed), and leaves a state `reconcile` names: an `unrecorded-status` for a status change, an
`orphan-record` (and the new name's `unrecorded-status`) for a rename. The reverse order would leave a record for a
change the page never took, which the append-only store cannot take back. Tests: `tests/scat_records/test_set_status.py`
(`test_a_failed_page_write_appends_nothing`, `test_a_failed_append_is_reported_...`) and `test_rename_merge.py`.

**Contributor pages: the export writes no node for them.** A contributor page has a status, so it is adopted and
reconciled like any page (through the page port, not the export). The structure export writes a node for a node
page and a narrative only, and stays so: a node for a contributor is needed only if something asks "which pages
are at status s" over contributors, and nothing does (the joined question of R-11 is over the pages that SCAT's
constraints judge, which are the four layers and the narratives, and a waiver names one of those). Writing one
would add triples to the export of every vault, store or not, which G7 forbids and the export's golden tests pin.
Records about a contributor stay in the store; `JoinedGraph.unjoined()` lists their names (6 of the 210 pages
of `node-pages`), as designed. If a status query over contributors is later needed, the export grows a node
for them in the unit that edits `rdf.py`. `scat_tools.records.node_name` is the join: an export node
`urn:scat:<vault>:<type>/<name>` is the page `<name>`; a telling, a statement and the scheme are no page.

**Names of tellings.** The structure export names each telling (one row of a narrative's edge table) by its
content: the narrative, the edge's two ends and its type, and the ordinal among tellings of that narrative that are
identical in those respects. The name does not depend on line numbers or on other rows, so adding a row or a
line above a telling does not rename it, and the export is the same bytes in every process. The row's note is not
part of the name: when two tellings of one edge in one narrative are identical but for their notes, a reorder of
the two rows swaps which note carries which name, and renames or adds no telling (accepted by the ACE,
`WP5d-decisions.md`, Mon 21 Dec 03:51; pinned by `tests/test_export_deterministic.py`,
`test__export__reordering_the_two_statements_keeps_the_names_and_swaps_the_notes`).

**Conflict markers.** SCAT's check already stops at a page whose frontmatter holds git conflict markers: it gives
`SCAT-FM-PARSE` ("could not find expected ':'"), which does not say what happened. `reconcile` therefore also names
it: the finding `conflict-markers` (subject the page, `found` the lines of the markers, fix `resolve-conflict`).
The page has no readable status, so it is not judged against its records and its records are not orphans. It is
made in a vault with a store only; no SCAT rule is added for it by itself (it is one of the findings of the check below).

**The check: `SCAT-RECORDS` in `scat check`.** SCAT's one new check runs `reconcile` and gives each finding as a
SCAT problem: the 32nd rule of the registry, a **warning** (a hand edit or a fork is something to look at, and
`check`'s exit status is unchanged: errors block, warnings do not), declared to assembly as a recorded exception
(`kind = exception`, the reason in the rule's note: no kind states agreement between the pages and the record store).
It judges the same at every status (no status behaviour, `by_status` none). Each problem names its kind first in the
message (`unrecorded-status`, `orphan-record`, `fork`, `conflict-markers`, `store-error`), then what was found and
`required:`; the file is the page, or `.byoo/records` for records with no page and for the store; the fix is SCAT's
fix as data: a page edit is an exact `set-field` of `status`, and a command of this store (`python -m
scat_tools.records status-change`, `renaming`) is an option of kind `manual` that carries the command in its text,
because it is not a `scat` command. A finding about a page comes with that page at every scope; a finding about
records with no page, or about the store, comes where a node page's check also runs the vault-wide rules. In a vault
with no store the check reads and makes nothing and its output is byte for byte what it was
(`tests/scat_records/test_check_silent_without_store.py`); with a store, a clean vault gives the same documents
as without one (`test_nothing_else.py`). An altered or unreadable record file is the `store-error` finding, so
`scat check` still runs. Tests: `tests/scat_records/test_check_findings.py`.

## The step's records (WP5f-U3)

The step's trial port over this store (`byoo.step.RecordsTrialPort`, WP5f OD3 (b)) keeps X_P and the
trajectory here, with the kind registry `byoo.step.STEP_KINDS`: the five kinds above, `SignOff` with four
optional fields added, and two kinds added. The store itself is unchanged: the same append, the same checks,
the same one file per record.

- **`SignOff`** gains the optional text fields `action` (the action the signature landed with), `name` (the
  attachment's name in that action's declaration), `version` (the guidance version, PC-27, when given) and
  `seq` (the place of its landing in the trajectory). A sign-off the step writes holds what it attests in
  `over`, the attestation's content in `note`, and the identity, role and time in `by`, `role` and `at`; a
  `Participation` names the identity and role that signed. A sign-off made without the four fields is
  byte-identical to one under the five kinds.
- **`Attached`** (required `action`, `name`, `content`, `seq`): an attachment that lands in X_P and is not an
  attestation (PC-32).
- **`Landed`** (required `action`, `seq`; optional `decider`, `attachments`, `findings`): one landed action of
  the trajectory (MX-9), with the actor and role in `by` and `role`; `attachments` and `findings` are JSON
  text.

The records of one landing are appended together, all or none (`byoo.records.batch.append_together`): if an
append fails, the files that call wrote are taken away before the failure is raised. Otherwise these records
are as append-only as every other: no call edits or removes one, a file rewritten with other bytes is refused
when the store is read, and a file taken away is found by `check_since`
(`tests/step/test_records_port_append_only.py`).

## Attachment content is typed content (WP6b-1, SN-19)

*Added 2026-12-22 by WP6b-1 (unit A4), under OD2 (a) of `work-packages/WP6b-1-decisions.md` (02:29); the need is
SN-19, numbered in `work-packages/WP6f-decisions.md` (01:14). The requirement is R-9 of the WP6b scope; unit A7
builds it, test first, in `src/byoo/step/records_port.py`, and `tests/step/test_records_port_content.py` (planned)
holds it.*

**The requirement.** The step's records port (`byoo.step.RecordsTrialPort`) keeps the content of an attachment
that lands in X_P as the value the landing was given, and gives the same value back when the records are read:
equal, of the same kind, with nothing added, dropped or rewritten. The base reads no attachment's content (PC-32),
so it may not narrow what a content can be. In particular each of these lands and reads back equal:

- a mapping (keys and values of their own kinds, nested, as given), and a sequence;
- an empty string, which is a content and not an absent one (an attachment that was not supplied has no record at
  all);
- text that holds a control character (a line feed, a tab, a carriage return, or any other).

The same holds for the content of an attestation (a `SignOff`'s `note`, written by the step) and for the
parameters of a landing, which the step keeps with what it lands (PC-29 as amended; the trajectory, MX-9). The
in-memory port and the records port give the same value back for the same landing.

**What stays as it is.** The store's own rules are unchanged: one file per record, the id a function of the whole
content, append-only, every append verifying the store first, records read in `(at, id)` order; a record whose
content differs is another record. The kinds and fields of the five kinds of WP5d, and their bytes, are unchanged,
and so are WP5d's tests. How the port writes a typed content into a record is the port's choice, and it is not a
contract: the surface's marked canonical JSON (WP6f) is a workaround for the port as it was and does not define
this requirement.

**Why.** The port held an attachment's content in a text field, so a mapping, an empty string or a control character
was refused, while the step's other port and the contracts accept any content. A justification or log that carries
a structured manifest (a sealed trace among them, the scope's default 8) needs a mapping.

**How the port writes it (unit A7; the port's choice, not a contract).** An ordinary text, one the store's text
field takes (`byoo.records.takes_text`, the store's own text rule), is written as it is, byte for byte as before.
Any other content is written as tagged JSON (a tuple, a set, a frozenset, bytes and a mapping tagged, a set's
elements and a mapping's pairs sorted by their written form, in ASCII), and the record names that field in an
optional field `typed` that `SignOff`, `Attached` and `Landed` gain in `STEP_KINDS`; only a field so named is read
as tagged JSON, so a text that looks like it reads back as text and a store written before reads back unchanged.
**One canonical copy at the boundary (round 5, the ACE's ruling).** The step first rebuilds every attachment's
content and every parameter as a canonical plain copy (`byoo.step.canonical`): builtin values only, read by exact
type and, for a subclass of a plain container kind (a `list`, `tuple`, `dict`, `set` or `frozenset` subclass: a
named tuple, an `OrderedDict`) or an `IntEnum` or `StrEnum` member, through the base type's own operations, so no
method the subclass defines is called (a subclass of a plain scalar kind is refused: round 7, below); iterative,
nested at most `CONTENT_DEPTH` (200) deep, with no cycle. A part held in several places is copied once and the copy keeps the sharing; a part met again is read at the depth it is met at. The values of one request (every attachment's content and every parameter, taken together; the parameters of a trial given with a landing are counted on their own against the same bound) whose copies, every place counted, hold more than `SHARING_EXTRA` (1000000) values beyond those they hold once are refused, after every value was copied and none had another problem (the refusal names the value at which the running total passed the bound); a mapping or set that itself takes the places hashing reads over the bound (its own keys or elements, with those before it, read more than `SHARING_EXTRA` places beyond those they hold once) is refused as too wide before its entries are hashed, so a problem inside it (a key that holds a list, keys that become equal) is not the one reported; a request with no part held twice is never refused for its size. A content's integer has at most `INT_BITS` (14284) bits; a
parameter's at most `PARAM_INT_BITS` (2126), at most 640 decimal digits, because parameters are kept as canonical
JSON (SN-15) and 640 is the smallest setting of the interpreter's digit limit. Both ports, and everything after the
boundary, read only the copy: a container subclass or an enum member lands, and reads back from either port, as its
base kind. What cannot be
copied (another kind, among them a plain `Enum` or `Flag` member, a generator, a mapping that is not a `dict`;
a cycle; a value too deep; an integer too long; keys or set elements that become equal once copied; any error
while copying) is refused with PC-25's `DECLARATION_UNMET` naming the attachment or parameter, one wording per
cause and the same on both ports, and nothing is written. The records port copies what it is handed the same way.
An integer of more than 64 bits is written as `{"int": "<hex>"}` and read with `int(text, 16)`, so it is written
and read whatever the interpreter's digit limit; no integer was ever stored in decimal above 64 bits by an earlier
version of this unit (it is unreleased: none exist). `tests/step/test_records_port_content.py` holds it.
An integer written as a typed text has exactly one text, `format(value, "x")`, and only texts of that form are read
(the pattern `_HEX`, `-?[1-9a-f][0-9a-f]*`): an optional `-` and then lower-case hexadecimal digits, the first of them
not `0`. So a leading zero (`01`, and `0` and `-0` themselves), an upper-case digit, a `0x` prefix, a `_`, a `+`, a
space, any other character, the empty text, and a value that is not a text are refused as not a tagged value, a
`StoreError` on read. The rule is on the text, not on the size: an integer of at most 64 bits, which the port writes as
a JSON number, is outside it, and a typed text for one (`{"int": "1"}`, never written) is read as that integer too, so
such an integer has two encodings that read as the same value. `tests/step/test_records_port_hex_pins.py` holds these.

**The bounds and the exact refusal wording (for SN-19).** Each is PC-25's `DECLARATION_UNMET`, the same on both
ports, with `where` naming the attachment (``attachment `<name>` of action `<action>` ``), the parameter
(``parameter `<key>` of action `<action>` ``), or the request's dict (``the attachments of action `<action>` ``,
``the parameters of action `<action>` ``, ``the trial's parameters of action `<action>` ``); `found` is:

| Cause | `found` |
|---|---|
| a content's integer over 14284 bits (written in hexadecimal, `{"int": "<hex>"}`, above 64 bits) | `a number too long to write as text` |
| a parameter's integer over 2126 bits (640 decimal digits: parameters are canonical JSON, SN-15, decimal) | `a number too long to write as text` |
| containers nested more than 200 deep | `a value nested too deeply (more than 200 levels)` |
| a container that holds itself | `a value that holds itself` |
| the values of one request hold parts in several places beyond the bound (summed over the request) | `values with parts held in several places, whose copies would hold more than 1000000 values beyond those they hold once` |
| a mapping that is not a `dict`, inside a content or a parameter | `a mapping that is not a dict (kind <kind>): pass a dict` |
| the request's attachments, parameters or a trial's parameters not a `dict` (never read) | `a mapping that is not a dict: pass a dict` |
| a NaN in a dict key or a set element | `a NaN in a mapping key or a set element (it does not read back as itself)` |
| keys (or request names) equal once copied | `a mapping whose keys are equal once copied` |
| set elements equal once copied | `a set whose elements are equal once copied` |
| a parameter's dict key not a text | `a mapping with a key that is not a text` |
| a request name not a text | `a name that is not a text, or a mapping that cannot be read` |
| another kind (an object, a plain `Enum` or `Flag` member, a generator; bytes or a set in a parameter) | `a value of kind <kind>` |
| any error while copying | `a value that raised an error when read` |
| the request's action, actor, role or guidance version a `str` subclass (`where`: `the request`) | ``the action: a str subclass (kind <kind>): pass the plain value and encode a term's language and datatype explicitly`` (and `the actor`, `the role`, `the guidance version`) |
| the request's action not a text, or its actor, role or guidance version neither a text nor none | ``the action: a value of kind <kind>`` (likewise) |
| any string in any refusal, built anywhere (its `found`, `where`, `required`, `cause`, and every string in its `detail`), longer than 4000 characters (`byoo.process.refusal.REFUSAL_TEXT_BOUND`) | its first 3900 characters, then ``... (first 3900 shown, <N> characters)`` |
| a request's name (an action, an attachment, a parameter, a rule, a record) longer than 1000 characters, where a refusal names it | its first 1000 characters, then ``... (<N> characters)`` |
| a container in a refusal's `detail` (a dict, list, tuple, set or frozenset, at any depth) with more than 1000 entries (`DETAIL_ENTRIES`) | its first 1000 entries, then one entry ``and <N> more`` (a dict: that key, with none) |
| a list of names a refusal's text itself lists (the record kinds a store accepts, the fields of a kind, the choices of a field, the statuses a subject may take, the current heads of a history, in `byoo.records`) with more than 50 entries (`byoo.records.kinds.LISTED`) | its first 50 names, each shown as a name is (row above), then ``and <N> more``; a text of any length is still cut at 4000 characters (first row) |
| a refusal as a whole (its found, where, required, cause and detail, in that order, against one budget) beyond 52000 bytes (`REFUSAL_BYTES`: UTF-8 bytes as JSON writes it without ASCII escapes, a `"` or `\` two bytes, a control character two or six, a lone surrogate six) or 10000 nodes in its detail (`DETAIL_NODES`: strings, other values, containers); a detail nested deeper than 100 levels or holding itself; an integer over 13288 bits | the string that crosses the budget keeps the characters that fit, then ``... (first <K> shown, <N> characters)``; no further entries kept, each open container ending with ``and <N> more``; ``a value nested too deeply, or holding itself, not shown``; ``an int of <N> bits``. A refusal written as JSON in UTF-8 is under 64 KiB, whatever it was built from |

No refusal text is unbounded (round 9, one choke point). The `Refusal` type bounds every string it holds at
construction (`found`, `where`, `required`, `cause`, and every string anywhere in `detail`: dict keys and values,
elements, a dataclass's fields), so no site, present or future, can emit an unbounded text: a string longer than
`REFUSAL_TEXT_BOUND` (4000 characters) keeps its first 3900 and its length; `detail` stays structured data. The
bound is chosen from evidence: over the whole test suite (5053 tests, SCAT's records and pairing shapes, ANT's
entry on its synthetic and hotel-keys data) the longest real refusal text is 260 characters (a `required` listing
an action's record types), the longest real `detail` string 234, the longest real name 66 (an ANT IRI) and the
longest text in ANT's process declaration 296; 4000 is about fifteen times the longest real text, so real texts
pass intact. The refusal is also bounded as a whole (rounds 10 and 11, the table above): at most 1000 entries per
container in its detail, 10000 nodes, and one budget of 52000 UTF-8 bytes (as JSON writes it) shared in order by
its found, where, required, cause and detail, so that a refusal written as JSON in UTF-8 is under 64 KiB whatever
it was built from, non-ASCII and control characters included. Real details hold one string of at most 234
characters or tens of entries, and ANT's whole process, domain and tier declarations passed as a detail come
through unchanged. Where a site names a request's name it shows it whole up to `NAME_SHOWN` (1000 characters, about
fifteen times the longest real name), else its first 1000 and its length (``<first 1000>... (<N> characters)``);
a kind's name at most 80 characters; a waiver's expiry or parameters by kind in a bounded form, never their repr
(`the str "<up to 40 characters>"`, `a str of <N> characters (first 40 shown: "...")`, `the int <n>` or
`an int of <N> bits` past 64 bits, `the float <x>`, `the bool <b>`, `bytes of <N> bytes`, `a list of <N> items`,
`a dict of <N> entries`).

What is shown of a refusal is also a display rule, kept at the same choke point. The `found`, `where`, `required` and `cause` of a `Refusal` are escaped for display when it is built. A refusal escapes every character that `str.isprintable` rejects (control characters, DEL, the C1 controls, U+2028 and U+2029, the bidirectional controls and lone surrogates, and also no-break and zero-width spaces, soft hyphens, other format characters, and private-use, tag and unassigned code points), written as `ascii` writes it (for example `\xa0`, `\u200b`, `\U000e0001`). Ordinary text, non-ASCII letters and the backslash itself are unchanged, so a refusal that echoes an unknown name is one printable line. The 4000-character bound counts the escaped text, and a cut never falls inside an escape. The strings in `detail` are data: they are cut but not escaped, and whatever shows a refusal escapes them. In `detail`, bytes and bytearrays show as ``<N> bytes``, and a `str`, `int` or `float` subclass becomes the plain value. A dataclass, or any value that is not a text, a number, a truth value, none, an enumeration member with the standard hash and equality of its kind, or a tuple or frozenset of these, used as a dict key or set element, shows as its type's name (keys that come out equal are told apart, ``<name> #2``). A set or frozenset of more than 1000 entries keeps its least 1000 in a fixed order, the same whatever the hash seed. The last entry ``and <N> more`` is recognised again after a JSON round trip, so bounding a bounded detail changes nothing.

Why NaN keys are refused: NaN is not equal to itself, so two NaN keys are two keys in memory, while JSON reads every
NaN back as one value: the records port would give back one key where the in-memory port keeps two. A NaN as a value
or a list element lands. NaN and the infinities are written as JSON's `NaN`, `Infinity` and `-Infinity`, which
Python reads and writes but which are not standard JSON. A `dict` subclass lands as a `dict`; a `MappingProxyType`
or any other mapping that is not a `dict` is refused.

**What the step accepts (the records-store half of PC-32's note).** The step accepts only builtin content (text,
number, truth value, none, bytes, and lists, tuples, sets, frozensets and dicts of these), within the bounds this
section states. A subclass of str, int, float or bytes, other than an IntEnum or StrEnum member, is refused under the
tenth kind of PC-25 naming the attachment, because it can carry what its base kind cannot hold.

**Subclasses of the scalar kinds are refused (round 7, the ACE's ruling).** A subclass of `str`, `int`, `float` or
`bytes` can carry what its base kind cannot hold (an rdflib `Literal` carries a language and a datatype; converting
it kept only its lexical text, a silent loss), so it is refused at every level (a request's name, a value, a nested
element, a dict key, a set element, a parameter, a trial's parameter, and the request's action, actor, role and
guidance version, each copied as a plain `str`), with PC-25's `DECLARATION_UNMET` and `found`
naming the field first:
``<field>: a <base> subclass (kind <kind>): pass the plain value and encode a term's language and datatype explicitly``
(`an int subclass`: the article follows the kind's first letter),
where `<field>` is ``attachment `<name>` ``, ``parameter `<key>` ``, `a name` (a request's attachment or parameter
name), or, at the records port, ``<record kind> field `<field>` ``; `<kind>` is the kind's own name read through
`type` (no method of the value runs, no repr), at most 80 characters shown. A caller encodes such a value explicitly
(`str(term)` for an IRI, or a JSON-LD value object such as `{"@value": "lit", "@language": "en"}`). `IntEnum` and
`StrEnum` members and `bool` still land as their base values; exact builtins land unchanged. The rule is
`byoo.step.canonical.scalar_subclass_refusal`, and no path converts such a subclass.

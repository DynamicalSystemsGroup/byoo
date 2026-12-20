# WP5d-U1: the end-to-end prototype of the record command and the reconciliation check

Readout for R-1 / G1 of `work-packages/WP5d-scope-of-work.md`. It feeds the trade study TS-5 (unit U3). The
numbers are measured by `run.py` and written to `results.md` by `bash spikes/wp5d/run_all.sh` (about 2 minutes
on an idle machine; the script exits non-zero if any `ask(...)` assert fails). Throwaway code: `proto.py` is
the prototype, `run.py` the asserts and demonstrations; nothing is imported by a package. `spikes/wp2b/nary.py`
and `convert.py` were not needed: the prototype writes records with its own small writer (the writer is one of
the things TS-5 compares), and reads X_D through SCAT's `read_vault` and `rdf.build`.

Sample: a scratch copy of `packages/scat-tools/research/node-pages/vault` (3 sub-vaults, 71 + 71 + 68 pages,
all with a `status`), committed in a scratch git repository so that `git diff` can show page changes.
Layouts and the command are tried on that copy; the two-clone trials use the `required` sub-vault (71 pages, a
store of 67 records after `init`).

## What was built

- `proto.py`: five record kinds (StatusChange, SignOff, Participation, Waiver, Rename) with the common fields;
  an id of 16 hex digits of sha256 over the canonical content, actor and time; a writer of Turtle in three forms
  (rdflib's serializer, one multi-line block per record, one line per record; the line form is still valid
  Turtle); eight layouts; a `Store` (append, load, init); `check`; a `StatePort`-shaped `Port`; a CLI.
- Eight layouts: `rdflib-single`, `blocks-single-sorted`, `lines-single-sorted` (one canonical file rewritten
  sorted on append, default git merge); `lines-append-union`, `blocks-append-union` (one file appended at the
  end, `.gitattributes` `merge=union`); `file-per-record`; `ant-date-target` (ant-rdf's layout as it is: one
  file per date and target, blocks appended); `ant-date-target-union` (the same with `merge=union`).
- The demo default layout is `blocks-single-sorted`. It is not a recommendation (it merges worst; see below).

## The answers to the open questions of R-1

Each is an assert in `run.py` (the Q-numbers are those of `results.md`).

1. **Joining a subject's name to the export (Q1a to Q1c).** A subject is the page name (file stem). The export
   names a page `<base><type>/<name>`; the join takes the part after `<base><type>/`. Names are unique inside a
   vault, so the join is per vault (per store), never global: 68 names occur in all three sub-vaults. 204 of the
   210 pages join; the 6 that do not are `contributor` pages, which the export does not write as nodes, so a
   record about a contributor has no node in X_D (a gap TS-5 and U7 should know: part (c)'s subjects must be
   of exported types, or the export must grow). A join in SPARQL over export plus store ("pages at status done
   that have a waiver") returns the expected pages, the same in both load orders.
2. **Actor and time (Q2d).** Order: flag, `BYOO_ACTOR`, `git config user.name <user.email>`, the OS user. The
   source is stored on the record (`via`). It must be part of the id: a record that differed only in its
   source would otherwise be one id with two byte sequences (a collision the reader reports). The time is the
   machine clock in UTC to the second, injectable by flag or `BYOO_NOW`. "Required actor missing" cannot arise
   in the prototype (the OS user always resolves); the refusal is not exercised.
3. **Record before or after the page (Q4a, Q4b).** After: page first, then the record. A failure of the second
   write is flagged by the same single finding either way, and re-running the command repairs both. The
   difference is in the store: after a record-first failure the append-only store holds a status change the page
   never had (a false claim that cannot be removed); after a page-first failure the store is only behind the
   page, the same state as a hand edit, so no extra finding kind is needed. The default of the scope is
   confirmed. Two prototype choices follow from it: the command takes `from` from the head of the history
   (what the store believes) and falls back to the page's status for a subject with no record, and it appends
   nothing when the head already says the target status (it writes the page only).
4. **What a rename does to records (Q4d, Q4e).** A rename of a page file alone gives two findings: the old
   name's records have no page (orphan) and the new page has a non-initial status with no record. One Rename
   record clears both; earlier records are not rewritten; the status of the new name reads from the old
   history, and a later status change follows the old head. Renames are applied in (time, id) order to an alias
   table, so a rename back and forth terminates. A merge differs: if the absorbed page's records followed the
   survivor, the survivor would have two heads and a fork; so a `how=merge` Rename retires the absorbed name
   (its records stay as history, not an orphan) and the survivor reads from its own history only. This needs
   a stated rule in the contract: "merge does not carry status history".
5. **The record id (Q5a).** Byte-identical records from two clones are one record, in all eight layouts (git
   takes an identical change made on both sides once, and the reader drops a same-id same-bytes repeat). The
   same content at another second, by another actor or with another `via` is another id. Two appends by one
   actor within one second are one record, as OD4 states.

Reconciliation (Q3a to Q3j): clean after `init`; silent and exit 0 with no store; a hand edit of `status` is one
finding `unrecorded-status` naming the page, with two fix options as data; the command run after the hand edit
appends one record and leaves the page (already edited), which clears it; a non-initial page with no record, a
record whose page is gone (`orphan-record`), and a fork (naming both records) are each reported; the port
raises `ForkError` on a fork; a status change that lists both heads in `after` clears it; `check --since` on an
earlier copy reports a removed record, and a record edited in place no longer hashes to its id (`altered-record`). `init` rewrites no page (empty `git diff` on the pages), is idempotent,
and makes one store per `scat.toml`; the status command changes exactly one line of one page.

## Layout measurements (for TS-5)

Two fresh real git clones per trial, each appending and committing, merged with plain `git merge` (plus the
committed `.gitattributes` where the layout has one); 10 trials per cell, seeded; the table is section 6 of
`results.md`. S1 = different subjects; S2 = the same subject from the same head (a fork); S3 = a byte-identical
record in both.

| layout | S1 conflicts | S2 conflicts | S3 conflicts | git setting needed | other |
|---|---|---|---|---|---|
| `rdflib-single` | 8/10 | 0/10 | 0/10 | none | rdflib sorts by id, so a clean merge is luck of position |
| `blocks-single-sorted` | 10/10 | 10/10 | 0/10 | none | both clones insert at the end |
| `lines-single-sorted` | 10/10 | 10/10 | 0/10 | none | same |
| `lines-append-union` | 0 | 0 | 0 | `merge=union` on the file | merged bytes depend on merge direction (records equal) |
| `blocks-append-union` | 0 | 0 | 0 | `merge=union` on the file | same |
| `file-per-record` | 0 | 0 | 0 | none | 68 files at 66 records; bytes identical either way |
| `ant-date-target` | 0 | 10/10 | 0/10 | none | the fork case conflicts textually (R-5 says it must merge) |
| `ant-date-target-union` | 0 | 0 | 0 | `merge=union` on the files | merged bytes depend on direction |

Every clean merge kept every record, had no duplicate id and (S2) gave exactly one fork finding naming both
records. A repeated merge was a no-op everywhere. End to end (Q6h, with `file-per-record`): two clones setting the
same page to different statuses conflict on the page's `status:` line, whichever layout holds the records (that
is git on the pages); the same status in both merges the pages and leaves a fork of two heads with the same `to`
(the finding carries `same_to` as data).

Sizes and times (recorded, not gated, from `results.md`): the store of 67 records is 11 to 13 KB in one file and
about 20 KB in 68 files. Appending to a sorted single file costs a read and rewrite of the file (about 8 ms at 66
records, about 150 to 250 ms at 1000); an append layout writes one line (below 1 ms). Loading 1000 records takes
0.11 to 0.35 s (the per-file layouts are slowest). `check` on the 71-page vault takes 0.03 s.

What the measurements say, without choosing: the rewritten sorted single file fails R-5 under default git
merge because both clones insert at the end of the sort; the three ways that satisfy R-5 without manual edits
are union merge on appended files (a committed setting; order after merge depends on direction, which no
reader sees because reads sort), one file per record (no setting; most files), and union merge on ant-rdf's
layout (the unmodified ant-rdf layout does not). A custom merge driver that sorts was not built (the stock union
driver was), so "single sorted file plus a sorting driver" is unmeasured.

## Flags for TS-5 and for the build

- Contributor pages (6 of 210) have no node in the export, so records about them do not join to X_D.
- `via` (the actor's source) must be inside the id, or dropped; otherwise two bytes under one id is possible.
- Merge needs a contract sentence (status history is not carried to the survivor); rename needs none.
- The time is read from the clock of the person who appends; renames are applied in (time, id) order, so
  clock skew between clones can change how two concurrent renames resolve. Not measured.
- rdflib normalises a typed `xsd:dateTime` it reads (`...Z` comes back `...+00:00`), so a reader that recomputes
  an id from re-parsed values gets another string than the writer hashed. The prototype maps it back; the build
  should either do the same or write `at` as a plain string (TS-5 serialisation criterion). Found by Q3k.
- A store with no records has no tracked file in the per-record layouts (an empty directory is not in git), so
  the prototype writes `.byoo/layout` as a marker; `init` on the single-file layouts writes the header file.
- Fork means two or more heads. Two heads with the same `to` are a fork too in the prototype (reported with
  `same_to`); a rule that does not report them is a design choice for U4.

## Not measured

See the last section of `results.md` (page conflicts varied, a real concurrent session, rebase workflows, more
than two clones, the ANT pairing, roles, non-ASCII names, more than 1000 records, a sorting merge driver).
A hand-edited record is reported by the check on the store alone (`altered-record`: the content no longer
hashes to its id, Q3k); `check --since` reports a removed record (Q3j).

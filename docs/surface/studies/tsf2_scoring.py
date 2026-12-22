"""Scoring script of the TS-F2 study (shared store, WP6f U0): tsf2-shared-store.md.

Run from the repository root: uv run python docs/surface/studies/tsf2_scoring.py [--check | --write]
It imports WP2's tradelib (docs/trade-studies/tradelib.py) unedited, by path (WP6f default 2).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "trade-studies"))

import tradelib

STUDY = tradelib.make_study(
    criteria=[
        ("C1", "Concurrent writers refused on one shared state version", 0.20),
        ("C2", "IF-5 operations: whole-or-nothing replacement across X_D and X_P", 0.10),
        ("C3", "Snapshot, return and pairing versions", 0.10),
        ("C4", "Append-only waivers and signatures; attributable writes", 0.10),
        ("C5", "Holds SCAT's pages and ANT's Turtle as they are", 0.12),
        ("C6", "Outside changes detectable", 0.08),
        ("C7", "Runs in the disposable environment", 0.08),
        ("C8", "Fit to RDF as the canonical model", 0.06),
        ("C9", "Stability and licence", 0.06),
        ("C10", "Reuse before build, and reversibility", 0.05),
        ("C11", "Operating burden when hosted", 0.05),
    ],
    alternatives=[
        ("A", "Records store and files in git, as is"),
        ("B", "Git store with a shared version ref"),
        ("C", "RDF quad store (Jena Fuseki, TDB2)"),
        ("D", "SQL store (PostgreSQL)"),
        ("E", "Flexo MMS"),
        ("F", "Versioned SQL store (Dolt)"),
        ("G", "S3-compatible object store"),
    ],
    scores={
        "A": [
            (
                2,
                "the step refuses a stale trial inside one process only: the version is computed in memory, the version read and the replacement hold no lock, and two processes would number Landed records alike",
            ),
            (
                2,
                "X_P lands all or none (append_together), but RecordsTrialPort keeps X_D and the stage in memory, so nothing persists them and a restart loses them",
            ),
            (
                2,
                "git can hold a commit or tag by hand, but nothing in the store makes a snapshot, returns to one or records the pairing version",
            ),
            (
                5,
                "one file per record, verified on every append, actor, role and time in each record, removals found by check_since (records-store.md)",
            ),
            (
                3,
                "pages and Turtle sit in the repository as files, byte for byte, but no generic port writes X_D to them (only SCAT's own adapter writes pages)",
            ),
            (
                3,
                "an altered record stops every append and check_since finds removals; a hand edit of X_D is seen only where a pairing reconciles it (SCAT-RECORDS)",
            ),
            (5, "git and files inside the uv environment; nothing to start, no account"),
            (
                4,
                "the records are Turtle read by rdflib and ANT's X_D is Turtle; SCAT's pages are not RDF and their graph is a one-way export",
            ),
            (
                4,
                "git 2.98.0 (GPL-2.0, universal) and rdflib 7.6.0 (BSD-3-Clause); the records store is our own, tested, unreleased",
            ),
            (5, "used as it is, behind the trial port; nothing new to undo"),
            (
                2,
                "one instance with a persistent disk and a pushed backup, but X_D lives in memory, so a restart or redeploy loses state",
            ),
        ],
        "B": [
            (
                4,
                "state version = the commit id of one ref, moved by git update-ref with the old value under its ref lock; it holds only if each landing builds its tree off the shared working directory (hash-object, mktree, commit-tree), else the read-modify-write moves to the working tree; lock contention gives a safe spurious refusal to retry; not measured",
            ),
            (
                4,
                "one commit holds X_D, X_P and the stage, so the ref moves whole or not at all (PH-16 trivially); the trial copy is a tree in memory; the commit-on-land layer is unbuilt: an off-tree tree writer over the records store, a few hundred lines with tests (U5)",
            ),
            (
                5,
                "a snapshot is a tag on a commit, a return is a new commit carrying the tagged tree (history stays append-only), the pairing version is a file in the tree: git's own means, wired by an unbuilt layer (tag, read and re-commit a tree; U6)",
            ),
            (
                5,
                "the records store as in A, plus commit authorship and an append-only ref history when rewriting the ref is refused",
            ),
            (
                5,
                "pages stay canonical files (D-6 option iv-a) and ANT's Turtle stays files, byte for byte, with git diffs a reviewer can read",
            ),
            (
                4,
                "a commit the service did not make, a moved ref or a dirty tree is seen at the next read; altered records are refused as in A",
            ),
            (
                5,
                "git and files inside the uv environment; the test service and its clients need nothing else",
            ),
            (4, "as A: Turtle records and Turtle X_D read by rdflib; SCAT's pages are not RDF"),
            (
                4,
                "git and rdflib as in A; the version-ref layer is ours to maintain",
            ),
            (
                3,
                "a build (commit on land, version ref, snapshot, return) over reused parts; replaceable behind the trial port",
            ),
            (
                3,
                "one writer instance with a persistent disk and a push to a remote as backup; no database to run; more writer instances need a shared disk",
            ),
        ],
        "C": [
            (
                3,
                "serializable transactions with a single writer; a conditional SPARQL update on a version triple is atomic per request, but the protocol does not say whether it matched, so the layer must read again",
            ),
            (
                4,
                "one update request is one transaction, so X_D and X_P in named graphs change together",
            ),
            (
                3,
                "no versions of its own; a snapshot is a copy of the graphs (SPARQL COPY) or a dataset backup, a full copy each time",
            ),
            (
                2,
                "any client with update rights can delete a waiver triple; append-only and attribution are our discipline plus our own hashes",
            ),
            (
                2,
                "ANT's Turtle loads as it is; SCAT's pages are not RDF, so they would be opaque literals or converted, which D-6 option iv-a refused",
            ),
            (
                2,
                "a change through the SPARQL endpoint leaves no trace of its own; detection needs our hash over the graphs at each read",
            ),
            (
                3,
                "no account, but a Java 21 runtime or a container outside the uv environment",
            ),
            (5, "a quad store: RDF, named graphs and SPARQL natively"),
            (5, "Apache top-level project, 6.4.0 on 2026-12-12, Apache-2.0, large user base"),
            (
                3,
                "reused as it is as a server; the port, the conditional write and the snapshots are ours; data leaves as N-Quads",
            ),
            (
                2,
                "a second service to run beside the surface: a JVM, its disk, memory, backups, upgrades and endpoint access control",
            ),
        ],
        "D": [
            (
                5,
                "a version row updated in a serializable or row-locked transaction: the second writer gets a serialization failure (40001) or no row, from any number of service instances",
            ),
            (
                5,
                "transactions over every table: X_D, X_P and the trajectory land together or not at all",
            ),
            (
                2,
                "no versions of its own; snapshot tables or history rows and the return are built beside it",
            ),
            (
                3,
                "insert-only grants or triggers can keep waivers append-only and columns hold actor, role and time; built, but by the store's own means",
            ),
            (
                2,
                "pages and Turtle become text in rows; their file form and git review are lost and a per-record diff is our code",
            ),
            (
                3,
                "any holder of write credentials can change rows; grants narrow it and an audit trigger can record it",
            ),
            (
                3,
                "needs a PostgreSQL server binary or a container, no account; SQLite in the standard library is a different engine as a stand-in (UC-4)",
            ),
            (2, "triples as rows or Turtle as text; no SPARQL"),
            (
                5,
                "PostgreSQL 19.0 on 2026-11-19, the PostgreSQL licence (OSI), a very large user base",
            ),
            (
                3,
                "a reused database, with the schema, the port and the snapshots ours; leaves by a dump",
            ),
            (
                4,
                "managed SQL databases with provider backups are offered widely; still a second service, credentials and a standing charge",
            ),
        ],
        "E": [
            (
                4,
                "ETags per branch: the model commit route asserts the branch etag precondition and a mismatch is 412; a live branch mutex answers 409 to a concurrent commit (its source and CommitMutexTest); not run here",
            ),
            (
                3,
                "a commit is one update of a branch's model, so X_D and X_P in one repository change together; the mapping of the trial copy to a scratch or branch is ours",
            ),
            (
                5,
                "commits, branches and locks (immutable named refs to commits) with snapshots, natively; the pairing version can be a lock",
            ),
            (
                4,
                "commits keep history and the authenticated author; waivers and signatures are triples in commits",
            ),
            (
                2,
                "RDF only: ANT's Turtle fits, SCAT's pages need conversion or opaque literals, which D-6 option iv-a refused",
            ),
            (
                4,
                "every change goes through the service's authenticated API as a commit; the quad store beneath is reachable by its operator only",
            ),
            (
                2,
                "no account, but a quad store, an object store, a store service, the Kotlin service and an auth service, with an init file generated by Node",
            ),
            (5, "RDF in a SPARQL quad store, versioned: byoo's canonical model natively"),
            (
                2,
                "v0.2.2 on 2026-01-28, Apache-2.0, commits on 2026-12-13, 6 stars; its README says it is still under development",
            ),
            (
                3,
                "reused as it is as a service; the port maps onto its API; leaving costs an export of commits",
            ),
            (
                1,
                "a multi-service stack with JWT configuration and no managed offering found; the heaviest to run",
            ),
        ],
        "F": [
            (
                4,
                "two transactions writing the same row: one commits and the other is rolled back (Dolt docs), so a version row refuses the second writer; read-committed isolation otherwise",
            ),
            (4, "SQL transactions over every table; a commit records the whole working set"),
            (
                5,
                "commits, tags, branches and reset to a commit natively; a return is a new commit",
            ),
            (
                4,
                "commits carry an explicit author and keep history; append-only waivers are rows we must not update",
            ),
            (2, "pages and Turtle become text in rows, as in D"),
            (
                4,
                "dolt diff between commits and the working-set status show any change made outside",
            ),
            (3, "a single Go binary or a container, no account; not in the uv environment"),
            (2, "rows, no RDF or SPARQL"),
            (
                4,
                "v2.8.6 on 2026-12-19, Apache-2.0, 25,177 stars; one vendor behind it",
            ),
            (3, "a reused server; schema and port ours; leaves by a SQL dump"),
            (
                3,
                "a second service with a persistent disk, or its vendor's hosting; backup by push to a Dolt remote",
            ),
        ],
        "G": [
            (
                4,
                "a conditional PUT with If-Match on one head object: the second writer gets 412 Precondition Failed (AWS docs); support differs among S3-compatible servers",
            ),
            (
                3,
                "no transaction across objects: a landing writes content-addressed objects, then swaps the head conditionally; built",
            ),
            (
                4,
                "bucket versioning keeps earlier objects and content-addressed objects make a snapshot a kept head; the return is a new head",
            ),
            (
                3,
                "object lock (write once) where the provider has it; attribution sits in our records, not the store",
            ),
            (4, "pages and Turtle as objects, byte for byte; no git review"),
            (
                3,
                "any holder of bucket credentials can write; versioning shows it and head hashes detect it",
            ),
            (
                2,
                "needs a local S3-compatible server: MinIO's repository is archived, and If-Match in the others was not verified",
            ),
            (3, "Turtle as bytes, readable by rdflib; no query in the store"),
            (
                3,
                "the S3 API is a de facto standard with many providers, but the local server is the weak part",
            ),
            (3, "a reused API; the head object, the conditional swap and snapshots are ours"),
            (
                5,
                "a managed bucket needs no server: credentials, versioning and lifecycle settings, charged by use",
            ),
        ],
    },
)

if __name__ == "__main__":
    sys.exit(tradelib.run_cli(STUDY, "tsf2-shared-store.md", uncertain=("B", "C1", [2, 3, 4, 5])))

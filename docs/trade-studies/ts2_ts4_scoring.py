"""Scoring script of the TS-2 with TS-4 study (mission D-6), WP2 D-2.

Two stages in one script (WP2 default 11): TS-2 (the canonical store) is scored first and its tables
sit in the study between the marks `scores`, `result` and `robustness`; TS-4 (where process state
lives) is scored second, under the leading TS-2 alternative, with its tables between the marks
`ts4-scores`, `ts4-result`, `ts4-robustness`, and the effect of each runner-up TS-2 alternative on the
TS-4 result between `ts4-conditional`.

Run: PYTHONPATH=docs/trade-studies uv run python docs/trade-studies/ts2_ts4_scoring.py [--check | --write]
No argument prints every block. Standard library only (tradelib.py is beside this file).
"""

import sys
from pathlib import Path

import tradelib

STUDY_FILE = "ts2-ts4-canonical-store-and-process-state.md"

# ---------------------------------------------------------------- stage 1: TS-2, the canonical store

TS2 = tradelib.make_study(
    criteria=[
        ("C1", "Fit to SCAT behaviour", 0.13),
        ("C2", "Fit to ANT needs", 0.14),
        ("C3", "Reuse, stability and maintenance", 0.12),
        ("C4", "Reversibility", 0.10),
        ("C5", "UX", 0.11),
        ("C6", "Performance", 0.06),
        ("C7", "Verifiability", 0.12),
        ("C8", "Traceability", 0.12),
        ("C9", "No hard-wiring of the Markdown vault", 0.10),
    ],
    alternatives=[
        ("A", "Markdown vault with derived graph"),
        ("B", "Deterministic Turtle per scope"),
        ("C", "Quad store, graph per scope"),
        ("D", "Event log with projections"),
        ("E", "Event files in git with projections"),
    ],
    scores={
        "A": [
            (
                5,
                "it is SCAT: hand-edited pages, checks and a derived graph already pass SCAT's suite",
            ),
            (
                2,
                "one vault is one graph, no scope partition (G-3), no n-ary record, writers not held outside the tool (G-11)",
            ),
            (
                2,
                "our own tool: no release, no licence file, no adopter beyond us, though maintained",
            ),
            (
                4,
                "Markdown pages are plain text any tool reads, and the derived graph is rebuilt from them",
            ),
            (
                5,
                "authors edit pages in an ordinary editor and read them in Obsidian, which SCAT's users do today",
            ),
            (
                2,
                "the server reads the whole vault afresh on each call and rebuilds the graph in memory",
            ),
            (
                3,
                "checks run on every read, but the derived graph is written only on request and is not diffed in CI",
            ),
            (
                3,
                "git history and a set_by field, and an attributed_to on each narrative, but a hand edit leaves no event",
            ),
            (
                1,
                "it is the vault: every reader and every check is written against pages, frontmatter and links",
            ),
        ],
        "B": [
            (
                3,
                "SCAT already exports its records as Turtle (rdf.py), so a mapping exists, but hand editing of pages is lost",
            ),
            (
                4,
                "it is ANT's own store: a file set per case and perspective, waivers as records; named graphs still deferred in ADR-0001",
            ),
            (
                3,
                "rdflib is mature and widely used, but ant-rdf has no release and one author, and a split licence set",
            ),
            (4, "standard RDF text that any store loads, so leaving costs a loader, not a rewrite"),
            (
                3,
                "diffs of sorted Turtle are reviewable and briefs are compiled to Markdown, but authoring is by the CLI only",
            ),
            (
                3,
                "rdflib parses all files into memory on each run, which is fine at case size and slow at large size",
            ),
            (
                5,
                "byte-identical output for the same model, enforced in CI by a diff of regenerated artefacts",
            ),
            (
                3,
                "every change is a commit of a readable diff and a waiver names who waived it, but writes are not events",
            ),
            (
                4,
                "records are RDF files per scope, not pages: nothing in it is the vault, though it fixes a file layout",
            ),
        ],
        "C": [
            (
                3,
                "the same SCAT-to-RDF mapping loads into quads, but hand editing and the Markdown surface need an import loop",
            ),
            (
                5,
                "a graph per scope is native, which is the target ADR-0001 names, and SPARQL reads across scopes",
            ),
            (
                4,
                "pyoxigraph is released, dual licensed, maintained and widely downloaded, but still pre-1.0",
            ),
            (
                3,
                "a documented dump to N-Quads or TriG gives a way out, but data sit in an engine directory",
            ),
            (2, "no file a person can open or review: every read and edit goes through tooling"),
            (
                4,
                "an indexed on-disk store with transactional loads, though its own README says evaluation is not yet optimised",
            ),
            (
                3,
                "the dump is deterministic only if made so, and a binary directory cannot be diffed or merged in git",
            ),
            (
                2,
                "the store keeps current quads and no history, so attribution and trajectory need a second record",
            ),
            (
                4,
                "the base would speak quads and graphs, with no file or page layout in its interface",
            ),
        ],
        "D": [
            (
                2,
                "SCAT's edit-by-hand practice has no analogue: every change would be a command that emits an event",
            ),
            (
                3,
                "scope can be part of the stream, but no ANT practice is evented and the harness rule on writers is still ours",
            ),
            (
                4,
                "the eventsourcing library is released often, BSD-3 licensed and downloaded, but a v10 beta is in train",
            ),
            (
                2,
                "events, aggregates and upcasting are library shapes, so leaving means replaying into a new model",
            ),
            (2, "people see projections, not the record, and review needs a view built for it"),
            (4, "a materialised projection with snapshots reads fast, and writes are appends"),
            (
                4,
                "replay from the log must give the same state, which is a test one can run, but the log is a database",
            ),
            (
                5,
                "every write is an attributable event with an actor and a position, which is review K5 stated directly",
            ),
            (
                4,
                "the base would speak events and projections, with no vault layout in its interface",
            ),
        ],
        "E": [
            (2, "as D: SCAT's hand editing becomes commands that write event files"),
            (
                4,
                "one event file per write carries scope, actor and justification, and merges as plain files; no ANT practice uses it yet",
            ),
            (
                3,
                "built by us from git and rdflib: stable parts, but our code to own and no user base",
            ),
            (
                3,
                "events are small text files in git, so leaving costs a reader, and the projection code is ours to rewrite",
            ),
            (
                2,
                "diffs of event files are legible, but a person reads state only through a projection we must also build",
            ),
            (
                3,
                "the projection is rebuilt from files on each run unless cached, which is more code",
            ),
            (
                4,
                "the projection is a pure function of the files, so it can be diffed against the committed form",
            ),
            (
                5,
                "one file per event, in git, signable, and every write is attributable by construction",
            ),
            (4, "the base would speak events and projections, with git only as a transport"),
        ],
    },
)
TS2_UNCERTAIN = ("B", "C2", [3, 4, 5])

# ---------------------------------------------------------------- stage 2: TS-4, where process state lives
# Scored under the leading TS-2 alternative (B). The alternatives are the primary home of the current
# process state; any of them may also keep S (version-control history) as an audit trail.

TS4 = tradelib.make_study(
    criteria=[
        ("D1", "Independence of the process factor X_P", 0.18),
        ("D2", "Fit to SCAT behaviour", 0.14),
        ("D3", "Fit to ANT needs", 0.14),
        ("D4", "Attributable writes and signatures", 0.16),
        ("D5", "Two clones moving a stage", 0.12),
        ("D6", "Reuse and stability", 0.08),
        ("D7", "Reversibility", 0.08),
        ("D8", "Readability for a coupling check", 0.10),
    ],
    alternatives=[
        ("P", "Separate file"),
        ("Q", "Fields in the record"),
        ("R", "Records in the store"),
        ("S", "Version-control history"),
    ],
    scores={
        "P": [
            (
                5,
                "stage, statuses and signatures sit in their own file, a factor apart from every domain record",
            ),
            (
                3,
                "stage is already a separate file in SCAT, but page statuses would leave their pages, a migration",
            ),
            (
                3,
                "waivers and confirmations fit as entries, but an append-only file per date and target is what ANT does and that is a record",
            ),
            (2, "one set_by value is overwritten at each move, so the trail is only in history"),
            (
                3,
                "the spike shows a loud merge conflict when both clones move the stage, which a person resolves",
            ),
            (
                4,
                "TOML or Turtle with the standard library, and SCAT's lifecycle.toml is the worked example",
            ),
            (4, "a small file, so moving its content elsewhere is cheap"),
            (
                3,
                "the coupling check reads two sources, records and the process file, behind one interface",
            ),
        ],
        "Q": [
            (
                1,
                "status sits in the domain record, which is the mixing of X_D and X_P that OD-8 undoes (X-38)",
            ),
            (
                4,
                "it is how SCAT keeps statuses; the stage would need a project record instead of lifecycle.toml",
            ),
            (
                2,
                "a waiver as a field of the finding's target is overwritable, not append-only, and mixes the factors",
            ),
            (
                2,
                "a status field holds a value, not who set it or why, so history must carry attribution",
            ),
            (
                3,
                "two clones changing the same page conflict loudly; changes to different pages merge clean",
            ),
            (4, "nothing new: frontmatter or Turtle fields that exist today"),
            (2, "status is spread over every record, so moving it out means rewriting all of them"),
            (5, "a coupling check reads the status beside the fields it governs, in one source"),
        ],
        "R": [
            (
                4,
                "process records in a graph or file of their own, so the factors stay apart if the pairing keeps them so",
            ),
            (
                3,
                "the stage and statuses become records, and the oracle's behaviour is reproducible after a migration",
            ),
            (
                5,
                "it is ANT's own form: a waiver is an append-only record with its author, justification and expiry",
            ),
            (
                4,
                "each move is a record naming actor, time and reason, but a signature needs more than a name",
            ),
            (
                3,
                "either a conflict on the stage triple, or a clean merge with a fork that a check must detect (spike)",
            ),
            (3, "needs our process record types on top of the store the study chose"),
            (3, "records are data in the store, so they move with it, but the vocabulary is ours"),
            (
                3,
                "a join across the process records and the domain records, in one store but two graphs",
            ),
        ],
        "S": [
            (4, "state lives outside the data in commits and tags, so the factors cannot mix"),
            (
                2,
                "SCAT reads the stage from a file on each call; reading history on each call is a different mechanism",
            ),
            (3, "who confirmed is in history, but a waiver the engine must read is not a commit"),
            (
                4,
                "an SSH-signed commit by a listed key verifies and others do not (spike), but it attests a commit, not a move",
            ),
            (
                2,
                "git merges two divergent commits without knowing they are two moves from one stage",
            ),
            (5, "git is released, licensed, maintained and ubiquitous, and signing is documented"),
            (2, "state derived from history cannot be rewritten without rewriting history"),
            (1, "a check would walk history to learn a status"),
        ],
    },
)
TS4_UNCERTAIN = ("R", "D5", [2, 3, 4])

# The effect of a TS-2 runner-up on the TS-4 scores: only the cells that change, with their new reasons.
TS4_CONDITIONAL = {
    "E": [
        (
            "R",
            "D4",
            5,
            "each move is an event file naming actor, time and reason, signable in git",
        ),
        (
            "R",
            "D5",
            4,
            "event files never conflict as text, and the projection detects a fork (spike)",
        ),
    ],
    "C": [
        (
            "R",
            "D5",
            1,
            "a binary store directory cannot be merged by git, so two clones cannot both move the stage (spike)",
        ),
        ("R", "D8", 4, "one store, a graph for each factor, read by one query"),
        (
            "R",
            "D7",
            2,
            "process records would sit in an engine directory, so leaving costs a dump and a load",
        ),
        ("P", "D8", 2, "one source is a store and the other a file, joined in code"),
        (
            "P",
            "D5",
            4,
            "a small text file beside the store merges and conflicts as text, which the store cannot",
        ),
    ],
}


def conditional_study(runner_up):
    scores = {a: list(cells) for a, cells in TS4.scores.items()}
    ids = [c.id for c in TS4.criteria]
    for alt, crit, score, reason in TS4_CONDITIONAL[runner_up]:
        scores[alt][ids.index(crit)] = (score, reason)
    return tradelib.make_study(TS4.criteria, TS4.alternatives, scores)


def render_conditional():
    out = []
    for ru, cells in TS4_CONDITIONAL.items():
        s = conditional_study(ru)
        tradelib.validate(s)
        t = tradelib.totals(s)
        names = {a.id: a.name for a in s.alternatives}
        w = tradelib.winner(s)
        changed = "; ".join(f"{a} on {c} to {n}" for a, c, n, _ in cells)
        out.append(
            f"Under TS-2 alternative {ru} the cells that change are: {changed}. "
            + "Totals: "
            + ", ".join(f"{a.id} {t[a.id]:.2f}" for a in s.alternatives)
            + f". Winner: {w} {names[w]}."
        )
    return "\n\n".join(out)


def blocks():
    b2 = tradelib.build_blocks(TS2, TS2_UNCERTAIN)
    b4 = tradelib.build_blocks(TS4, TS4_UNCERTAIN)
    out = dict(b2)
    out.update({f"ts4-{k}": v for k, v in b4.items()})
    out["ts4-conditional"] = render_conditional()
    return out


def main(argv):
    tradelib.validate(TS2)
    tradelib.validate(TS4)
    bl = blocks()
    if not argv:
        for name, body in bl.items():
            b, e = tradelib.markers(name)
            print(f"{b}\n{body}\n{e}")
        return 0
    path = Path(__file__).resolve().parent / STUDY_FILE
    text = path.read_text()
    if argv == ["--check"]:
        bad = 0
        for name, body in bl.items():
            have = tradelib.extract(text, name)
            if have is None:
                print(f"{STUDY_FILE}: marked lines for {name} not found", file=sys.stderr)
                bad = 1
            elif have != body:
                print(f"{STUDY_FILE}: {name} differs from the script output", file=sys.stderr)
                bad = 1
        if not bad:
            print(f"{STUDY_FILE}: tables equal the script output")
        return bad
    if argv == ["--write"]:
        for name, body in bl.items():
            text = tradelib.splice(text, name, body)
        path.write_text(text)
        print(f"{STUDY_FILE}: tables written")
        return 0
    print("usage: ts2_ts4_scoring.py [--check | --write]", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

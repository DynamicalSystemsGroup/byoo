"""Scoring script of the TS-3 study (serialization), the pair of ts3-serialization.md.

Run with tradelib on the path: uv run python docs/trade-studies/ts3_scoring.py [--check | --write]
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tradelib

STUDY = tradelib.make_study(
    criteria=[
        ("C1", "Fit to SCAT's behaviour", 0.15),
        ("C2", "Fit to ANT's needs", 0.15),
        ("C3", "Determinism and byte round trip", 0.20),
        ("C4", "Diff-ability for review", 0.10),
        ("C5", "Hand-editing and readability", 0.10),
        ("C6", "Reuse, stability and maintenance", 0.15),
        ("C7", "Reversibility", 0.10),
        ("C8", "Carrying X_P beside X_D and a coupling constraint", 0.05),
    ],
    alternatives=[
        ("A", "Frontmatter with Markdown tables"),
        ("B", "Deterministic Turtle"),
        ("C", "JSON-LD 1.1"),
        ("D", "Canonical N-Quads"),
        ("E", "Authoring surface plus canonical exchange form"),
    ],
    scores={
        "A": [
            (5, "SCAT's own page form; the oracle already runs on it"),
            (2, "table rows are binary; n-ary waivers and scopes need new conventions"),
            (
                3,
                "the writer is deterministic (spike M1, M2, M3), but 4 of 4 hand-edited variants are rewritten or refused on first save; lower confidence, since the spike used a surrogate writer, not scat-tools' own",
            ),
            (5, "line oriented; one edited description changes 2 lines (spike M4)"),
            (5, "written to be edited by hand in Obsidian (page-contracts)"),
            (
                3,
                "PyYAML is stable, but scat-tools has a tag (v0.1.0) and no release, no licence file and no user beyond us",
            ),
            (3, "the form is bespoke; leaving it means rewriting the reader and the writer"),
            (
                3,
                "status sits beside the domain fields, so requiredFrom reads in one place, but the format does not keep X_P apart",
            ),
        ],
        "B": [
            (
                2,
                "not SCAT's form and not for hand editing; SCAT's own export is Turtle but unstable with blank nodes",
            ),
            (
                5,
                "ANT's form: per case and perspective files, named records, byte determinism enforced in CI",
            ),
            (
                3,
                "1 distinct output with named records, but with blank nodes the builds and the hash seeds give different bytes (spike M1, M3)",
            ),
            (
                4,
                "2 lines per edit, but with fresh blank nodes every rebuild differs, so a rebuilt file is all noise (spike M1)",
            ),
            (2, "readable to a trained reader; ANT forbids hand edits of Turtle"),
            (
                4,
                "rdflib is released, active, BSD-3 and a pySHACL dependency; ant-rdf has no release",
            ),
            (4, "a W3C standard that any RDF tool reads; leaving it costs a parse and a write"),
            (4, "status is a triple on the record; X_P can sit in its own file or graph"),
        ],
        "C": [
            (2, "not SCAT's form; hand-editable but unfamiliar to its users"),
            (4, "complete for RDF and has named graphs in 1.1, but ANT's tools work on Turtle"),
            (
                2,
                "the spec has no canonical form; output differed across hash seeds even with keys sorted (spike M3)",
            ),
            (
                3,
                "2 lines per edit (spike M4), but 2959 bytes against 1375 for the same model, nested, and unstable across hash seeds (spike M3)",
            ),
            (3, "plain JSON in any editor, but verbose and nested"),
            (4, "rdflib and PyLD are released and active; PyLD has 1,684 dependent repositories"),
            (4, "a W3C Recommendation and plain JSON; leaving it is a parse and a write"),
            (4, "named graphs can hold X_P apart from X_D"),
        ],
        "D": [
            (1, "unreadable to SCAT's users and no part of its behaviour"),
            (
                3,
                "carries every ANT record and gives CI byte stability, but ANT's review artefact needs text a person reads",
            ),
            (5, "1 distinct output in every spike measurement, with and without blank nodes"),
            (
                4,
                "one line per triple and 2 lines per edit, but sorted lines move when names change",
            ),
            (1, "not meant to be read or edited"),
            (
                3,
                "a W3C Recommendation, but PyLD 3.3.0 offers URDNA2015 only; RDFC-1.0 is in an unreleased 4.0.0 that adds an rdflib dependency and breaks the N-Quads interface",
            ),
            (4, "the simplest RDF syntax; leaving it is a parse and a write"),
            (
                3,
                "quads give a graph per scope or per factor, with no support for a field's required status",
            ),
        ],
        "E": [
            (4, "SCAT's pages stay as they are; only an adapter to the exchange form is added"),
            (
                3,
                "ANT's records go out canonically, but a waiver or a scope is authored as its own page with frontmatter and list fields, a convention E must add as A would",
            ),
            (
                4,
                "the exchange form is byte-stable (spike, D); pages are normalised on first save as in A",
            ),
            (
                4,
                "pages diff as lines; the canonical form diffs as one line per triple; two forms to review",
            ),
            (5, "people edit the page form; the exchange form is never edited"),
            (
                2,
                "two forms and our own adapter to maintain, on top of A's marks (no licence) and D's PyLD limit",
            ),
            (3, "either half can be dropped alone, but the adapter binds them"),
            (3, "status stays a frontmatter field; the exchange form carries X_P as its own graph"),
        ],
    },
)

UNCERTAIN = ("E", "C6", [1, 2, 3])
MORE_CELLS = [
    ("E", "C2", [2, 3, 4]),
    ("E", "C3", [3, 4, 5]),
    ("E", "C4", [3, 4, 5]),
    ("A", "C1", [3, 4, 5]),
    ("B", "C3", [2, 3, 4, 5]),
]


def extra_sweeps(study):
    """The cells varied beside the primary uncertain cell, as Markdown."""
    names = {a.id: a.name for a in study.alternatives}
    out = []
    for alt_id, crit_id, values in MORE_CELLS:
        crit = next(c for c in study.criteria if c.id == crit_id)
        head = ["Score"] + [f"{a.id} {a.name}" for a in study.alternatives] + ["Winner"]
        out += [
            "",
            f"Also varied: {alt_id} {names[alt_id]} on {crit.id} {crit.name}, "
            + f"over {min(values)} to {max(values)}:",
            "",
            "| " + " | ".join(head) + " |",
            "|" + "---|" * len(head),
        ]
        for v, t, win in tradelib.cell_variation(study, alt_id, crit_id, values):
            row = [str(v)] + [f"{t[a.id]:.2f}" for a in study.alternatives] + [win]
            out.append("| " + " | ".join(row) + " |")
    return "\n".join(out)


def main(argv):
    """Like tradelib.run_cli, with the extra sweeps appended to the robustness block."""
    try:
        tradelib.validate(STUDY)
    except tradelib.ValidationError as e:
        print(f"invalid study: {e}", file=sys.stderr)
        return 1
    blocks = tradelib.build_blocks(STUDY, UNCERTAIN)
    blocks["robustness"] += "\n" + extra_sweeps(STUDY)
    path = Path(__file__).resolve().parent / "ts3-serialization.md"
    if not argv:
        for name in tradelib.BLOCKS:
            b, e = tradelib.markers(name)
            print(f"{b}\n{blocks[name]}\n{e}")
        return 0
    text = path.read_text()
    if argv == ["--check"]:
        bad = 0
        for name in tradelib.BLOCKS:
            have = tradelib.extract(text, name)
            if have != blocks[name]:
                print(f"{path.name}: {name} differs from the script output", file=sys.stderr)
                bad = 1
        if not bad:
            print(f"{path.name}: tables equal the script output")
        return bad
    if argv == ["--write"]:
        for name in tradelib.BLOCKS:
            text = tradelib.splice(text, name, blocks[name])
        path.write_text(text)
        print(f"{path.name}: tables written")
        return 0
    print("usage: ts3_scoring.py [--check | --write]", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

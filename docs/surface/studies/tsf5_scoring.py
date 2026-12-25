"""Scoring script of the TS-F5 study (the export forms), WP6f D-1: tsf5-export-forms.md.

Two stages in one script, as TS-2 with TS-4 and TS-5 are. (a) How the two required forms, Turtle and
Markdown, are made: its tables sit in the study between the marks `scores`, `result` and `robustness`.
(b) Whether a further form carries X_P in standard evidence vocabularies, scored under the leading
alternative of (a): its tables sit between `tsf5b-scores`, `tsf5b-result` and `tsf5b-robustness`.

The form is WP2's (docs/trade-studies/README.md): tradelib.py is imported from docs/trade-studies, unedited
(WP6f default 2).

Run: uv run python docs/surface/studies/tsf5_scoring.py [--check | --write]
No argument prints every block. Standard library only.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "trade-studies"))
import tradelib

STUDY_FILE = "tsf5-export-forms.md"

# ------------------------------------------------- stage (a): how the required forms are made

WRITERS = tradelib.make_study(
    criteria=[
        ("C1", "Agreement with state and trajectory (UC-27)", 0.18),
        ("C2", "Provenance per landing (UC-1c)", 0.12),
        ("C3", "Readable with only the product (UC-13)", 0.15),
        ("C4", "Byte-repeatable with a manifest", 0.14),
        ("C5", "Kept current as actions land", 0.10),
        ("C6", "Holds no process content", 0.15),
        ("C7", "Reuse of existing serialisers", 0.10),
        ("C8", "Dependency weight and reversibility", 0.06),
    ],
    alternatives=[
        ("W1", "rdflib Turtle and our own Markdown writer"),
        ("W2", "rdflib Turtle and Jinja2 Markdown templates"),
        ("W3", "The pairings' own renderers as they are"),
    ],
    scores={
        "W1": [
            (
                4,
                "both forms are written from one read of the records at one stated version, so agreement holds by construction; the Markdown writer is not built",
            ),
            (
                4,
                "the records already carry actor, role, time and the justification or signature (PC-23, PC-26, MX-9); the writer lists them per entry; not built",
            ),
            (
                4,
                "the Markdown can be laid out for UC-13: status, findings standing or waived, origin, per entry; not built",
            ),
            (
                5,
                "rdflib's Turtle is the serialiser TS-5 decided (W1), byte-identical on write, read and re-write under the lock; our writer sorts by id; fingerprints by hashlib",
            ),
            (
                4,
                "a build after each landing into a fresh folder, swapped in whole, so a failed build leaves the last product (R-16); not built",
            ),
            (
                5,
                "written over the base's generic record kinds, with every name read from the pairing's declarations; no pairing word in the writer",
            ),
            (
                4,
                "reuses the decided Turtle serialiser; the Markdown writer is ours, a few hundred lines",
            ),
            (5, "no new dependency; either half can be replaced alone"),
        ],
        "W2": [
            (4, "as W1: one read, two renderings"),
            (4, "as W1"),
            (4, "as W1, with the layout in templates apart from the code"),
            (
                4,
                "deterministic on sorted input, but the templates' whitespace is one more thing whose bytes must be checked",
            ),
            (4, "as W1"),
            (
                4,
                "generic templates hold no pairing word, but a template per pairing would be process content, and templates invite one",
            ),
            (
                3,
                "Jinja2 is BSD-3, in the lock already (3.1.6) and its repository active on 2026-12-20, but its last release was 2025-03-05, past WP2's 12-month threshold",
            ),
            (
                4,
                "Jinja2 and MarkupSafe, both already in the lock; the templates bind the layout to the engine",
            ),
        ],
        "W3": [
            (
                2,
                "SCAT's export and report read the vault, and ANT's wiki reads ant-rdf's graph, not byoo's records at a state version; neither states one",
            ),
            (
                1,
                "SCAT's report leaves who wrote what to the repository's history by design; ANT's wiki was not found to carry the trajectory",
            ),
            (4, "built for their own readers: SCAT's edge tables and ANT's hyperlinked wiki"),
            (
                3,
                "SCAT's export rewrites a file only when its content differs, so a repeat changes nothing; no manifest in either",
            ),
            (2, "run only when called (SCAT's export, R-4 of SCAT); no build follows a landing"),
            (1, "each is its pairing's own, by construction; a third pairing gets nothing"),
            (
                2,
                "reuse as is, but scat-tools and ant-rdf have no release, and scat-tools no licence file",
            ),
            (2, "the surface would import pairing packages, which R-4's import rule refuses"),
        ],
    },
)

WRITERS_UNCERTAIN = ("W1", "C3", [2, 3, 4, 5])

# --------------------------------------- stage (b): a further form for X_P in standard vocabularies

EVIDENCE = tradelib.make_study(
    criteria=[
        ("D1", "Agreement with state and trajectory (UC-27)", 0.15),
        ("D2", "Provenance per landing (UC-1c)", 0.15),
        ("D3", "Readable with only the product (UC-13)", 0.12),
        ("D4", "Byte-repeatable with a manifest", 0.10),
        ("D5", "Kept current as actions land", 0.06),
        ("D6", "Holds no process content", 0.12),
        ("D7", "Reuse of existing serialisers", 0.08),
        ("D8", "Legible in standard terms outside byoo", 0.12),
        ("D9", "Vocabulary stability and a mapping ready", 0.10),
    ],
    alternatives=[
        ("X0", "byoo's own terms only"),
        ("X1", "PROV-O graph beside the Turtle"),
        ("X2", "PROV-O with EARL and P-Plan"),
        ("X3", "RO-Crate package"),
    ],
    scores={
        "X0": [
            (5, "the product is the records: nothing derived that could drift"),
            (4, "actor, role, time, justification and signature per landing, in byoo's own terms"),
            (
                3,
                "with W1's Markdown a reader manages; the Turtle alone needs byoo's contracts to read",
            ),
            (5, "no output beyond W1's"),
            (5, "nothing more to rebuild"),
            (5, "no mapping at all"),
            (5, "rdflib as decided, nothing added"),
            (
                1,
                "own terms only: the gap the 10:49 direction names, not legible to an assurance reader",
            ),
            (4, "no new vocabulary, but byoo's terms have no user beyond us"),
        ],
        "X1": [
            (
                4,
                "a derived graph, so agreement holds only if the mapping covers every landing; a test can compare it with the trajectory",
            ),
            (
                5,
                "a landing is an activity with a qualified association naming agent, role and time; the justification an entity it used",
            ),
            (
                4,
                "a PROV reader reads who, in what role and when without byoo's contracts; statuses and findings are not PROV's to say",
            ),
            (
                4,
                "rdflib writes it; qualified associations are usually blank nodes, which TS-3 found unstable, so the mapping must name them",
            ),
            (4, "one more output in each build"),
            (
                4,
                "a mapping of the base's record kinds, not of a pairing's, holds no process content; role and action names appear only as data",
            ),
            (4, "rdflib ships the PROV namespace; the mapping code is new"),
            (4, "a W3C Recommendation; it says who and how, not whether a check passed"),
            (
                3,
                "PROV-O is stable (W3C Recommendation, 2013-04-30), but WP6b's mapping has not landed and the ACE ruled that WP6f makes none",
            ),
        ],
        "X2": [
            (
                3,
                "three vocabularies of derived terms; findings as EARL assertions must equal the findings at that version",
            ),
            (5, "as X1, with each signature also an EARL assertion in manual mode"),
            (
                4,
                "an assurance reader sees verification against validation (EARL modes); a general reader meets three vocabularies",
            ),
            (3, "assertions and results add more structure that tends to blank nodes"),
            (4, "as X1"),
            (
                3,
                "P-Plan renders the process declaration itself as a plan: derived, but the closest of the four to process content",
            ),
            (3, "rdflib has PROV but no EARL or P-Plan namespace; more mapping code"),
            (
                5,
                "the ADCS demo's set: a tool says pass (EARL automatic), a person says satisfied (EARL manual with a PROV association), which PC-21 already separates",
            ),
            (
                2,
                "EARL is a W3C Working Group Note (2017-02-02), P-Plan 1.1 of 2013 is under CC BY-NC-SA 2.0, GSN has no standard RDF form, and WP6b's mapping has not landed",
            ),
        ],
        "X3": [
            (
                4,
                "a package around the files; the content is W1's, and the crate's metadata must state the version",
            ),
            (
                2,
                "provenance at the level of the package (an action that made it), not per landing without a mapping of its own",
            ),
            (
                3,
                "a research-data reader or repository reads the package; its content is still in byoo's terms",
            ),
            (
                3,
                "a JSON-LD metadata file; rdflib's JSON-LD was unstable across hash seeds in TS-3; ro-crate-py's ordering not measured",
            ),
            (4, "one metadata file more per build"),
            (5, "packaging holds no process content"),
            (
                3,
                "ro-crate-py adds requests, arcp, click and others; or written by us through rdflib",
            ),
            (
                3,
                "a research-data packaging standard, read by repositories; not an assurance vocabulary",
            ),
            (
                4,
                "RO-Crate 1.3.0 of 2026-06-22, Apache-2.0; ro-crate-py 0.17.0 of 2026-12-02, Apache-2.0, before 1.0",
            ),
        ],
    },
)

EVIDENCE_UNCERTAIN = ("X1", "D9", [2, 3, 4, 5])


def blocks():
    out = {}
    for prefix, study, unc in (
        ("", WRITERS, WRITERS_UNCERTAIN),
        ("tsf5b-", EVIDENCE, EVIDENCE_UNCERTAIN),
    ):
        b = tradelib.build_blocks(study, unc)
        out.update({prefix + k: v for k, v in b.items()})
    return out


def main(argv):
    for s in (WRITERS, EVIDENCE):
        try:
            tradelib.validate(s)
        except tradelib.ValidationError as e:
            print(f"invalid study: {e}", file=sys.stderr)
            return 1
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
        try:
            for name, body in bl.items():
                text = tradelib.splice(text, name, body)
        except tradelib.ValidationError as e:
            print(f"{STUDY_FILE}: {e}", file=sys.stderr)
            return 1
        path.write_text(text)
        print(f"{STUDY_FILE}: tables written")
        return 0
    print("usage: tsf5_scoring.py [--check | --write]", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

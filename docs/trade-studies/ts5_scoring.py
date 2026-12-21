"""Scoring script of the TS-5 study (the records store: layout, serialisation, command), WP5d D-2.

Three sub-studies in one script, as TS-2 with TS-4 are (the second and third are scored under the leading
alternative of the first). (a) the Turtle layout of the store is the primary one: its tables sit in the study
between the marks `scores`, `result` and `robustness`. (b) the serialisation has `ts5b-scores`, `ts5b-result`,
`ts5b-robustness`, and its result under the runner-up layout between `ts5b-conditional`. (c) the command's
interface has `ts5c-scores`, `ts5c-result`, `ts5c-robustness`.

Run: uv run python docs/trade-studies/ts5_scoring.py [--check | --write]
No argument prints every block. Standard library only (tradelib.py is beside this file).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tradelib

STUDY_FILE = "ts5-records-store-layout-serialisation-and-command.md"

# ------------------------------------------------------------------ (a) the layout of the store

LAYOUT = tradelib.make_study(
    criteria=[
        ("C1", "Merges in a clone with committed settings only (WP5d R-5)", 0.20),
        (
            "C2",
            "Merges where the setting is not honoured: a fresh clone, a hosted merge (WP5d R-5)",
            0.10,
        ),
        ("C3", "Same bytes after either merge direction (WP5d R-4, R-13)", 0.10),
        ("C4", "Append-only, and a change shows in git (WP5d R-3)", 0.07),
        ("C5", "Read and reconcile cost (WP5d R-7)", 0.06),
        ("C6", "Write path, adoption and failure (WP5d R-8, R-9)", 0.07),
        (
            "C7",
            "Fit to SCAT: location, readable diff, nothing else noticed (WP5d R-12, R-15)",
            0.10,
        ),
        ("C8", "Fit to ANT: waivers as ant-rdf keeps them (WP5d R-10)", 0.06),
        ("C9", "Reuse, stability and maintenance", 0.12),
        ("C10", "Reversibility", 0.12),
    ],
    alternatives=[
        ("L1", "One canonical file, sorted and rewritten on append, default merge"),
        ("L2", "One append-only file, git union merge"),
        ("L3", "One file per record"),
        ("L4", "ant-rdf's layout as it is, one file per date and target"),
        ("L5", "One sorted file with a sorting merge driver"),
        ("L6", "One file sorted by id alone, default merge"),
    ],
    scores={
        "L1": [
            (
                1,
                "as one line per record it conflicted in 10 of 10 trials of S1, S2, S4 and R1 (spike M1); U1 had 10 of 10 as blocks and 8 of 10 as rdflib's serializer in S1: both clones insert at the end of the sort",
            ),
            (1, "no setting to miss and none that helps: it conflicts wherever git merges text"),
            (
                5,
                "a rewrite from the sorted record set gives one output over 5 hash seeds (writers spike) and the same bytes when two clones hold the same records (U1 S3, 10 of 10)",
            ),
            (
                3,
                "every append rewrites the whole file, so a faulty rewrite or a hand-resolved conflict can drop a record unseen by git; the id hash and `check --since` find it (U1 Q3j, Q3k)",
            ),
            (5, "one parse of one file: 0.12 to 0.16 s for 1000 records (U1 section 7)"),
            (
                3,
                "an append reads and rewrites the file: 8 ms at 66 records, 150 to 250 ms at 1000 (U1 section 7), and a crash mid-write needs an atomic rename",
            ),
            (
                4,
                "one file `.byoo/records.ttl`, the scope's default, in time order so a new record is at the end of the diff",
            ),
            (
                3,
                "one graph in one file reads like ant-rdf's graph but not its file-per-subject practice; the waiver shape is unchanged",
            ),
            (
                4,
                "no tool beyond git and our writer; but our code rewrites every record on every append",
            ),
            (
                4,
                "plain Turtle; any layout is a read and a write of self-contained records that keep their ids",
            ),
        ],
        "L2": [
            (
                5,
                "0 conflicts in S1 to S4 and R1, every record kept, no duplicate id, S3's identical record once (U1 section 6; spike M1); the setting is one committed `.gitattributes` line",
            ),
            (
                3,
                "a fresh clone honours it with no configuration (the spike's clones were fresh), but GitHub's web merge ignores user attributes (2017 staff reply quoted in community discussion 9288, open, last comment 2026-10-02), while GitLab issue 18830 implies, without stating it, that GitLab reads the built-in union and not custom drivers; today's GitHub behaviour is unmeasured, it needs a hosted repository",
            ),
            (
                3,
                "the same records but not the same bytes: 0 of 10 equal after merging in the two directions (spike M1; U1 Q6g), so the file is not canonical until rewritten and R-4 asks for byte identity",
            ),
            (
                4,
                "only ever adds lines, so a diff is a pure addition; git warns that union leaves added lines in random order, harmless for a set read in (at, id) order; a removed record is found by `check --since`",
            ),
            (5, "one file: 0.13 to 0.16 s for 1000 records (U1 section 7)"),
            (
                5,
                "an append writes one line, under 1 ms at any size (U1 section 7); a crash leaves at most a partial last line",
            ),
            (5, "the scope's default file, read as a log, new records at the end of the diff"),
            (3, "waivers sit in one file, not per date and target; ANT reads Turtle either way"),
            (
                4,
                "git's built-in driver, no code of ours; git is maintained and ubiquitous; its page says not to use union without understanding the implications",
            ),
            (4, "leaving is one `.gitattributes` line and one sort of the file; plain Turtle"),
        ],
        "L3": [
            (
                5,
                "0 conflicts in all five scenarios (U1 S1 to S3; spike S4 with three clones, R1 with a rebase), every record kept, no setting",
            ),
            (
                5,
                "no attribute or driver is needed, so a fresh clone, a hosted merge and CI behave as a local merge; the same bytes at the same path merge once (U1 S3)",
            ),
            (5, "the same bytes in both directions in 10 of 10 trials (U1 section 6; spike M1)"),
            (
                5,
                "a record's file is never rewritten: git shows only added files, and `git diff --diff-filter=M` over the directory is a one-line tamper check, beside the id hash",
            ),
            (
                3,
                "one parse per file: 0.57 s for 1000 records against 0.13 s for one file (U1 section 7); 10 000 records unmeasured",
            ),
            (
                5,
                "an append creates one file, under 1 ms (U1 section 7), and creating a file is atomic",
            ),
            (
                3,
                "`.byoo/` becomes a directory of about 68 files per vault after `init` (U1: 68 files, 19.8 KB at 66 records), not the one file of the scope's default; each file is plain Turtle; the file count in git status at 1000 or more is unmeasured",
            ),
            (
                3,
                "one record per file is nearer ant-rdf's file per subject than a single log is, but not its date and target names",
            ),
            (4, "no tool and no setting; the path is the id; our code only creates files"),
            (
                4,
                "leaving is a concatenation of the sorted records into one file, a read and a write",
            ),
        ],
        "L4": [
            (
                2,
                "different subjects merge (0 conflicts in S1, S4, R1), but the same subject on one day conflicted in 10 of 10 trials (spike S2; U1 Q6c), and S2 is the case R-5 says must merge",
            ),
            (3, "needs no setting, and fails only in the same-day fork case, wherever git merges"),
            (
                4,
                "the same bytes in both directions in 10 of 10 where it merges (spike M1), if one writer owns a file",
            ),
            (
                2,
                "ant-rdf's writer rewrites the file (`write_text`), so a second waiver of one target on one day replaces the first (verify.py lines 220 to 239, serialize.py lines 341 to 352): as it is, it is not append-only",
            ),
            (4, "68 files at 66 records, 0.25 s per 1000 records (U1 section 7)"),
            (4, "an append writes one file, but the path needs the date and the target's slug"),
            (
                2,
                "files by date and by subject: 68 files at adoption, with history read across directories; ANT-shaped, not SCAT-shaped",
            ),
            (
                5,
                "ant-rdf's own layout for waivers, `instances/waivers/<date>-<slug>.ttl` (verify.py line 238), so an ANT pairing's waivers are already in it",
            ),
            (
                2,
                "ant-rdf has no release (0.1.0, 3 stars) and its waiver writer needs a change to append; used as it is it overwrites",
            ),
            (
                3,
                "date and target are in every path; leaving is a read and a write of the same records",
            ),
        ],
        "L5": [
            (
                4,
                "0 conflicts in S1 to S4 and R1 with the driver configured, every record kept (spike M1); R-5 wants a committed setting and git cannot commit a driver definition, so one step per clone remains",
            ),
            (
                1,
                "a fresh clone has the attribute but no driver and conflicted in 10 of 10 S1 trials (spike, `sorted-nodriver`); hosted merges do not run custom drivers (GitLab issue 18830; the GitHub reply in discussion 9288)",
            ),
            (
                5,
                "the same bytes in both directions in 10 of 10 (spike M1): canonical because the driver sorts",
            ),
            (
                3,
                "the driver rewrites the file inside the merge, so a driver bug drops records without a conflict; the id hash and the since check find it afterwards",
            ),
            (5, "one file, as L1"),
            (
                3,
                "an append reads and rewrites the file, as L1, and `init` must also configure git in every clone",
            ),
            (
                4,
                "one file in time order, as L1, and a script that every person's git runs on each merge",
            ),
            (3, "as L1"),
            (
                2,
                "we own a merge driver (30 lines here) that every clone needs on its PATH with a Python; git documents the definition as unshared (it lives in `.git/config`) and Praqma's driver ships a setup script for that",
            ),
            (
                3,
                "leaving is a `.gitattributes` change and a rewrite, but a clone whose config names a missing script fails its merges",
            ),
        ],
        "L6": [
            (
                3,
                "1 conflict in 10 trials in S1, 2 in S4, 1 in R1, 0 in S2 (spike M1): one when two inserts meet at one place, so the rate falls as the store grows but is never 0; R-5 says without manual editing",
            ),
            (3, "the same rate with no setting anywhere, and no worse in a hosted merge"),
            (5, "the same bytes in both directions in 10 of 10 clean merges (spike M1)"),
            (3, "as L1: a whole-file rewrite"),
            (5, "one file, as L1"),
            (3, "as L1"),
            (
                3,
                "hash order: a new record lands anywhere in the file, so a diff is scattered and the file does not read as a log",
            ),
            (3, "as L1"),
            (
                4,
                "no tool beyond our writer; it merges only because each record is one line, since a block of several lines meets another more often (unmeasured)",
            ),
            (4, "as L1"),
        ],
    },
)
LAYOUT_UNCERTAIN = ("L2", "C2", [2, 3, 4, 5])
LAYOUT_MORE = [
    ("L3", "C7", [2, 3, 4]),
    ("L3", "C5", [2, 3, 4]),
    ("L2", "C3", [2, 3, 4]),
    ("L5", "C2", [1, 2, 3]),
]

# ------------------------------------------------------------------ (b) the serialisation

SERIAL_CRITERIA = [
    ("C1", "Deterministic bytes, no blank node (WP5d R-4, R-13)", 0.18),
    ("C2", "Exact round trip of every written value, so an id recomputes (WP5d R-4, R-6)", 0.22),
    ("C3", "A small line change per append, so merges and reviews stay small (WP5d R-5)", 0.06),
    ("C4", "A person reads one record in a diff (WP5d R-12)", 0.12),
    ("C5", "Fit to ANT: the same Turtle ANT's tools write (WP5d R-10)", 0.08),
    (
        "C6",
        "Fit to SCAT: one family with the export, one graph for the join (WP5d R-11, R-13)",
        0.08,
    ),
    ("C7", "Reuse, stability and maintenance", 0.16),
    ("C8", "Reversibility", 0.10),
]
# Under a single-file layout the line change per append decides merges, so its weight rises (see ts5b-conditional).
SERIAL_CRITERIA_SINGLE_FILE = [
    ("C1", SERIAL_CRITERIA[0][1], 0.16),
    ("C2", SERIAL_CRITERIA[1][1], 0.20),
    ("C3", SERIAL_CRITERIA[2][1], 0.16),
    ("C4", SERIAL_CRITERIA[3][1], 0.10),
    ("C5", SERIAL_CRITERIA[4][1], 0.06),
    ("C6", SERIAL_CRITERIA[5][1], 0.06),
    ("C7", SERIAL_CRITERIA[6][1], 0.16),
    ("C8", SERIAL_CRITERIA[7][1], 0.10),
]
SERIAL_ALTS = [
    ("W1", "rdflib's Turtle serializer as it is"),
    ("W2", "ant-rdf's writer"),
    ("W3", "A writer of our own, one block per record"),
    ("W4", "A line-based form, one statement per record"),
]
SERIAL_SCORES = {
    "W1": [
        (
            4,
            "1 distinct output over 5 hash seeds with shuffled input, no blank node (writers spike); the order is rdflib's and unmeasured across rdflib versions, so an upgrade may change bytes",
        ),
        (
            4,
            "exact for quotes, backslash, newline, CRLF, tab, accents, CJK and an emoji when `at` is a plain string; a typed xsd:dateTime comes back as `+00:00`, so an id recomputed from reparsed values differs (U1 Q3k; spike), a trap that the plain string avoids",
        ),
        (3, "appending one record changes 6 lines (writers spike); `longturtle` changes 8"),
        (4, "prefixes once at the top, one block per subject, predicates in rdflib's order"),
        (
            4,
            "the serializer ANT's tools use; the same 11304 bytes as ant-rdf's writer on our records (writers spike)",
        ),
        (
            5,
            "SCAT's export is written by the same serializer (`rdf.py` line 122), so store and export are one family and load into one graph",
        ),
        (
            5,
            "rdflib 7.6.0 (2026-02-13), BSD-3-Clause, 2,582 stars, pushed 2026-12-20, 20.3 million downloads in the last month, already a workspace dependency; no code of ours",
        ),
        (
            3,
            "valid Turtle any parser reads, but its bytes follow rdflib's version, so an upgrade or a move rewrites the store",
        ),
    ],
    "W2": [
        (
            4,
            "the same output as W1 on our records after its whitespace and newline normalisation (writers spike: 1 distinct output, same size); it inherits W1's version dependence",
        ),
        (
            3,
            "exact on plain strings, as W1; but ant-rdf's own models write instants as xsd:dateTime and days as xsd:date (serialize.py, `_lit`), the path that loses the `Z`",
        ),
        (3, "6 lines per record, as W1"),
        (4, "as W1"),
        (5, "it is ANT's own writer (`write_turtle`, serialize.py lines 341 to 352)"),
        (4, "the same family as the export, with ant-rdf's Pydantic models on the import path"),
        (
            3,
            "ant-rdf 0.1.0 has no release, 3 stars, last push 2026-09-16, Apache-2.0 for code; its writer is 10 lines, so the choice is a dependency on an unreleased package or a copy",
        ),
        (3, "as W1, and a dependency on ant-rdf to undo"),
    ],
    "W3": [
        (
            5,
            "1 distinct output over 5 hash seeds with shuffled input; we fix the bytes, so no library version moves them (writers spike)",
        ),
        (
            5,
            "exact for every value tried, including the hostile string, with `at` and `expires` plain strings; ids recompute (writers spike)",
        ),
        (
            3,
            "6 lines per record; with one record per file this does not matter, and under one file sorted by time it conflicts (U1 `blocks-single-sorted`, 10 of 10)",
        ),
        (
            5,
            "one block per record with predicates in sorted order and fixed indentation: the block is the record",
        ),
        (3, "valid Turtle that ant-rdf and rdflib parse, but not the bytes ANT's tools write"),
        (4, "valid Turtle parsed by the same rdflib into the same graph; not the export's writer"),
        (
            3,
            "about 40 lines of our own, with escaping to test (quotes, backslash, control characters, non-ASCII measured once); nothing else to depend on",
        ),
        (
            5,
            "we own the bytes, so the store never rewrites for another tool's reasons; leaving is a parse and a write",
        ),
    ],
    "W4": [
        (
            5,
            "1 distinct output over 5 hash seeds with shuffled input (writers spike); we fix the bytes",
        ),
        (5, "exact for every value tried with plain strings, as W3 (writers spike)"),
        (
            5,
            "1 line per appended record (writers spike); one line per record sorted by id conflicted in 1 of 10 trials of S1 (spike M1), while blocks were measured only sorted by time, 10 of 10 (U1)",
        ),
        (
            3,
            "valid Turtle, but a record is one line of 140 to 260 characters, hard to read in a diff",
        ),
        (3, "valid Turtle that rdflib and ant-rdf parse; not the bytes ANT's tools write"),
        (4, "as W3"),
        (3, "about 25 lines of our own, with the escaping of W3"),
        (5, "we own the bytes; leaving is a parse and a write"),
    ],
}
SERIAL_UNCERTAIN = ("W1", "C1", [3, 4, 5])
SERIAL_MORE = [("W3", "C7", [2, 3, 4]), ("W4", "C4", [2, 3, 4]), ("W1", "C2", [3, 4, 5])]


def serial_study(criteria):
    return tradelib.make_study(criteria, SERIAL_ALTS, SERIAL_SCORES)


SERIAL = serial_study(SERIAL_CRITERIA)
SERIAL_SINGLE = serial_study(SERIAL_CRITERIA_SINGLE_FILE)

# ------------------------------------------------------------------ (c) the command's interface

COMMAND = tradelib.make_study(
    criteria=[
        ("C1", "Usable by a person, a script and a hook: exit codes, usage text (WP5d R-17)", 0.16),
        (
            "C2",
            "One append path with no edit or remove, callable in process by SCAT's write path and WP5c's adapter (WP5d R-3, R-10)",
            0.18,
        ),
        (
            "C3",
            "Base independence, and an ANT pairing with no change to the base (WP5d R-14)",
            0.16,
        ),
        (
            "C4",
            "Typed refusals in the found, where, required form, testable without a process (WP5d R-6, R-9)",
            0.10,
        ),
        ("C5", "Fit to SCAT: its users notice only the file and one check (WP5d R-15)", 0.10),
        ("C6", "Reuse, stability and maintenance", 0.10),
        ("C7", "Reversibility", 0.10),
        ("C8", "The actor and the time come from the person's own environment (WP5d R-17)", 0.10),
    ],
    alternatives=[
        ("I1", "Subcommands of the base's `python -m byoo.records`, the command as the interface"),
        ("I2", "A subcommand of SCAT's `scat`"),
        ("I3", "An MCP tool"),
        ("I4", "A Python API, with `python -m byoo.records` as a thin command over it"),
    ],
    scores={
        "I1": [
            (
                5,
                "a command is what R-17 describes: exit codes, usage text, runnable by hand, from CI and from a git hook",
            ),
            (
                2,
                "callers inside Python would call `main(argv)` or a subprocess, and results come back as text; WP5c's ledger adapter wants a function",
            ),
            (5, "in the base's own package, no SCAT import; any pairing runs the same command"),
            (
                3,
                "refusals become exit codes and messages; a test can call `main(argv)` but parses text to assert a kind",
            ),
            (
                4,
                "SCAT calls the module, as the scope's default has it; SCAT's `--help` and stage table are untouched",
            ),
            (5, "argparse in the standard library, one surface to keep"),
            (
                3,
                "the flags become what scripts rely on, and the function behind them is shaped by argv",
            ),
            (
                5,
                "runs in the person's shell, so flag, `BYOO_ACTOR`, git config and the OS user all resolve there",
            ),
        ],
        "I2": [
            (
                3,
                "argparse, `--json`, exit 0 or 1 as `scat set-status` has; but measured: any new `scat` name is refused at every stage as an undeclared action until the admissibility table declares it",
            ),
            (
                3,
                "SCAT's modules are functions (`scat_tools.set_status`), so SCAT code can call in process; the base has no path of its own for a pairing without SCAT",
            ),
            (
                2,
                "the command lives in `scat_tools`, so the base offers no command and an ANT pairing writes its own; the base is not wrong, but it cannot be run alone",
            ),
            (
                4,
                "SCAT's results are documents (`ok`, `to_dict`) with refusals in the found, where, required form",
            ),
            (
                3,
                "the natural place for SCAT users, but G7 says they notice only the file and one check; it needs edits to `cli.py` and to the stage table, neither in WP5d's blast table, and may change help output that SCAT's tests read (unmeasured)",
            ),
            (
                3,
                "scat-tools has no release, no licence file and no user beyond us (TS-3's stability record; GitHub API 2026-12-20: 0 stars, no licence)",
            ),
            (
                2,
                "a public `scat records` name is cheap to add and costly to move into the base later",
            ),
            (
                4,
                "the same environment sources as I1; the stage module keeps its own `set_by` convention to reconcile",
            ),
        ],
        "I3": [
            (
                2,
                "a client must speak MCP: no exit codes for a hook or CI, and no usage text beyond tool descriptions",
            ),
            (
                3,
                "a tool is a typed function in a server, but an in-process caller would not go through a server",
            ),
            (
                2,
                "`mcp` is not a dependency of byoo (only pyshacl is); SCAT pins `mcp>=1.2,<2` as an optional extra while mcp 2.4.0 is current, so the base would take a second major version",
            ),
            (
                4,
                "SCAT's server returns documents with refusals; testable through the tool function",
            ),
            (
                3,
                "the server already has `set_status`, stage-gated; a records tool adds waivers and sign-offs for agents, and needs the stage table to declare it",
            ),
            (
                3,
                "mcp 2.4.0 (2026-12-18), MIT, 25,208 stars, pushed 2026-12-20, 389 million downloads in the last month, active, with a major version split from SCAT's pin",
            ),
            (4, "a tool is easy to add and to drop; nothing else depends on it"),
            (
                2,
                "the server process, not the caller's shell, resolves the OS user and the git config, so the recorded actor is the server's unless the client passes it; unmeasured, reasoned from the design",
            ),
        ],
        "I4": [
            (5, "the thin command has the exit codes and usage text of I1"),
            (
                5,
                "the API is the one path to append, has no edit or remove, and returns typed results; SCAT's `set_status` hook and WP5c's `ledger.py` call it in process (R-10 asks for it)",
            ),
            (5, "in the base, no SCAT import; the API and the command run for any pairing"),
            (
                5,
                "refusals are values or exceptions carrying found, where, required; the command maps them to exit codes; tests need no process",
            ),
            (4, "as I1: SCAT calls the API; nothing in SCAT's CLI changes"),
            (
                4,
                "standard library; two surfaces (API and command) to keep in step, one test of their parity",
            ),
            (
                4,
                "the API is the contract, so the command or an MCP tool can be added or dropped without touching callers",
            ),
            (
                5,
                "as I1: the command runs in the person's shell, and the API takes actor and time as arguments",
            ),
        ],
    },
)
COMMAND_UNCERTAIN = ("I4", "C6", [3, 4, 5])
COMMAND_MORE = [("I1", "C2", [2, 3, 4]), ("I1", "C3", [3, 4, 5]), ("I3", "C8", [2, 3, 4])]


def extra_sweeps(study, cells):
    """Cells varied beside the primary uncertain cell, as Markdown."""
    names = {a.id: a.name for a in study.alternatives}
    out = []
    for alt_id, crit_id, values in cells:
        crit = next(c for c in study.criteria if c.id == crit_id)
        head = ["Score"] + [f"{a.id} {a.name}" for a in study.alternatives] + ["Winner"]
        out += [
            "",
            f"Also varied: {alt_id} {names[alt_id]} on {crit.id} {crit.name}, over "
            + f"{min(values)} to {max(values)}:",
            "",
            "| " + " | ".join(head) + " |",
            "|" + "---|" * len(head),
        ]
        for v, t, win in tradelib.cell_variation(study, alt_id, crit_id, values):
            row = [str(v)] + [f"{t[a.id]:.2f}" for a in study.alternatives] + [win]
            out.append("| " + " | ".join(row) + " |")
    return "\n".join(out)


def conditional():
    """The serialisation scored again with the weights of a single-file layout."""
    tradelib.validate(SERIAL_SINGLE)
    t = tradelib.totals(SERIAL_SINGLE)
    names = {a.id: a.name for a in SERIAL_SINGLE.alternatives}
    w = tradelib.winner(SERIAL_SINGLE)
    weights = ", ".join(f"{c.id} {c.weight:.2f}" for c in SERIAL_SINGLE.criteria)
    return (
        "If the layout is one of the single files (L1, L2, L5, L6) the line change per append decides "
        "merges and reviews, so C3 weighs more. With the weights "
        + weights
        + " the totals are: "
        + ", ".join(f"{a.id} {t[a.id]:.2f}" for a in SERIAL_SINGLE.alternatives)
        + f". Winner: {w} {names[w]}."
    )


def blocks():
    out = {}
    for prefix, study, unc, more in (
        ("", LAYOUT, LAYOUT_UNCERTAIN, LAYOUT_MORE),
        ("ts5b-", SERIAL, SERIAL_UNCERTAIN, SERIAL_MORE),
        ("ts5c-", COMMAND, COMMAND_UNCERTAIN, COMMAND_MORE),
    ):
        b = tradelib.build_blocks(study, unc)
        b["robustness"] += "\n" + extra_sweeps(study, more)
        out.update({prefix + k: v for k, v in b.items()})
    out["ts5b-conditional"] = conditional()
    return out


def main(argv):
    for s in (LAYOUT, SERIAL, SERIAL_SINGLE, COMMAND):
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
        for name, body in bl.items():
            text = tradelib.splice(text, name, body)
        path.write_text(text)
        print(f"{STUDY_FILE}: tables written")
        return 0
    print("usage: ts5_scoring.py [--check | --write]", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

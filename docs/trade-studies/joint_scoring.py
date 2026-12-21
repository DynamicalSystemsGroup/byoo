"""Joint-consistency script of the WP2 trade studies (D-4): joint-consistency.md.

The compatibility matrix of every alternative of each study with each alternative of each of the
others (cells compatible, costly, incompatible, each with a reason), the combinations that survive
the removal of incompatible pairs, and their ranking by the sum of the studies' weighted scores.
The scores are imported from ts1_scoring.py, ts2_ts4_scoring.py and ts3_scoring.py, not retyped.
The sum is a reading aid; the ACE decides.

Run: uv run python docs/trade-studies/joint_scoring.py [--check [PATH] | --write]
No argument prints the blocks. --check regenerates them and diffs them with joint-consistency.md
(exit 1 on a difference or a missing marker; with PATH, that copy of the document); --write splices them in. The block `alternatives`
copies the Alternatives tables of the study files, so a study edited later fails --check here.
Standard library only (tradelib.py and the study scripts are beside this file).

TS-4 is scored under a TS-2 alternative (study default 11): its totals are those of the study under
the chosen TS-2 alternative where the study gives them (B, E, C); under A and D it has no
conditional run, so the base totals (under B) are used and the report says so.
"""

import itertools
import re
import sys
from pathlib import Path

import tradelib
import ts1_scoring
import ts2_ts4_scoring
import ts3_scoring

HERE = Path(__file__).resolve().parent
DOC = "joint-consistency.md"
PENALTY = 0.10  # per costly pair, in the penalised column only; the ACE's to change
TOP = 10  # rows of the ranking table

STUDIES = {
    "TS-1": ts1_scoring.STUDY,
    "TS-2": ts2_ts4_scoring.TS2,
    "TS-3": ts3_scoring.STUDY,
    "TS-4": ts2_ts4_scoring.TS4,
}
ORDER = ["TS-1", "TS-2", "TS-3", "TS-4"]
PAIRS = list(itertools.combinations(ORDER, 2))
STUDY_FILES = [
    "ts1-conformance-engine.md",
    "ts2-ts4-canonical-store-and-process-state.md",
    "ts3-serialization.md",
]
LEVEL = {"c": "compatible", "k": "costly", "x": "incompatible"}

# ---------------------------------------------------------------- the matrix
# MATRIX[(study X, study Y)][x id][y id] = (c | k | x, reason). A reason of a costly cell names the
# extra cost; of an incompatible cell, what cannot hold together. Rows are the earlier study's
# alternatives in the order ORDER, columns the later one's, in the order the study lists them.

c, k, x = "c", "k", "x"
MATRIX = {
    ("TS-1", "TS-2"): {
        "A": [
            (c, "pySHACL reads the rdflib graph that SCAT derives from the vault"),
            (c, "ant-rdf's Turtle parses to an rdflib graph, one scope at a time"),
            (k, "a graph is exported per named graph and the TBox added to each, as the spike did"),
            (k, "a projection of the log must be assembled into a graph before each run"),
            (c, "the committed Turtle projection parses to an rdflib graph"),
        ],
        "B": [
            (c, "the catalogue runs on SCAT's pages and derived graph as it is"),
            (
                k,
                "no pages in the store: the 31 rules need a page-shaped view, a Markdown cache that is a vault in all but name",
            ),
            (
                k,
                "no pages in a quad store: the same page-shaped view must be generated for every run",
            ),
            (k, "no pages in a log: the same page-shaped view must be projected from events"),
            (
                k,
                "no pages in event files: the same page-shaped view must be projected beside the events",
            ),
        ],
        "C": [
            (c, "the runner reads the derived graph and applies the code rules to the pages"),
            (c, "the runner reads the parsed Turtle of each scope"),
            (k, "the runner assembles a graph per named graph and adds the TBox to each"),
            (k, "the runner reads a projection that it must first build"),
            (c, "the runner reads the committed Turtle projection"),
        ],
        "D": [
            (
                c,
                "reads the derived graph, once the binding installs (it failed to import on this host)",
            ),
            (c, "reads the parsed Turtle of each scope, once the binding installs"),
            (k, "a graph per named graph is assembled first; rudof was not run on one"),
            (k, "a projection is assembled into a graph first; rudof was not run on one"),
            (c, "reads the committed Turtle projection, once the binding installs"),
        ],
        "E": [
            (k, "the derived graph is written to a file for the JVM subprocess on every run"),
            (c, "Jena reads the Turtle files of a scope directly"),
            (k, "named graphs are dumped to files for the JVM on every run"),
            (k, "a projection is exported to files for the JVM on every run"),
            (c, "Jena reads the committed Turtle projection files directly"),
        ],
    },
    ("TS-1", "TS-3"): {
        "A": [
            (c, "pySHACL reads the graph SCAT already derives from pages"),
            (c, "Turtle parses to the graph the engine reads"),
            (c, "rdflib parses JSON-LD to the graph the engine reads"),
            (c, "N-Quads parse to the graph the engine reads"),
            (c, "the exchange form parses to a graph, and the pages derive one as in A"),
        ],
        "B": [
            (c, "pages are what the catalogue reads, as it is"),
            (k, "Turtle holds no pages: the rules need a page-shaped view generated from it"),
            (k, "JSON-LD holds no pages: the same page-shaped view is generated"),
            (k, "N-Quads hold no pages: the same page-shaped view is generated"),
            (
                k,
                "the pages are the authoring surface, but records that arrive as N-Quads need pages materialised first",
            ),
        ],
        "C": [
            (c, "the runner applies code rules to page data and shapes to the derived graph"),
            (c, "the runner reads the parsed graph"),
            (c, "the runner reads the parsed graph"),
            (c, "the runner reads the parsed graph"),
            (c, "the runner reads pages and the parsed exchange form alike"),
        ],
        "D": [
            (c, "reads the graph that SCAT derives from pages, once the binding installs"),
            (c, "Turtle is read directly by an RDF engine"),
            (k, "a Turtle file is written from JSON-LD first; TS-1 did not check rudof on it"),
            (k, "a Turtle file is written from N-Quads first; TS-1 did not check rudof on it"),
            (k, "a Turtle file is written from the exchange form first; not checked"),
        ],
        "E": [
            (k, "pages derive to a graph and a file is written for the JVM on every run"),
            (c, "Jena reads Turtle files directly"),
            (k, "a Turtle file is written from JSON-LD first; TS-1 did not check Jena on it"),
            (k, "a Turtle file is written from N-Quads first; TS-1 did not check Jena on it"),
            (k, "a Turtle file is written from the exchange form first; not checked"),
        ],
    },
    ("TS-1", "TS-4"): {
        "A": [
            (
                k,
                "the process file is merged into the graph in code before the shapes run, as the spike merged the TBox",
            ),
            (c, "status sits in the record, in one graph, so no merge is needed"),
            (k, "two graphs are merged in code before the shapes run"),
            (
                k,
                "history is projected into a graph first, and a bare engine has nothing to do the projecting",
            ),
        ],
        "B": [
            (c, "it is SCAT's own way: rules read lifecycle.toml beside the pages"),
            (c, "it is SCAT's own way: rules read the page status"),
            (
                k,
                "process records in a graph need a reader the page-and-state-file rules do not have",
            ),
            (k, "the rules do not read history, so a projection is written"),
        ],
        "C": [
            (c, "the runner merges the two sources, which is where the merge belongs"),
            (c, "status sits in the record, so no merge is needed"),
            (c, "the runner joins process records to domain records through one interface"),
            (k, "the runner would host the projection of history, code the base adds"),
        ],
        "D": [
            (k, "the process file is merged into the graph in code first; rudof was not run on it"),
            (c, "status sits in the record, in one graph"),
            (k, "two graphs are merged in code first; rudof was not run on it"),
            (k, "history is projected into a graph first"),
        ],
        "E": [
            (k, "the process file is merged into a file for the JVM on every run"),
            (c, "status sits in the record, in one file the JVM reads"),
            (k, "two graphs are merged and written to a file for the JVM on every run"),
            (k, "history is projected and written to a file for the JVM on every run"),
        ],
    },
    ("TS-2", "TS-3"): {
        "A": [
            (c, "the pages are the store's own form"),
            (
                k,
                "an exchange export of the derived graph, in a form TS-3 found unstable with blank nodes",
            ),
            (k, "an exchange export of the derived graph, with no canonical form"),
            (k, "an exchange export with canonicalisation that the vault itself never uses"),
            (
                c,
                "pages stay the authoring surface and the derived graph is exchanged canonically: E's premise",
            ),
        ],
        "B": [
            (
                k,
                "TS-3 A beside a Turtle store needs a converter (TS-2, Assumptions): pages are hand-edited and the store is written only by ant-rdf's CLI, so every edit is converted and regenerated; it is incompatible only if pages must be the canonical hand-written form of the same records",
            ),
            (c, "it is the store's own form: TS-3 reduces to confirming it"),
            (k, "a second form derived from the Turtle files, with no canonical form"),
            (k, "a second form derived from the Turtle files, by a PyLD step beside rdflib"),
            (
                k,
                "TS-3 says E collapses to B: the N-Quads half is redundant and the pages half is a read-back into the store that TS-2 could not score",
            ),
        ],
        "C": [
            (k, "pages cannot carry a graph per scope without a new convention"),
            (
                k,
                "Turtle holds one graph; TriG for a graph per scope is noted in TS-3 and not scored",
            ),
            (
                k,
                "JSON-LD can carry named graphs, but it is written from the quads with no canonical form",
            ),
            (c, "N-Quads is the quad store's own dump form"),
            (
                k,
                "the exchange half is N-Quads, but the pages adapter over a store with no pages is the cost TS-3 priced into E",
            ),
        ],
        "D": [
            (
                k,
                "pages would be a projection of the log, written and then edited back through events",
            ),
            (c, "a Turtle projection of the log is the natural reviewable form"),
            (k, "a second projection, with no canonical form"),
            (c, "canonical N-Quads of a projection, hashable and stable"),
            (
                k,
                "the exchange half is N-Quads, but the pages adapter over a log with no pages is the cost TS-3 priced into E and TS-2 did not score",
            ),
        ],
        "E": [
            (k, "pages would be a projection beside the event files, edited back through events"),
            (c, "TS-2 E projects to deterministic Turtle, committed"),
            (k, "a second projection, with no canonical form"),
            (c, "canonical N-Quads of the projection, hashable and stable"),
            (
                k,
                "the exchange half is N-Quads, but the pages adapter over event files with no pages is the cost TS-3 priced into E and TS-2 did not score",
            ),
        ],
    },
    ("TS-2", "TS-4"): {
        "A": [
            (c, "lifecycle.toml beside the vault, SCAT as it is"),
            (c, "status in page frontmatter, SCAT as it is"),
            (k, "the vault has no process record type; a records file beside the pages is new"),
            (k, "a check cannot read a status from history"),
        ],
        "B": [
            (c, "a sorted file beside the Turtle merges as text unless the hunks touch"),
            (
                c,
                "a status field in a Turtle record is possible; TS-4 scores the mixing of the factors",
            ),
            (c, "ANT's waiver records are the model, and TS-4 is scored under B"),
            (k, "a check cannot read a status from history"),
        ],
        "C": [
            (k, "a file and a store are joined in code (TS-4 D8 falls to 2)"),
            (c, "status is a field of a record in the quad store"),
            (
                k,
                "a binary store directory cannot be merged, so two clones cannot both move the stage (D5 falls to 1), and leaving costs a dump (D7 falls to 2)",
            ),
            (k, "a check cannot read a status from history"),
        ],
        "D": [
            (k, "a file beside a binary SQLite log, joined in code"),
            (k, "a status as a field of an event payload is visible only in the projection"),
            (
                k,
                "StageMoved, StatusSet and Signed events are native, but the SQLite recorder cannot be merged by two clones (spike) and needs an export to files",
            ),
            (k, "a check cannot read a status from history, though the log holds it"),
        ],
        "E": [
            (c, "a file beside the event files merges as text"),
            (k, "a status field is visible only in the projection; the events carry the changes"),
            (c, "each move is an event file naming actor, time and reason (TS-4 D4 rises to 5)"),
            (k, "a check cannot read a status from history, though the events are files in git"),
        ],
    },
    ("TS-3", "TS-4"): {
        "A": [
            (c, "a stage file is its own small form beside the pages"),
            (c, "status already sits in frontmatter (X-38)"),
            (
                k,
                "table rows are binary: ANT's n-ary waivers and process records need new conventions",
            ),
            (c, "git history holds any form"),
        ],
        "B": [
            (c, "a Turtle process file is written as ant-rdf writes its records"),
            (c, "a status field in a Turtle record is a triple"),
            (c, "ANT's waiver records are Turtle"),
            (c, "git history holds any form"),
        ],
        "C": [
            (c, "a small JSON-LD file is read by rdflib"),
            (c, "a status field in a JSON-LD record is a property"),
            (k, "append-only records over bytes that vary across hash seeds give noisy diffs"),
            (c, "git history holds any form"),
        ],
        "D": [
            (k, "the stage cannot be read or edited by hand in N-Quads"),
            (k, "a status field is unreadable to the people who set it"),
            (c, "append-only records are sorted lines that merge and diff well"),
            (c, "git history holds any form"),
        ],
        "E": [
            (c, "the stage sits in the pages surface and is exchanged canonically"),
            (c, "status in frontmatter is hashed in the exchange form"),
            (
                k,
                "n-ary process records need a page form through the adapter, which is A's weakness",
            ),
            (c, "git history holds any form"),
        ],
    },
}

# ---------------------------------------------------------------- validation and lookup


class JointError(ValueError):
    """The matrix or the studies break a rule."""


def alt_ids(study_id):
    return [a.id for a in STUDIES[study_id].alternatives]


def validate():
    problems = []
    for sid in ORDER:
        tradelib.validate(STUDIES[sid])
    for pair in PAIRS:
        sx, sy = pair
        rows = MATRIX.get(pair)
        if rows is None:
            problems.append(f"no matrix for {sx} by {sy}")
            continue
        if sorted(rows) != sorted(alt_ids(sx)):
            problems.append(f"{sx} by {sy}: rows must be {alt_ids(sx)}, got {sorted(rows)}")
            continue
        for xa, cells in rows.items():
            if len(cells) != len(alt_ids(sy)):
                problems.append(f"{sx} {xa} by {sy}: needs {len(alt_ids(sy))} cells")
                continue
            for ya, (lv, why) in zip(alt_ids(sy), cells):
                where = f"{sx} {xa} with {sy} {ya}"
                if lv not in LEVEL:
                    problems.append(f"{where}: level must be c, k or x, got {lv!r}")
                if not isinstance(why, str) or not why.strip():
                    problems.append(f"{where}: needs a reason")
                elif "|" in why or "\n" in why:
                    problems.append(f"{where}: reason must not hold a pipe or a newline")
    if problems:
        raise JointError("; ".join(problems))


def cell(sx, xa, sy, ya):
    return MATRIX[(sx, sy)][xa][alt_ids(sy).index(ya)]


def recommended():
    return {sid: tradelib.winner(STUDIES[sid]) for sid in ORDER}


def study_totals(combo):
    """Weighted totals of each study for a combination {study id: alt id}. TS-4 is scored under
    the TS-2 alternative of the combination where the study has a conditional run."""
    out = {sid: tradelib.totals(STUDIES[sid])[combo[sid]] for sid in ("TS-1", "TS-2", "TS-3")}
    t24 = ts2_ts4_scoring
    if combo["TS-2"] in t24.TS4_CONDITIONAL:
        s4 = t24.conditional_study(combo["TS-2"])
    else:
        s4 = STUDIES["TS-4"]
    out["TS-4"] = tradelib.totals(s4)[combo["TS-4"]]
    return out


def judge(combo):
    """(levels by pair, total, costly count, incompatible pairs) of a combination."""
    levels = {}
    for sx, sy in PAIRS:
        levels[(sx, sy)] = cell(sx, combo[sx], sy, combo[sy])[0]
    bad = [p for p, lv in levels.items() if lv == "x"]
    costly = sum(1 for lv in levels.values() if lv == "k")
    total = sum(study_totals(combo).values())
    return levels, total, costly, bad


def all_combos():
    ids = [alt_ids(s) for s in ORDER]
    for t in itertools.product(*ids):
        yield dict(zip(ORDER, t))


def survivors():
    out = []
    for combo in all_combos():
        _, total, costly, bad = judge(combo)
        if not bad:
            out.append((combo, total, costly))
    return sorted(out, key=lambda r: (-round(r[1], 9), r[2], [r[0][s] for s in ORDER]))


def name(sid, aid):
    return next(a.name for a in STUDIES[sid].alternatives if a.id == aid)


def combo_label(combo):
    return " ".join(f"{s} {combo[s]}" for s in ORDER)


# ---------------------------------------------------------------- rendering


def render_grid():
    out = []
    for sx, sy in PAIRS:
        ys = alt_ids(sy)
        out.append(f"{sx} (rows) by {sy} (columns):")
        out.append("")
        head = [f"{sx} \\ {sy}"] + [f"{sy} {y} {name(sy, y)}" for y in ys]
        out += ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
        for xa in alt_ids(sx):
            row = [f"{sx} {xa} {name(sx, xa)}"] + [LEVEL[cell(sx, xa, sy, y)[0]] for y in ys]
            out.append("| " + " | ".join(row) + " |")
        out.append("")
    return "\n".join(out).rstrip()


def render_detail():
    out = ["| First | Second | Cell | Reason or extra cost |", "|---|---|---|---|"]
    for sx, sy in PAIRS:
        for xa in alt_ids(sx):
            for y in alt_ids(sy):
                lv, why = cell(sx, xa, sy, y)
                out.append(f"| {sx} {xa} | {sy} {y} | {LEVEL[lv]} | {why} |")
    return "\n".join(out)


def render_counts():
    out = [
        "| Pair of studies | Cells | Compatible | Costly | Incompatible |",
        "|---|---|---|---|---|",
    ]
    tot = [0, 0, 0, 0]
    for sx, sy in PAIRS:
        vals = [lv for r in MATRIX[(sx, sy)].values() for lv, _ in r]
        row = [len(vals)] + [vals.count(key) for key in "ckx"]
        tot = [a + b for a, b in zip(tot, row)]
        out.append(f"| {sx} by {sy} | " + " | ".join(str(v) for v in row) + " |")
    out.append("| All | " + " | ".join(str(v) for v in tot) + " |")
    return "\n".join(out)


def pair_table(combo):
    out = ["| Pair | Cell | Reason or extra cost |", "|---|---|---|"]
    for sx, sy in PAIRS:
        lv, why = cell(sx, combo[sx], sy, combo[sy])
        out.append(f"| {sx} {combo[sx]} with {sy} {combo[sy]} | {LEVEL[lv]} | {why} |")
    return "\n".join(out)


def sets():
    """The individually recommended set, and the set with TS-3 E beside A (TS-3's own offer)."""
    base = recommended()
    beside = dict(base)
    beside["TS-3"] = "E"
    return [("Recommended set", base), ("Recommended set with TS-3 E in place of A", beside)]


def render_recommended():
    out = []
    for label, combo in sets():
        _levels, total, costly, bad = judge(combo)
        st = study_totals(combo)
        out.append(f"{label}: {combo_label(combo)}.")
        out.append("")
        out.append(pair_table(combo))
        out.append("")
        out.append(
            "Weighted scores: "
            + "; ".join(f"{s} {st[s]:.2f}" for s in ORDER)
            + f"; sum {total:.2f}; costly pairs {costly}; incompatible pairs {len(bad)}"
            + (" (" + ", ".join(f"{a} with {b}" for a, b in bad) + ")." if bad else ".")
        )
        out.append("")
    return "\n".join(out).rstrip()


STRICT = {(("TS-2", "B"), ("TS-3", "A"))}  # incompatible if pages must be the canonical form


def strict_survivors():
    return [
        r
        for r in survivors()
        if not any(r[0][a] == x and r[0][b] == y for (a, x), (b, y) in STRICT)
    ]


def render_ranking():
    surv = survivors()
    n_all = len(list(all_combos()))
    out = [
        (
            f"Combinations: {n_all} (every alternative of each study with every other). "
            f"Removed for an incompatible pair: {n_all - len(surv)}. Surviving: {len(surv)}."
        ),
        "",
        (
            f"The {TOP} highest sums of the surviving combinations (sum of the four weighted "
            f"scores; the penalised column subtracts {PENALTY:.2f} per costly pair and is a "
            "sensitivity, not part of the ranking):"
        ),
        "",
        "| Rank | TS-1 | TS-2 | TS-3 | TS-4 | Sum | Costly pairs | Penalised |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for i, (combo, total, costly) in enumerate(surv[:TOP], 1):
        row = [str(i)] + [combo[s] for s in ORDER]
        row += [f"{total:.2f}", str(costly), f"{total - PENALTY * costly:.2f}"]
        out.append("| " + " | ".join(row) + " |")
    pen = sorted(surv, key=lambda r: (-round(r[1] - PENALTY * r[2], 9), [r[0][s] for s in ORDER]))
    out += ["", "The five highest penalised sums:", ""]
    out += [
        "| Rank | TS-1 | TS-2 | TS-3 | TS-4 | Sum | Costly pairs | Penalised |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for i, (combo, total, costly) in enumerate(pen[:5], 1):
        row = [str(i)] + [combo[s] for s in ORDER]
        row += [f"{total:.2f}", str(costly), f"{total - PENALTY * costly:.2f}"]
        out.append("| " + " | ".join(row) + " |")
    strict = strict_survivors()
    out += [
        "",
        (
            "Strict reading (pages must be the canonical hand-written form, so TS-2 B with TS-3 A "
            f"is incompatible): {len(strict)} combinations survive; the highest sums are:"
        ),
        "",
        "| Rank | TS-1 | TS-2 | TS-3 | TS-4 | Sum | Costly pairs | Penalised |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for i, (combo, total, costly) in enumerate(strict[:3], 1):
        row = [str(i)] + [combo[s] for s in ORDER]
        row += [f"{total:.2f}", str(costly), f"{total - PENALTY * costly:.2f}"]
        out.append("| " + " | ".join(row) + " |")
    out += ["", "Where the sets of this study stand among the surviving combinations:", ""]
    out += ["| Set | Rank by sum | Sum | Costly pairs |", "|---|---|---|---|"]
    for label, combo in sets():
        _, total, costly, bad = judge(combo)
        if bad:
            out.append(f"| {label} ({combo_label(combo)}) | removed | {total:.2f} | {costly} |")
        else:
            rank = 1 + next(i for i, r in enumerate(surv) if r[0] == combo)
            out.append(f"| {label} ({combo_label(combo)}) | {rank} | {total:.2f} | {costly} |")
    return "\n".join(out)


def render_lead_change():
    surv = survivors()
    best = surv[0]
    out = [
        (
            "The best surviving combination (by sum) that holds each alternative of each study, "
            "and what it changes in the others. Best overall: "
            f"{combo_label(best[0])}, sum {best[1]:.2f}."
        ),
        "",
        "| Study | Held alternative | Best surviving combination | Sum | Behind the best by | Costly pairs |",
        "|---|---|---|---|---|---|",
    ]
    for s in ORDER:
        for a in alt_ids(s):
            top = next((r for r in surv if r[0][s] == a), None)
            if top is None:
                out.append(f"| {s} | {a} {name(s, a)} | none survives | | | |")
                continue
            combo, total, costly = top
            others = " ".join(f"{t} {combo[t]}" for t in ORDER if t != s)
            out.append(
                f"| {s} | {a} {name(s, a)} | {others} | {total:.2f} | {best[1] - total:.2f} | {costly} |"
            )
    return "\n".join(out)


def alternatives_block():
    """The Alternatives tables of the three study files, copied (the checker looks for each full
    alternative cell in the joint document)."""
    out = []
    for fname in STUDY_FILES:
        text = (HERE / fname).read_text()
        m = re.search(r"^## Alternatives\s*$(.*?)^## ", text, re.DOTALL | re.MULTILINE)
        if not m:
            raise JointError(f"{fname}: no Alternatives section")
        rows = [
            ln
            for ln in m.group(1).split("\n")
            if ln.startswith("|") and not re.fullmatch(r"[\s|:-]+", ln)
        ]
        out.append(f"From `{fname}`:")
        out.append("")
        rows = [r for r in rows if not r.startswith("| ID ")]
        out += ["| ID | Alternative | Version or commit | Kind |", "|---|---|---|---|"] + rows
        out.append("")
    return "\n".join(out).rstrip()


def check_verdict(text):
    """The `Joint verdict:` line must agree with the matrix for the recommended set: it says
    `not jointly feasible` and `differs` when the set holds an incompatible pair, and names
    `costly` when it holds a costly one. Returns 1 on a disagreement."""
    lines = [ln for ln in text.split("\n") if ln.startswith("Joint verdict:")]
    if len(lines) != 1:
        print(f"{DOC}: needs exactly one `Joint verdict:` line", file=sys.stderr)
        return 1
    verdict = lines[0].lower()
    _levels, _, costly, bad = judge(recommended())
    problems = []
    if bad and not ("not jointly feasible" in verdict and "differs" in verdict):
        problems.append(
            "the recommended set holds an incompatible pair, so the verdict must say it is not jointly feasible and that the joint recommendation differs"
        )
    if not bad and "strict reading" not in verdict:
        problems.append("the verdict must give the strict reading beside the matrix reading")
    if costly and "costly" not in verdict:
        problems.append("the recommended set holds a costly pair, which the verdict must name")
    for pr in problems:
        print(f"{DOC}: {pr}", file=sys.stderr)
    return 1 if problems else 0


BLOCK_NAMES = ["grid", "counts", "detail", "recommended", "ranking", "lead-change", "alternatives"]


def build_blocks():
    validate()
    return {
        "grid": render_grid(),
        "counts": render_counts(),
        "detail": render_detail(),
        "recommended": render_recommended(),
        "ranking": render_ranking(),
        "lead-change": render_lead_change(),
        "alternatives": alternatives_block(),
    }


def main(argv):
    try:
        blocks = build_blocks()
    except (JointError, tradelib.ValidationError) as e:
        print(f"invalid joint study: {e}", file=sys.stderr)
        return 1
    if not argv:
        for n in BLOCK_NAMES:
            b, e = tradelib.markers(n)
            print(f"{b}\n{blocks[n]}\n{e}")
        return 0
    path = Path(argv[1]) if len(argv) == 2 and argv[0] == "--check" else HERE / DOC
    if argv[0] == "--check" and len(argv) <= 2:
        if not path.exists():
            print(f"{path}: not found", file=sys.stderr)
            return 1
        text = path.read_text()
        bad = 0
        for n in BLOCK_NAMES:
            have = tradelib.extract(text, n)
            if have is None:
                print(f"{DOC}: marked lines for {n} not found", file=sys.stderr)
                bad = 1
            elif have != blocks[n]:
                print(f"{DOC}: {n} differs from the script output", file=sys.stderr)
                bad = 1
        bad |= check_verdict(text)
        if not bad:
            print(f"{DOC}: tables equal the script output")
        return bad
    if argv == ["--write"]:
        text = path.read_text()
        try:
            for n in BLOCK_NAMES:
                text = tradelib.splice(text, n, blocks[n])
        except tradelib.ValidationError as e:
            print(f"{DOC}: {e}", file=sys.stderr)
            return 1
        path.write_text(text)
        print(f"{DOC}: tables written")
        return 0
    print("usage: joint_scoring.py [--check [PATH] | --write]", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

"""Joint-view script of the WP6f hosted choices (TS-F1, TS-F2, TS-F3): joint-hosted-choices.md.

The compatibility matrix of every category of each study with each category of the others (cells
compatible, costly, incompatible, each with a reason), whether each set is feasible in the
disposable environment, and the best surviving set for each TS-F2 category, ranked by the sum of
TS-F1's and TS-F3's weighted scores less a penalty per costly pair. The scores are imported from
tsf1_scoring.py and tsf3_scoring.py, not retyped. TS-F2 was written in parallel (WP6f-U0, its
study at 8d054b39 on branch WP6f-U0, not on this branch), so its seven alternatives enter by id and
name, unscored: the sums rank TS-F1 and TS-F3 under each of them, and TS-F2's own recommendation
(B) is named as a constant. The sum is a reading aid; the ACE decides.

TS-F1 is conditioned on the store as its own study states ("Assumptions about the other studies"):
under a store that is a network service, A's score on H2 is 4 instead of 3.

Run from the repository root: uv run python docs/surface/studies/joint_scoring.py [--check | --write]
No argument prints the blocks. --check regenerates them and diffs them with joint-hosted-choices.md
(exit 1 on a difference or a missing marker); --write splices them in. Standard library only;
tradelib.py is WP2's, imported unedited.
"""

import difflib
import itertools
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "trade-studies"))
sys.path.insert(0, str(HERE))

import tradelib
import tsf1_scoring
import tsf3_scoring

DOC = "joint-hosted-choices.md"
PENALTY = 0.10  # per costly pair; the ACE's to change
LEVEL = {"c": "compatible", "k": "costly", "x": "incompatible"}
RECOMMENDED = {"TS-F1": "C", "TS-F3": "Q"}  # the studies' own recommendations

F1 = tsf1_scoring.STUDY
F3 = tsf3_scoring.STUDY

# TS-F2's alternatives as WP6f-U0's study names them (tsf2-shared-store.md, branch WP6f-U0 at 8d054b39,
# "Alternatives"), with whether the store is reached over the network (which conditions TS-F1's A on
# H2, per TS-F1's assumptions). TS-F2's scores are not imported: the study was not on this branch.
F2 = [
    ("A", "Records store and files in git, as is", False),
    ("B", "Git store with a shared version ref", False),
    ("C", "RDF quad store (Jena Fuseki, TDB2)", True),
    ("D", "SQL store (PostgreSQL)", True),
    ("E", "Flexo MMS", True),
    ("F", "Versioned SQL store (Dolt)", True),
    ("G", "S3-compatible object store", True),
]
# The source is U0's study: if it changes, update F2, F2_NETWORK and F2_RECOMMENDED here and the
# hand-typed TS-F2 row of "The studies' own recommendations" in joint-hosted-choices.md together.
F2_RECOMMENDED = "B"  # TS-F2's own recommendation (WP6f-U0 at 8d054b39), robust in that study
F2_NAMES = {g: n for g, n, _ in F2}
F2_NETWORK = {g: net for g, _, net in F2}

c, k, x = "c", "k", "x"

# MATRIX[(study X, study Y)][x id] = [(level, reason) per category of Y, in Y's order].
MATRIX = {
    ("TS-F1", "TS-F2"): {
        "A": [
            (
                k,
                "the filesystem is in memory and lost on stop: the repository needs an NFS mount and one instance",
            ),
            (
                k,
                "one writer with a persistent disk: on a managed container only an NFS mount with the instance count held at one",
            ),
            (
                k,
                "the RDF server with its own disk is a second deployment beside a scale-to-zero service",
            ),
            (c, "a managed SQL service is reached over the network"),
            (k, "Flexo's stack of services runs beside the container as a second deployment"),
            (k, "a Dolt server with its own disk is a second deployment, or the vendor's hosting"),
            (c, "the provider's object store is reached over the network"),
        ],
        "B": [
            (
                x,
                "no disk and no process between invocations: no working tree persists and nothing serialises writes",
            ),
            (
                x,
                "no persistent disk for the one writer the version ref needs (TS-F2's own trigger)",
            ),
            (k, "every invocation reaches the RDF server and reloads the instance"),
            (k, "every invocation opens a connection to the SQL store and reloads the instance"),
            (k, "every invocation reaches Flexo's services and reloads the instance"),
            (k, "every invocation reaches the Dolt server and reloads the instance"),
            (k, "every invocation reloads the instance from the object store"),
        ],
        "C": [
            (c, "the repository sits on the machine's disk beside one process"),
            (
                c,
                "the one writer and its repository sit on the machine's disk; a push to a remote backs it up",
            ),
            (c, "the RDF server runs as a second container on the same machine"),
            (c, "a SQL server runs as a second container, or a managed one is reached"),
            (
                k,
                "Flexo's several services on one small machine are memory and upkeep the operator carries",
            ),
            (c, "the Dolt server runs as a second container on the same machine"),
            (c, "a provider's object store is reached, or an S3-compatible server runs beside it"),
        ],
        "D": [
            (c, "the repository sits on a volume attached to the one instance"),
            (c, "the one writer holds its repository on an attached volume"),
            (k, "the RDF server is a second service with its own volume"),
            (c, "the providers offer managed Postgres beside the service"),
            (k, "Flexo's services are several more services to deploy and pay for"),
            (k, "the Dolt server is a second service with its own volume"),
            (c, "an object store is reached over the network"),
        ],
        "E": [
            (c, "the repository sits on the operator's disk as for C"),
            (c, "the one writer and its repository on the operator's disk as for C"),
            (c, "the RDF server runs beside it as for C"),
            (c, "a SQL server runs beside it as for C"),
            (k, "Flexo's services on the operator's hardware, as for C"),
            (c, "the Dolt server runs beside it as for C"),
            (c, "an S3-compatible server runs beside it, or a provider's is reached"),
        ],
    },
    ("TS-F1", "TS-F3"): {
        "A": [
            (c, "the app verifies the provider's tokens; a hosted provider needs no service"),
            (
                c,
                "the app is the resource server and publishes its metadata; a hosted provider needs no service",
            ),
            (c, "the platform's proxy (IAP) asserts the identity to the service"),
            (c, "the app verifies the operator's signature"),
            (
                x,
                "a hosted instance with a typed name as identity cannot stop one identity acting as another",
            ),
        ],
        "B": [
            (
                k,
                "each invocation verifies the token; the provider's keys are fetched on every cold start",
            ),
            (
                k,
                "the metadata endpoint and token verification run per invocation, keys fetched on cold starts",
            ),
            (c, "the platform's authoriser asserts the identity"),
            (c, "each invocation verifies the operator's signature with a configured key"),
            (x, "a hosted instance with a typed name as identity, as for A"),
        ],
        "C": [
            (c, "the app verifies tokens; the provider is hosted, or runs as a second container"),
            (
                c,
                "the app is the resource server; the provider is hosted, or runs as a second container",
            ),
            (
                k,
                "a plain machine has no platform identity; a proxy service must be put in front (Cloudflare Access)",
            ),
            (c, "the app verifies the operator's signature"),
            (x, "a hosted instance with a typed name as identity, as for A"),
        ],
        "D": [
            (c, "the app verifies the provider's tokens"),
            (c, "the app is the resource server and publishes its metadata"),
            (k, "the PaaS gives no identity proxy; one must be put in front"),
            (c, "the app verifies the operator's signature"),
            (x, "a hosted instance with a typed name as identity, as for A"),
        ],
        "E": [
            (c, "the app verifies tokens; the provider is hosted or runs beside it"),
            (c, "the app is the resource server; the provider is hosted or runs beside it"),
            (k, "an own server has no platform identity; a proxy service must be put in front"),
            (c, "the app verifies the operator's signature"),
            (x, "a hosted instance with a typed name as identity, as for A"),
        ],
    },
    ("TS-F2", "TS-F3"): {
        g: [
            (
                (
                    k,
                    "Flexo's own JWT authentication is a second identity system beside TS-F3's (TS-F2's C11); the surface must be its only writer",
                )
                if g == "E"
                else (
                    c,
                    "the store records the actor and role the surface passes through the step and recognises no identity",
                )
            )
            for _ in F3.alternatives
        ]
        for g, _, _ in F2
    },
}

# Whether each category can be set up in the disposable environment (no account, no charge), with
# the local counterpart that stands in. Keys are (study, id).
DISPOSABLE = {
    ("TS-F1", "A"): (c, "the same image under a local container runtime"),
    ("TS-F1", "B"): (k, "the provider's emulator, not the hosted artefact"),
    ("TS-F1", "C"): (c, "the same image and compose file under a local container runtime"),
    ("TS-F1", "D"): (c, "the same image under a local container runtime"),
    ("TS-F1", "E"): (c, "the same image and compose file under a local container runtime"),
    ("TS-F2", "A"): (c, "a repository in a temporary directory"),
    ("TS-F2", "B"): (
        c,
        "a repository in a temporary directory, nothing outside the uv environment",
    ),
    ("TS-F2", "C"): (c, "Fuseki in a local container (a JVM)"),
    ("TS-F2", "D"): (c, "PostgreSQL in a local container, or SQLite as its local form"),
    ("TS-F2", "E"): (
        k,
        "Flexo's stack of services in local containers, the heaviest set to start in CI",
    ),
    ("TS-F2", "F"): (c, "the Dolt server in a local container"),
    ("TS-F2", "G"): (
        k,
        "a local S3-compatible server whose refusal of a stale If-Match is not verified (TS-F2)",
    ),
    ("TS-F3", "P"): (
        c,
        "a provider or mock OIDC server in a local container, issuing marked test identities",
    ),
    ("TS-F3", "Q"): (
        c,
        "a provider in a local container speaking the MCP profile (Keycloak marks it experimental)",
    ),
    ("TS-F3", "R"): (
        x,
        "no local counterpart: the platform's header must be faked, which is not the hosted path",
    ),
    ("TS-F3", "S"): (c, "a test issuer mints tokens marked synthetic"),
    ("TS-F3", "T"): (c, "a flag; but it serves only the local form"),
}


def f1_totals(network):
    """TS-F1's totals, with A's H2 at 4 under a store that is a network service."""
    if not network:
        return tradelib.totals(F1)
    rows = cell_override(F1, "A", "H2", 4)
    return tradelib.totals(rows)


def cell_override(study, alt_id, crit_id, value):
    ci = [cr.id for cr in study.criteria].index(crit_id)
    scores = {a: list(cells) for a, cells in study.scores.items()}
    reason = scores[alt_id][ci][1]
    scores[alt_id][ci] = (value, reason + " (conditioned: a network store)")
    return tradelib.Study(study.criteria, study.alternatives, scores)


def level(pair, row, col_index):
    return MATRIX[pair][row][col_index]


def f2_index(g):
    return next(i for i, (gg, _, _) in enumerate(F2) if gg == g)


def f3_index(p):
    return [a.id for a in F3.alternatives].index(p)


def f1_index(a):
    return [al.id for al in F1.alternatives].index(a)


def pairs_of(a, g, p):
    return [
        ("TS-F1 with TS-F2", level(("TS-F1", "TS-F2"), a, f2_index(g))),
        ("TS-F1 with TS-F3", level(("TS-F1", "TS-F3"), a, f3_index(p))),
        ("TS-F2 with TS-F3", level(("TS-F2", "TS-F3"), g, f3_index(p))),
    ]


def joint_level(levels):
    if x in levels:
        return x
    if k in levels:
        return k
    return c


def disposable_level(a, g, p):
    return joint_level(
        [DISPOSABLE[("TS-F1", a)][0], DISPOSABLE[("TS-F2", g)][0], DISPOSABLE[("TS-F3", p)][0]]
    )


def combos():
    """Every (a, g, p) with its sum, costly count, joint level and disposable level."""
    f3t = tradelib.totals(F3)
    out = []
    for g, _, net in F2:
        f1t = f1_totals(net)
        for a in [al.id for al in F1.alternatives]:
            for p in [al.id for al in F3.alternatives]:
                lv = [lvl for _, (lvl, _) in pairs_of(a, g, p)]
                n_costly = lv.count(k)
                s = f1t[a] + f3t[p]
                out.append(
                    {
                        "a": a,
                        "g": g,
                        "p": p,
                        "sum": s,
                        "pen": s - PENALTY * n_costly,
                        "costly": n_costly,
                        "level": joint_level(lv),
                        "disp": disposable_level(a, g, p),
                    }
                )
    return out


def best(rows):
    """The best surviving row (not incompatible, feasible in the disposable environment) by the
    penalised sum, ties by the plain sum then by ids."""
    ok = [r for r in rows if r["level"] != x and r["disp"] != x]
    ok.sort(key=lambda r: (-round(r["pen"], 9), -round(r["sum"], 9), r["a"], r["g"], r["p"]))
    return ok[0] if ok else None


# ---------------------------------------------------------------- rendering


def name1(a):
    return f"{a} { {al.id: al.name for al in F1.alternatives}[a] }"


def name3(p):
    return f"{p} { {al.id: al.name for al in F3.alternatives}[p] }"


def name2(g):
    return f"{g} {F2_NAMES[g]}"


def render_grid():
    out = []
    specs = [
        (
            ("TS-F1", "TS-F2"),
            [al.id for al in F1.alternatives],
            [g for g, _, _ in F2],
            name1,
            name2,
        ),
        (
            ("TS-F1", "TS-F3"),
            [al.id for al in F1.alternatives],
            [al.id for al in F3.alternatives],
            name1,
            name3,
        ),
        (
            ("TS-F2", "TS-F3"),
            [g for g, _, _ in F2],
            [al.id for al in F3.alternatives],
            name2,
            name3,
        ),
    ]
    for (sx, sy), rows, cols, nx, ny in specs:
        out.append(f"{sx} (rows) by {sy} (columns):")
        out.append("")
        head = [f"{sx} \\ {sy}"] + [f"{sy} {ny(cc)}" for cc in cols]
        out.append("| " + " | ".join(head) + " |")
        out.append("|" + "---|" * len(head))
        for r in rows:
            cells = [LEVEL[MATRIX[(sx, sy)][r][i][0]] for i in range(len(cols))]
            out.append("| " + " | ".join([f"{sx} {nx(r)}"] + cells) + " |")
        out.append("")
    counts = {lv: 0 for lv in LEVEL}
    for pair in MATRIX.values():
        for cells in pair.values():
            for lv, _ in cells:
                counts[lv] += 1
    total = sum(counts.values())
    out.append(
        f"Cells: {total}; compatible {counts[c]}, costly {counts[k]}, incompatible {counts[x]}."
    )
    return "\n".join(out)


def render_reasons():
    out = ["| Pair | Row | Column | Level | Reason |", "|---|---|---|---|---|"]
    for (sx, sy), rows in MATRIX.items():
        cols = [g for g, _, _ in F2] if sy == "TS-F2" else [al.id for al in F3.alternatives]
        for r, cells in rows.items():
            for cc, (lv, why) in zip(cols, cells):
                out.append(f"| {sx} with {sy} | {r} | {cc} | {LEVEL[lv]} | {why} |")
    out += [
        "",
        "| Study | Category | In the disposable environment | Local counterpart |",
        "|---|---|---|---|",
    ]
    for (st, i), (lv, why) in DISPOSABLE.items():
        out.append(
            f"| {st} | {i} | {'feasible' if lv == c else ('costly' if lv == k else 'not feasible')} | {why} |"
        )
    return "\n".join(out)


def render_conditional():
    rows = combos()
    a0, p0 = RECOMMENDED["TS-F1"], RECOMMENDED["TS-F3"]
    out = [
        (
            f"The recommended TS-F1 {name1(a0)} and TS-F3 {name3(p0)} with each TS-F2 alternative, and the "
            f"best surviving set under that alternative (by TS-F1's plus TS-F3's weighted score, less "
            f"{PENALTY:.2f} per costly pair; incompatible sets and sets not feasible in the disposable "
            "environment removed). TS-F1 is conditioned on the store as its study states."
        ),
        "",
        "| TS-F2 alternative | Recommended set: pairs (F1-F2, F1-F3, F2-F3) | Joint | Disposable | Sum | Best surviving set | Its sum (penalised) | Same as recommended? |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for g, _, _ in F2:
        rec = next(r for r in rows if r["a"] == a0 and r["g"] == g and r["p"] == p0)
        prs = ", ".join(LEVEL[lv] for _, (lv, _) in pairs_of(a0, g, p0))
        b = best([r for r in rows if r["g"] == g])
        same = "yes" if (b["a"], b["p"]) == (a0, p0) else f"no: TS-F1 {b['a']}, TS-F3 {b['p']}"
        disp = {c: "feasible", k: "costly", x: "not feasible"}[rec["disp"]]
        mark = " (TS-F2's recommendation)" if g == F2_RECOMMENDED else ""
        out.append(
            f"| {name2(g)}{mark} | {prs} | {LEVEL[rec['level']]} | {disp} | {rec['sum']:.2f} | "
            f"TS-F1 {b['a']}, TS-F3 {b['p']} | {b['sum']:.2f} ({b['pen']:.2f}) | {same} |"
        )
    return "\n".join(out)


def render_lead_change():
    rows = combos()
    out = [
        (
            "For each category of TS-F1 and TS-F3 held in place, the best surviving set under each "
            "TS-F2 alternative, and how far it falls behind the best under that TS-F2 alternative "
            "(penalised sums)."
        ),
        "",
    ]
    head = ["Study", "Held category"] + [f"under {g}" for g, _, _ in F2]
    out += ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for study, ids, key, nm in (
        ("TS-F1", [al.id for al in F1.alternatives], "a", name1),
        ("TS-F3", [al.id for al in F3.alternatives], "p", name3),
    ):
        for i in ids:
            cells = []
            for g, _, _ in F2:
                top = best([r for r in rows if r["g"] == g])
                held = best([r for r in rows if r["g"] == g and r[key] == i])
                if held is None:
                    cells.append("none survives")
                else:
                    other = held["p"] if key == "a" else held["a"]
                    lab = f"TS-F3 {other}" if key == "a" else f"TS-F1 {other}"
                    cells.append(f"{lab}, behind by {top['pen'] - held['pen']:.2f}")
            out.append("| " + " | ".join([study, nm(i)] + cells) + " |")
    return "\n".join(out)


def render_verdict():
    rows = combos()
    a0, p0, g0 = RECOMMENDED["TS-F1"], RECOMMENDED["TS-F3"], F2_RECOMMENDED
    pair13 = level(("TS-F1", "TS-F3"), a0, f3_index(p0))[0]
    by_level = {c: [], k: [], x: []}
    moves = []
    for g, _, _ in F2:
        rec = next(r for r in rows if r["a"] == a0 and r["g"] == g and r["p"] == p0)
        lv = (
            x
            if (rec["level"] == x or rec["disp"] == x)
            else (k if k in (rec["level"], rec["disp"]) else c)
        )
        by_level[lv].append(g)
        b = best([r for r in rows if r["g"] == g])
        if (b["a"], b["p"]) != (a0, p0):
            moves.append(f"under TS-F2 {g} the best set is TS-F1 {b['a']} with TS-F3 {b['p']}")
    rec0 = next(r for r in rows if r["a"] == a0 and r["g"] == g0 and r["p"] == p0)
    lv0 = next(lv for lv in (c, k, x) if g0 in by_level[lv])
    best0 = best([r for r in rows if r["g"] == g0])
    word0 = {
        c: "jointly feasible and compatible",
        k: "jointly feasible but costly",
        x: "not jointly feasible",
    }[lv0]
    same0 = (
        "and it is the best surviving set under that store"
        if (best0["a"], best0["p"]) == (a0, p0)
        else f"and the joint recommendation differs: TS-F1 {best0['a']} with TS-F3 {best0['p']}"
    )

    def lst(gs):
        return ", ".join(f"TS-F2 {g}" for g in gs) if gs else "none"

    return (
        f"Joint verdict: the recommended set TS-F1 {a0}, TS-F2 {g0}, TS-F3 {p0} is {word0} "
        f"(sum of TS-F1 and TS-F3 {rec0['sum']:.2f}), in the disposable environment as hosted, {same0}. "
        f"TS-F1 {a0} with TS-F3 {p0} is {LEVEL[pair13]} as a pair; with the other stores the pair is "
        f"compatible and feasible under {lst(by_level[c])}, costly under {lst(by_level[k])} and "
        f"incompatible under {lst(by_level[x])}. "
        + (
            "What changes with the store: " + "; ".join(moves) + "."
            if moves
            else "No TS-F2 alternative moves the best set away from the recommended one."
        )
    )


def build_blocks():
    for s in (F1, F3):
        tradelib.validate(s)
    return {
        "grid": render_grid(),
        "reasons": render_reasons(),
        "conditional": render_conditional(),
        "lead-change": render_lead_change(),
        "verdict": render_verdict(),
    }


BLOCKS = ("grid", "reasons", "conditional", "lead-change", "verdict")


def main(argv):
    blocks = build_blocks()
    if not argv:
        for nm in BLOCKS:
            b, e = tradelib.markers(nm)
            print(f"{b}\n{blocks[nm]}\n{e}")
        return 0
    path = HERE / DOC
    if argv == ["--check"]:
        text = path.read_text()
        bad = 0
        for nm in BLOCKS:
            have = tradelib.extract(text, nm)
            if have is None:
                print(f"{DOC}: marked lines for {nm} not found", file=sys.stderr)
                bad = 1
            elif have != blocks[nm]:
                diff = difflib.unified_diff(
                    have.split("\n"), blocks[nm].split("\n"), "view", "script", lineterm=""
                )
                print(f"{DOC}: {nm} differs from the script output", file=sys.stderr)
                print("\n".join(diff), file=sys.stderr)
                bad = 1
        for study_doc, mod in (
            ("tsf1-hosting-platform.md", F1),
            ("tsf3-identity-provider-and-binding.md", F3),
        ):
            have = tradelib.extract((HERE / study_doc).read_text(), "result")
            if have != tradelib.render_result(mod):
                print(
                    f"{DOC}: {study_doc} result differs from the scores imported", file=sys.stderr
                )
                bad = 1
        if not bad:
            print(f"{DOC}: tables equal the script output; the verdict agrees with the matrix")
        return bad
    if argv == ["--write"]:
        text = path.read_text()
        for nm in BLOCKS:
            text = tradelib.splice(text, nm, blocks[nm])
        path.write_text(text)
        print(f"{DOC}: tables written")
        return 0
    print("usage: joint_scoring.py [--check | --write]", file=sys.stderr)
    return 2


assert set(itertools.chain(*[[a.id for a in F1.alternatives]])) == set(MATRIX[("TS-F1", "TS-F2")])

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

"""Scoring script of TS-E1, the trade study of WP6e's test plan (the chief engineer's direction of
24 Dec 07:44, `work-packages/WP6e-decisions.md`).

A design is a set of WP6d's scenarios (`SC-F.1` split by process kind) run for 1 to 3 passes. The script
reads which success tests each scenario carries from the frozen coverage matrix
(`docs/user-testing/scenarios.md`, section 8.1), enumerates the designs, prunes them by the stated rules,
computes the metrics from the stated rates, finds the Pareto set, the coverage-per-agent-day hull and
its knee, and sweeps the weights and the findings model.

Run from the repository root:
  python docs/user-testing/studies/ts-e1/ts_e1_scoring.py            print the marked blocks
  python docs/user-testing/studies/ts-e1/ts_e1_scoring.py --write    write the blocks, table and chart
  python docs/user-testing/studies/ts-e1/ts_e1_scoring.py --check    diff them (exit 1 on a difference)
  uv run --frozen --with 'tradespace==0.3.0' python <this file> --fit    the tradespace fit (ts_e1_fit.json)
Every mode except --fit uses the standard library only.
"""

import csv
import difflib
import hashlib
import io
import json
import random
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SCENARIOS = ROOT / "docs/user-testing/scenarios.md"
STUDY, TABLE = HERE / "ts-e1-test-plan.md", HERE / "ts_e1_designs.csv"
CHART, FIT = HERE / "ts_e1_pareto.svg", HERE / "ts_e1_fit.json"
FIT_COMMAND = (
    "uv run --frozen --with 'tradespace==0.3.0' python "
    + str(Path(__file__).resolve().relative_to(ROOT))
    + " --fit"
)

# ---------------------------------------------------------------- inputs, each with its source
SHORT = {"SC-F.1/heavy": "F.h", "SC-F.1/light": "F.l", "SC-F.1/agentic": "F.a"}
CRITERIA = [f"UC-{n}" for n in range(1, 30)]
# Tier 3: what the chief engineer said he needs (MISSION-decisions.md, Mon 21 Dec); tier 2: a
# criterion of every persona (criteria.md section 1.1, row "All") or one resting on the mission's
# definition of good or its "bring your own" claim; tier 1: the rest.
TIER3 = {
    "UC-1": "19:16 set, operate, produce, maintain",
    "UC-2": "19:21 DEER and CA/CP; 19:19 maintained collectively",
    "UC-3": "19:19 built and maintained collectively",
    "UC-4": "19:19 hosted; local an option, not a requirement",
    "UC-5": "19:27 onboarding materials; mission R-16",
    "UC-8": "19:29 leaving statuses at draft is a success",
    "UC-12": "19:14 a lit review with a process imposed on the glossary",
    "UC-13": "19:14 and 19:16 a useful data product a reader can trust",
}
TIER2 = {f"UC-{n}": "criteria.md 1.1, All" for n in range(24, 30)}
TIER2 |= {"UC-6": "mission definition of good", "UC-17": "the bring-your-own claim (R-3, R-5)"}
TIER_WEIGHT = {3: 3.0, 2: 2.0, 1: 1.0}  # judgement (the study's author): a ratio of 3 to 2 to 1


def tier(c):
    return 3 if c in TIER3 else 2 if c in TIER2 else 1


# Product work a scenario cannot run without (each a row of future-work.md or a recorded need), in
# units of about 600 changed lines. J marks the author's judgement; the rule is in the study.
WORK = {
    "FW-9": (6.0, "FW-9: 10 SCAT coding actions at U24b's 2 per unit, plus 1 for the codec (J)"),
    "FW-20": (1.0, "FW-20 for one pairing (heavy-glossary), as WP6b-2's B4 builds one (J)"),
    "FW-18v": (1.0, "FW-18's version resolution for an ANT revision, one unit (J)"),
    "SN-13": (1.0, "SN-13: the ANT entry states its claims, so UC-23's third case runs (J)"),
}
NEEDS = {"SC-1.1": ["FW-9"], "SC-1.2": ["FW-9"], "SC-1.3": ["FW-9"], "SC-3.2": ["FW-20"]}
NEEDS["SC-2.2"] = ["FW-18v", "SN-13"]
UNIT_TESTS = 23  # success tests judged per unit: WP6e U2 runs F.1/heavy, F.1/light, SC-3.1 (6+6+11)
BIND_PER_UNIT = 3  # scenarios bound per unit: WP6e U1 binds three
RECORDS_UNITS = 1.0  # WP6e U5
AGENT_DAYS_PER_UNIT = 1.0  # WP6b-2 default 12: five units, about 5 agent-days
UNIT_HOURS = 138 / 60  # median first commit to merge, 61 unit merges, 22-24 Dec (rule: study s. 8)
GATE_HOURS = 52 / 60  # driver-log 23 Dec 00:05: a quick check took 52 minutes
CONCURRENCY = 4  # driver-log 20 Dec 09:00: 4 to 8 agents working (the low end)
Q_LOW, Q_HIGH = 1 / 6, 30 / 39  # WP8-CI1 first reviews (1 of 6); WP6b-1 22 Dec 13:43, per round
Q1 = (Q_LOW + Q_HIGH) / 2  # judgement: the midpoint of the two records, swept below
DECAY = 0.5  # judgement: the midpoint of 0 (WP8-CI1-H1 fixed in round 2) and 1 (WP6b-1), swept
DRAWS, SEED = 1000, 0


def read_matrix(path=SCENARIOS):
    """The 'Carries' cells of section 8.1, SC-F.1 split into its three variants."""
    sec = path.read_text().split("### 8.1")[1].split("### 8.2")[0]
    head = next(ln for ln in sec.splitlines() if ln.startswith("| Scenario"))
    cols = [c.strip() for c in head.strip("|").split("|")][1:]
    carry = {}
    for ln in (ln for ln in sec.splitlines() if ln.startswith("| SC-")):
        cells = [c.strip() for c in ln.strip("|").split("|")]
        carry[cells[0]] = {cols[i] for i, x in enumerate(cells[1:]) if x == "x"}
    f1 = carry.pop("SC-F.1")
    for kind in ("heavy", "light", "agentic"):
        carry[f"SC-F.1/{kind}"] = set(f1)
    return carry


CARRY = read_matrix()
SCEN = sorted(CARRY)
TESTS = {s: len(CARRY[s]) for s in SCEN}


def short(s):
    return SHORT.get(s, s[3:])


def coverage(st):
    """Criterion ids met by a set (V-2 with the coverage conditions, criteria.md 1.2 and 1.3)."""
    got = set().union(*(CARRY[s] for s in st)) if st else set()
    out = {f"UC-{c}" for c in got if c[0].isdigit() and c not in ("1a", "1b", "1c", "1d", "4", "5")}
    use = "SC-1.2" in st or "SC-3.1" in st  # all four acts of UC-1 in one instance
    if use:
        out.add("UC-1")
    if use and "SC-3.2" in st and "SC-3.3" in st:  # UC-4 (i) and (ii)
        out.add("UC-4")
    kinds = {"SC-F.1/heavy", "SC-F.1/light"} <= set(st)
    if kinds and ("SC-F.1/agentic" in st or "SC-3.1" in st):  # ACE, 23 Dec 20:58
        out.add("UC-5")
    return out


def weight_vector(tw=TIER_WEIGHT):
    """Exact weights (fractions), so equal weighted coverage compares equal in the Pareto test."""
    w = {c: Fraction(str(tw[tier(c)])) for c in CRITERIA}
    total = sum(w.values())
    return {c: v / total for c, v in w.items()}


def wall(units):
    return 0.0 if units <= 0 else max(min(units, 1.0), units / CONCURRENCY) * UNIT_HOURS


def metrics(st, n, q1=Q1, decay=DECAY):
    work = sorted({w for s in st for w in NEEDS.get(s, [])})
    pw = sum(WORK[w][0] for w in work)
    sizes = [TESTS[s] / UNIT_TESTS for s in st]
    load = sum(sizes)
    found = [q1 * load * decay**k for k in range(n)]
    bind = len(st) / BIND_PER_UNIT + (TESTS["SC-1.1"] / UNIT_TESTS if "SC-1.1" in st else 0)
    units = pw + bind + n * load + sum(found[:-1]) + RECORDS_UNITS
    pass_h = max(max(sizes), load / CONCURRENCY) * UNIT_HOURS
    first = (wall(pw) + (GATE_HOURS if pw else 0) + wall(bind) + n * pass_h) + sum(
        wall(f) + GATE_HOURS for f in found[:-1]
    )
    days, cal = units * AGENT_DAYS_PER_UNIT, first + wall(RECORDS_UNITS)
    pw *= AGENT_DAYS_PER_UNIT
    return {
        "work": work,
        "pw": pw,
        "days": days,
        "found": sum(found),
        "standing": found[-1],
        "first": first,
        "calendar": cal,
    }


def enumerate_sets():
    """Every set of the 16 runs, kept by rule R1 (UC-1 carried) and R2 (no run adds nothing)."""
    counts = {"sets": 2 ** len(SCEN) - 1, "r1": 0, "r2": 0}
    sets = []
    for mask in range(1, 2 ** len(SCEN)):
        st = [s for i, s in enumerate(SCEN) if mask >> i & 1]
        if "SC-1.2" not in st and "SC-3.1" not in st:
            continue
        counts["r1"] += 1
        cov = coverage(st)
        if any(coverage([x for x in st if x != s]) == cov for s in st):
            continue
        counts["r2"] += 1
        bits = sum(1 << CRITERIA.index(c) for c in cov)
        sets.append((mask, st, tuple(c for c in CRITERIA if c in cov), bits))  # in a fixed order
    return sets, counts


SETS, COUNTS = enumerate_sets()


def enumerate_designs(q1=Q1, decay=DECAY):
    """The kept sets times 1 to 3 passes, with their metrics."""
    designs = []
    for mask, st, cov, bits in SETS:
        for n in (1, 2, 3):
            d = {"id": f"D{mask:04x}p{n}", "set": st, "n": n, "cov": cov, "bits": bits}
            d["raw"] = len(cov)
            d.update(metrics(st, n, q1, decay))
            designs.append(d)
    return designs, COUNTS


def wsum(d, w):
    """Weighted coverage: exact for the tier weights; for the random (float) weights, summed in the
    criteria's fixed order (d["cov"] is kept in that order), so equal sets give equal sums."""
    return sum(w[c] for c in d["cov"])


def costs(d):
    return (d["days"], d["standing"], d["first"])


def objectives(d, w):
    """Larger is better on every entry."""
    return (wsum(d, w), -d["days"], -d["standing"], -d["first"])


def pareto(designs, w):
    """Non-dominated designs on (weighted coverage, agent-days, standing findings, first use)."""
    keyed = sorted(((objectives(d, w), d) for d in designs), key=lambda p: p[0], reverse=True)
    front = []
    for o, d in keyed:
        if not any(all(a >= b for a, b in zip(fo, o)) and fo != o for fo, _ in front):
            front.append((o, d))
    return [d for _, d in front]


def rivals(designs, o):
    """Designs no worse than o on the three costs: only these can dominate o, whatever the weights."""
    c, b = costs(o), o["bits"]
    return [
        d
        for d in designs
        if d is not o
        and all(a <= x for a, x in zip(costs(d), c))
        and not (d["bits"] & ~b == 0 and d["bits"] != b)  # fewer criteria: never ahead
    ]


def dominated(o, riv, w):
    wo, co = wsum(o, w), costs(o)
    return any(wsum(r, w) >= wo and (wsum(r, w) > wo or costs(r) != co) for r in riv)


def hull_candidates(designs):
    """Per pass count, the designs no other of that pass count beats on criteria (superset) and
    agent-days at once: the only possible hull vertices, whatever the weights."""
    out = {}
    for n in (1, 2, 3):
        keep = []
        ours = sorted(
            (d for d in designs if d["n"] == n),
            key=lambda d: (d["days"], -d["raw"], d["standing"], d["first"]),
        )
        seen = set()
        for d in ours:
            if d["bits"] in seen:  # an equal set of criteria for no fewer agent-days
                continue
            seen.add(d["bits"])
            if not any(d["bits"] & ~k["bits"] == 0 for k in keep):  # keep is sorted by days
                keep.append(d)
        out[n] = keep
    return out


def hull(cands, w):
    """Upper-left hull of (agent-days, weighted coverage): the most coverage per agent-day."""
    ys = {}
    for d in cands:
        if d["bits"] not in ys:
            ys[d["bits"]] = wsum(d, w)
    pts = sorted(cands, key=lambda d: (d["days"], -ys[d["bits"]], d["standing"], d["first"]))
    best = []
    for d in pts:
        x, y = d["days"], ys[d["bits"]]
        if best and y <= best[-1][1] + 1e-12:
            continue
        while len(best) >= 2:
            (x1, y1, _), (x2, y2, _) = best[-2], best[-1]
            if (x2 - x1) * (y - y1) - (y2 - y1) * (x - x1) >= 0:
                best.pop()
            else:
                break
        best.append((x, y, d))
    return [d for _, _, d in best]


def knee(vertices, w):
    """The hull vertex farthest above the chord from its first to its last vertex (normalised)."""
    (x0, y0), (x1, y1) = [(v["days"], wsum(v, w)) for v in (vertices[0], vertices[-1])]

    def lift(v):
        return (wsum(v, w) - y0) / ((y1 - y0) or 1) - (v["days"] - x0) / ((x1 - x0) or 1)

    return max(vertices, key=lift)


# ---------------------------------------------------------------- options at the knees
OPTIONS = {  # name: design id (the study says which knee each sits at)
    "A Own use": "D0220p2",
    "B Breadth": "Dc7e8p1",
    "C Balanced": "D05e8p2",
    "D Certainty": "D05e8p3",
    "E All 29": "Dd7fdp2",
}
REFERENCE = {"WP6e draft": "Dc020p2"}  # the lean scope as drafted (573a486f): SC-F.1 x2, SC-3.1
TIER_SWEEP = ((1, 1, 1), (2, 1, 1), (3, 2, 1), (5, 2, 1), (9, 3, 1), (1, 2, 3), (3, 1, 0.01))


def fmt(x, nd=2):
    return f"{x:.{nd}f}"


def names(d):
    return " ".join(short(s) for s in d["set"])


def relaxed(d):
    return ", ".join(c for c in CRITERIA if c not in d["cov"]) or "none"


HEAD = (
    "| Design | Runs | Passes | Criteria (of 29) | Weighted | Agent-days | Of which product work "
    "| Standing blocking findings | Hours to first use |\n|---|---|---|---|---|---|---|---|---|"
)


def row(d, w, bold=False):
    i = f"**{d['id']}**" if bold else d["id"]
    return (
        f"| {i} | {names(d)} | {d['n']} | {d['raw']} | {fmt(wsum(d, w), 3)} | {fmt(d['days'], 1)} "
        f"| {fmt(d['pw'], 0)} | {fmt(d['standing'])} | {fmt(d['first'], 1)} |"
    )


def block_designs(designs, counts):
    out = ["| Scenario | Success tests carried | Product work it needs (units) |", "|---|---|---|"]
    for s in SCEN:
        need = ", ".join(f"{w} ({fmt(WORK[w][0], 0)})" for w in NEEDS.get(s, [])) or "none"
        out.append(f"| {s} | {TESTS[s]} | {need} |")
    out += ["", "| Product work | Units | Rule |", "|---|---|---|"]
    out += [f"| {k} | {fmt(u, 0)} | {why} |" for k, (u, why) in WORK.items()]
    out += [
        "",
        (
            f"Sets of the 16 runs: {counts['sets']}. Rule R1 (UC-1 carried) keeps {counts['r1']}. "
            f"Rule R2 (no run that adds nothing) keeps {counts['r2']}. "
            f"Times 1 to 3 passes: **{len(designs)} designs**."
        ),
    ]
    return "\n".join(out)


def block_rates():
    out = ["| Rate | Value | Source |", "|---|---|---|"]
    rates = [
        ("Success tests judged per unit", UNIT_TESTS, "WP6e U2: three runs carrying 6+6+11"),
        ("Scenarios bound per unit", BIND_PER_UNIT, "WP6e U1 binds three"),
        ("Agent-days per unit", AGENT_DAYS_PER_UNIT, "WP6b-2 default 12: 5 units, 5 agent-days"),
        ("Hours per unit (wall clock)", fmt(UNIT_HOURS), "median of 61 unit merges, 22-24 Dec"),
        ("Hours per gate", fmt(GATE_HOURS), "driver-log 23 Dec 00:05"),
        ("Units run at once", CONCURRENCY, "driver-log 20 Dec 09:00 (low end of 4 to 8)"),
        ("q1, low record", fmt(Q_LOW, 3), "WP8-CI1: 1 of 6 first reviews blocked"),
        ("q1, high record", fmt(Q_HIGH, 3), "WP6b-1 22 Dec 13:43: 30 failed of 39 rounds"),
        ("q1, used", fmt(Q1, 3), "judgement: the midpoint (swept)"),
        ("Decay per pass", DECAY, "judgement: midpoint of 0 and 1 (swept)"),
    ]
    out += [f"| {a} | {b} | {c} |" for a, b, c in rates]
    out += ["", "| Criterion | Tier | Weight | Basis |", "|---|---|---|---|"]
    w = weight_vector()
    for c in CRITERIA:
        basis = TIER3.get(c) or TIER2.get(c) or "one persona's bar"
        out.append(f"| {c} | {tier(c)} | {fmt(w[c], 3)} | {basis} |")
    return "\n".join(out)


def block_pareto(designs, front, hulls):
    w, on = weight_vector(), {d["id"] for d in front}
    out = [
        f"Pareto set: **{len(front)} designs** of {len(designs)} ("
        + ", ".join(
            f"{sum(d['n'] == n for d in front)} with {n} pass{'es' * (n > 1)}" for n in (1, 2, 3)
        )
        + "). For each pass count, the hull of coverage per agent-day, cheapest first; the knee "
        "(the vertex farthest above the chord) in bold; every vertex is in the Pareto set"
        + (
            ""
            if all(v["id"] in on for vs, _ in hulls.values() for v in vs)
            else " except those marked"
        )
        + ":",
        "",
        HEAD,
    ]
    for vs, k in hulls.values():
        out += [row(v, w, v is k) for v in vs]
    return "\n".join(out)


def block_options(designs, front):
    w, idx, on = weight_vector(), {d["id"]: d for d in designs}, {d["id"] for d in front}
    out = [HEAD.replace("| Design |", "| Option | Design |").replace("|---|", "|---|---|", 1)]
    out = [out[0].replace("\n", " Pareto |\n", 1) + "---|"]
    for name, i in (OPTIONS | REFERENCE).items():
        out.append(f"| {name} " + row(idx[i], w) + (" yes |" if i in on else " no, dominated |"))
    out += [
        "",
        "| Option | Criteria it relaxes | Product work it pulls in | To meet all 29 at its pass count |",
        "|---|---|---|---|",
    ]
    for name, i in (OPTIONS | REFERENCE).items():
        d = idx[i]
        full = min((e for e in designs if e["raw"] == 29 and e["n"] == d["n"]), key=costs)
        add = " ".join(short(s) for s in full["set"] if s not in d["set"]) or "nothing"
        more = ", ".join(x for x in full["work"] if x not in d["work"]) or "none"
        out.append(
            f"| {name} | {relaxed(d)} | {', '.join(d['work']) or 'none'} | {full['id']}: add {add}; "
            f"product work {more}; +{fmt(full['days'] - d['days'], 1)} agent-days, "
            f"+{fmt(full['first'] - d['first'], 1)} hours |"
        )
    return "\n".join(out)


def knee_of(cands, w):
    return {n: knee(hull(c, w), w)["id"] for n, c in cands.items()}


def block_sensitivity(designs, cands):
    idx = {d["id"]: d for d in designs}
    opts = [(n, idx[i], rivals(designs, idx[i])) for n, i in OPTIONS.items()]
    head = "| " + " | ".join(n for n, _, _ in opts) + " |"
    out = [
        (
            "Tier weights swept (tier 3 : tier 2 : tier 1): the knee for each pass count, and "
            "whether each option stays in the Pareto set:"
        ),
        "",
        "| Weights | Knee, 1 pass | Knee, 2 passes | Knee, 3 passes " + head,
        "|---|---|---|---|" + "---|" * len(opts),
    ]
    for tw in TIER_SWEEP:
        w = weight_vector({3: tw[0], 2: tw[1], 1: tw[2]})
        k = knee_of(cands, w)
        cells = ["no" if dominated(o, r, w) else "yes" for _, o, r in opts]
        out.append(
            f"| {tw[0]} : {tw[1]} : {tw[2]} | {k[1]} | {k[2]} | {k[3]} | "
            + " | ".join(cells)
            + " |"
        )
    rng, on, knees = random.Random(SEED), [0] * len(opts), [{}, {}, {}]
    for _ in range(DRAWS):
        g = [rng.gammavariate(1.0, 1.0) for _ in CRITERIA]
        w = {c: x / sum(g) for c, x in zip(CRITERIA, g)}
        for j, (_, o, r) in enumerate(opts):
            on[j] += not dominated(o, r, w)
        for n, k in knee_of(cands, w).items():
            knees[n - 1][k] = knees[n - 1].get(k, 0) + 1
    out += [
        "",
        f"Random weights per criterion (Dirichlet(1), {DRAWS} draws, seed {SEED}). Share of draws in "
        "which each option is in the Pareto set: "
        + "; ".join(f"{n} {100 * c / DRAWS:.1f}%" for (n, _, _), c in zip(opts, on))
        + ".",
    ]
    for n, kc in enumerate(knees, 1):
        top = sorted(kc.items(), key=lambda p: (-p[1], p[0]))[:4]
        out.append(
            f"- Knee with {n} pass{'es' * (n > 1)}: "
            + "; ".join(f"{k} {100 * c / DRAWS:.1f}%" for k, c in top)
            + "."
        )
    out += [
        "",
        (
            "Findings model swept (q1, the pass-1 rate per unit of judging; the decay per pass), "
            "base weights: whether each option stays in the Pareto set, and the knees:"
        ),
        "",
        "| q1 | Decay | Knees (1, 2, 3 passes) " + head,
        "|---|---|---|" + "---|" * len(opts),
    ]
    w = weight_vector()
    for q in (Q_LOW, Q1, Q_HIGH):
        for dec in (0.0, DECAY, 1.0):
            ds, _ = enumerate_designs(q, dec)
            ix = {d["id"]: d for d in ds}
            cells = [
                "no" if dominated(ix[o["id"]], rivals(ds, ix[o["id"]]), w) else "yes"
                for _, o, _ in opts
            ]
            k = knee_of(hull_candidates(ds), w)
            out.append(
                f"| {fmt(q, 3)} | {dec} | {k[1]}, {k[2]}, {k[3]} | " + " | ".join(cells) + " |"
            )
    return "\n".join(out)


COLUMNS = "set runs criteria weighted product_work_days work" + "".join(
    f" agent_days_p{n} standing_p{n} first_use_h_p{n} pareto_p{n}" for n in (1, 2, 3)
)


def table_text(designs, front):
    """One row per kept set; the design of n passes is the set's id with p<n> (D...p2)."""
    on, w, buf = {d["id"] for d in front}, weight_vector(), io.StringIO()
    out = csv.writer(buf, lineterminator="\n")
    out.writerow(COLUMNS.split())
    for i in range(0, len(designs), 3):
        d = designs[i]
        cells = [d["id"][:-2], names(d), d["raw"], fmt(wsum(d, w), 4), fmt(d["pw"], 0)]
        cells.append(" ".join(d["work"]))
        for e in designs[i : i + 3]:
            cells += [fmt(e["days"], 2), fmt(e["standing"], 3), fmt(e["first"], 2)]
            cells.append(int(e["id"] in on))
        out.writerow(cells)
    return buf.getvalue()


def chart_svg(designs, front, hulls):
    w, W, H, m = weight_vector(), 780, 480, 60
    xmax = max(d["days"] for d in front) * 1.05

    def x(v):
        return m + (W - 2 * m) * v / xmax

    def y(v):
        return H - m - (H - 2 * m) * v

    colour = {1: "#c0504d", 2: "#4f81bd", 3: "#6b8e23"}
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="sans-serif" font-size="11">',
        f'<rect width="{W}" height="{H}" fill="white"/>',
        f'<line x1="{m}" y1="{H - m}" x2="{W - m}" y2="{H - m}" stroke="black"/>',
        f'<line x1="{m}" y1="{H - m}" x2="{m}" y2="{m}" stroke="black"/>',
        f'<text x="{W / 2}" y="{H - 20}" text-anchor="middle">agent-days</text>',
        f'<text x="18" y="{H / 2}" transform="rotate(-90 18 {H / 2})" text-anchor="middle">weighted coverage of the 29 criteria</text>',
        f'<text x="{m}" y="24">TS-E1: the Pareto set ({len(front)} of {len(designs)} designs) and, per pass count, the hull of coverage per agent-day</text>',
        f'<text x="{m}" y="40">red: 1 pass; blue: 2 passes; green: 3 passes; circles: the options</text>',
    ]
    out += [
        f'<text x="{x(t):.1f}" y="{H - m + 15}" text-anchor="middle">{t}</text>'
        for t in range(0, int(xmax) + 1, 5)
    ]
    out += [
        f'<text x="{m - 8}" y="{y(t / 10) + 4:.1f}" text-anchor="end">{t / 10:.1f}</text>'
        for t in range(0, 11, 2)
    ]
    for d in front:
        out.append(
            f'<circle cx="{x(d["days"]):.1f}" cy="{y(wsum(d, w)):.1f}" r="2.5" fill="{colour[d["n"]]}"/>'
        )
    for n, (vs, _) in hulls.items():
        pts = " ".join(f"{x(v['days']):.1f},{y(wsum(v, w)):.1f}" for v in vs)
        out.append(f'<polyline points="{pts}" fill="none" stroke="{colour[n]}" stroke-width="1"/>')
    idx = {d["id"]: d for d in designs}
    for name, i in (OPTIONS | REFERENCE).items():
        cx, cy = x(idx[i]["days"]), y(wsum(idx[i], w))
        out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="6" fill="none" stroke="black"/>')
        out.append(
            f'<text x="{cx + 8:.1f}" y="{cy + (-9 if name[0] in "BD" else 16):.1f}">{name}</text>'
        )
    return "\n".join(out + ["</svg>"]) + "\n"


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def block_fit(designs, front, table):
    """The committed fit, read back and checked against this run's designs and Pareto set."""
    if not FIT.exists():
        return "No fit committed.", ["ts_e1_fit.json is missing"]
    fit, bad = json.loads(FIT.read_text()), []
    if fit.get("design_digest") != digest(table) or fit.get("designs") != len(designs):
        bad.append("ts_e1_fit.json was made on other designs")
    if fit.get("pareto") != [d["id"] for d in front]:
        bad.append("ts_e1_fit.json's Pareto set differs from this run's")
    if sorted(fit.get("options", {})) != sorted(OPTIONS | REFERENCE):
        bad.append("ts_e1_fit.json's options differ from this run's")
    out = [
        (
            f"tradespace {fit['tradespace']}, `{fit['command']}`, on all {fit['designs']} designs; "
            f"metrics {', '.join(fit['metrics'])}, conditioned by LogAffinePreconditioner "
            f"(orientation {fit['orientation']}); temperature {fit['temperature']} "
            "(select_temperature, 10% of designs above)."
        ),
        "",
        "| Fit | Exponents | Contending set | Share | Pareto design nearest the balanced point |",
        "|---|---|---|---|---|",
    ]
    for t in fit["fits"]:
        out.append(
            f"| {t['fit']} | {t['exponents']} | {', '.join(t['contending'])} ({t['lemma']}) | {t['share']} | {t['knee']} |"
        )
    out += [
        "",
        f"Near-frontier association, one term (order as the metrics): {fit['association']}.",
        "",
    ]
    out.append(
        "Term of each option in the three-term fit, at three tier weightings: "
        + "; ".join(f"{n} {v}" for n, v in fit["options"].items())
        + "."
    )
    return "\n".join(out), bad


def blocks():
    designs, counts = enumerate_designs()
    w = weight_vector()
    front = pareto(designs, w)
    cands = hull_candidates(designs)
    hulls = {}
    for n, c in cands.items():
        vs = hull(c, w)
        hulls[n] = (vs, knee(vs, w))
    table = table_text(designs, front)
    fit_text, bad = block_fit(designs, front, table)
    out = {
        "designs": block_designs(designs, counts),
        "rates": block_rates(),
        "pareto": block_pareto(designs, front, hulls),
        "options": block_options(designs, front),
        "sensitivity": block_sensitivity(designs, cands),
        "fit": fit_text,
    }
    return out, table, chart_svg(designs, front, hulls), bad


def marks(name):
    return f"<!-- {name}:begin -->", f"<!-- {name}:end -->"


def splice(text, name, body):
    b, e = marks(name)
    lines = text.split("\n")
    if b not in lines or e not in lines:
        return None
    i, j = lines.index(b), lines.index(e)
    return "\n".join(lines[: i + 1] + body.split("\n") + lines[j:])


def check():
    out, table, svg, fail = blocks()
    text = STUDY.read_text() if STUDY.exists() else ""
    for name, body in out.items():
        new = splice(text, name, body)
        if new is None:
            fail.append(f"marked lines for {name} not found")
        elif new != text:
            have = text.split(marks(name)[0])[1].split(marks(name)[1])[0].strip("\n").split("\n")
            diff = difflib.unified_diff(have, body.split("\n"), "study", "script", lineterm="")
            fail.append(f"{name} differs from the script output:\n" + "\n".join(diff))
    for path, want in ((TABLE, table), (CHART, svg)):
        if not path.exists() or path.read_text() != want:
            fail.append(f"{path.name} differs from the script output")
    for f in fail:
        print(f, file=sys.stderr)
    if not fail:
        print("ts-e1-test-plan.md: blocks, design table, chart and fit equal the script output")
    return 1 if fail else 0


def write():
    out, table, svg, bad = blocks()
    text = STUDY.read_text()
    for name, body in out.items():
        text = splice(text, name, body) or text
    STUDY.write_text(text)
    TABLE.write_text(table)
    CHART.write_text(svg)
    print("written", *bad)
    return 0


def fit():
    import numpy as np  # only under uv run --with 'tradespace==0.3.0'
    import tradespace as ts

    designs, _ = enumerate_designs()
    w = weight_vector()
    front = pareto(designs, w)
    on = {d["id"] for d in front}
    metric = ["weighted coverage", "agent-days", "standing blocking findings", "hours to first use"]
    orient = [1, -1, -1, -1]

    def rnd(a):
        return [round(float(v), 3) for v in np.ravel(a)]

    def entry(label, w_k, rep, share, knee_id):
        who = [metric[i] for i in rep.contending_set]
        return {
            "fit": label,
            "exponents": rnd(w_k),
            "contending": who,
            "lemma": rep.lemma_name,
            "share": round(float(share), 3),
            "knee": knee_id,
        }

    out = {
        "tradespace": ts.__version__,
        "command": FIT_COMMAND,
        "designs": len(designs),
        "design_digest": digest(table_text(designs, front)),
        "pareto": [d["id"] for d in front],
        "metrics": metric,
        "orientation": orient,
        "fits": [],
    }
    where = {n: [] for n in OPTIONS | REFERENCE}
    for tw in ((3, 2, 1), (1, 1, 1), (9, 3, 1)):
        wt = weight_vector({3: tw[0], 2: tw[1], 1: tw[2]})
        X = np.array([[float(wsum(d, wt)), d["days"], d["standing"], d["first"]] for d in designs])
        M = ts.LogAffinePreconditioner(orientation=orient).fit(X).transform(X)
        if tw == (3, 2, 1):
            tau = round(float(ts.select_temperature(M, 0.10, bounds=(3.0, 1000.0))), 3)
            one = ts.HyperbolicTradeSpace(temperature=tau).fit(M)
            r1 = ts.trade_off_report(one, M)
            out["temperature"], out["association"] = tau, [rnd(a) for a in r1.association]
            out["fits"].append(entry("1 term, 3:2:1", one.exponents_[0], r1, 1.0, "-"))
        est = ts.HyperbolicTradeSpace(temperature=tau, n_terms=3, random_state=0).fit(M)
        cells, U = est.assign_cells(M), np.log(M)
        for t, rep in enumerate(ts.trade_off_report(est, M)):
            mine = cells == t
            s = U[mine] @ est.exponents_[t]
            p = np.exp(tau * (s - s.max()))
            centre = (p / p.sum()) @ U[mine]
            rows = [i for i in np.flatnonzero(mine) if designs[i]["id"] in on]
            best = min(rows, key=lambda i: float(((U[i] - centre) ** 2).sum())) if rows else None
            label, share = f"3 terms, {tw[0]}:{tw[1]}:{tw[2]}, term {t}", est.term_share_[t]
            knee_id = designs[best]["id"] if best is not None else "none"
            out["fits"].append(entry(label, est.exponents_[t], rep, share, knee_id))
        ix = {d["id"]: i for i, d in enumerate(designs)}
        for n, i in (OPTIONS | REFERENCE).items():
            where[n].append(f"{tw[0]}:{tw[1]}:{tw[2]} term {int(cells[ix[i]])}")
    out["options"] = {n: ", ".join(v) for n, v in where.items()}
    FIT.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    arg = sys.argv[1:]
    if not arg:
        for name, body in blocks()[0].items():
            print(f"{marks(name)[0]}\n{body}\n{marks(name)[1]}")
        sys.exit(0)
    sys.exit({"--check": check, "--write": write, "--fit": fit}.get(arg[0], lambda: 2)())

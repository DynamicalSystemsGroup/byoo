"""Robustness for S2 and S3: single-weight sweeps and one-point drops of the winner, from the sprints' yaml scores.

Run:  uv run --frozen python notes/mission-2/physical/sprints/S3-scratch/rob.py
Each weight runs 0 to 100 in steps of 0.01, the others rescaled in proportion to sum to 100 minus it; the flip is the
first weight at which another candidate leads alone (a tie at that weight is reported separately).
"""

S = {
    "S2": (
        {
            "deps_r12": 30,
            "thin_core": 15,
            "schema_export": 15,
            "fidelity": 15,
            "outside_readers": 10,
            "replaceable": 10,
            "stability": 5,
        },
        {
            "stdlib_codec": {
                "deps_r12": 5,
                "thin_core": 3,
                "schema_export": 3,
                "fidelity": 4,
                "outside_readers": 3,
                "replaceable": 5,
                "stability": 5,
            },
            "msgspec": {
                "deps_r12": 1,
                "thin_core": 4,
                "schema_export": 4,
                "fidelity": 3,
                "outside_readers": 3,
                "replaceable": 4,
                "stability": 3,
            },
            "pydantic": {
                "deps_r12": 1,
                "thin_core": 4,
                "schema_export": 5,
                "fidelity": 3,
                "outside_readers": 3,
                "replaceable": 4,
                "stability": 5,
            },
        },
    ),
    "S3": (
        {
            "deps_r12": 30,
            "outside_recompute": 20,
            "cross_platform_stability": 20,
            "fidelity": 15,
            "thin_core": 15,
        },
        {
            "pin_current": {
                "deps_r12": 5,
                "outside_recompute": 2,
                "cross_platform_stability": 4,
                "fidelity": 5,
                "thin_core": 5,
            },
            "jcs_handrolled": {
                "deps_r12": 5,
                "outside_recompute": 4,
                "cross_platform_stability": 5,
                "fidelity": 4,
                "thin_core": 3,
            },
            "cbor_cbor2": {
                "deps_r12": 1,
                "outside_recompute": 3,
                "cross_platform_stability": 5,
                "fidelity": 5,
                "thin_core": 4,
            },
        },
    ),
}


def totals(w, c):
    return {k: sum(w[x] * v[x] for x in w) / sum(w.values()) for k, v in c.items()}


for name, (w, c) in S.items():
    assert sum(w.values()) == 100
    t = totals(w, c)
    win = max(t, key=t.get)
    print(name, {k: round(v, 2) for k, v in t.items()}, "winner", win)
    for crit in w:
        rest = sum(v for k, v in w.items() if k != crit)
        found = "none in 0..100"
        for i in range(10001):
            x = i / 100
            ww = {k: (x if k == crit else v * (100 - x) / rest) for k, v in w.items()}
            tt = totals(ww, c)
            m = max(tt.values())
            leaders = [k for k, v in tt.items() if abs(v - m) < 1e-9]
            if leaders != [win]:
                found = (
                    f"{x} -> {'tie ' if len(leaders) > 1 else ''}{[k for k in leaders if k != win]}"
                )
                break
        print("  ", crit, w[crit], "flip:", found)
    for crit in w:
        cc = {k: dict(v) for k, v in c.items()}
        cc[win][crit] -= 1
        tt = totals(w, cc)
        m = max(tt.values())
        print(
            "   winner -1 on",
            crit,
            "->",
            [k for k, v in tt.items() if abs(v - m) < 1e-9],
            round(tt[win], 2),
        )

# S2 scenario: the MCP SDK enters the core, so pydantic is no longer a new core dependency.
w, c = S["S2"]
c2 = {k: dict(v) for k, v in c.items()}
c2["pydantic"]["deps_r12"] = 5
print("S2 with the SDK in the core:", {k: round(v, 2) for k, v in totals(w, c2).items()})

# S3 sensitivity: B's outside_recompute at 3 instead of 4 (a reviewer's reading).
w, c = S["S3"]
c3 = {k: dict(v) for k, v in c.items()}
c3["jcs_handrolled"]["outside_recompute"] = 3
print("S3 with outside_recompute of B at 3:", {k: round(v, 2) for k, v in totals(w, c3).items()})

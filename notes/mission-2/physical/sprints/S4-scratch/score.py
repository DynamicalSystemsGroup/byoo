"""Weighted totals, sweeps and random-weight shares for S4 and S5."""


# ruff: noqa: C408
def totals(w, c):
    return {k: sum(w[x] * v[x] for x in w) / sum(w.values()) for k, v in c.items()}


def run(sprint, w, c):
    t = totals(w, c)
    win = max(t, key=t.get)
    print(sprint, {k: round(v, 3) for k, v in t.items()}, "winner", win)
    for crit in w:
        flips = []
        for i in range(10001):
            x = i / 100
            rest = sum(v for k, v in w.items() if k != crit)
            w2 = {k: (v * (100 - x) / rest if k != crit else x) for k, v in w.items()}
            t2 = totals(w2, c)
            m = max(t2.values())
            lead = [k for k, v in t2.items() if abs(v - m) < 1e-12]
            if lead != [win] and not flips:
                flips = [(x, lead)]
        print(
            f"  {crit} (base {w[crit]}):",
            f"first non-win at weight {flips[0][0]} -> {flips[0][1]}"
            if flips
            else "none in 0..100",
        )
    # score shift: each single cell -1 for winner
    for crit in w:
        c2 = {k: dict(v) for k, v in c.items()}
        c2[win][crit] = max(1, c2[win][crit] - 2)
        t2 = totals(w, c2)
        m = max(t2, key=t2.get)
        if m != win:
            print(f"  winner's {crit} score lowered by 2 -> {m} leads")
    print("  (a lowered winner score not listed above changes no winner)")
    for k in c:
        if k == win:
            continue
        for crit in w:
            c3 = {a: dict(b) for a, b in c.items()}
            c3[k][crit] = min(5, c3[k][crit] + 1)
            t3 = totals(w, c3)
            m3 = max(t3, key=t3.get)
            if m3 != win and c3[k][crit] != c[k][crit]:
                print(f"  loser {k}: {crit} raised by 1 -> {m3} leads")
    # random weights
    import random

    random.seed(20261227)
    cnt = {k: 0 for k in c}
    for _ in range(20000):
        w3 = {k: random.expovariate(1) for k in w}
        t3 = totals(w3, c)
        cnt[max(t3, key=t3.get)] += 1
    print("  random weights 20000:", {k: round(v / 200, 1) for k, v in cnt.items()}, "%")


S4w = dict(
    append_durability=18,
    bounded_partition_reads=14,
    retention_immutability=13,
    flat_working_state=13,
    thin_code=14,
    readable_without_byoo=9,
    swappable=9,
    mission_default=10,
)
S4c = dict(
    jsonl_date_case=dict(
        append_durability=4,
        bounded_partition_reads=5,
        retention_immutability=5,
        flat_working_state=4,
        thin_code=2,
        readable_without_byoo=4,
        swappable=5,
        mission_default=5,
    ),
    sqlite_file_per_date=dict(
        append_durability=5,
        bounded_partition_reads=4,
        retention_immutability=5,
        flat_working_state=4,
        thin_code=3,
        readable_without_byoo=4,
        swappable=4,
        mission_default=2,
    ),
    jsonl_per_date_case_in_line=dict(
        append_durability=4,
        bounded_partition_reads=2,
        retention_immutability=5,
        flat_working_state=5,
        thin_code=3,
        readable_without_byoo=4,
        swappable=5,
        mission_default=4,
    ),
)
S5w = dict(
    crash_safe_durable=20,
    conditional_write=25,
    thin_code=15,
    change_detection=5,
    ownership_separation=15,
    swappable=20,
)
S5c = dict(
    sqlite_one_file=dict(
        crash_safe_durable=5,
        conditional_write=5,
        thin_code=4,
        change_detection=5,
        ownership_separation=2,
        swappable=4,
    ),
    sqlite_two_files=dict(
        crash_safe_durable=5,
        conditional_write=5,
        thin_code=4,
        change_detection=5,
        ownership_separation=5,
        swappable=4,
    ),
    json_file_snapshot=dict(
        crash_safe_durable=4,
        conditional_write=2,
        thin_code=4,
        change_detection=2,
        ownership_separation=4,
        swappable=4,
    ),
)
run("S4", S4w, S4c)
run("S5", S5w, S5c)

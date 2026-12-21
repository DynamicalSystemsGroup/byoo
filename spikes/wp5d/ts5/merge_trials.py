"""TS-5 scratch (WP5d-U3): the measurement U1 left open, a sorting merge driver, and two more layouts.

Throwaway. Run from the repository root:   uv run python spikes/wp5d/ts5/merge_trials.py
Standard library plus git. Writes a table to stdout (quoted in the study, section "Spike: the sorting merge
driver"). Each trial: a scratch origin with one store of 66 records (one line per record), two or three fresh
clones, each appending and committing, merged with plain `git merge`, or rebased, as stated.

Variants (each is a layout plus a git setting):
  sorted-default   one file, records sorted by (at, id), rewritten on append, git's default merge   (U1 `lines-single-sorted`)
  sorted-by-id     one file, records sorted by id alone (hash order), git's default merge
  sorted-driver    sorted by (at, id), `merge=byoosort` in .gitattributes, driver configured in every clone
  sorted-nodriver  the same files, but the merging clone has not configured the driver (a fresh clone)
  append-union     one file appended at the end, `merge=union`                                    (U1 `lines-append-union`)
  per-record       one file per record, `.byoo/records/<id>.ttl`                                   (U1 `file-per-record`)
  ant-date-target  ant-rdf's layout: one file per date and subject, records appended              (U1 `ant-date-target`)
  ant-union        the same files with `merge=union`                                             (U1 `ant-date-target-union`)
Scenarios: S1 two clones, different subjects (2 records each); S2 same subject from the same head;
S3 one byte-identical record in both; S4 three clones, one record each, merged one after the other;
R1 as S1 but the second clone rebases onto the first's tip instead of merging.
"""

import hashlib
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DRIVER = f"{sys.executable} {HERE / 'sortdriver.py'} %O %A %B"
N = 10
BASE = 66
HEADER = "@prefix b: <urn:byoo:> .\n@prefix r: <urn:byoo:rec/> .\n\n"


def sh(*cmd, cwd=None, ok=True):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["GIT_CONFIG_GLOBAL"] = "/dev/null"
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=env, check=False)
    if ok and r.returncode:
        raise RuntimeError(f"{cmd}: {r.stdout}{r.stderr}")
    return r


def git(cwd, *a, ok=True):
    return sh("git", "-C", str(cwd), *a, ok=ok)


def make(by, at, subject, to, frm=""):
    body = json.dumps(
        {"by": by, "at": at, "subject": subject, "to": to, "from": frm}, sort_keys=True
    )
    rid = hashlib.sha256(body.encode()).hexdigest()[:16]
    return {"id": rid, "by": by, "at": at, "subject": subject, "to": to, "from": frm}


def line(r):
    return (
        f'r:{r["id"]} a b:StatusChange ; b:at "{r["at"]}" ; b:by "{r["by"]}" ; '
        f'b:from "{r["from"]}" ; b:subject "{r["subject"]}" ; b:to "{r["to"]}" .'
    )


def key_at_id(r):
    return (r["at"], r["id"])


def key_id(r):
    return (r["id"],)


def read(root):
    out = {}
    for f in sorted((Path(root) / ".byoo").rglob("*.ttl")):
        for ln in f.read_text().splitlines():
            if ln.startswith("r:"):
                rid = ln[2:].split(" ", 1)[0]
                out.setdefault(rid, []).append(ln)
    return out


def store_bytes(root):
    base = Path(root) / ".byoo"
    return {p.relative_to(base).as_posix(): p.read_bytes() for p in sorted(base.rglob("*.ttl"))}


class Variant:
    def __init__(self, name, sort, attrs, driver_in_clone, files="single"):
        self.name, self.sort, self.attrs, self.driver_in_clone = name, sort, attrs, driver_in_clone
        self.files = files  # single | per-record | ant


VARIANTS = [
    Variant("sorted-default", key_at_id, "", False),
    Variant("sorted-by-id", key_id, "", False),
    Variant("sorted-driver", key_at_id, ".byoo/records.ttl merge=byoosort\n", True),
    Variant("sorted-nodriver", key_at_id, ".byoo/records.ttl merge=byoosort\n", False),
    Variant("append-union", None, ".byoo/records.ttl merge=union\n", False),
    Variant("per-record", None, "", False, "per-record"),
    Variant("ant-date-target", None, "", False, "ant"),
    Variant("ant-union", None, ".byoo/records/**/*.ttl merge=union\n", False, "ant"),
]


def append(v, root, recs):
    if v.files != "single":
        for r in recs:
            rel = (
                f"records/{r['id']}.ttl"
                if v.files == "per-record"
                else f"records/{r['at'][:10]}/{r['subject']}.ttl"
            )
            path = root / ".byoo" / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            if path.exists() and f"r:{r['id']} " in path.read_text():
                continue
            with path.open("a", encoding="utf-8") as f:
                if path.stat().st_size == 0:
                    f.write(HEADER)
                f.write(line(r) + "\n")
        return
    path = root / ".byoo/records.ttl"
    if v.sort is None:
        with path.open("a", encoding="utf-8") as f:
            for r in recs:
                f.write(line(r) + "\n")
        return
    have = {}
    for ln in path.read_text().splitlines():
        if ln.startswith("r:"):
            have[ln[2:].split(" ", 1)[0]] = ln
    new = {r["id"]: r for r in recs}
    # rewrite the file: existing lines keep their text, order from the sort key of the whole set
    allrecs = {}
    for rid, ln in have.items():
        allrecs[rid] = ln
    for rid, r in new.items():
        allrecs.setdefault(rid, line(r))

    def keyof(rid):
        ln = allrecs[rid]
        at = ln.split('b:at "')[1].split('"')[0]
        return (at, rid) if v.sort is key_at_id else (rid,)

    path.write_text(HEADER + "\n".join(allrecs[k] for k in sorted(allrecs, key=keyof)) + "\n")


def origin(tmp, v, tag):
    o = tmp / f"origin-{v.name}-{tag}"
    (o / ".byoo").mkdir(parents=True)
    git(o, "init", "-q")
    for k, val in (
        ("user.name", "o"),
        ("user.email", "o@example.org"),
        ("commit.gpgsign", "false"),
    ):
        git(o, "config", k, val)
    subs = [f"page-{i:02d}" for i in range(BASE)]
    recs = [
        make("alice", f"2026-12-20T10:{i // 60:02d}:{i % 60:02d}Z", s, "draft", "stub")
        for i, s in enumerate(subs)
    ]
    if v.files == "single":
        (o / ".byoo/records.ttl").write_text(HEADER)
    append(v, o, recs)
    if v.attrs:
        (o / ".gitattributes").write_text(v.attrs)
    git(o, "add", "-A")
    git(o, "commit", "-q", "-m", "base")
    return o, subs


def clone(o, dest, who, v, configure):
    sh("git", "clone", "-q", str(o), str(dest))
    for k, val in (("user.name", who), ("user.email", f"{who}@x.org"), ("commit.gpgsign", "false")):
        git(dest, "config", k, val)
    if configure and v.driver_in_clone:
        git(dest, "config", "merge.byoosort.driver", DRIVER)
        git(dest, "config", "merge.byoosort.name", "sort records")
    return dest


def merge(into, other):
    git(into, "fetch", "-q", str(other), "HEAD")
    r = git(into, "merge", "--no-edit", "-q", "FETCH_HEAD", ok=False)
    if r.returncode:
        git(into, "merge", "--abort", ok=False)
        return False
    return True


def rebase(into, other):
    git(into, "fetch", "-q", str(other), "HEAD")
    r = git(into, "rebase", "-q", "FETCH_HEAD", ok=False)
    if r.returncode:
        git(into, "rebase", "--abort", ok=False)
        return False
    return True


def trial(tmp, v, sc, i):
    rng = random.Random(i)
    o, subs = origin(tmp, v, f"{sc}-{i}")
    names = ["alice", "bob", "carol"]
    nclones = 3 if sc == "S4" else 2
    cl = []
    for k in range(nclones):
        cl.append(clone(o, tmp / f"{v.name}-{sc}-{i}-{k}", names[k], v, configure=True))
    day = f"2026-12-{21 + i % 5:02d}"
    t = [f"{day}T09:0{k}:0{i % 10}Z" for k in range(3)]
    a, b, c, d = rng.sample(subs, 4)
    if sc in ("S1", "R1"):
        mine = [make("alice", t[0], x, "done", "draft") for x in (a, b)]
        theirs = [make("bob", t[1], x, "stub", "draft") for x in (c, d)]
        sets = [mine, theirs]
    elif sc == "S2":
        sets = [[make("alice", t[0], a, "done", "draft")], [make("bob", t[1], a, "stub", "draft")]]
    elif sc == "S3":
        r = make("alice", t[0], a, "done", "draft")
        sets = [[r], [dict(r)]]
    else:
        sets = [
            [make("alice", t[0], a, "done", "draft")],
            [make("bob", t[1], b, "done", "draft")],
            [make("carol", t[2], c, "done", "draft")],
        ]
    for k, recs in enumerate(sets):
        append(v, cl[k], recs)
        git(cl[k], "add", "-A")
        git(cl[k], "commit", "-q", "-m", "append")
    want = {r["id"] for s in sets for r in s}
    if sc == "R1":
        ok = rebase(cl[1], cl[0])
        final = cl[1]
    else:
        ok = merge(cl[0], cl[1])
        if ok and nclones == 3:
            ok = merge(cl[0], cl[2])
        final = cl[0]
    res = {"conflict": not ok, "complete": False, "dup": False, "bytes": None}
    if ok:
        have = read(final)
        res["complete"] = want <= set(have)
        res["dup"] = any(len(x) > 1 for x in have.values())
    return res


def direction_bytes(tmp, v, i):
    """Do both merge directions give the same file bytes? Returns True/False, or None on a conflict."""
    o, subs = origin(tmp, v, f"dir-{i}")
    c1 = clone(o, tmp / f"d-{v.name}-{i}-1", "alice", v, True)
    c2 = clone(o, tmp / f"d-{v.name}-{i}-2", "bob", v, True)
    rng = random.Random(i)
    a, c = rng.sample(subs, 2)
    append(v, c1, [make("alice", "2026-12-21T09:00:00Z", a, "done", "draft")])
    append(v, c2, [make("bob", "2026-12-21T09:01:00Z", c, "done", "draft")])
    for cc in (c1, c2):
        git(cc, "add", "-A")
        git(cc, "commit", "-q", "-m", "append")
    c1b, c2b = tmp / f"d-{v.name}-{i}-1b", tmp / f"d-{v.name}-{i}-2b"
    shutil.copytree(c1, c1b)
    shutil.copytree(c2, c2b)
    ok1, ok2 = merge(c1, c2), merge(c2b, c1b)
    if not (ok1 and ok2):
        return None
    return store_bytes(c1) == store_bytes(c2b)


def row(name):
    v = next(x for x in VARIANTS if x.name == name)
    tmp = Path(tempfile.mkdtemp(prefix=f"ts5-{name}-"))
    scs = ("S1", "S2", "S3", "S4", "R1")
    try:
        cells = []
        for sc in scs:
            n = {"conflict": 0, "complete": 0, "dup": 0}
            for i in range(N):
                r = trial(tmp, v, sc, i)
                n["conflict"] += r["conflict"]
                n["complete"] += r["complete"]
                n["dup"] += r["dup"]
            clean = N - n["conflict"]
            cells.append(
                f"{n['conflict']}/{N} conflict; {n['complete']}/{clean} complete; {n['dup']} dup"
            )
        dirs = [direction_bytes(tmp, v, i) for i in range(N)]
        ok = [d for d in dirs if d is not None]
        same = f"{sum(ok)}/{len(ok)} of the clean merges" if ok else "n/a (all conflicted)"
        setting = {
            "sorted-driver": "merge=byoosort in .gitattributes (committed) and merge.byoosort.driver in .git/config (not committable)",
            "sorted-nodriver": "merge=byoosort in .gitattributes, driver NOT configured in the clone",
            "append-union": "merge=union in .gitattributes (committed)",
            "ant-union": "merge=union in .gitattributes (committed)",
        }.get(name, "none")
        return f"| {name} | {setting} | " + " | ".join(cells) + f" | {same} |"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    from concurrent.futures import ProcessPoolExecutor

    scs = ("S1", "S2", "S3", "S4", "R1")
    print(
        f"{sh('git', '--version').stdout.strip()}; {N} trials per cell; store of {BASE} records, one line each"
    )
    print()
    print("| variant | git setting | " + " | ".join(scs) + " | same bytes, both merge directions |")
    print("|---|---|" + "---|" * (len(scs) + 1))
    with ProcessPoolExecutor(len(VARIANTS)) as ex:
        for r in ex.map(row, [v.name for v in VARIANTS]):
            print(r, flush=True)


if __name__ == "__main__":
    main()

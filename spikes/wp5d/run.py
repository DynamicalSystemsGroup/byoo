"""WP5d-U1 (R-1, G1): the end-to-end prototype's run script. Throwaway spike code, not carried into the base.

The open questions of R-1 are the `ask(...)` calls below: each is an assert with the answer it found. The
asserts were written before the demos (and before proto.py existed); a failing ask exits non-zero.
Run: bash spikes/wp5d/run_all.sh (writes results.md). Every number in results.md comes from this script.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import proto as P

REPO = HERE.parents[1]
SAMPLE = REPO / "packages/scat-tools/research/node-pages/vault"
SUBVAULTS = ("required", "optional", "disallowed")
T0 = "2026-12-20T10:00:00Z"
LINES: list[str] = []
FAILS: list[str] = []
N_TRIALS = 10


def out(s: str = "") -> None:
    LINES.append(s)
    print(s, flush=True)


def ask(qid: str, question: str, ok: bool, answer: str) -> None:
    """One open question of R-1 as an assert: `ok` is the claim; `answer` is what was found."""
    out(f"- **{qid}** {question}  ")
    out(f"  {'ANSWER' if ok else 'ASSERT FAILED'}: {answer}")
    if not ok:
        FAILS.append(qid)


def sh(*cmd: str, cwd: Path | None = None, env: dict | None = None, ok: bool = True):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=env, check=False)
    if ok and r.returncode != 0:
        raise RuntimeError(f"{cmd} failed: {r.stdout}{r.stderr}")
    return r


def git(cwd: Path, *a: str, ok: bool = True):
    return sh("git", "-C", str(cwd), *a, ok=ok)


def clean_env(**extra: str) -> dict:
    env = {k: v for k, v in os.environ.items() if not k.startswith(("BYOO_", "GIT_"))}
    env["GIT_CONFIG_GLOBAL"] = "/dev/null"
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env.update(extra)
    return env


def cli(vault: Path, *args: str, env: dict | None = None, layout: str = P.DEFAULT_LAYOUT):
    return sh(
        sys.executable,
        str(HERE / "proto.py"),
        *args,
        "--vault",
        str(vault),
        "--layout",
        layout,
        env=env or clean_env(),
        ok=False,
    )


def scratch_repo(tmp: Path, name: str = "vault") -> Path:
    """A scratch copy of the whole node-pages vault, committed (so `git diff` shows page changes)."""
    dst = tmp / name
    shutil.copytree(SAMPLE, dst)
    git(dst, "init", "-q") if (dst / ".git").exists() is False else None
    for k, v in (
        ("user.name", "Scratch"),
        ("user.email", "s@example.org"),
        ("commit.gpgsign", "false"),
    ):
        git(dst, "config", k, v)
    git(dst, "add", "-A")
    git(dst, "commit", "-q", "-m", "scratch")
    return dst


def page_diff(repo: Path) -> str:
    return git(repo, "diff", "--numstat", "--", "*.md").stdout.strip()


# ------------------------------------------------------------------------------------------ part 1: join
def part_join(tmp: Path) -> None:
    out("## 1. Joining a subject's name to the export (and X_P with X_D)")
    out()
    total = 0
    exported = 0
    unexported_types: dict[str, int] = {}
    cross = []
    for sv in SUBVAULTS:
        root = SAMPLE / sv
        pages = P.pages(root)
        g = P.export_graph(root)
        n2i, dups = P.name_join(g)
        total += len(pages)
        exported += sum(1 for n in pages if n in n2i)
        for n, pg in pages.items():
            if n not in n2i:
                unexported_types[pg.type] = unexported_types.get(pg.type, 0) + 1
        cross.append((sv, set(pages)))
        assert not dups, f"{sv}: export names collide: {dups}"
    shared = set.intersection(*(c[1] for c in cross))
    ask(
        "Q1a",
        "How is a subject's name joined to the export's page names?",
        exported > 0 and total == 210,
        f"the store holds the page name (file stem, vault-local); the export names a page `<base><type>/<name>`, "
        f"so the join takes the part after the first `/` of the local part and finds the IRI "
        f"(no collision within a vault). {exported} of {total} pages join; the rest are of types the export "
        f"does not write as nodes: {unexported_types}. A subject of such a type has records but no node in X_D. "
        f"{len(shared)} names occur in all three sub-vaults, so the join is per vault (per store), never global",
    )
    ask(
        "Q1b",
        "Is the name enough, or must the store hold a type?",
        len(shared) > 0 and all(len(c[1]) == len(set(c[1])) for c in cross),
        "the name is enough inside one vault (names are unique there) and the IRI's type segment is looked up "
        "from the export at join time, so a retyped page does not orphan its records",
    )
    # X_P and X_D together on one vault, with records
    v = tmp / "joined"
    shutil.copytree(SAMPLE / "required", v)
    store = P.Store(v, P.LAYOUTS[P.DEFAULT_LAYOUT])
    store.init()
    P.adopt(v, store, by="alice", at=T0)
    pg = P.pages(v)
    done = sorted(n for n, p in pg.items() if p.status == "done")
    g = P.export_graph(v)
    n2i, _ = P.name_join(g)
    waivable = [n for n in done if n in n2i][:3]
    for n in waivable:
        store.append(
            P.make(
                "Waiver",
                "alice",
                "2026-12-20T11:00:00Z",
                constraint="CX-1",
                subject=n,
                justification="prototype waiver",
            )
        )
    recs = store.load().records
    xp = P.records_graph(recs, n2i)
    q = (
        "PREFIX scat: <https://w3id.org/scat#> PREFIX b: <urn:byoo:> "
        "SELECT ?p WHERE { ?p scat:status scat:done . ?w a b:Waiver ; b:subject ?p . }"
    )
    from rdflib import Graph

    j1 = Graph()
    j1 += g
    j1 += xp
    j2 = Graph()
    j2 += xp
    j2 += g
    r1 = sorted(str(r[0]) for r in j1.query(q))
    r2 = sorted(str(r[0]) for r in j2.query(q))
    want = sorted(str(n2i[n]) for n in waivable)
    ask(
        "Q1c",
        "Do 'pages at status s that have a waiver' come out of the joined graph, whatever the load order?",
        r1 == r2 == want and len(want) == 3,
        f"SPARQL over export plus store returns the {len(want)} expected pages, identical in both load orders "
        f"(the export's `scat:status` and the store's `b:subject` meet on the page IRI)",
    )
    mism = P.status_disagreements(g, xp)
    ask(
        "Q1d",
        "Does the graph show where page status and store head disagree?",
        mism == [],
        "after adopt no page's export status differs from its record head (0 disagreements); the same SPARQL "
        "finds them after a hand edit (section 3)",
    )
    port = P.Port(v, store)
    from byoo.process import StatePort

    sample_done = done[0]
    sample_stub = min(n for n, p in pg.items() if p.status == "stub")
    st1 = port.read_status_marked(sample_done)
    st2 = port.read_status_marked(sample_stub)
    ask(
        "Q1e",
        "Does a StatePort read_status over the store answer, with a marked fallback?",
        isinstance(port, StatePort)
        and st1 == ("done", "record")
        and st2 == ("stub", "fallback")
        and port.read_status(sample_done) == "done",
        f"read_status({sample_done!r}) = {st1}; a page with no status change answers the declared initial status "
        f"{st2}, marked a fallback (the protocol returns a bare str, so the mark is a second method); an unknown "
        "page raises KeyError as the in-memory port does",
    )
    out()


# ---------------------------------------------------------------------------------------- part 2: command
def part_command(tmp: Path) -> None:
    out("## 2. The record command, on a scratch copy of the 210-page vault")
    out()
    repo = scratch_repo(tmp, "cmd")
    t = time.perf_counter()
    stats = {}
    for sv in SUBVAULTS:
        r = cli(repo / sv, "init", env=clean_env(BYOO_ACTOR="alice", BYOO_NOW=T0))
        assert r.returncode == 0, r.stdout + r.stderr
        stats[sv] = r.stdout.strip().splitlines()[-1]
    t_init = time.perf_counter() - t
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "init")
    ask(
        "Q2a",
        "Does init leave the pages alone, make one store per vault, and run once?",
        page_diff(repo) == ""
        and all((repo / sv / ".byoo").is_dir() for sv in SUBVAULTS)
        and all(
            cli(repo / sv, "init", env=clean_env(BYOO_ACTOR="alice", BYOO_NOW=T0)).stdout.count(
                "adopted 0"
            )
            for sv in SUBVAULTS
        )
        and git(repo, "status", "--porcelain").stdout.strip() == "",
        f"git diff on *.md is empty after init; three stores (one per scat.toml); a second init adopts 0 and "
        f"changes no file. init of all 3 vaults took {t_init:.1f}s; per vault: {stats}",
    )
    # status change, sign-off with two participations, waiver
    names = sorted(P.pages(repo / "required"))
    draft = next(n for n in names if P.pages(repo / "required")[n].status == "draft")
    env = clean_env(BYOO_ACTOR="alice", BYOO_NOW="2026-12-20T12:00:00Z")
    r1 = cli(repo / "required", "status", draft, "done", env=env)
    r2 = cli(
        repo / "required",
        "signoff",
        "--over",
        draft,
        "--participant",
        "alice:author",
        "--participant",
        "bob:reviewer",
        env=env,
    )
    r3 = cli(
        repo / "required",
        "waiver",
        "--constraint",
        "CX-9",
        "--subject",
        draft,
        "--justification",
        "worked example",
        "--expires",
        "2027-01-01T00:00:00Z",
        env=env,
    )
    nums = page_diff(repo)
    ask(
        "Q2b",
        "Do the three commands append what they say, change one page line for the status change and no other page?",
        (r1.returncode, r2.returncode, r3.returncode) == (0, 0, 0)
        and nums.count("\n") == 0
        and nums.startswith("1\t1\t"),
        f"status: rc 0, one record; signoff: rc 0, one SignOff and two Participations; waiver: rc 0; "
        f"`git diff --numstat -- '*.md'` = {nums!r} (the status line of {draft}, which is the command's page write)",
    )
    recs = P.Store(repo / "required", P.LAYOUTS[P.DEFAULT_LAYOUT]).load().records
    parts = [r for r in recs if r["kind"] == "Participation"]
    ask(
        "Q2c",
        "Does a sign-off with two participations read back who signed in which role?",
        sorted((p["who"], p["role"]) for p in parts) == [("alice", "author"), ("bob", "reviewer")]
        and len({p["signoff"] for p in parts}) == 1,
        f"two Participation records, one SignOff id: {[(p['who'], p['role']) for p in parts]}",
    )
    # attribution and time sources
    r = cli(repo / "required", "status", draft, "stub", env=clean_env())
    # no BYOO_ACTOR, no git config (global disabled; repo-local is set to Scratch) -> git source
    git_actor = next(
        r2
        for r2 in P.Store(repo / "required", P.LAYOUTS[P.DEFAULT_LAYOUT]).load().records
        if r2["kind"] == "StatusChange" and r2.get("to") == "stub" and r2["subject"] == draft
    )
    a_flag, s_flag = P.resolve_actor("carol", {"BYOO_ACTOR": "dave"}, repo)
    a_env, s_env = P.resolve_actor(None, {"BYOO_ACTOR": "dave"}, repo)
    a_git, s_git = P.resolve_actor(None, {}, repo)
    nogit = tmp / "nogit"
    nogit.mkdir()
    _a_os, s_os = P.resolve_actor(
        None, {"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"}, nogit
    )
    t_now = P.resolve_time(None, {})
    t_env = P.resolve_time(None, {"BYOO_NOW": T0})
    t_flag = P.resolve_time("2030-01-01T00:00:00Z", {"BYOO_NOW": T0})
    ask(
        "Q2d",
        "What are the actor and the time taken from?",
        (s_flag, s_env, s_git, s_os) == ("flag", "env", "git", "os")
        and a_git == "Scratch <s@example.org>"
        and git_actor["by"] == a_git
        and git_actor.get("via") == "git"
        and len(t_now) == 20
        and t_now.endswith("Z")
        and (t_env, t_flag) == (T0, "2030-01-01T00:00:00Z"),
        f"actor: flag ({a_flag}), else BYOO_ACTOR ({a_env}), else `git config user.name <user.email>` ({a_git}), "
        f"else the OS user (<os user name>); the source is stored as `via` on the record, and `via` is part of the id "
        f"(otherwise one record with two sources would be two byte sequences under one id). Time: the machine "
        f"clock in UTC to the second ({t_now}); injectable by flag or BYOO_NOW (tests use it)",
    )
    refused = cli(repo / "required", "status", draft, "bogus", env=clean_env(BYOO_ACTOR="alice"))
    before = P.Store(repo / "required", P.LAYOUTS[P.DEFAULT_LAYOUT]).load().records
    r_empty = cli(
        repo / "required",
        "waiver",
        "--constraint",
        "C",
        "--subject",
        draft,
        "--justification",
        "",
        env=env,
    )
    after = P.Store(repo / "required", P.LAYOUTS[P.DEFAULT_LAYOUT]).load().records
    ask(
        "Q2e",
        "Are bad appends refused, with the found/where/required form, and nothing appended?",
        refused.returncode != 0
        and r_empty.returncode != 0
        and "found" in refused.stderr
        and "required" in refused.stderr
        and len(before) == len(after),
        f"unknown status rc={refused.returncode}: {refused.stderr.strip().splitlines()[0]}; empty justification "
        f"rc={r_empty.returncode}; no records appended by either",
    )
    out()


# --------------------------------------------------------------------------------- part 3: reconciliation
def part_reconcile(tmp: Path) -> None:
    out("## 3. The reconciliation check")
    out()
    v = tmp / "rec"
    shutil.copytree(SAMPLE / "required", v)
    L = P.LAYOUTS[P.DEFAULT_LAYOUT]
    store = P.Store(v, L)
    store.init()
    P.adopt(v, store, by="alice", at=T0)
    kinds = lambda fs: sorted(f["kind"] for f in fs)
    base = P.check(v, store)
    ask(
        "Q3a",
        "Is a clean, adopted vault reported clean?",
        base == [],
        "check returns no finding after adopt",
    )
    pg = P.pages(v)
    # no store at all: silent
    nostore = tmp / "nostore"
    shutil.copytree(SAMPLE / "required", nostore)
    rc = cli(nostore, "check")
    ask(
        "Q3b",
        "Is a vault with no store silent?",
        rc.returncode == 0 and rc.stdout.strip() == "" and rc.stderr.strip() == "",
        "check prints nothing and exits 0 when `.byoo/` does not exist (opt-in, OD1)",
    )
    # hand edit
    name = next(n for n, p in pg.items() if p.status == "draft")
    P.write_page_status(v, name, "done")
    f = P.check(v, store)
    g = P.export_graph(v)
    n2i, _ = P.name_join(g)
    mism = P.status_disagreements(g, P.records_graph(store.load().records, n2i))
    ask(
        "Q3c",
        "Is a hand edit of `status` with no record reported, named, with fix options as data?",
        kinds(f) == ["unrecorded-status"]
        and f[0]["subject"] == name
        and f[0]["found"] == "done"
        and f[0]["required"] == "draft"
        and len(f[0]["fix"]) == 2
        and [str(m) for m in mism] == [str(n2i[name])],
        f"one finding `unrecorded-status` on {name!r}: page says done, head says draft; fix options as data: "
        f"{f[0]['fix']}; the SPARQL form (export vs store head) finds the same single page",
    )
    r = cli(
        v,
        "status",
        name,
        "done",
        env=clean_env(BYOO_ACTOR="alice", BYOO_NOW="2026-12-20T13:00:00Z"),
    )
    ask(
        "Q3d",
        "Does the command, run after the hand edit, clear the finding without a second page write?",
        r.returncode == 0 and P.check(v, store) == [] and "page unchanged" in r.stdout,
        f"`status {name} done` appends draft->done and leaves the page (already done): {r.stdout.strip()!r}",
    )
    # initial-status page with no records but not initial
    stub = next(n for n, p in P.pages(v).items() if p.status == "stub")
    P.write_page_status(v, stub, "draft")
    f2 = P.check(v, store)
    ask(
        "Q3e",
        "Is a page with no record, whose status is not the initial status, reported (R-7a, PC-5)?",
        kinds(f2) == ["unrecorded-status"] and f2[0]["required"] == "stub (initial, no record)",
        f"{f2[0]['subject']!r}: page draft, no record, initial is stub",
    )
    P.write_page_status(v, stub, "stub")
    # record whose page is gone
    gone = next(n for n, p in P.pages(v).items() if p.status == "done" and n != name)
    path = P.pages(v)[gone].path
    saved = path.read_bytes()
    path.unlink()
    f3 = P.check(v, store)
    ask(
        "Q3f",
        "Is a record whose page is gone reported?",
        kinds(f3) == ["orphan-record"] and f3[0]["subject"] == gone,
        f"`orphan-record` on {gone!r}; the record cannot be removed (append-only), so the fix options are "
        f"rename/merge record or restore the page",
    )
    path.write_bytes(saved)
    # fork: two status changes on one subject, same after
    subj = next(n for n, p in P.pages(v).items() if p.status == "done" and n not in (name, gone))
    head = P.history(store.load().records, subj)["heads"][0]
    a = P.make(
        "StatusChange",
        "alice",
        "2026-12-21T09:00:00Z",
        subject=subj,
        to="draft",
        **{"from": "done"},
        after=[head["id"]],
    )
    b = P.make(
        "StatusChange",
        "bob",
        "2026-12-21T09:00:05Z",
        subject=subj,
        to="stub",
        **{"from": "done"},
        after=[head["id"]],
    )
    store.append(a)
    store.append(b)
    f4 = P.check(v, store)
    fk = [x for x in f4 if x["kind"] == "fork"]
    ask(
        "Q3g",
        "Is a fork (two heads on one subject) reported, naming both records and the page?",
        len(fk) == 1 and set(fk[0]["records"]) == {a["id"], b["id"]} and fk[0]["subject"] == subj,
        f"fork on {subj!r} naming records {sorted(fk[0]['records'])}; a fork is reported even if the page agrees "
        f"with one head",
    )
    try:
        P.Port(v, store).read_status(subj)
        raised = False
    except P.ForkError as e:
        raised = True
        msg = str(e)
    ask(
        "Q3h",
        "Does a fork stop read_status instead of answering silently?",
        raised,
        f"ForkError: {msg}",
    )
    P.write_page_status(v, subj, "stub")
    c = P.make(
        "StatusChange",
        "alice",
        "2026-12-21T10:00:00Z",
        subject=subj,
        to="stub",
        **{"from": "stub"},
        after=sorted([a["id"], b["id"]]),
    )
    store.append(c)
    f5 = [x for x in P.check(v, store) if x["subject"] == subj]
    ask(
        "Q3i",
        "Is the fork cleared by a status change that follows both heads?",
        f5 == [],
        "a StatusChange whose `after` lists both heads leaves one head; the fork finding is gone and the page "
        "agrees with it",
    )
    # since: removal detected
    snap = tmp / "snapshot"
    shutil.copytree(v / ".byoo", snap)
    first = store.load().records[0]
    L.remove_for_test(v, first)  # a seeded removal in the working store
    fs = P.check(v, store, since=snap)
    ask(
        "Q3j",
        "Does check --since report a record removed from the store?",
        any(x["kind"] == "removed-since" and x["records"] == [first["id"]] for x in fs),
        f"`removed-since` names {first['id']}; (the store's own interface has no remove: the removal is a "
        f"seeded edit of the file in the scratch copy)",
    )
    # since: an edited record (same id, other content) is detected by the id rule
    victim = next(
        r for r in store.load().records if r["kind"] == "StatusChange" and r["to"] == "done"
    )
    path = v / ".byoo" / L.path_fn(victim)
    path.write_text(
        path.read_text(encoding="utf-8").replace(
            f'b:subject "{victim["subject"]}" ;', f'b:subject "{victim["subject"]}-x" ;', 1
        ),
        encoding="utf-8",
    )
    fa = [x for x in P.check(v, store, pages_on=False) if x["kind"] == "altered-record"]
    ask(
        "Q3k",
        "Is a hand-edited record (same id, other content) reported?",
        len(fa) == 1 and fa[0]["records"] == [victim["id"]],
        f"`altered-record` names {victim['id']}: the id is a hash of the content, so a record edited in "
        "place no longer hashes to its id; an edit therefore cannot pass as the original (a check on the "
        "store alone, no earlier copy needed)",
    )
    out()


# -------------------------------------------------------------------------------- part 4: write order, rename
def part_order_rename(tmp: Path) -> None:
    out("## 4. Write order, rename and merge")
    out()
    v = tmp / "order"
    shutil.copytree(SAMPLE / "required", v)
    store = P.Store(v, P.LAYOUTS[P.DEFAULT_LAYOUT])
    store.init()
    P.adopt(v, store, by="alice", at=T0)
    pg = P.pages(v)
    drafts = sorted(n for n, p in pg.items() if p.status == "draft")
    a, b = drafts[0], drafts[1]
    # page first, record fails
    try:
        P.set_status(
            v,
            store,
            a,
            "done",
            by="alice",
            at="2026-12-20T14:00:00Z",
            order="page-first",
            fail="second",
        )
    except P.SimulatedFailure:
        pass
    f_pf = P.check(v, store)
    false_claims_pf = P.false_claims(v, store)
    # record first, page fails
    try:
        P.set_status(
            v,
            store,
            b,
            "done",
            by="alice",
            at="2026-12-20T14:00:01Z",
            order="record-first",
            fail="second",
        )
    except P.SimulatedFailure:
        pass
    f_rf = P.check(v, store)
    false_claims_rf = P.false_claims(v, store)
    ask(
        "Q4a",
        "Is the record written before or after the page?",
        [f["kind"] for f in f_pf if f["subject"] == a] == ["unrecorded-status"]
        and [f["kind"] for f in f_rf if f["subject"] == b] == ["unrecorded-status"]
        and false_claims_pf == []
        and false_claims_rf == [b],
        f"AFTER the page (page first, then the record). A failure of the second write is flagged either way "
        f"(same finding), but after record-first failure the append-only store holds a status change the page "
        f"never had ({b!r}, a false claim that cannot be removed), and after page-first failure the store holds "
        f"nothing false (it is behind the page, which is the same state as a hand edit, so no new finding kind "
        f"is needed). Re-running the command repairs both",
    )
    r = P.set_status(v, store, a, "done", by="alice", at="2026-12-20T14:05:00Z")
    r2 = P.set_status(v, store, b, "done", by="alice", at="2026-12-20T14:06:00Z")
    ask(
        "Q4b",
        "Does re-running the command repair either failure with no duplicate record?",
        P.check(v, store) == [] and r == "appended" and r2 == "page-written",
        f"page-first failure: re-run appends the record (`{r}`); record-first failure: re-run writes the page "
        f"only (`{r2}`) because the head already says done",
    )
    refused = False
    try:
        P.set_status(v, store, a, "bogus", by="alice", at=T0)
    except P.Refusal:
        refused = True
    ask(
        "Q4c",
        "Does a refused change write nothing?",
        refused and P.check(v, store) == [],
        "unknown status refuses before either write",
    )
    # rename: file renamed on disk, then Rename record
    done = sorted(n for n, p in P.pages(v).items() if p.status == "done")
    old = done[2]
    new = old + "-renamed"
    src = P.pages(v)[old].path
    src.rename(src.with_name(new + ".md"))
    f = P.check(v, store)
    kinds = sorted(x["kind"] for x in f)
    P.set_rename(store, old, new, "rename", by="alice", at="2026-12-20T15:00:00Z")
    f_after = P.check(v, store)
    port = P.Port(v, store)
    s_new = port.read_status_marked(new)
    P.set_status(v, store, new, "draft", by="alice", at="2026-12-20T15:10:00Z")
    hist = P.history(store.load().records, new, resolver=P.Resolver(store.load().records))
    # cycle guard
    P.set_rename(store, new, old, "rename", by="alice", at="2026-12-20T15:20:00Z")
    res = P.Resolver(store.load().records)
    ask(
        "Q4d",
        "What does a rename do to records?",
        kinds == ["orphan-record", "unrecorded-status"]
        and f_after == []
        and s_new == ("done", "record")
        and len(hist["heads"]) == 1
        and hist["heads"][0]["to"] == "draft"
        and len(hist["records"]) == 2
        and res.resolve(old) in (old, new),
        f"after the file rename, check reports {kinds} (the old name's records have no page; the new page "
        f"looks like a new page whose status is not initial). One Rename record (from, to, how=rename) clears both: "
        f"records of the old name resolve to the new name and are not rewritten; read_status({new!r}) = {s_new}; "
        f"a new status change under the new name follows the old history's head (history length "
        f"{len(hist['records'])}). A cycle (old->new, then new->old) terminates: renames are applied in (time, id) order to an alias table, so every name ends at the last target",
    )
    # merge: M1 absorbed into M2; both have histories
    v2 = tmp / "merge"
    shutil.copytree(SAMPLE / "required", v2)
    s2 = P.Store(v2, P.LAYOUTS[P.DEFAULT_LAYOUT])
    s2.init()
    P.adopt(v2, s2, by="alice", at=T0)
    dn = sorted(n for n, p in P.pages(v2).items() if p.status == "done")
    m1, m2 = dn[3], dn[4]
    P.pages(v2)[m1].path.unlink()
    P.set_rename(s2, m1, m2, "merge", by="alice", at="2026-12-20T16:00:00Z")
    f_merge = P.check(v2, s2)
    f_naive = P.check(v2, s2, merge_carries=True)
    ask(
        "Q4e",
        "What does a merge do to records (two histories, one surviving page)?",
        f_merge == [] and [x["kind"] for x in f_naive] == ["fork"],
        f"if a merge carried the absorbed name's records to the survivor, the survivor would have two heads "
        f"(check reports {[x['kind'] for x in f_naive]}); so a Rename with how=merge retires the absorbed name "
        f"(its records stay as history, not an orphan) and the survivor's status reads from its own history. "
        f"The check then reports {f_merge or 'nothing'}",
    )
    out()


# ------------------------------------------------------------------------------------- part 5: id and layouts
def part_id() -> None:
    out("## 5. The record id")
    out()
    r1 = P.make("StatusChange", "alice", T0, subject="x", to="done")
    r2 = P.make("StatusChange", "alice", T0, subject="x", to="done")
    r3 = P.make("StatusChange", "alice", "2026-12-20T10:00:01Z", subject="x", to="done")
    r4 = P.make("StatusChange", "bob", T0, subject="x", to="done")
    r5 = P.make("StatusChange", "alice", T0, subject="x", to="done", via="env")
    ask(
        "Q5a",
        "Does the id rule (content plus actor plus time) give one record for byte-identical, two otherwise?",
        r1["id"] == r2["id"]
        and P.render_block(r1) == P.render_block(r2)
        and len({r1["id"], r3["id"], r4["id"], r5["id"]}) == 4,
        "same content, actor and second: one id and one byte sequence; a different second, a different actor "
        "or a different recorded `via`: four distinct ids. Two appends by one actor within one second are one "
        "record (stated in OD4)",
    )
    out()


def store_bytes(root: Path) -> dict[str, bytes]:
    base = root / ".byoo"
    return {
        p.relative_to(base).as_posix(): p.read_bytes()
        for p in sorted(base.rglob("*"))
        if p.is_file()
    }


def make_origin(tmp: Path, layout: P.Layout, tag: str = "origin") -> Path:
    o = tmp / f"{tag}-{layout.name}"
    shutil.copytree(SAMPLE / "required", o)
    git(o, "init", "-q")
    for k, v in (
        ("user.name", "Origin"),
        ("user.email", "o@example.org"),
        ("commit.gpgsign", "false"),
    ):
        git(o, "config", k, v)
    st = P.Store(o, layout)
    st.init()
    P.adopt(o, st, by="alice", at=T0)
    git(o, "add", "-A")
    git(o, "commit", "-q", "-m", "base")
    return o


def clone(origin: Path, dest: Path, who: str) -> Path:
    sh("git", "clone", "-q", str(origin), str(dest))
    for k, v in (
        ("user.name", who),
        ("user.email", f"{who}@example.org"),
        ("commit.gpgsign", "false"),
    ):
        git(dest, "config", k, v)
    return dest


def try_merge(into: Path, other: Path) -> str:
    git(into, "fetch", "-q", str(other), "HEAD")
    before = git(into, "rev-parse", "HEAD").stdout
    r = git(into, "merge", "--no-edit", "-q", "FETCH_HEAD", ok=False)
    if r.returncode != 0:
        git(into, "merge", "--abort", ok=False)
        return "conflict"
    return "up-to-date" if git(into, "rev-parse", "HEAD").stdout == before else "merged"


def status_rec(root: Path, store: P.Store, subj: str, to: str, by: str, at: str):
    recs = store.load().records
    h = P.history(recs, subj)["heads"]
    return P.make(
        "StatusChange",
        by,
        at,
        subject=subj,
        to=to,
        **({"from": h[0]["to"]} if h else {}),
        after=sorted(x["id"] for x in h),
    )


def run_layout(tmp: Path, L: P.Layout) -> tuple[dict, int]:
    import random

    origin = make_origin(tmp, L)
    base_recs = P.Store(origin, L).load().records
    subs = sorted({r["subject"] for r in base_recs if r["kind"] == "StatusChange"})
    res = {
        s: {
            "conflict": 0,
            "n": 0,
            "incomplete": 0,
            "dups": 0,
            "fork_ok": 0,
            "bytes_equal": 0,
            "same_records": 0,
            "idem": 0,
            "gitattrs": L.attrs,
        }
        for s in ("S1", "S2", "S3")
    }
    for i in range(N_TRIALS):
        rng = random.Random(i)
        for sc in ("S1", "S2", "S3"):
            c1 = clone(origin, tmp / f"{L.name}-{sc}-{i}-1", "alice")
            c2 = clone(origin, tmp / f"{L.name}-{sc}-{i}-2", "bob")
            s1, s2 = P.Store(c1, L), P.Store(c2, L)
            a, b, c, d = rng.sample(subs, 4)
            day = f"2026-12-{21 + (i % 5):02d}"
            t1, t2 = f"{day}T09:00:0{i % 10}Z", f"{day}T09:01:0{i % 10}Z"
            if sc == "S1":
                mine = [status_rec(c1, s1, x, "done", "alice", t1) for x in (a, b)]
                theirs = [status_rec(c2, s2, x, "stub", "bob", t2) for x in (c, d)]
            elif sc == "S2":
                mine = [status_rec(c1, s1, a, "done", "alice", t1)]
                theirs = [status_rec(c2, s2, a, "stub", "bob", t2)]
            else:
                r = status_rec(c1, s1, a, "done", "alice", t1)
                mine, theirs = [r], [dict(r)]
            for r in mine:
                s1.append(r)
            for r in theirs:
                s2.append(r)
            for cc in (c1, c2):
                git(cc, "add", "-A")
                git(cc, "commit", "-q", "-m", "append")
            res[sc]["n"] += 1
            c1b, c2b = tmp / f"{L.name}-{sc}-{i}-1b", tmp / f"{L.name}-{sc}-{i}-2b"
            shutil.copytree(c1, c1b)
            shutil.copytree(c2, c2b)
            m1 = try_merge(c1, c2)  # alice merges bob's
            if m1 == "conflict":
                res[sc]["conflict"] += 1
                continue
            m2 = try_merge(c2b, c1b)  # bob merges alice's (from copies taken before either merged)
            ld = P.Store(c1, L).load()
            ids = [r["id"] for r in ld.records]
            want = {r["id"] for r in mine + theirs}
            if not want <= set(ids):
                res[sc]["incomplete"] += 1
            if len(ids) != len(set(ids)) or ld.dups or ld.collisions:
                res[sc]["dups"] += 1
            if m2 != "conflict" and store_bytes(c1) == store_bytes(c2b):
                res[sc]["bytes_equal"] += 1
            if m2 != "conflict" and [r["id"] for r in P.Store(c2b, L).load().records] == ids:
                res[sc]["same_records"] += 1
            if try_merge(c1, c2) == "up-to-date":
                res[sc]["idem"] += 1
            if sc == "S2":
                forks = [x for x in P.check(c1, P.Store(c1, L), pages=False) if x["kind"] == "fork"]
                if len(forks) == 1 and set(forks[0]["records"]) == {mine[0]["id"], theirs[0]["id"]}:
                    res[sc]["fork_ok"] += 1
    for cc in tmp.glob(f"{L.name}-S*"):
        shutil.rmtree(cc, ignore_errors=True)
    return res, len(base_recs)


def part_layouts(tmp: Path) -> dict:
    out("## 6. Two real git clones, appending and merging, under each layout")
    out()
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(len(P.LAYOUTS)) as ex:
        futs = {n: ex.submit(run_layout, tmp, L) for n, L in P.LAYOUTS.items()}
        done = {n: f.result() for n, f in futs.items()}
    matrix = {n: r for n, (r, _) in done.items()}
    nbase = next(iter(done.values()))[1]
    out(
        f"{N_TRIALS} trials per cell; each trial = two fresh clones of a vault with an adopted store of "
        f"{nbase} records, each appending, committed, then merged with plain `git merge` "
        f"(plus the committed `.gitattributes` where the layout has one). Cells: textual conflicts / trials; "
        f"clean merges that kept every record; clean merges with a duplicate id or a collision; "
        f"clean merges where the two merge directions (alice merges bob's, bob merges alice's) give the same "
        f"store bytes; a repeated merge is a no-op."
    )
    out()
    out(
        "| layout | git setting | S1 different subjects | S2 same subject, same from | S3 byte-identical record |"
    )
    out("|---|---|---|---|---|")

    def cell(r: dict, extra: str = "") -> str:
        clean = r["n"] - r["conflict"]
        return (
            f"{r['conflict']}/{r['n']} conflict; {clean - r['incomplete']}/{clean} complete; "
            f"{r['dups']} dup; {r['bytes_equal']}/{clean} same bytes; {r['idem']}/{clean} idem{extra}"
        )

    for name, res in matrix.items():
        out(
            f"| `{name}` | {res['S1']['gitattrs'] or 'none'} | {cell(res['S1'])} | "
            f"{cell(res['S2'], '; fork ' + str(res['S2']['fork_ok']) + '/' + str(res['S2']['n'] - res['S2']['conflict']))}"
            f" | {cell(res['S3'])} |"
        )
    out()
    return matrix


def layout_asserts(m: dict) -> None:
    def conflicts(layout: str, sc: str) -> int:
        return m[layout][sc]["conflict"]

    def clean_ok(layout: str) -> bool:
        return all(
            m[layout][s]["incomplete"] == 0 and m[layout][s]["dups"] == 0
            for s in ("S1", "S2", "S3")
        )

    union = [n for n, L in P.LAYOUTS.items() if L.union]
    default_single = [n for n, L in P.LAYOUTS.items() if L.single and not L.union]
    ask(
        "Q6a",
        "Which layouts merge two clones' appends with no manual edit (R-5), with the setting committed?",
        all(
            sum(conflicts(n, s) for s in ("S1", "S2", "S3")) == 0
            for n in union + ["file-per-record"]
        )
        and all(clean_ok(n) for n in union + ["file-per-record"]),
        f"zero conflicts in S1, S2 and S3, every record kept, no duplicate id: {union + ['file-per-record']} "
        f"(the union ones need `.gitattributes merge=union`, which `init` writes and which is committed)",
    )
    ask(
        "Q6b",
        "What happens to single files rewritten in sorted order with git's default merge?",
        all(conflicts(n, "S1") > 0 for n in default_single),
        f"every one of {default_single} had textual conflicts on different subjects (S1): "
        f"{ {n: conflicts(n, 'S1') for n in default_single} } of {N_TRIALS}; "
        f"they fail R-5 unless a merge driver is supplied",
    )
    ask(
        "Q6c",
        "Does the ant-rdf layout (one file per date and target) merge as it is?",
        conflicts("ant-date-target", "S1") == 0 and conflicts("ant-date-target", "S2") > 0,
        f"different subjects never conflict (separate files), the same subject on one day always does "
        f"({conflicts('ant-date-target', 'S2')} of {N_TRIALS} in S2): precisely the fork case, which must "
        f"merge textually. With union it merges ({conflicts('ant-date-target-union', 'S2')} conflicts)",
    )
    ask(
        "Q6d",
        "Is a byte-identical record from two clones one record after merge, in every layout?",
        all(
            m[n]["S3"]["dups"] == 0
            and m[n]["S3"]["incomplete"] == 0
            and m[n]["S3"]["conflict"] == 0
            for n in m
        ),
        f"S3: 0 conflicts and 0 duplicates in all {len(m)} layouts: git takes an identical change on both sides "
        f"once, and the reader drops a same-id same-bytes repeat",
    )
    ask(
        "Q6e",
        "Is the fork reported after a clean merge of same-subject appends, in every layout that merges?",
        all(m[n]["S2"]["fork_ok"] == m[n]["S2"]["n"] - m[n]["S2"]["conflict"] for n in m),
        "every clean S2 merge gave exactly one fork finding naming both records",
    )
    ask(
        "Q6f",
        "Is the merged store the same bytes whichever clone merges?",
        all(
            m[n][s]["bytes_equal"] == m[n][s]["n"] - m[n][s]["conflict"]
            for n in m
            for s in ("S1", "S2", "S3")
            if not P.LAYOUTS[n].union
        ),
        "for the layouts that sort their content (and one file per record) both merge directions give "
        "identical bytes; for the union layouts see the table: an append-ordered file can differ in order "
        "between two clones' merged files",
    )
    ask(
        "Q6g",
        "For the union layouts, do the two merge directions give the same records though not the same bytes?",
        all(m[n][s]["same_records"] == m[n][s]["n"] for n in union for s in ("S1", "S2", "S3"))
        and any(m[n][s]["bytes_equal"] < m[n][s]["n"] for n in union for s in ("S1", "S2")),
        "the record sets are equal in every trial, but the files differ in the order of the appended "
        "lines or blocks (the order in which the two sides' additions are joined depends on the direction), so two clones' working files are not byte-identical "
        "until the next rewrite; reads sort by (time, id), so no reader sees a difference",
    )
    out()


def part_pages(tmp: Path) -> None:
    out("## 6b. The same status change in two clones, end to end (pages and records)")
    out()
    L = P.LAYOUTS["file-per-record"]
    origin = make_origin(tmp, L, "pages")
    drafts = sorted(n for n, p in P.pages(origin).items() if p.status == "draft")
    res = {}
    for label, to2 in (("different `to`", "stub"), ("same `to`", "done")):
        c1 = clone(origin, tmp / f"pg-{label[:4]}-1", "alice")
        c2 = clone(origin, tmp / f"pg-{label[:4]}-2", "bob")
        subj = drafts[0] if to2 == "stub" else drafts[1]
        for c, to, who, at in (
            (c1, "done", "alice", "2026-12-22T09:00:00Z"),
            (c2, to2, "bob", "2026-12-22T09:00:05Z"),
        ):
            r = cli(c, "status", subj, to, "--actor", who, "--at", at, layout=L.name)
            assert r.returncode == 0, r.stderr
            git(c, "add", "-A")
            git(c, "commit", "-q", "-m", "status")
        m = try_merge(c1, c2)
        forks = (
            [x for x in P.check(c1, P.Store(c1, L)) if x["kind"] == "fork"]
            if m != "conflict"
            else []
        )
        res[label] = (m, forks)
    ask(
        "Q6h",
        "What does the user meet when two clones set the same page's status, end to end?",
        res["different `to`"][0] == "conflict"
        and res["same `to`"][0] == "merged"
        and len(res["same `to`"][1]) == 1
        and res["same `to`"][1][0]["same_to"] is True,
        "different statuses: the PAGE conflicts on its `status:` line (git, whichever layout holds the "
        "records; the records themselves merge, section 6), so the person resolves the page by hand while the store files of the "
        "same merge do not conflict (in this layout) and show the fork afterwards (the S2 case). Same status in both: pages "
        "merge cleanly, the records still fork (two heads with the same `to`, flagged `same_to` as data) "
        "until a status change follows both",
    )
    out()


def part_scale(tmp: Path) -> None:
    out("## 7. Sizes and times (recorded, not gated)")
    out()
    out(
        "| layout | store bytes at adopt (71 pages, 66 records) | files | append one record at 66 | append one at 1000 | load 1000 |"
    )
    out("|---|---|---|---|---|---|")
    for L in P.LAYOUTS.values():
        v = tmp / f"scale-{L.name}"
        shutil.copytree(SAMPLE / "required", v)
        st = P.Store(v, L)
        st.init()
        P.adopt(v, st, by="alice", at=T0)
        sb = store_bytes(v)
        size, nfiles = sum(len(b) for b in sb.values()), len(sb)
        t = time.perf_counter()
        st.append(
            P.make(
                "Waiver",
                "alice",
                "2026-12-22T00:00:00Z",
                constraint="C",
                subject="x",
                justification="j",
            )
        )
        t66 = time.perf_counter() - t
        have = len(st.load().records)
        st.append_many(
            [
                P.make(
                    "Waiver",
                    "alice",
                    f"2027-01-01T00:{k // 60 % 60:02d}:{k % 60:02d}Z",
                    constraint=f"C{k}",
                    subject="x",
                    justification="j",
                )
                for k in range(1000 - have)
            ]
        )
        t = time.perf_counter()
        st.append(
            P.make(
                "Waiver",
                "alice",
                "2027-02-01T00:00:00Z",
                constraint="CZ",
                subject="x",
                justification="j",
            )
        )
        t1000 = time.perf_counter() - t
        t = time.perf_counter()
        n = len(st.load().records)
        tl = time.perf_counter() - t
        out(
            f"| `{L.name}` | {size} | {nfiles} | {t66 * 1000:.0f} ms | {t1000 * 1000:.0f} ms | {tl:.2f} s ({n} records) |"
        )
        shutil.rmtree(v, ignore_errors=True)
    v = tmp / "chk"
    shutil.copytree(SAMPLE / "required", v)
    st = P.Store(v, P.LAYOUTS[P.DEFAULT_LAYOUT])
    st.init()
    P.adopt(v, st, by="alice", at=T0)
    t = time.perf_counter()
    P.check(v, st)
    out()
    out(
        f"check on the 71-page vault with 66 records (default layout `{P.DEFAULT_LAYOUT}`): {time.perf_counter() - t:.2f} s."
    )
    out()


def main() -> int:
    keep = os.environ.get("KEEP")
    tmp = Path(tempfile.mkdtemp(prefix="wp5d-"))
    try:
        out("# WP5d-U1 prototype results")
        out()
        out(
            f"Generated by `bash spikes/wp5d/run_all.sh` at {time.strftime('%Y-%m-%d', time.gmtime())} "
            f"on commit {git(REPO, 'rev-parse', '--short', 'HEAD').stdout.strip()}; sample: node-pages vault, 3 sub-vaults, 210 pages."
        )
        out()
        part_join(tmp)
        part_command(tmp)
        part_reconcile(tmp)
        part_order_rename(tmp)
        part_id()
        m = part_layouts(tmp)
        layout_asserts(m)
        part_pages(tmp)
        part_scale(tmp)
        out("## Not measured")
        out()
        for s in NOT_MEASURED:
            out(f"- {s}")
        out()
        out(f"asserts: {'FAILED ' + ', '.join(FAILS) if FAILS else 'all passed'}")
        (HERE / "results.md").write_text("\n".join(LINES) + "\n", encoding="utf-8")
        return 1 if FAILS else 0
    finally:
        if not keep:
            shutil.rmtree(tmp, ignore_errors=True)


NOT_MEASURED = [
    "Page conflicts: a status changed in two clones to different values also conflicts on the page's `status:` line, in every layout; that is git on the pages, outside the store, and was not varied.",
    "A real concurrent session (two people over hours): clones are made and merged in a loop on one machine, with injected times.",
    "More than two clones, long-lived branches, rebase workflows (only `git merge` was run).",
    "Records on pages of types the export does not write as nodes beyond counting them; the ANT pairing; roles (the port supplies none here).",
    "Windows line endings and non-ASCII subject names in the store (the writer escapes quotes, backslashes and control characters; no non-ASCII name was tried).",
    "Store sizes above 1000 records, and git repository growth over many merges.",
    "The merge driver option (a custom `merge=byoo` driver that sorts) was not built; only the stock `union` driver was.",
]

if __name__ == "__main__":
    raise SystemExit(main())

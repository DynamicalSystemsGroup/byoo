"""Spike for the TS-2 with TS-4 study (WP2 R-10): what git does when two clones move a stage.

Measures, with the real git on this machine and the standard library only, what a merge of two clones
that each move a process stage does for each way of holding process state that the study considers,
and whether git's SSH signatures can attribute and verify a write. Nothing is installed; every
repository lives in a work directory under this spike's own directory, removed at the end.

Run: uv run python docs/trade-studies/spikes/ts2-ts4/two_clones.py
Output: one line per scenario, `scenario: outcome`, deterministic (no hashes, no times).
"""

import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE / ".work"
ENV = {
    "GIT_CONFIG_GLOBAL": "/dev/null",
    "GIT_CONFIG_SYSTEM": "/dev/null",
    "GIT_AUTHOR_DATE": "2026-12-20T12:00:00Z",
    "GIT_COMMITTER_DATE": "2026-12-20T12:00:00Z",
    "PATH": "/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin",
    "HOME": str(WORK),
}


def git(cwd, *args, check=True, who="alice"):
    env = dict(
        ENV,
        GIT_AUTHOR_NAME=who,
        GIT_AUTHOR_EMAIL=f"{who}@example.org",
        GIT_COMMITTER_NAME=who,
        GIT_COMMITTER_EMAIL=f"{who}@example.org",
    )
    p = subprocess.run(
        ["git", "-c", "init.defaultBranch=main", "-c", "core.autocrlf=false", *args],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    if check and p.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {p.stderr.strip()}")
    return p


def setup(name, files):
    """A bare origin and two clones, X (alice) and Y (bob), all holding `files` at the start."""
    base = WORK / name
    origin, x, y = base / "origin.git", base / "x", base / "y"
    base.mkdir(parents=True)
    git(base, "init", "--bare", str(origin))
    git(base, "clone", str(origin), str(x))
    for rel, content in files.items():
        (x / rel).parent.mkdir(parents=True, exist_ok=True)
        (x / rel).write_bytes(content if isinstance(content, bytes) else content.encode())
    git(x, "add", "-A")
    git(x, "commit", "-m", "start")
    git(x, "push", "origin", "HEAD:main")
    git(base, "clone", "-b", "main", str(origin), str(y))
    return x, y


def edit(repo, rel, new, who, msg, mode="w"):
    p = repo / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    if mode == "a":
        p.write_text(p.read_text() + new)
    else:
        p.write_bytes(new if isinstance(new, bytes) else new.encode())
    git(repo, "add", "-A")
    git(repo, "commit", "-m", msg, who=who)


def merge_outcome(x, y):
    """X pushes first; Y pulls (a merge). Returns (clean?, Y's merged files)."""
    git(x, "push", "origin", "HEAD:main")
    git(y, "fetch", "origin")
    p = git(y, "merge", "--no-edit", "origin/main", check=False, who="bob")
    return p.returncode == 0


def scenario_state_file():
    files = {"lifecycle.toml": 'stage = "read"\nset_by = "alice"\n'}
    out = []
    for label, xs, ys in (
        ("different stages", ("code", "alice"), ("check", "bob")),
        ("same stage, different signer", ("code", "alice"), ("code", "bob")),
        ("same stage, same signer", ("code", "alice"), ("code", "alice")),
    ):
        x, y = setup("state-" + label.replace(",", "").replace(" ", "-"), files)
        edit(x, "lifecycle.toml", f'stage = "{xs[0]}"\nset_by = "{xs[1]}"\n', "alice", "x moves")
        edit(y, "lifecycle.toml", f'stage = "{ys[0]}"\nset_by = "{ys[1]}"\n', "bob", "y moves")
        out.append(
            f"stage held in one state file (a field or a separate file), {label}: "
            + ("merged clean" if merge_outcome(x, y) else "merge conflict, a person must resolve")
        )
    return out


def scenario_turtle_neighbours():
    start = (
        '<p/project> <p/stage> "read" .\n'
        '<p/project> <p/stageSetBy> "alice" .\n'
        '<p/waiver/1> <p/waivedBy> "alice" .\n'
    )
    x, y = setup("turtle", {"process.nt": start})
    edit(x, "process.nt", start.replace('"read"', '"code"'), "alice", "x moves stage")
    edit(
        y,
        "process.nt",
        start.replace(
            '"alice" .\n<p/waiver', '"alice" .\n<p/signature/1> <p/signedBy> "bob" .\n<p/waiver'
        ),
        "bob",
        "y adds a record sorted next to the stage",
    )
    return [
        "one sorted triples file, one clone moves the stage and the other adds an unrelated record "
        "sorted next to it: "
        + ("merged clean" if merge_outcome(x, y) else "merge conflict, a person must resolve")
    ]


def projection_forks(events):
    """The projection a study would need: events name the stage they move from; two events with the
    same `from` are a fork."""
    seen, forks = {}, []
    for e in events:
        if e["from"] in seen:
            forks.append((seen[e["from"]]["to"], e["to"]))
        seen[e["from"]] = e
    return forks


def scenario_same_triple_and_fields():
    start = (
        '<p/project> <p/stage> "read" .\n'
        '<p/project> <p/stageSetBy> "alice" .\n'
        '<p/waiver/1> <p/waivedBy> "alice" .\n'
    )
    x, y = setup("same-triple", {"process.nt": start})
    edit(x, "process.nt", start.replace('"read"', '"code"'), "alice", "x moves stage")
    edit(y, "process.nt", start.replace('"read"', '"check"'), "bob", "y moves stage")
    out = [
        "one sorted triples file, both clones change the same stage triple to different values: "
        + ("merged clean" if merge_outcome(x, y) else "merge conflict, a person must resolve")
    ]
    pages = {
        "pages/a.md": "---\nstatus: stub\n---\nbody a\n",
        "pages/b.md": "---\nstatus: stub\n---\nbody b\n",
    }
    for label, xp, yp in (("different pages", "a", "b"), ("the same page", "a", "a")):
        x, y = setup("fields-" + label.replace(" ", "-"), pages)
        edit(x, f"pages/{xp}.md", f"---\nstatus: draft\n---\nbody {xp}\n", "alice", "x sets")
        edit(y, f"pages/{yp}.md", f"---\nstatus: done\n---\nbody {yp}\n", "bob", "y sets")
        out.append(
            f"status held as a field of each page, both clones set a status on {label}: "
            + ("merged clean" if merge_outcome(x, y) else "merge conflict, a person must resolve")
        )
    return out


def scenario_event_files():
    ev0 = {"from": "none", "to": "read", "actor": "alice"}
    x, y = setup("events-files", {"log/0001-start.json": json.dumps(ev0)})
    edit(
        x,
        "log/0002-x.json",
        json.dumps({"from": "read", "to": "code", "actor": "alice"}),
        "alice",
        "x moves",
    )
    edit(
        y,
        "log/0002-y.json",
        json.dumps({"from": "read", "to": "check", "actor": "bob"}),
        "bob",
        "y moves",
    )
    clean = merge_outcome(x, y)
    events = [json.loads(p.read_text()) for p in sorted((y / "log").glob("*.json"))]
    forks = projection_forks(events)
    return [
        "one event per file, named by event, both clones move the stage from the same stage: "
        + ("merged clean" if clean else "merge conflict")
        + f"; the projection then reads {len(events)} events and finds {len(forks)} fork(s) "
        + f"({'; '.join(f'{a} against {b}' for a, b in forks) or 'none'})"
    ]


def scenario_event_single_log():
    start = json.dumps({"from": "none", "to": "read"}) + "\n"
    x, y = setup("events-jsonl", {"log.jsonl": start})
    edit(x, "log.jsonl", json.dumps({"from": "read", "to": "code"}) + "\n", "alice", "x", mode="a")
    edit(y, "log.jsonl", json.dumps({"from": "read", "to": "check"}) + "\n", "bob", "y", mode="a")
    return [
        "one append-only log file, both clones append an event: "
        + ("merged clean" if merge_outcome(x, y) else "merge conflict, a person must resolve")
    ]


def scenario_binary_store():
    x, y = setup("binary", {"store.bin": bytes(range(64))})
    edit(x, "store.bin", bytes(range(64, 128)), "alice", "x")
    edit(y, "store.bin", bytes(range(128, 192)), "bob", "y")
    return [
        "a binary store file (a quad store's data directory is of this kind), both clones change it: "
        + ("merged clean" if merge_outcome(x, y) else "merge conflict, a person must resolve")
    ]


def scenario_signatures():
    d = WORK / "sign"
    d.mkdir(parents=True)
    keys = {}
    for who in ("alice", "bob", "mallory"):
        k = d / f"key-{who}"
        r = subprocess.run(
            ["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", who, "-f", str(k)],
            capture_output=True,
            text=True,
            check=False,
        )
        if r.returncode != 0:
            return [f"SSH signatures: skipped, ssh-keygen failed ({r.stderr.strip()})"]
        keys[who] = k
    allowed = d / "allowed_signers"
    allowed.write_text(
        "".join(
            f"{w}@example.org {(keys[w].with_suffix('.pub')).read_text()}" for w in ("alice", "bob")
        )
    )
    repo = d / "repo"
    git(d, "init", str(repo))
    cfg = ["-c", "gpg.format=ssh", "-c", f"gpg.ssh.allowedSignersFile={allowed}"]
    res = {}
    for who in ("alice", "mallory"):
        (repo / "lifecycle.toml").write_text(f'stage = "code"\nset_by = "{who}"\n')
        git(repo, "add", "-A")
        git(
            repo,
            *cfg,
            "-c",
            f"user.signingkey={keys[who]}.pub",
            "commit",
            "-S",
            "-m",
            f"{who} moves",
            who=who,
        )
        v = git(repo, *cfg, "verify-commit", "HEAD", check=False)
        res[who] = v.returncode == 0
    (repo / "lifecycle.toml").write_text('stage = "test"\nset_by = "bob"\n')
    git(repo, "add", "-A")
    git(repo, "commit", "-m", "unsigned move", who="bob")
    unsigned = git(repo, *cfg, "verify-commit", "HEAD", check=False).returncode == 0
    return [
        "SSH-signed commit by a key in the allowed-signers file: "
        + ("verifies" if res["alice"] else "does not verify"),
        "SSH-signed commit by a key not in the allowed-signers file: "
        + ("verifies" if res["mallory"] else "does not verify"),
        "unsigned commit: " + ("verifies" if unsigned else "does not verify"),
    ]


def main():
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir()
    try:
        lines = []
        for fn in (
            scenario_state_file,
            scenario_turtle_neighbours,
            scenario_same_triple_and_fields,
            scenario_event_files,
            scenario_event_single_log,
            scenario_binary_store,
            scenario_signatures,
        ):
            lines += fn()
    finally:
        shutil.rmtree(WORK, ignore_errors=True)
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""scripts/check-refs.sh reads reference clones without writing to them (WP8-CI1-W).

The reference clones are read only: by file reads or `git --git-dir=<clone>/.git`.
These tests build temporary clones, so no real reference checkout is touched.
"""

import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECK_REFS = ROOT / "scripts" / "check-refs.sh"


def _env():
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["GIT_CONFIG_GLOBAL"] = os.devnull
    return env


def _git(clone, *args):
    return subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
        cwd=clone,
        check=True,
        capture_output=True,
        text=True,
        env=_env(),
        timeout=10,
    ).stdout.strip()


def _clone(tmp_path, name):
    clone = tmp_path / name
    clone.mkdir()
    _git(clone, "init", "-q")
    (clone / "a.txt").write_text("one\n")
    _git(clone, "add", "a.txt")
    _git(clone, "commit", "-q", "-m", "one")
    # Make the index's stat info stale: same content, an older mtime. A refreshing
    # `git status` would rewrite the index to record the new stat info.
    st = (clone / "a.txt").stat()
    os.utime(clone / "a.txt", ns=(st.st_atime_ns, st.st_mtime_ns - 10**10))
    return clone, _git(clone, "rev-parse", "HEAD")


def _table(tmp_path, rows):
    t = tmp_path / "references.md"
    lines = ["| Name | Path | Remote | Branch | Hash |", "|---|---|---|---|---|"]
    lines += [f"| {n} | {p} | none | main | {h} |" for n, p, h in rows]
    t.write_text("\n".join(lines) + "\n")
    return t


def _run(table):
    return subprocess.run(
        [str(CHECK_REFS), str(table)],
        check=False,
        capture_output=True,
        text=True,
        env=_env(),
        cwd=table.parent,
        timeout=10,
    )


def _index(clone):
    p = clone / ".git" / "index"
    return p.stat().st_mtime_ns, p.read_bytes()


def test_clean_clones_pass_and_index_is_not_written(tmp_path):
    clones = [_clone(tmp_path, n) for n in ("ref1", "ref2")]
    before = [_index(c) for c, _ in clones]
    r = _run(_table(tmp_path, [(c.name, c, h) for c, h in clones]))
    assert r.returncode == 0, r.stdout + r.stderr
    for c, h in clones:
        assert f"ok   {c.name} {h}" in r.stdout, r.stdout
    after = [_index(c) for c, _ in clones]
    assert [m for m, _ in after] == [m for m, _ in before], "index mtime changed"
    assert [b for _, b in after] == [b for _, b in before], "index bytes changed"


def test_changed_tracked_file_fails(tmp_path):
    (c1, h1), (c2, h2) = _clone(tmp_path, "ref1"), _clone(tmp_path, "ref2")
    (c1 / "a.txt").write_text("two\n")
    before = _index(c1)
    r = _run(_table(tmp_path, [("ref1", c1, h1), ("ref2", c2, h2)]))
    assert r.returncode != 0
    assert "FAIL ref1: working tree not clean:" in r.stdout, r.stdout
    assert "M a.txt" in r.stdout, r.stdout
    assert _index(c1) == before


def test_untracked_file_fails(tmp_path):
    (c1, h1), (c2, h2) = _clone(tmp_path, "ref1"), _clone(tmp_path, "ref2")
    (c2 / "new.txt").write_text("new\n")
    r = _run(_table(tmp_path, [("ref1", c1, h1), ("ref2", c2, h2)]))
    assert r.returncode != 0
    assert "FAIL ref2: working tree not clean:" in r.stdout, r.stdout
    assert "?? new.txt" in r.stdout, r.stdout


def test_wrong_head_fails(tmp_path):
    (c1, h1), (c2, _) = _clone(tmp_path, "ref1"), _clone(tmp_path, "ref2")
    r = _run(_table(tmp_path, [("ref1", c1, h1), ("ref2", c2, "0" * 40)]))
    assert r.returncode != 0
    assert "FAIL ref2: HEAD is" in r.stdout, r.stdout


def test_relative_path_is_read_against_the_repository_root():
    # A relative path in column 3 is read against the shared checkout's root, whatever
    # the working directory; here the root's parent holds a sibling clone, as `../<name>`.
    common = _git(ROOT, "rev-parse", "--path-format=absolute", "--git-common-dir")
    shared = Path(common).parent
    rel = os.path.relpath(shared.parent / "no-such-sibling-clone", shared)
    assert not rel.startswith("/")
    with tempfile.TemporaryDirectory() as d:
        table = Path(d) / "references.md"
        lines = ["| Name | Path | Remote | Branch | Hash |", "|---|---|---|---|---|"]
        lines += [f"| a | {rel} | none | main | {'1' * 40} |"] * 2
        table.write_text("\n".join(lines) + "\n")
        r = _run(table)
    assert r.returncode != 0
    assert f"FAIL a: {shared / rel} is not a git checkout" in r.stdout, r.stdout


def test_relative_path_from_a_linked_worktree_reads_against_the_shared_checkout(
    tmp_path,
):
    main = tmp_path / "main"
    (main / "scripts").mkdir(parents=True)
    (main / "scripts" / "check-refs.sh").write_bytes(CHECK_REFS.read_bytes())
    (main / "scripts" / "check-refs.sh").chmod(0o755)
    _git(main, "init", "-q")
    _git(main, "add", "scripts")
    _git(main, "commit", "-q", "-m", "s")
    wt = tmp_path / "wt" / "unit"
    _git(main, "worktree", "add", "-q", str(wt), "-b", "unit")
    clones = [_clone(tmp_path, n) for n in ("ref1", "ref2")]
    table = _table(tmp_path, [(c.name, f"../{c.name}", h) for c, h in clones])
    r = subprocess.run(
        [str(wt / "scripts" / "check-refs.sh"), str(table)],
        check=False,
        capture_output=True,
        text=True,
        env=_env(),
        cwd=wt,
        timeout=10,
    )
    assert r.returncode == 0, r.stdout + r.stderr
    for c, h in clones:
        assert f"ok   {c.name} {h}" in r.stdout, r.stdout

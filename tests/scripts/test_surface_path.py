"""No tracked file names the old contracts path except the kept rows of its table.

The record `work-packages/WP23-surface-citations.md` gives each file that named `contracts/surface.md`
(now `contracts/adapter.md`) one verdict and a reason: kept, reworded or removed. These tests read its
table and `git grep` of the tree. A file that names the old path needs a kept row; a kept row's file
must still name it; a reworded row's file names the old path no longer and names the new one; a removed
row's file is untracked and its reason names a commit that deleted it.

The checks are functions of a table text and a repository root, so that the planted cases can run them on
a small repository built here and show that each fault fails.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TABLE = ROOT / "work-packages" / "WP23-surface-citations.md"
OLD = "contracts/surface.md"
NEW = "contracts/adapter.md"
VERDICTS = ("kept", "reworded", "removed")
HASH = re.compile(r"\b[0-9a-f]{7,40}\b")


def git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-c", "core.quotepath=off", *args],
        cwd=root,
        check=False,
        capture_output=True,
        text=True,
    )


def rows(text: str) -> list[tuple[str, str, str]]:
    """The body rows of the table headed `File | Verdict | Reason`, as (file, verdict, reason)."""
    out: list[tuple[str, str, str]] = []
    inside = False
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.lstrip().startswith("|") and cells[:3] == ["File", "Verdict", "Reason"]:
            inside = True
            continue
        if not inside:
            continue
        if not line.lstrip().startswith("|"):
            break
        if set("".join(cells)) <= set("-: "):
            continue
        cells += [""] * (3 - len(cells))
        out.append((cells[0].strip("`"), cells[1], " | ".join(cells[2:])))
    return out


def naming(root: Path) -> set[str]:
    """The tracked files that name the old path."""
    return set(git(root, "grep", "-l", "-F", OLD).stdout.split())


def tracked(root: Path, path: str) -> bool:
    return bool(git(root, "ls-files", "--", path).stdout.strip())


def deleted_by(root: Path, path: str, short: str) -> bool:
    """Whether the commit `short` is on HEAD's history and deletes `path`."""
    log = git(root, "log", "--diff-filter=D", "--format=%H", "--", path).stdout.split()
    return any(h.startswith(short) for h in log)


def problems(text: str, root: Path) -> list[str]:
    found: list[str] = []
    table = rows(text)
    named = naming(root)
    by_file: dict[str, str] = {}
    for path, verdict, reason in table:
        if sum(1 for row in table if row[0] == path) > 1 and path not in by_file:
            found.append(f"{path}: more than one row")
        if verdict not in VERDICTS:
            found.append(f"{path}: verdict {verdict!r} is not one of {VERDICTS}")
            continue
        if not reason:
            found.append(f"{path}: no reason")
        by_file[path] = verdict
        if verdict == "kept" and path not in named:
            found.append(f"{path}: kept, but the file no longer names {OLD} (stale row)")
        elif verdict == "reworded":
            body = (root / path).read_text() if (root / path).is_file() else ""
            if path in named:
                found.append(f"{path}: reworded, but the file still names {OLD}")
            if NEW not in body:
                found.append(f"{path}: reworded, but the file does not name {NEW}")
        elif verdict == "removed":
            if tracked(root, path):
                found.append(f"{path}: removed, but the file is still tracked")
            elif not any(deleted_by(root, path, h) for h in HASH.findall(reason)):
                found.append(f"{path}: removed, but the reason names no commit that deleted it")
    for path in sorted(named):
        if path not in by_file:
            found.append(f"{path}: names {OLD} and has no row")
        elif by_file[path] != "kept":
            found.append(f"{path}: names {OLD} but its verdict is {by_file[path]}")
    return found


# --- the real tests -----------------------------------------------------------------------------


def test_the_table_exists_and_has_rows():
    assert TABLE.is_file()
    assert rows(TABLE.read_text())


def test_no_tracked_file_names_the_old_path_outside_a_kept_row():
    assert problems(TABLE.read_text(), ROOT) == []


# --- planted cases: each fault fails ------------------------------------------------------------

HEADER = "| File | Verdict | Reason |\n|---|---|---|\n"


def commit(repo: Path, message: str) -> str:
    git(repo, "add", "-A")
    git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", message)
    return git(repo, "rev-parse", "--short", "HEAD").stdout.strip()


def small(tmp_path: Path) -> tuple[Path, str]:
    """A repository with a kept file, a reworded one, and one removed by the returned commit."""
    repo = tmp_path / "r"
    repo.mkdir()
    git(repo, "init", "-q")
    (repo / "kept.md").write_text(f"data naming {OLD}\n")
    (repo / "reworded.md").write_text(f"see {NEW}\n")
    (repo / "gone.md").write_text(f"names {OLD}\n")
    commit(repo, "first")
    (repo / "gone.md").unlink()
    return repo, commit(repo, "remove gone")


def good(sha: str) -> str:
    return (
        HEADER
        + "| `kept.md` | kept | test data |\n"
        + "| `reworded.md` | reworded | a design record |\n"
        + f"| `gone.md` | removed | finished brief, removed in `{sha}` |\n"
    )


def test_a_true_table_has_no_problem(tmp_path):
    repo, sha = small(tmp_path)
    assert problems(good(sha), repo) == []


def test_a_file_naming_the_old_path_without_a_row_is_found(tmp_path):
    repo, sha = small(tmp_path)
    (repo / "new.md").write_text(f"{OLD}\n")
    git(repo, "add", "new.md")
    assert any("new.md" in p and "no row" in p for p in problems(good(sha), repo))


def test_a_row_with_a_verdict_outside_the_three_is_found(tmp_path):
    repo, sha = small(tmp_path)
    text = good(sha).replace("| kept |", "| keep |")
    assert any("verdict" in p for p in problems(text, repo))


def test_a_file_naming_the_old_path_under_a_reworded_row_is_found(tmp_path):
    repo, sha = small(tmp_path)
    text = good(sha).replace("`reworded.md` | reworded", "`kept.md` | reworded")
    assert any("still names" in p for p in problems(text, repo))


def test_a_stale_kept_row_is_found(tmp_path):
    repo, sha = small(tmp_path)
    (repo / "kept.md").write_text("no path here\n")
    assert any("stale" in p for p in problems(good(sha), repo))


def test_a_reworded_row_whose_file_lacks_the_new_path_is_found(tmp_path):
    repo, sha = small(tmp_path)
    (repo / "reworded.md").write_text("nothing\n")
    assert any("does not name" in p for p in problems(good(sha), repo))


def test_a_removed_row_whose_file_is_still_tracked_is_found(tmp_path):
    repo, sha = small(tmp_path)
    text = good(sha).replace("`gone.md`", "`kept.md`")
    assert any("still tracked" in p for p in problems(text, repo))


def test_a_removed_row_without_the_deleting_commit_is_found(tmp_path):
    repo, sha = small(tmp_path)
    text = good(sha).replace(sha, "deadbeef")
    assert any("no commit" in p for p in problems(text, repo))


def test_a_row_without_a_reason_is_found(tmp_path):
    repo, sha = small(tmp_path)
    text = good(sha).replace("| kept | test data |", "| kept |  |")
    assert any("no reason" in p for p in problems(text, repo))


def test_a_file_with_more_than_one_row_is_found(tmp_path):
    repo, sha = small(tmp_path)
    text = good(sha) + "| `kept.md` | kept | test data again |\n"
    assert any("more than one row" in p for p in problems(text, repo))

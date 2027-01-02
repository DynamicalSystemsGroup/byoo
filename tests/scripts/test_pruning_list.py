"""The pruning list (work-packages/WP18-pruning-list.md) is true: its rows, its references, its coverage.

The list records what WP18 deleted and the commit that removed it. These tests parse it and check it
against git: each row's paths are gone from the working tree, the row's commit is reachable from HEAD
and deletes the first path, and the first path reads at P (the last commit before the pruning). They also
check that the list names both reference commits, that P descends from the M5 merge with the same code
paths (or lists each difference), that every deletion between P and HEAD falls under some row, and that
every path of the kept set exists.

One row reads otherwise (WP41, default 13). The first mission's engine, `src/`, is not restored: the base phase 4
builds there is new work, so the row's check is that no file of `src/` at P is in the tree with its content at P,
unless `RESTORED` names it with the brief that restored it under mission R-16.

The checks are functions of a list text and a repository, so that the last block of tests can run them on
a small repository built here and show that each one fails on the fault it is for. The real tests run
them on this checkout and need its full history (CI fetches it); they skip, as `test_count_core.py`
does, when a reference commit is absent from a shallow clone.
"""

from __future__ import annotations

import glob
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
LIST = ROOT / "work-packages" / "WP18-pruning-list.md"
M5 = "b19acf7a"
# The paths whose content must be the same at P as at the M5 merge (WP18 R-1), or each difference listed.
CODE_PATHS = (
    "src",
    "packages",
    "spec",
    "tests",
    "scripts",
    "deploy",
    "docs",
    "spikes",
    "baselines",
    "pyproject.toml",
    "uv.lock",
    ".github",
)
ENGINE = "src/"
"""The first mission's engine: its row reads as not restored, not as gone."""
RESTORED: dict[str, str] = {}
"""A file of the engine restored with its content at P, under mission R-16: path -> the brief that restored it."""
MARKER = "PRUNING IN PROGRESS"
HEX40 = re.compile(r"[0-9a-f]{40}")
TICKED = re.compile(r"`([^`]+)`")

# Section headings of the list (second-level), as the checks find them.
REFERENCES = "Reference commits"
DIFFERENCES = "Code paths at P against the M5 merge"
DELETED = "Deleted groups"
KEPT_BECAUSE_READ = "Kept because a kept file reads it"
KEPT_SET = "The kept set"


# --- reading the list ---------------------------------------------------------------------------


@dataclass
class Doc:
    header: list[str]
    sections: dict[str, list[str]]


def parse(text: str) -> Doc:
    """Split the list into its header (before the first second-level heading) and its sections."""
    header: list[str] = []
    sections: dict[str, list[str]] = {}
    current = header
    for line in text.splitlines():
        if line.startswith("## "):
            current = sections.setdefault(line[3:].strip(), [])
        else:
            current.append(line)
    return Doc(header, sections)


def table_rows(lines: list[str]) -> list[list[str]]:
    """The body rows of the first table in `lines`, each as its cells; the header and rule are dropped."""
    rows = [
        [cell.strip() for cell in line.strip().strip("|").split("|")]
        for line in lines
        if line.lstrip().startswith("|")
    ]
    return rows[2:]


def ticked(cell: str) -> list[str]:
    return TICKED.findall(cell)


def in_progress(doc: Doc) -> bool:
    return any(line.strip() == MARKER for line in doc.header)


def under(path: str, listed: str) -> bool:
    """Whether `path` is the listed path or, when that ends in a slash, inside the listed folder."""
    return path == listed or (listed.endswith("/") and path.startswith(listed))


def covered(path: str, listed: list[str]) -> bool:
    return any(under(path, item) for item in listed)


def references(doc: Doc) -> tuple[str, str]:
    """The full hashes of the M5 merge and of P, from the reference table."""
    rows = table_rows(doc.sections.get(REFERENCES, []))
    m5 = p = ""
    for cells in rows:
        found = HEX40.findall(cells[1]) if len(cells) > 1 else []
        if not found:
            continue
        if found[0].startswith(M5):
            m5 = found[0]
        elif "(P)" in cells[0]:
            p = found[0]
    return m5, p


# --- git ----------------------------------------------------------------------------------------


def git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-c", "core.quotepath=off", *args],
        cwd=repo,
        check=False,
        capture_output=True,
        text=True,
    )


def has_commit(repo: Path, ref: str) -> bool:
    return git(repo, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}").returncode == 0


def is_ancestor(repo: Path, ancestor: str, descendant: str) -> bool:
    return git(repo, "merge-base", "--is-ancestor", ancestor, descendant).returncode == 0


def names(repo: Path, *args: str) -> list[str]:
    done = git(repo, args[0], "-z", *args[1:])  # -z goes before any `--` and its paths
    assert done.returncode == 0, done.stderr
    return [name for name in done.stdout.split("\0") if name]


def in_tree(repo: Path, path: str) -> bool:
    """Whether the working tree holds the path: tracked, or present and not ignored.

    A folder left holding only ignored files (a bytecode cache) is gone for this purpose, and so is a
    tracked file that is no longer on disk.
    """
    listed = names(repo, "ls-files", "--cached", "--others", "--exclude-standard", "--", path)
    return any((repo / name).exists() for name in listed)


def deleted_by(repo: Path, commit: str) -> list[str]:
    """The paths the commit deletes against its first parent."""
    return names(
        repo, "diff", "--name-only", "--no-renames", "--diff-filter=D", f"{commit}^1", commit
    )


def reads_at(repo: Path, commit: str, path: str) -> bool:
    return git(repo, "cat-file", "-e", f"{commit}:{path.rstrip('/')}").returncode == 0


# --- the checks ---------------------------------------------------------------------------------


def restores(repo: Path, p: str, folder: str, restored: dict[str, str]) -> list[str]:
    """The files under `folder` in the tree holding the content of a file of `folder` at P, at any path, that
    `restored` does not name with a brief in the tree; and a named brief that is not in the tree."""
    at_p = {e.split("\t", 1)[0].split()[2] for e in names(repo, "ls-tree", "-r", p, "--", folder)}
    found = []
    for path in names(repo, "ls-files", "--cached", "--others", "--exclude-standard", "--", folder):
        if not (repo / path).is_file() or git(repo, "hash-object", path).stdout.strip() not in at_p:
            continue
        if path not in restored:
            found.append(f"{path} is in the tree with its content at P, and no brief restored it")
        elif not in_tree(repo, restored[path]):
            found.append(
                f"{path} is named as restored by {restored[path]}, which is not in the tree"
            )
    return found


def row_problems(
    doc: Doc, repo: Path, head: str = "HEAD", engine: str = ENGINE, restored=RESTORED
) -> list[str]:
    """What is untrue of the list's rows: a deleted group, then a kept-because-read group."""
    _, p = references(doc)
    problems: list[str] = []
    for cells in table_rows(doc.sections.get(DELETED, [])):
        group = cells[0]
        if len(cells) != 7:
            problems.append(f"{group}: {len(cells)} cells, 7 expected")
            continue
        paths, commits = ticked(cells[1]), re.findall(r"`([0-9a-f]{7,40})`", cells[4])
        if not paths:
            problems.append(f"{group}: no path listed")
            continue
        problems += [
            f"{group}: {path} is still in the working tree"
            for path in paths
            if path != engine and in_tree(repo, path)
        ]
        if engine in paths:
            problems += [f"{group}: {text}" for text in restores(repo, p, engine, restored)]
        problems += [
            f"{group}: {path} does not read at P" for path in paths if not reads_at(repo, p, path)
        ]
        if paths[0] not in cells[6]:
            problems.append(f"{group}: the read-at-P cell does not name {paths[0]}")
        if len(commits) != 1 or not has_commit(repo, commits[0]):
            problems.append(
                f"{group}: the removing commit cell must hold one commit of this repository"
            )
            continue
        commit = commits[0]
        if not is_ancestor(repo, commit, head):
            problems.append(f"{group}: {commit} is not reachable from {head}")
        elif not is_ancestor(repo, p, commit):
            problems.append(f"{group}: P is not an ancestor of {commit}")
        elif not any(under(name, paths[0]) for name in deleted_by(repo, commit)):
            problems.append(f"{group}: {commit} does not delete {paths[0]}")
    for cells in table_rows(doc.sections.get(KEPT_BECAUSE_READ, [])):
        group = cells[0]
        if len(cells) != 4:
            problems.append(f"{group}: {len(cells)} cells, 4 expected")
            continue
        paths, readers = ticked(cells[1]), ticked(cells[2])
        if not paths or not readers:
            problems.append(f"{group}: the path and its reader must both be named")
        problems += [
            f"{group}: kept path {path} is missing" for path in paths if not in_tree(repo, path)
        ]
        problems += [
            f"{group}: reader {reader} is missing"
            for reader in readers
            if not in_tree(repo, reader)
        ]
    return problems


def listed_deleted_paths(doc: Doc) -> list[str]:
    return [
        path for cells in table_rows(doc.sections.get(DELETED, [])) for path in ticked(cells[1])
    ]


def uncovered_deletions(doc: Doc, repo: Path, p: str, head: str = "HEAD") -> list[str]:
    """Files deleted between P and `head` that no row of the list names.

    Rename detection is made exhaustive (``-l0``): past git's rename limit a renamed file would come
    back as a deletion, and whether the check passes would turn on how many files the diff holds.
    """
    listed = listed_deleted_paths(doc)
    deleted = names(repo, "diff", "-l0", "--diff-filter=D", "--name-only", p, head)
    return [path for path in deleted if not covered(path, listed)]


def code_path_differences(doc: Doc, repo: Path, m5: str, p: str) -> list[str]:
    """Files of the code paths that differ between the M5 merge and P and are not listed with a reason."""
    listed = [
        path for cells in table_rows(doc.sections.get(DIFFERENCES, [])) for path in ticked(cells[0])
    ]
    changed = names(repo, "diff", "--name-only", m5, p, "--", *CODE_PATHS)
    return [path for path in changed if not covered(path, listed)]


def kept_set_missing(doc: Doc, repo: Path) -> list[str]:
    """Paths of the kept set (globs allowed) that match nothing in the working tree."""
    items = [item for line in doc.sections.get(KEPT_SET, []) for item in ticked(line)]
    return [item for item in items if not glob.glob(str(repo / item))]


# --- the real list, on this checkout ------------------------------------------------------------


def load() -> Doc:
    assert LIST.is_file(), f"the pruning list is missing: {LIST.relative_to(ROOT)}"
    return parse(LIST.read_text(encoding="utf-8"))


def references_here() -> tuple[str, str]:
    m5, p = references(load())
    assert HEX40.fullmatch(m5), f"the list must give the M5 merge ({M5}) as a full hash"
    assert HEX40.fullmatch(p), "the list must give P, the pre-pruning commit, as a full hash"
    return m5, p


def needs_history(*refs: str) -> None:
    for ref in refs:
        if not has_commit(ROOT, ref):
            pytest.skip(f"commit {ref} is not in this clone (a shallow clone)")


def test_the_list_names_the_two_reference_commits():
    m5, p = references_here()
    assert m5.startswith(M5)
    assert p != m5


def test_the_header_says_how_to_read_a_deleted_file():
    text = "\n".join(load().header)
    assert "git show" in text and "<path>" in text


def test_the_commits_exist_and_p_descends_from_the_m5_merge():
    m5, p = references_here()
    needs_history(m5, p)
    assert is_ancestor(ROOT, m5, p)


def test_p_is_an_ancestor_of_head():
    _, p = references_here()
    needs_history(p)
    assert is_ancestor(ROOT, p, "HEAD")


def test_code_paths_at_p_equal_the_m5_merge_or_each_difference_is_listed():
    m5, p = references_here()
    needs_history(m5, p)
    assert code_path_differences(load(), ROOT, m5, p) == []


def test_every_row_is_true():
    doc = load()
    _, p = references_here()
    needs_history(p)
    assert row_problems(doc, ROOT) == []


def test_every_deletion_since_p_falls_under_a_row():
    doc = load()
    if in_progress(doc):
        pytest.skip(
            f"the list is marked {MARKER}: the last unit removes the marker and starts this check"
        )
    _, p = references_here()
    needs_history(p)
    assert uncovered_deletions(doc, ROOT, p) == []


def test_the_kept_set_is_in_the_tree():
    assert kept_set_missing(load(), ROOT) == []


def test_the_sections_are_there():
    doc = load()
    for name in (REFERENCES, DIFFERENCES, DELETED, KEPT_BECAUSE_READ, KEPT_SET, "Totals"):
        assert name in doc.sections, f"missing section: {name}"


# --- the checks, run on a small repository ------------------------------------------------------


def commit(repo: Path, message: str) -> str:
    assert git(repo, "add", "-A").returncode == 0
    done = git(
        repo,
        "-c",
        "user.name=t",
        "-c",
        "user.email=t@t",
        "-c",
        "commit.gpgsign=false",
        "commit",
        "-q",
        "-m",
        message,
    )
    assert done.returncode == 0, done.stderr
    return git(repo, "rev-parse", "HEAD").stdout.strip()


def write(repo: Path, relative: str, text: str = "x\n") -> None:
    path = repo / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


@pytest.fixture
def small(tmp_path: Path) -> dict[str, str]:
    """A repository: the M5 stand-in, P with a note added, then a commit that deletes `old/`."""
    repo = tmp_path / "repo"
    repo.mkdir()
    assert git(repo, "init", "-q").returncode == 0
    write(repo, "old/a.txt")
    write(repo, "old/deep/b.txt")
    write(repo, "keep/c.txt")
    write(repo, "reader.txt")
    m5 = commit(repo, "m5")
    write(repo, "notes.md")
    p = commit(repo, "p")
    (repo / "old" / "a.txt").unlink()
    (repo / "old" / "deep" / "b.txt").unlink()
    (repo / "old" / "deep").rmdir()
    (repo / "old").rmdir()
    removing = commit(repo, "delete old")
    return {"repo": str(repo), "m5": m5, "p": p, "removing": removing}


def list_text(
    small: dict[str, str],
    *,
    paths: str = "`old/`",
    removing: str | None = None,
    read: str | None = None,
    marker: bool = False,
    kept: str = "`keep/c.txt`",
    differences: str = "",
) -> str:
    removing = removing or small["removing"]
    read = read or "`git show P:old/`"
    return f"""# Pruning list
{MARKER if marker else ""}

## {REFERENCES}

| Name | Commit | What |
|---|---|---|
| The M5 merge | `{small["m5"]}` | m5 |
| The pre-pruning commit (P) | `{small["p"]}` | p |

## {DIFFERENCES}

| Path | Reason |
|---|---|
{differences}

## {DELETED}

| Group | Paths | Files | Lines | Removing commit | Disposition | Read at P |
|---|---|---|---|---|---|---|
| Old | {paths} | 2 | 2 | `{removing}` | delete: off mission | {read} |

## {KEPT_BECAUSE_READ}

| Group | Path | Reader | Reason |
|---|---|---|---|
| Reader | `keep/c.txt` | `reader.txt` | read by it |

## {KEPT_SET}

| Group | Kept |
|---|---|
| All | {kept} |
"""


def small_problems(
    small: dict[str, str], engine: str = ENGINE, restored=None, **kwargs
) -> list[str]:
    doc = parse(list_text(small, **kwargs))
    return row_problems(doc, Path(small["repo"]), engine=engine, restored=restored or {})


def test_a_true_row_has_no_problem(small):
    assert small_problems(small) == []


def test_a_path_still_in_the_tree_is_found(small):
    write(Path(small["repo"]), "old/a.txt")
    assert any("still in the working tree" in text for text in small_problems(small))


def test_a_folder_holding_only_ignored_files_counts_as_gone(small):
    repo = Path(small["repo"])
    write(repo, ".gitignore", "__pycache__/\n")
    write(repo, "old/__pycache__/a.pyc")
    assert small_problems(small) == []


def test_a_commit_that_does_not_delete_the_path_is_found(small):
    assert any("does not delete" in text for text in small_problems(small, removing=small["p"]))


def test_a_path_moved_away_by_a_pure_rename_counts_as_deleted_by_that_commit(tmp_path):
    repo = tmp_path / "moved"
    repo.mkdir()
    assert git(repo, "init", "-q").returncode == 0
    write(repo, "notes/old.md", "".join(f"line {k} of a record\n" for k in range(10)))
    commit(repo, "before")
    assert git(repo, "mv", "notes/old.md", "notes/new.md").returncode == 0
    moving = commit(repo, "move it")
    shown = git(repo, "diff", "--name-status", f"{moving}^1", moving).stdout
    assert shown.startswith(
        "R100"
    )  # git reads it as a rename: by default the old path is not a deletion
    assert deleted_by(repo, moving) == ["notes/old.md"]


def test_a_commit_not_reachable_from_head_is_found(small):
    repo = Path(small["repo"])
    assert git(repo, "checkout", "-q", "-b", "other", small["p"]).returncode == 0
    write(repo, "side.txt")
    side = commit(repo, "side")
    assert git(repo, "checkout", "-q", "-").returncode == 0
    assert any("not reachable" in text for text in small_problems(small, removing=side))


def test_an_unknown_commit_is_found(small):
    assert any("removing commit cell" in text for text in small_problems(small, removing="1" * 40))


def test_a_path_that_does_not_read_at_p_is_found(small):
    assert any("does not read at P" in text for text in small_problems(small, paths="`never/`"))


def test_a_read_cell_that_does_not_name_the_first_path_is_found(small):
    assert any("read-at-P cell" in text for text in small_problems(small, read="`git show P:x`"))


def test_a_kept_because_read_row_needs_its_path_and_its_reader(small):
    repo = Path(small["repo"])
    (repo / "reader.txt").unlink()
    assert any("reader reader.txt is missing" in text for text in small_problems(small))


def test_a_deletion_under_no_row_is_found(small):
    doc = parse(list_text(small, paths="`old/deep/`", removing=small["removing"]))
    left = uncovered_deletions(doc, Path(small["repo"]), small["p"])
    assert left == ["old/a.txt"]


def test_a_folder_row_covers_the_files_under_it(small):
    doc = parse(list_text(small))
    assert uncovered_deletions(doc, Path(small["repo"]), small["p"]) == []


def test_a_rename_past_the_rename_limit_is_not_a_deletion(tmp_path):
    repo = tmp_path / "renamed"
    repo.mkdir()
    assert git(repo, "init", "-q").returncode == 0
    # a low limit stands in for a diff too big for git's default one
    assert git(repo, "config", "diff.renameLimit", "1").returncode == 0
    record = [f"line {k} of a record\n" for k in range(10)]
    write(repo, "notes/old.md", "".join(record))
    p = commit(repo, "p")
    (repo / "notes" / "old.md").unlink()
    write(repo, "notes/new.md", "".join(record[:-1]) + "edited\n")
    write(repo, "notes/other.md")
    write(repo, "notes/third.md")
    moving = commit(repo, "move and edit the note, add two more")
    doc = parse(list_text({"m5": p, "p": p, "removing": moving}))
    assert uncovered_deletions(doc, repo, p) == []


def test_the_marker_is_read_from_the_header_only():
    assert in_progress(parse(f"# t\n{MARKER}\n\n## S\n"))
    assert not in_progress(parse(f"# t\n\n## S\n{MARKER}\n"))
    assert not in_progress(parse("# t\n\n## S\n"))


def test_a_difference_in_a_code_path_is_found_unless_listed(small):
    repo = Path(small["repo"])
    write(repo, "src/new.py")
    changed_p = commit(repo, "code change")
    doc = parse(list_text(small))
    assert code_path_differences(doc, repo, small["m5"], changed_p) == ["src/new.py"]
    listed = parse(list_text(small, differences="| `src/new.py` | a reason |"))
    assert code_path_differences(listed, repo, small["m5"], changed_p) == []


def test_a_kept_path_that_is_missing_is_found(small):
    repo = Path(small["repo"])
    assert kept_set_missing(parse(list_text(small, kept="`keep/c.txt`; `keep/*.txt`")), repo) == []
    missing = parse(list_text(small, kept="`keep/c.txt`; `gone/`"))
    assert kept_set_missing(missing, repo) == ["gone/"]


def test_the_engines_row_allows_a_new_file_at_an_engine_path(small):
    """The engine's row reads as not restored: a file of its folder with other content is new work."""
    write(Path(small["repo"]), "old/a.txt", "new content\n")
    assert small_problems(small, engine="old/") == []
    assert any("still in the working tree" in text for text in small_problems(small))


def test_a_planted_restore_of_an_engine_file_with_its_content_at_p_is_found(small):
    write(Path(small["repo"]), "old/deep/b.txt")  # its content at P
    assert small_problems(small, engine="old/") == [
        "Old: old/deep/b.txt is in the tree with its content at P, and no brief restored it"
    ]


def test_a_restore_named_with_the_brief_that_restored_it_passes(small):
    repo = Path(small["repo"])
    write(repo, "old/deep/b.txt")
    named = {"old/deep/b.txt": "briefs/b.txt"}
    assert small_problems(small, engine="old/", restored=named) == [
        "Old: old/deep/b.txt is named as restored by briefs/b.txt, which is not in the tree"
    ]
    write(repo, "briefs/b.txt")
    assert small_problems(small, engine="old/", restored=named) == []


def test_a_restore_moved_to_another_engine_path_is_found(small):
    write(Path(small["repo"]), "old/moved.txt")  # the content of old/a.txt at P
    assert small_problems(small, engine="old/") == [
        "Old: old/moved.txt is in the tree with its content at P, and no brief restored it"
    ]

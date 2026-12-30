"""The rename record keeps the vocabulary renames: each remaining old-sense hit in an owned file is a kept row.

``work-packages/WP23-rename-list.md`` names the owned files by glob, and a row ``file|word|count|reason`` for each
whole-word hit of *deployment*, *measurement*, *fitting* and *trajectory* that stays. The checks here are functions of
text, tried on planted cases first; the real tests read this checkout. A second group compares each changed file with
the commit the renames were made from: the two texts differ only by the swaps of the rename table.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest
from rename_equivalence import reordered_problems, swap_problems

ROOT = Path(__file__).resolve().parents[2]
RECORD = ROOT / "work-packages" / "WP23-rename-list.md"
WORDS = {
    "deployment": r"deployments?",
    "measurement": r"measurements?",
    "fitting": r"fittings?",
    "trajectory": r"trajector(?:y|ies)",
}
_HIT = {
    w: re.compile(r"(?<![A-Za-z0-9_])" + p + r"(?![A-Za-z0-9_])", re.IGNORECASE)
    for w, p in WORDS.items()
}
CONTRACTS = "notes/mission-2/architecture/contracts"
REORDERED = {
    # a sorted `__all__` (ruff RUF022) moved the renamed entry to its new place
    "tests/support/listings.py",
}
ADDED = {
    # the one alias that the heading test of the functional glossary needs once the assessment is the term
    "notes/mission-2/functional/glossary.yaml": [
        "{name: 'assessment', in: 'chief engineer''s rulings'}, "
    ],
    "notes/mission-2/functional/glossary.md": ["assessment (chief engineer's rulings); "],
}
DROPPED = {
    # the synonym that the renamed term no longer needs: the row's old text ends the cell with it
    "notes/mission-2/architecture/glossary.md": ["; step map"],
}
OWN_CHECKS = {
    # extended with the section 9 terms' planted cases and pinned decisions: new tests, no rename
    "tests/scripts/test_vocabulary_identifiers.py",
}


def hits(text: str) -> dict[str, int]:
    """The lines of the text that hold each word as a whole word (a name such as ``deployment_x`` is no hit)."""
    lines = text.splitlines()
    found = {w: sum(1 for ln in lines if rx.search(ln)) for w, rx in _HIT.items()}
    return {w: n for w, n in found.items() if n}


def glob_match(path: str, globs: list[str]) -> bool:
    """A glob: ``**`` is any run of characters, ``*`` a run inside one folder."""
    for g in globs:
        rx = re.escape(g).replace(r"\*\*", "\x00").replace(r"\*", "[^/]*").replace("\x00", ".*")
        if re.fullmatch(rx, path):
            return True
    return False


def batch_problems(
    pairs: dict[str, tuple[str, str]],
    globs: list[str],
    added: dict[str, list[str]] | None = None,
    dropped: dict[str, list[str]] | None = None,
) -> list[str]:
    """The faults of a batch's changed files (path to old and new text): any change beyond the table's swaps.

    ``added`` names, for a path, the exact strings that the batch added on purpose; they are cut from the new text.
    ``dropped`` names the strings it removed on purpose; they are cut from the old text."""
    bad = []
    for path, (old, new) in pairs.items():
        for extra in (added or {}).get(path, []):
            new = new.replace(extra, "", 1)
        for gone in (dropped or {}).get(path, []):
            old = old.replace(gone, "", 1)
        if glob_match(path, globs):
            bad += [f"{path}: {p}" for p in swap_problems(old, new)]
    return bad


def parse_batches(text: str) -> list[tuple[str, str, list[str]]]:
    """The record's batch comparisons: a branch point, the commit that finished the batch's swaps, and the globs.

    A line reads ``- `base`, head `head`: `glob`, ...``; the comparison is of ``base`` with ``head``, never with
    the live tree, since a living record (or a contract a later phase edits) changes after the swaps were made."""
    section = re.split(r"^## ", text, flags=re.MULTILINE)
    body = next((x for x in section if x.startswith("Batch comparisons")), "")
    batches = []
    for ln in body.splitlines():
        found = re.findall(r"`([^`]+)`", ln) if ln.startswith("- ") else []
        if len(found) > 1 and all(re.fullmatch(r"[0-9a-f]{40}", f) for f in found[:2]):
            batches.append((found[0], found[1], found[2:]))
    return batches


def batch_pairs(base: str, head: str, globs: list[str], cwd: Path | None = None) -> dict:
    """The files of the globs that ``head`` changed from ``base``: path to old text and text at ``head``."""

    def run(*args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=cwd or ROOT, capture_output=True, text=True, check=True
        ).stdout

    names = run("diff", "--name-only", "--diff-filter=M", base, head).splitlines()
    return {
        n: (run("show", f"{base}:{n}"), run("show", f"{head}:{n}"))
        for n in names
        if glob_match(n, globs)
    }


def parse_batch_counts(
    text: str,
) -> dict[str, list[tuple[str, str, tuple[int, int], tuple[int, int]]]]:
    """The batch comparisons' sorted searches, by batch: a pattern, a path, and its lines and files at the branch point and at the head.

    A table belongs to the batch named by the line before it that starts ``Counts of`` and holds the batch's branch
    point in backticks."""
    section = re.split(r"^## ", text, flags=re.MULTILINE)
    body = next((x for x in section if x.startswith("Batch comparisons")), "")
    rows: dict[str, list] = {}
    base = None
    for ln in body.splitlines():
        title = re.match(r"Counts of .*?`([0-9a-f]{40})`", ln)
        if title:
            base = title.group(1)
            rows[base] = []
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        pair = [re.fullmatch(r"(\d+) / (\d+)", c) for c in cells[2:]]
        if base and len(cells) == 4 and all(pair):
            rows[base].append(
                (
                    cells[0].strip("`"),
                    cells[1].strip("`"),
                    *(tuple(map(int, m.groups())) for m in pair),
                )
            )
    return rows


def check_rows(
    rows: list[tuple[str, str, int, str]], texts: dict[str, str], globs: list[str]
) -> list[str]:
    """The faults of a set of kept rows against the owned files' texts (path to text)."""
    problems = []
    seen = set()
    for path, word, count, reason in rows:
        key = (path, word)
        if key in seen:
            problems.append(f"{path}: two rows for {word}")
        seen.add(key)
        if not glob_match(path, globs):
            problems.append(f"{path}: a row for {word} outside the owned files")
        if not reason.strip():
            problems.append(f"{path}: the row for {word} has no reason")
        have = hits(texts[path]).get(word, 0) if path in texts else 0
        if have < count:
            problems.append(
                f"{path}: stale row for {word}: the file has {have}, the row says {count}"
            )
        elif have > count:
            problems.append(
                f"{path}: {word} exceeds its row: the file has {have}, the row says {count}"
            )
    for path, text in texts.items():
        for word in hits(text):
            if (path, word) not in seen:
                problems.append(f"{path}: {word} has no kept row")
    return problems


def parse_record(text: str) -> dict:
    """The record's owned globs, kept rows and commits."""
    sections = re.split(r"^## ", text, flags=re.MULTILINE)
    by = {s.split("\n", 1)[0].strip(): s for s in sections[1:]}
    globs = re.findall(r"^- `([^`]+)`", by.get("Owned files", ""), flags=re.MULTILINE)
    rows = []
    for ln in by.get("Kept rows", "").splitlines():
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cells) == 4 and cells[1] in WORDS and cells[2].isdigit():
            rows.append((cells[0].strip("`"), cells[1], int(cells[2]), cells[3]))
    ref = re.search(r"^Reference commit: `([0-9a-f]{40})`", text, flags=re.MULTILINE)
    head = re.search(r"^Head commit: `([0-9a-f]{40})`", text, flags=re.MULTILINE)
    search = []
    for ln in by.get("The sorted search", "").splitlines():
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        pair = [re.fullmatch(r"(\d+) / (\d+)", c) for c in cells[2:]]
        if len(cells) == 4 and all(pair):
            search.append(
                (
                    cells[0].strip("`"),
                    cells[1].strip("`"),
                    *(tuple(map(int, m.groups())) for m in pair),
                )
            )
    return {
        "globs": globs,
        "rows": rows,
        "search": search,
        "ref": ref and ref.group(1),
        "head": head and head.group(1),
    }


def git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout


def search_count(pattern: str, path: str, commit: str | None) -> tuple[int, int]:
    """The lines and files of ``git grep -ciEw`` for a pattern under a path, at a commit or in the working tree."""
    where = [commit] if commit else []
    out = subprocess.run(
        ["git", "grep", *([] if commit else ["--untracked"]), "-ciEw", pattern, *where, "--", path],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    ).stdout.splitlines()
    counts = [int(ln.rsplit(":", 1)[1]) for ln in out]
    return sum(counts), sum(1 for c in counts if c)


# ---- planted cases: each fault fails, and the clean record passes ----

TEXTS = {
    "spec/a.py": "x = 1  # a deployment\nthe Measurements, and deployment_x\n",
    "tests/b.py": "ok\n",
}
GLOBS = ["spec/**", "tests/**"]
CLEAN = [
    ("spec/a.py", "deployment", 1, "a rig that runs on the facilities"),
    ("spec/a.py", "measurement", 1, "a sensor"),
]


def test_a_record_that_keeps_every_hit_with_its_count_and_reason_passes():
    assert check_rows(CLEAN, TEXTS, GLOBS) == []


def test_a_name_with_the_word_inside_it_is_no_hit():
    assert hits("deployment_x = 1\nthe_deployment = 2\nx.deployment_y\n") == {}
    assert hits("DEPLOYMENTS = {}\nd.deployment()\n") == {"deployment": 2}
    assert hits("a Deployment, deployments; trajectories") == {"deployment": 1, "trajectory": 1}


def test_a_hit_with_no_kept_row_fails():
    problems = check_rows(CLEAN[:1], TEXTS, GLOBS)
    assert problems == ["spec/a.py: measurement has no kept row"]


def test_a_row_for_a_file_with_fewer_hits_than_its_count_is_stale():
    rows = [CLEAN[0], (CLEAN[1][0], "measurement", 2, "a sensor")]
    assert check_rows(rows, TEXTS, GLOBS) == [
        "spec/a.py: stale row for measurement: the file has 1, the row says 2"
    ]


def test_a_row_for_a_file_with_no_hit_is_stale():
    rows = [*CLEAN, ("tests/b.py", "fitting", 1, "a thing")]
    assert check_rows(rows, TEXTS, GLOBS) == [
        "tests/b.py: stale row for fitting: the file has 0, the row says 1"
    ]


def test_a_row_for_a_file_that_is_gone_is_stale():
    rows = [*CLEAN, ("spec/gone.py", "fitting", 1, "a thing")]
    assert check_rows(rows, TEXTS, GLOBS) == [
        "spec/gone.py: stale row for fitting: the file has 0, the row says 1"
    ]


def test_more_hits_than_the_row_counts_fails():
    texts = {"spec/a.py": TEXTS["spec/a.py"] + "another deployment\n"}
    assert check_rows(CLEAN, texts, GLOBS) == [
        "spec/a.py: deployment exceeds its row: the file has 2, the row says 1"
    ]


def test_a_row_without_a_reason_fails():
    rows = [CLEAN[0], (CLEAN[1][0], "measurement", 1, "  ")]
    assert check_rows(rows, TEXTS, GLOBS) == ["spec/a.py: the row for measurement has no reason"]


def test_a_row_for_a_file_outside_the_owned_files_fails():
    rows = [*CLEAN, ("docs/c.md", "fitting", 1, "a thing")]
    problems = check_rows(rows, TEXTS, GLOBS)
    assert "docs/c.md: a row for fitting outside the owned files" in problems


def test_two_rows_for_one_file_and_word_fail():
    assert check_rows([*CLEAN, CLEAN[0]], TEXTS, GLOBS) == ["spec/a.py: two rows for deployment"]


def test_the_globs_read_star_as_one_folder_and_double_star_as_any_run():
    assert glob_match("spec/a/b.py", ["spec/**"])
    assert glob_match("spec/a.py", ["spec/*.py"])
    assert not glob_match("spec/a/b.py", ["spec/*.py"])
    assert not glob_match("docs/a.py", ["spec/**", "tests/**"])


def test_the_record_parses_into_globs_rows_and_commits():
    text = (
        "Reference commit: `" + "a" * 40 + "`\nHead commit: `" + "b" * 40 + "`\n\n"
        "## Owned files\n\n- `spec/**`\n- `tests/**`\n\n"
        "## Kept rows\n\n| File | Word | Count | Reason |\n|---|---|---|---|\n"
        "| `spec/a.py` | deployment | 2 | a name |\n\n"
        "## The sorted search\n\n| Pattern | Path | Reference | Head |\n|---|---|---|---|\n"
        "| `steps?` | `spec/` | 34 / 16 | 30 / 12 |\n"
    )
    rec = parse_record(text)
    assert rec["globs"] == ["spec/**", "tests/**"]
    assert rec["rows"] == [("spec/a.py", "deployment", 2, "a name")]
    assert rec["search"] == [("steps?", "spec/", (34, 16), (30, 12))]
    assert (rec["ref"], rec["head"]) == ("a" * 40, "b" * 40)


# ---- the comparison of a diff: planted ----


def test_a_diff_of_only_the_tables_swaps_is_equal():
    old = (
        "A deployment's measures, a fitting of the clock,\nand the measurements of a trajectory.\n"
    )
    new = "A rig's measures, an adapter of the clock,\nand the assessments of a realisation.\n"
    assert swap_problems(old, new) == []


def test_a_diff_that_only_joins_or_splits_a_line_is_equal():
    assert swap_problems("f(\n    a deployment, 1\n)\n", "f(an rig, 1)\n") == []


def test_a_diff_that_changes_another_word_fails():
    problems = swap_problems("the deployment binds it\n", "the rig bound it\n")
    assert len(problems) == 1 and problems[0].startswith("line 1:")


def test_a_reordered_diff_is_equal_only_when_the_same_lines_remain():
    old = '__all__ = [\n    "Listings",\n    "Measurement",\n]\n'
    assert reordered_problems(old, '__all__ = [\n    "Assessment",\n    "Listings",\n]\n') == []
    assert reordered_problems(old, '__all__ = [\n    "Assessment",\n    "Listing",\n]\n')
    assert reordered_problems(old, '__all__ = [\n    "Assessment",\n]\n')


def test_a_diff_that_changes_a_word_into_a_plural_or_a_name_fails():
    assert swap_problems("the deployment\n", "the rigs\n")
    assert swap_problems("the deployment\n", "the rig_x\n")
    assert swap_problems("x = 1\n", "x = 1\ny = 2\n")


def test_a_section_9_name_inside_an_identifier_is_one_swap_by_the_check_s_word_splitting():
    old = (
        "class Measurement:\n    pass\nFITTINGS = {1}\n"
        "def test_a_measurement_s_reads(fitting_row, measurement_case): ...\n"
        "x = ex.measurementTable(MeasurementCase)\n"
    )
    new = (
        "class Assessment:\n    pass\nADAPTERS = {1}\n"
        "def test_an_assessment_s_reads(adapter_row, assessment_case): ...\n"
        "x = ex.assessmentTable(AssessmentCase)\n"
    )
    assert swap_problems(old, new) == []
    assert swap_problems(old, new.replace("FITTINGS", "PLUGINS")) == []


def test_an_identifier_diff_that_changes_more_than_the_section_9_word_fails():
    assert swap_problems("measurement_case = 1\n", "assessment_kase = 1\n")
    assert swap_problems("measurement_case = 1\n", "assessment_cases = 1\n")
    assert swap_problems("def f(fitting): ...\n", "def f(plug): ...\n")


def test_an_identifier_with_a_word_of_another_row_is_no_swap_for_that_row():
    assert swap_problems("deployment_x = 1\n", "rig_x = 1\n")
    assert swap_problems("trajectory_x = 1\n", "realisation_x = 1\n")
    assert swap_problems("land_step = 1\n", "land_resolution = 1\n")


def test_a_batch_diff_of_only_swaps_in_its_globs_is_clean_and_another_change_fails():
    globs = ["notes/a/**"]
    swapped = {"notes/a/x.md": ("the step, a step of it\n", "the resolution, a resolution of it\n")}
    assert batch_problems(swapped, globs) == []
    changed = {"notes/a/x.md": ("the step binds\n", "the resolution bound\n")}
    assert len(batch_problems(changed, globs)) == 1
    extra = {"notes/a/x.md": ("the step\n", "the resolution, an added alias\n")}
    assert len(batch_problems(extra, globs)) == 1
    assert batch_problems(extra, globs, {"notes/a/x.md": [", an added alias"]}) == []
    dropped = {"notes/a/x.md": ("the step; old name\n", "the resolution\n")}
    assert len(batch_problems(dropped, globs)) == 1
    assert batch_problems(dropped, globs, None, {"notes/a/x.md": ["; old name"]}) == []
    outside = {"notes/b/y.md": ("the step binds\n", "the resolution bound\n")}
    assert batch_problems(outside, globs) == []


def test_an_added_or_a_dropped_string_is_cut_once_so_a_doubled_one_fails():
    globs = ["notes/a/**"]
    doubled_add = {"notes/a/x.md": ("the step\n", "the resolution, an alias, an alias\n")}
    assert len(batch_problems(doubled_add, globs, {"notes/a/x.md": [", an alias"]})) == 1
    doubled_drop = {"notes/a/x.md": ("the step; old; old\n", "the resolution\n")}
    assert len(batch_problems(doubled_drop, globs, None, {"notes/a/x.md": ["; old"]})) == 1
    elsewhere = {"notes/a/y.md": ("the step\n", "the resolution, an alias\n")}
    assert len(batch_problems(elsewhere, globs, {"notes/a/x.md": [", an alias"]})) == 1


def test_the_batch_counts_parse_from_their_tables_one_for_each_batch():
    one, two = "1" * 40, "2" * 40
    text = (
        f"## Batch comparisons\n\nCounts of batch 3 (git grep) at `{one}` and the head:\n\n"
        "| P | Path | Base | Head |\n|---|---|---|---|\n| `steps?` | `n/` | 9 / 3 | 7 / 2 |\n\n"
        f"Counts of the batch at `{two}`:\n\n"
        "| P | Path | Base | Head |\n|---|---|---|---|\n| `steps?` | `m/` | 5 / 1 | 4 / 1 |\n"
        "| `realis?z?ations?` | `m/` | 2 / 1 | 0 / 0 |\n"
    )
    assert parse_batch_counts(text) == {
        one: [("steps?", "n/", (9, 3), (7, 2))],
        two: [("steps?", "m/", (5, 1), (4, 1)), ("realis?z?ations?", "m/", (2, 1), (0, 0))],
    }


def test_a_batch_line_of_the_record_parses_into_its_branch_point_and_globs():
    text = (
        "## Batch comparisons\n\n- `"
        + "c" * 40
        + "`, head `"
        + "d" * 40
        + "`: `notes/a/**`, `notes/b/*`\n"
    )
    assert parse_batches(text) == [("c" * 40, "d" * 40, ["notes/a/**", "notes/b/*"])]
    assert parse_batches("## Batch comparisons\n\n- `" + "c" * 40 + "`: `notes/a/**`\n") == []


def _repo(tmp_path: Path) -> tuple[Path, list[str]]:
    """A small repository: a base, a head that only swaps, and a later commit that edits beyond the swaps."""

    def run(*args: str) -> str:
        return subprocess.run(
            ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
            cwd=tmp_path,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()

    run("init", "-q")
    (tmp_path / "n").mkdir()
    commits = []
    for text in ("the step binds\n", "the resolution binds\n", "the resolution binds, and more\n"):
        (tmp_path / "n" / "x.md").write_text(text)
        run("add", ".")
        run("commit", "-q", "-m", "c")
        commits.append(run("rev-parse", "HEAD"))
    return tmp_path, commits


def test_a_non_swap_edit_made_after_a_batch_s_head_is_not_seen(tmp_path):
    root, (base, head, _later) = _repo(tmp_path)
    pairs = batch_pairs(base, head, ["n/**"], root)
    assert list(pairs) == ["n/x.md"] and batch_problems(pairs, ["n/**"]) == []


def test_a_non_swap_edit_made_before_the_head_is_caught_at_the_head(tmp_path):
    root, (base, _head, later) = _repo(tmp_path)
    pairs = batch_pairs(base, later, ["n/**"], root)
    assert len(batch_problems(pairs, ["n/**"])) == 1


# ---- the real tests ----


def _record() -> dict:
    return parse_record(RECORD.read_text(encoding="utf-8"))


def _owned_texts(globs: list[str]) -> dict[str, str]:
    listed = git("ls-files", "--cached", "--others", "--exclude-standard").splitlines()
    return {
        p: (ROOT / p).read_text(encoding="utf-8")
        for p in listed
        if glob_match(p, globs) and (ROOT / p).is_file() and not p.endswith((".png", ".svg"))
    }


def test_the_record_names_its_reference_commit_and_the_owned_files():
    rec = _record()
    assert rec["ref"] and rec["globs"] and rec["rows"]
    assert {"spec/**", "tests/**"} <= set(rec["globs"])


def test_every_whole_word_hit_in_an_owned_file_is_a_kept_row():
    rec = _record()
    assert check_rows(rec["rows"], _owned_texts(rec["globs"]), rec["globs"]) == []


def test_the_sorted_search_is_what_git_grep_counts_at_the_reference_and_the_head():
    rec = _record()
    ref, head = rec["ref"], rec["head"]
    assert rec["search"]
    for pattern, path, at_ref, at_head in rec["search"]:
        assert search_count(pattern, path, ref) == at_ref, (pattern, path, "reference")
        assert search_count(pattern, path, head) == at_head, (pattern, path, "head")


def test_the_changed_files_differ_from_the_reference_commit_only_by_the_swaps():
    rec = _record()
    ref, head = rec["ref"], rec["head"] or "HEAD"
    try:
        git("cat-file", "-e", f"{ref}^{{commit}}")
        git("cat-file", "-e", f"{head}^{{commit}}")
    except subprocess.CalledProcessError:
        pytest.skip("the commits of the record are not in this clone")
    changed = git("diff", "--name-status", ref, head, "--", "spec", "tests", CONTRACTS).splitlines()
    bad = []
    for line in changed:
        status, path = line.split("\t", 1)
        if status != "M" or path in OWN_CHECKS:
            continue
        old, new = git("show", f"{ref}:{path}"), git("show", f"{head}:{path}")
        found = reordered_problems(old, new) if path in REORDERED else swap_problems(old, new)
        bad += [f"{path}: {p}" for p in found]
    assert bad == []


def test_each_batch_of_the_design_set_differs_from_its_branch_point_only_by_the_swaps():
    batches = parse_batches(RECORD.read_text(encoding="utf-8"))
    assert batches
    for base, head, globs in batches:
        try:
            git("cat-file", "-e", f"{base}^{{commit}}")
            git("cat-file", "-e", f"{head}^{{commit}}")
        except subprocess.CalledProcessError:
            pytest.skip("a commit of a batch is not in this clone")
        pairs = batch_pairs(base, head, globs)
        assert pairs, f"no changed file of the batch at {base}"
        assert batch_problems(pairs, globs, ADDED, DROPPED) == []


def test_the_batch_counts_are_what_git_grep_counts_at_each_branch_point_and_the_head():
    text = RECORD.read_text(encoding="utf-8")
    batches = parse_batches(text)
    counts = parse_batch_counts(text)
    assert [b for b, _, _ in batches] == list(counts)
    for base, head, _ in batches:
        rows = counts[base]
        assert rows, f"no counts for the batch at {base}"
        for pattern, path, at_base, at_head in rows:
            assert search_count(pattern, path, base) == at_base, (pattern, path, "branch point")
            assert search_count(pattern, path, head) == at_head, (pattern, path, "head")


def test_each_added_and_dropped_string_is_one_exact_string_that_the_batch_has_once():
    base, head, globs = parse_batches(RECORD.read_text(encoding="utf-8"))[0]
    for path, strings in ADDED.items():
        assert glob_match(path, globs) and len(strings) == 1, path
        assert git("show", f"{head}:{path}").count(strings[0]) == 1, (path, strings)
    for path, strings in DROPPED.items():
        assert glob_match(path, globs) and len(strings) == 1, path
        assert git("show", f"{base}:{path}").count(strings[0]) == 1, (path, strings)

"""The one child starter (`child.py`): each outcome of `run_child`, and each of its keywords, on a child that shows it.

A child is judged by the JSON of its last line (`ok`), by its exit status or its plain output (`no JSON line`, `exit
<n>`), by the time limit (`timed out`) or by the watcher (`over the ceiling`). The time limit is a base in seconds,
asked for through the budgets module; the ceiling starts the one watcher, `WATCHER` at `CHILD_CEILING`. The
environment is passed as given, never merged with this process's own; the working directory and the stdin text are
the child's own when given.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from child import STOPPED, WATCHER, ChildResult, run_child, uses_the_watcher
from support import budgets

HERE = Path(__file__).resolve().parent
MB = 1 << 20


def test_a_json_last_line_is_the_data_of_an_ok_child():
    got = run_child('print("a first line")\nimport json\nprint(json.dumps({"a": [1, "b"]}))')
    assert isinstance(got, ChildResult)
    assert (got.outcome, got.data, got.returncode) == ("ok", {"a": [1, "b"]}, 0)
    assert got.stdout.splitlines()[0] == "a first line"


def test_a_child_with_no_json_line_is_judged_by_its_exit_status_and_its_plain_output():
    got = run_child("print('int int 1 2')")
    assert (got.outcome, got.data, got.returncode) == ("no JSON line", None, 0)
    assert got.stdout.split() == ["int", "int", "1", "2"]
    silent = run_child("pass")
    assert (silent.outcome, silent.data, silent.returncode) == ("no JSON line", None, 0)
    assert silent.stdout == ""


def test_a_failed_child_gives_its_exit_status_and_keeps_the_tail_of_its_stderr():
    got = run_child("import sys\nsys.stderr.write('x' * 5000 + 'the end')\nsys.exit(4)")
    assert (got.outcome, got.data, got.returncode) == ("exit 4", None, 4)
    assert got.stderr[-7:] == "the end" and len(got.stderr) == 5007


def test_a_raised_error_is_an_exit_with_its_traceback_on_stderr():
    got = run_child("raise ValueError('named')")
    assert got.outcome == "exit 1" and got.returncode == 1
    assert got.stderr.rstrip().endswith("ValueError: named")


def test_a_hung_child_is_killed_on_the_time_limit():
    got = run_child("import time\nprint('started', flush=True)\ntime.sleep(60)", timeout=1)
    assert (got.outcome, got.data, got.returncode) == ("timed out", None, None)
    assert got.stdout == "started\n"


def test_the_time_limit_is_a_base_scaled_by_the_budgets_factor(monkeypatch):
    monkeypatch.setenv(budgets.FACTOR_AT_LEAST, "3")
    got = run_child("import time, json\ntime.sleep(1.5)\nprint(json.dumps('done'))", timeout=1)
    assert (got.outcome, got.data) == ("ok", "done")


def test_a_kill_at_twice_the_base_of_the_bound_lets_the_bound_judge_at_a_raised_factor(monkeypatch):
    """The idiom of a test that kills a child and judges a time it reports: the kill is given as a base, twice the
    base of the bound, so that both scale by the factor and the kill sits above the bound whatever the factor; a kill
    at the bound's own base would fire first, as the child's start and setup add to the time it reports."""
    monkeypatch.setenv(budgets.FACTOR_AT_LEAST, "3")
    bound = 0.5
    took = "import json, time\ntime.sleep(0.3)\nt = time.monotonic()\ntime.sleep(1.35)\n"
    got = run_child(took + "print(json.dumps(time.monotonic() - t))", timeout=2 * bound)
    assert got.outcome == "ok", got.outcome
    assert got.data < budgets.seconds(bound), got.data


def test_a_child_past_its_ceiling_is_stopped_by_the_watcher():
    ceiling = budgets.held_under(64 * MB)
    got = run_child(
        f"import time\nheld = b'\\x01' * (2 * {ceiling})\ntime.sleep(60)",
        ceiling=ceiling,
        timeout=30,
    )
    assert (got.outcome, got.returncode) == ("over the ceiling", STOPPED)


def test_without_a_ceiling_the_watchers_status_is_an_ordinary_exit():
    got = run_child(f"import os\nos._exit({STOPPED})")
    assert (got.outcome, got.returncode) == (f"exit {STOPPED}", STOPPED)


def test_a_child_under_its_ceiling_runs_with_the_watcher_beside_it():
    got = run_child(
        "import json, threading\nprint(json.dumps([t.daemon for t in threading.enumerate()]))",
        ceiling=budgets.CHILD_CEILING,
    )
    assert (got.outcome, got.data) == ("ok", [False, True])


def test_the_watcher_text_starts_a_watcher_at_the_one_ceiling():
    assert f"> {budgets.CHILD_CEILING}" in WATCHER and "own_peak_bytes" in WATCHER
    got = run_child(WATCHER + "import json, threading\nprint(json.dumps(threading.active_count()))")
    assert (got.outcome, got.data) == ("ok", 2)


def test_the_args_are_the_childs_argv():
    got = run_child("import json, sys\nprint(json.dumps(sys.argv[1:]))", args=["a b", "{}"])
    assert (got.outcome, got.data) == ("ok", ["a b", "{}"])


def test_the_paths_come_first_on_the_childs_path_in_order(tmp_path):
    (tmp_path / "planted_for_the_child.py").write_text("VALUE = 7\n")
    got = run_child(
        "import json, sys\nimport planted_for_the_child as p\nprint(json.dumps([p.VALUE, sys.path[:2]]))",
        paths=[tmp_path, HERE],
    )
    assert (got.outcome, got.data) == ("ok", [7, [str(tmp_path), str(HERE)]])


def test_the_environment_is_passed_as_given_and_not_merged(monkeypatch):
    monkeypatch.setenv("BYOO_CHILD_ONLY_HERE", "parent")
    code = "import json, os\nprint(json.dumps([os.environ.get(k) for k in ('BYOO_CHILD_ONLY_HERE', 'GIVEN')]))"
    stripped = run_child(code, env={"PATH": os.environ.get("PATH", ""), "GIVEN": "yes"})
    assert (stripped.outcome, stripped.data) == ("ok", [None, "yes"])
    inherited = run_child(code)
    assert (inherited.outcome, inherited.data) == ("ok", ["parent", None])


def test_the_child_runs_in_the_working_directory_given(tmp_path):
    folder = tmp_path / "the child's own folder"
    folder.mkdir()
    code = "import json, os\nprint(json.dumps(os.getcwd()))"
    got = run_child(code, cwd=folder)
    assert (got.outcome, got.data) == ("ok", os.path.realpath(folder))
    inherited = run_child(code)
    assert (inherited.outcome, inherited.data) == ("ok", os.getcwd())


def test_the_input_text_is_the_childs_stdin():
    given = 'line one\n{"two": "\u202e"}\n'
    code = "import json, sys\nprint(json.dumps(sys.stdin.read()))"
    got = run_child(code, input=given, timeout=10)
    assert (got.outcome, got.data) == ("ok", given)


@pytest.mark.parametrize(
    ("text", "watched"),
    [
        ("from child import run_child\nrun_child(code, ceiling=CHILD_CEILING)\n", True),
        ("from child import run_child as start\nstart(code, ceiling=LIMIT)\n", True),
        ("from child import WATCHER\nscript = WATCHER + body\n", True),
        ("from child import run_child\nrun_child(code, timeout=10)\n", False),
        ("def run_child(code, ceiling=None): ...\nrun_child(code, ceiling=1)\n", False),
        ("# from child import run_child, ceiling=\n", False),
    ],
    ids=["with a ceiling", "renamed", "WATCHER", "no ceiling", "its own", "a comment"],
)
def test_a_file_uses_the_watcher_only_when_it_imports_it_and_asks_for_a_ceiling(text, watched):
    assert uses_the_watcher(text) is watched

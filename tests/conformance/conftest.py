"""The conformance suite: every contract clause's status, and its summary (WP41, D-5; R-11).

The suite's command, which runs every passing entry's tests, the placeholders and the frame, is::

    uv run --frozen pytest -q -rxs -m conformance tests

``tests/conftest.py`` gives the ``conformance`` mark to each test ``registry.yaml`` names and to each test here, and
runs a failing entry's written tests strict-xfail. Here ``test_clause`` is made for each clause that has no test yet,
and the run ends with the count of clauses by status, by closing package (or phase) and by subject.
"""

from collections import Counter
from pathlib import Path

import pytest
import yaml

REGISTRY = Path(__file__).with_name("registry.yaml")


def entries() -> list[dict]:
    return yaml.safe_load(REGISTRY.read_text(encoding="utf-8"))["clauses"]


def pytest_generate_tests(metafunc):
    if metafunc.function.__name__ != "test_clause":
        return
    params = []
    for e in entries():
        if e["status"] == "failing" and not e.get("tests"):
            why = f"{e['id']} fails against {e['subject']}; {e['closes']} closes it"
            mark = pytest.mark.xfail(strict=True, raises=AssertionError, reason=why)
        elif e["status"] == "not runnable":
            mark = pytest.mark.skip(
                reason=f"{e['id']} is not runnable here: {e['phase']}; {e['reason']}"
            )
        else:
            continue
        params.append(pytest.param(e["id"], id=e["id"], marks=mark))
    metafunc.parametrize("clause", params)


def summary() -> list[str]:
    rows = entries()
    by = {
        "status": Counter(e["status"] for e in rows),
        "closing package or phase": Counter(
            e.get("closes") or e.get("phase") for e in rows if e["status"] != "passing"
        ),
        "subject": Counter(e["subject"] for e in rows),
    }
    inputs = yaml.safe_load(REGISTRY.with_name("inputs.yaml").read_text(encoding="utf-8"))["inputs"]
    open_inputs = [
        r["package"] for r in inputs if r["state"] == "open" and r["package"][:2] == "WP"
    ]
    by["package, of the inputs open in phase 4 (R-10)"] = Counter(open_inputs)
    lines = [f"{len(rows)} clauses"]
    return lines + [
        f"by {k}: " + ", ".join(f"{n} {c}" for n, c in sorted(v.items())) for k, v in by.items()
    ]


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    if "conformance" in (config.getoption("markexpr") or "") or any(
        "conformance" in a for a in config.args
    ):
        terminalreporter.write_sep("=", "conformance")
        for line in summary():
            terminalreporter.write_line(line)

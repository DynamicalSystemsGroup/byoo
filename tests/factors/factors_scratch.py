"""A scratch copy of the base, and the cross reads planted in it (WP5c R-28, R-29).

An independence check that has never failed proves nothing. These helpers copy `src/byoo` into a directory
the test owns (`tmp_path`), edit the copy, and run the probe on it, so each check is shown to catch a
violation that was put there on purpose. The real base is never opened for writing.

Each planted edit is (file under the copy, exact text to replace, new text). An edit whose text is not found
exactly once raises, so a drift in the base can never turn a planted violation into a silent no-op.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REAL_SRC = ROOT / "src"
PROBE = HERE / "factors_probe.py"


def copy_base(dest: Path) -> Path:
    """Copy the base into `dest/src/byoo` and return `dest/src` (the root to hand to the probe)."""
    root = dest / "src"
    shutil.copytree(REAL_SRC / "byoo", root / "byoo", ignore=shutil.ignore_patterns("__pycache__"))
    return root


def plant(root: Path, edits: list[tuple[str, str, str]]) -> None:
    for rel, old, new in edits:
        path = root / rel
        text = path.read_text(encoding="utf-8")
        if text.count(old) != 1:
            raise AssertionError(
                f"planted edit to {rel}: expected one match, found {text.count(old)}"
            )
        path.write_text(text.replace(old, new), encoding="utf-8")


def _text(*lines: str) -> str:
    return "\n".join(lines) + "\n"


def domain_reads_a_status(top: str) -> list[tuple[str, str, str]]:
    """A domain rule that reads a status: the value-in-set checker drops its finding on a record whose status
    is `top`. The status is reached through the process port the base last built (a module global)."""
    ind = " " * 24
    yield_line = ind + 'yield r.id, f"`{v}` is not in the value set of `{f}`", f\n'
    return [
        (
            "byoo/process/port.py",
            "from typing import Protocol, runtime_checkable\n",
            "from typing import Protocol, runtime_checkable\n\nLAST = None  # planted\n",
        ),
        (
            "byoo/process/port.py",
            _text("    def read_stage(self) -> str:", "        return self.stage"),
            _text(
                "    def __post_init__(self):",
                "        global LAST",
                "        LAST = self  # planted",
                "",
                "    def read_stage(self) -> str:",
                "        return self.stage",
            ),
        ),
        (
            "byoo/domain/registry.py",
            yield_line,
            _text(
                ind
                + "from byoo.process import port as _p  # planted: a domain rule reads a status",
                ind + "_port = _p.LAST",
                ind + "_st = _port.records[r.id][1] if _port and r.id in _port.records else None",
                ind + f"if _st == {top!r}:",
                ind + "    continue",
            )
            + yield_line,
        ),
    ]


def process_reads_a_record() -> list[tuple[str, str, str]]:
    """A process check that reads a record: admissibility refuses every action while the records the domain
    last ran on hold a blank value. The records are reached through a module global of the domain."""
    return [
        (
            "byoo/domain/registry.py",
            "    checks = checks or {}\n",
            _text(
                "    global LAST_RECORDS",
                "    LAST_RECORDS = records  # planted",
                "    checks = checks or {}",
            ),
        ),
        (
            "byoo/process/admissibility.py",
            "        onto = self._onto\n",
            _text(
                "        onto = self._onto",
                "        from byoo.domain import registry as _d  # planted: a process check reads a record",
                "",
                "        _seen = getattr(_d, 'LAST_RECORDS', None) or ()",
                "        if any(_d._blank(v) for rec in _seen for v in rec.values.values()):",
                "            return Refusal(RefusalKind.NOT_ADMISSIBLE, 'planted', 'planted', 'planted', 'p')",
            ),
        ),
    ]


def run_probe(root: Path, pair: str) -> dict:
    """Run the independence probe on the base under `root` in a fresh interpreter and return its report."""
    done = subprocess.run(
        [sys.executable, str(PROBE), str(root), pair], capture_output=True, text=True, check=False
    )
    if done.returncode != 0:
        raise AssertionError(f"the probe failed to run on {root}:\n{done.stderr}")
    return json.loads(done.stdout)

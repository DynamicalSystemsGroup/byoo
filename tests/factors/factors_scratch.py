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


def unplant(root: Path, edits: list[tuple[str, str, str]]) -> None:
    """Take a planted cross read out again: each file the edits touched is put back as the real base has it."""
    for rel in {rel for rel, _, _ in edits}:
        shutil.copyfile(REAL_SRC / rel, root / rel)


def _text(*lines: str) -> str:
    return "\n".join(lines) + "\n"


def _port_is_reachable() -> list[tuple[str, str, str]]:
    """The way a domain-side plant reaches a status: the process port the base last built (a module global)."""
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
    ]


def _records_are_reachable() -> list[tuple[str, str, str]]:
    """The way a process-side plant reaches a record: the records the domain runner last ran on."""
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
    ]


def _blank_record_seen(ind: str) -> list[str]:
    """Lines, indented by `ind`, that set `_blank_seen` when any record the domain last ran on has a blank value."""
    return [
        ind + "from byoo.domain import registry as _d  # planted: a process check reads a record",
        ind + "_seen = getattr(_d, 'LAST_RECORDS', None) or ()",
        ind + "_blank_seen = any(_d._blank(v) for rec in _seen for v in rec.values.values())",
    ]


def domain_reads_a_status(top: str) -> list[tuple[str, str, str]]:
    """A domain rule that reads a status: the value-in-set checker drops its finding on a record whose status
    is `top`. The status is reached through the process port the base last built (a module global)."""
    ind = " " * 24
    yield_line = (
        ind
        + "yield (\n"
        + ind
        + "    r.id,\n"
        + ind
        + '    f"`{shown_name(v)}` is not in the value set of `{shown_name(f)}`",\n'
    )
    return [
        *_port_is_reachable(),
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


def completeness_reads_a_status(top: str) -> list[tuple[str, str, str]]:
    """A completeness rule that reads a status: `check_coverage` skips a record whose status is `top`."""
    ind = " " * 8
    old = "        if s.type != subject:\n            continue\n"
    return [
        *_port_is_reachable(),
        (
            "byoo/domain/completeness.py",
            old,
            old
            + _text(
                ind
                + "from byoo.process import port as _p  # planted: a completeness rule reads a status",
                ind + "_port = _p.LAST",
                ind + "_row = _port.records.get(s.id) if _port else None",
                ind + f"if _row is not None and _row[1] == {top!r}:",
                ind + "    continue",
            ),
        ),
    ]


def conform_reads_a_status(top: str) -> list[tuple[str, str, str]]:
    """The domain side's `conform` running against a status read: it drops a finding on a record whose status
    is `top`. A record is a node whose name ends in `#id`."""
    ind = " " * 8
    old = "        found.append(Finding(rule, tier, _sense(registry, rule, tier), record, message, place))\n"
    return [
        *_port_is_reachable(),
        (
            "byoo/domain/conform.py",
            old,
            _text(
                ind + "from byoo.process import port as _p  # planted: conform reads a status",
                ind + "_port = _p.LAST",
                ind + "_rows = _port.records.items() if _port else ()",
                ind + f"if any(record.endswith('#' + k) and v[1] == {top!r} for k, v in _rows):",
                ind + "    continue",
            )
            + old,
        ),
    ]


def status_gate_guard_reads_a_record() -> list[tuple[str, str, str]]:
    """The process side's `StatusGate.guard` reading a record: it refuses while a record holds a blank value."""
    ind = " " * 8
    old = "        c = self.change(current, to)\n        if c is None or c.guard is None:\n"
    return [
        *_records_are_reachable(),
        (
            "byoo/process/status.py",
            old,
            _text(
                *_blank_record_seen(ind),
                ind + "if _blank_seen:",
                ind
                + "    return Refusal(RefusalKind.GUARD_FAILED, 'planted', 'planted', 'planted')",
            )
            + old,
        ),
    ]


def guard_registry_reads_a_record() -> list[tuple[str, str, str]]:
    """`GuardRegistry.run` reading a record: every guard fails while a record holds a blank value."""
    ind = " " * 8
    old = "        return self.guards[name](subject)\n"
    return [
        *_records_are_reachable(),
        (
            "byoo/process/guard.py",
            old,
            _text(
                *_blank_record_seen(ind),
                ind + "if _blank_seen:",
                ind + "    return GuardVerdict(False, 'planted', 'planted')",
            )
            + old,
        ),
    ]


def detect_registry_reads_a_record() -> list[tuple[str, str, str]]:
    """`DetectRegistry.evaluate` reading a record: every reader answers no while a record holds a blank value."""
    ind = " " * 8
    old = "        holds, detail = self.readers[name](subject)\n"
    return [
        *_records_are_reachable(),
        (
            "byoo/process/detect.py",
            old,
            _text(
                *_blank_record_seen(ind),
                ind + "if _blank_seen:",
                ind + "    return Advice(False, 'planted')",
            )
            + old,
        ),
    ]


def check_process_reads_a_record() -> list[tuple[str, str, str]]:
    """`check_process` reading a record: it adds a rejection while a record holds a blank value."""
    ind = " " * 4
    old = "    return tuple(out)\n\n\ndef assemble("
    return [
        *_records_are_reachable(),
        (
            "byoo/process/assembly.py",
            old,
            _text(
                *_blank_record_seen(ind),
                ind + "if _blank_seen:",
                ind + "    out.append(Rejection('planted', 'planted', 'planted', 'planted'))",
            )
            + old,
        ),
    ]


def process_reads_a_record() -> list[tuple[str, str, str]]:
    """A process check that reads a record: admissibility refuses every action while the records the domain
    last ran on hold a blank value. The records are reached through a module global of the domain."""
    return [
        *_records_are_reachable(),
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


def mutate_probe(dest: Path, edits: list[tuple[str, str, str]]) -> Path:
    """A scratch copy of the probe and its pairs in `dest/probe`, each edit (file, exact text, new text) applied
    to the copy; returns the copy of `factors_probe.py`. Used to blind one detection of the probe, to show that
    the planted-read tests need it. The copy of the pairs reads its data from the real tests directory."""
    where = dest / "probe"
    where.mkdir()
    for name in ("factors_probe.py", "factors_pairs.py"):
        shutil.copy(HERE / name, where / name)
    plant(
        where,
        [
            (
                "factors_pairs.py",
                "TESTS = Path(__file__).resolve().parents[1]",
                f"TESTS = Path({str(HERE.parent)!r})",
            ),
            *edits,
        ],
    )
    return where / "factors_probe.py"


def run_probe(root: Path, pair: str, probe: Path = PROBE) -> dict:
    """Run the independence probe (or a mutated copy of it) on the base under `root` in a fresh interpreter and
    return its report."""
    done = subprocess.run(
        [sys.executable, str(probe), str(root), pair], capture_output=True, text=True, check=False
    )
    if done.returncode != 0:
        raise AssertionError(f"the probe failed to run on {root}:\n{done.stderr}")
    return json.loads(done.stdout)

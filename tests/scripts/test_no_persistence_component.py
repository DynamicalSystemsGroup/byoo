"""The specification and its tests name no persistence component.

The base has no persistence component: ``Custodian`` holds the identity and the ledger's pipeline, and the
resolution has no block, wire or node for a store of verbose entries. The search below, over the tracked
files of ``spec`` and ``tests``, finds no site that names such a component.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# Built from pieces, so that this file does not itself match the search it runs.
_P = "pers" + "ist"
PATTERN = "|".join(
    [
        f"verbose {_P}ence",
        f"{_P}ing hookup",
        rf"def {_P}\b",
        rf"\.{_P}\b",
        f"{_P}=",
        "S_c" + "hi",
        "S_" + "χ",
    ]
)


def hits(root: Path) -> list[str]:
    """The lines of ``spec`` and ``tests`` that name the component, as ``path:line:text``."""
    done = subprocess.run(
        ["git", "-c", "core.quotepath=off", "grep", "-nP", PATTERN, "--", "spec", "tests"],
        cwd=root,
        check=False,
        capture_output=True,
        text=True,
    )
    assert done.returncode in (0, 1), done.stderr
    return done.stdout.splitlines()


def test_no_tracked_file_of_spec_or_tests_names_a_persistence_component():
    found = hits(ROOT)
    assert found == [], f"{len(found)} sites name a persistence component:\n" + "\n".join(found)

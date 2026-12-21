"""Captures every refusal text SCAT gives by stage and status today, as a JSON document (WP5a-U4).

The golden file `golden/scat_admissibility_refusals.json` was captured from `dev` before U4 moved the
admissibility data into the base; `test_scat_admissibility_instance.py` compares the present texts with it.
Run as a script to print the capture: `uv run python tests/process/capture_scat_admissibility.py`.
"""

import json
import shutil
import sys
import tempfile
from pathlib import Path

import scat_tools
from scat_tools import guides
from scat_tools.mcp_server import stage as stg
from scat_tools.ops.edges import record_edge, remove_edge
from scat_tools.ops.merge import merge
from scat_tools.ops.rename import rename
from scat_tools.ops.statement import record_statement, remove_statement

EXAMPLES = Path(scat_tools.__file__).parents[2] / "contracts" / "examples"
INST = guides.instance()
TOOLS = sorted({t for s in INST["stages"].values() for t in s["tools"]} | {"nonexistent_tool"})
READING = [
    "overview",
    "find",
    "item",
    "narrative",
    "statements",
    "plot",
    "follow",
    "report_section",
]


def _vault(dest: Path, stage: str | None, done: bool = False, raw: str | None = None) -> Path:
    shutil.copytree(EXAMPLES, dest)
    if raw is not None:
        (dest / "lifecycle.toml").write_text(raw, encoding="utf-8")
    elif stage is not None:
        (dest / "lifecycle.toml").write_text(f'stage = "{stage}"\n', encoding="utf-8")
    if done:
        page = dest / "narrative" / "funders-meeting.md"
        page.write_text(
            page.read_text().replace("status: draft", "status: done", 1), encoding="utf-8"
        )
    return dest


def _doc(r):
    return None if r is None else r.to_dict()


def stage_refusals(tmp: Path) -> dict:
    out: dict = {}
    states: dict = {name: (name, None) for name in INST["stages"]}
    states |= {
        "unknown": (None, None),
        "bad-toml": (None, "stage = ["),
        "no-stage-key": (None, "x = 1\n"),
        "bad-name": (None, 'stage = "zzz"\n'),
    }
    for label, (st, raw) in states.items():
        root = _vault(tmp / f"s-{label}", st, raw=raw)
        out[label] = {t: _doc(stg.refusal_for(root, t)) for t in [*TOOLS, *READING]}
    return out


NODE_PAGES = (
    Path(scat_tools.__file__).parents[2] / "research" / "node-pages" / "vault" / "disallowed"
)
DONE = "a-second-look-at-consent-wording"  # a `done` narrative of that vault, with three rows


def lock_refusals(tmp: Path) -> dict:
    """The refusals of the four locks on a `done` narrative, and the plans of merge and rename over done ones."""
    out: dict = {}
    root = tmp / "locks"
    shutil.copytree(NODE_PAGES, root)
    out["record_edge"] = record_edge(
        "addressed-by", "legitimate-consent-at-forum-scale", "ask-metagov", [DONE], root=root
    ).to_dict()
    out["remove_edge"] = remove_edge(
        "ethnographers", "legitimate-consent-at-forum-scale", root=root
    ).to_dict()
    out["record_statement"] = record_statement(
        DONE, ["ethnographers", "legitimate-consent-at-forum-scale"], ["holds"], root=root
    ).to_dict()
    out["remove_statement"] = remove_statement(DONE, 1, root=root).to_dict()
    # a done narrative whose text a merge or a rename changes: it stays done and is reported
    out["merge_plan"] = merge(
        "right-to-be-forgotten", "data-retention", root=root, plan=True
    ).to_dict()
    out["merge"] = merge("right-to-be-forgotten", "data-retention", root=root).to_dict()
    out["rename_plan"] = rename("ethnographers", "field-workers", root=root, plan=True).to_dict()
    out["rename"] = rename("ethnographers", "field-workers", root=root).to_dict()
    return out


def capture() -> dict:
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        return {"stage": stage_refusals(tmp), "locks": lock_refusals(tmp)}


if __name__ == "__main__":
    json.dump(capture(), sys.stdout, indent=1, sort_keys=True, ensure_ascii=False)

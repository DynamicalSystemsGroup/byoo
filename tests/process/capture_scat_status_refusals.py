"""Captures every refusal and result SCAT gives for setting a status today, as a JSON document (WP5a-U5).

The golden file `golden/scat_status_refusals.json` was captured from `dev` before U5 moved the `done`
refusal and the assistant's two refusals into the process instance; `test_scat_guard_instance.py`
compares the present documents with it, byte for byte. Each case runs on a fresh copy of a vault; a case
is the document of the operation (`to_dict`) and its rendered text (`str`), and for the MCP server the
document of the tool.
Run as a script to print the capture: `uv run python tests/process/capture_scat_status_refusals.py`.
"""

import asyncio
import json
import shutil
import sys
import tempfile
from pathlib import Path

import scat_tools
from scat_tools.mcp_server.server import build

EXAMPLES = Path(scat_tools.__file__).parents[2] / "contracts" / "examples"
NODE_PAGES = (
    Path(scat_tools.__file__).parents[2] / "research" / "node-pages" / "vault" / "disallowed"
)
# (vault, page, status): drafts and stubs, `done` pages, a missing page, a page of no status-bearing type
CASES = [
    (EXAMPLES, page, status)
    for page in (
        "funders-meeting",
        "funders",
        "saturday-at-the-lending-desk",
        "self-service-kiosk-pitch",
        "quick-checkout",
        "no-such-page",
        "examples-index",
    )
    for status in ("done", "draft", "stub", "finished", "")
] + [
    (NODE_PAGES, page, status)
    for page in ("a-second-look-at-consent-wording", "ethnographers")
    for status in ("done", "draft", "stub", "bogus")
]
# a `done` page of the examples set back to `draft` first, so that setting `done` passes its check
REOPENED = ("saturday-at-the-lending-desk", "self-service-kiosk-pitch")
CASES += [(EXAMPLES, page, "done") for page in REOPENED]


def _prepare(root: Path, page: str) -> None:
    """Reopen the page when the case is one of REOPENED (its second use in CASES)."""
    if page in REOPENED:
        f = next(root.rglob(f"{page}.md"))
        f.write_text(f.read_text().replace("status: done", "status: draft", 1), encoding="utf-8")


def _call(server, tool, **args):
    async def go():
        out = await server.call_tool(tool, args)
        blocks = out[0] if isinstance(out, tuple) else out
        blocks = getattr(blocks, "content", blocks)
        return json.loads(blocks[0].text)

    return asyncio.run(go())


def capture() -> dict:
    out: dict = {"api": {}, "mcp": {}}
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        for i, (src, page, status) in enumerate(CASES):
            key = f"{src.name}:{page}:{status}"
            if i >= len(CASES) - len(REOPENED):
                key += ":reopened"
            api = tmp / f"api{i}"
            shutil.copytree(src, api)
            if key.endswith(":reopened"):
                _prepare(api, page)
            r = scat_tools.set_status(page, status, root=api)
            out["api"][key] = {"doc": r.to_dict(), "text": str(r)}
            mcp = tmp / f"mcp{i}"
            shutil.copytree(src, mcp)
            (mcp / "lifecycle.toml").write_text('stage = "code"\n', encoding="utf-8")
            if key.endswith(":reopened"):
                _prepare(mcp, page)
            out["mcp"][key] = _call(build(mcp), "set_status", page=page, status=status)
    return out


if __name__ == "__main__":
    json.dump(capture(), sys.stdout, indent=1, sort_keys=True, ensure_ascii=False)

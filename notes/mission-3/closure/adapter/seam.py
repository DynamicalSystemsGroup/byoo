"""The MCP adapter: the one file that imports the ``mcp`` SDK (WP36-E5; C-B5.19 to C-B5.22; S12's D).

Phase 3 proof, not the base (R-18 as 02:21 reads it).

The SDK (``mcp`` 2.x, its low-level server) serves the five operations of ``operations.py`` over stdio
and reaches the node through them alone (C-B5.1). The tool list is the actor's listing (C-B5.22): one
tool per action in one case, named ``<action>.<case>`` (the action alone for a row of no case), for each
row the state check's first stage does not refuse as not afforded or not admissible, a row that reads
cannot be determined kept with its reason; and the four reads, ``declarations``, ``listing``, ``case``
and ``state``. Each fetch of the list is one listing. A reply is the operation's one body, carried as
``structuredContent``, a refusal with ``isError`` (C-B5.20). The credential is an environment value over
stdio, ``BYOO_CREDENTIAL``, passed unchanged to every call (S12; C-B5.21). Replacing the SDK touches
this file only. ``python seam.py`` serves on the node ``operations.from_env`` names or starts.
"""

import json
import os
import sys
import traceback
from pathlib import Path

import anyio
from mcp import types
from mcp.server.lowlevel import Server
from mcp.server.stdio import stdio_server

sys.path.insert(0, str(Path(__file__).resolve().parent))

import operations

HIDDEN = {"not afforded", "not admissible"}
"""The first stage's refusals that keep a row off the tool list (C-B5.22)."""
READS = {
    "declarations": {},
    "listing": {},
    "case": {"case": {"type": "string"}},
    "state": {},
}


def _schema(properties, required=()):
    return {"type": "object", "properties": properties, "required": list(required)}


def tools(ops, credential):
    """The tool list: the listing's rows as C-B5.22 keeps them, then the four reads."""
    body, out = ops.listing(credential), []
    said = ops.declarations(credential).get("result", {})
    params = {a["action"]: a["params"] for a in said.get("actions", ())}
    for row in body.get("result", {}).get("rows", []):
        action, case, verdict, reasons = row[0], row[1], row[2], row[4]
        kinds = {k for ks, _ in verdict for k in ks} if verdict != "allowed" else set()
        if kinds & HIDDEN:
            continue
        said = "; ".join(f"{n}: {r}" for n, r in reasons.items()) or "allowed"
        shape = {p: {} for p in params.get(action, ())} | {"identity": {"type": "string"}}
        name = action if case is None else f"{action}.{case}"
        out.append(types.Tool(name=name, description=said, input_schema=_schema(shape)))
    reads = [
        types.Tool(name=n, description=n, input_schema=_schema(p, p)) for n, p in READS.items()
    ]
    return out + reads


def called(ops, credential, name, arguments):
    """One call's body: a read, or an act on the tool's action and case."""
    args = dict(arguments or {})
    if name in READS:
        if set(args) != set(READS[name]) or not all(isinstance(v, str) for v in args.values()):
            return {"operation": name, "refused": operations.drafted(name)}
        return getattr(ops, name)(credential, **args)
    action, _, case = name.partition(".")
    identity = args.pop("identity", None)
    return ops.act(credential, action, case or None, args, identity)


def server(ops, credential):
    """The MCP server over ``ops``, every call carrying ``credential`` unchanged."""

    async def on_list_tools(ctx, params):
        return types.ListToolsResult(tools=tools(ops, credential))

    async def on_call_tool(ctx, params):
        try:
            body = called(ops, credential, params.name, params.arguments)
        except Exception as err:  # noqa: BLE001 (C-B5.20: a raise reaches the actor as a failure)
            traceback.print_exc()  # the defect stays in sight, on standard error
            body = {"operation": params.name, "refused": [{"kinds": ["code failure"]}]}
            body["refused"][0]["names"] = [type(err).__name__]
        text = [types.TextContent(type="text", text=json.dumps(body, sort_keys=True))]
        return types.CallToolResult(
            content=text, structured_content=body, is_error=bool(body["refused"])
        )

    return Server("byoo", on_list_tools=on_list_tools, on_call_tool=on_call_tool)


async def serve(ops, credential):
    made = server(ops, credential)
    async with stdio_server() as (read, write):
        await made.run(read, write, made.create_initialization_options())


def main():
    with operations.from_env() as ops:
        anyio.run(serve, ops, os.environ.get("BYOO_CREDENTIAL", ""))


if __name__ == "__main__":
    main()

"""WP36-E5: the MCP and command-line adapter over the node; each test names its clause.

Each node is the cached CometBFT v0.38.17 on 127.0.0.1 with E1b's ``APPLIED`` behind ``OperationsApp``,
started and stopped by its own PID (``compare.serving``). The MCP client is the SDK's, over stdio to
``seam.py`` as a child process; the command line runs under Click's runner. One test needs no node.
"""

import ast
import http.client
import json
import secrets
import sys
from pathlib import Path
from types import SimpleNamespace

import anyio
import pytest
from click.testing import CliRunner
from mcp import Client, StdioServerParameters

ADAPTER = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ADAPTER))

import command
import operations as op
import seam

CLOSURE = ADAPTER.parent
NOT_VERIFIED = [{"kinds": ["credential not verified"], "names": ["credential"]}]


@pytest.fixture
def rig():
    """A node with the fishery's application and the reads; entry's key made for the run."""
    key = secrets.token_bytes(32)
    with op.compare.serving(op.OperationsApp(op.ap.APPLIED, key=key)) as home:
        yield op.Operations(home.rpc, key=key), home.rpc, key


def imports(path):
    found = set()
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            found |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            found.add(node.module.split(".")[0])
    return found


def test_c_b5_1_and_c_b5_19_five_operations_and_one_file_touches_the_sdk():
    """C-B5.1: the interface's public set is the five. C-B5.19: one file imports the SDK, one Click,
    and the operations import neither; the fishery's modules import no adapter."""
    public = {n for n in vars(op.Operations) if not n.startswith("_")}
    assert public == set(op.ex.OPERATIONS)
    touched = {p.name: imports(p) for p in CLOSURE.rglob("*.py") if "tests" not in p.parts}
    assert [n for n, i in touched.items() if i & {"mcp", "mcp_types"}] == ["seam.py"]
    assert [n for n, i in touched.items() if "click" in i] == ["command.py"]
    fishery = [i for p, i in touched.items() if (CLOSURE / "fishery" / p).exists()]
    assert not any(i & {"seam", "command", "operations"} for i in fishery)


async def _session(rpc, key, credential, calls):
    env = {"BYOO_NODE_RPC": str(rpc), "BYOO_ENTRY_KEY": key.hex(), "BYOO_CREDENTIAL": credential}
    wire = StdioServerParameters(command=sys.executable, args=[str(ADAPTER / "seam.py")], env=env)
    async with Client(wire) as client:
        names = [t.name for t in (await client.list_tools()).tools]
        replies = [await client.call_tool(name, args) for name, args in calls]
    return names, [(r.is_error, r.structured_content) for r in replies]


def mcp(rpc, key, credential, *calls):
    names, replies = anyio.run(_session, rpc, key, credential, calls)
    print(f"mcp {credential}: tools {names}")
    for (name, args), (error, body) in zip(calls, replies, strict=True):
        print(f"  {name} {json.dumps(args)} -> isError {error} {json.dumps(body, sort_keys=True)}")
    return names, replies


def cli(rpc, key, credential, *argv, env=None):
    env = {
        "BYOO_NODE_RPC": str(rpc),
        "BYOO_ENTRY_KEY": key.hex(),
        "BYOO_CREDENTIAL": credential,
    } | (env or {})
    got = CliRunner().invoke(command.byoo, list(argv), env=env)
    print(f"cli {credential}: {' '.join(argv)} -> exit {got.exit_code} {got.stdout.strip()}")
    if got.stderr:
        print(f"  stderr: {got.stderr.strip()}")
    return got.exit_code, json.loads(got.stdout)


def test_s12_an_mcp_client_plays_a_move_and_reads_the_listing_through_the_node(rig):
    """C-B5.22's tool list from the listing; a move played as a tool; the listing, a case and the rig's
    state read through the node; a credential not verified refused with its own type (C-B5.2)."""
    _, rpc, key = rig
    names, [(error, opened)] = mcp(rpc, key, "tok-warden", ("open_season.bay", {}))
    assert "open_season.bay" in names and not error and opened["move"] == "applied"
    calls = [("harvest.bay", {"haul": 4.0}), ("listing", {}), ("case", {"case": "bay"})]
    names, replies = mcp(rpc, key, "tok-skipper-1", *calls, ("state", {}))
    assert {"harvest.bay", "declarations", "listing", "case", "state"} <= set(names)
    assert "close_season.bay" not in names  # the role check keeps it off (C-B5.22)
    (e1, played), (e2, listed), (e3, case), (e4, state) = replies
    assert not (e1 or e2 or e3 or e4)
    assert [played[k] for k in ("decision", "move", "n")] == ["admitted", "applied", 1]
    rows = listed["result"]["rows"]
    assert listed["result"]["actor"] == f"{op.ap.ISSUER}#skipper-1" and rows[0][:2] == [
        "harvest",
        "bay",
    ]
    assert case["result"]["position"]["stage"] == "open" and state["result"]["n"] == 2
    assert set(state["result"]) == {"cases", "n", "vector_version"}  # no fact copied (C-B5.5)
    names, [(error, body)] = mcp(rpc, key, "tok-stranger", ("listing", {}))
    assert names == ["declarations", "listing", "case", "state"]
    assert error and body["refused"] == NOT_VERIFIED


def test_s12_the_command_line_plays_a_move_and_reads_the_listing_through_the_node(rig):
    """The same through Click: each reply the one body; a refusal exits 1 naming its kind."""
    _, rpc, key = rig
    assert cli(rpc, key, "tok-warden", "act", "open_season", "--case", "cove")[0] == 0
    code, played = cli(
        rpc, key, "tok-skipper-2", "act", "harvest", "--case", "cove", "--param", "haul=6"
    )
    assert code == 0 and [played[k] for k in ("decision", "move")] == ["admitted", "applied"]
    code, listed = cli(rpc, key, "tok-skipper-2", "listing")
    assert code == 0 and ["harvest", "cove"] in [r[:2] for r in listed["result"]["rows"]]
    assert (
        cli(rpc, key, "tok-skipper-2", "case", "cove")[1]["result"]["position"]["stage"] == "open"
    )
    code, read = cli(rpc, key, "tok-visitor", "case", "cove")  # no grant: no role check (C-B5.5)
    assert code == 0 and read["result"]["position"]["stage"] == "open"
    code, body = cli(rpc, key, "tok-stranger", "listing")
    assert code == 1 and body["refused"] == NOT_VERIFIED


def test_c_b5_20_both_adapters_give_the_same_body_for_the_same_call(rig):
    """The five operations and a refusal through each adapter: the bodies are equal; no refusal reads
    as success. The act is refused at entry, so it takes no index and both give the same body."""
    ops, rpc, key = rig
    ops.act("tok-warden", "open_season", "bay")
    reads = [("declarations", {}), ("listing", {}), ("case", {"case": "bay"}), ("state", {})]
    reads += [("case", {"case": "reef"})]
    _, replies = mcp(rpc, key, "tok-skipper-1", *reads)
    argv = [[n, *a.values()] for n, a in reads]
    assert [(1 if e else 0, b) for e, b in replies] == [
        cli(rpc, key, "tok-skipper-1", *a) for a in argv
    ]
    assert replies[-1][1]["refused"] == [{"kinds": ["case not held"], "names": ["reef"]}]
    _, [*said, (error, body)] = mcp(
        rpc, key, "tok-stranger", *reads[:4], ("harvest.bay", {"haul": 1})
    )
    assert [(1, b) for e, b in said if e] == [cli(rpc, key, "tok-stranger", *a) for a in argv[:4]]
    assert all(b["refused"] == NOT_VERIFIED for _, b in said)  # each of the five (C-B5.2)
    again = cli(rpc, key, "tok-stranger", "act", "harvest", "--case", "bay", "--param", "haul=1")
    assert error and again == (1, body) and body["refused"] == NOT_VERIFIED
    assert (body["block"], body["index"]) == (op.carrier.ENTRY, "-")


def test_c_b5_22_the_tool_list_is_the_listing_less_the_first_stage_s_refusals():
    """No node: a stub's rows; not admissible is left off, cannot be determined kept with its reason."""
    rows = [["restock", "bay", [[["not admissible"], ["room_to_grow"]]], [], {}]]
    rows += [
        [
            "harvest",
            "bay",
            [[["cannot be determined"], ["under_quota"]]],
            [],
            {"under_quota": "no posterior"},
        ]
    ]
    said = {"result": {"actions": [{"action": "harvest", "params": ["haul"]}]}}
    ops = SimpleNamespace(
        listing=lambda c: {"result": {"rows": [*rows, ["a_y", None, "allowed", [], {}]]}}
    )
    got = seam.tools(SimpleNamespace(**vars(ops), declarations=lambda c: said), "tok-skipper-1")
    assert [t.name for t in got] == ["harvest.bay", "a_y", *seam.READS]
    assert "under_quota: no posterior" in got[0].description


def test_s12_c1_malformed_calls_and_a_node_out_of_reach_are_refused_not_raised(rig):
    """S12's C1: malformed calls are refused as malformed drafts, and no node is one code failure."""
    _, rpc, key = rig
    reads = [("listing", {"x": 1}), ("case", {}), ("case", {"case": 5})]
    _, replies = mcp(rpc, key, "tok-skipper-1", *reads, ("harvest.bay", {"haul": "x"}))
    assert all(e and b["refused"][0]["kinds"] == ["malformed draft"] for e, b in replies)
    argv = ["act", "harvest", "--case", "bay", "--param", "haul=x"]
    assert cli(rpc, key, "tok-skipper-1", *argv) == (1, replies[-1][1])
    assert CliRunner().invoke(command.byoo, [f"--rpc={rpc}", *argv[:-1], "haul"]).exit_code == 2
    assert cli(rpc, key, "tok-skipper-1", "case", "\udcff")[1]["refused"] == op.drafted("case")
    assert cli(rpc, key, "tok-skipper-1", *argv[:-1], "haul=" + "[" * 10**5) == (1, replies[-1][1])
    (rpc,) = op.compare.configure.free_numbers(1)
    gone, body = op.Operations(rpc, key=key), {"operation": "state", "refused": op.UNREACHED}
    lost = gone.act(
        "tok-warden", "survey", "bay"
    )  # no decision known: its fate is read from the case
    assert lost["refused"] == op.UNKNOWN and lost["decision"] is None
    reads = [gone.declarations, gone.listing, gone.state, lambda c: gone.case(c, "bay")]
    assert all(r("tok-stranger")["refused"] == NOT_VERIFIED for r in reads)  # before any RPC
    assert gone.state("tok-warden") == body == cli(rpc, key, "tok-warden", "state")[1]
    names, [(error, got)] = mcp(rpc, key, "tok-warden", ("state", {}))
    assert names == ["declarations", "listing", "case", "state"] and error and got == body


NO_FORM = {"code": 0, "data": "eyJvdXRjb21lIjogW10sICJzZXEiOiAwfQ=="}  # an outcome of no form


@pytest.mark.parametrize(
    "reply",
    [
        http.client.IncompleteRead(b"{"),
        RuntimeError("broadcast_tx_commit: timed out"),  # the RPC's error: the move may be taken
        {"response": {"value": None}},
        {"check_tx": {"code": 0}, "tx_result": {"code": 1, "log": "x"}},  # byoo's item refused
        {"check_tx": {"code": 0}, "tx_result": NO_FORM, "height": 1},
        None,
    ],
)
def test_s12_c1_a_reply_cut_or_garbled_is_the_node_s_code_failure(monkeypatch, reply):
    """No node: the RPC's reply cut short, or not a query's form, is UNREACHED on both adapters."""

    def rpc(_, path):
        if isinstance(reply, Exception):
            raise reply
        return reply

    monkeypatch.setattr(op.compare, "rpc", rpc)
    key, body = secrets.token_bytes(32), {"operation": "state", "refused": op.UNREACHED}
    ops = op.Operations(1, key=key)
    assert ops.state("tok-warden") == body == cli(1, key, "tok-warden", "state")[1]
    lost = op.UNKNOWN if isinstance(reply, Exception) else op.UNREACHED  # cut, or garbled
    assert ops.act("tok-warden", "survey", "bay")["refused"] == lost
    assert [t.name for t in seam.tools(ops, "tok-warden")] == [*seam.READS]  # the list falls back

"""WP36-E5b: the adapter's rest; each test names its clause or the brief's item.

Each node is the cached CometBFT v0.38.17 on 127.0.0.1, started and stopped by its own PID
(``compare.serving``). The MCP side is the SDK's client: over stdio to ``seam.py`` as a child process,
over Streamable HTTP to the seam's HTTP wire served here, or in process where a stub counts.
"""

import base64
import contextlib
import dataclasses
import json
import os
import secrets
import subprocess
import sys
import threading
import time
from pathlib import Path

import anyio
import httpx2
import pytest
import uvicorn
from mcp import Client, StdioServerParameters
from mcp.client.streamable_http import streamable_http_client
from mcp.server.auth.provider import AccessToken

sys.path[:0] = [
    str(Path(__file__).resolve().parents[1]),
    str(Path(__file__).resolve().parents[2] / "fishery"),
]

import slots
import wire
from test_adapter import ADAPTER, NOT_VERIFIED, cli, mcp, op, rig, seam

assert rig  # the fixture, used by name
DOWN = [{"kinds": ["authority unreachable"], "names": ["credential"]}]


async def _inproc(ops, credential, name, args, meta):
    async with Client(
        seam.server(ops, credential), mode="legacy", validate_tool_results=False
    ) as client:
        got = await client.call_tool(name, args, meta=meta)
    return bool(got.is_error), got.structured_content


def inproc(ops, credential, name, args, meta=None):
    """One call through the SDK's client to the seam's server, in process."""
    return anyio.run(_inproc, ops, credential, name, args, meta)


def argv(name, args):
    """The command line for an MCP call: a read, or an act on ``<action>.<case>``."""
    if name in seam.READS:
        return [name, *args.values()]
    action, _, case = name.partition(".")
    return [
        "act",
        action,
        "--case",
        case,
        *(f"--param={k}={json.dumps(v)}" for k, v in args.items()),
    ]


def pgrep(*args):
    return subprocess.run(
        ["pgrep", *args], check=False, capture_output=True, text=True
    ).stdout.split()


class Audience:
    """A stub verifier: each token issued for the audience ``issued`` names, its own unchanged."""

    def __init__(self, issued):
        self.issued = issued

    async def verify_token(self, token):
        return AccessToken(token=token, client_id="stub", scopes=[], resource=self.issued(token))


@contextlib.contextmanager
def served(ops, verifier=None):
    """The seam's Streamable HTTP wire on 127.0.0.1, served by uvicorn in a thread."""
    (n,) = op.compare.configure.free_numbers(1)
    app = seam.http_app(ops, n, verifier)
    running = uvicorn.Server(uvicorn.Config(app, port=n, log_level="warning"))
    thread = threading.Thread(target=running.run, daemon=True)
    thread.start()
    while not running.started:
        time.sleep(0.05)
    yield f"http://127.0.0.1:{n}/mcp"
    running.should_exit = True
    thread.join(10)


@pytest.fixture
def http(rig):
    with served(rig[0]) as url:
        yield *rig, url


async def _over_http(url, headers, calls):
    wired = streamable_http_client(url, http_client=httpx2.AsyncClient(headers=headers))
    async with Client(wired) as client:
        return [
            (r.is_error, r.structured_content) for r in [await client.call_tool(*c) for c in calls]
        ]


def test_c_b5_21_the_wire_s_checks_on_both_adapters(http):
    """Stdio for HTTP, the same bodies; no bearer token, or a signed digest of another request, refused
    credential not verified, the authority given no credential; another host or origin stopped by the
    wire before any operation runs."""
    ops, rpc, key, url = http
    ops.act("tok-warden", "open_season", "bay")
    calls, bearer = (
        [("listing", {}), ("case", {"case": "bay"})],
        {"Authorization": "Bearer tok-skipper-1"},
    )
    assert anyio.run(_over_http, url, bearer, calls) == mcp(rpc, key, "tok-skipper-1", *calls)[1]
    dropped = {"operation": "listing", "refused": NOT_VERIFIED}
    assert anyio.run(_over_http, url, {}, calls[:1]) == [(True, dropped)]
    seen, identify = [], ops.entry.identify
    ops.entry.identify = lambda i: seen.append(i["credential"]) or identify(i)
    other, own = wire.digest("case", {"case": "cove"}), wire.digest("case", {"case": "bay"})
    assert (
        inproc(ops, "tok-skipper-1", *calls[1], {"byoo/digest": other})[1]["refused"]
        == NOT_VERIFIED
    )
    assert not inproc(ops, "tok-skipper-1", *calls[1], {"byoo/digest": own})[0]
    assert seen == ["any", "tok-skipper-1"]  # on the mismatch, no credential reached the authority
    said = [
        cli(rpc, key, "tok-skipper-1", "case", "bay", env={"BYOO_DIGEST": d}) for d in (other, own)
    ]
    assert said[0][1]["refused"] == NOT_VERIFIED and said[1][0] == 0
    post = {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
    head = bearer | {"Accept": "application/json, text/event-stream"}
    for stray, status in (({"Host": "elsewhere:1"}, 421), ({"Origin": "http://elsewhere"}, 403)):
        assert httpx2.post(url, json=post, headers=head | stray).status_code == status
    assert len(seen) == 2  # the wire stopped both strays before any operation ran
    audiences = {"tok-skipper-1": None, "tok-skipper-2": "http://127.0.0.1:1/mcp"}
    with served(ops, Audience(lambda t: audiences[t] or at)) as at:
        for token, status in (("tok-skipper-1", 200), ("tok-skipper-2", 401)):
            got = httpx2.post(at, json=post, headers=head | {"Authorization": f"Bearer {token}"})
            assert got.status_code == status
    assert (
        seen[2:] == ["tok-skipper-1"] * 2
    )  # its listing and declarations; the other audience none


def test_c_b5_2_an_unreachable_authority_refuses_each_of_the_five_first(rig, monkeypatch):
    """Each of the five refused authority unreachable, one body on both adapters; no read reaches the
    node, and the act takes no index, only its refusal recorded at entry (C-B5.29)."""
    ops, rpc, key = rig
    before, asked, rpc_ = ops.state("tok-warden")["result"]["n"], [], op.compare.rpc
    calls = [(n, {k: "bay" for k in a}) for n, a in seam.READS.items()] + [("open_season.bay", {})]
    monkeypatch.setattr(op.compare, "rpc", lambda p, path: asked.append(path[:19]) or rpc_(p, path))
    for name, args in calls:
        error, body = inproc(ops, op.ap.DOWN, name, args)
        assert error and body["refused"] == DOWN
        assert cli(rpc, key, op.ap.DOWN, *argv(name, args)) == (1, body)
    assert asked == ["broadcast_tx_commit"] * 2 and body["block"] == op.carrier.ENTRY
    assert ops.state("tok-warden")["result"]["n"] == before


def test_c_b5_5_a_read_copies_no_fact_and_a_fact_read_is_a_granted_action(rig):
    """A case read with no grant gives the position; the declared fact read (survey) is refused to a
    role without its grant and admitted with it; the rig's state holds no fact."""
    ops = rig[0]
    ops.act("tok-warden", "open_season", "bay")
    assert (
        inproc(ops, "tok-visitor", "case", {"case": "bay"})[1]["result"]["position"]["stage"]
        == "open"
    )
    refused = inproc(ops, "tok-skipper-1", "survey.bay", {})[1]["refused"]
    assert refused == [{"kinds": ["not permissible to the role"], "names": ["survey"]}]
    assert inproc(ops, "tok-scientist", "survey.bay", {})[1]["decision"] == "admitted"
    state = json.dumps(inproc(ops, "tok-visitor", "state", {})[1])
    assert "stock" not in state and "catch" not in state and '"vector_version": "1"' in state


def oracled(oracle):
    """The applied game with each answer of its oracle passed through ``oracle(inputs, answer)``."""

    def run():
        fresh = op.ap.APPLIED.run()
        b = fresh.ev.binding
        binds = b.binds | {"oracle calls": lambda i, ask=b.binds["oracle calls"]: oracle(i, ask(i))}
        fresh.ev = dataclasses.replace(fresh.ev, binding=dataclasses.replace(b, binds=binds))
        return fresh

    return dataclasses.replace(op.ap.APPLIED, run=run)


def test_c_b5_22_a_fetch_is_one_listing_calling_no_oracle(rig):
    """Over an oracle stub that counts: a fetch of the tool list counts none, an act counts; each entry
    is one action in one case, a listing row less those refused not afforded or not admissible."""
    counted, key = [], rig[2]
    game = oracled(lambda i, answer: counted.append(1) or answer)
    with op.compare.serving(op.OperationsApp(game, key=key)) as home:
        ops = op.Operations(home.rpc, game, key)
        ops.act("tok-warden", "open_season", "bay")
        counted.clear()
        names = [t.name for t in seam.tools(ops, "tok-harbour-master")]
        rows = ops.listing("tok-harbour-master")["result"]["rows"]
        hidden = [
            r for r in rows if r[2] != "allowed" and {k for ks, _ in r[2] for k in ks} & seam.HIDDEN
        ]
        assert counted == []
        assert names == [
            r[0] if r[1] is None else f"{r[0]}.{r[1]}" for r in rows if r not in hidden
        ] + [*seam.READS]
        ops.act("tok-skipper-1", "harvest", "bay", {"haul": 1.0})
        assert counted  # the stub is live: the estimate runs when the move is made


SEQUENCE = [
    ("tok-warden", "open_season.bay", {}),
    ("tok-skipper-1", "harvest.bay", {"haul": 11.0}),  # not admissible
    ("tok-skipper-1", "close_season.bay", {}),  # not permissible to the role
    ("tok-skipper-2", "harvest.shoal", {"haul": 1.0}),  # that, and not afforded
    ("tok-skipper-1", "harvest.bay", {"haul": "x"}),  # malformed draft
    ("tok-skipper-1", "fly.bay", {}),  # undeclared action
    ("tok-skipper-1", "harvest.reef", {"haul": 1.0}),  # case not held
    ("tok-warden", "restock.bay", {"amount": 5.0}),  # improvement rule broken
    ("tok-stranger", "listing", {}),  # credential not verified
    (op.ap.DOWN, "state", {}),  # authority unreachable
    ("tok-skipper-1", "case", {"case": "reef"}),  # case not held, a read
]
HAULS = (2.0, 3.0, 1.5)  # a SHOULD not met, the quota watch answering outside its schema, a raise
COUPLED = [("tok-warden", "open_season.shoal", {})]
COUPLED += [("tok-skipper-2", "harvest.shoal", {"haul": h}) for h in HAULS]
NEGATIVE = [("tok-warden", "open_season.bay", {}), ("tok-warden", "restock.bay", {"amount": 5.0})]
RAISED = "what answers raised RuntimeError"
WARNED = [{"kinds": ["not met"], "names": ["above_floor"], "reason": None}]
WARNED += [{"kinds": ["code failure"], "names": ["floor_watch"], "reason": RAISED}]
KINDS = {"not admissible", "not permissible to the role", "not afforded", "malformed draft"}
KINDS |= {"undeclared action", "case not held", "improvement rule broken", "code failure"}
KINDS |= {"credential not verified", "authority unreachable", "malformed answer"}
KINDS |= {"malformed measure output"}


def negative(inputs, answer):
    """Every measure's output -1.0: not of its kind, refused on every call (C-B2.4)."""
    return {"raw": answer["raw"]._replace(as_if=(-1.0, -1.0))} if inputs["questions"] else answer


def test_c_b5_20_every_refusal_type_gives_one_body_on_both_adapters():
    """Two sequences on fresh rigs, the applied fishery's and the coupled one's (E1b's quota watch),
    through MCP and through the command line, then a node out of reach: equal bodies call by call,
    block and index included; every refusal an error, no success one. An act's lost reply, cannot be
    determined, is item 6's, on both adapters."""
    bodies = []
    for side in ("mcp", "cli"):
        key, said = secrets.token_bytes(32), []
        games = ((op.ap.APPLIED, SEQUENCE), (slots.COUPLED, COUPLED), (oracled(negative), NEGATIVE))
        for game, sequence in (*games, (None, [])):
            serving = op.compare.serving(op.OperationsApp(game, key=key)) if game else None
            with serving or contextlib.nullcontext() as home:
                rpc = home.rpc if game else 1  # nothing listens at 1: the node out of reach
                for who, n, a in sequence or [("tok-warden", "state", {})]:
                    if side == "mcp":
                        said.append(inproc(op.Operations(rpc, key=key), who, n, a))
                    else:
                        said.append(cli(rpc, key, who, *argv(n, a)))
        bodies.append([(bool(e), b) for e, b in said])
    assert bodies[0] == bodies[1] and all(e == bool(b["refused"]) for e, b in bodies[0])
    assert {k for _, b in bodies[0] for r in b["refused"] for k in r["kinds"]} == KINDS
    assert [w for _, b in bodies[0] for w in b.get("warnings", ())] == WARNED  # with each reason


def test_item_6_an_act_whose_reply_is_lost_cannot_be_determined_its_fate_read_from_the_case(
    rig, monkeypatch
):
    """The node takes the move and its reply is lost: no decision, cannot be determined (C-B5.25),
    on both adapters; a read of the case then shows each move applied."""
    ops, rpc, key = rig
    rpc_ = op.compare.rpc

    def cut(p, path):
        got = rpc_(p, path)
        if path.startswith("broadcast_tx_commit"):
            raise OSError("the reply was lost")
        return got

    monkeypatch.setattr(op.compare, "rpc", cut)
    error, body = inproc(ops, "tok-warden", "open_season.bay", {})
    assert error and body["decision"] is None and body["refused"] == op.UNKNOWN
    assert body["warnings"] == []
    assert cli(rpc, key, "tok-warden", "act", "open_season", "--case", "cove") == (1, body)
    monkeypatch.setattr(op.compare, "rpc", rpc_)
    cases = ops.state("tok-warden")["result"]["cases"]
    assert cases["bay"]["stage"] == cases["cove"]["stage"] == "open"


def test_item_7_an_act_too_big_to_carry_is_a_malformed_draft(rig):
    """``MAX_TX`` bytes, under the node's ``max_header_bytes`` (its RPC carries the transaction in hex
    in the request line): past it the adapter refuses with no index; just under, the node's intake."""
    ops = rig[0]
    with op.compare.configure.node_home(op.compare.BINARY) as home:  # the bound's source
        written = (home.path / "config" / "config.toml").read_text()
    assert "max_header_bytes = 1048576" in written and 2 * op.MAX_TX < 1048576
    big = ops.act("tok-skipper-1", "harvest", "bay", {"haul": "x" * op.MAX_TX})
    assert big["refused"] == op.drafted("harvest") and big["block"] == op.carrier.ENTRY
    huge = ops.act("tok-skipper-1", "x" * 2 * op.MAX_TX, "bay")  # its name alone past the bound
    assert huge["refused"] == op.drafted("x" * 1000) and huge["block"] == op.carrier.ENTRY
    near = ops.act("tok-skipper-1", "harvest", "bay", {"haul": "x" * (op.MAX_TX - 1000)})
    assert near["refused"] == op.drafted("harvest") and near["block"] == op.carrier.CHECKED
    assert inproc(ops, "tok-skipper-1", "harvest.bay", {"haul": "x" * op.MAX_TX}) == (True, big)


def test_item_7_a_garbled_refusal_and_a_key_not_hex_are_refused_with_their_own_type(monkeypatch):
    """A node body whose ``refused`` is not a list is the node's code failure, on the operations and
    the command line; a ``BYOO_ENTRY_KEY`` not hex, a code failure naming it, with no traceback."""
    value = base64.b64encode(json.dumps({"refused": "x"}).encode()).decode()
    monkeypatch.setattr(op.compare, "rpc", lambda p, path: {"response": {"value": value}})
    key, body = secrets.token_bytes(32), {"operation": "state", "refused": op.UNREACHED}
    assert (
        op.Operations(1, key=key).state("tok-warden")
        == body
        == cli(1, key, "tok-warden", "state")[1]
    )
    bad = [{"kinds": ["code failure"], "names": ["BYOO_ENTRY_KEY"]}]
    assert cli(1, key, "tok-warden", "state", env={"BYOO_ENTRY_KEY": "zz"}) == (
        1,
        {"operation": "state", "refused": bad},
    )
    for bad, named in (("BYOO_ENTRY_KEY", "zz"), ("BYOO_HTTP", "x"), ("BYOO_NODE_RPC", "x")):
        env = os.environ | {bad: named}
        run = subprocess.run(
            [sys.executable, ADAPTER / "seam.py"],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        assert run.returncode == 1 and "Traceback" not in run.stderr and bad in run.stderr


def test_item_7_from_env_starts_and_stops_the_node_with_the_seam():
    """C-B5.23's one process: the seam, with no node named, starts one beside the application, serves
    a move through it, and the node stops with the seam."""
    seam_py = str(ADAPTER / "seam.py")

    async def go():
        wired = StdioServerParameters(
            command=sys.executable, args=[seam_py], env={"BYOO_CREDENTIAL": "tok-warden"}
        )
        async with Client(wired) as client:
            got = await client.call_tool("open_season.bay", {})
            return got.structured_content, {k for p in pgrep("-f", seam_py) for k in pgrep("-P", p)}

    body, nodes = anyio.run(go)
    assert body["decision"] == "admitted" and nodes
    time.sleep(2)
    for p in nodes:
        with pytest.raises(ProcessLookupError):
            os.kill(int(p), 0)


def test_item_6_an_act_the_node_refuses_as_byoo_s_own_fault_is_code_failure(rig):
    """Entry's key not the node's: CheckTx refuses byoo's own item, its fate known, so a code failure
    on both adapters (the 19:58 default), and the case unmoved."""
    ops, rpc, _ = rig
    stray = op.Operations(rpc, key=secrets.token_bytes(32))
    error, body = inproc(stray, "tok-warden", "open_season.bay", {})
    assert error and body["refused"] == op.UNREACHED and body["decision"] is None
    assert cli(rpc, secrets.token_bytes(32), "tok-warden", *argv("open_season.bay", {})) == (
        1,
        body,
    )
    assert ops.state("tok-warden")["result"]["cases"]["bay"] is None

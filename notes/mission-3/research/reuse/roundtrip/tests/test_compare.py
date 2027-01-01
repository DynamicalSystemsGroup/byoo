"""The comparison's own check: it fails when one outcome is altered (R-4)."""

import contextlib
import copy
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from types import SimpleNamespace

import compare
from node import configure


def test_the_comparison_fails_when_one_outcome_is_altered():
    base = compare.on_base()
    labels = [label for label, _ in compare.calls()]
    node = [(row, k + 2, k) for k, row in enumerate(copy.deepcopy(base))]
    assert compare.differs(base, [n for n, _, _ in node]) == []
    assert all("| same" in line for line in compare.table(labels, base, node)[2:])
    assert compare.status(base, [n for n, _, _ in node]) == 0
    node[4][0][2] = "applied"  # the stale harvest's move state, altered
    assert compare.differs(base, [n for n, _, _ in node]) == [4]
    lines = compare.table(labels, base, node)[2:]
    assert [k for k, line in enumerate(lines) if "DIFFERS" in line] == [4]
    assert compare.status(base, [n for n, _, _ in node]) == 1


def test_the_fixed_sequence_is_proofs_section_one():
    calls = compare.calls()
    assert len(calls) == 10
    assert [label for label, _ in calls][1:4] == [
        "harvest 4 h1 unreachable",
        "harvest 4 h1 +deferred(h1)",
        "harvest 3 h2 +mismatch(h1)",
    ]
    assert compare.on_base()[4][:4] == ["admitted", [], "stale", 4]


class Status(BaseHTTPRequestHandler):
    """A node's RPC that answers ``status``, and notes that it did."""

    asked = threading.Event()

    def do_GET(self):
        body = json.dumps({"result": {"sync_info": {"latest_block_height": "0"}}}).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        Status.asked.set()

    def log_message(self, *args):
        pass


def test_started_waits_for_the_nodes_rpc_to_answer_whatever_the_ready_predicate(
    monkeypatch, tmp_path
):
    """After a restart the handshake replays the blocks to the application before the node opens its
    RPC, so ``ready()`` can hold while the RPC still refuses connections."""
    (port,) = configure.free_numbers(1)
    home = SimpleNamespace(path=tmp_path, rpc=port, abci=None)
    monkeypatch.setattr(compare.server, "running", lambda app, at: contextlib.nullcontext())
    monkeypatch.setattr(
        compare.configure, "start", lambda *a, **k: SimpleNamespace(poll=lambda: None)
    )
    monkeypatch.setattr(compare.configure, "stop", lambda proc: None)
    rpc = []

    def open_rpc():  # the node opens its RPC a moment after the replay
        rpc.append(HTTPServer((configure.LOCALHOST, port), Status))
        rpc[0].serve_forever()

    Status.asked.clear()
    opener = threading.Timer(0.5, open_rpc)
    opener.start()
    try:
        with compare.started(SimpleNamespace(commits=1), home, ready=lambda: True):
            assert Status.asked.is_set()
    finally:
        opener.cancel()  # if it has not opened yet, it never does
        while opener.is_alive() and not rpc:
            time.sleep(0.05)
        if rpc:
            rpc[0].shutdown()
            rpc[0].server_close()
        opener.join(5)

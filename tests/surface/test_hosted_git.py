"""R-3 and R-18 in the hosted form over the git store: a real hosted run, every write spied.

The service is the MCP adapter's hosted form (`hosted_app`, streamable HTTP on a free local port, a test token
hook: no account, no network beyond the machine), over a git store with SCAT's real form and the local form's
working directory (a `checkout`). Clients reach it only through the transport, with the command line's own
blocking client (`sdk.client`).

R-3: a spy on the git store's two write entries (`GitView.replace`, `GitView.replace_whole`) records each
call's caller, which must be the base's step or MX-8's admission; a spy on every git invocation records each
one that writes (an object, a tree, a commit or a ref), which must be made inside one of those write entries
(the kept-trial side data excepted, which writes only its own `refs/byoo/trials/` ref); and a spy on the
working directory records every file the store writes there, which must be written inside a write entry,
after the conditional ref transaction that moved the version ref in that same call.

R-18: a client in a separate process, given only the service's address and its token, lands and reads; it
shares no store with the service (nothing of the store's place is in its arguments or environment), and what
it sees equals what an in-process client sees through the same service. No hosted test reads the store
through the file system: a grep over the hosted tests of `tests/surface` for the store's file-system reads.
"""

from __future__ import annotations

import ast
import itertools
import json
import os
import subprocess
import sys
import threading
from contextlib import contextmanager
from pathlib import Path

import pytest
from byoo_surface.layer import admission
from byoo_surface.layer.bundle import installed_of
from byoo_surface.mcp import sdk
from byoo_surface.mcp.identity import Verified
from byoo_surface.mcp.server import Service, hosted_app
from byoo_surface.stores import git
from byoo_surface.stores.git import GitStore, GitView, Repository
from forms_kit import ANT_BUNDLE, SCAT_BUNDLE
from surface_kit import ANA, BO, BOT, BOT_MARKED, ISSUER, bindings_for, surface

from byoo.step import Step

HERE = Path(__file__).resolve().parent

TOKENS = {"t-ana": ANA, "t-bo": BO, "t-bot": BOT, "t-bot-marked": BOT_MARKED}
BUNDLES = {"scat": SCAT_BUNDLE, "ant": ANT_BUNDLE}
SEEDS = {"scat": "small", "ant": "hotel-keys"}


def hook_for(resource: str):
    """A test token verifier: a fixed table, no provider, no network, no account."""

    def hook(token: str) -> Verified | None:
        claim = TOKENS.get(token)
        return None if claim is None else Verified(claim, resource)

    return hook


@contextmanager
def hosted(kind: str, store, instance: str, attach=None, **binding):
    """A hosted service for one instance of `kind` (not yet started) over `store`; yields its URL. `attach`,
    when given, is called with the service's surface first (an operator's exporter, say)."""
    s = surface(
        installed_of(BUNDLES[kind]), bindings=bindings_for(kind, instance, **binding), store=store
    )
    if attach is not None:
        attach(s)
    port = sdk.free_port()
    url = f"http://127.0.0.1:{port}{sdk.PATH}"
    app = hosted_app(Service(s, instance, kind), hook_for(url), url, ISSUER)
    with sdk.background_http(app, port):
        yield url


# ---- the spies --------------------------------------------------------------------------------------

WRITES = {"hash-object", "mktree", "commit-tree", "update-ref", "tag", "symbolic-ref", "mktag"}
ALLOWED = {Step.land.__code__, admission.admit.__code__}


class Spy:
    """Every write entry's caller, every git invocation that writes, every file written in the checkout."""

    def __init__(self, monkeypatch, checkout: Path):
        self.checkout = checkout.resolve()
        self.local = threading.local()
        self.count = itertools.count()
        self.entries: list[tuple[str, object]] = []
        self.events: list[tuple[str, str, tuple]] = []  # (context, what, detail)
        for name in ("replace", "replace_whole"):
            self._entry(monkeypatch, name)
        original_keep = GitStore.keep_trial

        def keep_trial(store, *a, **kw):
            with self.inside("keep_trial"):
                return original_keep(store, *a, **kw)

        monkeypatch.setattr(GitStore, "keep_trial", keep_trial)
        original_raw = Repository.raw

        def raw(repo, *args, **kw):
            done = original_raw(repo, *args, **kw)
            if args and args[0] in WRITES and (args[0] != "hash-object" or "-w" in args):
                body = kw.get("input") or b""
                self.events.append((self.context(), args[0], (*args[1:], body.decode())))
            return done

        monkeypatch.setattr(Repository, "raw", raw)
        original_write = Path.write_bytes

        def write_bytes(path, data):
            if self.checkout in path.resolve().parents:
                self.events.append((self.context(), "checkout-write", (str(path),)))
            return original_write(path, data)

        monkeypatch.setattr(Path, "write_bytes", write_bytes)

    def _entry(self, monkeypatch, name):
        original = getattr(GitView, name)

        def entry(view, *a, **kw):
            self.entries.append((name, sys._getframe(1).f_code))
            with self.inside(name):
                return original(view, *a, **kw)

        monkeypatch.setattr(GitView, name, entry)

    @contextmanager
    def inside(self, name):
        held = getattr(self.local, "context", "outside")
        self.local.context = f"{name}#{next(self.count)}"
        try:
            yield
        finally:
            self.local.context = held

    def context(self) -> str:
        return getattr(self.local, "context", "outside")

    def check(self) -> None:
        """R-3 over everything recorded."""
        assert self.entries and {c for _, c in self.entries} <= ALLOWED, self.entries
        moved_in: set[str] = set()
        for context, what, detail in self.events:
            assert context != "outside", (what, detail)  # every write inside a write entry
            if context.startswith("keep_trial"):
                assert what == "hash-object" or (
                    what == "update-ref" and detail[0].startswith(git.TRIALS_REF)
                ), (what, detail)
                continue
            if (
                what == "update-ref"
                and "--stdin" in detail
                and f"update {git.STATE_REF} " in detail[-1]
            ):
                moved_in.add(context)
            if what == "checkout-write" or (what == "update-ref" and git.CHECKOUT_REF in detail):
                assert context in moved_in, (what, detail)  # only after the version ref moved


# ---- the hosted run ---------------------------------------------------------------------------------

SCAT_CALLS = [
    ("t-ana", "surface.start", {"entry": "scat", "justification": "the first state", "seed": "small"}),
    ("t-ana", "act.stub", {"mode": "land", "params": {"name": "concerns/c9.md", "type": "concern"}}),
    ("t-bot", "act.record_edge", {"mode": "land", "params": {"record": "narratives/n1.md", "node": "c9"}}),
    ("t-bo", "act.stub", {"mode": "land", "params": {"name": "concerns/c10.md", "type": "concern"}}),
    ("t-ana", "surface.snapshot", {"name": "after-stubs", "justification": "a point to return to"}),
    ("t-ana", "act.set_status", {"mode": "land", "signature": "Ana signs", "params": {"record": "concerns/c1.md", "to": "draft"}}),
    ("t-bot", "act.stub", {"mode": "trial", "params": {"name": "concerns/c11.md", "type": "concern"}}),
    ("t-ana", "surface.state", {}),
    ("t-bo", "surface.trajectory", {}),
]  # fmt: skip


def test_R3_hosted_every_write_on_the_git_store_goes_through_its_write_entries(
    tmp_path, monkeypatch
):
    checkout = tmp_path / "local-form"
    store = GitStore(tmp_path / "repos", checkout=checkout)
    spy = Spy(monkeypatch, checkout)
    outcomes = []
    with hosted("scat", store, "scat-hosted") as url:
        for token, name, args in SCAT_CALLS:
            outcomes.append((name, sdk.client(url, token).call(name, args)))
    landed = [n for n, got in outcomes if got["outcome"] == "result" and n.startswith("act.")]
    assert len(landed) >= 3, outcomes
    assert {n for n, got in outcomes if got["outcome"] == "result"} >= {
        "surface.start",
        "surface.snapshot",
        "surface.state",
    }
    spy.check()
    assert any(c == admission.admit.__code__ for _, c in spy.entries)  # start and snapshot
    assert any(c == Step.land.__code__ for _, c in spy.entries)
    assert any(w == "checkout-write" for _, w, _ in spy.events)  # the local form was kept


def test_R3_hosted_a_refused_call_and_a_read_write_nothing(tmp_path, monkeypatch):
    checkout = tmp_path / "local-form"
    store = GitStore(tmp_path / "repos", checkout=checkout)
    with hosted("scat", store, "scat-quiet") as url:
        sdk.client(url, "t-ana").call("surface.start", SCAT_CALLS[0][2])
        spy = Spy(monkeypatch, checkout)
        refused = sdk.client(url, "t-bot").call(
            "act.set_status",
            {
                "mode": "land",
                "signature": "Bot",
                "params": {"record": "narratives/n1.md", "to": "done"},
            },
        )
        for name in ("surface.state", "surface.trajectory", "surface.findings", "surface.whoami"):
            assert sdk.client(url, "t-bo").call(name, {})["outcome"] == "result", name
    assert refused["outcome"] != "result"
    assert spy.entries == [] and spy.events == []


# ---- R-18: separate client processes share no store -------------------------------------------------

CLIENT = """
import json, sys
from byoo_surface.mcp import sdk
url, token, name, args = sys.argv[1], sys.argv[2], sys.argv[3], json.loads(sys.argv[4])
print(json.dumps(sdk.client(url, token).call(name, args), sort_keys=True))
"""


def client_process(url: str, token: str, name: str, args: dict, cwd: Path) -> dict:
    env = {k: v for k, v in os.environ.items() if not k.startswith("BYOO_")}
    done = subprocess.run(
        [sys.executable, "-c", CLIENT, url, token, name, json.dumps(args)],
        capture_output=True,
        text=True,
        cwd=cwd,
        env=env,
        timeout=120,
        check=False,
    )
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def test_R18_hosted_clients_in_separate_processes_share_no_store(tmp_path):
    store_root = tmp_path / "service" / "repos"
    elsewhere = tmp_path / "client"
    elsewhere.mkdir()
    store = GitStore(store_root)
    with hosted("ant", store, "ant-hosted") as url:
        start = {"entry": "ant", "justification": "the first state", "seed": "hotel-keys"}
        assert sdk.client(url, "t-ana").call("surface.start", start)["outcome"] == "result"
        fob = "https://w3id.org/ant/cases/hotel-keys/actant/fob"
        edit = {"mode": "land", "params": {"name": fob, "fields": {"label": ["A brass fob"]}}}
        args = [url, "t-bot", "act.edit_record", json.dumps(edit)]
        assert not any(str(store_root) in a for a in args)
        assert not any(str(store_root) in v for v in os.environ.values())
        theirs = client_process(url, "t-bot", "act.edit_record", edit, elsewhere)
        assert theirs["outcome"] == "result", theirs
        mine = sdk.client(url, "t-ana").call("surface.state", {})
        again = client_process(url, "t-bo", "surface.state", {}, elsewhere)
    assert (
        mine == again
    )  # two sessions, one in another process: one state, through the service only
    assert mine["value"]["version"] == theirs["value"]["version"]
    assert mine["value"]["records"][fob]["fields"]["label"] == ["A brass fob"]
    assert not list(elsewhere.iterdir())  # the client process kept nothing of the store


# ---- R-18: no hosted test reads the store through the file system ----------------------------------

STORE_READS = (
    ".tree(",
    "state_files(",
    "checkout_files(",
    ".head(",
    "read_vault(",
    "read_bytes(",
    "read_text(",
    "rglob(",
    "os.walk(",
    "open(",
    "iterdir(",
)
"""What a test would call to read a store through the file system. (The export's product folder is not the
store; a hosted test reads a product only through a helper named `product_...`.)"""


def hosted_tests() -> list[tuple[str, str, str]]:
    """(module, function, source) of every hosted test of `tests/surface`: each test function whose name says
    `hosted`, and every function of the hosted modules."""
    whole = {"test_hosted_git.py", "test_cli_remote.py"}
    out = []
    for path in sorted(HERE.glob("test_*.py")):
        text = path.read_text()
        for node in ast.parse(text).body:
            if not isinstance(node, ast.FunctionDef):
                continue
            if path.name in whole or "hosted" in node.name:
                out.append((path.name, node.name, ast.get_source_segment(text, node) or ""))
    return out


def test_R18_no_hosted_test_reads_the_store_through_the_file_system():
    found = hosted_tests()
    assert len(found) >= 10
    checked = {"test_R18_no_hosted_test_reads_the_store_through_the_file_system", "hosted_tests"}
    for module, name, source in found:
        if name in checked:
            continue
        if name == "test_R18_hosted_clients_in_separate_processes_share_no_store":
            source = source.replace(
                "elsewhere.iterdir()", ""
            )  # the client's own folder, not the store
        hits = [r for r in STORE_READS if r in source]
        assert not hits, (module, name, hits)


@pytest.mark.parametrize("fake", ["store.tree(i, store.head(i)).state_files()", "p.read_bytes()"])
def test_R18_the_grep_finds_a_store_read_in_a_hosted_test(fake):
    assert any(r in fake for r in STORE_READS)

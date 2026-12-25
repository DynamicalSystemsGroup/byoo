"""F-14 hosted: the readiness route (`sdk.READY_PATH`), outside the MCP authorisation, revealing nothing.

GET and HEAD answer 200 with an empty body while the store answers for the instance, and 503 with an empty
body when it does not (the store's root gone, the started instance gone, the store raising). The answer is
the same with no token, a bad token and a good one, and with any Host: no version, no pairing, no path, no
identity, and no header but the length and the date. Asking writes nothing to the store.
"""

from __future__ import annotations

import hashlib
import shutil
from pathlib import Path

import httpx
import pytest
from byoo_surface.layer import operations
from byoo_surface.mcp import sdk
from byoo_surface.mcp.identity import Verified
from byoo_surface.mcp.server import Service, hosted_app
from byoo_surface.stores.git import GitStore
from surface_kit import ANA, ISSUER, bindings_for, kind_installed, surface

INSTANCE = "crates-1"


def _git_surface(root: Path):
    s = surface(
        kind_installed("crates"), bindings=bindings_for("crates", INSTANCE), store=GitStore(root)
    )
    operations.start(s.session(ANA, INSTANCE), "crates", "the first state", "two")
    return s


def _memory_surface():
    s = surface(kind_installed("crates"), bindings=bindings_for("crates", INSTANCE))
    operations.start(s.session(ANA, INSTANCE), "crates", "the first state", "two")
    return s


class Served:
    def __init__(self, s):
        self.port = sdk.free_port()
        self.base = f"http://127.0.0.1:{self.port}"
        self.url = self.base + sdk.PATH

        def hook(t: str):
            return Verified(ANA, self.url) if t == "t-ana" else None

        self._served = sdk.background_http(
            hosted_app(Service(s, INSTANCE), hook, self.url, ISSUER), self.port
        )

    def __enter__(self):
        self._served.__enter__()
        return self

    def __exit__(self, *exc):
        return self._served.__exit__(*exc)

    def ask(self, method="GET", token=None, headers=None):
        h = dict(headers or {})
        if token is not None:
            h["Authorization"] = f"Bearer {token}"
        return httpx.request(method, self.base + sdk.READY_PATH, headers=h, timeout=10)


def _files(root: Path) -> dict[str, str]:
    return {
        str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(root.rglob("*"))
        if p.is_file()
    }


def test_F14_readiness_answers_200_with_an_empty_body_and_takes_no_token(tmp_path):
    with Served(_git_surface(tmp_path / "store")) as h:
        got = h.ask()
        head = h.ask("HEAD")
    assert got.status_code == 200 and got.content == b""
    assert head.status_code == 200 and head.content == b""


def test_F14_readiness_is_the_same_with_no_token_a_bad_token_and_a_good_one():
    with Served(_memory_surface()) as h:
        answers = [h.ask(token=t) for t in (None, "t-nobody", "t-ana")]
        assert h.ask(token="t-ana", headers={"Host": "rebound.example.test"}).content == b""
        mcp = httpx.post(h.url, json={}, timeout=10)
    assert {(a.status_code, a.content) for a in answers} == {(200, b"")}
    assert mcp.status_code == 401  # the MCP route stays behind the authorisation


def test_F14_readiness_reveals_nothing_in_its_body_or_headers(tmp_path):
    root = tmp_path / "store"
    with Served(_git_surface(root)) as h:
        got = h.ask(token="t-ana")
    assert got.content == b""
    assert set(got.headers) <= {"content-length", "date"}, dict(got.headers)
    shown = " ".join(got.headers.values()).lower()
    for secret in ("crates", INSTANCE, str(root).lower(), "ana", "uvicorn", "python", "0.0.0"):
        assert secret.lower() not in shown


def test_F14_readiness_is_503_when_the_store_s_root_is_gone(tmp_path):
    root = tmp_path / "store"
    with Served(_git_surface(root)) as h:
        assert h.ask().status_code == 200
        shutil.rmtree(root)
        got = h.ask()
        head = h.ask("HEAD")
    assert got.status_code == 503 and got.content == b""
    assert head.status_code == 503


def test_F14_readiness_is_503_when_the_started_instance_is_gone(tmp_path):
    root = tmp_path / "store"
    s = _git_surface(root)
    with Served(s) as h:
        for repo in root.glob("*.git"):
            shutil.rmtree(repo)
        got = h.ask()
    assert got.status_code == 503 and got.content == b""


def test_F14_readiness_is_503_when_the_store_raises(monkeypatch):
    s = _memory_surface()
    with Served(s) as h:

        def broken(_instance):
            raise OSError("the volume is gone")

        monkeypatch.setattr(s.store, "settings", broken)
        got = h.ask()
    assert got.status_code == 503 and got.content == b""


def test_F14_readiness_is_503_when_a_started_instance_reads_as_never_started(monkeypatch):
    s = _memory_surface()
    with Served(s) as h:
        assert h.ask().status_code == 200
        monkeypatch.setattr(s.store, "settings", lambda _instance: None)
        got = h.ask()
    assert got.status_code == 503 and got.content == b""


def test_F14_readiness_writes_nothing_to_the_store(tmp_path):
    root = tmp_path / "store"
    s = _git_surface(root)
    before = _files(root)
    with Served(s) as h:
        for _ in range(10):
            assert h.ask().status_code == 200
            assert h.ask("HEAD").status_code == 200
    assert _files(root) == before


@pytest.mark.parametrize("method", ["POST", "PUT", "DELETE"])
def test_F14_readiness_answers_only_get_and_head(method):
    with Served(_memory_surface()) as h:
        assert h.ask(method).status_code == 405


def test_F14_readiness_never_calls_the_token_hook_even_when_a_token_is_sent():
    calls = []
    s = _memory_surface()
    port = sdk.free_port()
    url = f"http://127.0.0.1:{port}{sdk.PATH}"

    def spy(t: str):
        calls.append(t)
        return Verified(ANA, url) if t == "t-ana" else None

    with sdk.background_http(hosted_app(Service(s, INSTANCE), spy, url, ISSUER), port) as base:
        for token in ("t-ana", "t-nobody"):
            got = httpx.get(
                base + sdk.READY_PATH, headers={"Authorization": f"Bearer {token}"}, timeout=10
            )
            assert got.status_code == 200 and got.content == b""
        assert calls == []
        body = {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
        httpx.post(url, json=body, headers={"Authorization": "Bearer t-ana"}, timeout=10)
    assert calls == ["t-ana"]  # the MCP route still reads its token

"""The verifier's own review, kept as tests: what the first review of the identity slice found.

The fetch connects to the host and the port the URL parser read, an IPv6 literal included; a token over the
size bound is refused before anything of it is parsed; one fetch in any refresh gap whatever its outcome, a
provider that is down included; the client is `azp`, else `client_id`; and a token hook gives a claim or
None, never a raise, even when a fetch cannot start its thread.
"""

import socket
import threading
import time

import pytest
from byoo_surface.mcp import oidc
from test_oidc import AUDIENCE, ISSUER, RSA_KEY, Clock, Provider, public_jwk, token, verifier


@pytest.mark.parametrize(
    "url,connected",
    [
        ("http://[::1]/jwks", ("::1", 80)),
        ("http://[::1]:8080/jwks", ("::1", 8080)),
        ("https://[2001:db8::1]/jwks", ("2001:db8::1", 443)),
        ("https://[2001:db8::1]:8443/jwks", ("2001:db8::1", 8443)),
        ("http://127.0.0.1:9/jwks", ("127.0.0.1", 9)),
        ("http://0177.0.0.1:9/jwks", ("127.0.0.1", 9)),
        ("http://localhost/jwks", ("localhost", 80)),
        ("https://id.operator-domain.net/jwks", ("id.operator-domain.net", 443)),
        ("https://id.operator-domain.net:8443/jwks", ("id.operator-domain.net", 8443)),
        ("http://127.0.0.1:0/jwks", ("127.0.0.1", 0)),
        ("https://id.operator-domain.net:0/jwks", ("id.operator-domain.net", 0)),
        ("http://[::1]:0/jwks", ("::1", 0)),
        ("http://0177.0.0.1:0/jwks", ("127.0.0.1", 0)),
    ],
)
def test_U13_the_fetch_connects_to_the_host_and_port_the_url_parser_read(
    url, connected, monkeypatch
):
    seen = []

    def refusing(address, *_a, **_kw):
        seen.append(address)
        raise ConnectionRefusedError("no connection in a test")

    monkeypatch.setattr(socket, "create_connection", refusing)
    with pytest.raises(OSError):
        oidc.fetch_json(url)
    assert seen == [connected]


def test_U13_a_token_over_the_size_bound_is_refused_before_anything_of_it_is_parsed(monkeypatch):
    parsed = []
    real = oidc.jwt.get_unverified_header

    def counting(text):
        parsed.append(len(text))
        return real(text)

    monkeypatch.setattr(oidc.jwt, "get_unverified_header", counting)
    v, _provider = verifier()
    assert v(token()) is not None and len(parsed) == 1
    parsed.clear()
    assert v(token() + "A" * oidc.MAX_TOKEN) is None
    assert parsed == []


def test_U13_a_provider_that_is_down_is_asked_once_in_a_gap_not_once_per_token():
    provider = Provider(public_jwk(RSA_KEY, "k1"))
    provider.down = True
    clock = Clock()
    v, _ = verifier(provider, clock)
    for i in range(20):
        assert v(token(kid=f"unknown-{i}")) is None
    assert len(provider.fetched) == 1
    clock.now += oidc.REFETCH_GAP + 1
    for i in range(20):
        assert v(token(kid=f"unknown-{i}")) is None
    assert len(provider.fetched) == 2


@pytest.mark.parametrize(
    "claims,client",
    [
        ({"azp": "A", "client_id": "C"}, "A"),
        ({"azp": None, "client_id": "C"}, "C"),
        ({"azp": "", "client_id": "C"}, "C"),
        ({"azp": "A", "client_id": None}, "A"),
        ({"azp": None, "client_id": None}, None),
    ],
)
def test_U13_the_client_is_azp_else_client_id(claims, client):
    v, _ = verifier()
    got = v(token(**claims))
    assert got is not None and got.claim.client == client


def _fails_to_start(monkeypatch, exc, which):
    """Thread (or Timer) starts raise `exc`: `which` is "thread" (the plain threads), "timer" (the watchdog's)."""
    real = threading.Thread.start

    def start(self, *args, **kwargs):
        if isinstance(self, threading.Timer) == (which == "timer"):
            raise exc("injected")
        return real(self, *args, **kwargs)

    monkeypatch.setattr(threading.Thread, "start", start)


def _called(hook, text):
    try:
        return hook(text), None
    except (RuntimeError, MemoryError) as exc:
        return None, exc


def _fetch_threads_gone():
    for _ in range(100):
        if not [t for t in threading.enumerate() if t.name.startswith("byoo-surface-fetch")]:
            return True
        time.sleep(0.02)
    return False


@pytest.mark.parametrize("exc", [RuntimeError, MemoryError])
@pytest.mark.parametrize("site", ["thread", "timer"])
def test_U13_a_fetch_that_cannot_start_a_thread_or_its_watchdog_refuses_the_token_and_never_raises(
    exc, site, monkeypatch
):
    v = oidc.Verifier(ISSUER, AUDIENCE, "http://127.0.0.1:9/jwks", clock=Clock())
    _fails_to_start(monkeypatch, exc, site)
    got, raised = _called(v, token())
    assert raised is None, repr(raised)
    assert got is None
    assert _fetch_threads_gone() and not v.keys._lock.locked()


@pytest.mark.parametrize("exc", [RuntimeError, MemoryError])
def test_U13_a_refresh_that_cannot_start_its_thread_still_verifies_with_the_key_held(
    exc, monkeypatch
):
    clock = Clock()
    v, _ = verifier(Provider(public_jwk(RSA_KEY, "k1")), clock)
    assert v(token()) is not None
    clock.now += oidc.KEY_SET_TTL + 1
    _fails_to_start(monkeypatch, exc, "thread")
    got, raised = _called(v, token())
    assert raised is None, repr(raised)
    assert got is not None
    assert not v.keys._lock.locked()


def _recording(monkeypatch):
    made = []

    def connection(kind):
        class Refusing:
            def __init__(self, host, port=None, **_kw):
                made.append((kind, host, port))
                self.sock = None

            def connect(self):
                raise OSError("no connection in a test")

            def close(self):
                pass

        return Refusing

    monkeypatch.setattr(oidc.http.client, "HTTPSConnection", connection("tls"))
    monkeypatch.setattr(oidc.http.client, "HTTPConnection", connection("plain"))
    return made


@pytest.mark.parametrize(
    "url,made",
    [
        ("HTTPS://id.operator-domain.net/k", ("tls", "id.operator-domain.net", 443)),
        ("Https://id.operator-domain.net:8443/k", ("tls", "id.operator-domain.net", 8443)),
        ("HTTP://127.0.0.1:9/k", ("plain", "127.0.0.1", 9)),
        ("hTTp://localhost/k", ("plain", "localhost", 80)),
        ("https://id.operator-domain.net/k", ("tls", "id.operator-domain.net", 443)),
    ],
)
def test_U13_the_scheme_is_read_in_any_case_and_chooses_the_connection(url, made, monkeypatch):
    seen = _recording(monkeypatch)
    with pytest.raises(OSError):
        oidc.fetch_json(url)
    assert seen == [made]


@pytest.mark.parametrize(
    "url", ["HTTP://id.operator-domain.net/k", "Http://10.0.0.7:9/k", "ftp://127.0.0.1/k"]
)
def test_U13_a_plain_or_other_scheme_beyond_the_local_machine_is_never_connected(url, monkeypatch):
    seen = _recording(monkeypatch)
    with pytest.raises(ValueError):
        oidc.fetch_json(url)
    assert seen == []

"""The verifier's own review, kept as tests: what the first review of the identity slice found.

The fetch connects to the host and the port the URL parser read, an IPv6 literal included; a token over the
size bound is refused before anything of it is parsed; one fetch in any refresh gap whatever its outcome, a
provider that is down included; the client is `azp`, else `client_id`; and a token hook gives a claim or
None, never a raise, even when a fetch cannot start its thread.
"""

import socket
import threading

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


def _no_thread(*_a, **_kw):
    raise RuntimeError("can't start new thread")


def test_U13_a_fetch_that_cannot_start_its_thread_refuses_the_token_and_never_raises(monkeypatch):
    v = oidc.Verifier(ISSUER, AUDIENCE, "http://127.0.0.1:9/jwks", clock=Clock())
    monkeypatch.setattr(threading.Thread, "start", _no_thread)
    raised, got = None, "unset"
    try:
        got = v(token())
    except Exception as exc:  # noqa: BLE001 (the point: nothing may come out of a token hook)
        raised = exc
    assert raised is None, repr(raised)
    assert got is None


def test_U13_a_refresh_that_cannot_start_its_thread_still_verifies_with_the_key_held(monkeypatch):
    clock = Clock()
    v, _ = verifier(Provider(public_jwk(RSA_KEY, "k1")), clock)
    assert v(token()) is not None
    clock.now += oidc.KEY_SET_TTL + 1
    monkeypatch.setattr(threading.Thread, "start", _no_thread)
    raised, got = None, None
    try:
        got = v(token())
    except Exception as exc:  # noqa: BLE001 (the point: nothing may come out of a token hook)
        raised = exc
    assert raised is None, repr(raised)
    assert got is not None

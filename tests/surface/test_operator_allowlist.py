"""The sixth review of the hosted entry point, kept as tests: allow-list logging and what it replaced.

A record of the service's own loggers is a fixed template; a record of any other logger is written as its
logger, level, a fixed event code and its exception's class names, never its message, arguments or
traceback, unless the operator sets the full log detail (on a loopback resource only, announced at start).
The JWT-shape scan is a second barrier, in linear time. The rest: one reading of a Host or Origin port, a
repeated Host or Origin refused, an internationalised resource served under both its spellings, a fetch
that connects to the host the URL parser read, a bind address the server cannot bind refused before the
start line, and the mutants that survived the review.
"""

from __future__ import annotations

import pytest
from byoo_surface.mcp import oidc
from test_oidc import OTHER_RSA, RSA_KEY, Provider, public_jwk, verifier
from test_oidc import token as signed_token

# ---- (6) an internationalised resource; the fetch connects where the parser points -------------------


def test_U13_the_fetch_connects_to_the_host_the_url_parser_read(monkeypatch):
    asked = []

    class Refusing:
        def __init__(self, host, port=None, **_kw):
            asked.append(host)
            self.sock = None

        def connect(self):
            raise OSError("no connection in a test")

        def close(self):
            pass

    monkeypatch.setattr(oidc.http.client, "HTTPConnection", Refusing)
    with pytest.raises(OSError):
        oidc.fetch_json("http://0177.0.0.1:9/k")
    assert asked == ["127.0.0.1"]


# ---- (8) the survivors -----------------------------------------------------------------------------


def test_U13_a_repeated_key_id_keeps_the_first_key():
    provider = Provider(public_jwk(RSA_KEY, "k1"), public_jwk(OTHER_RSA, "k1"))
    v, _ = verifier(provider)
    assert v(signed_token(key=RSA_KEY)) is not None
    assert v(signed_token(key=OTHER_RSA)) is None


@pytest.mark.parametrize(
    "url,secure",
    [("https:/id.operator-domain.net/k", False), ("https:///h/", False), ("https:\\\\h/k", False),
     ("HTTPS://id.operator-domain.net/k", True), ("HtTp://127.0.0.1/k", True)],
)  # fmt: skip
def test_U13_a_url_the_two_parsers_read_apart_is_never_secure(url, secure):
    assert oidc.secure_url(url) is secure

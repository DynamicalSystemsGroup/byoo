"""R-11 hosted (TS-F3 Q; design 8.1): the built-in verifier of an OpenID Connect provider's access tokens.

Every key pair and key set here is made in the test and served in-process through the verifier's `fetch`; no
provider, no network, no account. The clock of the key cache is given, so the refresh limit and the cache's
age are tested without waiting. Each check of `oidc.Verifier` has its own test, so dropping the check fails
it: the token's lifetime (`exp`, `nbf`, the leeway), the issuer, the audience (a text or a list), the
algorithm allow-list (`none`, HMAC with the public key as its secret, an algorithm outside the list), the
signature and the key it was made with, the key id (missing, unknown, refreshed once, refreshed at most once
per gap), the provider down (no keys: refused; keys held: still verified for a stated time), the subject,
the issuer's namespace for subjects, the size of the token, a critical header, a symmetric key in the set,
and a key the token's header points to (never fetched). Over HTTP: the transport's 401 with its
`WWW-Authenticate` header, and the `Bearer` scheme in any case.
"""

from __future__ import annotations

import base64
import json
import time

import httpx
import jwt
import pytest
from byoo_surface.layer import operations
from byoo_surface.layer.identity import Claim
from byoo_surface.mcp import oidc, sdk
from byoo_surface.mcp.identity import MARKER_CLAIM
from byoo_surface.mcp.server import Service, hosted_app
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec, rsa
from support import budgets
from surface_kit import bindings_for, kind_installed, surface

ISSUER = "https://issuer.example.test"
AUDIENCE = "https://surface.example.test/mcp"
JWKS = "https://issuer.example.test/jwks"

RSA_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
OTHER_RSA = rsa.generate_private_key(public_exponent=65537, key_size=2048)
EC_KEY = ec.generate_private_key(ec.SECP256R1())


def public_jwk(key, kid: str, **extra) -> dict:
    """The public half of `key` as a JWK with id `kid`."""
    if isinstance(key, rsa.RSAPrivateKey):
        got = jwt.algorithms.RSAAlgorithm.to_jwk(key.public_key(), as_dict=True)
    else:
        got = jwt.algorithms.ECAlgorithm.to_jwk(key.public_key(), as_dict=True)
    return {**got, "kid": kid, **extra}


class Provider:
    """An in-process provider: its key set, a fetch that counts, and a switch to make it unreachable."""

    def __init__(self, *jwks: dict):
        self.keys = list(jwks)
        self.fetched: list[str] = []
        self.down = False

    def fetch(self, url: str) -> dict:
        self.fetched.append(url)
        if self.down:
            raise OSError("the provider cannot be reached")
        if url == ISSUER + oidc.DISCOVERY:
            return {"issuer": ISSUER, "jwks_uri": JWKS}
        if url == JWKS:
            return {"keys": list(self.keys)}
        raise OSError(f"not served: {url}")


class Clock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


def claims(**changes) -> dict:
    now = int(time.time())
    out = {"iss": ISSUER, "aud": AUDIENCE, "sub": "ana", "azp": "ana-client", "exp": now + 300}
    out.update(changes)
    return {k: v for k, v in out.items() if v is not None}


def token(key=RSA_KEY, alg="RS256", kid="k1", headers=None, **changes) -> str:
    head = {"kid": kid} if kid is not None else {}
    head.update(headers or {})
    return jwt.encode(claims(**changes), key, algorithm=alg, headers=head)


def verifier(provider=None, clock=None, jwks_url=JWKS):
    provider = provider or Provider(public_jwk(RSA_KEY, "k1"), public_jwk(EC_KEY, "e1"))
    return oidc.Verifier(
        ISSUER, AUDIENCE, jwks_url, fetch=provider.fetch, clock=clock or Clock()
    ), provider


def b64(data: dict | bytes) -> str:
    raw = data if isinstance(data, bytes) else json.dumps(data).encode()
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


# ---- a good token ----------------------------------------------------------------------------------


def test_R11_a_good_token_gives_the_issuer_s_subject_its_client_and_no_mark():
    v, _ = verifier()
    got = v(token())
    assert got is not None
    assert got.claim == Claim(ISSUER, "ana", "ana-client", False)
    assert got.audience == AUDIENCE and isinstance(got.expires, int)
    assert v(token(key=EC_KEY, alg="ES256", kid="e1")).claim.subject == "ana"
    assert v(token(azp=None, client_id="cc")).claim.client == "cc"


def test_R11_the_test_marker_is_carried_only_when_true():
    v, _ = verifier()
    assert v(token(**{MARKER_CLAIM: True})).claim.marked is True
    assert v(token(**{MARKER_CLAIM: "true"})).claim.marked is False


# ---- lifetime --------------------------------------------------------------------------------------


def test_R11_an_expired_token_is_refused():
    v, _ = verifier()
    assert oidc.LEEWAY <= 60
    assert v(token(exp=int(time.time()) - 120)) is None
    assert v(token(exp=int(time.time()) - 5)) is not None  # within the leeway


def test_R11_a_token_not_yet_valid_is_refused():
    v, _ = verifier()
    assert v(token(nbf=int(time.time()) + 120)) is None
    assert v(token(nbf=int(time.time()) - 5)) is not None


def test_R11_a_token_with_no_expiry_is_refused():
    v, _ = verifier()
    assert v(token(exp=None)) is None


# ---- issuer and audience ---------------------------------------------------------------------------


def test_R11_a_token_of_another_issuer_is_refused():
    v, _ = verifier()
    assert v(token(iss="https://other.example.test")) is None
    assert v(token(iss=ISSUER + "/")) is None
    assert v(token(iss=None)) is None


def test_R11_a_token_for_another_audience_is_refused():
    v, _ = verifier()
    assert v(token(aud="https://elsewhere.example.test/mcp")) is None
    assert v(token(aud=None)) is None


def test_R11_an_audience_list_is_accepted_only_when_it_holds_the_resource():
    v, _ = verifier()
    assert v(token(aud=["https://elsewhere.example.test/mcp", AUDIENCE])).audience == AUDIENCE
    assert v(token(aud=["https://elsewhere.example.test/mcp", "x"])) is None


# ---- algorithms ------------------------------------------------------------------------------------


def test_R11_alg_none_is_refused():
    v, _ = verifier()
    unsigned = f"{b64({'alg': 'none', 'kid': 'k1', 'typ': 'JWT'})}.{b64(claims())}."
    assert v(unsigned) is None
    assert v(unsigned + "x") is None


def test_R11_hs256_signed_with_the_public_key_as_secret_is_refused():
    v, _ = verifier()
    pem = RSA_KEY.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
    )
    head = b64({"alg": "HS256", "kid": "k1", "typ": "JWT"})
    body = b64(claims())
    import hashlib
    import hmac

    mac = hmac.new(pem, f"{head}.{body}".encode(), hashlib.sha256).digest()
    forged = f"{head}.{body}.{b64(mac)}"
    assert v(forged) is None


def test_R11_an_algorithm_outside_the_allow_list_is_refused():
    v, _ = verifier()
    assert "RS512" not in oidc.ALGORITHMS
    assert v(token(alg="RS512")) is None
    assert v(token(alg="PS256")) is None


def test_R11_a_key_stating_another_algorithm_or_of_another_family_is_refused():
    p = Provider(
        public_jwk(RSA_KEY, "k1", alg="RS256"),
        public_jwk(EC_KEY, "e1"),
        public_jwk(OTHER_RSA, "r-says-es", alg="ES256"),
    )
    v, _ = verifier(p)
    # a key of another family than the token's algorithm (PyJWT's key typing refuses it too)
    assert v(token(key=RSA_KEY, alg="RS256", kid="e1")) is None
    assert v(token(key=EC_KEY, alg="ES256", kid="k1")) is None
    # an RSA key that states ES256 is not taken into the set
    assert v(token(key=OTHER_RSA, alg="RS256", kid="r-says-es")) is None
    assert "r-says-es" not in oidc._keys_of({"keys": p.keys})


# ---- signature and keys ----------------------------------------------------------------------------


def test_R11_a_token_signed_by_another_key_is_refused():
    v, _ = verifier()
    assert v(token(key=OTHER_RSA)) is None
    good = token()
    head, _body, sig = good.split(".")
    tampered = f"{head}.{b64(claims(sub='bo'))}.{sig}"
    assert v(tampered) is None


def test_R11_a_token_with_no_key_id_is_refused():
    v, _ = verifier(Provider(public_jwk(RSA_KEY, "k1")))
    assert v(token()) is not None  # the set is held
    assert v(token(kid=None)) is None  # made with the one key the set holds, and still refused
    assert v(token(kid="")) is None


def test_R11_an_unknown_key_id_refreshes_once_then_takes_the_new_key():
    p = Provider(public_jwk(RSA_KEY, "k1"))
    clock = Clock()
    v, _ = verifier(p, clock)
    assert v(token()) is not None and len(p.fetched) == 1
    p.keys.append(public_jwk(OTHER_RSA, "k2"))  # the provider rotates in a new key
    clock.now += 61
    assert v(token(key=OTHER_RSA, kid="k2")) is not None
    assert len(p.fetched) == 2


def test_R11_an_unknown_key_id_absent_after_the_refresh_is_refused():
    p = Provider(public_jwk(RSA_KEY, "k1"))
    clock = Clock()
    v, _ = verifier(p, clock)
    assert v(token()) is not None
    clock.now += 61
    assert v(token(key=OTHER_RSA, kid="k9")) is None
    assert len(p.fetched) == 2


def test_R11_a_flood_of_unknown_key_ids_fetches_at_most_once_per_gap():
    p = Provider(public_jwk(RSA_KEY, "k1"))
    clock = Clock()
    v, _ = verifier(p, clock)
    assert v(token()) is not None
    clock.now += 61
    for i in range(200):
        assert v(token(key=OTHER_RSA, kid=f"made-up-{i}")) is None
        clock.now += 0.1  # 20 s in all: inside one gap
    assert len(p.fetched) == 2
    clock.now += 60
    assert v(token(key=OTHER_RSA, kid="made-up-x")) is None
    assert len(p.fetched) == 3
    assert v(token()) is not None  # the known key still verifies, with no fetch
    assert len(p.fetched) == 3


def test_R11_the_provider_down_with_no_keys_held_refuses_every_token():
    p = Provider(public_jwk(RSA_KEY, "k1"))
    p.down = True
    v, _ = verifier(p)
    assert v(token()) is None


def test_R11_the_key_set_constants_are_the_ruled_ones():
    assert (oidc.KEY_SET_TTL, oidc.KEY_GRACE, oidc.REFETCH_GAP) == (600, 900, 60)
    assert oidc.FETCH_DEADLINE == 5 and oidc.MAX_DOCUMENT == 1024 * 1024


def test_R11_keys_held_still_verify_while_the_provider_is_briefly_down_and_not_beyond():
    p = Provider(public_jwk(RSA_KEY, "k1"))
    clock = Clock()
    v, _ = verifier(p, clock)
    assert v(token()) is not None
    p.down = True
    clock.now += 610  # the set is past its time to live; the refresh behind fails
    assert v(token()) is not None
    v.keys.settle(5)
    assert len(p.fetched) == 2
    clock.now += 600 + 900 - 610 - 1  # one second inside the grace
    assert v(token()) is not None
    clock.now += 2  # past time to live plus grace (1500 s after the last good fetch)
    assert v(token()) is None


def test_R11_a_grace_of_zero_fails_closed_when_the_time_to_live_lapses():
    p = Provider(public_jwk(RSA_KEY, "k1"))
    clock = Clock()
    v = oidc.Verifier(ISSUER, AUDIENCE, JWKS, fetch=p.fetch, clock=clock, grace=0)
    assert v(token()) is not None
    p.down = True
    clock.now += 599
    assert v(token()) is not None
    clock.now += 2
    assert v(token()) is None


def test_R11_a_grace_given_is_honoured():
    p = Provider(public_jwk(RSA_KEY, "k1"))
    clock = Clock()
    v = oidc.Verifier(ISSUER, AUDIENCE, JWKS, fetch=p.fetch, clock=clock, grace=100)
    assert v(token()) is not None
    p.down = True
    clock.now += 699
    assert v(token()) is not None
    clock.now += 2
    assert v(token()) is None
    assert oidc.Verifier(ISSUER, AUDIENCE, JWKS).keys.grace == 900


def test_R11_a_failed_or_malformed_key_set_fetch_never_opens_the_gate():
    for answer in (
        OSError("down"),
        {"keys": "x"},
        {"no": "keys"},
        ["not", "an", "object"],
        {"keys": []},
    ):

        def fetch(_url, answer=answer):
            if isinstance(answer, Exception):
                raise answer
            return answer

        v = oidc.Verifier(ISSUER, AUDIENCE, JWKS, fetch=fetch, clock=Clock())
        assert v(token()) is None, answer
        assert v(token(kid=None)) is None


def test_R11_a_key_for_encryption_is_not_taken():
    p = Provider(public_jwk(RSA_KEY, "k1", use="enc"))
    v, _ = verifier(p)
    assert v(token()) is None
    assert oidc._keys_of({"keys": p.keys}) == {}


def test_R11_a_known_key_verifies_at_once_while_a_slow_fetch_is_running():
    import threading

    release, started = threading.Event(), threading.Event()
    p = Provider(public_jwk(RSA_KEY, "k1"))
    real = p.fetch

    def slow(url):
        if len(p.fetched) >= 1:
            started.set()
            release.wait(10)
        return real(url)

    clock = Clock()
    v = oidc.Verifier(ISSUER, AUDIENCE, JWKS, fetch=slow, clock=clock)
    assert v(token()) is not None  # the set is held
    clock.now += 61  # an unknown key id may start a fetch again
    unknown = threading.Thread(target=v, args=(token(key=OTHER_RSA, kid="k9"),))
    unknown.start()
    assert started.wait(5)
    got = []
    known = threading.Thread(target=lambda: got.append(v(token())))
    known.start()
    known.join(1)
    finished = not known.is_alive()
    release.set()
    unknown.join(10)
    known.join(10)
    assert finished and got and got[0] is not None


def test_R11_an_unknown_key_id_while_a_refresh_is_in_flight_is_refused_at_once():
    import threading

    release, started = threading.Event(), threading.Event()
    p = Provider(public_jwk(RSA_KEY, "k1"), public_jwk(OTHER_RSA, "k2"))
    real = p.fetch

    def hung(url):
        started.set()
        release.wait(10)
        return real(url)

    v = oidc.Verifier(ISSUER, AUDIENCE, JWKS, fetch=hung)
    first = threading.Thread(target=v, args=(token(),))
    first.start()
    assert started.wait(5)
    begun = time.monotonic()
    assert v(token(key=OTHER_RSA, kid="k2")) is None  # refused, not queued behind the fetch
    took = time.monotonic() - begun
    release.set()
    first.join(10)
    assert took < budgets.seconds(0.2), took
    assert len(p.fetched) == 1


def test_R11_a_held_key_past_its_time_to_live_verifies_at_once_while_the_issuer_hangs():
    import threading

    release = threading.Event()
    p = Provider(public_jwk(RSA_KEY, "k1"))
    real = p.fetch

    def fetch(url):
        if p.fetched:
            p.fetched.append(url)
            release.wait(10)
            raise OSError("hung, then gone")
        return real(url)

    clock = Clock()
    v = oidc.Verifier(ISSUER, AUDIENCE, JWKS, fetch=fetch, clock=clock)
    assert v(token()) is not None
    clock.now += 610  # past the time to live, within the grace
    begun = time.monotonic()
    assert v(token()) is not None
    took = time.monotonic() - begun
    release.set()
    v.keys.settle(10)
    assert took < budgets.seconds(0.2), took
    assert len(p.fetched) == 2  # the refresh ran, behind


def test_R11_a_slow_name_lookup_and_connect_then_a_drip_is_still_cut_at_the_deadline(monkeypatch):
    import socket
    import threading

    real = socket.create_connection

    def slow_connect(*args, **kwargs):
        time.sleep(1.5)  # longer than the deadline, before any socket exists
        return real(*args, **kwargs)

    with Stub() as stub:
        monkeypatch.setattr(socket, "create_connection", slow_connect)
        outcome = []

        def go():
            begun = time.monotonic()
            try:
                oidc.fetch_json(stub.base + "/drip-body", deadline=1.0)
                outcome.append(("answered", time.monotonic() - begun))
            except (TimeoutError, OSError, ValueError) as exc:
                outcome.append((type(exc).__name__, time.monotonic() - begun))

        t = threading.Thread(target=go, daemon=True)
        t.start()
        t.join(5)
        assert outcome, "the fetch was still running after 5 s with a 1 s deadline"
        assert outcome[0][0] == "TimeoutError" and outcome[0][1] < 1.5, outcome


@pytest.mark.parametrize("claim", ["exp", "nbf", "iat"])
def test_R11_a_time_claim_that_is_not_a_number_is_refused(claim):
    v, _ = verifier()
    now = int(time.time())
    value = {"exp": now + 300, "nbf": now - 10, "iat": now - 10}[claim]
    assert v(token(**{claim: value})) is not None
    assert v(token(**{claim: str(value)})) is None
    assert v(token(**{claim: True})) is None
    assert v(token(**{claim: [value]})) is None


def test_R11_a_symmetric_key_in_the_set_is_ignored():
    secret = b"a-shared-secret-of-thirty-two-by"
    oct_jwk = {"kty": "oct", "kid": "s1", "k": b64(secret)}
    v, _ = verifier(Provider(oct_jwk, public_jwk(RSA_KEY, "k1")))
    assert v(token(key=secret, alg="HS256", kid="s1")) is None
    assert oidc._keys_of({"keys": [oct_jwk]}) == {}
    assert v(token()) is not None


def test_R11_a_key_the_token_s_header_points_to_is_never_fetched_or_used():
    v, p = verifier()
    attacker = public_jwk(OTHER_RSA, "evil")
    elsewhere = "https://attacker.example.test/jwks"
    forged = token(
        key=OTHER_RSA,
        kid="evil",
        headers={"jku": elsewhere, "x5u": elsewhere, "jwk": attacker},
    )
    assert v(forged) is None
    assert set(p.fetched) <= {JWKS}
    # the same headers on a token made with the provider's own key change nothing
    assert v(token(headers={"jku": elsewhere, "jwk": attacker})) is not None
    assert set(p.fetched) <= {JWKS}


def test_R11_with_no_key_set_url_the_issuer_s_discovery_names_it():
    v, p = verifier(jwks_url=None)
    assert v(token()) is not None
    assert p.fetched == [ISSUER + oidc.DISCOVERY, JWKS]


def test_R11_a_discovery_document_naming_another_issuer_is_refused():
    p = Provider(public_jwk(RSA_KEY, "k1"))
    real = p.fetch
    p.fetch = lambda url: (
        {"issuer": "https://other.example.test", "jwks_uri": JWKS}
        if url.endswith(oidc.DISCOVERY)
        else real(url)
    )
    v = oidc.Verifier(ISSUER, AUDIENCE, None, fetch=p.fetch, clock=Clock())
    assert v(token()) is None


# ---- the subject and its issuer --------------------------------------------------------------------


def test_R11_a_missing_or_empty_subject_is_refused():
    v, _ = verifier()
    assert v(token(sub=None)) is None
    assert v(token(sub="")) is None
    assert v(token(sub=7)) is None


def test_R11_one_issuer_per_service_and_the_same_subject_of_two_issuers_binds_apart():
    other = "https://other.example.test"
    mine, _ = verifier()
    theirs = oidc.Verifier(
        other, AUDIENCE, JWKS, fetch=Provider(public_jwk(RSA_KEY, "k1")).fetch, clock=Clock()
    )
    assert mine(token(iss=other)) is None  # a service trusts its one issuer
    a, b = mine(token()), theirs(token(iss=other))
    assert a.claim.subject == b.claim.subject == "ana"
    assert a.claim != b.claim  # bound on (issuer, subject)
    s = surface(kind_installed("crates"), bindings=bindings_for("crates", "crates-1"))
    operations.start(s.session(_kit_ana(), "crates-1"), "crates", "the first", "two")
    assert s.bindings.bind(a.claim, "crates-1").actor == "Ana"
    from byoo_surface.layer.refusals import Stop

    with pytest.raises(Stop):
        s.bindings.bind(b.claim, "crates-1")


def _kit_ana():
    from surface_kit import ANA

    return ANA


# ---- size and headers ------------------------------------------------------------------------------


def test_R11_a_huge_token_is_refused_before_it_is_parsed():
    p = Provider(public_jwk(RSA_KEY, "k1"))
    v, _ = verifier(p)
    big = token(padding="x" * 100_000)  # well signed, and 100 KB long
    assert len(big) > 100_000
    assert v(big) is None
    assert p.fetched == []  # refused before any key was looked up


def test_R11_a_critical_header_is_refused():
    v, _ = verifier()
    assert v(token(headers={"crit": ["exp-extension"], "exp-extension": 1})) is None
    # an extension PyJWT knows (`b64`, kept true so the payload is as usual): PyJWT accepts the token,
    # and the surface, which implements no extension, refuses it
    head = b64({"alg": "RS256", "kid": "k1", "typ": "JWT", "crit": ["b64"], "b64": True})
    signing = f"{head}.{b64(claims())}".encode()
    signature = jwt.algorithms.RSAAlgorithm(jwt.algorithms.RSAAlgorithm.SHA256).sign(
        signing, RSA_KEY
    )
    known = f"{signing.decode()}.{b64(signature)}"
    assert jwt.decode(known, RSA_KEY.public_key(), algorithms=["RS256"], audience=AUDIENCE)
    assert v(known) is None


def test_R11_garbage_is_refused():
    v, _ = verifier()
    for bad in ("", "a.b", "a.b.c", "....", "Bearer x", "\x00" * 10):
        assert v(bad) is None


# ---- over HTTP -------------------------------------------------------------------------------------


class Served:
    """The hosted form with the built-in verifier, on a free local port."""

    def __init__(self):
        s = surface(kind_installed("crates"), bindings=bindings_for("crates", "crates-1"))
        operations.start(s.session(_kit_ana(), "crates-1"), "crates", "the first", "two")
        self.port = sdk.free_port()
        self.url = f"http://127.0.0.1:{self.port}{sdk.PATH}"
        self.provider = Provider(public_jwk(RSA_KEY, "k1"))
        hook = oidc.Verifier(ISSUER, self.url, JWKS, fetch=self.provider.fetch)
        self._served = sdk.background_http(
            hosted_app(Service(s, "crates-1"), hook, self.url, ISSUER), self.port
        )

    def __enter__(self):
        self._served.__enter__()
        return self

    def __exit__(self, *exc):
        return self._served.__exit__(*exc)

    def post(self, authorization: str | None):
        body = {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
        headers = {"Accept": "application/json, text/event-stream"}
        if authorization is not None:
            headers["Authorization"] = authorization
        return httpx.post(self.url, json=body, headers=headers, timeout=10)


def test_R11_hosted_no_token_or_a_bad_token_is_a_401_naming_the_resource_metadata():
    with Served() as h:
        good = token(aud=h.url)
        for auth in (
            None,
            "Bearer",
            "Bearer not-a-token",
            f"Bearer {token(aud=h.url, key=OTHER_RSA)}",
        ):
            got = h.post(auth)
            assert got.status_code == 401, auth
            challenge = got.headers["www-authenticate"]
            assert challenge.startswith("Bearer ") and "resource_metadata=" in challenge
            assert "oauth-protected-resource" in challenge
        assert h.post(f"Bearer {good}").status_code == 200


def test_R11_hosted_the_bearer_scheme_is_read_in_any_case():
    with Served() as h:
        good = token(aud=h.url)
        assert h.post(f"bearer {good}").status_code == 200
        assert h.post(f"BEARER {good}").status_code == 200


def test_R11_hosted_a_whoami_with_a_verified_token_is_the_bound_identity():
    import anyio

    with Served() as h:

        async def go():
            async with sdk.http_client(h.url, token(aud=h.url)) as c:
                return await c.call_tool("surface.whoami", {})

        got = anyio.run(go)
    assert got.structured["value"]["actor"] == "Ana"


# ---- the fetch itself: deadline, redirects, size (a stub provider on a local port) -------------------


class Stub:
    """A local HTTP provider whose answers are scripted per path; records every path asked for."""

    def __init__(self):
        import http.server
        import threading

        self.asked: list[str] = []
        self.stop = threading.Event()
        self.dropped = threading.Event()  # the client went away mid-answer
        stub = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                stub.asked.append(self.path)
                try:
                    stub.answer(self)
                except OSError:
                    stub.dropped.set()

        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.daemon_threads = True
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)

    def answer(self, h):
        body = b""
        if h.path == "/jwks":
            body = json.dumps({"keys": []}).encode()
        elif h.path == "/big":
            body = b'{"keys": [], "pad": "' + b"x" * oidc.MAX_DOCUMENT + b'"}'
        elif h.path == "/moved":
            h.send_response(302)
            h.send_header("Location", "/target")
            h.send_header("Content-Length", "0")
            h.end_headers()
            return
        elif h.path == "/missing":
            h.send_response(404)
            h.send_header("Content-Length", "0")
            h.end_headers()
            return
        elif h.path in ("/drip-body", "/drip-head"):
            h.wfile.write(b"HTTP/1.1 200 OK\r\n")
            if h.path == "/drip-body":
                h.wfile.write(b"Content-Length: 100000\r\n\r\n{")
            h.wfile.flush()
            while not self.stop.is_set():
                h.wfile.write(b" " if h.path == "/drip-body" else b"X")
                h.wfile.flush()
                self.stop.wait(0.2)
            return
        h.send_response(200)
        h.send_header("Content-Type", "application/json")
        h.send_header("Content-Length", str(len(body)))
        h.end_headers()
        h.wfile.write(body)

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *exc):
        self.stop.set()
        self.server.shutdown()
        self.server.server_close()


def test_R11_a_fetch_answers_the_key_set_document():
    with Stub() as stub:
        assert oidc.fetch_json(stub.base + "/jwks") == {"keys": []}


@pytest.mark.parametrize("path", ["/drip-body", "/drip-head"])
def test_R11_a_fetch_that_drips_is_cut_at_its_overall_deadline(path):
    import threading

    with Stub() as stub:
        outcome = []

        def go():
            started = time.monotonic()
            try:
                oidc.fetch_json(stub.base + path, deadline=1.0)
                outcome.append(("answered", time.monotonic() - started))
            except (TimeoutError, OSError, ValueError) as exc:
                outcome.append((type(exc).__name__, time.monotonic() - started))

        t = threading.Thread(target=go, daemon=True)
        t.start()
        t.join(budgets.seconds(2 * (1.0 + 1.5)))  # a watchdog at twice the bound below
        assert outcome, "the fetch was still running at twice its bound, with a 1 s deadline"
        assert outcome[0][0] == "TimeoutError" and outcome[0][1] < 1.0 + budgets.seconds(1.5), (
            outcome
        )
        # and the fetch itself stopped: the provider sees the connection go within a second or so
        assert stub.dropped.wait(2), "the abandoned fetch kept reading"


def test_R11_a_fetch_follows_no_redirect():
    with Stub() as stub:
        with pytest.raises(ValueError, match="answered 30"):
            oidc.fetch_json(stub.base + "/moved")
        time.sleep(0.2)
    assert "/target" not in stub.asked and "/moved" in stub.asked


def test_R11_a_fetch_refuses_a_document_over_the_size_cap_and_an_error_status():
    with Stub() as stub:
        with pytest.raises(ValueError):
            oidc.fetch_json(stub.base + "/big")
        with pytest.raises(ValueError, match="answered 404"):
            oidc.fetch_json(stub.base + "/missing")


def test_R11_a_fetch_refuses_a_plain_http_url_off_the_local_host():
    with pytest.raises(ValueError):
        oidc.fetch_json("http://issuer.example.test/jwks")


def test_R11_sixteen_threads_past_the_gap_check_at_once_start_exactly_one_fetch():
    import threading

    barrier = threading.Barrier(16)

    class AtTheGap(oidc.KeySet):
        @property
        def _tried(self):
            got = self.__dict__.get("_tried")
            if got is None:
                try:
                    barrier.wait(1)  # every thread that reaches the gap check reaches it together
                except threading.BrokenBarrierError:
                    pass
            return got  # what this thread read at the check, before any other went on

        @_tried.setter
        def _tried(self, value):
            self.__dict__["_tried"] = value

    p = Provider(public_jwk(RSA_KEY, "k1"))
    v = oidc.Verifier(ISSUER, AUDIENCE, JWKS, fetch=p.fetch)
    v.keys.__class__ = AtTheGap
    threads = [
        threading.Thread(target=v, args=(token(key=OTHER_RSA, kid=f"u{i}"),)) for i in range(16)
    ]
    for t in threads:
        t.start()
    for t in threads:
        t.join(10)
    assert len(p.fetched) == 1, len(p.fetched)


def test_R11_a_fetch_past_its_deadline_by_connect_time_sends_no_request(monkeypatch):
    import socket

    real = socket.create_connection

    def slow_connect(*args, **kwargs):
        time.sleep(1.2)  # the name lookup and connect outlast the 1 s deadline
        return real(*args, **kwargs)

    with Stub() as stub:
        monkeypatch.setattr(socket, "create_connection", slow_connect)
        with pytest.raises(TimeoutError):
            oidc.fetch_json(stub.base + "/drip-head", deadline=1.0)
        time.sleep(1.5)  # the abandoned worker has connected by now
        assert "/drip-head" not in stub.asked  # it stopped at connect: no request, nothing read

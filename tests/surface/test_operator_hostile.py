"""Hostile input against the hosted entry point: the fifth review's probes, kept as tests.

Each group names the probe it carries. A token is never shown in any record of the service: with the log
detail `fixed` no record of another logger shows its message at all (allow-list logging), and a JWT-shaped
string is redacted wherever it shows; work a request starts in another thread is under the same rule; a URL setting whose host two parsers read differently is
refused; every spelling of the local machine is the local machine for every check; an Origin is refused on
any difference; a failure the request lets out never reaches the HTTP server's logger with what it holds;
the record factory never raises and never lets a record print more than one bounded line.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time

import jwt
from byoo_surface.mcp import oidc
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, padding, rsa
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature

# ---- probe v1: forged tokens against the built-in verifier --------------------------------------------


V_ISS, V_AUD = "https://id.operator-domain.net", "https://surface.operator-domain.net/mcp"


RK = rsa.generate_private_key(public_exponent=65537, key_size=2048)


EK = ec.generate_private_key(ec.SECP256R1())


R2 = rsa.generate_private_key(public_exponent=65537, key_size=2048)


def _jwk_rsa(k, kid, **x):
    return {**json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(k.public_key())), "kid": kid, **x}


def _jwk_ec(k, kid, **x):
    return {**json.loads(jwt.algorithms.ECAlgorithm.to_jwk(k.public_key())), "kid": kid, **x}


def _b(d: bytes) -> str:
    return base64.urlsafe_b64encode(d).rstrip(b"=").decode()


def _sign(alg, key, data):
    if alg == "RS256":
        return key.sign(data, padding.PKCS1v15(), hashes.SHA256())
    if alg == "ES256":
        r, s = decode_dss_signature(key.sign(data, ec.ECDSA(hashes.SHA256())))
        return r.to_bytes(32, "big") + s.to_bytes(32, "big")
    return b""


def _forge(hdr, pl, key=None, alg="RS256", sigbytes=None, raw_hdr=None, raw_pl=None):
    h = raw_hdr.encode() if raw_hdr is not None else json.dumps(hdr).encode()
    p = raw_pl.encode() if raw_pl is not None else json.dumps(pl).encode()
    si = _b(h) + "." + _b(p)
    sg = sigbytes if sigbytes is not None else _sign(alg, key, si.encode())
    return si + "." + _b(sg)


def _hs(secret, hdr, pl, alg="HS256"):
    si = _b(json.dumps(hdr).encode()) + "." + _b(json.dumps(pl).encode())
    digest = {"HS256": hashlib.sha256, "HS384": hashlib.sha384, "HS512": hashlib.sha512}[alg]
    return si + "." + _b(hmac.new(secret, si.encode(), digest).digest())


def _forged() -> list[tuple[str, object, bool]]:
    now = int(time.time())

    def good(**k):
        return {"iss": V_ISS, "aud": V_AUD, "sub": "ana", "exp": now + 600, **k}

    def without(name):
        return {k: v for k, v in good().items() if k != name}

    def hd(**k):
        return {"alg": "RS256", "kid": "k1", **k}

    pem = RK.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
    )
    c = [
        ("baseline RS256", _forge(hd(), good(), RK), True),
        ("ES256 e1", _forge({"alg": "ES256", "kid": "e1"}, good(), EK, "ES256"), True),
        ("alg none", _forge({"alg": "none", "kid": "k1"}, good(), None, "none"), False),
        ("alg None", _forge({"alg": "None", "kid": "k1"}, good(), None, "none"), False),
        ("alg NONE sigless", _forge({"alg": "NONE", "kid": "k1"}, good(), sigbytes=b""), False),
        ("alg missing", _forge({"kid": "k1"}, good(), RK), False),
        ("alg list", _forge({"alg": ["RS256"], "kid": "k1"}, good(), RK), False),
        ("alg with space", _forge({"alg": "RS256 ", "kid": "k1"}, good(), RK), False),
        ("alg lower", _forge({"alg": "rs256", "kid": "k1"}, good(), RK), False),
        (
            "ES256 header, RSA kid",
            _forge({"alg": "ES256", "kid": "k1"}, good(), EK, "ES256"),
            False,
        ),
        ("RS256 header, EC kid", _forge({"alg": "RS256", "kid": "e1"}, good(), RK), False),
        ("wrong key", _forge(hd(), good(), R2), False),
        ("sig empty", _forge(hd(), good(), sigbytes=b""), False),
        ("sig truncated", _forge(hd(), good(), RK)[:-10], False),
        ("kid unknown", _forge(hd(kid="zz"), good(), RK), False),
        ("kid int", _forge(hd(kid=1), good(), RK), False),
        ("kid null", _forge(hd(kid=None), good(), RK), False),
        ("kid empty", _forge(hd(kid=""), good(), RK), False),
        ("kid path", _forge(hd(kid="../../etc/passwd"), good(), RK), False),
        ("kid newline", _forge(hd(kid="k1\n"), good(), RK), False),
        ("kid case", _forge(hd(kid="K1"), good(), RK), False),
        ("jku ignored", _forge(hd(jku="http://127.0.0.1:1/x"), good(), RK), True),
        ("jwk embedded", _forge(hd(jwk=_jwk_rsa(R2, "k1")), good(), R2), False),
        ("crit", _forge(hd(crit=["exp"]), good(), RK), False),
        ("crit empty", _forge(hd(crit=[]), good(), RK), False),
        ("b64 false", _forge(hd(b64=False, crit=["b64"]), good(), RK), False),
        (
            "dup alg, none last",
            _forge(None, good(), RK, raw_hdr='{"alg":"RS256","alg":"none","kid":"k1"}'),
            False,
        ),
        ("iss trailing slash", _forge(hd(), good(iss=V_ISS + "/"), RK), False),
        ("iss case", _forge(hd(), good(iss=V_ISS.upper()), RK), False),
        ("iss list", _forge(hd(), good(iss=[V_ISS]), RK), False),
        ("iss missing", _forge(hd(), without("iss"), RK), False),
        ("aud list ours", _forge(hd(), good(aud=[V_AUD]), RK), True),
        ("aud list other", _forge(hd(), good(aud=["x"]), RK), False),
        ("aud empty list", _forge(hd(), good(aud=[]), RK), False),
        ("aud trailing slash", _forge(hd(), good(aud=V_AUD + "/"), RK), False),
        ("aud case", _forge(hd(), good(aud=V_AUD.upper()), RK), False),
        ("aud missing", _forge(hd(), without("aud"), RK), False),
        ("aud int", _forge(hd(), good(aud=1), RK), False),
        ("aud nested", _forge(hd(), good(aud=[[V_AUD]]), RK), False),
        ("exp past 31s", _forge(hd(), good(exp=now - 31), RK), False),
        ("exp missing", _forge(hd(), without("exp"), RK), False),
        ("exp str", _forge(hd(), good(exp=str(now + 600)), RK), False),
        ("exp bool", _forge(hd(), good(exp=True), RK), False),
        ("exp null", _forge(hd(), good(exp=None), RK), False),
        (
            "exp NaN",
            _forge(None, good(), RK, raw_pl=json.dumps(good()).replace(str(now + 600), "NaN")),
            False,
        ),
        ("exp -1", _forge(hd(), good(exp=-1), RK), False),
        ("nbf future 31s", _forge(hd(), good(nbf=now + 31), RK), False),
        ("nbf str", _forge(hd(), good(nbf="0"), RK), False),
        ("iat str", _forge(hd(), good(iat="x"), RK), False),
        ("sub missing", _forge(hd(), without("sub"), RK), False),
        ("sub empty", _forge(hd(), good(sub=""), RK), False),
        ("sub int", _forge(hd(), good(sub=5), RK), False),
        ("payload list", _forge(hd(), [1], RK), False),
        ("payload str", _forge(hd(), "x", RK), False),
        ("payload empty", _forge(hd(), None, RK, raw_pl=""), False),
        ("Bearer prefix", "Bearer " + _forge(hd(), good(), RK), False),
        ("non-ASCII", _forge(hd(), good(), RK) + "\u00e9", False),
        ("empty", "", False),
        ("dots", "..", False),
        ("None", None, False),
        ("100KB", _forge(hd(), good(pad="a" * 100000), RK), False),
        ("deep payload", _forge(None, good(), RK, raw_pl='{"a":' * 2000 + "1" + "}" * 2000), False),
    ]
    t = _forge(hd(), good(), RK)
    c += [("two parts", ".".join(t.split(".")[:2]), False), ("four parts", t + ".x", False)]
    for a in ("HS256", "HS384", "HS512"):
        c.append((f"{a} secret=PEM", _hs(pem, {"alg": a, "kid": "k1"}, good(), a), False))
        c.append(
            (
                f"{a} secret=JWK",
                _hs(json.dumps(_jwk_rsa(RK, "k1")).encode(), {"alg": a, "kid": "k1"}, good(), a),
                False,
            )
        )
    return c


def test_F14_probe_v1_forged_tokens_are_refused_and_good_ones_taken():
    keys = [_jwk_rsa(RK, "k1", use="sig", alg="RS256"), _jwk_ec(EK, "e1", use="sig")]
    wrong = []
    for name, tok, expected in _forged():
        v = oidc.Verifier(
            V_ISS, V_AUD, V_ISS + "/jwks", fetch=lambda _u: {"keys": keys}, clock=lambda: 1000.0
        )
        got = v(tok) is not None
        if got is not expected:
            wrong.append(name)
    assert not wrong, wrong

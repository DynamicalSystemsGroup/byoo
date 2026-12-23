"""The hosted token hook: an OpenID Connect provider's signed access tokens, verified (design 8.1).

`Verifier(issuer, audience, jwks_url=None)` is a token hook (`identity.TokenHook`): a bearer token in, a
`Verified` claim out, or None. The SDK's resource-server middleware calls it through its `TokenVerifier`
protocol (`sdk.http_app`) and answers None with the transport's 401. Every signature check is PyJWT's (with
its `cryptography` backend); nothing here computes or compares a signature itself.

A token is accepted only when every one of these holds; any doubt is a refusal (fail closed):

- it is at most `MAX_TOKEN` characters, checked before anything is parsed;
- its header names an algorithm of `ALGORITHMS` (RS256, ES256). `none` and every HMAC algorithm (HS256 and its
  kin) are refused, so a token signed with the provider's public key as an HMAC secret never verifies;
- its header names no critical extension (`crit`): the surface implements none;
- its header names a key id (`kid`) found in the provider's published key set (JWKS). The key comes only
  from that set, fetched from the configured `jwks_url` (or, with none, from the `jwks_uri` of the issuer's
  discovery document): a `jku`, `x5u`, `x5c` or `jwk` in the token's header is never read or fetched;
- the key is of the algorithm's family (RSA for RS256, EC for ES256); a key whose stated algorithm does not
  fit its type is not taken into the set, and keys of any other type (a symmetric `oct` key, say) are
  ignored. PyJWT's own key typing refuses a mismatch as well;
- the signature verifies; `iss` equals the configured issuer; `aud` is the configured audience (the
  service's resource URL, RFC 8707) or a list holding it; `exp` is present and not past, and `nbf`, when
  present, is not ahead, each within `LEEWAY` seconds;
- `sub` is a non-empty text.

The claim is `(iss, sub)`: a subject is unique only within its issuer, and the binding is keyed on both. One
service trusts one issuer; a second provider is a second service. The client is `azp`, else `client_id`. The
test marker (`identity.MARKER_CLAIM`, true) is carried as the claim's mark; the layer binds a marked claim
only to an entry bound as a test identity, and whoever uses the verifier decides whether a marked claim is
accepted at all. Roles never come from the token: the binding gives them.

**The key set.** Fetched when first needed and used for `KEY_SET_TTL` seconds (600). A token whose key id is
not in the set, or a set past its time to live, starts a fetch, but at most one fetch is started in any
`REFETCH_GAP` seconds (60), whatever the outcome, so a flood of tokens with made-up key ids makes at most one
request to the provider per gap. Only the refresh is serialised, and nobody waits on it: a token whose key
id is unknown while a refresh is in flight is refused at once; a token whose key is held is verified at
once, never waiting on a fetch; when the set is past its time to live such a token starts the refresh in the
background and is verified with the held key. A failed fetch keeps the keys already held, which still verify
while the issuer cannot be reached for a grace of `KEY_GRACE` seconds (900) after the time to live, so up
to 1500 s after the last good fetch; the grace is a parameter of the verifier (`grace`), and 0
fails closed as soon as the time to live lapses. Past the grace, or with no keys ever fetched, every token is
refused. The trade-off: a key the provider has revoked stays acceptable for up to the time to live plus the
grace while the issuer is unreachable (about 25 minutes by default), and for up to about 11 minutes (the time
to live plus one gap) while it is reachable.

**A fetch** is https (or http on the local host), follows no redirect, reads at most `MAX_DOCUMENT` bytes
(1 MiB), and is cut at an overall deadline of `FETCH_DEADLINE` seconds (5) from the name lookup to the
last byte, however slowly the provider answers (`TimeoutError`); it connects to the host the URL parser read
(`url_host`), never to another reading of the URL. The fetch and the clock are
given, so tests serve the set in-process.
"""

from __future__ import annotations

import http.client
import ipaddress
import json
import logging
import re
import socket
import ssl
import threading
import time
from collections.abc import Callable, Mapping
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeout
from typing import Any
from urllib.parse import urlsplit

import jwt
from pydantic import AnyHttpUrl, ValidationError

from byoo_surface import forms
from byoo_surface.layer.identity import Claim
from byoo_surface.mcp.identity import MARKER_CLAIM, Verified

ALGORITHMS = ("RS256", "ES256")
"""The only signature algorithms accepted: asymmetric, so the verifier holds no secret."""

FAMILY = {"RS": "RSA", "ES": "EC"}
"""The key type each algorithm's family needs, by the algorithm's first two letters."""

LEEWAY = 30
"""Seconds of clock difference allowed on `exp` and `nbf`."""

MAX_TOKEN = 16 * 1024
"""The longest token read; a longer one is refused before it is parsed."""

KEY_SET_TTL = 600
"""The key set's time to live: seconds a fetched set is used before it is fetched again."""

KEY_GRACE = 900
"""The default grace: seconds past `KEY_SET_TTL` the held keys still verify while the provider cannot be
reached (a parameter of the verifier, 0 upward)."""

REFETCH_GAP = 60
"""At most one fetch of the key set is started in this many seconds."""

FETCH_DEADLINE = 5
"""Seconds a whole fetch of the key set or the discovery document may take, connection to last byte."""

MAX_DOCUMENT = 1024 * 1024
"""The largest key set or discovery document read, in bytes."""

DISCOVERY = "/.well-known/openid-configuration"
"""Where an issuer publishes its discovery document, which names its key set (`jwks_uri`)."""

TIME_CLAIMS = ("exp", "nbf", "iat")
"""The claims that are times: each, when present, a number (not a text, not a boolean)."""

CLIENT_CLAIMS = ("azp", "client_id")
"""The claims naming the client a token was issued to, in order."""

Fetch = Callable[[str], Mapping[str, Any]]
"""Fetches a JSON document by its URL."""

FETCH_FAILURES = (
    OSError,
    ValueError,
    TypeError,
    LookupError,
    AttributeError,
    RecursionError,
    http.client.HTTPException,
    jwt.PyJWTError,
)
"""How a fetch of the key set (or of the discovery document) can fail: each keeps the keys held."""

UNVERIFIABLE = (*FETCH_FAILURES, ArithmeticError)
"""How reading a token can fail (a malformed part, a number out of range, a nesting too deep): each means
the token is not verified."""

logger = logging.getLogger("byoo_surface.mcp")


def _cut(connection: http.client.HTTPConnection, fired: threading.Event) -> None:
    fired.set()
    sock = connection.sock
    if sock is not None:
        try:
            sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass


def fetch_json(url: str, deadline: float = FETCH_DEADLINE) -> Mapping[str, Any]:
    """The JSON document at `url`: https (or http on the local host), no redirect, at most `MAX_DOCUMENT`
    bytes, the whole fetch (name lookup, connection, handshake, every byte) cut at `deadline` seconds
    (`TimeoutError`). The fetch runs in a worker thread the caller waits on for `deadline` at most; the worker
    itself stops at its first step past the deadline, and a watchdog closes its socket once it has one."""
    if not secure_url(url):
        raise ValueError(f"not an https URL: {forms.shown(url, forms.NAME_SHOWN)}")
    end = time.monotonic() + deadline
    worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix="byoo-surface-fetch")
    try:
        running = worker.submit(_fetch_once, url, deadline, end)
    except (RuntimeError, MemoryError):
        raise OSError("the fetch could not start its thread") from None
    finally:
        worker.shutdown(wait=False)
    try:
        return running.result(timeout=max(0.0, end - time.monotonic()))
    except FutureTimeout:
        raise TimeoutError("the fetch passed its deadline") from None


def _fetch_once(url: str, deadline: float, end: float) -> Mapping[str, Any]:
    parts = urlsplit(url)
    host = url_host(url)
    if host is None:
        raise ValueError("the URL's host is not read alike by the URL parsers")
    host = host.strip("[]")  # the host the URL parser read is the one connected to, and no other
    secure = parts.scheme.lower() == "https"
    # the port is given with the host: a bare IPv6 text would be split again at its last colon
    port = parts.port if parts.port is not None else (443 if secure else 80)
    if secure:
        connection: http.client.HTTPConnection = http.client.HTTPSConnection(
            host, port, timeout=deadline, context=ssl.create_default_context()
        )
    else:
        connection = http.client.HTTPConnection(host, port, timeout=deadline)
    fired = threading.Event()
    watchdog = threading.Timer(max(0.0, end - time.monotonic()), _cut, (connection, fired))
    watchdog.daemon = True
    try:
        watchdog.start()
    except (RuntimeError, MemoryError):
        raise OSError("the fetch could not start its watchdog") from None
    try:
        connection.connect()
        if time.monotonic() > end:
            raise TimeoutError("the fetch passed its deadline")
        target = parts.path or "/"
        if parts.query:
            target += "?" + parts.query
        connection.request("GET", target, headers={"Accept": "application/json"})
        answer = connection.getresponse()
        if answer.status != 200:
            raise ValueError(f"the provider answered {answer.status}")
        body = bytearray()
        while chunk := answer.read1(64 * 1024):
            body += chunk
            if len(body) > MAX_DOCUMENT:
                raise ValueError("document too large")
            if time.monotonic() > end:
                raise TimeoutError("the fetch passed its deadline")
    except Exception:
        if fired.is_set() or time.monotonic() > end:
            raise TimeoutError("the fetch passed its deadline") from None
        raise
    finally:
        watchdog.cancel()
        connection.close()
    if fired.is_set():
        raise TimeoutError("the fetch passed its deadline")
    got = json.loads(bytes(body))
    if not isinstance(got, Mapping):
        raise TypeError("not a JSON object")
    return got


LABEL = re.compile(r"[a-z0-9_](?:[a-z0-9_-]{0,61}[a-z0-9_])?")
"""One label of a host name, as the URL parser gives it (lowercase; an internationalised one in IDNA form)."""


def _host_name(host: str) -> bool:
    """Whether `host`, as the URL parser gives it, is an IP address or a name of labels (no other text)."""
    if host.startswith("[") and host.endswith("]"):
        try:
            ipaddress.IPv6Address(host[1:-1])
        except ValueError:
            return False
        return True
    name = host.removesuffix(".")
    return 0 < len(name) <= 253 and all(LABEL.fullmatch(label) for label in name.split("."))


def _parsed_host(host: str) -> str | None:
    """`host` as the URL parser reads it on its own (None if it refuses it)."""
    bracketed = f"[{host}]" if ":" in host and not host.startswith("[") else host
    try:
        return AnyHttpUrl(f"http://{bracketed}/").host
    except (ValidationError, ValueError):
        return None


def url_host(url: str) -> str | None:
    """The host of `url` as the service's URL parser (pydantic's, the SDK's) reads it, IPv6 in brackets; None
    if that parser refuses the URL, if the host is not a host name, an address or an internationalised name,
    or if the standard library's parser reads another host (a backslash, say): every check of a URL's host
    takes it from here, so no check reads a host the service would not use."""
    if "\\" in url:
        return None
    try:
        host = AnyHttpUrl(url).host
        split = urlsplit(url).hostname
    except (ValidationError, ValueError):
        return None
    if not host or not split or not _host_name(host) or _parsed_host(split) != host:
        return None
    return host


def loopback(host: str | None) -> bool:
    """Whether `host` is the local machine itself: `localhost`, an address in 127.0.0.0/8, or ::1, however
    it is spelt (any case, a trailing dot, an ideographic or full-width dot or letter, a short or numeric
    IPv4 form, brackets): it is read as the URL parser reads it. The one test every check uses."""
    if not host:
        return False
    name = host.lower()
    if name.startswith("[") and name.endswith("]"):
        name = name[1:-1]
    parsed = _parsed_host(name)
    if parsed is None:
        return False
    parsed = parsed.strip("[]").rstrip(".")
    if parsed == "localhost":
        return True
    try:
        address = ipaddress.ip_address(parsed)
    except ValueError:
        return False
    mapped = getattr(address, "ipv4_mapped", None)
    return address.is_loopback or (mapped is not None and mapped.is_loopback)


def secure_url(url: str) -> bool:
    """Whether `url` is https, or http to the local machine only (`loopback`), its host read by `url_host`."""
    host = url_host(url)
    if host is None:
        return False
    scheme = urlsplit(url).scheme.lower()
    return scheme == "https" or (scheme == "http" and loopback(host))


def _keys_of(document: Mapping[str, Any]) -> dict[str, tuple[jwt.PyJWK, Mapping[str, Any]]]:
    """The usable signing keys of a key set, by key id, each with its published fields: RSA or EC, for
    signing, with an id; others ignored."""
    out: dict[str, tuple[jwt.PyJWK, Mapping[str, Any]]] = {}
    listed = document.get("keys")
    if not isinstance(listed, list):
        raise TypeError("a key set has a `keys` list")
    for k in listed:
        if not isinstance(k, Mapping):
            continue
        kid = k.get("kid")
        if k.get("kty") not in FAMILY.values() or k.get("use", "sig") != "sig":
            continue
        if not isinstance(kid, str) or not kid or kid in out:
            continue
        if "alg" in k and k["alg"] not in ALGORITHMS:
            continue
        try:
            out[kid] = (jwt.PyJWK(dict(k)), dict(k))
        except jwt.PyJWTError:
            continue
    return out


class KeySet:
    """The provider's published keys, cached, refreshed at most once per `REFETCH_GAP` (see the module)."""

    def __init__(
        self,
        issuer: str,
        jwks_url: str | None = None,
        *,
        fetch: Fetch = fetch_json,
        clock: Callable[[], float] = time.monotonic,
        grace: int = KEY_GRACE,
    ):
        self.issuer = issuer
        self.jwks_url = jwks_url
        self.grace = grace
        self._fetch = fetch
        self._clock = clock
        self._held: tuple[dict[str, tuple[jwt.PyJWK, Mapping[str, Any]]], float | None] = ({}, None)
        self._tried: float | None = None
        self._lock = (
            threading.Lock()
        )  # serialises the refresh only; never taken to read the held keys
        self._behind: threading.Thread | None = None

    def _usable(self, fetched: float | None, now: float) -> bool:
        return fetched is not None and now - fetched < KEY_SET_TTL + self.grace

    def key(self, kid: str) -> tuple[jwt.PyJWK, Mapping[str, Any]] | None:
        """The key with id `kid` and its published fields, or None (unknown after the refresh allowed, or
        the held set past its time to live and grace)."""
        now = self._clock()
        keys, fetched = self._held
        if self._usable(fetched, now) and kid in keys:
            if fetched is not None and now - fetched >= KEY_SET_TTL:
                self._refresh_behind(now)
            return keys[kid]
        self._refresh(now)
        keys, fetched = self._held
        return keys.get(kid) if self._usable(fetched, now) else None

    def _refresh_behind(self, now: float) -> None:
        if self._tried is not None and now - self._tried < REFETCH_GAP:
            return
        behind = self._behind
        if behind is not None and behind.is_alive():
            return
        behind = threading.Thread(target=self._refresh, args=(now,), daemon=True)
        try:
            behind.start()
        except (RuntimeError, MemoryError):
            return  # no thread to refresh in: the held key verifies, and the refresh is tried again later
        self._behind = behind

    def settle(self, timeout: float | None = None) -> None:
        """Wait for a refresh started in the background, if any (for tests and orderly stops)."""
        behind = self._behind
        if behind is not None:
            behind.join(timeout)

    def _refresh(self, now: float) -> None:
        if not self._lock.acquire(blocking=False):
            return  # a refresh is in flight: nobody waits on it
        try:
            if self._tried is not None and now - self._tried < REFETCH_GAP:
                return
            self._tried = now
            try:
                keys = _keys_of(self._fetch(self._where()))
            except FETCH_FAILURES as exc:
                logger.warning("the key set was not fetched: %s", type(exc).__name__, exc_info=exc)
                return
            self._held = (keys, now)
        finally:
            self._lock.release()

    def _where(self) -> str:
        if self.jwks_url is None:
            found = self._fetch(self.issuer.rstrip("/") + DISCOVERY)
            uri = found.get("jwks_uri")
            if (
                found.get("issuer") != self.issuer
                or not isinstance(uri, str)
                or not secure_url(uri)
            ):
                raise ValueError("the discovery document does not name this issuer's key set")
            self.jwks_url = uri
        return self.jwks_url


class Verifier:
    """The token hook over one issuer's key set (see the module for every check)."""

    def __init__(
        self,
        issuer: str,
        audience: str,
        jwks_url: str | None = None,
        *,
        fetch: Fetch = fetch_json,
        clock: Callable[[], float] = time.monotonic,
        grace: int = KEY_GRACE,
    ):
        self.issuer = issuer
        self.audience = audience
        self.keys = KeySet(issuer, jwks_url, fetch=fetch, clock=clock, grace=grace)

    def __call__(self, token: str) -> Verified | None:
        try:
            return self._verified(token)
        except UNVERIFIABLE:
            return None

    def _verified(self, token: str) -> Verified | None:
        if not isinstance(token, str) or len(token) > MAX_TOKEN:
            return None
        header = jwt.get_unverified_header(token)
        alg = header.get("alg")
        if alg not in ALGORITHMS or "crit" in header:
            return None
        kid = header.get("kid")
        if not isinstance(kid, str) or not kid:
            return None
        found = self.keys.key(kid)
        if found is None:
            return None
        key, published = found
        if published.get("kty") != FAMILY.get(alg[:2]):
            return None
        claims = jwt.decode(
            token,
            key.key,
            algorithms=[alg],
            audience=self.audience,
            issuer=self.issuer,
            leeway=LEEWAY,
            options={"require": ["exp", "iss", "aud", "sub"], "verify_signature": True},
        )
        for name in TIME_CLAIMS:
            value = claims.get(name)
            if name in claims and (isinstance(value, bool) or not isinstance(value, (int, float))):
                return None
        subject = claims.get("sub")
        if not isinstance(subject, str) or not subject:
            return None
        client = next(
            (claims[c] for c in CLIENT_CLAIMS if isinstance(claims.get(c), str) and claims[c]), None
        )
        marked = claims.get(MARKER_CLAIM) is True
        return Verified(
            Claim(self.issuer, subject, client, marked), self.audience, int(claims["exp"])
        )

"""F-14 hosted: the operator's entry point, configured by environment, failing closed.

- Every option of `python -m byoo_surface.mcp` has an environment variable; the option wins over the variable,
  the variable over the default; the design's environment reference names every variable with its default.
- The hosted form starts from the environment alone (installed pairings, the git store's root, the binding
  file, the resource, the issuer), and a missing or unsafe setting stops it with one line and status 2.
- The built-in verifier is the default token hook; an operator's hook may replace it. A claim marked as a test
  identity is refused unless test identities are allowed, which needs the setting and a resource on a name
  reserved for tests, and is announced with a warning line.
- The line written at start holds no token or credential.
- Only the allowed hosts and origins are answered (the SDK's DNS-rebinding protection): another Host is 421,
  another Origin 403, before any token is read; unset, the resource URL's own host and origin.
- R-18: the hosted-form test marker `hosted` is registered.
"""

from __future__ import annotations

import dataclasses
import json
import logging
import re

import anyio
import httpx
import pytest
from byoo_surface.layer.identity import LOCAL, Claim
from byoo_surface.layer.refusals import Stop
from byoo_surface.mcp import __main__ as entry
from byoo_surface.mcp import operator, sdk, settings
from byoo_surface.mcp.identity import Verified
from byoo_surface.mcp.server import Service, hosted_app
from byoo_surface.mcp.settings import SettingsError
from surface_kit import ANA, BOT_MARKED, ISSUER, ROOT, bindings_for, kind_installed, surface

TOKENS = {"t-ana": ANA, "t-marked": BOT_MARKED}


OPERATOR_ISSUER = "https://id.surface-operator.net"


"""The issuer of the hosted settings here: a real-looking name, as a hosted service's must be."""


CURRENT_ISSUER = [ISSUER]


def fixed_hook(token: str) -> Verified | None:
    """A test token hook over fixed values; the audience is stamped by `Hosted` below."""
    claim = TOKENS.get(token)
    if claim is None:
        return None
    return Verified(
        Claim(CURRENT_ISSUER[0], claim.subject, claim.client, claim.marked), AUDIENCE[0]
    )


AUDIENCE = [""]


def binding_file(tmp_path, **extra) -> str:
    rows = [
        {"instance": "crates-1", "subject": "ana", "actor": "Ana", "role": "keeper", **extra},
        {"instance": "crates-1", "subject": "bot", "actor": "Bot", "role": "robot", "test": True},
    ]
    path = tmp_path / "bindings.json"
    path.write_text(json.dumps({"bindings": rows}))
    return str(path)


def hosted_env(tmp_path, port: int, **changes) -> dict[str, str]:
    env = {
        settings.HTTP_VARIABLE: "1",
        settings.INSTALLED_VARIABLE: "surface_kit:CRATES",
        settings.STORE_VARIABLE: str(tmp_path / "store"),
        settings.BINDINGS_VARIABLE: binding_file(tmp_path),
        settings.INSTANCE_VARIABLE: "crates-1",
        settings.ENTRY_VARIABLE: "crates",
        settings.RESOURCE_VARIABLE: f"http://127.0.0.1:{port}/mcp",
        settings.ISSUER_VARIABLE: OPERATOR_ISSUER,
        settings.TOKEN_HOOK_VARIABLE: "test_operator:fixed_hook",
    }
    env.update(changes)
    CURRENT_ISSUER[0] = env.get(settings.ISSUER_VARIABLE) or OPERATOR_ISSUER
    return {k: v for k, v in env.items() if v is not None}


def started_from(env: dict[str, str], monkeypatch, capsys):
    """Run the entry point over `env` alone; the app it would serve, its status and what it wrote."""
    caught = {}
    monkeypatch.setattr(sdk, "run_http", lambda app, host, port: caught.update(app=app))
    code = entry.main([], env)
    return caught.get("app"), code, capsys.readouterr().err


# ---- every option has its variable ------------------------------------------------------------------


def test_F14_every_option_of_the_entry_point_has_an_environment_variable():
    p = entry.parser({})
    flags = {s for a in p._actions for s in a.option_strings if s not in ("-h", "--help")}
    assert flags == {o.flag for o in settings.OPTIONS}
    assert all(o.variable.startswith("BYOO_SURFACE_") for o in settings.OPTIONS)
    assert len({o.variable for o in settings.OPTIONS}) == len(settings.OPTIONS)
    for o in settings.OPTIONS:
        dest = o.flag[2:].replace("-", "_")
        value = "1" if o.switch else ("8123" if o.flag == "--port" else "from-env")
        got = getattr(entry.parser({o.variable: value}).parse_args([]), dest)
        assert got == (True if o.switch else (8123 if o.flag == "--port" else "from-env")), o.flag


def test_F14_the_option_wins_over_the_variable_and_the_variable_over_the_default():
    env = {settings.HOST_VARIABLE: "10.0.0.1", settings.PORT_VARIABLE: "9001"}
    assert entry.parser({}).parse_args([]).host == "127.0.0.1"
    assert entry.parser({}).parse_args([]).port == 8000
    assert entry.parser(env).parse_args([]).host == "10.0.0.1"
    assert entry.parser(env).parse_args([]).port == 9001
    got = entry.parser(env).parse_args(["--host", "127.0.0.2", "--port", "9002"])
    assert (got.host, got.port) == ("127.0.0.2", 9002)


def test_F14_a_switch_takes_only_plain_values():
    for on in ("1", "true", "YES", "on"):
        assert entry.parser({settings.HTTP_VARIABLE: on}).parse_args([]).http is True
    for off in ("", "0", "false", "No", "off"):
        assert entry.parser({settings.HTTP_VARIABLE: off}).parse_args([]).http is False
    with pytest.raises(SettingsError):
        entry.parser({settings.TEST_IDENTITIES_VARIABLE: "ture"})


def test_F14_the_design_s_environment_reference_names_every_variable_and_its_default():
    text = (ROOT / "docs" / "surface" / "design.md").read_text()
    rows = {
        m.group(1): m.group(2)
        for m in re.finditer(
            r"^\| `(BYOO_SURFACE_[A-Z_]+)` \|[^|]*\|[^|]*\| ([^|]*) \|", text, re.MULTILINE
        )
    }
    for o in settings.OPTIONS:
        assert o.variable in rows, o.variable
        assert (o.default or "none") in rows[o.variable], (o.variable, rows[o.variable])
        assert f"`{o.flag}`" in text, o.flag


# ---- the hosted form from the environment alone -----------------------------------------------------


class Hosted:
    """The app the entry point built, served on its port for a `with` block."""

    def __init__(self, app, port):
        self.base = f"http://127.0.0.1:{port}"
        self.url = self.base + sdk.PATH
        AUDIENCE[0] = self.url
        self._served = sdk.background_http(app, port)

    def __enter__(self):
        self._served.__enter__()
        return self

    def __exit__(self, *exc):
        return self._served.__exit__(*exc)

    def whoami(self, token):
        async def go():
            async with sdk.http_client(self.url, token) as c:
                return await c.call_tool("surface.whoami", {})

        return anyio.run(go)

    def post(self, token=None, headers=None, path=sdk.PATH):
        body = {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
        h = {"Accept": "application/json, text/event-stream", **(headers or {})}
        if token:
            h["Authorization"] = f"Bearer {token}"
        return httpx.post(self.base + path, json=body, headers=h, timeout=10).status_code


def test_F14_the_hosted_form_starts_from_the_environment_alone(tmp_path, monkeypatch, capsys):
    port = sdk.free_port()
    app, code, err = started_from(hosted_env(tmp_path, port), monkeypatch, capsys)
    assert code == 0 and app is not None, err
    assert len(err.strip().splitlines()) == 1 and "crates-1" in err
    with Hosted(app, port) as h:
        who = h.whoami("t-ana")
        assert who.structured["value"]["actor"] == "Ana"  # bound under the configured issuer
        assert h.post() == 401
    assert (tmp_path / "store").is_dir()


@pytest.mark.parametrize(
    "missing",
    [
        settings.INSTANCE_VARIABLE,
        settings.INSTALLED_VARIABLE,
        settings.RESOURCE_VARIABLE,
        settings.ISSUER_VARIABLE,
        settings.STORE_VARIABLE,
        settings.BINDINGS_VARIABLE,
    ],
)
def test_F14_a_missing_required_setting_stops_the_hosted_form_with_one_line(
    missing, tmp_path, monkeypatch, capsys
):
    env = hosted_env(tmp_path, 8000, **{missing: None})
    app, code, err = started_from(env, monkeypatch, capsys)
    assert app is None and code == 2
    assert len(err.strip().splitlines()) == 1 and err.startswith("byoo_surface.mcp: ")
    assert missing in err


@pytest.mark.parametrize(
    "variable, value",
    [
        (settings.RESOURCE_VARIABLE, "http://surface.example.com/mcp"),
        (settings.ISSUER_VARIABLE, "http://issuer.example.com"),
        (settings.JWKS_VARIABLE, "http://issuer.example.com/jwks"),
        (settings.ACTOR_VARIABLE, "ana"),
        (settings.TEST_IDENTITIES_VARIABLE, "maybe"),
    ],
)
def test_F14_an_unsafe_setting_stops_the_hosted_form(
    variable, value, tmp_path, monkeypatch, capsys
):
    env = hosted_env(tmp_path, 8000, **{variable: value})
    if variable == settings.JWKS_VARIABLE:
        env.pop(settings.TOKEN_HOOK_VARIABLE)
    app, code, err = started_from(env, monkeypatch, capsys)
    assert app is None and code == 2 and len(err.strip().splitlines()) == 1, err
    assert variable in err


def test_F14_a_bad_binding_file_stops_the_service_without_echoing_it(tmp_path, monkeypatch, capsys):
    bad = tmp_path / "bad.json"
    bad.write_text('{"bindings": [{"instance": "crates-1", "subject": "s3cr3t-value"}]}')
    env = hosted_env(tmp_path, 8000, **{settings.BINDINGS_VARIABLE: str(bad)})
    app, code, err = started_from(env, monkeypatch, capsys)
    assert app is None and code == 2 and "binding file" in err
    assert "s3cr3t-value" not in err


def test_F14_the_built_in_verifier_is_the_default_token_hook(tmp_path, monkeypatch):
    made = []

    class Recorded:
        def __init__(self, issuer, audience, jwks_url, *, grace):
            made.append((issuer, audience, jwks_url, grace))

        def __call__(self, token):
            return Verified(ANA, "x")

    monkeypatch.setattr(operator, "Verifier", Recorded)
    env = hosted_env(
        tmp_path,
        8000,
        **{
            settings.TOKEN_HOOK_VARIABLE: None,
            settings.JWKS_VARIABLE: "https://id.surface-operator.net/jwks",
        },
    )
    hook = operator.token_hook(settings.settings([], env))
    assert made == [
        (OPERATOR_ISSUER, "http://127.0.0.1:8000/mcp", "https://id.surface-operator.net/jwks", 900)
    ]
    assert hook("anything").claim == ANA
    operator.token_hook(settings.settings([], {**env, settings.KEY_GRACE_VARIABLE: "0"}))
    operator.token_hook(settings.settings(["--key-grace-seconds", "120"], env))
    assert [m[3] for m in made] == [900, 0, 120]


@pytest.mark.parametrize(
    "value", ["-1", "abc", "1.5", " ", "9e9", "86401", "1000000000", "9" * 5000]
)
def test_F14_a_key_grace_that_is_not_a_non_negative_integer_stops_the_service(
    value, tmp_path, monkeypatch, capsys
):
    env = hosted_env(tmp_path, 8000, **{settings.KEY_GRACE_VARIABLE: value})
    app, code, err = started_from(env, monkeypatch, capsys)
    assert app is None and code == 2 and len(err.strip().splitlines()) == 1, err
    assert settings.KEY_GRACE_VARIABLE in err


def test_F14_the_key_grace_defaults_to_900_seconds():
    got = settings.settings(["--installed", "m:a", "--instance", "i"], {})
    assert got.key_grace == 900
    assert settings.KEY_GRACE_CAP == 86400 and settings.KEY_GRACE_WARNING == 3600


def test_F14_a_key_grace_up_to_the_cap_is_taken_and_over_an_hour_is_warned(
    tmp_path, monkeypatch, capsys
):
    for value, warned in (("3600", False), ("3601", True), ("86400", True), ("0", False)):
        env = hosted_env(
            tmp_path,
            8000,
            **{
                settings.KEY_GRACE_VARIABLE: value,
                settings.TOKEN_HOOK_VARIABLE: None,  # the grace is the built-in verifier's
                settings.JWKS_VARIABLE: "https://id.surface-operator.net/jwks",
            },
        )
        app, code, err = started_from(env, monkeypatch, capsys)
        assert code == 0 and app is not None, (value, err)
        has = "WARNING: a revoked key stays acceptable for" in err
        assert has is warned, (value, err)
        if warned:
            assert f"{600 + int(value)} s" in err


@pytest.mark.parametrize(
    "variable, value",
    [
        (settings.ALLOWED_HOSTS_VARIABLE, "*"),
        (settings.ALLOWED_HOSTS_VARIABLE, "surface.example.test,127.0.0.1:*"),
        (settings.ALLOWED_ORIGINS_VARIABLE, "*"),
        (settings.ALLOWED_ORIGINS_VARIABLE, "https://client.example.test:*"),
    ],
)
def test_F14_a_wildcard_host_or_origin_stops_the_service(
    variable, value, tmp_path, monkeypatch, capsys
):
    env = hosted_env(tmp_path, 8000, **{variable: value})
    app, code, err = started_from(env, monkeypatch, capsys)
    assert app is None and code == 2 and len(err.strip().splitlines()) == 1, err
    assert variable in err and "wildcard" in err


def test_F14_a_failed_start_leaves_no_store_directory(tmp_path, monkeypatch, capsys):
    bad = tmp_path / "bad.json"
    bad.write_text("{}")
    for change in (
        {settings.BINDINGS_VARIABLE: str(bad)},
        {settings.ENTRY_VARIABLE: None},  # the instance is not started and no pairing is named
        {settings.TOKEN_HOOK_VARIABLE: "no_such_module_here:hook"},
    ):
        app, code, err = started_from(hosted_env(tmp_path, 8000, **change), monkeypatch, capsys)
        assert app is None and code == 2, (change, err)
        assert not (tmp_path / "store").exists(), change


def test_F14_the_binding_file_s_issuer_is_the_service_s_hosted_and_local_over_stdio(tmp_path):
    path = binding_file(tmp_path, clients=["ana-client"])
    hosted = operator.read_bindings(path, ISSUER)
    assert hosted.bind(ANA, "crates-1").role == "keeper"
    with pytest.raises(Stop):
        hosted.bind(Claim(ISSUER, "ana", "bot-client"), "crates-1")
    local = settings.settings(
        ["--installed", "surface_kit:CRATES", "--bindings", binding_file(tmp_path)],
        {settings.INSTANCE_VARIABLE: "crates-1"},
    )
    s = operator.surface(local)
    assert s.bindings.bind(Claim(LOCAL, "ana"), "crates-1").actor == "Ana"


# ---- test identities --------------------------------------------------------------------------------


def test_F14_a_marked_claim_is_refused_unless_test_identities_are_allowed(
    tmp_path, monkeypatch, capsys
):
    port = sdk.free_port()
    app, code, err = started_from(hosted_env(tmp_path, port), monkeypatch, capsys)
    assert code == 0 and "WARNING" not in err
    with Hosted(app, port) as h:
        assert h.post("t-marked") == 401
        assert h.post("t-ana") == 200
    assert operator.guarded(fixed_hook, False)("t-marked") is None
    assert operator.guarded(fixed_hook, True)("t-marked").claim.marked


def test_F14_test_identities_need_the_setting_and_a_resource_reserved_for_tests(
    tmp_path, monkeypatch, capsys
):
    assert entry.parser({}).parse_args([]).test_identities is False
    port = sdk.free_port()
    on = {settings.TEST_IDENTITIES_VARIABLE: "1"}
    app, code, err = started_from(hosted_env(tmp_path, port, **on), monkeypatch, capsys)
    assert code == 0 and err.startswith("WARNING: test identities are accepted")
    with Hosted(app, port) as h:
        who = h.whoami("t-marked")
        assert who.structured["value"]["actor"] == "synthetic:Bot"
    hosted = {**on, settings.RESOURCE_VARIABLE: "https://surface.example.com/mcp"}
    app, code, err = started_from(hosted_env(tmp_path, port, **hosted), monkeypatch, capsys)
    assert app is None and code == 2 and settings.TEST_IDENTITIES_VARIABLE in err
    for name, reserved in (
        ("surface.test", True),
        ("a.localhost", True),
        ("127.0.0.1", True),
        ("::1", True),
        ("surface.example.com", False),
        ("test.example.com", False),
        ("surface.testing", False),
        ("10.0.0.1", False),
    ):
        assert settings.reserved_for_tests(name) is reserved, name


# ---- nothing secret is written ----------------------------------------------------------------------


def test_F14_the_line_written_at_start_holds_no_token_or_credential(tmp_path, monkeypatch, capsys):
    port = sdk.free_port()
    env = hosted_env(tmp_path, port, BYOO_SURFACE_TOKEN="tok-s3cret-value")
    app, code, err = started_from(env, monkeypatch, capsys)
    assert code == 0 and app is not None, err
    assert "tok-s3cret-value" not in err
    assert f"127.0.0.1:{port}/mcp" in err


def test_F14_a_url_handed_to_the_start_line_is_shown_without_its_user_password_query_or_fragment(
    tmp_path,
):
    """The settings refuse such a URL for the resource and the issuer; the line still never shows one."""
    got = settings.settings([], hosted_env(tmp_path, 8000))
    url = "http://user:pa55word@127.0.0.1:8000/mcp?k=qs3cret#frag3"
    for changed in (dataclasses.replace(got, resource=url), dataclasses.replace(got, issuer=url)):
        text = "\n".join(operator.startup_lines(changed, ["127.0.0.1:8000"]))
        for secret in ("pa55word", "user:", "qs3cret", "frag3"):
            assert secret not in text, secret
        assert "127.0.0.1:8000/mcp" in text


def test_F14_a_resource_with_a_user_password_or_query_is_refused_without_showing_them(
    tmp_path, monkeypatch, capsys
):
    port = sdk.free_port()
    env = hosted_env(
        tmp_path,
        port,
        **{settings.RESOURCE_VARIABLE: f"http://user:pa55word@127.0.0.1:{port}/mcp?k=qs3cret"},
    )
    app, code, err = started_from(env, monkeypatch, capsys)
    assert app is None and code == 2 and len(err.splitlines()) == 1, err
    assert settings.RESOURCE_VARIABLE in err
    for secret in ("pa55word", "user:", "qs3cret"):
        assert secret not in err


# ---- allowed hosts and origins ----------------------------------------------------------------------


def _served(allowed_hosts=None, allowed_origins=None):
    s = surface(kind_installed("crates"), bindings=bindings_for("crates", "crates-1"))
    from byoo_surface.layer import operations

    operations.start(s.session(ANA, "crates-1"), "crates", "the first state", "two")
    port = sdk.free_port()
    url = f"http://127.0.0.1:{port}{sdk.PATH}"
    AUDIENCE[0] = url
    CURRENT_ISSUER[0] = ISSUER
    app = hosted_app(
        Service(s, "crates-1"),
        fixed_hook,
        url,
        ISSUER,
        allowed_hosts=allowed_hosts,
        allowed_origins=allowed_origins,
    )
    return Hosted(app, port), port


def test_F14_another_host_is_421_and_another_origin_403_before_any_token_is_read():
    h, port = _served()
    with h:
        assert h.post("t-ana") == 200
        assert h.post("t-ana", {"Origin": f"http://127.0.0.1:{port}"}) == 200
        assert h.post("t-ana", {"Host": "rebound.example.test"}) == 421
        assert h.post(None, {"Host": "rebound.example.test"}) == 421
        assert h.post("t-ana", {"Host": f"127.0.0.1:{port + 1}"}) == 421
        assert h.post("t-ana", {"Origin": "http://rebound.example.test"}) == 403
        assert h.post(None, {"Origin": "http://rebound.example.test"}) == 403
        meta = "/.well-known/oauth-protected-resource/mcp"
        assert httpx.get(h.base + meta, headers={"Host": "rebound.example.test"}).status_code == 421


def test_F14_configured_hosts_and_origins_are_the_only_ones_answered():
    h, _port = _served(["surface.example.test"], ["https://client.example.test"])
    with h:
        assert h.post("t-ana", {"Host": "surface.example.test"}) == 200
        assert h.post("t-ana") == 421  # the resource's own host is not configured
        good = {"Host": "surface.example.test", "Origin": "https://client.example.test"}
        assert h.post("t-ana", good) == 200
        bad = {"Host": "surface.example.test", "Origin": "https://other.example.test"}
        assert h.post("t-ana", bad) == 403


def test_F14_the_entry_point_takes_the_allowed_hosts_from_the_environment(
    tmp_path, monkeypatch, capsys
):
    port = sdk.free_port()
    env = hosted_env(tmp_path, port, **{settings.ALLOWED_HOSTS_VARIABLE: "surface.example.test"})
    app, code, err = started_from(env, monkeypatch, capsys)
    assert code == 0 and "surface.example.test" in err
    with Hosted(app, port) as h:
        assert h.post("t-ana") == 421
        assert h.post("t-ana", {"Host": "surface.example.test"}) == 200


# ---- the hosted-form marker -------------------------------------------------------------------------


def test_R18_the_hosted_form_marker_is_registered(pytestconfig):
    names = [m.split(":")[0].strip() for m in pytestconfig.getini("markers")]
    assert "hosted" in names


def test_F14_an_origin_near_the_resource_s_own_is_not_answered():
    h, port = _served()
    with h:
        for origin in (
            f"https://127.0.0.1:{port}",
            f"http://127.0.0.1:{port + 1}",
            f"http://localhost:{port}",
            "null",
            f"http://127.0.0.1:{port}.rebound.example.test",
        ):
            assert h.post("t-ana", {"Origin": origin}) == 403, origin
        assert h.post("t-ana", {"Origin": f"http://127.0.0.1:{port}"}) == 200


def test_F14_a_slow_token_hook_does_not_stall_another_request():
    import threading
    import time

    from byoo_surface.layer import operations
    from support import budgets  # imported here: a server child loads this file as its token hook

    s = surface(kind_installed("crates"), bindings=bindings_for("crates", "crates-1"))
    operations.start(s.session(ANA, "crates-1"), "crates", "the first state", "two")
    port = sdk.free_port()
    url = f"http://127.0.0.1:{port}{sdk.PATH}"

    def hook(t: str):
        if t == "t-slow":
            time.sleep(2)
            return None
        return Verified(ANA, url) if t == "t-ana" else None

    h = Hosted(hosted_app(Service(s, "crates-1"), hook, url, ISSUER), port)
    with h:
        slow = threading.Thread(target=h.post, args=("t-slow",))
        slow.start()
        time.sleep(0.3)
        started = time.monotonic()
        assert h.post("t-ana") == 200
        took = time.monotonic() - started
        slow.join(10)
    assert took < budgets.seconds(1.0), took


def test_F14_a_known_key_is_served_promptly_while_a_hundred_made_up_key_ids_wait_on_a_hung_refresh():
    import concurrent.futures
    import threading
    import time

    from byoo_surface.layer import operations
    from byoo_surface.mcp import oidc
    from support import budgets  # imported here: a server child loads this file as its token hook
    from test_oidc import RSA_KEY, Clock, Provider, public_jwk, token

    s = surface(kind_installed("crates"), bindings=bindings_for("crates", "crates-1"))
    operations.start(s.session(ANA, "crates-1"), "crates", "the first state", "two")
    port = sdk.free_port()
    url = f"http://127.0.0.1:{port}{sdk.PATH}"
    release = threading.Event()
    p = Provider(public_jwk(RSA_KEY, "k1"))
    real = p.fetch

    def fetch(u):
        if p.fetched:
            release.wait(10)
        return real(u)

    clock = Clock()
    hook = oidc.Verifier(ISSUER, url, "https://issuer.example.test/jwks", fetch=fetch, clock=clock)
    good = token(aud=url, iss=ISSUER)
    assert hook(good) is not None  # the key is held
    clock.now += 61  # a made-up key id may start a refresh, which hangs
    h = Hosted(hosted_app(Service(s, "crates-1"), hook, url, ISSUER), port)
    made_up = [token(aud=url, iss=ISSUER, kid=f"made-up-{i}") for i in range(100)]
    try:
        with h, concurrent.futures.ThreadPoolExecutor(100) as pool:
            flood = [pool.submit(h.post, t) for t in made_up]
            time.sleep(0.5)
            begun = time.monotonic()
            try:
                status = h.post(good)
            except httpx.TimeoutException:
                status = "no answer while the refresh hung"
            assert status == 200, status
            took = time.monotonic() - begun
            release.set()
            answers = set()
            for f in flood:
                try:
                    answers.add(f.result())
                except httpx.TimeoutException:
                    answers.add("no answer")
            assert answers == {401}, answers
    finally:
        release.set()
    assert took < budgets.seconds(1.0), took


# ---- a placeholder issuer or resource never starts a hosted service ---------------------------------


@pytest.mark.parametrize(
    "changes",
    [
        {settings.ISSUER_VARIABLE: "https://issuer.example.invalid"},
        {settings.RESOURCE_VARIABLE: "https://surface.example.invalid/mcp"},
        {
            settings.ISSUER_VARIABLE: "https://issuer.example.invalid",
            settings.RESOURCE_VARIABLE: "https://surface.example.invalid/mcp",
        },
        {settings.ISSUER_VARIABLE: "https://issuer.example"},
        {settings.RESOURCE_VARIABLE: "https://surface.test/mcp"},
        {settings.ISSUER_VARIABLE: "https://issuer.example.test"},
        {settings.RESOURCE_VARIABLE: "https://a.localhost/mcp"},
        {settings.ISSUER_VARIABLE: "https://ISSUER.EXAMPLE.INVALID"},
        {settings.ISSUER_VARIABLE: "https://issuer.example.invalid./"},
        {settings.ISSUER_VARIABLE: "https://b\u00fccher.invalid"},
        {settings.ISSUER_VARIABLE: "https://issuer\u3002invalid"},
        {settings.RESOURCE_VARIABLE: "https://good.example.com@x.invalid/mcp"},
        {settings.RESOURCE_VARIABLE: "https://x.invalid:443/mcp"},
    ],
)
def test_F14_a_placeholder_issuer_or_resource_never_starts_the_hosted_form(
    changes, tmp_path, monkeypatch, capsys
):
    for hook in ("test_operator:fixed_hook", None):
        env = hosted_env(
            tmp_path,
            8000,
            **{settings.TOKEN_HOOK_VARIABLE: hook, settings.JWKS_VARIABLE: None},
            **changes,
        )
        app, code, err = started_from(env, monkeypatch, capsys)
        assert app is None and code == 2, (changes, hook, err)
        assert len(err.strip().splitlines()) == 1, err
        named = [v for v in changes if v in err]
        assert named, err
        assert "reserved" in err
        assert not (tmp_path / "store").exists()


def test_F14_a_real_looking_issuer_and_resource_start_the_hosted_form(
    tmp_path, monkeypatch, capsys
):
    env = hosted_env(
        tmp_path,
        8000,
        **{
            settings.RESOURCE_VARIABLE: "https://surface.operator-domain.net/mcp",
            settings.ISSUER_VARIABLE: "https://login.operator-domain.net",
            settings.ALLOWED_HOSTS_VARIABLE: "surface.operator-domain.net",
        },
    )
    app, code, err = started_from(env, monkeypatch, capsys)
    assert code == 0 and app is not None, err
    for real in (
        "surface.operator-domain.net",
        "test.operator-domain.net",
        "invalid.operator.org",
        "my.testing",
    ):
        assert getattr(settings, "placeholder_host", lambda host: None)(real) is False, real


def test_F14_a_loopback_resource_stays_the_local_development_form(tmp_path, monkeypatch, capsys):
    for resource in (
        "http://127.0.0.1:8000/mcp",
        "http://localhost:8000/mcp",
        "http://[::1]:8000/mcp",
    ):
        env = hosted_env(tmp_path, 8000, **{settings.RESOURCE_VARIABLE: resource})
        app, code, err = started_from(env, monkeypatch, capsys)
        assert code == 0 and app is not None, (resource, err)


def test_F14_with_test_identities_a_reserved_resource_is_still_required(
    tmp_path, monkeypatch, capsys
):
    on = {settings.TEST_IDENTITIES_VARIABLE: "1"}
    ok = {
        **on,
        settings.RESOURCE_VARIABLE: "https://surface.test:8443/mcp",
        settings.ISSUER_VARIABLE: "https://issuer.example.test",
    }
    app, code, err = started_from(hosted_env(tmp_path, 8000, **ok), monkeypatch, capsys)
    assert code == 0 and app is not None, err
    real = {**on, settings.RESOURCE_VARIABLE: "https://surface.operator-domain.net/mcp"}
    app, code, err = started_from(hosted_env(tmp_path, 8000, **real), monkeypatch, capsys)
    assert app is None and code == 2 and settings.TEST_IDENTITIES_VARIABLE in err


def test_F14_the_placeholder_predicate_reads_any_spelling_of_a_reserved_name():
    for name in (
        "X.INVALID",
        "Issuer.Example",
        "x.invalid.",
        "X.INVALID.",
        "a.test",
        "a.localhost",
        "issuer\u3002invalid",
        "issuer\uff0eexample",
    ):
        assert settings.placeholder_host(name) is True, name
    for name in (
        "localhost",
        "LOCALHOST.",
        "127.0.0.1",
        "127.8.9.1",
        "::1",
        "[::1]",
        "x.operator-domain.net",
        None,
        "",
    ):
        assert settings.placeholder_host(name) is False, name


# ---- every message at start is one bounded line; every unusable URL is refused ----------------------


HUGE = 10**6


LONG_URL = "https://" + "a" * HUGE + ".invalid"


def one_bounded_line(err: str) -> bool:
    return len(err) < 1024 and len(err.strip().splitlines()) == 1


def started_or_raised(env, monkeypatch, capsys):
    """As `started_from`, with anything raised out of the entry point (it never should be) as the status."""
    try:
        return started_from(env, monkeypatch, capsys)
    except (
        SystemExit
    ) as exc:  # the entry point returns its status; any other raise fails the test itself
        return None, f"raised {type(exc).__name__}", capsys.readouterr().err


@pytest.mark.parametrize(
    "variable, value, refused",
    [
        (settings.RESOURCE_VARIABLE, LONG_URL + "/mcp", True),
        (settings.ISSUER_VARIABLE, LONG_URL, True),
        (settings.JWKS_VARIABLE, LONG_URL + "/jwks", True),
        (settings.RESOURCE_VARIABLE, "https://" + "a" * HUGE + ".operator-domain.net/mcp", None),
        (settings.ISSUER_VARIABLE, "https://login.operator-domain.net/" + "p" * HUGE, None),
        (settings.INSTALLED_VARIABLE, "x" * HUGE, True),
        (settings.TOKEN_HOOK_VARIABLE, "x" * HUGE, True),
        (settings.SURFACE_VARIABLE, "x" * HUGE, True),
        (settings.STORE_VARIABLE, "/" + "s" * HUGE, True),
        (settings.BINDINGS_VARIABLE, "/" + "b" * HUGE, True),
        (settings.KEY_GRACE_VARIABLE, "9" * HUGE, True),
        (settings.PORT_VARIABLE, "9" * HUGE, True),
        (settings.HOST_VARIABLE, "h" * HUGE, None),
        (settings.INSTANCE_VARIABLE, "i" * HUGE, None),
        (settings.ENTRY_VARIABLE, "e" * HUGE, None),
        (settings.ALLOWED_HOSTS_VARIABLE, "h" * HUGE, None),
        (settings.ALLOWED_ORIGINS_VARIABLE, "https://" + "o" * HUGE, None),
        (settings.ACTOR_VARIABLE, "a" * HUGE, True),
        (settings.TEST_IDENTITIES_VARIABLE, "y" * HUGE, True),
        (settings.HTTP_VARIABLE, "y" * HUGE, True),
    ],
)
def test_F14_a_huge_setting_is_shown_clamped_in_one_line(
    variable, value, refused, tmp_path, monkeypatch, capsys
):
    changes = {variable: value}
    if variable == settings.JWKS_VARIABLE:
        changes[settings.TOKEN_HOOK_VARIABLE] = None
    if variable == settings.SURFACE_VARIABLE:
        changes[settings.STORE_VARIABLE] = None
    app, code, err = started_or_raised(hosted_env(tmp_path, 8000, **changes), monkeypatch, capsys)
    assert len(err) < 1024, (variable, len(err))
    if refused:
        assert app is None and code == 2 and one_bounded_line(err), (variable, err[:300])
    elif code == 2:
        assert one_bounded_line(err), (variable, err[:300])


def test_F14_an_unexpected_failure_at_start_is_one_bounded_line(tmp_path, monkeypatch, capsys):
    def broken(s):
        raise RuntimeError("first\r\nsecond\u2028third\x85fourth " + "z" * HUGE)

    monkeypatch.setattr(operator, "surface", broken)
    app, code, err = started_from(hosted_env(tmp_path, 8000), monkeypatch, capsys)
    assert app is None and code == 2 and one_bounded_line(err), err[:300]
    assert err.startswith("byoo_surface.mcp: ")


@pytest.mark.parametrize(
    "variable",
    [settings.RESOURCE_VARIABLE, settings.ISSUER_VARIABLE, settings.JWKS_VARIABLE],
)
@pytest.mark.parametrize(
    "value",
    [
        "https://keys.example.invalid/jwks",
        "https://auth.example.com/x",
        "https://example.net/x",
        "https://a.b.EXAMPLE.ORG./x",
        "https:///x",
        "https://",
        "https://[x.invalid]/x",
        "https://surface.operator-domain.net:99999/x",
        "https://surface.operator-domain.net/x\r\nX-Injected: 1",
        "https://surface.operator-domain.net/x\u2028y",
        "https://issuer\u2024invalid/x",
    ],
)
def test_F14_an_unusable_url_setting_stops_the_hosted_form_naming_it(
    variable, value, tmp_path, monkeypatch, capsys
):
    changes = {variable: value}
    if variable == settings.JWKS_VARIABLE:
        changes[settings.TOKEN_HOOK_VARIABLE] = None
    app, code, err = started_from(hosted_env(tmp_path, 8000, **changes), monkeypatch, capsys)
    assert app is None and code == 2 and one_bounded_line(err), err
    assert variable in err
    assert not (tmp_path / "store").exists()


def test_F14_an_out_of_range_port_is_refused_in_one_line(tmp_path, monkeypatch, capsys):
    for port in ("99999", "-1", "eighty"):
        app, code, err = started_or_raised(
            hosted_env(tmp_path, 8000, **{settings.PORT_VARIABLE: port}), monkeypatch, capsys
        )
        assert app is None and code == 2 and one_bounded_line(err), err
        assert settings.PORT_VARIABLE in err


def test_F14_with_test_identities_an_out_of_range_resource_port_is_refused_in_one_line(
    tmp_path, monkeypatch, capsys
):
    for resource in (
        "https://surface.operator-domain.net:99999/mcp",
        "https://surface.test:99999/mcp",
    ):
        env = hosted_env(
            tmp_path,
            8000,
            **{settings.TEST_IDENTITIES_VARIABLE: "1", settings.RESOURCE_VARIABLE: resource},
        )
        app, code, err = started_from(env, monkeypatch, capsys)
        assert app is None and code == 2 and one_bounded_line(err), err
        assert settings.RESOURCE_VARIABLE in err or settings.TEST_IDENTITIES_VARIABLE in err


@pytest.mark.parametrize("host", ["0.0.0.0", "srv.local"])
def test_F14_the_test_identity_gate_is_not_widened(host, tmp_path, monkeypatch, capsys):
    env = hosted_env(
        tmp_path,
        8000,
        **{
            settings.TEST_IDENTITIES_VARIABLE: "1",
            settings.RESOURCE_VARIABLE: f"https://{host}/mcp",
        },
    )
    app, code, err = started_from(env, monkeypatch, capsys)
    assert app is None and code == 2 and settings.TEST_IDENTITIES_VARIABLE in err, err


def test_F14_the_example_domains_are_placeholders():
    for name in ("example.com", "auth.example.com", "EXAMPLE.NET.", "a.b.example.org"):
        assert settings.placeholder_host(name) is True, name
    for name in ("notexample.com", "example.community", "example.com.operator.net"):
        assert settings.placeholder_host(name) is False, name


# ---- a loopback URL with a bind beyond the local machine is warned ----------------------------------


REAL_RESOURCE = "https://surface.operator-domain.net/mcp"


def loopback_case(variable: str) -> dict:
    changes: dict = {
        settings.RESOURCE_VARIABLE: REAL_RESOURCE,
        settings.ALLOWED_HOSTS_VARIABLE: "surface.operator-domain.net",
    }
    if variable == settings.RESOURCE_VARIABLE:
        changes[variable] = "http://127.0.0.1:8000/mcp"
        changes[settings.ALLOWED_HOSTS_VARIABLE] = None
    elif variable == settings.ISSUER_VARIABLE:
        changes[variable] = "http://localhost:9000"
    else:
        changes[variable] = "http://[::1]:9000/jwks"
        changes[settings.TOKEN_HOOK_VARIABLE] = None
    return changes


@pytest.mark.parametrize(
    "variable",
    [settings.RESOURCE_VARIABLE, settings.ISSUER_VARIABLE, settings.JWKS_VARIABLE],
)
def test_F14_a_loopback_url_with_a_wider_bind_starts_with_a_warning_naming_it(
    variable, tmp_path, monkeypatch, capsys
):
    wide = {**loopback_case(variable), settings.HOST_VARIABLE: "0.0.0.0"}
    app, code, err = started_from(hosted_env(tmp_path, 8000, **wide), monkeypatch, capsys)
    assert code == 0 and app is not None, err
    warned = [
        line for line in err.splitlines() if line.startswith("WARNING:") and "container" in line
    ]
    assert len(warned) == 1 and variable in warned[0] and len(warned[0]) < 1024, err
    narrow = {**loopback_case(variable), settings.HOST_VARIABLE: "127.0.0.1"}
    app, code, err = started_from(hosted_env(tmp_path, 8000, **narrow), monkeypatch, capsys)
    assert code == 0 and app is not None and "container" not in err, err


def test_F14_real_urls_with_a_wider_bind_start_without_the_loopback_warning(
    tmp_path, monkeypatch, capsys
):
    env = hosted_env(
        tmp_path,
        8000,
        **{
            settings.RESOURCE_VARIABLE: REAL_RESOURCE,
            settings.ALLOWED_HOSTS_VARIABLE: "surface.operator-domain.net",
            settings.HOST_VARIABLE: "0.0.0.0",
        },
    )
    app, code, err = started_from(env, monkeypatch, capsys)
    assert code == 0 and app is not None and "container" not in err, err


# ---- one line means under 1 KiB in bytes; every URL refusal names its variable ----------------------


def lines_fit(err: str) -> bool:
    return all(len(line.encode("utf-8")) < 1024 for line in err.splitlines())


@pytest.mark.parametrize(
    "variable",
    [
        settings.TOKEN_HOOK_VARIABLE,
        settings.SURFACE_VARIABLE,
        settings.STORE_VARIABLE,
        settings.ENTRY_VARIABLE,
        settings.INSTANCE_VARIABLE,
        settings.ALLOWED_HOSTS_VARIABLE,
    ],
)
def test_F14_a_line_at_start_is_under_1_kib_in_bytes_for_any_script(
    variable, tmp_path, monkeypatch, capsys
):
    wide = " ".join(["\u6f22\u5b57\u6f22\u5b57"] * 3000)
    value = ("/" + wide) if variable == settings.STORE_VARIABLE else wide
    changes = {variable: value}
    if variable == settings.SURFACE_VARIABLE:
        changes[settings.STORE_VARIABLE] = None
    _app, _code, err = started_or_raised(hosted_env(tmp_path, 8000, **changes), monkeypatch, capsys)
    assert lines_fit(err), [len(line.encode()) for line in err.splitlines()]


def test_F14_an_unknown_option_is_one_line_under_1_kib(capsys):
    code = entry.main(["--" + "\u6f22" * 5000], {})
    err = capsys.readouterr().err
    assert code == 2 and one_bounded_line(err) and lines_fit(err), len(err.encode())


def test_F14_many_short_words_are_still_cut(tmp_path, monkeypatch, capsys):
    _app, _code, err = started_or_raised(
        hosted_env(tmp_path, 8000, **{settings.INSTANCE_VARIABLE: "i " * 10**5}),
        monkeypatch,
        capsys,
    )
    assert lines_fit(err), max(len(line.encode()) for line in err.splitlines())


def test_F14_the_unexpected_failure_line_keeps_its_message(tmp_path, monkeypatch, capsys):
    def broken(s):
        raise RuntimeError(f"names {settings.STORE_VARIABLE}")

    monkeypatch.setattr(operator, "surface", broken)
    _app, code, err = started_from(hosted_env(tmp_path, 8000), monkeypatch, capsys)
    assert code == 2 and settings.STORE_VARIABLE in err, err


@pytest.mark.parametrize("bind", ["::", "192.168.1.5", "surface-host"])
def test_F14_any_wider_bind_warns_of_a_loopback_url(bind, tmp_path, monkeypatch, capsys):
    changes = {**loopback_case(settings.ISSUER_VARIABLE), settings.HOST_VARIABLE: bind}
    _app, code, err = started_from(hosted_env(tmp_path, 8000, **changes), monkeypatch, capsys)
    assert code == 0 and sum("container" in line for line in err.splitlines()) == 1, err


@pytest.mark.parametrize(
    "variable, value, identities",
    [
        (settings.RESOURCE_VARIABLE, "https://[fe80::1%25en0]/mcp", None),
        (settings.ISSUER_VARIABLE, "https://[fe80::1%25en0]", None),
        (settings.ISSUER_VARIABLE, "https://[fe80::1%25en0]", "1"),
        (settings.ISSUER_VARIABLE, "https://issuer\u2024invalid", "1"),
        (settings.JWKS_VARIABLE, "https://[fe80::1%25en0]/jwks", None),
        (settings.JWKS_VARIABLE, "https://[fe80::1%25en0]/jwks", "1"),
        (settings.JWKS_VARIABLE, "https://keys\u2024invalid/jwks", "1"),
        (settings.ISSUER_VARIABLE, "https://example%2Ecom", None),
        (settings.RESOURCE_VARIABLE, "https://surface%2Eoperator-domain.net/mcp", None),
        (settings.JWKS_VARIABLE, "https://example%2Ecom/jwks", None),
        (settings.ISSUER_VARIABLE, "https://a\u202eb.operator-domain.net", None),
        (settings.ISSUER_VARIABLE, "https://a\u200fb.operator-domain.net", None),
        (settings.ISSUER_VARIABLE, "https://\u200cfail.ir", None),
        (settings.ISSUER_VARIABLE, "https://fail\u200c.ir", None),
        (settings.ISSUER_VARIABLE, "https://a\u200c\u200cb.ir", None),
        (settings.ISSUER_VARIABLE, "https://fa\u200cil.ir", None),
        (settings.RESOURCE_VARIABLE, "https://fa\u200cil.ir/mcp", None),
        (settings.JWKS_VARIABLE, "https://fa\u200cil.ir/jwks", None),
    ],
)
def test_F14_every_url_refusal_names_its_variable(
    variable, value, identities, tmp_path, monkeypatch, capsys
):
    changes = {variable: value, settings.TEST_IDENTITIES_VARIABLE: identities}
    if identities:
        changes[settings.RESOURCE_VARIABLE] = "https://surface.test:8443/mcp"
    if variable == settings.JWKS_VARIABLE:
        changes[settings.TOKEN_HOOK_VARIABLE] = None
    app, code, err = started_from(hosted_env(tmp_path, 8000, **changes), monkeypatch, capsys)
    assert app is None and code == 2 and one_bounded_line(err), err
    assert variable in err and "cannot start" not in err, err


@pytest.mark.parametrize(
    "variable",
    [settings.RESOURCE_VARIABLE, settings.ISSUER_VARIABLE, settings.JWKS_VARIABLE],
)
@pytest.mark.parametrize(
    "host",
    ["\u0646\u0627\u0645\u0647\u200c\u0627\u06cc.ir", "b\u00fccher.operator.net"],
)
def test_F14_an_internationalised_host_with_a_lawful_joiner_is_taken(
    variable, host, tmp_path, monkeypatch, capsys
):
    changes = {variable: f"https://{host}/x"}
    if variable == settings.RESOURCE_VARIABLE:
        changes[settings.ALLOWED_HOSTS_VARIABLE] = "surface.operator-domain.net"
    if variable == settings.JWKS_VARIABLE:
        changes[settings.TOKEN_HOOK_VARIABLE] = None
    app, code, err = started_from(hosted_env(tmp_path, 8000, **changes), monkeypatch, capsys)
    assert code == 0 and app is not None, err


# ---- what an unauthenticated client sends is never logged raw ---------------------------------------


def records_fit(caplog) -> bool:
    for record in caplog.records:
        text = record.getMessage()
        if len(text.encode("utf-8")) >= 1024 or not text.isprintable():
            return False
    return True


def test_F14_a_huge_or_unprintable_host_or_origin_is_never_logged_raw(caplog):
    caplog.set_level(logging.DEBUG)
    h, _port = _served()
    junk = b"h" * 15000 + b"\x85" + b"h" * 10
    with h:
        accept = {"Accept": "application/json, text/event-stream"}
        body = {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
        got = httpx.post(h.base + sdk.PATH, json=body, headers={**accept, "Host": junk}, timeout=10)
        assert got.status_code in (400, 421)
        origin = b"http://" + junk
        got = httpx.post(
            h.base + sdk.PATH, json=body, headers={**accept, "Origin": origin}, timeout=10
        )
        assert got.status_code in (400, 403)
    security = [r for r in caplog.records if r.name == "mcp.server.transport_security"]
    assert security, "the SDK's host check logged nothing"
    assert records_fit(caplog), [len(r.getMessage()) for r in caplog.records]


def test_F14_an_access_log_line_is_bounded_and_printable(caplog):
    _served()
    access = logging.getLogger("uvicorn.access")
    access.addHandler(caplog.handler)
    try:
        caplog.set_level(logging.INFO, logger="uvicorn.access")
        access.info(
            '%s - "%s %s HTTP/%s" %d', "127.0.0.1:1", "GET", "/" + "p" * 15000 + "\x85", "1.1", 404
        )
    finally:
        access.removeHandler(caplog.handler)
    assert caplog.records and records_fit(caplog), [len(r.getMessage()) for r in caplog.records]

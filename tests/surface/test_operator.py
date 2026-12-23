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

import json
import re

import pytest
from byoo_surface.mcp import settings
from byoo_surface.mcp.settings import SettingsError
from entry_standin import entry
from surface_kit import ISSUER, ROOT

OPERATOR_ISSUER = "https://id.surface-operator.net"


"""The issuer of the hosted settings here: a real-looking name, as a hosted service's must be."""


CURRENT_ISSUER = [ISSUER]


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
    """The settings alone, as the entry point reads them: no app is built."""
    code = entry.main([], env)
    return (object() if code == 0 else None), code, capsys.readouterr().err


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


# ---- the hosted-form marker -------------------------------------------------------------------------


def test_R18_the_hosted_form_marker_is_registered(pytestconfig):
    names = [m.split(":")[0].strip() for m in pytestconfig.getini("markers")]
    assert "hosted" in names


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


def test_F14_many_short_words_are_still_cut(tmp_path, monkeypatch, capsys):
    _app, _code, err = started_or_raised(
        hosted_env(tmp_path, 8000, **{settings.INSTANCE_VARIABLE: "i " * 10**5}),
        monkeypatch,
        capsys,
    )
    assert lines_fit(err), max(len(line.encode()) for line in err.splitlines())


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

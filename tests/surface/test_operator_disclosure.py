"""The seventh review of the hosted entry point, kept as tests: what the service publishes or writes about
its own settings.

A resource or issuer URL is published to any client (the protected-resource metadata, every 401's
WWW-Authenticate), so one holding a user name, a password, a query or a fragment is refused at start, naming
the variable and never the value. A refusal of the command line names at most an option of the service,
never a value given. The full log detail is taken only when the resource and the bind address are both the
local machine. The service's own loggers are a closed set: a logger under the service's name that is not one
of them (an operator's token hook, say) is any other logger. An empty entry is reported against the entry.
"""

from __future__ import annotations

import contextlib
import io
import logging
import re
from pathlib import Path

import pytest
from byoo_surface.mcp import __main__ as entry
from byoo_surface.mcp import lines, settings
from test_operator import hosted_env

C = "CANARYSECRET0042"


SOURCE = Path(__file__).resolve().parents[2] / "packages" / "byoo-surface" / "src" / "byoo_surface"


def _resolve(tmp_path, **changes):
    env = hosted_env(tmp_path, 8000, **{settings.ALLOWED_HOSTS_VARIABLE: None, **changes})
    return settings.settings([], env)


def _main(argv, env) -> tuple[object, str]:
    """The entry point over `argv` and `env`, serving nothing; its status and what it wrote."""
    err = io.StringIO()
    with pytest.MonkeyPatch.context() as mp, contextlib.redirect_stderr(err):
        mp.setattr(entry.sdk, "run_http", lambda app, host, port: None)
        code = entry.main(argv, env)
    return code, err.getvalue()


# ---- (1) the full log detail: the resource and the bind address on the local machine --------------------


def test_U13_full_detail_is_refused_on_a_reserved_test_name_even_with_test_identities(tmp_path):
    with pytest.raises(settings.SettingsError, match=settings.LOG_DETAIL_VARIABLE):
        _resolve(
            tmp_path,
            **{
                settings.RESOURCE_VARIABLE: "https://svc.test/mcp",
                settings.TEST_IDENTITIES_VARIABLE: "1",
                settings.LOG_DETAIL_VARIABLE: "full",
            },
        )


@pytest.mark.parametrize(
    "bind", ["0.0.0.0", "::", "192.0.2.1", "10.0.0.7", "fe80::1", "surface-host"]
)
def test_U13_full_detail_is_refused_when_the_service_binds_beyond_the_local_machine(tmp_path, bind):
    with pytest.raises(settings.SettingsError, match=settings.LOG_DETAIL_VARIABLE) as refused:
        _resolve(tmp_path, **{settings.LOG_DETAIL_VARIABLE: "full", settings.HOST_VARIABLE: bind})
    assert settings.HOST_VARIABLE in str(refused.value)


@pytest.mark.parametrize("bind", ["127.0.0.1", "127.0.0.2", "::1", "localhost"])
def test_U13_full_detail_is_taken_when_the_resource_and_the_bind_address_are_local(tmp_path, bind):
    s = _resolve(tmp_path, **{settings.LOG_DETAIL_VARIABLE: "full", settings.HOST_VARIABLE: bind})
    assert s.log_detail == lines.FULL


# ---- (2) a published URL holds no user name, password, query or fragment ------------------------------


PUBLISHED_UNFIT = {
    "user and password": f"https://user:{C}@surface.operator-domain.net/mcp",
    "user": f"https://{C}@surface.operator-domain.net/mcp",
    "empty user": "https://@surface.operator-domain.net/mcp",
    "query": f"https://surface.operator-domain.net/mcp?token={C}",
    "empty query": "https://surface.operator-domain.net/mcp?",
    "fragment": f"https://surface.operator-domain.net/mcp#{C}",
    "empty fragment": "https://surface.operator-domain.net/mcp#",
}


@pytest.mark.parametrize("variable", [settings.RESOURCE_VARIABLE, settings.ISSUER_VARIABLE])
@pytest.mark.parametrize("kind", sorted(PUBLISHED_UNFIT))
def test_U13_a_published_url_with_credentials_a_query_or_a_fragment_is_refused(
    tmp_path, variable, kind
):
    with pytest.raises(settings.SettingsError, match=variable) as refused:
        _resolve(tmp_path, **{variable: PUBLISHED_UNFIT[kind]})
    assert C not in str(refused.value)


@pytest.mark.parametrize("variable", [settings.RESOURCE_VARIABLE, settings.ISSUER_VARIABLE])
@pytest.mark.parametrize("kind", sorted(PUBLISHED_UNFIT))
def test_U13_the_refusal_of_a_published_url_is_one_line_with_no_value(tmp_path, variable, kind):
    env = hosted_env(
        tmp_path, 8000, **{settings.ALLOWED_HOSTS_VARIABLE: None, variable: PUBLISHED_UNFIT[kind]}
    )
    code, err = _main([], env)
    assert code == entry.REFUSED and len(err.splitlines()) == 1 and variable in err, err
    assert C not in err, err


@pytest.mark.parametrize(
    "url",
    [
        f"https://user:{C}@keys.operator-domain.net/jwks",
        f"https://keys.operator-domain.net/jwks?token={C}",
        f"https://keys.operator-domain.net/jwks#{C}",
    ],
)
def test_U13_a_key_set_url_with_a_credential_is_never_written(tmp_path, url):
    """The key set URL is fetched, never published; whether taken or refused, no line shows its value."""
    env = hosted_env(
        tmp_path,
        8000,
        **{
            settings.ALLOWED_HOSTS_VARIABLE: None,
            settings.TOKEN_HOOK_VARIABLE: None,
            settings.JWKS_VARIABLE: url,
        },
    )
    caught = []
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(entry.sdk, "run_http", lambda app, host, port: caught.append(port))
        code, err = _main([], env)
    assert code in (0, entry.REFUSED), err
    assert C not in err, err


# ---- (3) a refusal of the command line never echoes a value --------------------------------------------


ARGV = {
    "unrecognised option and its value": [
        "--jwks-urll",
        f"https://user:{C}@keys.operator-domain.net/jwks?token={C}",
    ],
    "unrecognised after a value given with =": [f"--issuer=https://user:{C}@x", "--bogus"],
    "an unknown option": [f"--{C}"],
    "an unknown option with a value": [f"--{C}={C}"],
    "a positional value": [C],
    "a value given to a switch": [f"--http={C}"],
    "an ambiguous prefix with a value": [f"--ho={C}"],
    "an ambiguous prefix": ["--ho", C],
    "a port that is not a number": ["--port", C],
    "a port with =": [f"--port={C}"],
    "an option missing its value": ["--issuer"],
    "an option missing its value before another": ["--issuer", "--resource", C, C],
    "a single dash": [f"-{C}"],
    "a lone dash and a value": ["-", C],
    "after the end of options": ["--", C],
}


KNOWN = {o.flag for o in settings.OPTIONS} | {"--help"}


@pytest.mark.parametrize("kind", sorted(ARGV))
def test_U13_a_refusal_of_the_command_line_never_echoes_a_value(tmp_path, kind):
    code, err = _main(ARGV[kind], hosted_env(tmp_path, 8000))
    assert code == entry.REFUSED and len(err.splitlines()) == 1, err
    assert C not in err and C.lower() not in err.lower(), err
    named = set(re.findall(r"--?[A-Za-z0-9][A-Za-z0-9_-]*", err))
    assert named <= KNOWN, (sorted(named - KNOWN), err)


NOT_UNDERSTOOD = "byoo_surface.mcp: the command line is not understood: see --help\n"


REFUSAL = {
    "unrecognised option and its value": NOT_UNDERSTOOD,
    "unrecognised after a value given with =": NOT_UNDERSTOOD,
    "an unknown option": NOT_UNDERSTOOD,
    "an unknown option with a value": NOT_UNDERSTOOD,
    "a positional value": NOT_UNDERSTOOD,
    "a value given to a switch": (
        "byoo_surface.mcp: the command line is not understood (--http): see --help\n"
    ),
    "a port that is not a number": (
        "byoo_surface.mcp: BYOO_SURFACE_PORT (--port) is a port number from 0 to 65535\n"
    ),
    "a port with =": (
        "byoo_surface.mcp: BYOO_SURFACE_PORT (--port) is a port number from 0 to 65535\n"
    ),
    "an option missing its value": (
        "byoo_surface.mcp: the command line is not understood (--issuer): see --help\n"
    ),
    "an option missing its value before another": (
        "byoo_surface.mcp: the command line is not understood (--issuer): see --help\n"
    ),
    "a single dash": NOT_UNDERSTOOD,
    "a lone dash and a value": NOT_UNDERSTOOD,
    "after the end of options": NOT_UNDERSTOOD,
    "an ambiguous prefix with a value": NOT_UNDERSTOOD,
    "an ambiguous prefix": NOT_UNDERSTOOD,
}
"""The exact line of each refusal: the option it names (only an option of the service, never a value) or none."""


def test_U13_every_command_line_refusal_has_its_line():
    assert set(REFUSAL) == set(ARGV)


@pytest.mark.parametrize("kind", sorted(ARGV))
def test_U13_a_refusal_of_the_command_line_is_this_line_exactly(tmp_path, kind):
    code, err = _main(ARGV[kind], hosted_env(tmp_path, 8000))
    assert code == entry.REFUSED and err == REFUSAL[kind], err


def test_U13_help_shows_no_value_of_the_environment(tmp_path):
    env = {
        o.variable: "1" if o.switch or o.flag == "--port" else f"{C}{i}"
        for i, o in enumerate(settings.OPTIONS)
    }
    out = io.StringIO()
    with contextlib.redirect_stdout(out), pytest.raises(SystemExit) as stopped:
        entry.parser(env).parse_args(["--help"])
    assert stopped.value.code == 0
    assert out.getvalue() and C not in out.getvalue(), out.getvalue()[-400:]


# ---- (4) the service's own loggers are a closed set ----------------------------------------------------


def _loggers_made() -> set[str]:
    made = set()
    for path in SOURCE.rglob("*.py"):
        for argument in re.findall(r"getLogger\(([^)]*)\)", path.read_text(encoding="utf-8")):
            text = argument.strip()
            if not text:
                continue  # the root logger
            literal = re.fullmatch(r"""(["'])([A-Za-z0-9_.]+)\1""", text)
            assert literal, f"{path.name}: a logger named by {text!r}, not by a literal name"
            made.add(literal.group(2))
    return made


def test_U13_every_logger_the_service_makes_is_registered_as_its_own():
    registered = getattr(lines, "OWN_LOGGERS", None)
    assert registered is not None, "no closed set of the service's own loggers"
    made = _loggers_made()
    assert made, "no logger found in the source"
    assert made == set(registered), (sorted(made), sorted(registered))
    assert all(lines.own(name) for name in made)


@pytest.mark.parametrize(
    "name",
    [
        "byoo_surface",
        "byoo_surface.hook",
        "byoo_surface.mcp.hook",
        "byoo_surface.mcpx",
        "byoo_surface_x",
    ],
)
def test_U13_a_logger_under_the_service_s_name_that_is_not_its_own_is_any_other_logger(name):
    assert not lines.own(name)


def test_U13_a_record_of_a_logger_under_the_service_s_name_is_written_as_an_event():
    logger = logging.getLogger("byoo_surface.hook")
    record = logger.makeRecord("byoo_surface.hook", logging.WARNING, "x", 1, "saw %s", (C,), None)
    shown = lines.bounded(record, lines.FIXED)
    assert C not in str(shown.getMessage()), shown.getMessage()
    assert "event=" in shown.getMessage()


# ---- (5) an empty entry is reported against the entry --------------------------------------------------


def test_U13_an_empty_entry_for_an_instance_not_started_names_the_entry(tmp_path):
    code, err = _main([], hosted_env(tmp_path, 8000, **{settings.ENTRY_VARIABLE: ""}))
    assert code == entry.REFUSED and len(err.splitlines()) == 1, err
    assert settings.ENTRY_VARIABLE in err and settings.INSTANCE_VARIABLE not in err, err


def test_U13_a_missing_entry_for_an_instance_not_started_names_the_entry(tmp_path):
    code, err = _main([], hosted_env(tmp_path, 8000, **{settings.ENTRY_VARIABLE: None}))
    assert code == entry.REFUSED and settings.ENTRY_VARIABLE in err, err


# ---- (6) an abbreviation of an option is not that option ------------------------------------------------


@pytest.mark.parametrize(
    "argv",
    [
        ["--ho", "127.0.0.1"],
        ["--por", "8123"],
        ["--res", "https://surface.operator-domain.net/mcp"],
        ["--iss", "https://id.operator-domain.net"],
        ["--htt"],
        ["--surf", "surface_kit:surface"],
    ],
)
def test_U13_an_abbreviation_of_an_option_is_not_that_option(argv):
    """A prefix of an option, given a value that option would take, must not be read as that option: it is
    refused like any other option the service does not have."""
    with pytest.raises(settings.SettingsError):
        entry.parser({}).parse_args(argv)

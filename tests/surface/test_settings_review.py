"""The review of the settings, kept as tests: the numbers' limits, the log detail's exact word, a setting that
holds a control character (every kind of setting), and the allowed host and origin lists' refusals.

What each group holds, stated once:

- the key grace is a whole number of seconds from 0 to 86400: 86400 is taken, 86401 is refused, and 0 is
  taken and kept as 0 (the fail-closed value), never read as unset;
- the log detail is exactly `fixed` or `full`: another case or a space around it is refused by the rule of
  the word itself (read with a local resource and a local bind, where the other rule for `full` cannot fire);
- any setting holding a control character, a separator or a bidirectional control is refused by name with
  the one rule, whatever its kind (a switch, a port, a number, a word, a text), at either end or inside;
- a number's text is a run of at most `NUMBER_TEXT_LIMIT` digits, however many leading zeros it has, and its
  value is judged after that; a longer text is refused as too long, never parsed;
- a refusal of an allowed host or origin shows no user name or password and is one bounded line.
"""

from __future__ import annotations

import pytest
from byoo_surface.mcp import settings
from test_operator import hosted_env
from test_operator_probes import probe_env

SECRET = "SECRET-7d41"

CONTROLS = ["\n", "\r", "\t", "\x00", "\x1b", "\u2028"]

UNUSABLE = "holds a character that cannot be printed or used"


def _env(tmp_path, **changes) -> dict[str, str]:
    return hosted_env(tmp_path, 8000, **changes)


def _taken(env, argv=()) -> settings.Settings:
    try:
        return settings.settings(list(argv), env)
    except settings.SettingsError as refused:
        raise AssertionError(f"refused, but must be taken: {str(refused)[:300]}") from None


def _refused(env, argv=()) -> str:
    with pytest.raises(settings.SettingsError) as refused:
        settings.settings(list(argv), env)
    text = str(refused.value)
    assert len(text.splitlines()) == 1 and len(text.encode("utf-8")) < 1024, text[:300]
    assert text.isprintable(), text[:300]
    return text


# ---- the key grace -------------------------------------------------------------------------------------


@pytest.mark.parametrize("text, seconds", [("86400", 86400), ("0", 0), ("1", 1), ("900", 900)])
def test_the_key_grace_is_taken_from_zero_to_the_cap(tmp_path, text, seconds):
    got = _taken(_env(tmp_path, **{settings.KEY_GRACE_VARIABLE: text}))
    assert got.key_grace == seconds


def test_a_grace_of_zero_is_kept_as_zero_not_the_default(tmp_path):
    got = _taken(_env(tmp_path, **{settings.KEY_GRACE_VARIABLE: "0"}))
    assert got.key_grace == 0 and got.key_grace != settings.KEY_GRACE
    by_option = _taken(_env(tmp_path), ["--key-grace-seconds", "0"])
    assert by_option.key_grace == 0


@pytest.mark.parametrize("text", ["86401", "100000", "-1", "1.5", "1e3", "ten", "\u0661"])
def test_a_grace_past_the_cap_or_not_a_whole_number_is_refused_by_name(tmp_path, text):
    shown = _refused(_env(tmp_path, **{settings.KEY_GRACE_VARIABLE: text}))
    assert settings.KEY_GRACE_VARIABLE in shown


def test_the_cap_is_the_documented_one():
    assert settings.KEY_GRACE_CAP == 86400


# ---- the log detail's exact word -----------------------------------------------------------------------


LOCAL = {settings.HOST_VARIABLE: "127.0.0.1"}


@pytest.mark.parametrize(
    "text", ["FULL", " full ", "Full", "fULL", "full ", " full", "fixed ", "FIXED"]
)
def test_the_log_detail_is_exactly_fixed_or_full_with_a_local_pair(tmp_path, text):
    env = _env(tmp_path, **LOCAL, **{settings.LOG_DETAIL_VARIABLE: text})
    shown = _refused(env)
    assert settings.LOG_DETAIL_VARIABLE in shown
    assert "`fixed` (the default) or `full`" in shown, shown
    assert "local machine" not in shown, shown


@pytest.mark.parametrize("text", ["full", "fixed"])
def test_the_exact_log_detail_is_taken_with_a_local_pair(tmp_path, text):
    env = _env(tmp_path, **LOCAL, **{settings.LOG_DETAIL_VARIABLE: text})
    assert _taken(env).log_detail == text


# ---- a control character in any kind of setting --------------------------------------------------------


def _spelled(base: str, control: str, where: str) -> str:
    return {
        "after": base + control,
        "before": control + base,
        "inside": base[:1] + control + base[1:],
    }[where]


KINDS = {
    "a switch": (settings.HTTP_VARIABLE, "true"),
    "a switch off": (settings.TEST_IDENTITIES_VARIABLE, "false"),
    "a port": (settings.PORT_VARIABLE, "8000"),
    "a number of seconds": (settings.KEY_GRACE_VARIABLE, "900"),
    "the log detail": (settings.LOG_DETAIL_VARIABLE, "fixed"),
    "a word": (settings.INSTANCE_VARIABLE, "crates-1"),
    "a text": (settings.STORE_VARIABLE, "/some/store"),
    "a bind address": (settings.HOST_VARIABLE, "127.0.0.1"),
    "a url": (settings.RESOURCE_VARIABLE, "http://127.0.0.1:8000/mcp"),
}


@pytest.mark.parametrize("where", ["after", "before", "inside"])
@pytest.mark.parametrize("control", CONTROLS, ids=[repr(c) for c in CONTROLS])
@pytest.mark.parametrize("kind", sorted(KINDS))
def test_a_setting_holding_a_control_character_is_refused_by_name_with_one_rule(
    tmp_path, kind, control, where
):
    variable, base = KINDS[kind]
    env = _env(tmp_path, **{variable: _spelled(base, control, where)})
    shown = _refused(env)
    assert variable in shown and UNUSABLE in shown, shown


@pytest.mark.parametrize("control", CONTROLS, ids=[repr(c) for c in CONTROLS])
def test_a_port_given_on_the_command_line_with_a_control_character_is_refused(tmp_path, control):
    shown = _refused(_env(tmp_path), ["--port", "80" + control])
    assert settings.PORT_VARIABLE in shown and UNUSABLE in shown, shown


@pytest.mark.parametrize("control", CONTROLS, ids=[repr(c) for c in CONTROLS])
def test_a_grace_given_on_the_command_line_with_a_control_character_is_refused(tmp_path, control):
    shown = _refused(_env(tmp_path), ["--key-grace-seconds", "5" + control])
    assert settings.KEY_GRACE_VARIABLE in shown and UNUSABLE in shown, shown


def test_a_switch_and_a_port_with_a_space_around_them_are_still_taken(tmp_path):
    env = _env(tmp_path, **{settings.PORT_VARIABLE: " 8001 ", settings.HTTP_VARIABLE: " true "})
    got = _taken(env)
    assert got.port == 8001 and got.http is True


# ---- one rule for a number's text ----------------------------------------------------------------------


NUMBERS = {
    "grace": (settings.KEY_GRACE_VARIABLE, "86400", lambda s: s.key_grace),
    "port": (settings.PORT_VARIABLE, "8000", lambda s: s.port),
}


@pytest.mark.parametrize("kind", sorted(NUMBERS))
@pytest.mark.parametrize("zeros", [1, 5, 6, 7, 8, 11])
def test_a_number_is_taken_with_any_count_of_leading_zeros_within_the_text_limit(
    tmp_path, kind, zeros
):
    variable, digits, value = NUMBERS[kind]
    text = "0" * zeros + digits
    assert len(text) <= settings.NUMBER_TEXT_LIMIT
    got = _taken(_env(tmp_path, **{variable: text}))
    assert value(got) == int(digits)


@pytest.mark.parametrize("kind", sorted(NUMBERS))
def test_a_text_of_only_zeros_is_zero_at_any_count_within_the_limit(tmp_path, kind):
    variable, _digits, value = NUMBERS[kind]
    for count in (1, 6, 7, settings.NUMBER_TEXT_LIMIT):
        got = _taken(_env(tmp_path, **{variable: "0" * count}))
        assert value(got) == 0, count


@pytest.mark.parametrize("kind", sorted(NUMBERS))
@pytest.mark.parametrize("count", [settings.NUMBER_TEXT_LIMIT + 1, 100, 5000, 10**6])
@pytest.mark.parametrize("digit", ["0", "9"])
def test_a_number_text_past_the_limit_is_refused_as_too_long_never_parsed(
    tmp_path, kind, count, digit
):
    variable, _digits, _value = NUMBERS[kind]
    shown = _refused(_env(tmp_path, **{variable: digit * count}))
    assert variable in shown, shown


@pytest.mark.parametrize("kind", sorted(NUMBERS))
def test_a_long_number_text_given_on_the_command_line_is_refused_not_a_crash(tmp_path, kind):
    variable, _digits, _value = NUMBERS[kind]
    flag = "--port" if kind == "port" else "--key-grace-seconds"
    shown = _refused(_env(tmp_path), [flag, "0" * 10**6])
    assert variable in shown, shown


def test_a_port_past_65535_is_refused_however_it_is_spelled(tmp_path):
    for text in ("65536", "0000065536", "99999"):
        shown = _refused(_env(tmp_path, **{settings.PORT_VARIABLE: text}))
        assert settings.PORT_VARIABLE in shown
    assert _taken(_env(tmp_path, **{settings.PORT_VARIABLE: "65535"})).port == 65535


# ---- the allowed host and origin lists' refusals -------------------------------------------------------


LISTS = {
    "host": (settings.ALLOWED_HOSTS_VARIABLE, "{}"),
    "origin": (settings.ALLOWED_ORIGINS_VARIABLE, "https://{}"),
}


@pytest.mark.parametrize("kind", sorted(LISTS))
@pytest.mark.parametrize(
    "shape", ["user:{s}@host.operator-domain.net", "{s}@host.operator-domain.net", "u:{s}@h:8443"]
)
def test_a_refused_entry_with_a_user_name_or_password_never_shows_it(tmp_path, kind, shape):
    variable, form = LISTS[kind]
    entry = form.format(shape.format(s=SECRET))
    shown = _refused(_env(tmp_path, **{variable: f"good.operator-domain.net,{entry}"}))
    assert variable in shown and SECRET not in shown and "@" not in shown, shown


@pytest.mark.parametrize("kind", sorted(LISTS))
def test_a_refused_entry_is_shown_bounded_on_one_line(tmp_path, kind):
    variable, form = LISTS[kind]
    entry = form.format("a" * 10**6)
    shown = _refused(_env(tmp_path, **{variable: entry}))
    assert variable in shown and "a" * 300 not in shown, shown[:300]


@pytest.mark.parametrize("kind", sorted(LISTS))
def test_a_repeated_long_entry_is_refused_in_one_bounded_line(tmp_path, kind):
    variable, form = LISTS[kind]
    entry = form.format(".".join(["a"] * 30000))
    shown = _refused(_env(tmp_path, **{variable: f"{entry},{entry}"}))
    assert variable in shown and "twice" in shown, shown[:300]


@pytest.mark.parametrize("kind", sorted(LISTS))
def test_a_refused_entry_is_still_named_when_it_is_short_and_plain(tmp_path, kind):
    variable, form = LISTS[kind]
    entry = form.format("bad host")
    shown = _refused(_env(tmp_path, **{variable: entry}))
    assert variable in shown and "bad host" in shown, shown


# ---- a key set URL with a user name or password; an empty port ------------------------------------------


KEYSET_SHAPES = [
    "https://user:{s}@keys.operator-domain.net/jwks",
    "https://{s}@keys.operator-domain.net/jwks",
    "https://:{s}@keys.operator-domain.net/jwks",
    "http://u:{s}@127.0.0.1:9/jwks",
]


def _no_secret_anywhere(refused: settings.SettingsError, secret: str) -> None:
    assert secret not in str(refused) and secret not in repr(refused), str(refused)[:300]
    assert all(secret not in str(a) for a in refused.args)
    assert refused.__cause__ is None
    context = refused.__context__
    assert context is None or secret not in f"{context} {context!r}", repr(context)[:300]


@pytest.mark.parametrize("shape", KEYSET_SHAPES)
def test_a_key_set_url_with_a_user_name_or_password_is_refused_by_name_never_shown(
    tmp_path, shape, caplog
):
    env = probe_env(tmp_path, **{settings.JWKS_VARIABLE: shape.format(s=SECRET)})
    with caplog.at_level(0), pytest.raises(settings.SettingsError) as refused:
        settings.settings([], env)
    text = _refused(env)
    assert settings.JWKS_VARIABLE in text and "user name or password" in text, text
    _no_secret_anywhere(refused.value, SECRET)
    assert SECRET not in caplog.text


@pytest.mark.parametrize("shape", KEYSET_SHAPES)
def test_a_key_set_url_with_a_user_name_or_password_is_not_shown_by_the_entry_point(
    tmp_path, shape, monkeypatch, capsys
):
    from test_operator import started_or_raised

    env = probe_env(tmp_path, **{settings.JWKS_VARIABLE: shape.format(s=SECRET)})
    _app, code, err = started_or_raised(env, monkeypatch, capsys)
    assert code == 2 and len(err.splitlines()) == 1 and SECRET not in err, err
    assert settings.JWKS_VARIABLE in err, err


def test_a_key_set_url_without_a_user_name_is_still_taken(tmp_path):
    env = probe_env(
        tmp_path, **{settings.JWKS_VARIABLE: "https://keys.operator-domain.net:8443/jwks?v=1"}
    )
    assert _taken(env).jwks_url == "https://keys.operator-domain.net:8443/jwks?v=1"


EMPTY_PORTS = {
    settings.RESOURCE_VARIABLE: "https://surface.operator-domain.net:/mcp",
    settings.ISSUER_VARIABLE: "https://id.operator-domain.net:",
    settings.JWKS_VARIABLE: "https://keys.operator-domain.net:/jwks",
}


@pytest.mark.parametrize("variable", sorted(EMPTY_PORTS))
def test_an_empty_port_is_refused_in_every_url_as_a_port_that_is_not_a_number(tmp_path, variable):
    shown = _refused(probe_env(tmp_path, **{variable: EMPTY_PORTS[variable]}))
    assert variable in shown and "port that is not a number" in shown, shown


@pytest.mark.parametrize("variable", sorted(EMPTY_PORTS))
@pytest.mark.parametrize(
    "value", ["http://127.0.0.1:/mcp", "http://[::1]:/mcp", "http://localhost:"]
)
def test_an_empty_port_on_the_local_machine_is_refused_too(tmp_path, variable, value):
    shown = _refused(probe_env(tmp_path, **{variable: value}))
    assert variable in shown and "port that is not a number" in shown, shown


WITH_PORT = {
    settings.RESOURCE_VARIABLE: "https://surface.operator-domain.net:8443/mcp",
    settings.ISSUER_VARIABLE: "https://id.operator-domain.net:8443",
    settings.JWKS_VARIABLE: "https://keys.operator-domain.net:8443/jwks",
}


@pytest.mark.parametrize("variable", sorted(WITH_PORT))
def test_a_url_with_a_port_is_still_taken(tmp_path, variable):
    _taken(probe_env(tmp_path, **{variable: WITH_PORT[variable]}))


# ---- the number text's limit, in literals ---------------------------------------------------------------


def test_the_number_text_limit_is_sixteen():
    assert settings.NUMBER_TEXT_LIMIT == 16


LITERAL = {
    "port": (settings.PORT_VARIABLE, lambda s: s.port),
    "grace": (settings.KEY_GRACE_VARIABLE, lambda s: s.key_grace),
}


@pytest.mark.parametrize("kind", sorted(LITERAL))
@pytest.mark.parametrize("text, value", [("0" * 15 + "1", 1), ("0" * 16, 0)])
def test_a_sixteen_character_number_text_is_judged_by_its_value(tmp_path, kind, text, value):
    variable, read = LITERAL[kind]
    assert len(text) == 16
    assert read(_taken(_env(tmp_path, **{variable: text}))) == value


@pytest.mark.parametrize("kind", sorted(LITERAL))
@pytest.mark.parametrize("text", ["0" * 16 + "1", "0" * 17, "1" * 17])
def test_a_seventeen_character_number_text_is_refused_by_name_as_too_long(tmp_path, kind, text):
    variable, _read = LITERAL[kind]
    assert len(text) == 17
    shown = _refused(_env(tmp_path, **{variable: text}))
    assert variable in shown, shown
    if kind == "grace":
        assert "at most 16 characters" in shown, shown


@pytest.mark.parametrize("kind", sorted(LITERAL))
def test_sixteen_nines_are_refused_by_value_and_seventeen_by_length(tmp_path, kind):
    variable, _read = LITERAL[kind]
    for text in ("9" * 16, "1" * 16):
        shown = _refused(_env(tmp_path, **{variable: text}))
        assert variable in shown, shown


@pytest.mark.parametrize("flag", ["--port", "--key-grace-seconds"])
def test_the_limit_is_the_same_on_the_command_line(tmp_path, flag):
    assert _taken(_env(tmp_path), [flag, "0" * 15 + "1"])
    _refused(_env(tmp_path), [flag, "0" * 16 + "1"])

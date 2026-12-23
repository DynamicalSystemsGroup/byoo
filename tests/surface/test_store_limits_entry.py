"""The store's read limits (`BYOO_SURFACE_FILE_BYTES`, `BYOO_SURFACE_EXPANDED_VALUES`, `BYOO_SURFACE_LOCK_WAIT`)
through the hosted entry point as it starts from its settings: a valid variable reaches the store the service
serves from, and an invalid one stops the start with the one line every other refusal is (status 2, the
variable named, bounded), before anything is served."""

from __future__ import annotations

import pytest
from byoo_surface import forms
from byoo_surface.mcp import __main__ as entry
from byoo_surface.mcp import sdk, server, settings
from test_operator import hosted_env


def _started(tmp_path, monkeypatch, capsys, **changes):
    served: dict = {}
    real = server.hosted_app

    def hosted_app(service, *args, **kwargs):
        served["service"] = service
        return real(service, *args, **kwargs)

    monkeypatch.setattr(entry.server, "hosted_app", hosted_app)
    monkeypatch.setattr(sdk, "run_http", lambda app, host, port: served.update(ran=True))
    code = entry.main([], hosted_env(tmp_path, 8000, **changes))
    return code, capsys.readouterr().err, served


def test_a_limit_variable_reaches_the_store_the_service_serves_from(tmp_path, monkeypatch, capsys):
    code, err, served = _started(
        tmp_path,
        monkeypatch,
        capsys,
        BYOO_SURFACE_FILE_BYTES="777777",
        BYOO_SURFACE_EXPANDED_VALUES="999",
    )
    assert code == 0 and served.get("ran"), err
    store = served["service"].surface.store
    assert store.limits == forms.Limits(file_bytes=777777, expanded_values=999)


@pytest.mark.parametrize(
    "variable",
    ["BYOO_SURFACE_FILE_BYTES", "BYOO_SURFACE_EXPANDED_VALUES", "BYOO_SURFACE_LOCK_WAIT"],
)
@pytest.mark.parametrize("text", ["-1", "ten", "9" * 5000])
def test_an_invalid_limit_variable_stops_the_start_with_one_line_naming_it(
    tmp_path, monkeypatch, capsys, variable, text
):
    code, err, served = _started(tmp_path, monkeypatch, capsys, **{variable: text})
    assert code == entry.REFUSED and not served.get("ran"), err
    assert len(err.splitlines()) == 1 and len(err.encode("utf-8")) < 1024, err[:300]
    assert variable in err, err[:300]


def test_the_process_environment_is_read_when_no_environment_is_given(
    tmp_path, monkeypatch, capsys
):
    for key, value in hosted_env(tmp_path, 8000, BYOO_SURFACE_FILE_BYTES="-1").items():
        monkeypatch.setenv(key, value)
    monkeypatch.setattr(sdk, "run_http", lambda app, host, port: pytest.fail("served"))
    assert entry.main([]) == entry.REFUSED
    err = capsys.readouterr().err
    assert "BYOO_SURFACE_FILE_BYTES" in err and len(err.splitlines()) == 1, err
    assert settings.PORT_VARIABLE not in err

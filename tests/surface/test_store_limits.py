"""The git store's read limits: a file's size and a page's values once its YAML aliases are expanded.

Each limit is a named store setting with a default (`file_bytes`, `expanded_values`), given to the store in the
library, or by the variables `BYOO_SURFACE_FILE_BYTES` and `BYOO_SURFACE_EXPANDED_VALUES` to the command line
and to the MCP entry point. A file past a limit is refused on one line naming the file, the limit, its value
and the setting that raises it; a setting that is not a whole number in range is refused naming the setting
(or the variable). How deeply a read value nests stays fixed.
"""

from __future__ import annotations

import io
import json
import re
import time
from pathlib import Path

import pytest
from byoo_surface import forms
from byoo_surface.cli import main as cli_main
from byoo_surface.layer import store as layer_store
from byoo_surface.layer.refusals import Stop, SurfaceError
from byoo_surface.mcp import __main__ as mcp_main
from byoo_surface.stores import outside
from byoo_surface.stores.git import GitStore
from forms_kit import SCAT_FORM
from probes_kit import change_first, form_files, one_line, outsider, started
from support import budgets
from surface_kit import ANA, ROOT

PAGES = forms.resolve(SCAT_FORM)
MiB = 1024 * 1024


def _page(size: int) -> bytes:
    """A page of exactly `size` bytes."""
    head, tail = b"---\ntype: c\nv: '", b"'\n---\n"
    return head + b"x" * (size - len(head) - len(tail)) + tail


def _aliased(values: int) -> bytes:
    """A page whose record holds `values` values once its one alias is expanded: the record, its type, the
    anchored list of `each` texts, and a list holding that list twice (6 + 3 * each; `values` - 6 a multiple
    of 3)."""
    each = (values - 6) // 3
    assert 6 + 3 * each == values
    items = ", ".join("x" for _ in range(each))
    return f"---\ntype: c\na: &a [{items}]\nb: [*a, *a]\n---\n".encode()


def _bomb(levels: int, fan: int = 9) -> bytes:
    lines = ["---", "type: c", "l0: &l0 [x]"]
    for i in range(1, levels + 1):
        lines.append(f"l{i}: &l{i} [" + ", ".join(f"*l{i - 1}" for _ in range(fan)) + "]")
    lines.append("---")
    return "\n".join(lines).encode()


def _names_limit(text: str, setting: str, value: int) -> None:
    one_line(text)
    assert f"`{setting}`" in text and str(value) in text, text


# ---- the defaults --------------------------------------------------------------------------------------


def test_the_defaults_are_16_mib_a_file_and_100000_values_once_aliases_are_expanded(tmp_path):
    assert forms.Limits() == forms.Limits(file_bytes=16 * MiB, expanded_values=100_000)
    assert forms.FILE_BYTES == 16 * MiB and forms.NODES == 100_000
    assert GitStore(tmp_path / "s").limits == forms.Limits()
    assert forms.LIMIT_SETTINGS == ("file_bytes", "expanded_values")
    assert layer_store.LIMIT_VARIABLES == {
        "file_bytes": "BYOO_SURFACE_FILE_BYTES",
        "expanded_values": "BYOO_SURFACE_EXPANDED_VALUES",
        "lock_wait": "BYOO_SURFACE_LOCK_WAIT",
    }


def test_a_file_at_the_default_size_is_read_and_one_byte_more_is_refused_naming_the_setting():
    assert PAGES.read({"a.md": _page(16 * MiB)})["a.md"]["type"] == "c"
    with pytest.raises(ValueError) as refused:
        PAGES.read({"a.md": _page(16 * MiB + 1)})
    _names_limit(str(refused.value), "file_bytes", 16 * MiB)
    assert "`a.md`" in str(refused.value)


# ---- each setting raises and lowers its bound, at the codec ------------------------------------------------


@pytest.mark.parametrize("bound", [1000, 4096])
def test_a_lowered_file_bound_reads_a_file_just_under_and_refuses_one_just_over(bound):
    limits = forms.Limits(file_bytes=bound)
    assert PAGES.read({"a.md": _page(bound)}, limits=limits)["a.md"]["type"] == "c"
    with pytest.raises(ValueError) as refused:
        PAGES.read({"a.md": _page(bound + 1)}, limits=limits)
    _names_limit(str(refused.value), "file_bytes", bound)


def test_a_raised_file_bound_reads_a_file_past_the_default():
    limits = forms.Limits(file_bytes=17 * MiB)
    assert PAGES.read({"a.md": _page(16 * MiB + 1)}, limits=limits)["a.md"]["type"] == "c"


def test_a_lowered_file_bound_holds_for_turtle_too():
    turtle = forms.resolve(__import__("forms_kit").ANT_FORM)
    text = b"<urn:x:a> <urn:x:p> 'x' .\n" + b"#" * 200 + b"\n"
    assert turtle.read({"x.ttl": text}, limits=forms.Limits(file_bytes=len(text))) == {}
    with pytest.raises(ValueError) as refused:
        turtle.read({"x.ttl": text}, limits=forms.Limits(file_bytes=len(text) - 1))
    _names_limit(str(refused.value), "file_bytes", len(text) - 1)


@pytest.mark.parametrize("bound", [42, 501])
def test_a_lowered_value_bound_reads_a_page_just_under_and_refuses_one_just_over(bound):
    limits = forms.Limits(expanded_values=bound)
    assert PAGES.read({"a.md": _aliased(bound)}, limits=limits)["a.md"]["type"] == "c"
    with pytest.raises(ValueError) as refused:
        PAGES.read({"a.md": _aliased(bound + 3)}, limits=limits)
    _names_limit(str(refused.value), "expanded_values", bound)
    assert "`a.md`" in str(refused.value)


def test_a_raised_value_bound_reads_a_small_alias_bomb_without_hanging():
    began = time.monotonic()
    with pytest.raises(ValueError) as refused:
        PAGES.read({"a.md": _bomb(6)})  # about 1.3 million values: past the default
    _names_limit(str(refused.value), "expanded_values", forms.NODES)
    got = PAGES.read({"a.md": _bomb(6)}, limits=forms.Limits(expanded_values=2_000_000))
    assert got["a.md"]["type"] == "c"
    with pytest.raises(ValueError):  # a larger bomb still stops at the raised bound
        PAGES.read({"a.md": _bomb(9)}, limits=forms.Limits(expanded_values=2_000_000))
    assert time.monotonic() - began < budgets.seconds(30)


def test_the_nesting_bound_is_fixed_whatever_the_settings():
    page = ("---\ntype: c\nv: " + "[" * 300 + "]" * 300 + "\n---\n").encode()
    raised = forms.Limits(file_bytes=1 << 30, expanded_values=10**9)
    with pytest.raises(ValueError) as refused:
        PAGES.read({"deep.md": page}, limits=raised)
    assert str(forms.READ_DEPTH) in str(refused.value)
    assert not hasattr(forms.Limits(), "depth")


def test_a_written_page_past_a_lowered_bound_is_refused_naming_the_setting():
    rec = {"concerns/c.md": {"type": "c", "v": "x" * 2000}}
    with pytest.raises(ValueError) as refused:
        PAGES.write(rec, limits=forms.Limits(file_bytes=1000))
    _names_limit(str(refused.value), "file_bytes", 1000)
    assert PAGES.write(rec, limits=forms.Limits(file_bytes=3000))


# ---- the settings in the library ------------------------------------------------------------------------


BAD = [0, -1, 1.5, "12", True, False, None, 10**30]


@pytest.mark.parametrize("setting", ["file_bytes", "expanded_values"])
@pytest.mark.parametrize("value", BAD, ids=repr)
def test_an_invalid_store_setting_is_refused_naming_the_setting(tmp_path, setting, value):
    if value is None:
        assert (
            GitStore(tmp_path / "s", **{setting: None}).limits == forms.Limits()
        )  # None: the default
        return
    with pytest.raises(Stop) as refused:
        GitStore(tmp_path / "s", **{setting: value})
    error = refused.value.error
    assert error.kind == "surface:bad-arguments"
    one_line(error.found)
    assert f"`{setting}`" in error.found and f"`{setting}`" in error.where


@pytest.mark.parametrize("setting", ["file_bytes", "expanded_values"])
def test_the_largest_setting_is_taken_and_one_more_is_refused(tmp_path, setting):
    top = forms.LIMIT_MAX[setting]
    assert getattr(GitStore(tmp_path / "s", **{setting: top}).limits, setting) == top
    with pytest.raises(Stop):
        GitStore(tmp_path / "s", **{setting: top + 1})


def test_a_store_with_a_lowered_file_bound_refuses_an_outside_file_just_over_it(tmp_path):
    s = started(tmp_path / "store", kind="scat", instance="lim", file_bytes=4000)
    outsider(s, "lim", tmp_path / "out", change_first("c1.md", lambda b: _page(4001)))
    head = s.store.head("lim")
    got = outside.admit_outside(s.session(ANA, "lim"), "take it")
    assert isinstance(got, SurfaceError), got
    _names_limit(got.found, "file_bytes", 4000)
    assert "concerns/c1.md" in got.found and s.store.head("lim") == head


def test_a_store_with_a_lowered_file_bound_admits_an_outside_file_just_under_it(tmp_path):
    s = started(tmp_path / "store", kind="scat", instance="lim", file_bytes=4000)
    outsider(s, "lim", tmp_path / "out", change_first("c1.md", lambda b: _page(4000)))
    got = outside.admit_outside(s.session(ANA, "lim"), "take it")
    assert type(got).__name__ == "Admitted", got
    assert len(form_files(s, "lim")["concerns/c1.md"]) == 4000


def test_a_store_with_a_raised_file_bound_admits_an_outside_file_past_the_default(tmp_path):
    s = started(tmp_path / "store", kind="scat", instance="lim", file_bytes=17 * MiB)
    outsider(s, "lim", tmp_path / "out", change_first("c1.md", lambda b: _page(16 * MiB + 10)))
    got = outside.admit_outside(s.session(ANA, "lim"), "take it")
    assert type(got).__name__ == "Admitted", got


def test_set_limits_changes_a_store_s_bounds_and_checks_them(tmp_path):
    store = GitStore(tmp_path / "s")
    store.set_limits(file_bytes=5000)
    assert store.limits == forms.Limits(file_bytes=5000)
    store.set_limits(expanded_values=77)
    assert store.limits == forms.Limits(file_bytes=5000, expanded_values=77)
    with pytest.raises(Stop) as refused:
        store.set_limits(expanded_values=0)
    assert "`expanded_values`" in refused.value.error.found
    assert store.limits == forms.Limits(file_bytes=5000, expanded_values=77)


# ---- the variables: the command line and the MCP entry point -----------------------------------------------


@pytest.mark.parametrize("text", ["0", "-5", "1.5", "12x", "", " 7", "true", str(10**30), "٣"])
@pytest.mark.parametrize("setting", ["file_bytes", "expanded_values"])
def test_an_invalid_variable_is_refused_naming_the_variable(setting, text):
    variable = layer_store.LIMIT_VARIABLES[setting]
    with pytest.raises(Stop) as refused:
        layer_store.limits_from({variable: text})
    error = refused.value.error
    one_line(error.found)
    assert variable in error.found and variable in error.where


def test_the_variables_give_the_settings_and_none_set_gives_none():
    assert layer_store.limits_from({}) == {}
    got = layer_store.limits_from(
        {"BYOO_SURFACE_FILE_BYTES": "20000000", "BYOO_SURFACE_EXPANDED_VALUES": "250000"}
    )
    assert got == {"file_bytes": 20_000_000, "expanded_values": 250_000}


def test_a_store_that_takes_no_limits_is_refused_when_a_variable_is_set():
    class Plain:
        pass

    layer_store.apply_limits(Plain(), {}, "here")  # nothing set: nothing asked of the store
    with pytest.raises(Stop) as refused:
        layer_store.apply_limits(Plain(), {"file_bytes": 10}, "here")
    assert "BYOO_SURFACE_FILE_BYTES" in refused.value.error.found


def _cli(tmp_path, environ, opened):
    bindings = tmp_path / "bindings.json"
    rows = [{"instance": "i", "subject": "ana", "actor": "Ana", "role": "coder"}]
    bindings.write_text(json.dumps({"bindings": rows}))
    out = io.StringIO()

    def open_store(root):
        store = GitStore(root)
        opened.append(store)
        return store

    head = ["--installed", "surface_kit:CRATES", "--bindings", str(bindings)]
    head += ["--store", str(tmp_path / "store"), "--instance", "i", "--actor", "ana"]
    status = cli_main.main(
        [*head, "state", "--json"], environ=environ, open_store=open_store, out=out
    )
    return status, out.getvalue()


def test_the_command_line_gives_the_variables_to_the_store_it_opens(tmp_path):
    opened: list = []
    environ = {
        "BYOO_SURFACE_FILE_BYTES": "123456",
        "BYOO_SURFACE_EXPANDED_VALUES": "999",
        "BYOO_SURFACE_LOCK_WAIT": "2.5",
    }
    _cli(tmp_path, environ, opened)
    assert opened and opened[0].limits == forms.Limits(file_bytes=123456, expanded_values=999)
    assert opened[0].lock_wait == 2.5


def test_the_command_line_refuses_an_invalid_variable_naming_it(tmp_path):
    opened: list = []
    status, out = _cli(tmp_path, {"BYOO_SURFACE_EXPANDED_VALUES": "0"}, opened)
    got = json.loads(out)
    assert status != 0 and got["kind"] == "surface:bad-arguments"
    assert "BYOO_SURFACE_EXPANDED_VALUES" in got["found"]
    one_line(got["found"])


def test_the_mcp_entry_point_gives_the_variables_to_the_surface_s_store(tmp_path, monkeypatch):
    store = GitStore(tmp_path / "s")

    class Held:
        pass

    surface = Held()
    surface.store = store
    monkeypatch.setenv("BYOO_SURFACE_FILE_BYTES", "777777")
    mcp_main.store_limits(surface, mcp_main.os.environ)
    assert store.limits == forms.Limits(file_bytes=777777)
    monkeypatch.setenv("BYOO_SURFACE_FILE_BYTES", "-1")
    with pytest.raises(SystemExit) as refused:
        mcp_main.store_limits(surface, mcp_main.os.environ)
    assert "BYOO_SURFACE_FILE_BYTES" in str(refused.value.code)
    source = Path(mcp_main.__file__).read_text()
    assert "store_limits(surface, os.environ)" in source.split("def main(")[1]


# ---- the docs state the settings as they are ---------------------------------------------------------------


def test_the_design_note_names_each_setting_its_variable_and_its_default():
    text = (ROOT / "docs" / "surface" / "design.md").read_text()
    sentence = next(line for line in text.split("\n") if "`file_bytes`" in line)
    for setting, variable in layer_store.LIMIT_VARIABLES.items():
        assert f"`{setting}`" in sentence and f"`{variable}`" in sentence
    assert "16 MiB" in sentence and f"{16 * MiB}" in sentence
    assert "100000" in re.sub(r"[ ,]", "", sentence)
    assert f"{forms.READ_DEPTH} levels" in sentence and "is fixed, not a setting" in sentence
    assert forms.LIMIT_MAX == {"file_bytes": 2**40, "expanded_values": 10**9}
    assert "(2^40 bytes; 10^9 values)" in sentence
    assert "`GitStore(root, file_bytes=..., expanded_values=...)` (or `set_limits`)" in sentence
    assert "names the file, the limit, its value and the setting that raises it" in sentence


# ---- how long a reader waits on a ref lock -------------------------------------------------------------------


def test_the_lock_wait_defaults_to_10_seconds_and_takes_0_to_3600(tmp_path):
    assert GitStore(tmp_path / "s").lock_wait == 10
    assert layer_store.LOCK_WAIT == 10 and layer_store.LOCK_WAIT_MAX == 3600
    for value in (0, 0.5, 3, 3600, 3600.0):
        assert GitStore(tmp_path / "s", lock_wait=value).lock_wait == value
    store = GitStore(tmp_path / "s")
    store.set_limits(lock_wait=1.25)
    assert store.lock_wait == 1.25 and store.limits == forms.Limits()


@pytest.mark.parametrize(
    "value", [True, False, -1, -0.5, "5", float("nan"), float("inf"), 3600.5, 10**30], ids=repr
)
def test_an_invalid_lock_wait_is_refused_naming_the_setting(tmp_path, value):
    with pytest.raises(Stop) as refused:
        GitStore(tmp_path / "s", lock_wait=value)
    error = refused.value.error
    one_line(error.found)
    assert "`lock_wait`" in error.found and "`lock_wait`" in error.where


@pytest.mark.parametrize(
    "text", ["", "x", "-1", "1e3", "nan", "inf", "3601", " 2", "2.", ".5", "١"]
)
def test_an_invalid_lock_wait_variable_is_refused_naming_it(text):
    with pytest.raises(Stop) as refused:
        layer_store.limits_from({"BYOO_SURFACE_LOCK_WAIT": text})
    error = refused.value.error
    one_line(error.found)
    assert "BYOO_SURFACE_LOCK_WAIT" in error.found and "BYOO_SURFACE_LOCK_WAIT" in error.where


@pytest.mark.parametrize("text,value", [("0", 0), ("10", 10), ("2.5", 2.5), ("3600", 3600)])
def test_the_lock_wait_variable_gives_the_setting(text, value):
    assert layer_store.limits_from({"BYOO_SURFACE_LOCK_WAIT": text}) == {"lock_wait": value}


def test_the_design_note_names_the_lock_wait_its_variable_its_default_and_what_0_means():
    text = (ROOT / "docs" / "surface" / "design.md").read_text()
    sentence = next(line for line in text.split("\n") if "`lock_wait`" in line)
    assert "`BYOO_SURFACE_LOCK_WAIT`" in sentence and "`GitStore(root, lock_wait=...)`" in sentence
    assert "by default 10 seconds" in sentence and "from 0 to 3600 seconds" in sentence
    assert "0 does not wait" in sentence
    assert "never reports a change made outside while a lock is held" in sentence
    assert (
        "a landing is in progress or a git process stopped mid-move; if no git process runs, remove"
        in (sentence)
    )
    assert "with no limit on the reads" in sentence

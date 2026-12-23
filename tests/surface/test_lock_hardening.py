"""The git store's wait on a ref lock, and the settings and files around it, hardened.

Each part commits a reviewer's reproducing probe as a deterministic test:

- the lock a transaction holds is seen whatever it is (a file, a dangling link, a link in a loop, a folder, a
  link to a folder, an unreadable file), wherever the store looks for one, and the packed refs' lock too;
- the wait runs on `GitStore.clock`, a seam: a clock that steps back, runs backward, stands still, raises or
  gives no number ends in a bounded refusal that names the lock file (and `lock_wait` where the clock is the
  cause), never a raw exception and never an hour of waiting;
- the refusal is one printable line of at most 4000 characters, however long the lock's path, and shows the
  path once;
- a reader under a held lock polls at an interval (`GitStore.sleep` is the seam) instead of starting one git
  process every millisecond;
- every bad store setting, an integer of thousands of digits too, is refused naming the setting;
- a Turtle file's relative IRI is refused whatever its form (a scheme-relative reference too), and an absolute
  IRI is never taken for a relative one.
"""

from __future__ import annotations

import decimal
import fractions
import os
import tempfile
from pathlib import Path

import pytest
from byoo_surface import forms
from byoo_surface.layer import operations as ops
from byoo_surface.layer import store as layer_store
from byoo_surface.layer.refusals import BUSY, Stop, SurfaceError
from byoo_surface.mcp import __main__ as mcp_main
from byoo_surface.stores import git as gitstore
from byoo_surface.stores.git import GitStore
from forms_kit import ANT_FORM
from probes_kit import CASE, one_line, started
from surface_kit import ANA

INSTANCE = "torn"
REMOVE = (
    "a landing is in progress or a git process stopped mid-move; if no git process runs, remove "
)


def _land(s, name: str) -> str:
    got = ops.act(
        s.session(ANA, INSTANCE), "stub", "land", params={"name": name, "type": "concern"}
    )
    assert isinstance(got, ops.Landed), got
    return got.version


def _git(s) -> gitstore.Repository:
    return s.store.repository(INSTANCE)


def _half(tmp_path, **settings):
    """A store whose last-written ref lags the version ref (a landing half applied), with no lock yet."""
    s = started(tmp_path / "store", kind="scat", instance=INSTANCE, **settings)
    old = _land(s, "concerns/a.md")
    new = _land(s, "concerns/b.md")
    _git(s).run("update-ref", gitstore.WRITTEN_REF, old)
    return s, new


def _state(s):
    """The state read; an exception that is not a failed assertion is reported as one."""
    try:
        return ops.state(s.session(ANA, INSTANCE))
    except AssertionError:
        raise
    except Exception as exc:  # noqa: BLE001 (any raw exception is the failure under test)
        raise AssertionError(f"the read raised {type(exc).__name__}: {str(exc)[:120]}") from None


# ---- (a), (e): every kind of lock, at every place the store looks ----------------------------------------------


def _file(lock: Path, tmp: Path) -> None:
    lock.write_text("0" * 40 + "\n")


def _dangling(lock: Path, tmp: Path) -> None:
    lock.symlink_to(tmp / "nothing-here")


def _loop(lock: Path, tmp: Path) -> None:
    lock.symlink_to(lock.name)


def _folder(lock: Path, tmp: Path) -> None:
    lock.mkdir()


def _link_to_folder(lock: Path, tmp: Path) -> None:
    lock.symlink_to(".")


def _unreadable(lock: Path, tmp: Path) -> None:
    lock.write_text("x")
    lock.chmod(0)


KINDS = {
    "file": _file,
    "dangling-link": _dangling,
    "link-loop": _loop,
    "folder": _folder,
    "link-to-folder": _link_to_folder,
    "unreadable": _unreadable,
}
PLACES = {
    "packed-refs": "packed-refs.lock",
    "version-ref": gitstore.STATE_REF + ".lock",
    "last-written-ref": gitstore.WRITTEN_REF + ".lock",
    "checkout-ref": gitstore.CHECKOUT_REF + ".lock",
    "snapshot-tag": gitstore.SNAPSHOT_REF + "foo.lock",
    "taken-ref": gitstore.TAKEN_REF + "foo.lock",
}


_KIND_CASES = [
    pytest.param(
        kind,
        marks=pytest.mark.skipif(
            kind == "unreadable" and os.geteuid() == 0,
            reason="the superuser reads a file whatever its mode",
        ),
    )
    for kind in KINDS
]


@pytest.mark.parametrize("kind", _KIND_CASES)
@pytest.mark.parametrize("place", PLACES)
def test_a_lock_of_any_kind_at_any_place_is_met_and_refused_naming_it(tmp_path, place, kind):
    s, _ = _half(tmp_path, lock_wait=0)
    lock = Path(_git(s).path) / PLACES[place]
    lock.parent.mkdir(parents=True, exist_ok=True)
    KINDS[kind](lock, tmp_path)
    got = _state(s)
    assert isinstance(got, SurfaceError) and got.kind == BUSY, got  # never an outside change
    one_line(got.found)
    assert REMOVE + forms.shown(str(lock)) in got.found, got.found
    assert os.path.lexists(lock)  # nothing removed by the store


def test_the_packed_refs_lock_alone_is_met_with_the_pair_half_applied(tmp_path):
    s, _ = _half(tmp_path, lock_wait=0)
    lock = Path(_git(s).path) / "packed-refs.lock"
    lock.write_text("x")
    got = _state(s)
    assert isinstance(got, SurfaceError) and got.kind == BUSY, got
    assert forms.shown(str(lock)) in got.found


# ---- (b): the clock seam -----------------------------------------------------------------------------------------


def _held(tmp_path, clock, lock_wait: float, cap: int = 3000):
    """The state read with `clock` as the store's clock under a lock that stays: (answer, reads again)."""
    s, new = _half(tmp_path, lock_wait=lock_wait)
    lock = Path(_git(s).path) / (gitstore.WRITTEN_REF + ".lock")
    lock.write_text(new + "\n")
    s.store.clock = clock
    reads = []

    def unsettled(refs):
        reads.append(1)
        assert len(reads) < cap, f"more than {cap} reads under a held lock: the wait is not bounded"

    s.store.on_unsettled = unsettled
    return _state(s), len(reads), lock


class _Clock:
    def __init__(self, step: float = 1.0):
        self.now = 1000.0
        self.step = step

    def __call__(self) -> float:
        self.now += self.step
        return self.now


def test_a_clock_that_steps_back_once_restarts_the_wait_and_ends_it_in_the_wait(tmp_path):
    clock = _Clock()
    calls = [0]

    def stepping() -> float:
        calls[0] += 1
        if calls[0] == 3:
            clock.now -= 3600  # an hour back (a corrected clock)
            return clock.now
        return clock()

    got, reads, lock = _held(tmp_path, stepping, lock_wait=10)
    assert isinstance(got, SurfaceError) and got.kind == BUSY, got
    assert forms.shown(str(lock)) in got.found
    assert reads <= 15, f"{reads} reads: a step back of an hour made the wait an hour long"


def test_a_clock_that_runs_backward_ends_in_a_bounded_refusal(tmp_path):
    got, reads, lock = _held(tmp_path, _Clock(step=-1.0), lock_wait=10)
    assert isinstance(got, SurfaceError) and got.kind == BUSY, got
    one_line(got.found)
    assert forms.shown(str(lock)) in got.found and "`lock_wait`" in got.found
    assert reads <= 1000


def test_a_clock_that_stands_still_ends_in_a_bounded_refusal(tmp_path):
    got, reads, lock = _held(tmp_path, lambda: 5.0, lock_wait=10)
    assert isinstance(got, SurfaceError) and got.kind == BUSY, got
    assert forms.shown(str(lock)) in got.found and "`lock_wait`" in got.found
    assert reads <= 1000


def _raising() -> float:
    raise OSError("the clock is gone")


@pytest.mark.parametrize(
    "clock",
    [
        _raising,
        lambda: "a",
        lambda: None,
        lambda: float("nan"),
        lambda: float("inf"),
        lambda: -float("inf"),
        lambda: True,
        lambda: [1.0],
    ],
    ids=["raises", "string", "none", "nan", "inf", "-inf", "bool", "list"],
)
def test_a_clock_that_raises_or_gives_no_number_is_a_bounded_refusal_naming_lock_wait(
    tmp_path, clock
):
    got, reads, lock = _held(tmp_path, clock, lock_wait=10)
    assert isinstance(got, SurfaceError) and got.kind == BUSY, got
    one_line(got.found)
    assert forms.shown(str(lock)) in got.found and "`lock_wait`" in got.found, got.found
    assert reads <= 1000
    assert os.path.lexists(lock)


def test_the_default_clock_is_the_monotonic_one(tmp_path):
    import time

    assert GitStore(tmp_path / "s").clock is time.monotonic


# ---- (c): a long path ------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "path",
    [
        "/" + "d" * 3900 + "/refs/byoo/written.lock",
        "/" + "d" * 100000 + ".lock",
        "/" + "\u202e\n\x1b[31m" * 2000 + ".lock",
        "/" + "`\\" * 1500 + ".lock",
    ],
    ids=["3900", "100000", "unprintable", "quote-marks"],
)
@pytest.mark.parametrize("cause", ["wait", "clock"])
def test_the_refusal_of_a_lock_with_a_long_path_is_one_bounded_line_showing_the_path_once(
    tmp_path, monkeypatch, path, cause
):
    s, _ = _half(tmp_path, lock_wait=0 if cause == "wait" else 10)
    lock = Path(path)
    monkeypatch.setattr(gitstore, "_ref_lock", lambda git_dir: lock)
    if cause == "clock":
        s.store.clock = _raising
    got = _state(s)
    assert isinstance(got, SurfaceError) and got.kind == BUSY, got
    one_line(got.found, 4000)
    assert REMOVE in got.found
    assert isinstance(got.detail, dict) and len(got.detail["lock"]) <= 4000
    assert all(c.isprintable() for c in got.detail["lock"])


def test_the_path_shows_once_in_the_line(tmp_path, monkeypatch):
    s, _ = _half(tmp_path, lock_wait=0)
    lock = Path("/some/where/refs/byoo/written.lock")
    monkeypatch.setattr(gitstore, "_ref_lock", lambda git_dir: lock)
    got = _state(s)
    assert isinstance(got, SurfaceError) and got.kind == BUSY, got
    assert got.found.count(str(lock)) == 1, got.found
    assert REMOVE + forms.shown(str(lock)) in got.found
    assert got.detail == {"lock": str(lock)}


# ---- (f): the poll interval ----------------------------------------------------------------------------------


def test_a_reader_under_a_held_lock_polls_at_an_interval_and_refuses_after_exactly_the_wait(
    tmp_path, monkeypatch
):
    s, new = _half(tmp_path, lock_wait=2)
    lock = Path(_git(s).path) / (gitstore.WRITTEN_REF + ".lock")
    lock.write_text(new + "\n")
    store = s.store
    clock = store.clock = _Clock(step=0.0)
    start = clock.now
    sleeps: list[float] = []

    def sleep(seconds: float) -> None:  # the wait's time passes here, and only here
        sleeps.append(seconds)
        clock.now += seconds

    store.sleep = sleep
    store.on_unsettled = None
    spawns = [0]
    real = gitstore.Repository.raw

    def counting(self, *args, **kwargs):
        spawns[0] += 1
        assert spawns[0] < 300, "more than 300 git processes in a wait of 2 seconds"
        return real(self, *args, **kwargs)

    monkeypatch.setattr(gitstore.Repository, "raw", counting)
    before = spawns[0]
    got = _state(s)
    assert isinstance(got, SurfaceError) and got.kind == BUSY, got
    assert forms.shown(str(lock)) in got.found
    waited = clock.now - start
    assert 2.0 <= waited < 2.2, waited  # refused once the wait is over, not before
    assert spawns[0] - before <= 120, f"{spawns[0] - before} git processes in a wait of 2 seconds"
    assert sleeps and min(sleeps) >= 0.01, sleeps[:5]


def test_a_lock_that_clears_while_the_reader_polls_is_read_through(tmp_path):
    s, new = _half(tmp_path, lock_wait=10)
    lock = Path(_git(s).path) / (gitstore.WRITTEN_REF + ".lock")
    lock.write_text(new + "\n")
    clock = s.store.clock = _Clock(step=0.0)
    slept = [0]

    def sleep(seconds: float) -> None:
        slept[0] += 1
        clock.now += seconds
        if slept[0] == 20 and lock.exists():
            lock.replace(Path(_git(s).path) / gitstore.WRITTEN_REF)

    store = s.store
    store.sleep = sleep
    real = store._refs
    reads = [0]

    def refs(repo):
        reads[0] += 1
        assert reads[0] < 500, "the reader does not pass its time in the store's sleep"
        return real(repo)

    store._refs = refs
    got = _state(s)
    assert not isinstance(got, SurfaceError), got
    assert got.version == new


def _refusal(call) -> SurfaceError:
    """The surface error `call` is refused with; any other outcome, a raw exception too, fails."""
    try:
        call()
    except Stop as refused:
        return refused.error
    except Exception as exc:  # noqa: BLE001 (any raw exception is the failure under test)
        raise AssertionError(f"raised {type(exc).__name__}: {str(exc)[:120]}") from None
    raise AssertionError("not refused")


# ---- (d): a bad setting is refused naming it, whatever the value ------------------------------------------------


class _Huge(int):
    pass


class _BadRepr:
    def __repr__(self) -> str:
        raise RuntimeError("no repr")


BAD_VALUES = {
    "big": 10**5000,
    "big-negative": -(10**5000),
    "big-subclass": _Huge(10**5000),
    "huge-float": 1e300,
    "nan": float("nan"),
    "bool": True,
    "text": "x" * 10**6,
    "unprintable": "a\n\u202e",
    "list": [1],
    "dict": {"a": 1},
    "bytes": b"1",
    "decimal": decimal.Decimal(1),
    "fraction": fractions.Fraction(1),
    "object": object(),
    "bad-repr": _BadRepr(),
    "negative-float": -0.5,
}
SETTINGS = ("file_bytes", "expanded_values", "lock_wait")


@pytest.mark.parametrize("setting", SETTINGS)
@pytest.mark.parametrize("name", BAD_VALUES)
def test_every_bad_setting_value_is_refused_naming_the_setting_in_the_library(
    tmp_path, setting, name
):
    value = BAD_VALUES[name]
    error = _refusal(lambda: GitStore(tmp_path / "s", **{setting: value}))
    assert error.kind == "surface:bad-arguments"
    one_line(error.found)
    assert f"`{setting}`" in error.found and f"`{setting}`" in error.where


@pytest.mark.parametrize("setting", SETTINGS)
@pytest.mark.parametrize("name", ["big", "big-negative", "big-subclass", "bad-repr"])
def test_a_bad_value_given_to_set_limits_is_refused_and_nothing_is_set(tmp_path, setting, name):
    store = GitStore(tmp_path / "s")
    before = (store.limits, store.lock_wait)
    error = _refusal(lambda: store.set_limits(**{setting: BAD_VALUES[name]}))
    one_line(error.found)
    assert f"`{setting}`" in error.found
    assert (store.limits, store.lock_wait) == before


@pytest.mark.parametrize("setting", SETTINGS)
def test_a_huge_variable_is_refused_naming_the_variable_on_the_command_line_and_in_mcp(
    setting, monkeypatch
):
    variable = layer_store.LIMIT_VARIABLES[setting]
    text = "9" * 5000
    error = _refusal(lambda: layer_store.limits_from({variable: text}))
    one_line(error.found)
    assert variable in error.found
    surface = type("Held", (), {})()
    surface.store = GitStore(Path(tempfile.gettempdir()) / "unused-store-root")
    monkeypatch.setenv(variable, text)
    with pytest.raises(SystemExit) as refused_mcp:
        mcp_main.store_limits(surface, mcp_main.os.environ)
    one_line(str(refused_mcp.value.code))
    assert variable in str(refused_mcp.value.code)


# ---- (g): relative IRIs in Turtle --------------------------------------------------------------------------------

AC = "cases/hotel-keys/perspectives/_default/actant.ttl"
PREFIXES = (
    f"@prefix a: <{CASE}actant/> .\n@prefix dc: <http://purl.org/dc/terms/> .\n"
    "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .\n"
)
TYPE = "<http://example.org/T>"


def _read(text: str):
    return forms.resolve(ANT_FORM).read({AC: (PREFIXES + text).encode()})


@pytest.mark.parametrize(
    "text,shown",
    [
        (f"<//h/x> a {TYPE} .", "//h/x"),
        ("a:fob dc:source <//h/x> .", "//h/x"),
        ('a:fob dc:title "x"^^<//h/dt> .', "//h/dt"),
        (f"@prefix r: <//h/> . r:x a {TYPE} .", "//h/x"),
        ("a:fob dc:rel [ dc:x <//h/q> ] .", "//h/q"),
        ("a:fob dc:rel ( <//h/q> ) .", "//h/q"),
        (f"<foo> a {TYPE} .", "foo"),
        (f"<> a {TYPE} .", ""),
        (f"<#x> a {TYPE} .", "#x"),
        (f"</p/q> a {TYPE} .", "p/q"),
        ("a:fob dc:source <rel/obj> .", "rel/obj"),
        (f"a:fob a {TYPE} .\n# kept as found\n<//h/q> a {TYPE} .", "//h/q"),
        (
            f"<http://x-byoo-surface-relative.invalid/foo> a {TYPE} .\n<foo> a {TYPE} .",
            "foo",
        ),
    ],
    ids=lambda v: v if isinstance(v, str) and len(v) < 12 else None,
)
def test_a_relative_reference_of_any_form_is_refused_naming_it(text, shown):
    with pytest.raises(ValueError) as refused:
        _read(text)
    message = str(refused.value)
    assert "a relative IRI" in message and forms.shown(shown) in message, message


@pytest.mark.parametrize(
    "text",
    [
        f"<http://x-byoo-surface-relative.invalid/foo> a {TYPE} .",
        "<http://x-byoo-surface-relative.invalid/> a <http://x-byoo-surface-relative.invalid/T> .",
        "a:fob dc:source <http://x-byoo-surface-relative.invalid/x#y> .",
        f"<x-byoo-surface-relative:foo> a {TYPE} .",
        f"<mailto:x@y> a {TYPE} .",
        f"<urn:isbn:1> a {TYPE} .",
        "@base <http://example.org/b/> . <foo> a <T> .",
        "BASE <http://example.org/b/> <//h/x> a <T> .",
        f"# <q>\na:fob a {TYPE} .",
        'a:fob dc:title "<q>" .',
    ],
    ids=lambda v: v[:48],
)
def test_an_absolute_iri_is_never_taken_for_a_relative_one(text):
    try:
        got = _read(text)
    except ValueError as refused:
        raise AssertionError(f"an absolute IRI was refused: {str(refused)[:150]}") from None
    assert isinstance(got, dict)


# ---- the wait's refusal says what it is, at the first look and for any number the clock gives ---------------------


def _wait_text(tmp_path, clock, lock_wait: float, cap: int = 3000):
    got, reads, lock = _held(tmp_path, clock, lock_wait=lock_wait, cap=cap)
    assert isinstance(got, SurfaceError) and got.kind == BUSY, got
    one_line(got.found)
    assert forms.shown(str(lock)) in got.found
    return got.found, reads


def test_a_lock_wait_of_0_refuses_at_the_first_look_as_a_lock_still_held_after_0_seconds(tmp_path):
    found, reads = _wait_text(tmp_path, lambda: 5.0, lock_wait=0)  # a clock that stands still
    assert reads == 0, f"{reads} reads again before the refusal"
    assert "is still held after 0 seconds" in found and "does not measure" not in found, found


@pytest.mark.parametrize("lock_wait", [0, 3])
def test_a_clock_that_gives_whole_numbers_measures_the_wait(tmp_path, lock_wait):
    counter = iter(range(1000, 10**6))
    found, reads = _wait_text(tmp_path, lambda: next(counter), lock_wait=lock_wait)
    assert f"is still held after {lock_wait} seconds" in found, found
    assert "does not measure" not in found and reads == lock_wait, (found, reads)


class _BadFloat(float):
    def _no(self, other):
        raise ArithmeticError("a clock reading that cannot be compared")

    __sub__ = __rsub__ = __lt__ = __le__ = __gt__ = __ge__ = _no


class _BadInt(int):
    def _no(self, other):
        raise ArithmeticError("a clock reading that cannot be compared")

    __sub__ = __rsub__ = __lt__ = __le__ = __gt__ = __ge__ = _no


@pytest.mark.parametrize("reading", [_BadFloat(5.0), _BadInt(5)], ids=["float", "int"])
def test_a_clock_whose_numbers_raise_when_compared_is_a_bounded_refusal_naming_lock_wait(
    tmp_path, reading
):
    found, reads = _wait_text(tmp_path, lambda: reading, lock_wait=10)
    assert "`lock_wait`" in found, found
    assert reads <= 1000


@pytest.mark.parametrize(
    "setting,value",
    [
        ("lock_wait", -1),
        ("lock_wait", -0.5),
        ("lock_wait", 3601),
        ("lock_wait", 10**30),
        ("file_bytes", 0),
        ("file_bytes", -5),
        ("expanded_values", 10**30),
    ],
    ids=repr,
)
def test_a_refused_number_is_shown_by_its_value(tmp_path, setting, value):
    error = _refusal(lambda: GitStore(tmp_path / "s", **{setting: value}))
    assert f"is {value}," in error.found, error.found


def test_the_base_a_file_is_read_against_comes_from_the_file_s_own_digest(monkeypatch):
    import hashlib

    import rdflib

    seen = []
    real = rdflib.Graph.parse

    def parse(self, *args, **kwargs):
        seen.append(kwargs.get("publicID"))
        return real(self, *args, **kwargs)

    monkeypatch.setattr(rdflib.Graph, "parse", parse)
    blobs = (b"# one\n", b"# two\n")
    for blob in blobs:
        forms.resolve(ANT_FORM).read({AC: blob})
    for blob, base in zip(blobs, seen[:2], strict=True):
        assert hashlib.sha256(blob).hexdigest()[:16] in base, base
    assert seen[0] != seen[1]

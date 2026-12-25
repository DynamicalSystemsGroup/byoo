"""The impostor catalogue (`tests/support/hostile.py`): its ids and the kind each builds are pinned, building one runs
no method of it, a hostile method writes that it ran (and raises, or answers as it says), and `grid` gives each value
at each site under the id `<site><sep><value>`.
"""

from __future__ import annotations

import importlib
import sys

import pytest
from support import hostile, sizes
from support.hostile import CALLS, IMPOSTORS, impostor, quiet

from byoo import shown

# Each id of the catalogue, in order, and the kind its value is ("<its class> < <the class it subclasses>"), built
# from the text "x". A changed line is a changed catalogue: every test file that takes the id sees it.
PINNED = """
none: NoneType
an int: int
zero: int
int 0: int
int 1: int
a float: float
float 1.0: float
nan: float
float-nan: float
a bool: bool < int
long bytes: bytes
a long str: str
a long text: str
a text of a million characters: str
a lone-surrogate str: str
the text false: str
the text true: str
the empty text: str
an empty list: list
a list of a name: list
a list holding an ontology: list
a list of ints: list
a long list: list
a deep list: list
an empty tuple: tuple
a deque: deque
a deque with a maxlen: deque
the keys of a dict: dict_keys
the values of a dict: dict_values
a type: type
the class of the kind: type
the ontology class itself: type
an object: object
an unrelated object: object
a plain object: object
a member of a str enum: Named < StrEnum
a member of a str enumeration: Named < StrEnum
a member of an enumeration of numbers: Level < IntEnum
a subclass of str: Text < str
a plain subclass of str: Text < str
a str subclass: LoudText < str
a long str subclass: LoudText < str
a subclass of str whose equality and repr raise: HostileText < str
a subclass of str whose methods raise: HostileText < str
a hostile text: HostileText < str
hostile-text: LoudText < str
a subclass of str whose hash raises: HostileHashText < HostileText
a subclass of str that raises: KeyText < str
a text subclass whose methods raise: LoudText < str
a text whose every method raises: LoudText < str
a subclass of str with its own equality: EqText < str
a text subclass whose size raises: LenText < str
an int subclass: IntSub < int
a huge int subclass: LoudInt < int
a float subclass: LoudFloat < float
a list subclass: TickList < list
a tuple subclass: TickTuple < tuple
a set subclass: TickSet < set
a frozenset subclass: TickFrozenset < frozenset
a dict subclass: TickDict < dict
a list subclass whose iteration raises: TickList < list
a dict subclass whose items raise: TickDict < dict
list-raising: OddList < list
list-counting: OddList < list
list-meta: OddList < list
list-endless: OddList < list
tuple-raising: OddTuple < tuple
tuple-counting: OddTuple < tuple
tuple-meta: OddTuple < tuple
tuple-endless: OddTuple < tuple
dict-raising: OddDict < dict
dict-counting: OddDict < dict
dict-meta: OddDict < dict
dict-endless: OddDict < dict
set-raising: OddSet < set
set-counting: OddSet < set
set-meta: OddSet < set
frozenset-raising: OddFrozenset < frozenset
frozenset-counting: OddFrozenset < frozenset
frozenset-meta: OddFrozenset < frozenset
mapping-raising: OddMapping < _OddMapping
mapping-counting: OddMapping < _OddMapping
a fraction: TrapFraction < Fraction
a decimal: TrapDecimal < Decimal
a complex number: Trapcomplex < complex
a time with a zone: Trapdatetime < datetime
a time without a zone: Trapdatetime < datetime
a date: Trapdate < date
a time of day: Traptime < time
a duration: Traptimedelta < timedelta
an identifier: TrapUUID < UUID
an IPv4 address: TrapIPv4Address < IPv4Address
an IPv6 address: TrapIPv6Address < IPv6Address
a block of addresses: TrapIPv4Network < IPv4Network
a block whose initialiser holds another address first: Net4 < IPv4Network
an interface: TrapIPv4Interface < IPv4Interface
an IPv6 interface with a scope: TrapIPv6Interface < IPv6Interface
a path: TrapPurePosixPath < PurePosixPath
a path of the other flavour: TrapPureWindowsPath < PureWindowsPath
an unrelated instance: Probe
a bare probe: Bare
a value whose equality raises: Raising
an instance whose methods all raise: Raises
an object whose every method raises: Raises
an object whose truth raises: RaisingBool
a raising repr: RaisingRepr
a dataclass whose __getattribute__ raises: DcGetattr
an object of the author's class: Loud
a time with a zone of the author's kind: datetime < date
an object of a kind with a metaclass of the author's: OfMeta
an object of a kind whose metaclass says it equals every kind: OfPosing
a text whose every method raises, isprintable and encode too: LineText < LoudText
a subclass of str whose hash alone raises: HashText < str
a dict subclass whose every method raises, holding the place's entries: OddDict < dict
"""


def kind(value: object) -> str:
    t = type(value)
    base = t.__mro__[1] if len(t.__mro__) > 1 else object
    return t.__name__ if base is object else f"{t.__name__} < {base.__name__}"


def test_the_catalogue_is_the_pinned_one():
    built = "\n".join(f"{name}: {kind(build('x'))}" for name, build in IMPOSTORS.items())
    assert built == PINNED.strip()


def test_building_every_impostor_runs_no_method_of_it():
    quiet()
    for build in IMPOSTORS.values():
        build("x")
    assert CALLS == []


def test_each_build_is_a_fresh_value():
    for name in (
        "an empty list",
        "a list of ints",
        "an unrelated instance",
        "a list subclass",
        "list-raising",
    ):
        assert impostor(name) is not impostor(name), name


@pytest.mark.parametrize(
    "name",
    [
        "a subclass of str whose methods raise",
        "a str subclass",
        "a value whose equality raises",
        "an object whose every method raises",
        "an object whose truth raises",
        "a raising repr",
        "list-raising",
        "mapping-raising",
    ],
)
def test_a_hostile_method_writes_that_it_ran_and_raises(name):
    value = impostor(name)
    quiet()
    with pytest.raises(RuntimeError):
        repr(value)
    assert CALLS == ["__repr__"]


def test_an_unrelated_instance_writes_that_it_ran_and_answers_as_a_probe():
    value = impostor("an unrelated instance")
    quiet()
    assert (hash(value), bool(value), len(value)) == (1, True, 1)
    assert CALLS == ["__hash__", "__bool__", "__len__"]
    assert (repr(value), value == "x") == ("probe", False)


def test_a_bare_probe_answers_its_own_names_and_runs_nothing_else():
    value = impostor("a bare probe")
    quiet()
    assert (value == 1, str(value), hash(value), len(value)) == ("__eq__", "__str__", 1, 1)
    assert CALLS == ["__eq__", "__str__", "__hash__", "__len__"]
    assert not hasattr(type(value), "__iter__") and "__ne__" not in vars(type(value))


@pytest.mark.parametrize(
    ("name", "plain"), [("list-counting", [1]), ("mapping-counting", {"a": 1})]
)
def test_a_counting_container_answers_as_its_content_and_writes_that_it_ran(name, plain):
    value = impostor(name)
    quiet()
    assert len(value) == len(plain)
    assert CALLS == ["__len__"]


def test_a_text_subclass_whose_hash_is_not_named_keeps_the_hash_of_str():
    assert hash(impostor("a subclass of str whose methods raise", "R1")) == hash("R1")
    quiet()
    with pytest.raises(RuntimeError):
        hash(impostor("a subclass of str whose hash raises"))
    assert CALLS == ["__hash__"]


LINE = "a text whose every method raises, isprintable and encode too"


@pytest.mark.parametrize(
    ("name", "method"),
    [
        (LINE, "isprintable"),
        (LINE, "encode"),
        ("a subclass of str whose hash alone raises", "__hash__"),
    ],
    ids=["isprintable", "encode", "hash"],
)
def test_the_line_and_hash_impostors_raise_where_they_say(name, method):
    value = impostor(name)
    quiet()
    with pytest.raises(RuntimeError):
        hash(value) if method == "__hash__" else getattr(value, method)()
    assert CALLS == [method]


def test_a_dict_whose_methods_raise_holds_the_entries_it_is_built_from():
    value = impostor(
        "a dict subclass whose every method raises, holding the place's entries", {"case": "c1"}
    )
    quiet()
    assert dict(dict.items(value)) == {"case": "c1"} and CALLS == []
    with pytest.raises(RuntimeError):
        value.items()
    assert CALLS == ["items"]


def test_an_attribute_of_a_trap_raises_when_read():
    value = impostor("a fraction")
    quiet()
    with pytest.raises(RuntimeError):
        value.numerator  # noqa: B018 (the read is the test)
    assert CALLS == ["numerator"]


def test_an_impostor_is_built_from_the_value_the_place_holds():
    assert impostor("a list of a name", "R1") == ["R1"]
    assert impostor("a subclass of str", "R1") == "R1"
    assert (
        type(impostor("the class of the kind", 5)) is type
        and impostor("the class of the kind", 5) is int
    )


def test_the_grid_is_each_value_at_each_site_named_site_then_value():
    cases = hostile.grid({"a": 1, "b": 2}, {"x": 10, "y": 20}, sep="|")
    assert [c.id for c in cases] == ["a|x", "a|y", "b|x", "b|y"]
    assert [c.values for c in cases] == [(1, 10), (1, 20), (2, 10), (2, 20)]
    assert [c.id for c in hostile.grid({"s": 0}, {"v": 0})] == ["s-v"]


def test_the_catalogue_refuses_to_load_under_another_name():
    """`import hostile` (tests/support is on the path too) would be a second copy with a CALLS of its own."""
    held = sys.modules.pop("hostile", None)
    try:
        with pytest.raises(ImportError, match="only as support.hostile"):
            importlib.import_module("hostile")
    finally:
        sys.modules.pop("hostile", None)
        if held is not None:
            sys.modules["hostile"] = held


# ---- the hostile texts

# Each id, in order, and its text: as `ascii` writes it, or for a long text its one character and its length
PINNED_TEXTS = """
long: 'n' x 1000000
newline: 'a\\nb'
esc: 'a\\x1bb'
astral: 'a\\U0001f600b'
rtl: '\\u05d0\\u202e\\u05d1'
c1: 'a\\x85b'
nul: 'a\\x00b'
surrogate: 'a\\ud800b'
bidi: 'a\\u2066b\\u200fc'
line-separator: 'a\\u2028b'
long-newlines: '\\n' x 1000000
newlines: '\\n' x 1000000
million: 'x' x 1000000
escape: 'a\\x1b[31mb\\x1b]0;t\\x07c'
word: 'w' x 4000
long name: 'n' x 1000000
c0: 'a\\x07b\\x00c'
"""
SPELLED = {
    "nul": "\x00",
    "newline": "\n",
    "esc": "\x1b",
    "rtl": "\u202e",
    "bidi": "\u2066",
    "c1": "\x85",
}
SPELLED |= {"line-separator": "\u2028", "surrogate": "\ud800", "astral": "\U0001f600"}


def _pin(text: str) -> str:
    if len(set(text)) == 1 and len(text) > 1:
        return f"{text[0]!a} x {len(text)}"
    return ascii(text)


def test_the_hostile_texts_are_pinned():
    pinned = PINNED_TEXTS.strip().split("\n")
    assert [f"{k}: {_pin(v)}" for k, v in hostile.HOSTILE_TEXTS.items()] == pinned


def test_the_combined_text_holds_each_hostile_character_where_a_shown_name_keeps_it_and_is_long():
    text = hostile.combined()
    # a shown name keeps its first characters, escaped (each to at most ten)
    head = text[: shown.NAME_SHOWN // 10]
    assert [k for k, c in SPELLED.items() if c not in head] == []
    assert set(hostile.COMBINED_PARTS) == set(SPELLED) and len(text) > sizes.FAR_OVER_TEXT
    assert text.endswith(hostile.HOSTILE_TEXTS["long"])


def test_a_combined_text_leaves_out_exactly_the_parts_named():
    text = hostile.combined("nul", "surrogate", "long")
    assert "\x00" not in text and "\ud800" not in text and len(text) < shown.NAME_SHOWN
    assert [k for k, c in SPELLED.items() if c not in text] == ["nul", "surrogate"]
    assert hostile.combined("long") + hostile.HOSTILE_TEXTS["long"] == hostile.combined()
    with pytest.raises(KeyError):
        hostile.combined("no such part")


def test_the_spy_marks_each_text_the_formatter_returns_and_records_what_it_escaped(monkeypatch):
    seen = hostile.formatter_spy(monkeypatch)
    short, long = hostile.combined("long"), hostile.combined()
    assert shown.shown_name(short).startswith(hostile.TAG)
    assert shown.bounded_text(long).startswith(hostile.TAG)
    assert shown.quoted(short).startswith("`" + hostile.TAG)
    assert seen[0] == short and long.startswith(seen[1])
    assert hostile.TAG.isprintable() and not any(
        hostile.TAG in t for t in hostile.HOSTILE_TEXTS.values()
    )


def test_a_place_shows_a_text_through_the_formatter_when_each_time_it_holds_it_is_marked(
    monkeypatch,
):
    hostile.formatter_spy(monkeypatch)
    for text in (hostile.combined(), "a " + hostile.combined()):
        for place in (
            f"tier {shown.shown_name(text)}",
            f"tier {shown.shown_name(text)}, as {shown.shown_repr(text)}",
            shown.bounded_text(
                f"tier {shown.shown_name(text)}"
            ),  # a part the formatter shows whole again
            shown.bounded_text(text),  # the part is the text, shown whole
        ):
            assert hostile.shown_through_formatter(place, text), ascii(place[:200])
            assert not hostile.bypassed(place, text), ascii(place[:200])


def test_a_place_with_no_trace_of_the_text_neither_shows_it_nor_bypasses_the_formatter(monkeypatch):
    hostile.formatter_spy(monkeypatch)
    text = hostile.combined()
    for place in ("tier t1", shown.bounded_text("a name nnnn"), ""):
        assert not hostile.shown_through_formatter(place, text)
        assert not hostile.bypassed(place, text)


def test_a_place_that_holds_the_text_in_any_form_but_the_formatters_bypasses_it(monkeypatch):
    """Raw, by `ascii`, or by either inside a text the formatter then shows whole (escaped once or twice), beside
    a form the formatter made or alone."""
    hostile.formatter_spy(monkeypatch)
    text = hostile.combined()
    good = shown.shown_name(text)
    for bad in (text, ascii(text)[1:-1], f"{text!a}", ascii(text[: shown.NAME_SHOWN])[1:-1]):
        for place in (
            f"tier {bad}",
            shown.bounded_text(f"tier {bad}"),
            shown.bounded_text(shown.bounded_text(f"tier {bad}")),
            f"tier {good} or {bad}",
            shown.bounded_text(f"tier {good} or {bad}"),
        ):
            assert hostile.bypassed(place, text), ascii(place[:200])
            assert not hostile.shown_through_formatter(place, text), ascii(place[:200])


def test_a_place_that_holds_the_first_characters_of_the_text_escaped_twice_bypasses_it(monkeypatch):
    """However few of them: by `ascii` twice, or the formatter's writing with each backslash escaped again, alone or
    beside a form the formatter made."""
    hostile.formatter_spy(monkeypatch)
    text = hostile.combined()
    good = shown.shown_name(text)
    for n in (10, 30, 45, 100):
        for bad in (ascii(ascii(text[:n])), shown.shown_name(text[:n]).replace("\\", "\\\\")):
            for place in (
                f"tier {bad}",
                f"tier {good} or {bad}",
                shown.bounded_text(f"tier {good} or {bad}"),
            ):
                assert hostile.bypassed(place, text), (n, ascii(place[:200]))
                assert not hostile.shown_through_formatter(place, text), (n, ascii(place[:200]))


def test_a_place_that_holds_the_head_of_the_text_raw_by_repr_or_by_ascii_bypasses_it_however_short(
    monkeypatch,
):
    """A write cut under the trace's run is still seen by its first characters: raw, by `repr` or by `ascii`, at 8,
    12, 20 and 63 characters, alone or beside the formatter's output."""
    hostile.formatter_spy(monkeypatch)
    text = hostile.combined() + "n" * 32
    good = shown.shown_name(text)
    for n in (8, 12, 20, 63):
        head = text[:n]
        for bad in (head, repr(head), ascii(head), f"{head!r}"[1:-1], ascii(head)[1:-1]):
            for place in (f"x {bad}", f"tier {good} or {bad}", f"{bad}, {good}"):
                assert hostile.bypassed(place, text), (n, ascii(place[:200]))
                assert not hostile.shown_through_formatter(place, text), (n, ascii(place[:200]))


def test_the_formatters_tagged_output_and_a_text_it_shows_whole_do_not_bypass(monkeypatch):
    hostile.formatter_spy(monkeypatch)
    text = hostile.combined() + "n" * 32
    for place in (
        shown.shown_name(text),
        shown.shown_repr(text),
        f"tier {shown.shown_name(text)}; as {shown.shown_repr(text)}",
        shown.bounded_text(text),
        shown.bounded_text(f"tier {shown.shown_repr(text)}"),
    ):
        assert not hostile.bypassed(place, text), ascii(place[:200])
        assert hostile.shown_through_formatter(place, text), ascii(place[:200])


@pytest.mark.parametrize(
    "text",
    [
        "n" * 10**6,
        "w" * 40,
        "ab\x1bcd\nefab\x1bcd\nef" + "n" * 32,  # its first characters again, inside its own writing
        hostile.combined() + "n" * 32,
    ],
    ids=["a million of one letter", "a word of one letter", "a head that repeats", "combined"],
)
def test_a_text_shown_only_through_the_formatter_does_not_bypass_it(monkeypatch, text):
    """First characters inside the text's own run, or inside a trace the formatter returned, are not a write of
    their own, however often they occur there."""
    hostile.formatter_spy(monkeypatch)
    for place in (
        shown.shown_name(text),
        f"tier {shown.shown_name(text)}; as {shown.shown_repr(text)}",
        shown.bounded_text(text),
        shown.bounded_text(f"tier {shown.shown_name(text)}"),
    ):
        assert not hostile.bypassed(place, text), ascii(place[:200])
        assert hostile.shown_through_formatter(place, text), ascii(place[:200])


def test_a_place_that_holds_raw_a_character_of_the_text_the_formatter_escapes_bypasses_it(
    monkeypatch,
):
    """A raw slice from the middle of the text, with no run and not its first characters, still bypasses by any
    control, bidirectional mark, separator or surrogate it carries (a newline splits a place, so it does not)."""
    hostile.formatter_spy(monkeypatch)
    text = hostile.combined() + "n" * 32
    good = shown.shown_name(text)
    escaped = [c for c in dict.fromkeys(text) if c != "\n" and not c.isprintable()]
    assert len(escaped) >= 6
    for bad in [text[3:30], *escaped]:
        for place in (f"x {bad}", f"tier {good} or {bad}"):
            assert hostile.bypassed(place, text), ascii(place[:200])
            assert not hostile.shown_through_formatter(place, text), ascii(place[:200])
    assert not hostile.bypassed(f"{good}\nnext line", text)


def test_a_sites_own_repr_of_a_cut_first_in_a_text_the_formatter_shows_whole_bypasses_it(
    monkeypatch,
):
    """The formatter writes no quote between its mark and a text: `shown_repr` puts its quote before the mark."""
    hostile.formatter_spy(monkeypatch)
    text = hostile.combined() + "n" * 32
    for place in (
        shown.bounded_text(f"{text[:20]!r} is refused"),
        shown.bounded_text(f"{text[:44]!r} is refused"),
        shown.shown_name("") + repr(text[:20]),
    ):
        assert hostile.bypassed(place, text), ascii(place[:200])
        assert not hostile.shown_through_formatter(place, text), ascii(place[:200])

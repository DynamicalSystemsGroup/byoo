"""The shared catalogue of impostors: values that are not exactly the kind a place declares.

`IMPOSTORS` maps an id, as the test files name it, to a builder: `IMPOSTORS[id](right)` gives a fresh value, built
from `right`, the value the place holds when it is right (a name's text, an ontology, a list of ids); a builder that
needs no such value ignores it. A method of an impostor that is hostile writes its name in `CALLS` (and most raise),
so a test asks `CALLS` whether a method of the value ran; `quiet()` empties it. Import it as `support.hostile` only:
a second copy under another name would keep a `CALLS` of its own, so it refuses to load under any other.

`grid(sites, values)` is the cases of each value at each site, with the ids `<site><sep><value>`.

`HOSTILE_TEXTS` maps an id to a text a caller may give that a shown text must hold bounded on one printable line;
`combined(...)` is one text holding them all, for a site that runs one case; `formatter_spy` and
`shown_through_formatter` tell whether a site showed a text through `byoo.shown` rather than by code of its own.

An id is here only where one value serves every file that names it (a value more hostile than a file's is taken,
since it can only make that file's test stricter). These ids stay in their files, each for the reason given:

- "a probe": the files' probes answer equality differently (false; a truthy name; true).
- "a text": its characters differ by file ("ab", "plant", "ontology", "abc"); in step_state_*, records_port_content
  and engines_call_values it is a valid or content value, not an impostor.
- "a list", "a tuple", "a set", "a dict": their members differ by file (the place's text, 1, "open", "write", none);
  in step_state_*, records_port_content and engines_call_values they are content values.
- "a frozenset": a value in step, a container class in coupling.
- "bytes": b"x", b"open", b"T" by file; records pins the number it shows.
- "bytearray", "range", "range of two digits": records pins the number shown for each, and takes empty ones too.
- "an enum member": its value is "red" in assembly and a status's text ("open") in the gate and status files.
- "one": the number 1 in tiers, a reach of one dimension in assembly.
- "a str": "R1" and "ab" in the two assembly catalogues.
- "str subclass", "int subclass", "float subclass", "bytes subclass": records_port_content pins each class's name.
- ids that name a type ("int", "str", "set", "list", "dict", "float", "tuple", "long", "Counter", ...): the same id
  is a plain value in one file and a hostile subclass in another.
- "a pairing", "a declaration of another kind", "an instance of another declaration class", "URIRef", "Literal":
  they are byoo's or rdflib's objects.

These ids are here, and one file keeps its own value: "an int subclass" (records_hostile_exact_kinds: an int
subclass whose methods raise), "a subclass of str that raises" (admissibility_hand_built_kinds: its hash raises too,
where facts and tierset need a hash, as a key), "a type" (engines_call_values: `str`), "a dataclass whose __getattribute__ raises"
and "a dict subclass whose items raise" (surface_bounded: shown_hostile's).
"""

from __future__ import annotations

import collections
import dataclasses
import datetime
import decimal
import enum
import fractions
import ipaddress
import itertools
import pathlib
import re
import uuid
from collections.abc import Callable, Mapping
from typing import Any

import pytest
from support import sizes

from byoo import shown

if __name__ != "support.hostile":
    raise ImportError(
        f"the impostor catalogue loads only as support.hostile, not as {__name__}: a second copy keeps its own CALLS"
    )

CALLS: list[str] = []


def quiet() -> None:
    """Forget every method that ran."""
    CALLS.clear()


def _ran(name: str, base: type, answers: Mapping[str, Any] | None) -> Callable[..., Any]:
    def method(self: Any, *a: Any, **k: Any) -> Any:
        CALLS.append(name)
        if answers is None:
            raise RuntimeError(f"the {name} of an impostor ran")
        if name in answers:
            return answers[name]
        return getattr(base, name)(self, *a, **k)

    return method


def hostile(
    base: type, *names: str, answers: Mapping[str, Any] | None = None, title: str = "", **body: Any
) -> type:
    """A subclass of `base` each of whose methods `names` writes its name in `CALLS`, then raises (no `answers`) or
    gives `answers[name]`, or what the base's method gives (`answers` given, the name not in it). Its hash stays the
    base's unless it is named."""
    ns = {n: _ran(n, base, answers) for n in names}
    if "__eq__" in names and "__hash__" not in names:
        ns["__hash__"] = base.__hash__
    return type(title or f"Hostile{base.__name__.title()}", (base,), {**ns, **body})


_TEXT = ("__eq__", "__ne__", "__repr__", "__str__")
_ORDER = ("__lt__", "__le__", "__gt__", "__ge__")
_SEQ = ("__iter__", "__len__", "__getitem__", "__contains__")
_MAP = ("items", "keys", "values", "get")
_PROBED = {  # a probe answers as the assembly catalogue's did; it is no "a probe" (see the docstring)
    "__repr__": "probe",
    "__str__": "probe",
    "__format__": "probe",
    "__lt__": False,
    "__bool__": True,
    "__len__": 1,
    "__hash__": 1,
    "__eq__": False,
    "__ne__": True,
    "__iter__": iter(()),
}
_SHOWN = (
    "__repr__",
    "__str__",
    "__format__",
    "__hash__",
    "__eq__",
    "__ne__",
    "__bool__",
    "__len__",
)

Text = type("Text", (str,), {})  # a subclass of str and nothing more
HostileText = hostile(
    str, *_TEXT, title="HostileText"
)  # its equality and text raise; its hash is str's
HostileHashText = hostile(HostileText, "__hash__", title="HostileHashText")
LoudText = hostile(
    str,
    *_TEXT,
    *_ORDER,
    *_SEQ,
    "__hash__",
    "__format__",
    "__add__",
    "__bool__",
    "strip",
    title="LoudText",
)
KeyText = hostile(
    str, *_TEXT, *_ORDER, *_SEQ, "__format__", "__add__", "__bool__", "strip", title="KeyText"
)  # every method of LoudText raises but its hash, which is str's: it can be a key or a member of a set
EqText = hostile(str, "__eq__", "__ne__", "__hash__", "__repr__", title="EqText")
LenText = hostile(str, "__len__", "__iter__", "__bool__", title="LenText")
LineText = hostile(
    LoudText, "isprintable", "encode", title="LineText"
)  # LoudText whose test of one printable line and whose encoding raise too
HashText = hostile(str, "__hash__", title="HashText")  # its hash raises; its equality is str's
IntSub = type("IntSub", (int,), {})
LoudInt = hostile(
    int, *_TEXT, "__format__", "__index__", "__int__", "__add__", "__hash__", title="LoudInt"
)
LoudFloat = hostile(float, *_TEXT, "__format__", "__float__", "__hash__", title="LoudFloat")
TickList = hostile(list, *_SEQ, "__eq__", title="TickList")
TickTuple = hostile(tuple, *_SEQ, title="TickTuple")
TickSet = hostile(set, *_SEQ[:2], "__contains__", title="TickSet")
TickFrozenset = hostile(frozenset, *_SEQ[:2], "__contains__", title="TickFrozenset")
TickDict = hostile(dict, *_MAP, *_SEQ[:3], title="TickDict")
Probe = hostile(object, *_SHOWN, *_SEQ, "__lt__", "__getattr__", answers=_PROBED, title="Probe")
_BARE = ("__repr__", "__str__", "__format__", "__hash__", "__eq__", "__bool__", "__len__")
Bare = hostile(
    object,
    *_BARE,
    answers={**{n: n for n in _BARE}, "__bool__": True, "__len__": 1, "__hash__": 1},
    title="Bare",
)  # no protocol a collection is read by; each method answers its own name (a truthy one) or as said
Raising = hostile(object, *_TEXT, "__hash__", title="Raising")  # its equality, hash and text raise
RaisingBool = hostile(
    object, *_TEXT, "__bool__", "__int__", "__index__", "__hash__", title="RaisingBool"
)
RaisingRepr = hostile(object, "__repr__", "__str__", "__format__", title="RaisingRepr")


Raises = hostile(
    object, *_SHOWN, "__iter__", "__getattribute__", title="Raises"
)  # every method, any attribute


@dataclasses.dataclass(frozen=True)
class DcGetattr:
    """A dataclass whose every attribute raises when read."""

    a: object = "x" * 5000

    def __getattribute__(self, name: str) -> Any:
        CALLS.append("DcGetattr.__getattribute__")
        raise RuntimeError("getattribute")


Loud = hostile(
    object,
    *(
        "__deepcopy__",
        "__copy__",
        "__reduce_ex__",
        "__reduce__",
        "__getstate__",
        "__eq__",
        "__repr__",
        "__str__",
    ),
    "__bool__",
    title="Loud",
    __hash__=lambda self: (CALLS.append("__hash__"), 7)[1],
    __class__=property(lambda self: (CALLS.append("__class__"), Loud)[1]),
)  # an object of the author's class: its copy, pickling, equality, text and truth raise


class Zone(datetime.tzinfo):
    """A zone of the author's kind: its offset writes that it ran."""

    def utcoffset(self, when: object) -> datetime.timedelta:
        CALLS.append("utcoffset")
        return datetime.timedelta(0)


Meta = hostile(type, "__eq__", "__hash__", answers={"__eq__": False, "__hash__": 1}, title="Meta")
OfMeta = Meta(
    "OfMeta", (), {}
)  # an object of a kind whose metaclass compares and hashes it by code of its own
Posing = hostile(
    type, "__eq__", "__ne__", answers={"__eq__": True, "__ne__": False}, title="Posing"
)
OfPosing = Posing(
    "OfPosing", (), {}
)  # a kind whose metaclass says it equals every kind (its hash stays type's)
Level = enum.IntEnum("Level", {"ONE": 1})


def _named(right: object) -> enum.StrEnum:
    return enum.StrEnum("Named", {"X": right if type(right) is str else "x"}).X


def _deep(n: int = 3000) -> list:
    out: list = []
    for _ in range(n):
        out = [out]
    return out


def _odd(base: type, mode: str) -> type:
    """A container subclass whose methods write that they ran and then raise (`raising`) or answer as the base does
    (`counting`); whose metaclass compares and shows it by code that raises (`meta`); or that never ends (`endless`)."""
    if mode == "meta":
        meta = hostile(type, *_TEXT, title="OddMeta")
        return meta(f"Odd{base.__name__.title()}", (base,), {})
    if mode == "endless":
        body = (
            {"items": lambda self: ((str(i), i) for i in itertools.count())} if base is dict else {}
        )
        return type(
            f"Odd{base.__name__.title()}",
            (base,),
            body or {"__iter__": lambda self: itertools.count()},
        )
    names = [
        n
        for n in (*_SEQ, *_TEXT, *_MAP, "__bool__", "__reversed__")
        if getattr(base, n, None) is not None
    ]
    return hostile(
        base, *names, answers=None if mode == "raising" else {}, title=f"Odd{base.__name__.title()}"
    )


class _OddMapping(collections.abc.Mapping):
    def __init__(self, content: Mapping) -> None:
        self.held = dict(content)

    def __getitem__(self, key: object) -> object:
        return self.held[key]

    def __iter__(self):
        return iter(self.held)

    def __len__(self) -> int:
        return len(self.held)


_HELD = {list: [1], tuple: (1,), set: {1}, frozenset: frozenset({1}), dict: {"a": 1}}
_ODD = {
    f"{b.__name__}-{m}": (lambda r, b=b, m=m: _odd(b, m)(_HELD[b]))
    for b in (list, tuple, dict, set, frozenset)
    for m in ("raising", "counting", "meta", "endless")
    if m != "endless" or b in (list, tuple, dict)
}
for _m, _a in (("raising", None), ("counting", {})):
    _ODD[f"mapping-{_m}"] = lambda r, a=_a: hostile(
        _OddMapping, *_SEQ, *_TEXT, *_MAP, answers=a, title="OddMapping"
    )({"a": 1})

ARMED = [True]  # a trap's attributes raise when read, except while it is built


def _trapped(self: object, name: str) -> Any:
    if ARMED[0]:
        CALLS.append(name)
        raise RuntimeError(f"attribute {name} read")
    return object.__getattribute__(self, name)


def trap(base: type, *args: Any, **kwargs: Any) -> object:
    """An instance of a subclass of `base` (built from `args`) every attribute of which raises when read."""
    ARMED[0] = False
    try:
        return type(f"Trap{base.__name__}", (base,), {"__getattribute__": _trapped})(
            *args, **kwargs
        )
    finally:
        ARMED[0] = True


class Net4(ipaddress.IPv4Network):
    """A block whose own initialiser holds another address before the base's runs."""

    __getattribute__ = _trapped

    def __init__(self, address: str, strict: bool = True) -> None:
        self.network_address = ipaddress.IPv4Address("192.168.0.0")
        super().__init__(address, strict)


def _net4(right: object) -> object:
    ARMED[0] = False
    try:
        return Net4("10.1.0.0/16")
    finally:
        ARMED[0] = True


_UTC = datetime.UTC
_EXOTIC: dict[str, Callable[[object], object]] = {
    "a fraction": lambda r: trap(fractions.Fraction, 1, 3),
    "a decimal": lambda r: trap(decimal.Decimal, "1.50"),
    "a complex number": lambda r: trap(complex, 1, 2),
    "a time with a zone": lambda r: trap(datetime.datetime, 2026, 12, 23, 7, 5, tzinfo=_UTC),
    "a time without a zone": lambda r: trap(datetime.datetime, 2026, 12, 23, 7, 5, fold=1),
    "a date": lambda r: trap(datetime.date, 2026, 12, 23),
    "a time of day": lambda r: trap(datetime.time, 7, 5, fold=1),
    "a duration": lambda r: trap(datetime.timedelta, 1, 2, 3),
    "an identifier": lambda r: trap(uuid.UUID, int=5),
    "an IPv4 address": lambda r: trap(ipaddress.IPv4Address, "10.1.0.0"),
    "an IPv6 address": lambda r: trap(ipaddress.IPv6Address, "fe80::5"),
    "a block of addresses": lambda r: trap(ipaddress.IPv4Network, "10.1.0.0/16"),
    "a block whose initialiser holds another address first": _net4,
    "an interface": lambda r: trap(ipaddress.IPv4Interface, "10.1.0.5/16"),
    "an IPv6 interface with a scope": lambda r: trap(ipaddress.IPv6Interface, "fe80::5%eth0/64"),
    "a path": lambda r: trap(pathlib.PurePosixPath, "a/b"),
    "a path of the other flavour": lambda r: trap(pathlib.PureWindowsPath, "a/b"),
}

Build = Callable[[object], object]

IMPOSTORS: dict[str, Build] = {
    # plain values of a kind other than the place's
    "none": lambda r: None,
    "an int": lambda r: 5,
    "zero": lambda r: 0,
    "int 0": lambda r: 0,
    "int 1": lambda r: 1,
    "a float": lambda r: 1.5,
    "float 1.0": lambda r: 1.0,
    "nan": lambda r: float("nan"),
    "float-nan": lambda r: float("nan"),
    "a bool": lambda r: True,
    "long bytes": lambda r: b"y" * 1_000_000,
    "a long str": lambda r: "x" * 10**6,
    "a long text": lambda r: "x" * 10**6,
    "a text of a million characters": lambda r: "x" * 10**6,
    "a lone-surrogate str": lambda r: "\ud800",
    "the text false": lambda r: "false",
    "the text true": lambda r: "true",
    "the empty text": lambda r: "",
    "an empty list": lambda r: [],
    "a list of a name": lambda r: [r],
    "a list holding an ontology": lambda r: [r],
    "a list of ints": lambda r: [5, 6],
    "a long list": lambda r: [0] * 100_000,
    "a deep list": lambda r: _deep(),
    "an empty tuple": lambda r: (),
    "a deque": lambda r: collections.deque(r),
    "a deque with a maxlen": lambda r: collections.deque(r, maxlen=10),
    "the keys of a dict": lambda r: dict.fromkeys(r, 1).keys(),
    "the values of a dict": lambda r: {i: i for i in r}.values(),  # type: ignore[union-attr]
    "a type": lambda r: int,
    "the class of the kind": lambda r: type(r),
    "the ontology class itself": lambda r: type(r),
    "an object": lambda r: object(),
    "an unrelated object": lambda r: object(),
    "a plain object": lambda r: object(),
    "a member of a str enum": _named,
    "a member of a str enumeration": _named,
    "a member of an enumeration of numbers": lambda r: Level.ONE,
    # subclasses of a plain kind
    "a subclass of str": lambda r: Text(r),
    "a plain subclass of str": lambda r: Text(r),
    "a str subclass": lambda r: LoudText(r),
    "a long str subclass": lambda r: LoudText("s" * 50_000),
    "a subclass of str whose equality and repr raise": lambda r: HostileText(r),
    "a subclass of str whose methods raise": lambda r: HostileText(r),
    "a hostile text": lambda r: HostileText(r),
    "hostile-text": lambda r: LoudText(r),
    "a subclass of str whose hash raises": lambda r: HostileHashText(r),
    "a subclass of str that raises": lambda r: KeyText(r),
    "a text subclass whose methods raise": lambda r: LoudText(r),
    "a text whose every method raises": lambda r: LoudText(r),
    "a subclass of str with its own equality": lambda r: EqText(r),
    "a text subclass whose size raises": lambda r: LenText(r),
    "an int subclass": lambda r: IntSub(1),
    "a huge int subclass": lambda r: LoudInt(10**5000),
    "a float subclass": lambda r: LoudFloat(1.5),
    "a list subclass": lambda r: TickList([r]),
    "a tuple subclass": lambda r: TickTuple((r,)),
    "a set subclass": lambda r: TickSet({r}),
    "a frozenset subclass": lambda r: TickFrozenset({r}),
    "a dict subclass": lambda r: TickDict({r: 1}),
    "a list subclass whose iteration raises": lambda r: TickList(["x" * 5000]),
    "a dict subclass whose items raise": lambda r: TickDict(a="x" * 5000),
    **_ODD,
    **_EXOTIC,
    # objects of the author's own class
    "an unrelated instance": lambda r: Probe(),
    "a bare probe": lambda r: Bare(),
    "a value whose equality raises": lambda r: Raising(),
    "an instance whose methods all raise": lambda r: Raises(),
    "an object whose every method raises": lambda r: Raises(),
    "an object whose truth raises": lambda r: RaisingBool(),
    "a raising repr": lambda r: RaisingRepr(),
    "a dataclass whose __getattribute__ raises": lambda r: DcGetattr(),
    "an object of the author's class": lambda r: Loud(),
    "a time with a zone of the author's kind": lambda r: datetime.datetime(
        2026, 12, 23, tzinfo=Zone()
    ),
    "an object of a kind with a metaclass of the author's": lambda r: OfMeta(),
    "an object of a kind whose metaclass says it equals every kind": lambda r: OfPosing(),
    # read by the scopes and the status field of a step, which test a text for one printable line
    "a text whose every method raises, isprintable and encode too": lambda r: LineText(r),
    "a subclass of str whose hash alone raises": lambda r: HashText(r),
    "a dict subclass whose every method raises, holding the place's entries": lambda r: _odd(
        dict, "raising"
    )(r if type(r) is dict else {r: 1}),
}


def impostor(name: str, right: object = "x") -> object:
    """A fresh value of the impostor `name`, built from `right`."""
    return IMPOSTORS[name](right)


def grid(sites: Mapping[str, Any], values: Mapping[str, Any], sep: str = "-") -> list:
    """Each value at each site, as parameters `(site, value)` with the id `<site><sep><value>`."""
    return [
        pytest.param(s, v, id=f"{sn}{sep}{vn}")
        for sn, s in sites.items()
        for vn, v in values.items()
    ]


# ---- hostile texts: what a text that a caller gives may hold, for the checks that a text is shown bounded ----

HOSTILE_TEXTS: dict[str, str] = {
    "long": "n" * sizes.FAR_OVER_TEXT,
    "newline": "a\nb",
    "esc": "a\x1bb",
    "astral": "a\U0001f600b",  # printable: a shown text keeps it unchanged
    "rtl": "\u05d0\u202e\u05d1",
    "c1": "a\x85b",
    "nul": "a\x00b",
    "surrogate": "a\ud800b",
    "bidi": "a\u2066b\u200fc",
    "line-separator": "a\u2028b",
    "long-newlines": "\n" * sizes.FAR_OVER_TEXT,
    "newlines": "\n" * sizes.FAR_OVER_TEXT,
    "million": "x" * sizes.FAR_OVER_TEXT,
    "escape": "a\x1b[31mb\x1b]0;t\x07c",
    "word": "w" * shown.TEXT_BOUND,
    "long name": "n" * sizes.FAR_OVER_TEXT,
    "c0": "a\x07b\x00c",
}
"""Each text by the id the test files give it. An id is here only where one text serves every file that names it;
these files keep their own text under the id: "bidi" (guidance_type_echo, command_boundary, echo_bounded,
overlay_key: other direction controls), "esc", "astral" and "long" (command_boundary: an escape sequence, 5000
astral characters, "x"), "c1" (overlay_key: two C1 controls) and records_port_content's own HOSTILE_TEXTS."""
COMBINED_PARTS = (
    "newline",
    "esc",
    "nul",
    "rtl",
    "bidi",
    "c1",
    "line-separator",
    "surrogate",
    "astral",
)


def combined(*leave_out: str) -> str:
    """One text that holds every part of `COMBINED_PARTS` but those named, then the long text (unless "long" is
    named): the hostile characters come first, where a shown name keeps them."""
    for part in leave_out:
        if part != "long" and part not in COMBINED_PARTS:
            raise KeyError(part)
    text = "".join(HOSTILE_TEXTS[p] for p in COMBINED_PARTS if p not in leave_out)
    return text if "long" in leave_out else text + HOSTILE_TEXTS["long"]


TAG = "\u27e6"
"""The mark the spy puts before each text the formatter returns: printable, and in no hostile text."""


def formatter_spy(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """From now on every text the formatter returns begins with `TAG`; the list it gives is the texts the formatter
    escaped. Every entry of `byoo.shown` that shows a text escapes it, or its first characters, by `shown._escape`
    (the code under test imports the entries by name, so the spy is put there)."""
    seen: list[str] = []
    real = shown._escape

    def spy(text: str) -> str:
        seen.append(text)
        return TAG + real(text)

    monkeypatch.setattr(shown, "_escape", spy)
    return seen


_SHORT = 8
"""The first characters of a text by which a place is searched for it: any write of the text, cut to `_SHORT`
characters or longer, holds them (raw, as `ascii`, `repr` or the formatter writes them, or escaped twice)."""
_RUN = 16
"""The least run of the text's last character (the combined text ends in a run of plain letters, which survives every
escaping) taken as a trace of the text in a place."""


def _written(text: str) -> str:
    """`text` as the formatter's contract writes it: each character `str.isprintable` rejects as `ascii` does."""
    return "".join(c if c.isprintable() else ascii(c)[1:-1] for c in text)


def _lead_and_runs(place: str, text: str) -> tuple[str, list[re.Match]]:
    last = text[-1]
    rest = str.rstrip(text, last)
    if len(text) - len(rest) < _RUN or not last.isalpha() or not last.isascii():
        raise ValueError("a text a site is checked with ends in a long run of one plain letter")
    return TAG + _written(rest), list(re.finditer(f"(?<!{last}){last}{{{_RUN},}}", place))


def _traces(place: str, text: str) -> list[bool]:
    """For each trace of `text` in `place` (a run of its last character, as long as `_RUN` or longer), whether it
    stands right after `TAG` and the rest of the text as the formatter writes it: the formatter returned it."""
    lead, runs = _lead_and_runs(place, text)
    return [m.start() >= len(lead) and place.startswith(lead, m.start() - len(lead)) for m in runs]


def _returned(place: str, text: str) -> list[tuple[int, int]]:
    """Where `place` holds a trace of `text` the formatter returned: from its `TAG` to the end of its run."""
    lead, runs = _lead_and_runs(place, text)
    return [
        (m.start() - len(lead), m.end())
        for m in runs
        if m.start() >= len(lead) and place.startswith(lead, m.start() - len(lead))
    ]


def _escaped_again(head: str) -> set[str]:
    """`head` escaped twice: as `ascii(ascii(...))` writes it, and as the formatter writes it with each backslash
    escaped again (the formatter never doubles a backslash: it is printable)."""
    return {ascii(ascii(head)[1:-1])[1:-1], _written(head).replace("\\", "\\\\")} - {_written(head)}


def _heads(place: str, text: str) -> list[bool]:
    """For each place where `place` holds the first `_SHORT` characters of `text` as the formatter writes them,
    whether they stand right after `TAG` (`shown_repr` puts its quote before it), or inside a trace the formatter
    returned: the formatter returned them, and did not show them whole again inside a text of the site's own. First
    characters that are all the text's last letter are a piece of its run, which `_traces` reads: none is counted."""
    head = text[:_SHORT]
    if set(head) == {text[-1]}:
        return []
    written = _written(head)
    lead = re.compile(f"{TAG}$")
    returned = _returned(place, text)
    return [
        bool(lead.search(place, 0, m.start()))
        or any(a < m.start() and m.start() + len(written) <= b for a, b in returned)
        for m in re.finditer(f"(?={re.escape(written)})", place)
    ]


def _raw_controls(place: str, text: str) -> bool:
    """Whether `place` holds, raw, a character of `text` the formatter escapes (a control, a bidirectional mark, a
    separator, a surrogate), from any slice of it: a newline splits a place, so it is not one of them."""
    return any(c in place for c in set(text) if c != "\n" and not c.isprintable())


def bypassed(place: str, text: str) -> bool:
    """Whether `place` (a text a site made while `formatter_spy` was on) holds `text` in a form the formatter did not
    return, cut to any length from `_SHORT` characters up: raw, as `ascii` or `repr` writes it, escaped twice, or
    inside a text the formatter then showed whole (where its first characters, or its trace, do not stand right
    after `TAG`); or any slice of it that holds, raw, a character the formatter escapes. A place with no trace of
    the text does not."""
    head = text[:_SHORT]
    written = _written(head)
    if any(
        other != written and other in place for other in (head, ascii(head)[1:-1], repr(head)[1:-1])
    ):
        return True
    if any(twice in place for twice in _escaped_again(head)) or _raw_controls(place, text):
        return True
    return not all(_heads(place, text)) or not all(_traces(place, text))


def shown_through_formatter(place: str, text: str) -> bool:
    """Whether `place` shows `text`, and only as the formatter returned it (see `bypassed`): a site that wrote the
    text by code of its own, anywhere in the place, fails, whatever else it showed through the formatter."""
    return not bypassed(place, text) and any(_traces(place, text))

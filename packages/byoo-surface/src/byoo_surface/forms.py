"""The surface's named codecs for X_D: the forms an entry names by key (design 7.2).

An entry names its form in its bundle's `form` part as a plain mapping: the codec's `key`, and the settings and
functions that codec takes from the entry. The registry resolves the key here when it installs the pairing
(`resolve`); an unknown key, a missing function or a setting of the wrong kind refuses the installed pairing
with one line naming it. The codecs are generic: each is named by what it writes, and whatever a codec needs of
an entry's own reading or writing (a reader of its files, the graph of its records, where each record's file
lies) is a function the entry supplies, never something this module imports.

Each codec is faithful: what it writes, the entry's reader reads back equal, of the same kinds (a float to the
bit, NaN as NaN), and the same records always give the same bytes. Each `write` ends with a guard: it reads the
files back and refuses, with a `ValueError` of one line naming the record or the file and before anything is
written, a state that does not read back equal. The guard refuses only what the form cannot represent at all
(`write`'s list under each codec); everything else is written faithfully.

A codec owns only what it writes. Given the state's files as they stand (`write(records, before)`), it keeps
everything else in them as found and writes it back unchanged: a file holding a record that did not change is
written back byte for byte; a file that holds no record (a Markdown file with no front matter, a text file) is
kept as it is; and in a file it writes anew, the text it did not write (a page's prose, a front-matter line
whose value did not change, a Turtle statement the entry's reading does not take in) is kept as written. A
write that would change a value the kept text also states is refused, naming the file. Every file the state
holds, written or kept, must be one a file system holds as itself beside the others (`paths_problem`): no file
is a folder of another, no two are one on a file system that ignores case or Unicode normalisation, no part of
a path is longer than 255 bytes and no path longer than `PATH_BYTES`; else the write is refused naming both.

Reading is bounded: a file larger than its limit, one a reader cannot read, or a record nesting deeper than
`READ_DEPTH` (or, on a page, expanding past its limit of values through YAML aliases) is refused with one line
naming the file, and for a limit the limit, its value and the store setting that raises it (`Limits`: each
limit is a setting a store gives `read` and `write`, `FILE_BYTES` and `NODES` by default; the nesting bound is
fixed), never a raise of another kind.

- `markdown-front-matter` (`MarkdownFrontMatter`, `text/markdown`): one Markdown file per record at the record's
  own name (a relative path ending `.md`). The record's fields are the front matter, one `key: value` line
  each in the record's order, written in a YAML that any YAML 1.1 reader reads back equal: every text and key
  double-quoted with every character outside the printable set escaped (so `yes`, `null`, `042` and a
  control character stay texts), a float in a form that keeps it a float (`1.0e+300`, `.nan`, `-.inf`), bytes
  as `!!binary` and a set as `!!set`, lists and mappings in flow style, a key longer than a YAML reader takes
  as a plain key written as an explicit key (`? key`). One field the entry names (`listed`) is written in
  the body instead, under the heading the entry names (`heading`), one `- [[member]]` line per member, when
  its value is a list of texts each of which such a line gives back (printable, trimmed, with none of
  `[ ] | # ^ . / \\` or a backquote); any other value of it stays in the front matter. A page's own text
  outside those lines is kept; when the kept text names members too, the members written under the heading
  are those it does not. The entry supplies the reader (`read`, the files to records; a file it reads as no
  record is kept) and may supply `check` (a record's name and data; `ValueError` for one its reader would not
  read as one of its files). The guard refuses: a name that is not a relative path to a `.md` file or is in a
  folder beginning with a dot (a YAML-and-Markdown file there is not read back); what `check` refuses; a tuple,
  a frozenset or a mapping key of either (YAML's safe kinds have no tuple and no frozen set: they would read
  back as a list and a set).
- `rdf-turtle` (`RdfTurtle`, `text/turtle`): Turtle files. The entry supplies `graph` (records to an rdflib
  graph), `places` (a record's name and data to the relative paths of the files that hold it) and `read`
  (each file's path and parsed graph to the records), and may supply `placed` (the field that the place of a
  record's files gives, such as ANT's scope: a record whose value of it the entry's reader does not read back
  from the place as written cannot be kept, and is refused on one line naming the file). Where the entry's reading of its graph does not give a
  record back exactly (Turtle keeps a field's values as a set and a typed literal's value normalised, and an
  entry's reader reads what its form declares: a field's order, a repeated value, a scope's shape, a key it
  does not read, a plain JSON value beside value objects), the codec adds to each file holding the record one
  triple: the record's exact copy, `<record> <EXACT> "{...}"^^rdf:JSON`, with a digest of what the entry read
  when it was written. On reading, the copy stands for the record only while the entry still reads the same
  from the other triples; once the Turtle was changed outside the surface, the entry's reading wins. A record
  the entry's reader gives back exactly gets no copy, so an entry's worked records are plain Turtle. A file
  is read with no base: a relative IRI (one the file's own `@base` does not make absolute) would be read
  against the service's working folder, so the file is refused, naming it; so is a copy that is not one. A
  statement the entry's reading does not take in is kept after the line `# kept as found`, as written (a
  statement that mixes such triples with the codec's own keeps those triples, one per line). The guard
  refuses: a record name that is not an IRI (the subject of its triples); a value object that is no RDF term
  (`terms_problem`); a kind JSON has no form for (a tuple, a set, a frozenset, bytes, a mapping key that is
  not a text: they would read back as something else).

Every value a codec reads back is handed on as plain data (`plain`): an RDF term an entry's reader returns is
turned into its JSON-LD value object (`{"@id": iri}`, `{"@value": text, "@language": tag}` with the tag as
written, `{"@value": text, "@type": iri}` with the lexical form as written, or the bare text of a plain
literal), and any subclass of a text or a number into the plain value, since the base refuses scalar
subclasses at its boundary; a mapping's key that is a text of any kind (a record's IRI, say) becomes its plain
text.

Only the exact containers (a `dict`, a `list`, a `tuple`; a `set` and a `frozenset` where a form holds one) are
plain values. A subclass of one, or a mapping that is no dict, is judged by its kind and never read through its
own methods: a request that holds one is refused by its kind before the step runs, a codec's `write` refuses it
as a kind its form has no place for, `same` finds it unequal to anything, and `plain` leaves it as it is.

A request's RDF terms are checked by `terms_problem` before the step runs: a mapping with a key beginning `@` is
a value object, of exactly one of four shapes, `{"@value": text}`, `{"@value": text, "@language": tag}`,
`{"@value": text, "@type": IRI}` or `{"@id": IRI}`. Every text a refusal shows (a key, a part of a path, a
value) is shown by `shown`: at most 4000 characters, the first `SHOWN` and then how many there are, with each
character outside the printable set escaped, so a refusal is one line. A refusal shows a name a request gave as
one printable line: its text with control and direction characters written as escapes, whole to 1000
characters of that written text and then its head and its length, and never more than 4000 characters in all
(a name is an operation, an argument, an entry, an instance or a snapshot, shown with the limit `NAME_SHOWN`;
the limit counts the written text, so a newline counts two and a direction control six; a text of several
names is bounded as a whole).
"""

from __future__ import annotations

import base64
import contextvars
import functools
import hashlib
import json
import math
import re
import unicodedata
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any

KEY = "key"
"""The entry of a form part that names its codec."""

MARKDOWN = "markdown-front-matter"
TURTLE = "rdf-turtle"

FENCE = "---"
EXACT = "urn:x-byoo-surface:exact"
"""The predicate of a record's exact copy in a Turtle file."""
RDF_JSON = "http://www.w3.org/1999/02/22-rdf-syntax-ns#JSON"
KEPT = "# kept as found"
"""The line after which a Turtle file holds what it keeps as found."""

SHOWN = 3900
"""The most characters of a text a refusal shows (then how many there are: 4000 at most in all)."""
NAME_SHOWN = 1000
"""The most characters of the written text of a name a request gives (an operation, an argument, an entry, an
instance, a snapshot) a refusal shows whole: the base's own limit for a name, so several names fit one line of
4000."""
DEPTH = 200
"""How deeply the shape check follows nested values (the step's own bound)."""
READ_DEPTH = 250
"""How deeply a record read from a file may nest."""
NODES = 100_000
"""The most values one page's record may hold once its YAML aliases are expanded, by default (the store
setting `expanded_values`)."""
FILE_BYTES = 16 * 1024 * 1024
"""The largest file a codec reads, by default (the store setting `file_bytes`)."""
LIMIT_SETTINGS = ("file_bytes", "expanded_values")
"""The store settings that raise or lower the read limits."""
LIMIT_MAX = {"file_bytes": 1 << 40, "expanded_values": 10**9}
"""The largest value each limit's setting takes."""
PART_BYTES = 255
"""The longest part of a path a file system holds."""
PATH_BYTES = 800
"""The longest path of a state file under the state's folder (a local copy's folder comes before it)."""

_IRI = re.compile(r"[A-Za-z][A-Za-z0-9+.\-]*:[^\x00-\x20<>\"{}|^`\\\x7f-\x9f]*")
_TAG = re.compile(r"[A-Za-z]+(?:-[A-Za-z0-9]+)*")
"""A language tag as Turtle takes one."""
_MEMBER_BAD = re.compile(r"[\[\]|#^./\\`]")
_MEMBER_LINE = re.compile(rb"- \[\[(.+)\]\]")
_LONG_KEY = 1000
"""A YAML reader takes a plain key of at most 1024 characters; a longer one is written as an explicit key."""
_NO_BASE = "http://x-byoo-surface-relative.invalid/"
"""The base the form's own graphs are read again against, after a file has passed the check for relative IRIs."""
_READ_ERRORS = (
    ValueError,
    TypeError,
    RuntimeError,
    LookupError,
    AttributeError,
    ArithmeticError,
    SyntaxError,
    OSError,
    AssertionError,
)
"""What an entry's reader or a parser may raise on a file it cannot read."""
_ESCAPES_SHOWN = {"\n": "\\n", "\r": "\\r", "\t": "\\t"}


# ---- texts as a refusal shows them -------------------------------------------------------------------------


def _escaped(c: str, quoted: bool) -> str:
    if quoted and c in "`\\":
        return "\\" + c
    if c.isprintable():
        return c
    if c in _ESCAPES_SHOWN:
        return _ESCAPES_SHOWN[c]
    o = ord(c)
    if o < 0x100:
        return f"\\x{o:02x}"
    if o < 0x10000:
        return f"\\u{o:04x}"
    return f"\\U{o:08x}"


def _rest(iri: str, base: str, scheme: str) -> str:
    """The relative reference an IRI read against `base` stands for: what follows the base, or (of a
    scheme-relative reference, which keeps its own host) what follows the scheme."""
    return iri[len(base) :] if iri.startswith(base) else iri[len(scheme) :]


def _bounded(text: str, quoted: bool, room: int = SHOWN) -> str:
    out, length, taken = [], 0, 0
    for c in text[:room]:
        piece = _escaped(c, quoted)
        if length + len(piece) > room:
            break
        out.append(piece)
        length += len(piece)
        taken += 1
    body = "".join(out)
    if taken < len(text):
        body += f"... (first {taken} shown, {len(text)} characters)"
    return body


def bounded(text: str, room: int = SHOWN) -> str:
    """`text` as one printable line of at most 4000 characters: its text with control and direction characters
    written as escapes, whole to `room` characters (`SHOWN` unless given) of that written text and then its
    head and its length. The head is the whole characters whose written text fits `room`; the length is
    that of `text` itself."""
    return _bounded(str.__str__(text), quoted=False, room=room)


def shown(value: Any, room: int = SHOWN) -> str:
    """`value` as a refusal shows it: a text in backquotes, written as one printable line as `bounded` does (a
    backquote and a backslash written as escapes too) to at most `room` characters; any other value by its
    kind. A name a request gives is shown with `room=NAME_SHOWN`: its text with control and direction
    characters written as escapes, whole to 1000 characters of that written text and then its head and its
    length."""
    if issubclass(type(value), str):  # by type: no method of the value runs
        return "`" + _bounded(str.__str__(value), quoted=True, room=room) + "`"
    return type(value).__name__


def fitted(before: str, value: Any, after: str = "", *, setting: bool = False) -> str:
    """`before`, `value` as `shown` gives it (as `setting_shown` gives it, for a store setting's value) and
    `after`, as one line of at most 4000 characters: the value is given the room the rest leaves."""
    room = max(SHOWN - len(before) - len(after) - 2, 100)
    middle = setting_shown(value, room) if setting else shown(value, room)
    return before + middle + after


def setting_shown(value: Any, room: int = SHOWN) -> str:
    """A store setting's refused `value` as a refusal shows it: a text by `shown`; True, False, None, an integer
    or a float by its value (an integer of more than about 900 digits only by how many it has, never converted
    to text); any other value by its kind."""
    if issubclass(type(value), str):
        return shown(value, room)
    if value is None:
        return "None"
    if issubclass(type(value), bool):
        return bool.__repr__(value)
    if issubclass(type(value), int):
        bits = int.bit_length(value)
        if bits > 3000:
            return f"an integer of about {bits * 30103 // 100000 + 1} digits"
        return int.__repr__(value)
    if issubclass(type(value), float):
        return float.__repr__(value)
    return _bounded(type(value).__name__, quoted=False, room=60)


def _key_text(key: Any) -> str:
    return str.__str__(key) if issubclass(type(key), str) else setting_shown(key)


# ---- plain data ---------------------------------------------------------------------------------------------


class _TooLarge(Exception):
    pass


@dataclass(frozen=True)
class Limits:
    """The read limits a store gives its codecs: the largest file (`file_bytes`) and the most values one page's
    record may hold once its YAML aliases are expanded (`expanded_values`), each named by its store setting."""

    file_bytes: int = FILE_BYTES
    expanded_values: int = NODES


def limit_problem(setting: str, value: Any) -> str | None:
    """Why `value` cannot be the read limit `setting`, or None: a whole number from 1 to its `LIMIT_MAX`."""
    top = LIMIT_MAX[setting]
    if type(value) is not int or not 1 <= value <= top:
        return fitted(
            f"the store setting `{setting}` is ",
            value,
            f", not a whole number from 1 to {top}",
            setting=True,
        )
    return None


_DEFAULTS = Limits()
_LIMITS: contextvars.ContextVar[Limits] = contextvars.ContextVar("limits")
"""The limits the read or write under way runs with."""


def _under(limits: Limits | None) -> contextvars.Token[Limits] | None:
    return None if limits is None else _LIMITS.set(limits)


def _restore(token: contextvars.Token[Limits] | None) -> None:
    if token is not None:
        _LIMITS.reset(token)


def _derives(kind: type, bases: tuple[type, ...]) -> bool:
    """Whether `kind` is one of `bases` or has one among its own bases, read from the kind's `__mro__` alone:
    no method of the kind, of its metaclass or of an abstract base's check runs."""
    return any(c is b for c in type.__dict__["__mro__"].__get__(kind) for b in bases)


def plain(value: Any) -> Any:
    """`value` as plain data: RDF terms as JSON-LD value objects, scalar subclasses as plain scalars. A value
    nesting deeper than `READ_DEPTH` raises `ValueError`."""
    problem = sharing_problem(value)
    if problem is not None:
        raise ValueError(f"a value that {problem}")
    try:
        return _plain(value, [None], 0)
    except _TooLarge as big:
        raise ValueError(str(big)) from None


def _plain(value: Any, left: list, depth: int) -> Any:
    from rdflib.term import BNode, Literal, URIRef

    if depth > READ_DEPTH:
        raise _TooLarge(f"a value nested more than {READ_DEPTH} levels")
    if left[0] is not None:
        left[0] -= 1
        if left[0] < 0:
            raise _past(_LIMITS.get(_DEFAULTS).expanded_values)
    kind = type(value)
    if kind is dict:
        return {_key(k): _plain(v, left, depth + 1) for k, v in value.items()}
    if kind is list or kind is tuple:
        return [_plain(v, left, depth + 1) for v in value]
    if _derives(kind, (list, tuple, dict, Mapping, set, frozenset)):
        return value  # no plain value: left as it is, and no method of it runs
    if isinstance(value, URIRef):
        return {"@id": str.__str__(value)}
    if isinstance(value, BNode):
        return {"@id": "_:" + str.__str__(value)}
    if isinstance(value, Literal):
        text = str.__str__(value)
        if value.language:
            return {"@value": text, "@language": str.__str__(value.language)}
        if value.datatype is not None:
            return {"@value": text, "@type": str.__str__(value.datatype)}
        return text
    if isinstance(value, bool) or value is None:
        return value
    if isinstance(value, str):
        return str.__str__(value)
    if isinstance(value, int):
        return int(value)
    if isinstance(value, float):
        return float(value)
    return value


def _past(limit: int) -> _TooLarge:
    return _TooLarge(
        f"more than {limit} values once its YAML aliases are expanded, past the limit of "
        f"{limit} (the store setting `expanded_values` raises it)"
    )


def _expanded(value: Any, limit: int) -> int:
    """How many values `value` holds as a read counts them (the value, each item of a list, each value of a
    mapping; a shared part at every place it stands), or `limit` + 1 once it holds more. Walked without
    recursion, by exact kind (the code of a subclass never runs); a part within itself is counted, not
    entered."""
    count = 0
    walk, held, on_path = [iter((value,))], [0], set()
    while walk:
        for item in walk[-1]:
            count += 1
            if count > limit:
                return count
            kind = type(item)
            if (kind is list or kind is dict) and id(item) not in on_path:
                walk.append(iter(item) if kind is list else iter(dict.values(item)))
                held.append(id(item))
                on_path.add(id(item))
                break
        else:
            walk.pop()
            on_path.discard(held.pop())
    return count


def _key(key: Any) -> Any:
    """A mapping's key as plain data: a text of any kind (an IRI, a literal) as its plain text."""
    return str.__str__(key) if isinstance(key, str) else plain(key)


# ---- the shape of RDF terms ------------------------------------------------------------------------------


def _encodes(text: str) -> bool:
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


def is_iri(value: Any) -> bool:
    """Whether `value` is a text Turtle takes as an IRI: a scheme, then no space, control or `<>"{}|^`\\`."""
    return type(value) is str and bool(_IRI.fullmatch(value)) and _encodes(value)


def term_problem(value: Mapping[str, Any]) -> str | None:
    """What makes the mapping `value` an ill-formed RDF term, or None: None also for a mapping with no key
    beginning `@` (a plain nested object, not a term)."""
    keys = list(value)
    if not any(isinstance(k, str) and k.startswith("@") for k in keys):
        return None
    if "@id" in value:
        if set(keys) != {"@id"}:
            others = ", ".join(sorted(_key_text(k) for k in keys if k != "@id"))
            return f"an `@id` object with other keys ({shown(others)})"
        if not is_iri(value["@id"]):
            return f"`@id` {shown(value['@id'])} is not an IRI"
        return None
    if "@value" not in value:
        return (
            f"a value object with no `@value` (keys {shown(', '.join(_key_text(k) for k in keys))})"
        )
    extra = [k for k in keys if k not in ("@value", "@language", "@type")]
    if extra:
        return (
            "a value object with a key besides `@value`, `@language` and `@type`: "
            f"{shown(_key_text(extra[0]))}"
        )
    if "@language" in value and "@type" in value:
        return "a value object with both `@language` and `@type`"
    if type(value["@value"]) is not str:
        return f"`@value` is {shown(value['@value'])}, not a text"
    if "@language" in value:
        tag = value["@language"]
        if type(tag) is not str or not _TAG.fullmatch(tag):
            return f"`@language` {shown(tag)} is not a language tag"
    if "@type" in value and not is_iri(value["@type"]):
        return f"`@type` {shown(value['@type'])} is not an IRI"
    return None


def _segment(key: Any) -> str:
    return _key_text(key)[:SHOWN]


_END = object()
"""On the walk's stack, the mark that the walk of one value has ended."""


def is_scalar_kind(kind: type) -> bool:
    """Whether `kind` is exactly one of JSON's scalars (compared by identity: no method of a kind runs)."""
    return kind is str or kind is int or kind is float or kind is bool or kind is type(None)


def _place(at: Any) -> str:
    """The text of a place of the walk of `terms_problem`, which holds a place as links (the place above, the
    key or the index, and whether it is a key; None at the top) and makes its text only for the problem it
    reports: a key is joined with a dot (none after an empty text), an index in brackets."""
    links: list[tuple[Any, bool]] = []
    while at is not None:
        at, step, keyed = at
        links.append((step, keyed))
    text = ""
    for step, keyed in reversed(links):
        if keyed:
            text = f"{text}.{_segment(step)}" if text else _segment(step)
        else:
            text = f"{text}[{step}]"
    return text


def terms_problem(value: Any, budget: int | None = None, kinds_only: bool = False) -> str | None:
    """The first ill-formed RDF term anywhere in `value` (mappings, lists and tuples followed), with where it
    is, as one bounded line (`bounded`), or None. The walk follows `value` as a tree, in its order, but a
    value reached again below nothing new is not walked again: `done` holds, by `id`, the least depth at
    which a value's walk has ended with no problem (with the value, so that its `id` stays its own), and a
    repeat at that depth or deeper is skipped (its answer cannot differ); a repeat nearer the top is walked
    again, since the bound may now hide less. With a `budget`, the walk ends with None after that many values
    (a caller that has refused `value` for its sharing asks only for a problem met near the start). With
    `kinds_only` the terms are not judged: the walk finds only a container of a kind that is no plain value.
    A place's text is made only for the problem found (`_place`), never for each value walked. With no budget
    (which counts every value), a scalar, below which nothing can be found, is not put on the stack, nor is the
    end of a container that holds nothing else (met again, it is judged again, as quickly)."""
    stack: list[tuple[Any, Any, int]] = [(value, None, 0)]
    done: dict[int, tuple[int, Any]] = {}
    counted = budget is not None
    while stack:
        item, at, depth = stack.pop()
        if budget is not None:
            budget -= 1
            if budget < 0:
                return None
        if item is _END:
            held = done.get(id(at))
            done[id(at)] = (depth if held is None else min(held[0], depth), at)
            continue
        if depth > DEPTH:
            continue  # the step refuses a value nested too deeply, with its own refusal
        kind = type(item)
        if kind is dict:
            if done.get(id(item), (DEPTH + 1,))[0] <= depth:
                continue
            problem = None if kinds_only else term_problem(item)
            if problem is not None:
                where = _place(at)
                return bounded(f"{problem}, at {where}" if where else problem)
            below = [
                (v, (at, k, True), depth + 1)
                for k, v in reversed(item.items())
                if counted or not is_scalar_kind(type(v))
            ]
        elif kind is list or kind is tuple:
            if (not item and not counted) or done.get(id(item), (DEPTH + 1,))[0] <= depth:
                continue
            below = [
                (item[i], (at, i, False), depth + 1)
                for i in range(len(item) - 1, -1, -1)
                if counted or not is_scalar_kind(type(item[i]))
            ]
        elif is_scalar_kind(kind):
            continue
        elif _derives(kind, (list, tuple, dict, Mapping)):  # no plain value: refused by its kind
            return bounded(f"a value of kind {kind.__name__}, at {_place(at) or 'the top'}")
        else:
            continue
        if below or counted:
            stack.append((_END, item, depth))
            stack.extend(below)
    return None


_CONTAINERS = (list, tuple, dict, set, frozenset)
"""The containers a plain value holds; a subclass of one is judged by its kind, never by its methods."""


def _kind_among(t: type, kinds: tuple[type, ...]) -> bool:
    """Whether `t` is one of `kinds` exactly, compared by identity: membership and `==` ask the type's own `__eq__`,
    which is its metaclass's to define. The base's `kind_among` answers the same; this module keeps its own, since
    the codecs import nothing but the standard library."""
    return any(t is k for k in kinds)


def _exact(kind: type) -> bool:
    """Whether `kind` is one of the containers itself (compared by identity, so that no method of a subclass or
    of its metaclass runs)."""
    return _kind_among(kind, _CONTAINERS)


def _held(item: Any) -> list[Any] | None:
    """What a container holds as the step's copy reads it, through the base kind's own operations (no code of
    a subclass runs), or None for a value that is no container the copy follows (a mapping that is no dict
    is refused by the copy)."""
    t = type(item)
    if issubclass(t, dict):
        return [x for pair in dict.items(item) for x in pair]
    if issubclass(t, list):
        return list(list.__iter__(item))
    if issubclass(t, tuple):
        return list(tuple.__iter__(item))
    if issubclass(t, frozenset):
        return list(frozenset.__iter__(item))
    if issubclass(t, set):
        return list(set.__iter__(item))
    return None


def _follows(item: Any) -> bool:
    """Whether `_held` reads `item` (by its kind alone: nothing is read)."""
    return issubclass(type(item), (dict, list, tuple, frozenset, set))


def _opened(item: Any) -> bool:
    """Whether the walk of `sharing_problem` opens `item`: a container `_held` reads, but not an empty list,
    tuple or dict (told by identity and the base length), which holds nothing and so stands in one place of
    the copy wherever it stands, as a scalar does."""
    kind = type(item)
    if kind is list or kind is tuple or kind is dict:
        return bool(item)
    return _follows(item)


def sharing_problem(value: Any) -> str | None:
    """Why the copy of `value` would hold too many values, or None. A copy is a tree: a container held in
    several places is copied once for each place. The copy holds one value for each place of each container
    and for each place it holds a value in, where `value` holds each container's once; the problem is a
    difference of more than `NODES` between the two, so a value that holds no container twice has none,
    whatever its size. The walk meets each container once, and reads it as the copy does (`_held`), once: what
    it read is kept on the stack, beside the mark that the container's walk ends, while what it holds is walked.
    A container that holds itself is left to the copy, which refuses it."""
    if not _follows(value):
        return None
    places: dict[
        int, tuple[int, Any]
    ] = {}  # a walked container: its places in the copy, and itself
    open_: set[int] = set()
    once = 1
    stack: list[tuple[Any, list[Any] | None]] = [(value, None)]  # with what it holds, at its end
    while stack:
        item, ended = stack.pop()
        if ended is not None:
            places[id(item)] = (
                1 + sum(places[id(x)][0] if id(x) in places else 1 for x in ended),
                item,
            )
            open_.discard(id(item))
            once += len(ended)
        elif id(item) not in places and id(item) not in open_:
            held = _held(item)
            assert held is not None
            open_.add(id(item))
            stack.append((item, held))
            stack.extend((x, None) for x in held if _opened(x))
    extra = places[id(value)][0] - once
    if extra > NODES:
        return (
            f"holds parts in several places, so that its copy would hold more than {NODES} values "
            f"beyond the {once} it holds"
        )
    return None


# ---- equality, the guard and the paths of a state's files -------------------------------------------------


def same(a: Any, b: Any) -> bool:
    """Equal and of the same kinds all through; a float equal to the bit (NaN is NaN, -0.0 is -0.0). A pair
    of values met again (the same two objects, however they are shared) is compared once. A subclass of a
    container is no plain value: it is never equal to anything, and none of its methods runs."""
    stack = [(a, b)]
    met: set[tuple[int, int]] = set()
    while stack:
        x, y = stack.pop()
        if type(x) is not type(y) or (issubclass(type(x), _CONTAINERS) and not _exact(type(x))):
            return False
        if type(x) is float:
            if repr(x) != repr(y):
                return False
        elif type(x) is dict:
            if (id(x), id(y)) in met:
                continue
            met.add((id(x), id(y)))
            if len(x) != len(y):
                return False
            # a key's kind by the identity of its type (both maps hold their keys, so no id is reused here): a
            # type's own `==` is its metaclass's to define
            kinds = {(id(type(k)), k) for k in y}
            for k, v in x.items():
                if (id(type(k)), k) not in kinds:
                    return False
                stack.append((v, y[k]))
        elif _kind_among(type(x), (list, tuple)):
            if (id(x), id(y)) in met:
                continue
            met.add((id(x), id(y)))
            if len(x) != len(y):
                return False
            stack.extend(zip(x, y, strict=True))
        elif x != y:
            return False
    return True


def _shown_json(value: Any) -> str:
    """A value as JSON, shown bounded; a value JSON cannot show (a whole number past Python's digit limit)
    is named by its kind."""
    try:
        return shown(json.dumps(value, ensure_ascii=True))
    except (TypeError, ValueError, RecursionError):
        return f"(a {type(value).__name__} JSON cannot show)"


def _guard(
    records: Mapping[str, Any], files: dict[str, bytes], read: Callable[[dict], dict]
) -> dict[str, bytes]:
    """`files` when they read back equal to `records`; else the one-line `ValueError` naming the record."""
    try:
        got = read(files)
    except ValueError as exc:
        first = next(iter(records), "")
        raise ValueError(
            bounded(f"record {shown(first)}: the files written do not read back: {exc}")
        ) from None
    for name, rec in records.items():
        if name not in got or not same(got[name], rec):
            raise ValueError(f"record {shown(name)}: the form does not read it back as written")
    extra = sorted(set(got) - set(records))
    if extra:
        raise ValueError(f"record {shown(extra[0])}: the form reads back a record not written")
    return files


def _path_ok(name: Any, suffix: str, dotted_file: bool = False) -> bool:
    """A relative path to a `suffix` file with no folder beginning with a dot (nor the file, unless
    `dotted_file`)."""
    if type(name) is not str or not _encodes(name):
        return False
    parts = name.split("/")
    return (
        name.endswith(suffix)
        and not name.startswith("/")
        and all(p and not p.startswith(".") for p in parts[:-1])
        and parts[-1] != ""
        and (dotted_file or not parts[-1].startswith("."))
        and "\\" not in name
        and not any(ord(c) < 0x20 for c in name)
    )


def _fold(path: str) -> str:
    return unicodedata.normalize("NFKC", unicodedata.normalize("NFKC", path).casefold())


def paths_problem(owners: Mapping[str, str]) -> str | None:
    """Why the files at these paths (each with what holds it, as a refusal names it) cannot all be held by a
    file system as themselves, or None: a part longer than `PART_BYTES` or a path longer than `PATH_BYTES`
    bytes; a file that would be a folder of another; two files or folders that would be one on a file system
    that ignores case or Unicode normalisation."""
    problem = _paths_problem(owners)
    return None if problem is None else bounded(problem)


def _paths_problem(owners: Mapping[str, str]) -> str | None:
    seen: dict[str, tuple[str, str, bool]] = {}
    for path in sorted(owners):
        owner = owners[path]
        size = len(path.encode("utf-8", "surrogatepass"))
        if size > PATH_BYTES:
            return (
                f"{owner}: its file {shown(path)} has a path of {size} bytes, longer than the "
                f"{PATH_BYTES} a file system safely holds"
            )
        parts = path.split("/")
        if any(len(p.encode("utf-8", "surrogatepass")) > PART_BYTES for p in parts):
            return (
                f"{owner}: its file {shown(path)} has a part longer than {PART_BYTES} bytes, which "
                "no common file system holds"
            )
        for i in range(1, len(parts) + 1):
            prefix, is_file = "/".join(parts[:i]), i == len(parts)
            held = seen.setdefault(_fold(prefix), (prefix, owner, is_file))
            if held == (prefix, owner, is_file) or (
                held[0] == prefix and not held[2] and not is_file
            ):
                continue
            if held[0] == prefix:
                return (
                    f"{held[1]} and {owner}: the file {shown(prefix)} of one would be a folder of "
                    "the other"
                )
            return (
                f"{held[1]} and {owner}: {shown(held[0])} and {shown(prefix)} would be one file or "
                "folder on a file system that ignores case or Unicode normalisation"
            )
    return None


def _read_bounded(path: str, blob: bytes) -> None:
    limit = _LIMITS.get(_DEFAULTS).file_bytes
    if len(blob) > limit:
        raise ValueError(
            _bytes_past(path, f"more than {limit}" if isinstance(blob, _Cut) else len(blob))
        )


def _bytes_past(path: str, size: Any) -> str:
    return (
        f"file {shown(path)}: {size} bytes, past the limit of {_LIMITS.get(_DEFAULTS).file_bytes} bytes "
        "a file may hold (the store setting `file_bytes` raises it)"
    )


class _Cut(bytes):
    """The first bytes of a file whose output went on past `file_bytes`: it was not written further, so its
    size is not known."""

    def __add__(self, other: Any) -> _Cut:
        return _Cut(bytes.__add__(self, other))


class _Past(Exception):
    """Raised in a writer given its first byte past what a file may hold."""


class _Held:
    """The stream a serialiser writes to: it keeps what it is given and stops the writer with `_Past` at the
    first byte past `limit`."""

    def __init__(self, limit: int):
        self.limit, self.size, self.parts = limit, 0, []

    def write(self, data: bytes) -> int:
        self.size += len(data)
        self.parts.append(data)
        if self.size > self.limit:
            raise _Past
        return len(data)


def _serialized(graph: Any, limit: int) -> bytes:
    """`graph` as Turtle in UTF-8, or (as a `_Cut`) its first `limit` + 1 bytes when it holds more."""
    stream = _Held(limit)
    try:
        graph.serialize(destination=stream, format="turtle", encoding="utf-8")
    except _Past:
        return _Cut(b"".join(stream.parts)[: limit + 1])
    return b"".join(stream.parts)


# ---- markdown with front matter ---------------------------------------------------------------------------


def _raw(c: str) -> bool:
    o = ord(c)
    return (
        (0x20 <= o <= 0x7E and c not in '"\\')
        or (0xA0 <= o <= 0xD7FF and o not in (0x2028, 0x2029))
        or (0xE000 <= o <= 0xFFFD and o != 0xFEFF)
        or 0x10000 <= o <= 0x10FFFF
    )


_ESCAPES = {"\\": "\\\\", '"': '\\"', "\t": "\\t", "\n": "\\n", "\r": "\\r", "\x00": "\\0"}


def _quoted(text: str) -> str:
    out = ['"']
    for c in text:
        if _raw(c):
            out.append(c)
        elif c in _ESCAPES:
            out.append(_ESCAPES[c])
        elif ord(c) < 0x100:
            out.append(f"\\x{ord(c):02X}")
        elif ord(c) < 0x10000:
            out.append(f"\\u{ord(c):04X}")
        else:
            out.append(f"\\U{ord(c):08X}")
    out.append('"')
    return "".join(out)


def _float(x: float) -> str:
    if math.isnan(x):
        return ".nan"
    if math.isinf(x):
        return ".inf" if x > 0 else "-.inf"
    text = repr(x)
    if "e" in text:
        mantissa, exponent = text.split("e")
        if "." not in mantissa:
            mantissa += ".0"
        text = f"{mantissa}e{exponent}"
    return text


class _NotHeld(Exception):
    def __init__(self, found: str):
        super().__init__(found)
        self.found = found


def _atom(value: Any) -> int:
    """Fewest bytes `_yaml` writes for a value that is no list, mapping or set (see `_floor`)."""
    kind = type(value)
    if value is None or kind is bool:
        return 4
    if kind is str:
        return len(value) + 2
    if kind is bytes:
        return 11 + 4 * ((len(value) + 2) // 3)
    return 1 if kind is int or kind is float else 0


def _yaml(value: Any) -> str:
    kind = type(value)
    if value is None:
        return "null"
    if kind is bool:
        return "true" if value else "false"
    if kind is int:
        return str(value)
    if kind is float:
        return _float(value)
    if kind is str:
        return _quoted(value)
    if kind is bytes:
        return f'!!binary "{base64.b64encode(value).decode("ascii")}"'
    if kind is set:
        return "!!set {" + ", ".join(sorted(_flow_pair(e, None) for e in value)) + "}"
    if kind is list:
        return "[" + ", ".join(_yaml(v) for v in value) + "]"
    if kind is dict:
        return "{" + ", ".join(_flow_pair(k, v) for k, v in value.items()) + "}"
    raise _NotHeld(f"a {kind.__name__}, which YAML's safe kinds do not hold")


def _flow_pair(key: Any, value: Any) -> str:
    """A pair of a flow mapping; a long key written as an explicit key."""
    text = _yaml(key)
    return f"? {text} : {_yaml(value)}" if len(text) > _LONG_KEY else f"{text}: {_yaml(value)}"


def _block_pair(key: Any, value: Any) -> str:
    """A line of the front matter; a long key written as an explicit key on its own line."""
    text = _yaml(key)
    return f"? {text}\n: {_yaml(value)}" if len(text) > _LONG_KEY else f"{text}: {_yaml(value)}"


def _member_ok(member: Any) -> bool:
    return (
        type(member) is str
        and bool(member)
        and member == member.strip()
        and member.isprintable()
        and not _MEMBER_BAD.search(member)
    )


def _front_key(line: str) -> str | None:
    """The key a top-level front-matter line begins with, as far as its text tells, or None."""
    if line.startswith('"'):
        try:
            key, end = json.JSONDecoder().raw_decode(line)
        except ValueError:
            return None
        return key if isinstance(key, str) and line[end:].lstrip().startswith(":") else None
    if line.startswith("'"):
        end, out = 1, []
        while end < len(line):
            if line[end] == "'":
                if line[end + 1 : end + 2] == "'":
                    out.append("'")
                    end += 2
                    continue
                rest = line[end + 1 :].lstrip()
                return "".join(out) if rest.startswith(":") else None
            out.append(line[end])
            end += 1
        return None
    if line.startswith(("? ", "{", "[", "&", "*", "!", "|", ">")):
        return None
    cut = line.find(": ")
    if cut < 0 and line.rstrip().endswith(":"):
        cut = len(line.rstrip()) - 1
    return line[:cut].strip() or None if cut > 0 else None


@dataclass
class _Page:
    """A page's file cut into its parts: what comes before the front matter, the fence lines, the front
    matter's lines and the body's lines (as bytes, line ends as found)."""

    lead: bytes
    opening: bytes
    front: list[bytes]
    closing: bytes
    body: list[bytes]

    def joined(self, front: bytes, body: list[bytes]) -> bytes:
        return self.lead + self.opening + b"\n" + front + self.closing + b"\n" + b"\n".join(body)

    @classmethod
    def cut(cls, blob: bytes) -> _Page | None:
        lead = b"\xef\xbb\xbf" if blob.startswith(b"\xef\xbb\xbf") else b""
        lines = blob[len(lead) :].split(b"\n")
        if len(lines) < 2 or lines[0].rstrip(b"\r") != FENCE.encode():
            return None
        for i in range(1, len(lines)):
            if lines[i].rstrip(b"\r") in (b"---", b"..."):
                return cls(lead, lines[0], lines[1:i], lines[i], lines[i + 1 :])
        return None


def _text_bounded(call: Callable[..., Any], args: tuple, kwargs: dict) -> Any:
    """What `call(*args, **kwargs)` gives; its `ValueError` carries a message of at most 4000 characters (a longer
    one is given as `bounded` gives it, one that fits is raised as it is)."""
    try:
        return call(*args, **kwargs)
    except ValueError as exc:
        if len(str(exc)) <= 4000:
            raise
        raise ValueError(bounded(str(exc))) from exc


def _within_text_bound(call: Callable[..., Any]) -> Callable[..., Any]:
    """`call` whose `ValueError` has a message of at most 4000 characters."""

    @functools.wraps(call)
    def bounded_call(*args: Any, **kwargs: Any) -> Any:
        return _text_bounded(call, args, kwargs)

    return bounded_call


class MarkdownFrontMatter:
    """Markdown with YAML front matter, one file per record (see the module note)."""

    key = MARKDOWN
    media_type = "text/markdown"
    keeps = True
    """`write` takes the state's files as they stand and keeps what it does not write."""

    def __init__(
        self,
        read: Callable[[Mapping[str, bytes]], Mapping[str, Mapping[str, Any]]],
        listed: str | None = None,
        heading: str | None = None,
        check: Callable[[str, Mapping[str, Any]], None] | None = None,
    ):
        self.reader = read
        self.listed = listed
        self.heading = heading
        self.check = check

    def _body(self, rec: Mapping[str, Any]) -> list[str] | None:
        members = rec.get(self.listed) if self.listed is not None else None
        if type(members) is list and all(_member_ok(m) for m in members):
            return members
        return None

    def _front_lines(self, rec: Mapping[str, Any], members: list[str] | None) -> list[str]:
        lines = []
        try:
            for k, v in rec.items():
                if members is not None and k == self.listed:
                    continue
                lines.append(_block_pair(k, v))
        except _NotHeld as missing:
            raise ValueError(missing.found) from None
        return lines

    def _floor(self, rec: dict, limit: int) -> int:
        """A number of bytes the page of `rec` holds at least, or more than `limit` once it passes it. The page
        is 8 bytes of fences and lines: each pair of the record is a line of its key, `: `, its value and a
        line end. A text is its characters and 2 quotes at least (a character is written as itself or an
        escape, never as nothing), `null` and a bool 4, a number 1, bytes `!!binary "` the base64 `"`, a
        list or mapping 2 and a set 8 with `, ` between items and `: ` between a key and its value (a set's
        item `: null` after it), a shared part at every place it stands (the page does not use aliases).
        What the entry lists in the body counts as its texts' characters only, in either place. Walked
        once by exact kinds, without recursion; a part within itself is counted, not entered."""
        total, walk, kind, seen, saved, here = 8, iter(dict.items(rec)), 0, 0, [], id(rec)
        on_path = {here}
        while True:
            for entry in walk:
                cost = 2 if seen else 0
                seen = 1
                if kind == 1:
                    item = entry
                elif kind == 3:
                    item, cost = entry, cost + 6
                else:
                    key, item = entry
                    if kind == 0:
                        cost = 1
                        if type(key) is str and key == self.listed and type(item) is list:
                            for member in item:
                                total += len(member) if type(member) is str else 0
                                if total > limit:
                                    return total
                            continue
                    cost += (len(key) + 4) if type(key) is str else _atom(key) + 2
                inner = type(item)
                if inner is list or inner is dict or inner is set:
                    total += cost + (8 if inner is set else 2)
                    if total > limit:
                        return total
                    if id(item) not in on_path:
                        saved.append((walk, kind, here))
                        walk = iter(dict.items(item)) if inner is dict else iter(item)
                        kind = 2 if inner is dict else 1 if inner is list else 3
                        seen = 0
                        here = id(item)
                        on_path.add(here)
                        break
                else:
                    total += cost + (len(item) + 2 if inner is str else _atom(item))
                    if total > limit:
                        return total
            else:
                if not saved:
                    return total
                on_path.discard(here)
                walk, kind, here = saved.pop()
                seen = 1

    def _file(self, name: Any, rec: Any, floor: bool = False) -> bytes:
        if not _path_ok(name, ".md", dotted_file=True):
            raise ValueError(
                f"record {shown(name)}: its name is not a relative path to a `.md` file in no folder "
                "beginning with a dot"
            )
        if type(rec) is not dict:
            raise ValueError(
                f"record {shown(name)}: a {type(rec).__name__}, not a mapping of fields"
            )
        limit = _LIMITS.get(_DEFAULTS).expanded_values
        if _expanded(rec, limit) > limit:
            raise _past(limit)
        limit = _LIMITS.get(_DEFAULTS).file_bytes
        if floor and self._floor(rec, limit) > limit:
            raise _Past
        problem = _shape_problem(rec, READ_DEPTH)
        if problem is not None:
            raise ValueError(bounded(f"record {shown(name)}: {problem}"))
        if self.check is not None:
            try:
                self.check(name, rec)
            except ValueError as refused:
                raise ValueError(bounded(str(refused))) from None
        members = self._body(rec)
        try:
            lines = [FENCE, *self._front_lines(rec, members), FENCE]
        except ValueError as missing:
            raise ValueError(bounded(f"record {shown(name)}: {missing}")) from None
        text = "\n".join(lines) + "\n"
        if members is not None:
            text += f"\n{self.heading}\n\n" + "".join(f"- [[{m}]]\n" for m in members)
        return text.encode("utf-8")

    def _one(self, name: str, blob: bytes) -> dict[str, Any] | None:
        """The record one file holds, read alone; None when it holds none or is not read."""
        try:
            return self.read({name: blob}).get(name)
        except ValueError:
            return None

    def _section(self, body: list[bytes]) -> tuple[int, int] | None:
        """Where the lines the codec writes under its heading lie in a body: the heading's line and the last
        member line (the heading's own when it has none)."""
        heading = (self.heading or "").encode("utf-8")
        for i, line in enumerate(body):
            if self.heading is not None and line.rstrip(b"\r") == heading:
                last, j = i, i + 1
                while j < len(body):
                    text = body[j].rstrip(b"\r")
                    if text == b"":
                        j += 1
                        continue
                    m = _MEMBER_LINE.fullmatch(text)
                    if m is None or not _member_ok(m.group(1).decode("utf-8", "replace")):
                        break
                    last = j
                    j += 1
                return i, last
        return None

    def _members_with(self, name: str, page: _Page, lines: list[bytes]) -> list[Any] | None:
        """The members the entry's reader reads from the page with `lines` for its body (None when none)."""
        got = self._one(name, page.joined(b"".join(f + b"\n" for f in page.front), lines))
        return None if got is None else got.get(self.listed)

    def _kept_body(self, name: str, rec: Mapping[str, Any], page: _Page) -> list[bytes] | None:
        """A page's body with its own text kept and the codec's lines under the heading written for `rec`;
        None when the members its own text names do not fit `rec`'s."""
        members = self._body(rec)
        where = self._section(page.body)
        if where is None:
            before, old, after = page.body, [], []
        else:
            before, old = page.body[: where[0]], page.body[where[0] : where[1] + 1]
            after = page.body[where[1] + 1 :]
            if not any(line.strip() for line in after):
                after = [b""]
        if members is None:
            return before + after
        heading = (self.heading or "").encode("utf-8")
        head = self._members_with(name, page, [*before, heading])
        tail = self._members_with(name, page, [heading, *after])
        if head is None or tail is None or len(members) < len(head) + len(tail):
            return None
        if members[: len(head)] != head or members[len(members) - len(tail) :] != tail:
            return None
        middle = members[len(head) : len(members) - len(tail)]
        listed = [
            _MEMBER_LINE.fullmatch(x.rstrip(b"\r")).group(1).decode()
            for x in old[1:]
            if x.rstrip(b"\r")
        ]
        mine = (
            old
            if old and listed == middle
            else [heading, b"", *(f"- [[{m}]]".encode() for m in middle)]
        )
        if where is None:
            pad = [b""] if before and before[-1] != b"" else []
            return [*before, *pad, *mine, b""]
        return [*before, *mine, *after]

    def _kept_front(
        self, rec: Mapping[str, Any], old: Mapping[str, Any], page: _Page
    ) -> bytes | None:
        """The front matter for `rec` with each line of the old one whose value did not change kept as written;
        None when a line's key cannot be told from its text."""
        try:
            texts = [line.decode("utf-8") for line in page.front]
        except UnicodeDecodeError:
            return None
        members = self._body(rec)
        wanted = {k: v for k, v in rec.items() if not (members is not None and k == self.listed)}
        items: list[tuple[str | None, list[str]]] = []
        for text in texts:
            if text[:1] in (" ", "\t", "-") and items and items[-1][0] is not None:
                items[-1][1].append(text)
            elif text.strip() == "" or text.lstrip().startswith("#"):
                items.append((None, [text]))
            else:
                key = _front_key(text)
                if key is None:
                    return None
                items.append((key, [text]))
        out, used = [], set()
        try:
            for key, lines in items:
                if key is None:
                    out.extend(lines)
                elif key in wanted and key not in used:
                    used.add(key)
                    keep = key in old and same(old[key], wanted[key])
                    out.extend(lines if keep else [_block_pair(key, wanted[key])])
            for k, v in wanted.items():
                if not (isinstance(k, str) and k in used):
                    out.append(_block_pair(k, v))
        except _NotHeld:
            return None
        return "".join(line + "\n" for line in out).encode("utf-8")

    def _kept(self, name: str, rec: Mapping[str, Any], old: bytes, fresh: bytes) -> bytes:
        """The file of a changed record whose file holds text of its own: that text kept, the rest written."""
        was = self._one(name, old)
        if was is not None and same(was, rec):
            return old
        if was is None:  # the file holds no record: it is kept as found, never written over
            raise ValueError(
                f"record {shown(name)} and the file kept as found {shown(name)}: the write would "
                "replace the kept file"
            )
        page = _Page.cut(old)
        if page is None:
            return fresh
        body = self._kept_body(name, rec, page)
        if body is None:
            raise ValueError(
                f"file {shown(name)}: the write changes what the file's own text kept as found also states"
            )
        fronts = [
            self._kept_front(rec, was, page),
            "".join(line + "\n" for line in self._front_lines(rec, self._body(rec))).encode(
                "utf-8"
            ),
        ]
        limit, fits = _LIMITS.get(_DEFAULTS).file_bytes, False
        for front in fronts:
            if front is None:
                continue
            blob = page.joined(front, body)
            if len(blob) > limit:
                continue
            fits = True
            got = self._one(name, blob)
            if got is not None and same(got, rec):
                return blob
        if not fits and any(front is not None for front in fronts):
            raise _Past
        raise ValueError(
            f"file {shown(name)}: the write changes what the file's own text kept as found also states"
        )

    @_within_text_bound
    def write(
        self,
        records: Mapping[str, Mapping[str, Any]],
        before: Mapping[str, bytes] | None = None,
        limits: Limits | None = None,
    ) -> dict[str, bytes]:
        """The files of `records`, keeping what `before` holds that the codec does not write, read back
        under `limits` (the store's; the defaults when none)."""
        token = _under(limits)
        try:
            return self._write(records, before)
        finally:
            _restore(token)

    @_within_text_bound
    def read(
        self, files: Mapping[str, bytes], limits: Limits | None = None
    ) -> dict[str, dict[str, Any]]:
        """The records `files` hold, read under `limits` (the store's; the defaults when none)."""
        token = _under(limits)
        try:
            return self._read(files)
        finally:
            _restore(token)

    def _write(
        self, records: Mapping[str, Mapping[str, Any]], before: Mapping[str, bytes] | None = None
    ) -> dict[str, bytes]:
        before = dict(before or {})
        files = {}
        for name, rec in records.items():
            old = before.get(name)
            try:
                fresh = self._file(name, rec, old is None)
                files[name] = (
                    fresh if old is None or old == fresh else self._kept(name, rec, old, fresh)
                )
            except _TooLarge as big:
                first = next(iter(records))
                raise ValueError(
                    bounded(
                        f"record {shown(first)}: the files written do not read back: "
                        f"file {shown(name)}: {big}"
                    )
                ) from None
            except _Past:
                text = _bytes_past(name, f"more than {_LIMITS.get(_DEFAULTS).file_bytes}")
                first = shown(next(iter(records)))
                raise ValueError(
                    bounded(f"record {first}: the files written do not read back: {text}")
                ) from None
        owners = {name: f"record {shown(name)}" for name in files}
        for path in sorted(set(before) - set(records)):
            if self._one_or_raise(path, before[path]) is None:
                files[path] = before[path]
                owners[path] = f"the file kept as found {shown(path)}"
        problem = paths_problem(owners)
        if problem is not None:
            raise ValueError(problem)
        return _guard(records, files, self.read)

    def _one_or_raise(self, path: str, blob: bytes) -> dict[str, Any] | None:
        try:
            return self.read({path: blob}).get(path)
        except ValueError:
            return None

    def _read(self, files: Mapping[str, bytes]) -> dict[str, dict[str, Any]]:
        if not files:
            return {}
        for path, blob in files.items():
            _read_bounded(path, blob)
        try:
            got = dict(self.reader(files))
        except _READ_ERRORS as exc:
            raise ValueError(_unread(files, exc, self.reader)) from None
        out = {}
        for name, rec in got.items():
            try:
                out[_key(name)] = _plain(rec, [_LIMITS.get(_DEFAULTS).expanded_values], 0)
            except _TooLarge as big:
                raise ValueError(f"file {shown(name)}: {big}") from None
        return out


def _unread(files: Mapping[str, Any], exc: Exception, reader: Callable) -> str:
    """The one line refusing files a reader raised on, naming the first file it raises on read alone."""
    culprit = next(iter(files), "")
    if len(files) > 1:
        for path in sorted(files):
            try:
                reader({path: files[path]})
            except _READ_ERRORS:
                culprit = path
                break
    return bounded(
        f"file {shown(culprit)}: the form does not read it ({type(exc).__name__}: {exc})"
    )


# ---- RDF Turtle -------------------------------------------------------------------------------------------


def _shape_problem(value: Any, deepest: int | None = None) -> str | None:
    """Why `value` cannot be written, by its shape, or None: a list or mapping that contains itself, or (when
    `deepest` is given) one nested more than `deepest` levels. Walked without recursion."""
    on_path: set[int] = set()
    done: dict[
        int, tuple[int, Any]
    ] = {}  # a value walked to its end with no problem: how deep it lay
    stack: list[tuple[Any, str, int, bool]] = [(value, "", 0, False)]
    while stack:
        item, at, depth, leaving = stack.pop()
        if leaving:
            on_path.discard(id(item))
            held = done.get(id(item))
            done[id(item)] = (depth if held is None else max(held[0], depth), item)
            continue
        kind = type(item)
        if kind is not list and kind is not tuple and kind is not dict:
            continue  # a subclass is walked by no method of its own: the codec refuses it by its kind
        where = at or "the record"
        if id(item) in on_path:
            return bounded(f"a value that contains itself, at {where}")
        held = done.get(id(item))
        if held is not None and (deepest is None or depth <= held[0]):
            continue  # walked before from as deep or deeper: nothing in it is new
        if deepest is not None and depth > deepest:
            return bounded(f"a value nested more than {deepest} levels, at {where}")
        on_path.add(id(item))
        stack.append((item, at, depth, True))
        if kind is dict:
            for k, v in item.items():
                key = _segment(k) if type(k) is str else "?"
                stack.append((v, f"{at}.{key}" if at else key, depth + 1, False))
        else:
            stack.extend((v, f"{at}[{i}]", depth + 1, False) for i, v in enumerate(item))
    return None


def _json_problem(value: Any) -> str | None:
    """The first value JSON has no form for, or None."""
    cycle = _shape_problem(
        value, READ_DEPTH
    )  # a bound: the path of a place is as long as its depth
    if cycle is not None:
        return cycle
    stack: list[tuple[Any, str]] = [(value, "")]
    met: set[int] = set()  # a list or mapping met again holds nothing it did not at its first place
    while stack:
        item, at = stack.pop()
        kind = type(item)
        if item is None or kind is bool or kind is int or kind is float or kind is str:
            continue
        if kind is list or kind is dict:
            if id(item) in met:
                continue
            met.add(id(item))
        if kind is list:
            stack.extend((v, f"{at}[{i}]") for i, v in enumerate(item))
        elif kind is dict:
            for k, v in item.items():
                if type(k) is not str:
                    return bounded(
                        f"a mapping key that is a {type(k).__name__}, not a text, at {at}"
                    )
                stack.append((v, f"{at}.{_segment(k)}" if at else _segment(k)))
        else:
            return bounded(
                f"a {kind.__name__}, which JSON has no form for, at {at or 'the record'}"
            )
    return None


def _digest(value: Any) -> str:
    text = json.dumps(value, sort_keys=True, ensure_ascii=True, allow_nan=True)
    return hashlib.sha256(text.encode("ascii")).hexdigest()[:32]


def _pieces(text: str) -> list[str]:
    """A Turtle text cut into its pieces: each statement or directive, each with the comments before it."""
    out, i, start, depth, n = [], 0, 0, 0, len(text)
    while i < n:
        c = text[i]
        if c == "#":
            end = text.find("\n", i)
            i = n if end < 0 else end
            continue
        if c == "<":
            end = text.find(">", i)
            i = n if end < 0 else end + 1
            continue
        if c in "\"'":
            quote = c * 3 if text.startswith(c * 3, i) else c
            j = i + len(quote)
            while j < n and not text.startswith(quote, j):
                j += 2 if text[j] == "\\" else 1
            i = j + len(quote)
            continue
        if c in "[(":
            depth += 1
        elif c in "])":
            depth -= 1
        elif c == "." and depth == 0 and (i + 1 >= n or text[i + 1] in " \t\r\n#"):
            out.append(text[start : i + 1])
            start = i + 1
        i += 1
    if text[start:].strip():
        out.append(text[start:])
    cut = []
    for piece in out:
        body = "\n".join(
            line for line in piece.strip().split("\n") if not line.lstrip().startswith("#")
        ).lstrip()
        word = body.split(None, 1)[0].upper() if body.split() else ""
        if word in ("PREFIX", "BASE") and ">" in body:
            at = piece.index(">", piece.upper().index(word)) + 1
            cut += [piece[:at], piece[at:]] if piece[at:].strip() else [piece[:at]]
        else:
            cut.append(piece)
    return [p.strip("\n") for p in cut if p.strip()]


def _directive(statement: str) -> bool:
    body = "\n".join(
        line for line in statement.split("\n") if not line.lstrip().startswith("#")
    ).lstrip()
    word = body.split(None, 1)[0] if body.split() else ""
    return word in ("@prefix", "@base") or word.upper() in ("PREFIX", "BASE")


def _n_triple(triple: tuple) -> str:
    return " ".join(term.n3() for term in triple) + " ."


def _copy_of(obj: Any) -> dict[str, Any] | None:
    """A record's exact copy as the form writes it (`{"read": digest, "record": {...}}`), or None."""
    from rdflib import Literal

    if not isinstance(obj, Literal):
        return None
    try:
        held = json.loads(str.__str__(obj))
    except (ValueError, RecursionError):
        return None
    ok = isinstance(held, dict) and isinstance(held.get("read"), str)
    return held if ok and isinstance(held.get("record"), dict) else None


class RdfTurtle:
    """RDF Turtle files, placed and read by the entry's own functions (see the module note)."""

    key = TURTLE
    media_type = "text/turtle"
    keeps = True
    """`write` takes the state's files as they stand and keeps what it does not write."""

    def __init__(
        self,
        graph: Callable[[Mapping[str, Mapping[str, Any]]], Any],
        places: Callable[[str, Mapping[str, Any]], list[str]],
        read: Callable[[Mapping[str, Any]], Mapping[str, Mapping[str, Any]]],
        placed: str | None = None,
    ):
        self.graph = graph
        self.places = places
        self.reader = read
        self.placed = placed

    def _placed_problem(
        self, records: Mapping[str, Any], grouped: Mapping[str, Any], seen: Mapping[str, Any]
    ) -> str | None:
        """Why a record's `placed` field, which its files' place gives, cannot be kept: the entry's reader
        does not read it back from the place as written (None when every one is). When what the reader reads
        back is the same value in its own form (the same keys, placed in the same files), the refusal names
        it as the form to write instead."""
        if self.placed is None:
            return None
        for name, rec in records.items():
            wanted = rec.get(self.placed, {})
            got = (seen.get(name) or {}).get(self.placed, {})
            if same(got, wanted):
                continue
            paths = sorted(p for p in grouped if name in grouped[p])
            text = (
                f"file {shown(paths[0])}: record {shown(name)}: its `{self.placed}` "
                f"{_shown_json(wanted)} is not what the entry reads back from the file's place "
                f"({_shown_json(got)}), so it cannot be kept"
            )
            if self._equivalent(name, rec, wanted, got, paths):
                text += f"; write {_shown_json(got)} instead"
            return bounded(text)
        return None

    def _equivalent(
        self, name: str, rec: Mapping[str, Any], wanted: Any, got: Any, paths: list[str]
    ) -> bool:
        """Whether `got`, what the reader reads back, is `wanted` in the reader's own form: a mapping with the
        same keys, which the entry places in the same files."""
        if not (
            isinstance(wanted, dict) and isinstance(got, dict) and got and set(got) == set(wanted)
        ):
            return False
        try:
            again = sorted(set(self.places(name, {**rec, self.placed: got})))
        except _READ_ERRORS:
            return False
        return again == paths

    def _held(self, name: Any, rec: Any) -> None:
        if not is_iri(name):
            raise ValueError(
                f"record {shown(name)}: its name is not an IRI, which a Turtle subject must be"
            )
        problem = _json_problem(rec) or terms_problem(rec)
        if problem is not None:
            raise ValueError(bounded(f"record {shown(name)}: {problem}"))

    def _grouped(self, records: Mapping[str, Mapping[str, Any]]) -> dict[str, dict[str, Any]]:
        grouped: dict[str, dict[str, Mapping[str, Any]]] = {}
        for name, rec in records.items():
            paths = list(self.places(name, rec))
            if not paths:
                raise ValueError(f"record {shown(name)}: the entry places it in no file")
            for path in paths:
                if not _path_ok(path, ".ttl"):
                    raise ValueError(f"record {shown(name)}: the entry places it at {shown(path)}")
                grouped.setdefault(path, {})[name] = rec
        return grouped

    def _files(
        self, grouped: Mapping[str, Mapping[str, Any]], exact: Mapping[str, str]
    ) -> dict[str, bytes]:
        from rdflib import Literal, URIRef

        out = {}
        for path, held in sorted(grouped.items()):
            graph = self.graph(held)
            for name in held:
                if name in exact:
                    graph.add(
                        (
                            URIRef(name),
                            URIRef(EXACT),
                            Literal(exact[name], datatype=URIRef(RDF_JSON)),
                        )
                    )
            out[path] = _serialized(graph, _LIMITS.get(_DEFAULTS).file_bytes)
        return out

    @staticmethod
    def _parse(path: str, blob: bytes) -> Any:
        from rdflib import Graph, Literal, URIRef

        _read_bounded(path, blob)
        try:
            text = blob.decode("utf-8")
        except UnicodeDecodeError:
            raise ValueError(f"file {shown(path)}: not UTF-8 text") from None
        # The file is read against a base no file can name: a scheme and a host made from the file's own
        # digest. An IRI that comes out under that scheme was relative (a scheme-relative `//host/path`
        # too); one the file writes in full never does.
        token = hashlib.sha256(blob).hexdigest()[:16]  # the file cannot hold the digest of itself
        scheme, base = f"x-byoo-{token}", f"x-byoo-{token}://{token}.invalid/"
        try:
            graph = Graph().parse(data=text, format="turtle", publicID=base)
        except _READ_ERRORS as exc:
            raise ValueError(
                f"file {shown(path)}: not Turtle the form reads ({type(exc).__name__})"
            ) from None
        relative = sorted(
            _rest(str.__str__(iri), base, scheme + ":")
            for triple in graph
            for iri in (t.datatype if isinstance(t, Literal) else t for t in triple)
            if isinstance(iri, URIRef) and str.__str__(iri).startswith(scheme + ":")
        )
        if relative:
            raise ValueError(
                f"file {shown(path)}: a relative IRI {shown(relative[0])}, which would be read "
                "against the service's working folder"
            )
        return graph

    def _parsed(self, files: Mapping[str, bytes]) -> tuple[dict[str, Any], dict[str, dict]]:
        from rdflib import URIRef

        parsed, copies = {}, {}
        for path, blob in sorted(files.items()):
            if not path.endswith(".ttl"):
                continue  # a file that is no Turtle file holds no record: it is kept as found
            graph = self._parse(path, blob)
            for subject, predicate, obj in list(graph.triples((None, URIRef(EXACT), None))):
                name = str.__str__(subject)
                held = _copy_of(obj)
                if held is None:
                    raise ValueError(
                        f"file {shown(path)}: the exact copy of {shown(name)} is not one the form wrote"
                    )
                copies[name] = held
                graph.remove((subject, predicate, obj))
            parsed[path] = graph
        return parsed, copies

    def _seen(self, parsed: Mapping[str, Any]) -> dict[str, Any]:
        try:
            return plain(dict(self.reader(parsed)))
        except _READ_ERRORS as exc:
            raise ValueError(_unread(parsed, exc, self.reader)) from None

    def _old_at(self, before: Mapping[str, bytes]) -> Callable[[str], dict[str, Any]]:
        held: list[dict[str, dict[str, Any]]] = []

        def at(path: str) -> dict[str, Any]:
            if not held:
                grouped: dict[str, dict[str, Any]] = {}
                for name, rec in self.read(before).items():
                    try:
                        paths = list(self.places(name, rec))
                    except _READ_ERRORS:
                        paths = []
                    for p in paths:
                        grouped.setdefault(p, {})[name] = rec
                held.append(grouped)
            return held[0].get(path, {})

        return at

    def _kept_text(self, path: str, blob: bytes, old: Mapping[str, Any]) -> bytes:
        """What a file as found states that the entry's reading does not take in, as written, after
        the `KEPT` line (and, of a statement that mixes them with the codec's own, those triples)."""
        from rdflib import Graph, URIRef

        text = blob.decode("utf-8")
        mark = text.find("\n" + KEPT + "\n")
        region = text if mark < 0 else text[mark + len(KEPT) + 2 :]
        written = self.graph(dict(old)) if old else Graph()
        ours = set(
            Graph().parse(
                data=written.serialize(format="turtle"), format="turtle", publicID=_NO_BASE
            )
        )
        kept, extra, directives = [], [], []
        for statement in _pieces(region):
            if _directive(statement):
                directives.append(statement)
                continue
            triples = set(
                Graph().parse(
                    data="\n".join(directives) + "\n" + statement,
                    format="turtle",
                    publicID=_NO_BASE,
                )
            )
            if any(p == URIRef(EXACT) for _, p, _ in triples):
                continue
            mine = triples & ours
            if not mine:
                kept.append(statement)
            elif mine != triples:
                extra += sorted(_n_triple(t) for t in triples - mine)
        if not kept and not extra:
            return b""
        return ("\n" + "\n".join([KEPT, *directives, *kept, *extra]) + "\n").encode("utf-8")

    def _kept(
        self,
        grouped: Mapping[str, Mapping[str, Any]],
        files: dict[str, bytes],
        before: Mapping[str, bytes],
    ) -> dict[str, str]:
        """Each file of the state as found kept where its records did not change, its own text kept where
        they did; returns what holds each file, as a refusal names it."""
        owners = {p: f"record {shown(next(iter(grouped[p])))}" for p in files}
        old_at = self._old_at(before)
        for path in sorted(before):
            blob = before[path]
            if not path.endswith(".ttl") or (path not in files and not old_at(path)):
                if path not in files:
                    files[path] = blob
                    owners[path] = f"the file kept as found {shown(path)}"
                continue
            if files.get(path) == blob:
                continue
            new, old = grouped.get(path, {}), old_at(path)
            if path in files and set(new) == set(old) and all(same(new[n], old[n]) for n in new):
                files[path] = blob
                continue
            kept = self._kept_text(path, blob, old)
            if kept:
                files[path] = files.get(path, b"") + kept
                owners.setdefault(path, f"the file kept as found {shown(path)}")
        return owners

    @_within_text_bound
    def write(
        self,
        records: Mapping[str, Mapping[str, Any]],
        before: Mapping[str, bytes] | None = None,
        limits: Limits | None = None,
    ) -> dict[str, bytes]:
        """The files of `records`, keeping what `before` holds that the codec does not write, read back
        under `limits` (the store's; the defaults when none)."""
        token = _under(limits)
        try:
            return self._write(records, before)
        finally:
            _restore(token)

    @_within_text_bound
    def read(
        self, files: Mapping[str, bytes], limits: Limits | None = None
    ) -> dict[str, dict[str, Any]]:
        """The records `files` hold, read under `limits` (the store's; the defaults when none)."""
        token = _under(limits)
        try:
            return self._read(files)
        finally:
            _restore(token)

    def _write(
        self, records: Mapping[str, Mapping[str, Any]], before: Mapping[str, bytes] | None = None
    ) -> dict[str, bytes]:
        for name, rec in records.items():
            self._held(name, rec)
        grouped = self._grouped(records)
        files = self._files(grouped, {})
        try:
            parsed, _ = self._parsed(files)
            seen = self._seen(parsed)
        except ValueError as exc:
            first = next(iter(records), "")
            raise ValueError(
                bounded(f"record {shown(first)}: the files written do not read back: {exc}")
            ) from None
        problem = self._placed_problem(records, grouped, seen)
        if problem is not None:
            raise ValueError(problem)
        exact = {
            name: json.dumps(
                {"read": _digest(seen.get(name)), "record": rec},
                ensure_ascii=True,
                allow_nan=True,
                separators=(",", ":"),
            )
            for name, rec in records.items()
            if not same(seen.get(name), rec)
        }
        if exact:
            files = self._files(grouped, exact)
        owners = {p: f"record {shown(next(iter(grouped[p])))}" for p in files}
        generated = dict(files)
        if before:
            owners = self._kept(grouped, files, before)
        problem = paths_problem(owners)
        if problem is not None:
            raise ValueError(problem)
        try:
            _guard(records, files, self.read)
        except ValueError:
            self._conflict(records, generated, files)
            raise
        return files

    def _conflict(
        self, records: Mapping[str, Any], generated: Mapping[str, bytes], files: Mapping[str, bytes]
    ) -> None:
        """Refuse naming the first file whose text kept as found states what the write changes (not when the
        files the codec generated are refused without it, as for their size)."""
        try:
            _guard(records, dict(generated), self.read)
        except ValueError:
            return
        limit = _LIMITS.get(_DEFAULTS).file_bytes
        big = sorted(p for p in files if len(files[p]) > limit)
        if big:
            text = _bytes_past(big[0], f"more than {limit}")
            first = shown(next(iter(records), ""))
            raise ValueError(bounded(f"record {first}: the files written do not read back: {text}"))
        for path in sorted(p for p in files if files[p] != generated.get(p)):
            try:
                _guard(records, {**generated, path: files[path]}, self.read)
            except ValueError:
                raise ValueError(
                    f"file {shown(path)}: the write changes what the file's own text kept as found "
                    "also states"
                ) from None

    def _read(self, files: Mapping[str, bytes]) -> dict[str, dict[str, Any]]:
        parsed, copies = self._parsed(files)
        got = self._seen(parsed)
        for name, held in copies.items():
            if held["read"] == _digest(got.get(name)):  # the other triples still say what they said
                got[name] = held["record"]
        return got


@dataclass(frozen=True)
class Codec:
    """A named codec: its key, its media type, the settings it takes from an entry (each with whether it is
    required and what it must be), and the class that makes the form."""

    key: str
    media_type: str
    settings: Mapping[str, tuple[bool, str]]
    make: Callable[..., Any]


_TEXT = "a text"
_FUNCTION = "a function"

CODECS: dict[str, Codec] = {
    MARKDOWN: Codec(
        MARKDOWN,
        MarkdownFrontMatter.media_type,
        {
            "read": (True, _FUNCTION),
            "listed": (False, _TEXT),
            "heading": (False, _TEXT),
            "check": (False, _FUNCTION),
        },
        MarkdownFrontMatter,
    ),
    TURTLE: Codec(
        TURTLE,
        RdfTurtle.media_type,
        {
            "graph": (True, _FUNCTION),
            "places": (True, _FUNCTION),
            "read": (True, _FUNCTION),
            "placed": (False, _TEXT),
        },
        RdfTurtle,
    ),
}
"""The codecs an entry may name, by key."""


def _kind_ok(value: Any, kind: str) -> bool:
    return callable(value) if kind == _FUNCTION else isinstance(value, str) and bool(value)


def _key_shown(value: Any) -> str:
    """A name as a refusal quotes it: a text by `shown`, another value (a number, none) by its setting text
    between backquotes."""
    if issubclass(type(value), str):
        return shown(value, NAME_SHOWN)
    return "`" + setting_shown(value, NAME_SHOWN) + "`"


def resolve(spec: Mapping[str, Any]) -> Any:
    """The form a form part names: the codec of its key made with its settings. Raises `ValueError` with one
    line naming the unknown key, the missing or unknown setting, or the setting of the wrong kind. An optional
    setting given as None is taken as not given."""
    key = spec.get(KEY)
    codec = CODECS.get(key) if isinstance(key, str) else None
    if codec is None:
        raise ValueError(
            f"no form has the key {_key_shown(key)}; the keys are: {', '.join(sorted(CODECS))}"
        )
    given = {  # an optional setting given as None is unset
        k: v
        for k, v in spec.items()
        if k != KEY and not (v is None and k in codec.settings and not codec.settings[k][0])
    }
    for name in sorted(set(given) - set(codec.settings)):
        raise ValueError(f"form `{key}` takes no setting {shown(name, NAME_SHOWN)}")
    for name, (required, kind) in codec.settings.items():
        if name not in given:
            if required:
                raise ValueError(f"form `{key}` needs the setting `{name}` ({kind})")
        elif not _kind_ok(given[name], kind):
            raise ValueError(f"form `{key}`: the setting `{name}` must be {kind}")
    if key == MARKDOWN and ("listed" in given) != ("heading" in given):
        raise ValueError(f"form `{key}`: `listed` and `heading` are given together or not at all")
    return codec.make(**given)


def is_spec(value: Any) -> bool:
    """Whether a form part is a named form (a mapping with a key) rather than a form object."""
    return isinstance(value, Mapping) and KEY in value


__all__ = [
    "CODECS",
    "EXACT",
    "FILE_BYTES",
    "KEPT",
    "KEY",
    "LIMIT_MAX",
    "LIMIT_SETTINGS",
    "MARKDOWN",
    "RDF_JSON",
    "TURTLE",
    "Codec",
    "Limits",
    "MarkdownFrontMatter",
    "RdfTurtle",
    "bounded",
    "fitted",
    "is_iri",
    "is_scalar_kind",
    "is_spec",
    "limit_problem",
    "paths_problem",
    "plain",
    "resolve",
    "same",
    "setting_shown",
    "shown",
    "term_problem",
    "terms_problem",
]

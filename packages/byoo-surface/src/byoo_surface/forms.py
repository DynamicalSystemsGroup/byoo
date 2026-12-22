"""The surface's named codecs for X_D: the forms an entry names by key (design 7.2).

An entry names its form in its bundle's `form` part as a plain mapping: the codec's `key`, and the settings and
functions that codec takes from the entry. The registry resolves the key here when it installs the pairing
(`resolve`); an unknown key, a missing function or a setting of the wrong kind refuses the installed pairing
with one line naming it. The codecs are generic: each is named by what it writes, and whatever a codec needs of
an entry's own reading or writing (a reader of its files, the graph of its records, where each record's file
lies) is a function the entry supplies, never something this module imports.

Each codec is faithful: what it writes, the entry's reader reads back equal, of the same kinds (a float to the
bit, NaN as NaN), and the same records always give the same bytes. Each `write` ends with a guard: it reads the
files back and refuses, with a `ValueError` of one line naming the record and the cause and before anything is
written, a state that does not read back equal. The guard refuses only what the form cannot represent at all
(`write`'s list under each codec); everything else is written faithfully.

- `markdown-front-matter` (`MarkdownFrontMatter`, `text/markdown`): one Markdown file per record at the record's
  own name (a relative path ending `.md`). The record's fields are the front matter, one `key: value` line
  each in the record's order, written in a YAML that any YAML 1.1 reader reads back equal: every text and key
  double-quoted with every character outside the printable set escaped (so `yes`, `null`, `042` and a
  control character stay texts), a float in a form that keeps it a float (`1.0e+300`, `.nan`, `-.inf`), bytes
  as `!!binary` and a set as `!!set`, lists and mappings in flow style, a key longer than a YAML reader takes
  as a plain key written as an explicit key (`? key`). One field the entry names (`listed`) is written in
  the body instead, under the heading the entry names (`heading`), one `- [[member]]` line per member, when
  its value is a list of texts each of which such a line gives back (printable, trimmed, with none of
  `[ ] | # ^ . / \\` or a backquote); any other value of it stays in the front matter. The entry supplies the
  reader (`read`, the files to records) and may supply `check` (a record's name and data; `ValueError` for
  one its reader would not read as one of its files). The guard refuses: a name that is not a relative path
  to a `.md` file or has a part beginning with a dot (a YAML-and-Markdown file there is not read back); what
  `check` refuses; a tuple, a frozenset or a mapping key of either (YAML's safe kinds have no tuple and no
  frozen set: they would read back as a list and a set).
- `rdf-turtle` (`RdfTurtle`, `text/turtle`): Turtle files. The entry supplies `graph` (records to an rdflib
  graph), `places` (a record's name and data to the relative paths of the files that hold it) and `read`
  (each file's path and parsed graph to the records). Where the entry's reading of its graph does not give a
  record back exactly (Turtle keeps a field's values as a set and a typed literal's value normalised, and an
  entry's reader reads what its form declares: a field's order, a repeated value, a scope's shape, a key it
  does not read, a plain JSON value beside value objects), the codec adds to each file holding the record one
  triple: the record's exact copy, `<record> <EXACT> "{...}"^^rdf:JSON`, with a digest of what the entry read
  when it was written. On reading, the copy stands for the record only while the entry still reads the same
  from the other triples; once the Turtle was changed outside the surface, the entry's reading wins. A record
  the entry's reader gives back exactly gets no copy, so an entry's worked records are plain Turtle. The guard
  refuses: a record name that is not an IRI (the subject of its triples); a value object that is no RDF term
  (`terms_problem`); a kind JSON has no form for (a tuple, a set, a frozenset, bytes, a mapping key that is
  not a text: they would read back as something else).

Every value a codec reads back is handed on as plain data (`plain`): an RDF term an entry's reader returns is
turned into its JSON-LD value object (`{"@id": iri}`, `{"@value": text, "@language": tag}` with the tag as
written, `{"@value": text, "@type": iri}` with the lexical form as written, or the bare text of a plain
literal), and any subclass of a text or a number into the plain value, since the base refuses scalar
subclasses at its boundary; a mapping's key that is a text of any kind (a record's IRI, say) becomes its plain
text.

A request's RDF terms are checked by `terms_problem` before the step runs: a mapping with a key beginning `@` is
a value object, of exactly one of four shapes, `{"@value": text}`, `{"@value": text, "@language": tag}`,
`{"@value": text, "@type": IRI}` or `{"@id": IRI}`.
"""

from __future__ import annotations

import base64
import hashlib
import json
import math
import re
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

SHOWN = 80
"""The most characters of a value a refusal shows."""
DEPTH = 200
"""How deeply the shape check follows nested values (the step's own bound)."""

_IRI = re.compile(r"[A-Za-z][A-Za-z0-9+.\-]*:[^\x00-\x20<>\"{}|^`\\\x7f-\x9f]*")
_TAG = re.compile(r"[A-Za-z]{1,8}(?:-[A-Za-z0-9]{1,8})*")
_MEMBER_BAD = re.compile(r"[\[\]|#^./\\`]")
_LONG_KEY = 1000
"""A YAML reader takes a plain key of at most 1024 characters; a longer one is written as an explicit key."""


def shown(value: Any) -> str:
    """`value` as a refusal shows it: a text whole up to `SHOWN` characters, else its first characters and its
    length; any other value by its kind."""
    if isinstance(value, str):
        text = str.__str__(value)
        if len(text) > SHOWN:
            text = f"{text[:SHOWN]}... ({len(text)} characters)"
        return json.dumps(text, ensure_ascii=True)
    return type(value).__name__


def plain(value: Any) -> Any:
    """`value` as plain data: RDF terms as JSON-LD value objects, scalar subclasses as plain scalars."""
    from rdflib.term import BNode, Literal, URIRef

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
    if isinstance(value, Mapping):
        return {_key(k): plain(v) for k, v in value.items()}
    if isinstance(value, list | tuple):
        return [plain(v) for v in value]
    if isinstance(value, bool) or value is None:
        return value
    if isinstance(value, str):
        return str.__str__(value)
    if isinstance(value, int):
        return int(value)
    if isinstance(value, float):
        return float(value)
    return value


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
            others = ", ".join(sorted(f"`{k}`" for k in keys if k != "@id"))
            return f"an `@id` object with other keys ({others})"
        if not is_iri(value["@id"]):
            return f"`@id` {shown(value['@id'])} is not an IRI"
        return None
    if "@value" not in value:
        return f"a value object with no `@value` (keys {', '.join(f'`{k}`' for k in keys)})"
    extra = [k for k in keys if k not in ("@value", "@language", "@type")]
    if extra:
        return f"a value object with a key besides `@value`, `@language` and `@type`: `{extra[0]}`"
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


def terms_problem(value: Any) -> str | None:
    """The first ill-formed RDF term anywhere in `value` (mappings, lists and tuples followed), with where it
    is, or None."""
    stack: list[tuple[Any, str, int]] = [(value, "", 0)]
    while stack:
        item, at, depth = stack.pop()
        if depth > DEPTH:
            continue  # the step refuses a value nested too deeply, with its own refusal
        if isinstance(item, Mapping):
            problem = term_problem(item)
            if problem is not None:
                return f"{at or 'the value'}: {problem}"
            children = [(v, f"{at}.{k}" if at else str(k)) for k, v in item.items()]
        elif isinstance(item, list | tuple):
            children = [(v, f"{at}[{i}]") for i, v in enumerate(item)]
        else:
            continue
        stack.extend((v, where, depth + 1) for v, where in reversed(children))
    return None


# ---- equality and the guard ----------------------------------------------------------------------------


def same(a: Any, b: Any) -> bool:
    """Equal and of the same kinds all through; a float equal to the bit (NaN is NaN, -0.0 is -0.0)."""
    stack = [(a, b)]
    while stack:
        x, y = stack.pop()
        if type(x) is not type(y):
            return False
        if type(x) is float:
            if repr(x) != repr(y):
                return False
        elif type(x) is dict:
            if len(x) != len(y):
                return False
            kinds = {(type(k), k) for k in y}
            for k, v in x.items():
                if (type(k), k) not in kinds:
                    return False
                stack.append((v, y[k]))
        elif type(x) in (list, tuple):
            if len(x) != len(y):
                return False
            stack.extend(zip(x, y, strict=True))
        elif x != y:
            return False
    return True


def _guard(
    records: Mapping[str, Any], files: dict[str, bytes], read: Callable[[dict], dict]
) -> dict[str, bytes]:
    """`files` when they read back equal to `records`; else the one-line `ValueError` naming the record."""
    try:
        got = read(files)
    except Exception as exc:  # noqa: BLE001 (a file the reader cannot read: named below)
        raise ValueError(
            f"record `{_first(records)}`: the files written do not read back ({type(exc).__name__})"
        ) from None
    for name, rec in records.items():
        if name not in got or not same(got[name], rec):
            raise ValueError(f"record `{name}`: the form does not read it back as written")
    extra = sorted(set(got) - set(records))
    if extra:
        raise ValueError(f"record `{extra[0]}`: the form reads back a record not written")
    return files


def _first(records: Mapping[str, Any]) -> str:
    return next(iter(records), "")


def _path_ok(name: Any, suffix: str) -> bool:
    if type(name) is not str or not _encodes(name):
        return False
    parts = name.split("/")
    return (
        name.endswith(suffix)
        and not name.startswith("/")
        and all(p and not p.startswith(".") for p in parts)
        and "\\" not in name
        and not any(ord(c) < 0x20 for c in name)
    )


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


class MarkdownFrontMatter:
    """Markdown with YAML front matter, one file per record (see the module note)."""

    key = MARKDOWN
    media_type = "text/markdown"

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

    def _file(self, name: Any, rec: Any) -> bytes:
        if not _path_ok(name, ".md"):
            raise ValueError(
                f"record `{name}`: its name is not a relative path to a `.md` file with no part "
                "beginning with a dot"
            )
        if type(rec) is not dict:
            raise ValueError(f"record `{name}`: a {type(rec).__name__}, not a mapping of fields")
        if self.check is not None:
            self.check(name, rec)
        members = self._body(rec)
        lines = [FENCE]
        try:
            for k, v in rec.items():
                if members is not None and k == self.listed:
                    continue
                lines.append(_block_pair(k, v))
        except _NotHeld as missing:
            raise ValueError(f"record `{name}`: {missing.found}") from None
        lines.append(FENCE)
        text = "\n".join(lines) + "\n"
        if members is not None:
            text += f"\n{self.heading}\n\n" + "".join(f"- [[{m}]]\n" for m in members)
        return text.encode("utf-8")

    def write(self, records: Mapping[str, Mapping[str, Any]]) -> dict[str, bytes]:
        files = {name: self._file(name, rec) for name, rec in records.items()}
        return _guard(records, files, self.read)

    def read(self, files: Mapping[str, bytes]) -> dict[str, dict[str, Any]]:
        if not files:
            return {}
        return plain(dict(self.reader(files)))


# ---- RDF Turtle -------------------------------------------------------------------------------------------


def _json_problem(value: Any) -> str | None:
    """The first value JSON has no form for, or None."""
    stack: list[tuple[Any, str]] = [(value, "")]
    while stack:
        item, at = stack.pop()
        kind = type(item)
        if item is None or kind in (bool, int, float, str):
            continue
        if kind is list:
            stack.extend((v, f"{at}[{i}]") for i, v in enumerate(item))
        elif kind is dict:
            for k, v in item.items():
                if type(k) is not str:
                    return f"{at or 'the record'}: a mapping key that is a {type(k).__name__}, not a text"
                stack.append((v, f"{at}.{k}" if at else k))
        else:
            return f"{at or 'the record'}: a {kind.__name__}, which JSON has no form for"
    return None


def _digest(value: Any) -> str:
    text = json.dumps(value, sort_keys=True, ensure_ascii=True, allow_nan=True)
    return hashlib.sha256(text.encode("ascii")).hexdigest()[:32]


class RdfTurtle:
    """RDF Turtle files, placed and read by the entry's own functions (see the module note)."""

    key = TURTLE
    media_type = "text/turtle"

    def __init__(
        self,
        graph: Callable[[Mapping[str, Mapping[str, Any]]], Any],
        places: Callable[[str, Mapping[str, Any]], list[str]],
        read: Callable[[Mapping[str, Any]], Mapping[str, Mapping[str, Any]]],
    ):
        self.graph = graph
        self.places = places
        self.reader = read

    def _held(self, name: Any, rec: Any) -> None:
        if not is_iri(name):
            raise ValueError(
                f"record `{name}`: its name is not an IRI, which a Turtle subject must be"
            )
        problem = _json_problem(rec) or terms_problem(rec)
        if problem is not None:
            raise ValueError(f"record `{name}`: {problem}")

    def _files(
        self, records: Mapping[str, Mapping[str, Any]], exact: Mapping[str, str]
    ) -> dict[str, bytes]:
        from rdflib import Literal, URIRef

        grouped: dict[str, dict[str, Mapping[str, Any]]] = {}
        for name, rec in records.items():
            paths = list(self.places(name, rec))
            if not paths:
                raise ValueError(f"record `{name}`: the entry places it in no file")
            for path in paths:
                if not _path_ok(path, ".ttl"):
                    raise ValueError(f"record `{name}`: the entry places it at {shown(path)}")
                grouped.setdefault(path, {})[name] = rec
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
            out[path] = graph.serialize(format="turtle").encode("utf-8")
        return out

    def _parsed(self, files: Mapping[str, bytes]) -> tuple[dict[str, Any], dict[str, str]]:
        from rdflib import Graph, URIRef

        parsed, copies = {}, {}
        for path, blob in sorted(files.items()):
            graph = Graph().parse(data=blob.decode("utf-8"), format="turtle")
            for subject, predicate, obj in list(graph.triples((None, URIRef(EXACT), None))):
                copies[str.__str__(subject)] = str.__str__(obj)
                graph.remove((subject, predicate, obj))
            parsed[path] = graph
        return parsed, copies

    def write(self, records: Mapping[str, Mapping[str, Any]]) -> dict[str, bytes]:
        for name, rec in records.items():
            self._held(name, rec)
        files = self._files(records, {})
        try:
            parsed, _ = self._parsed(files)
            seen = plain(dict(self.reader(parsed)))
        except Exception as exc:  # noqa: BLE001 (files the entry's reader cannot read: refused, naming them)
            raise ValueError(
                f"record `{_first(records)}`: the files written do not read back ({type(exc).__name__})"
            ) from None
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
            files = self._files(records, exact)
        return _guard(records, files, self.read)

    def read(self, files: Mapping[str, bytes]) -> dict[str, dict[str, Any]]:
        parsed, copies = self._parsed(files)
        got = plain(dict(self.reader(parsed)))
        for name, text in copies.items():
            held = json.loads(text)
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
        {"graph": (True, _FUNCTION), "places": (True, _FUNCTION), "read": (True, _FUNCTION)},
        RdfTurtle,
    ),
}
"""The codecs an entry may name, by key."""


def _kind_ok(value: Any, kind: str) -> bool:
    return callable(value) if kind == _FUNCTION else isinstance(value, str) and bool(value)


def resolve(spec: Mapping[str, Any]) -> Any:
    """The form a form part names: the codec of its key made with its settings. Raises `ValueError` with one
    line naming the unknown key, the missing or unknown setting, or the setting of the wrong kind."""
    key = spec.get(KEY)
    codec = CODECS.get(key) if isinstance(key, str) else None
    if codec is None:
        raise ValueError(f"no form has the key `{key}`; the keys are: {', '.join(sorted(CODECS))}")
    given = {k: v for k, v in spec.items() if k != KEY}
    for name in sorted(set(given) - set(codec.settings)):
        raise ValueError(f"form `{key}` takes no setting `{name}`")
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
    "KEY",
    "MARKDOWN",
    "RDF_JSON",
    "TURTLE",
    "Codec",
    "MarkdownFrontMatter",
    "RdfTurtle",
    "is_iri",
    "is_spec",
    "plain",
    "resolve",
    "same",
    "term_problem",
    "terms_problem",
]

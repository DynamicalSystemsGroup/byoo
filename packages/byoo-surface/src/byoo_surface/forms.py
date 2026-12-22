"""The surface's named codecs for X_D: the forms an entry names by key (design 7.2; SN-3).

An entry names its form in its bundle's `form` part as a plain mapping: the codec's `key`, and the settings and
functions that codec takes from the entry. The registry resolves the key here when it installs the pairing
(`resolve`); an unknown key, a missing function or a setting of the wrong kind refuses the installed pairing
with one line naming it. The codecs are generic: each is named by what it writes, and whatever a codec needs of
an entry's own reading or writing (a reader of its files, the graph of its records, where each record's file
lies) is a function the entry supplies, never something this module imports.

- `markdown-front-matter` (`MarkdownFrontMatter`, `text/markdown`): one Markdown file per record at the record's
  own name (a relative path ending `.md`). The record's fields are the front matter, one `key: value` line
  each, the value written as JSON (which a YAML reader reads as the same value). One field the entry names
  (`listed`) may instead be written in the body, under the heading the entry names (`heading`), one
  `- [[value]]` line per member. Read back by the entry's own reader (`read`, files to records) when it
  supplies one, else by this codec's own reading of what it writes. An entry whose reader cannot read every
  such file back (one it skips, say) supplies `check` (a record's name and data; `ValueError` for one it
  cannot hold), so that the record is refused before it is written rather than lost.
- `rdf-turtle` (`RdfTurtle`, `text/turtle`): Turtle files. The entry supplies `graph` (records to an rdflib
  graph), `places` (a record's name and data to the relative paths of the files that hold it) and `read`
  (each file's path and parsed graph to the records). The codec serialises and parses with rdflib.

Every value a codec reads back is handed on as plain data (`plain`): an RDF term an entry's reader returns is
turned into its JSON-LD value object (`{"@id": iri}`, `{"@value": text, "@language": tag}`,
`{"@value": text, "@type": iri}`, or the bare text of a plain literal), and any subclass of a text or a number
into the plain value, since the base refuses scalar subclasses at its boundary; a mapping's key that is a
text of any kind (a record's IRI, say) becomes its plain text.

Each codec is deterministic, and `read(write(r)) == r` for the records it is given to write; a record it
cannot hold is refused with `ValueError` before anything is written.
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any

KEY = "key"
"""The entry of a form part that names its codec."""

MARKDOWN = "markdown-front-matter"
TURTLE = "rdf-turtle"

FENCE = "---"
_PLAIN_KEY = re.compile(r"[A-Za-z_][A-Za-z0-9_-]*")
_BAD_MEMBER = re.compile(r"[\[\]|#^\n\r]")
_MEMBER_LINE = re.compile(r"- \[\[(.*)\]\]")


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


def _path_ok(name: str, suffix: str) -> bool:
    parts = name.split("/")
    return (
        name.endswith(suffix)
        and not name.startswith("/")
        and all(p and not p.startswith(".") for p in parts)
    )


class MarkdownFrontMatter:
    """Markdown with front matter, one file per record (see the module note)."""

    key = MARKDOWN
    media_type = "text/markdown"

    def __init__(
        self,
        listed: str | None = None,
        heading: str | None = None,
        read: Callable[[Mapping[str, bytes]], Mapping[str, Mapping[str, Any]]] | None = None,
        check: Callable[[str, Mapping[str, Any]], None] | None = None,
    ):
        self.listed = listed
        self.heading = heading
        self.reader = read
        self.check = check

    def _checked(self, name: str, rec: Mapping[str, Any]) -> None:
        if not _path_ok(name, ".md"):
            raise ValueError(f"{name!r} is not a relative path to a `.md` file")
        if self.check is not None:
            self.check(name, rec)
        if self.listed in rec:
            for m in rec[self.listed]:
                if not isinstance(m, str) or not m.strip() or _BAD_MEMBER.search(m):
                    raise ValueError(f"{m!r} cannot be written as a `[[...]]` line of {name!r}")

    def write(self, records: Mapping[str, Mapping[str, Any]]) -> dict[str, bytes]:
        out = {}
        for name, rec in records.items():
            self._checked(name, rec)
            lines = [FENCE]
            for k in sorted(k for k in rec if k != self.listed):
                shown = k if _PLAIN_KEY.fullmatch(k) else json.dumps(k, ensure_ascii=False)
                lines.append(f"{shown}: {json.dumps(rec[k], ensure_ascii=False, sort_keys=True)}")
            lines.append(FENCE)
            text = "\n".join(lines) + "\n"
            if self.listed is not None and self.listed in rec:
                text += f"\n{self.heading}\n\n" + "".join(f"- [[{m}]]\n" for m in rec[self.listed])
            out[name] = text.encode()
        return out

    def read(self, files: Mapping[str, bytes]) -> dict[str, dict[str, Any]]:
        if not files:
            return {}
        if self.reader is not None:
            return plain(dict(self.reader(files)))
        return {name: self._parsed(name, blob.decode()) for name, blob in files.items()}

    def _parsed(self, name: str, text: str) -> dict[str, Any]:
        lines = text.split("\n")
        if not lines or lines[0] != FENCE or FENCE not in lines[1:]:
            raise ValueError(f"{name!r} has no front matter")
        end = lines.index(FENCE, 1)
        rec: dict[str, Any] = {}
        for line in lines[1:end]:
            key, sep, value = line.partition(": ")
            if not sep:
                raise ValueError(
                    f"{name!r}: a front-matter line that is not `key: value`: {line!r}"
                )
            rec[json.loads(key) if key.startswith('"') else key] = json.loads(value)
        body = lines[end + 1 :]
        if self.listed is not None and self.heading in body:
            start = body.index(self.heading) + 1
            rec[self.listed] = [
                m.group(1) for line in body[start:] if (m := _MEMBER_LINE.fullmatch(line))
            ]
        return rec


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

    def write(self, records: Mapping[str, Mapping[str, Any]]) -> dict[str, bytes]:
        grouped: dict[str, dict[str, Mapping[str, Any]]] = {}
        for name, rec in sorted(records.items()):
            paths = list(self.places(name, rec))
            if not paths:
                raise ValueError(f"no file holds the record {name!r}")
            for path in paths:
                if not _path_ok(path, ".ttl"):
                    raise ValueError(f"{path!r} is not a relative path to a `.ttl` file")
                grouped.setdefault(path, {})[name] = rec
        return {
            path: self.graph(held).serialize(format="turtle").encode()
            for path, held in sorted(grouped.items())
        }

    def read(self, files: Mapping[str, bytes]) -> dict[str, dict[str, Any]]:
        from rdflib import Graph

        parsed = {
            path: Graph().parse(data=blob.decode(), format="turtle")
            for path, blob in sorted(files.items())
        }
        return plain(dict(self.reader(parsed)))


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
            "listed": (False, _TEXT),
            "heading": (False, _TEXT),
            "read": (False, _FUNCTION),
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
    "KEY",
    "MARKDOWN",
    "TURTLE",
    "Codec",
    "MarkdownFrontMatter",
    "RdfTurtle",
    "is_spec",
    "plain",
    "resolve",
]

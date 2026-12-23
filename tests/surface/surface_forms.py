"""The drivers of the forms' text producers (the codecs and the helpers the surface shows a value with).

Not a test module: see `surface_layer.py`.
"""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from byoo_surface import forms
from forms_kit import ANT_FORM, SCAT_FORM
from probes_kit import CASE
from shown_drivers import driver
from surface_layer import named_in, refused

CODECS = (
    (SCAT_FORM, "concerns/a.md", b"---\ntype: concern\n---\nbody\n", b""),
    (ANT_FORM, CASE + "actant/a", None, b"# kept as found\n"),
)
"""Each codec's form, a file name it writes, a file of it, and a line of its own text a write keeps."""


@driver("codec-write", values="data")
def codec_write(value: Any) -> Iterable[Any]:
    out: list[Any] = []
    for spec, name, _, kept_line in CODECS:
        form = forms.resolve(spec)
        shapes: list[dict[Any, Any]] = [
            {name: {"type": "concern", "v": value}},
            {name: {"type": "concern", "v": [value, value]}},
        ]
        for key in named_in(value):
            shapes += [{name: {"type": "concern", key: 1}}, {name: {key: {"type": "concern"}}}]
            shapes.append({key: {"type": "concern"}})
        for records in shapes:
            out += refused(form.write, records)
        for key in named_in(value):
            out += refused(form.write, {name: {"type": "concern"}}, {key: b"x"})
            raw = key.encode("utf-8", "surrogatepass")
            for path, blob in form.write({name: {"type": "concern", "v": 1}}).items():
                before = {path: blob + b"\n" + kept_line + raw + b"\n"}
                out += refused(form.write, {name: {"type": "concern", "v": 2}}, before)
    return out + _turtle_records(value)


LABEL = "http://www.w3.org/2000/01/rdf-schema#label"
ACTANT = CASE + "actant/a"


def _actant(*words: Any) -> dict[str, Any]:
    fields = {"label": ["a"], "description": list(words)}
    return {"type": "Actant", "fields": fields, "scope": {"case": "hotel-keys"}}


def _turtle_records(value: Any) -> list[Any]:
    """Records of the Turtle form in its own shape, over a file with statements kept as found."""
    form = forms.resolve(ANT_FORM)
    standing = form.write({ACTANT: _actant("one")})
    hand = f'\n# by hand\n<{CASE}actant/zz> <{LABEL}> "hand" .\n'.encode()
    before = {path: blob + hand for path, blob in standing.items()}
    out = refused(form.write, {ACTANT: _actant(value), CASE + "actant/zz": _actant("x")}, before)
    out += refused(form.write, {ACTANT: _actant(value)}, before)
    for key in named_in(value):
        out += refused(form.write, {key: _actant("a")})
        out += refused(form.write, {ACTANT: {**_actant("a"), "fields": {key: ["a"]}}})
        out += refused(form.write, {ACTANT: {**_actant("a"), "scope": {key: key}}})
    return out + refused(form.write, {ACTANT: _actant(value)})


@driver("codec-read", values="names")
def codec_read(value: Any) -> Iterable[Any]:
    out: list[Any] = []
    raw = (value if isinstance(value, str) else "x").encode("utf-8", "surrogatepass")
    for spec, name, blob, _ in CODECS:
        head = b"---\ntype: concern\n" if blob else b"@prefix ant: <https://w3id.org/ant#> .\n"
        tail = raw + b"\n---\n" if blob else b"<" + raw + b"> a ant:Case .\n"
        for files in (
            {value: blob or b""},
            {name: raw},
            {name: head + raw},
            {name: head + tail},
            {name: head + b"v: " + raw + b"\n---\nbody\n"},
            {name: b"\xff" * 100 + raw},
        ):
            out += refused(forms.resolve(spec).read, files)
    return out


@driver("forms-settings", values="names")
def forms_settings(value: Any) -> Iterable[Any]:
    out: list[Any] = []
    for spec in (
        {"key": value},
        {"key": forms.MARKDOWN, value: 1},
        {"key": forms.MARKDOWN, "read": value},
        {"key": forms.TURTLE, "graph": value},
    ):
        out += refused(forms.resolve, spec)
    out += [forms.shown(value), forms.bounded(value), forms.fitted("a ", value, " b")]
    out += [forms.setting_shown(value), forms.terms_problem({"k": {"@value": value}}) or ""]
    return [*out, forms.limit_problem("file_bytes", value) or ""]

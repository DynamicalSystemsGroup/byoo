"""What a call of the coupling part is handed by hand: a value is judged by its kind and never by a method of its own.

The kind of a value is read by `type` alone (a subclass of a declaration class is one, and so is a member of a str
enumeration of a str), so no method of a value that is not what its place holds runs. A value of the wrong kind is
one `ValueError` of one bounded line at its place; a name of a str kind is read as its plain characters
(`str.__str__`), as a status is read elsewhere. Element held: the well-formedness of what a call is handed (CC-9).
"""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from itertools import islice

from byoo.kinds_of import str_kind_text
from byoo.shown import bounded_text, joined, shown_repr


def want(value: object, kind: type | tuple, what: str, required: str) -> object:
    """`value` itself when it is of `kind`, else a `ValueError` naming `what` and `required`."""
    if not issubclass(type(value), kind):
        raise ValueError(  # noqa: TRY004 (a refusal of the value, as the base's other refusals are)
            bounded_text(f"{what}: {shown_repr(value)}, which is not {required}")
        )
    return value


def plain(value: object, what: str) -> str:
    """The plain characters of a name of a str kind (`byoo.kinds_of.str_kind_text`), else a `ValueError`."""
    text = str_kind_text(value)
    if text is None:
        want(value, str, what, "a name that is a str")
    return text  # type: ignore[return-value]


def read(value: object, what: str) -> Iterator:
    """An iterable read lazily; a text or bytes is one value and not its characters."""
    if issubclass(type(value), (str, bytes, bytearray)):
        raise ValueError(  # noqa: TRY004
            bounded_text(f"{what}: {shown_repr(value)}, which is not an iterable of names")
        )
    try:
        return iter(value)  # type: ignore[call-overload]
    except TypeError:
        raise ValueError(
            bounded_text(f"{what}: {shown_repr(value)}, which is not an iterable")
        ) from None


def pairs(value: object, what: str) -> list[tuple[object, object]]:
    """The pairs of a mapping, read as `dict(value)` reads one: a mapping (a `Mapping`, or any class with `keys`,
    read by its keys and `value[key]`), or any iterable of pairs (each a tuple, a list, anything that unpacks to
    two). Read whole; a value of no such kind, or an entry that is no pair, is one `ValueError`."""
    if issubclass(type(value), Mapping):
        return list(value.items())  # type: ignore[attr-defined]
    if callable(getattr(type(value), "keys", None)) and callable(
        getattr(type(value), "__getitem__", None)
    ):
        return [(k, value[k]) for k in value.keys()]  # type: ignore[index,attr-defined]  # noqa: SIM118
    out = []
    for k, entry in enumerate(read(value, what)):
        got = tuple(islice(read(entry, f"entry {k} of {what}"), 3))
        if len(got) != 2:
            raise ValueError(
                bounded_text(f"entry {k} of {what}: {shown_repr(entry)}, which is not a pair")
            )
        out.append(got)
    return out


def attrs(value: object, what: str, *names: str) -> tuple:
    """The attributes `names` of a value that is read by what it has (a finding, an entry of a trajectory), or one
    `ValueError` naming what is missing. A value of any class that has them is read; no other method runs."""
    try:
        return tuple(getattr(value, n) for n in names)
    except AttributeError:
        raise ValueError(
            bounded_text(f"{what}: {shown_repr(value)}, which has not {joined(names)}")
        ) from None

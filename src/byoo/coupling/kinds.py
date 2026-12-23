"""What a call of the coupling part is handed by hand: a value is judged by its kind and never by a method of its own.

The kind of a value is read by `type` alone (a subclass of a declaration class is one, and so is a member of a str
enumeration of a str), so no method of a value that is not what its place holds runs. A value of the wrong kind is
one `ValueError` of one bounded line at its place; a name of a str kind is read as its plain characters
(`str.__str__`), as a status is read elsewhere. Element held: the well-formedness of what a call is handed (CC-9).
"""

from __future__ import annotations

from collections.abc import Iterator

from byoo.shown import bounded_text, shown_repr


def want(value: object, kind: type | tuple, what: str, required: str) -> object:
    """`value` itself when it is of `kind`, else a `ValueError` naming `what` and `required`."""
    if not issubclass(type(value), kind):
        raise ValueError(  # noqa: TRY004 (a refusal of the value, as the base's other refusals are)
            bounded_text(f"{what}: {shown_repr(value)}, which is not {required}")
        )
    return value


def plain(value: object, what: str) -> str:
    """The plain characters of a name of a str kind, else a `ValueError`."""
    return str.__str__(want(value, str, what, "a name that is a str"))  # type: ignore[arg-type]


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


def has(value: object, method: str) -> bool:
    """Whether the class of `value` has the callable `method` (the class is asked, never the value)."""
    return callable(getattr(type(value), method, None))

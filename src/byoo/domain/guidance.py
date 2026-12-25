"""Templates and guidance, held per record type as opaque content (DC-12).

The base holds the text it is handed and delivers it on request. It does not read, parse, fill or
compare the text, and it opens no file: the pairing reads its own files and hands the strings in.
A record type may have a template (the skeleton of a new record) and guidance (text for authors and
readers); guidance may be split into named topics when a type has several pieces.
"""

from byoo.shown import bounded_text, shown_name, shown_repr, type_name

KINDS = ("template", "guidance")


class Guidance:
    """The store: `put` content for a record type, `deliver` it back, byte for byte."""

    def __init__(self) -> None:
        self._content: dict[tuple[str, str, str], str] = {}

    def put(self, record_type: str, kind: str, content: str, topic: str = "") -> None:
        """Hold `content` for `record_type`, as `kind` ("template" or "guidance"), under `topic`."""
        if kind not in KINDS:
            raise ValueError(bounded_text(f"kind must be one of {KINDS}, not {shown_repr(kind)}"))
        if not isinstance(content, str):
            raise TypeError(f"content must be text, not {type_name(content)}")
        key = (record_type, kind, topic)
        if key in self._content:
            raise ValueError(
                bounded_text(
                    f"{shown_name(kind)} for {shown_repr(record_type)} "
                    f"(topic {shown_repr(topic)}) is already held"
                )
            )
        self._content[key] = content

    def deliver(self, record_type: str, kind: str, topic: str = "") -> str:
        """The content held for `record_type`, `kind` and `topic`, exactly as it was put."""
        try:
            return self._content[(record_type, kind, topic)]
        except KeyError:
            raise KeyError(
                bounded_text(
                    f"no {shown_name(kind)} for record type {shown_repr(record_type)} "
                    f"(topic {shown_repr(topic)}) is held"
                )
            ) from None

    def topics(self, record_type: str, kind: str) -> tuple[str, ...]:
        """The topics held for a record type and kind, sorted."""
        return tuple(sorted(t for (r, k, t) in self._content if (r, k) == (record_type, kind)))

    def record_types(self) -> tuple[str, ...]:
        """The record types that have any content, sorted."""
        return tuple(sorted({r for (r, _k, _t) in self._content}))

"""The in-memory stand-in for the waiver ledger (PC-29, CC-10). Holds records in a list; writes nothing.

Records list by `(at, id)`, a function of content, whatever the order they were appended in.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator

from byoo.shown import bounded_text, shown_repr
from byoo.tiers.waiver import Waiver, _each, _NoPart, _part, _WrongKind


def _by_content(w: Waiver) -> tuple[str, str]:
    return (w.at, w.id)


class InMemoryLedger:
    def __init__(self, records: Iterable[Waiver] = ()):
        self._records: list[Waiver] = []
        self._ids: set[str] = set()
        for w in _each(records, "records"):
            self.append(w)

    def append(self, waiver: Waiver) -> str:
        wid = _part(waiver, "id", "the waiver")
        try:
            new = wid not in self._ids
        except TypeError:
            raise _WrongKind(
                bounded_text(f"the id of the waiver: {shown_repr(wid)}, which cannot be held")
            ) from None
        if new:
            # ordered before anything is held, so that a record that cannot be ordered leaves the ledger as it was
            try:
                ordered = sorted([*self._records, waiver], key=_by_content)
            except AttributeError:
                raise _NoPart(
                    bounded_text(f"the waiver: {shown_repr(waiver)}, which has no `at` and `id`")
                ) from None
            except TypeError:
                raise _WrongKind(
                    bounded_text(
                        f"the waiver: {shown_repr(waiver)}, whose time and id cannot be ordered with the records held"
                    )
                ) from None
            self._ids.add(wid)
            self._records = ordered
        return wid

    def query(
        self, constraint: str | None = None, subject: str | None = None
    ) -> tuple[Waiver, ...]:
        return tuple(
            w
            for w in self._records
            if (constraint is None or w.constraint == constraint)
            and (subject is None or w.subject == subject)
        )

    def records(self) -> tuple[Waiver, ...]:
        return tuple(self._records)

    def __iter__(self) -> Iterator[Waiver]:
        return iter(self.records())

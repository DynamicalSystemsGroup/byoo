"""The firm's emulated practice records: the spike's hookup H1, a practice-management system of the kind.

Phase 3 design test, not phase 5's examples (R-18). No network call and no credential: the records live in memory.

The practice records hold each work item's facts (``needs``, ``hours``, ``due``, ``assignee``, ``done``) and each
person's committed hours. They are the system of record (the 16:50 row's seventh concept): an assignment written
to them commits the item's hours to the assignee, and an accepted item gives them back. Each record's token plays
the part of the kind's entity tag (the spike's H1 and S19): it moves on every change, and a write whose read has
gone stale is not made (C-B1.2 to C-B1.4), as a conditional write meets a precondition failure.

``staff`` is a derived kind (C-P1.8): the roster, each person's qualifications, capacity and free hours, computed
by the records and read on every work item's case, since a condition reads only its move's case (C-K2.3). Its
token moves whenever anyone's committed hours change. Counting tokens, not the kind's own tags, is the designer's:
rapid edits can share a tag (the spike's question 11).
"""

from __future__ import annotations

from collections.abc import Mapping

from support.world import EmulatedWorld, Sensor

RECORDS = "practice records"
"""The source every reading names: the system of record's name (C-B1.5)."""
PEOPLE = {
    "ann": (frozenset({"drafting", "structural", "seal"}), 10.0),
    "ben": (frozenset({"drafting"}), 30.0),
    "cal": (frozenset({"drafting", "structural", "seal"}), 20.0),
}
"""Each person's qualifications and capacity in hours for the period (the designer's: a flat set, one period)."""
ITEMS = ("w1", "w2", "w3")
ROSTER = "roster"
"""The records' own key for a person's committed hours: ``(ROSTER, person)``."""


class PracticeRecords(EmulatedWorld):
    """The practice records: the items' facts, the committed hours, and the roster derived from them."""

    def __init__(self, people: Mapping = PEOPLE, items: tuple[str, ...] = ITEMS) -> None:
        self.people, self.items = dict(people), tuple(items)
        super().__init__({(ROSTER, p): 0.0 for p in self.people})

    def _committed(self, person: str) -> float:
        return self._rec[(ROSTER, person)][0]

    def record(self, key: tuple[str, str]) -> tuple[object, int] | None:
        case, var = key
        if var != "staff" or case not in self.items:
            return super().record(key)
        staff = {
            p: {"quals": q, "capacity": cap, "free": cap - self._committed(p)}
            for p, (q, cap) in self.people.items()
        }
        return staff, sum(self._rec[(ROSTER, p)][1] for p in self.people)

    def put(self, key: tuple[str, str], value: object) -> None:
        case, var = key
        if var == "staff":
            raise ValueError("staff is derived by the practice records and never written")
        super().put(key, value)
        hours = (super().record((case, "hours")) or (0.0, 0))[0]
        who = (super().record((case, "assignee")) or (None, 0))[0]
        if who in self.people and var in ("assignee", "done"):
            sign = 1.0 if var == "assignee" else -1.0 if value is True else 0.0
            super().put((ROSTER, who), self._committed(who) + sign * hours)

    def held(self) -> tuple[tuple[str, str], ...]:
        return (*super().held(), *((c, "staff") for c in self.items))


def sensor(records: PracticeRecords) -> Sensor:
    """The practice records' sensor: every variable, under the records' name as its source."""
    return Sensor(RECORDS, records, procedure="practice records read")

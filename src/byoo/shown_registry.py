"""The registry of the places that build a text a person reads: a refusal, a finding, a reason, an exception's
message, a serialised reply. Each is a **producer**, and the repo-wide test of bounded texts
(`tests/test_bounded_everywhere.py`) drives every registered producer with hostile values and fails when a producer
exists in the source that nobody registered, so that a new producer of the shapes `discover` finds cannot be added
silently (a function that calls a constructor of a text, or raises an exception whose message is not a literal; its
docstring lists exactly what it finds and what it does not: a text built by a helper in another module, say, it does not).

It imports only `byoo.shown` and `byoo.bounded` (themselves standard-library only), so any package, the operating
surface among them, imports it without a cycle (a package imports `byoo`, never the reverse), and it is readable
without importing any test machinery.

**What an entry is.** A `Producer` names where the text is built (`package`, `module`, `name`: the function or
`Class.method` that holds the construction, as `discover` in `tests/shown/shown_drivers.py` finds it), the `kind` of
text it builds (`KINDS`), the `driver` that exercises it (the key of a function in the test side's table, which
calls the producer's real entry point with a hostile value, and which many producers may share), and the `bound`
its text must respect (a key of `BOUND_BYTES`: the most UTF-8 bytes of the text as JSON writes it without ASCII
escapes; and, in every kind, no one string over `TEXT_BOUND` characters).

**How a package registers.** The registrations are test-side data: a module of the package's tests calls
`register(Producer(...))` (or `register_rows`) and is imported by `tests/test_bounded_everywhere.py` before the
registry is read (the base's is `tests/shown/shown_producers.py`; the operating surface adds its own beside its
tests); a duplicate (the same module and name twice) is refused. A package adds its hostile values with
`register_hostile` of `tests/shown/shown_hostile.py` and its drivers with `driver` of
`tests/shown/shown_drivers.py`.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

from byoo.bounded import REFUSAL_BYTES
from byoo.shown import TEXT_BOUND, shown_name

REFUSAL = "refusal"
FINDING = "finding"
REASON = "reason"
EXCEPTION = "exception"
REPLY = "reply"
KINDS = (REFUSAL, FINDING, REASON, EXCEPTION, REPLY)

_TEXT_BYTES = 4 * TEXT_BOUND + 2
"""One text of `TEXT_BOUND` characters of up to four bytes each, and its two quotes as JSON writes it."""
BOUND_BYTES = {
    REFUSAL: 64 * 1024,  # the whole refusal as JSON, its parts within REFUSAL_BYTES and the frame
    FINDING: 6 * _TEXT_BYTES,  # at most six texts
    REASON: 4 * _TEXT_BYTES,  # its code and three parts
    EXCEPTION: _TEXT_BYTES,  # one message
    REPLY: 64 * 1024,
}
"""The most UTF-8 bytes, as JSON writes them without ASCII escapes, of one text of each kind (a name of a bound)."""
assert BOUND_BYTES[REFUSAL] > REFUSAL_BYTES


class RegistryError(ValueError):
    """A registration refused: an entry that is malformed, or a producer registered twice."""


@dataclass(frozen=True)
class Producer:
    """One place that builds a shown text (see the module's docstring)."""

    package: str
    module: str
    name: str
    kind: str
    driver: str
    bound: str = ""

    def __post_init__(self) -> None:
        if self.bound == "":
            object.__setattr__(self, "bound", self.kind)
        for field in ("package", "module", "name", "driver"):
            if type(getattr(self, field)) is not str or not getattr(self, field):
                raise RegistryError(f"a producer's {field} is a non-empty text")
        if self.kind not in KINDS:
            raise RegistryError(f"a producer's kind is one of {KINDS}")
        if self.bound not in BOUND_BYTES:
            raise RegistryError(f"a producer's bound is one of {tuple(BOUND_BYTES)}")

    @property
    def key(self) -> tuple[str, str]:
        return (self.module, self.name)


class Registry:
    """The producers registered, by module and name."""

    def __init__(self) -> None:
        self._by_key: dict[tuple[str, str], Producer] = {}

    def register(self, producer: Producer) -> Producer:
        if type(producer) is not Producer:
            raise RegistryError("only a Producer is registered")
        if producer.key in self._by_key:
            raise RegistryError(
                f"{shown_name(producer.module)}:{shown_name(producer.name)} is already registered"
            )
        self._by_key[producer.key] = producer
        return producer

    def register_rows(
        self, package: str, module: str, rows: Iterable[tuple[str, str, str]]
    ) -> None:
        """Register `(name, kind, driver)` rows of one module of `package`."""
        for name, kind, driver in rows:
            self.register(Producer(package, module, name, kind, driver))

    def producers(self, package: str | None = None) -> tuple[Producer, ...]:
        found = (p for p in self._by_key.values() if package is None or p.package == package)
        return tuple(sorted(found, key=lambda p: (p.package, p.module, p.name)))

    def lookup(self, module: str, name: str) -> Producer | None:
        return self._by_key.get((module, name))

    def unregistered(self, found: Iterable[tuple[str, str]]) -> tuple[tuple[str, str], ...]:
        """The `(module, name)` places of `found` that this registry does not hold, in order."""
        return tuple(sorted(k for k in set(found) if k not in self._by_key))


REGISTRY = Registry()
register = REGISTRY.register
register_rows = REGISTRY.register_rows
producers = REGISTRY.producers
lookup = REGISTRY.lookup
unregistered = REGISTRY.unregistered

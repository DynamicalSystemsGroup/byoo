"""Build a product and keep it current: the exporter, and the store wrapper it subscribes through.

**Whole.** `Exporter.build(instance)` reads the instance once (`reading.take`), renders every output in
memory, then writes them into a fresh folder under the instance's `builds/` and only then moves the
instance's `current` pointer to that folder, with one rename (`os.replace` of a new symbolic pointer over the
old). A fault anywhere before the rename removes the part-built folder and leaves `current`, and so the
previous product and its manifest, exactly as they were; the outcome is `NotCurrent`, with the reason, and
the next build makes the product current again. Older folders are removed after the rename. Builds of one
exporter run one at a time, so the pointer never moves back to an earlier version.

**Kept current.** `Watched` wraps a store (the layer's store protocol, which the `Surface` is handed): every
write through a view's `replace()` that succeeds is followed, before `replace()` returns and so before the
operation does, by each callable subscribed to it, called with the instance and the version written. An
exporter subscribes its `after_landing`. A subscriber's fault never fails the write: the write has already
committed, and the exporter keeps the outcome (`outcome(instance)`).

Layout under the exporter's root, per instance (its name percent-encoded): `builds/<folder>/` holding
`product.ttl`, `product.md`, `manifest.json` and any further form's output, and `current`, the pointer to the
folder of the current product.
"""

from __future__ import annotations

import os
import secrets
import shutil
import tempfile
import threading
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import quote

from byoo.step import ProcessRecord, TrajectoryEntry, TrialCopy
from byoo_surface.export import manifest, markdown, turtle
from byoo_surface.export.reading import Deliverable, ExportFault, Reading, take, whole_state
from byoo_surface.layer.identity import Claim
from byoo_surface.layer.refusals import Stop
from byoo_surface.layer.session import Surface
from byoo_surface.layer.store import Intent, Store, View

CURRENT = "current"
BUILDS = "builds"


@dataclass(frozen=True)
class Further:
    """A further form: its output's name, its media type, and the function from a reading to its bytes,
    run in the same build and listed in the same manifest."""

    name: str
    form: str
    make: Callable[[Reading], bytes]


@dataclass(frozen=True)
class Built:
    """A product built and made current: the instance, the version it states, and its folder."""

    instance: str
    version: str
    folder: Path


@dataclass(frozen=True)
class NotCurrent:
    """A build that failed: the previous product stands; `version` is the version that was to be built
    (None when it was not read), and `reason` says why."""

    instance: str
    version: str | None
    reason: str


def _write(path: Path, data: bytes) -> None:
    """Write a new file whole and flush it to the disk."""
    with open(path, "xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())


def _point(home: Path, target: Path) -> None:
    """Move `home`'s current pointer to `target` with one rename."""
    fresh = home / f".{CURRENT}-{secrets.token_hex(8)}"
    os.symlink(os.path.relpath(target, home), fresh)
    try:
        os.replace(fresh, home / CURRENT)
    except BaseException:
        fresh.unlink(missing_ok=True)
        raise


class Exporter:
    """Builds the products of a surface's instances under `root`, reading as the bound identity `claim`."""

    def __init__(
        self,
        surface: Surface,
        claim: Claim,
        root: Path | str,
        *,
        deliverable: Deliverable = whole_state,
        further: Sequence[Further] = (),
    ):
        self.surface = surface
        self.claim = claim
        self.root = Path(root)
        self.deliverable = deliverable
        self.further = tuple(further)
        self._outcomes: dict[str, Built | NotCurrent] = {}
        self._lock = threading.Lock()

    def home(self, instance: str) -> Path:
        return self.root / quote(instance, safe="")

    def current(self, instance: str) -> Path | None:
        """The folder of the instance's current product, or None when none was built."""
        pointer = self.home(instance) / CURRENT
        return pointer.resolve() if pointer.exists() else None

    def outcome(self, instance: str) -> Built | NotCurrent | None:
        """The outcome of the instance's latest build."""
        return self._outcomes.get(instance)

    def outputs(self, reading: Reading) -> dict[str, tuple[str, bytes]]:
        """Every output of the product of `reading`, rendered in memory: `{name: (form, bytes)}`."""
        out = {
            turtle.NAME: (turtle.FORM, turtle.render(reading)),
            markdown.NAME: (markdown.FORM, markdown.render(reading)),
        }
        for extra in self.further:
            if extra.name in out or extra.name == manifest.NAME:
                raise ExportFault(f"two outputs named {extra.name!r}")
            out[extra.name] = (extra.form, extra.make(reading))
        return out

    def build(self, instance: str, version: str | None = None) -> Built | NotCurrent:
        """Build the instance's product at its version now and make it current, or leave the previous one."""
        with self._lock:
            try:
                reading = take(self.surface.session(self.claim, instance), self.deliverable)
            except Stop as stopped:
                got = NotCurrent(instance, version, f"{stopped.error.kind}: {stopped.error.found}")
            except Exception as exc:  # noqa: BLE001 (a fault leaves the previous product, never raises)
                got = NotCurrent(instance, version, f"{type(exc).__name__}: {exc}")
            else:
                got = self._make(reading)
            self._outcomes[instance] = got
            return got

    def _make(self, reading: Reading) -> Built | NotCurrent:
        home = self.home(reading.instance)
        part: Path | None = None
        try:
            outputs = self.outputs(reading)
            blob = manifest.render(reading, outputs)
            builds = home / BUILDS
            builds.mkdir(parents=True, exist_ok=True)
            part = Path(tempfile.mkdtemp(prefix=f"{reading.version[:16]}-", dir=builds))
            for name, (_, data) in sorted(outputs.items()):
                _write(part / name, data)
            _write(part / manifest.NAME, blob)
            _point(home, part)
        except Exception as exc:  # noqa: BLE001 (a fault leaves the previous product, never raises)
            if part is not None:
                shutil.rmtree(part, ignore_errors=True)
            return NotCurrent(reading.instance, reading.version, f"{type(exc).__name__}: {exc}")
        for old in builds.iterdir():
            if old != part:
                shutil.rmtree(old, ignore_errors=True)
        return Built(reading.instance, reading.version, part)

    def after_landing(self, instance: str, version: str) -> Built | NotCurrent:
        """Rebuild after a write that made `version`; the product states the version it read, which is
        `version` or a later one."""
        return self.build(instance, version)


# ---- the store wrapper ---------------------------------------------------------------------------


class WatchedView:
    """A view of the wrapped store whose successful `replace()` is followed by the subscribers."""

    def __init__(self, owner: Watched, instance: str, inner: View):
        self._owner = owner
        self._instance = instance
        self._inner = inner

    @property
    def intent(self) -> Intent:
        return self._inner.intent

    @intent.setter
    def intent(self, value: Intent) -> None:
        self._inner.intent = value

    @property
    def written(self) -> str | None:
        return self._inner.written

    def version(self) -> str:
        return self._inner.version()

    def copy(self) -> TrialCopy:
        return self._inner.copy()

    def trajectory(self) -> tuple[TrajectoryEntry, ...]:
        return self._inner.trajectory()

    def process_records(self) -> tuple[ProcessRecord, ...]:
        return self._inner.process_records()

    def replace(
        self, copy: TrialCopy, records: Sequence[ProcessRecord], entry: TrajectoryEntry
    ) -> None:
        self._inner.replace(copy, records, entry)
        assert self._inner.written is not None
        self._owner.written(self._instance, self._inner.written)

    def __getattr__(self, name: str) -> Any:
        return getattr(self._inner, name)


class Watched:
    """A store whose writes are followed by the callables subscribed to it; otherwise the store it wraps."""

    def __init__(self, store: Store, subscribers: Iterable[Callable[[str, str], Any]] = ()):
        self.store = store
        self._subscribers = list(subscribers)

    def subscribe(self, subscriber: Callable[[str, str], Any]) -> None:
        """Call `subscriber(instance, version)` after every write that moves an instance's version."""
        self._subscribers.append(subscriber)

    def written(self, instance: str, version: str) -> None:
        for subscriber in self._subscribers:
            try:
                subscriber(instance, version)
            except Exception:  # noqa: BLE001, S112 (the write has committed; a subscriber keeps its own outcome)
                continue

    def open(self, instance: str) -> WatchedView:
        return WatchedView(self, instance, self.store.open(instance))

    def settings(self, instance: str) -> Mapping[str, Any] | None:
        return self.store.settings(instance)

    def history(self, instance: str):
        return self.store.history(instance)

    def keep_trial(self, instance: str, handle: str, kept: Mapping[str, Any]) -> None:
        self.store.keep_trial(instance, handle, kept)

    def kept_trial(self, instance: str, handle: str) -> Mapping[str, Any] | None:
        return self.store.kept_trial(instance, handle)

    def kept_trials(self, instance: str):
        return self.store.kept_trials(instance)

    def __getattr__(self, name: str) -> Any:
        return getattr(self.store, name)

"""Build a product and keep it current: the exporter, and the store wrapper it subscribes through.

**Whole.** `Exporter.build(instance)` reads the instance once (`reading.take`) and hands the reading to
`put`, which renders every output in memory, writes them and the manifest into a fresh folder under the
instance's `builds/`, and only then moves the instance's `current` pointer to that folder: a new symbolic
pointer is made beside it and renamed over the old one in one call (`os.replace`), never by removing the old
first. A fault anywhere before that rename removes the part-built folder and leaves `current`, and so the
previous product and its manifest, exactly as they were; the outcome is `NotCurrent`, with the reason, and the
next build makes the product current again.

**One builder at a time, never backwards.** The build, the swap and the clean-up hold an advisory lock on the
file `.lock` in the instance's folder (`fcntl.flock`), so two exporters on one root, in one process or in
several, never interleave there. A product is ordered by the length of the trajectory it states (the
manifest's `landings`): a reading shorter than the one `current` already holds does not move the pointer back,
and its outcome is `Superseded`. The clean-up keeps exactly the current build and the one before it, and never
removes the folder `current` names. A build asked for while the same exporter is already building in the same
thread (a deliverable that writes, say) fails at once with `Reentered`, rather than waiting on itself.
A build waits for another builder at most the exporter's `wait` (`WAIT` by default, generous), then ends
`Busy`, a `NotCurrent`: since a build runs inside the write that asked for it, a stuck builder would
otherwise hold up every landing on the instance; with no wait set (None) it waits for ever.

**Kept current.** `Watched` wraps a store (the layer's store protocol, which the `Surface` is handed): every
write through a view's write entries (`VIEW_WRITES`) that succeeds is followed, before it returns and so
before the operation does, by each callable subscribed to it, called with the instance and the version
written. An exporter subscribes its `after_landing`. A subscriber's fault never fails the write: the write has
already committed, and the exporter keeps the outcome (`outcome(instance)`). Every entry of the store protocol
is classified here as a read, a write or side data; an entry nobody classified is not forwarded
(`AttributeError`), so a write entry added to the protocol cannot land unseen. The wrapped store stays
reachable as `Watched.store`: a handle to it bypasses the exporter by design, as the operator's wiring.

Layout under the exporter's root, per instance (its name percent-encoded): `builds/<folder>/` holding
`product.ttl`, `product.md`, `manifest.json` and any further form's output; `current`, the pointer to the
folder of the current product; and `.lock`. On a file system without symbolic links every build ends
`NotCurrent`; the fallback would be a pointer file naming the folder, swapped the same way with `os.replace`.
"""

from __future__ import annotations

import fcntl
import json
import os
import secrets
import shutil
import tempfile
import threading
import time
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Self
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
LOCK = ".lock"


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


@dataclass(frozen=True)
class Superseded:
    """A build of a reading older than the product `current` already holds: the pointer was not moved."""

    instance: str
    version: str
    current: str


class Reentered(ExportFault):
    """A build asked for while the same exporter is building in the same thread."""


@dataclass(frozen=True)
class Busy(NotCurrent):
    """A build that gave up waiting for another builder (a stuck one, say) after the exporter's `wait`: the
    previous product stands, as for any build that did not finish."""


class _Waited(ExportFault):
    """The lock was not had within the wait."""


WAIT = 600.0
"""How long, in seconds, a build waits for another builder by default: generous, since the landing that
asked for the build waits with it."""


def _write(path: Path, data: bytes) -> None:
    """Write a new file whole and flush it to the disk."""
    with open(path, "xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())


_swap = os.replace
"""The one call that moves the pointer, putting the new one in place of the old."""


def _point(home: Path, target: Path) -> None:
    """Move `home`'s current pointer to `target` with one rename."""
    fresh = home / f".{CURRENT}-{secrets.token_hex(8)}"
    os.symlink(os.path.relpath(target, home), fresh)
    try:
        _swap(fresh, home / CURRENT)
    except BaseException:
        fresh.unlink(missing_ok=True)
        raise


class _Held:
    """The advisory lock on an instance's folder, held for one build, swap and clean-up."""

    def __init__(self, home: Path, wait: float | None):
        self.path = home / LOCK
        self.wait = wait

    def __enter__(self) -> Self:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._file = open(self.path, "a")
        deadline = None if self.wait is None else time.monotonic() + self.wait
        while True:
            try:
                fcntl.flock(self._file, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return self
            except BlockingIOError:
                if deadline is not None and time.monotonic() >= deadline:
                    self._file.close()
                    raise _Waited(f"another builder held the lock for over {self.wait} s") from None
                time.sleep(0.02)

    def __exit__(self, *exc: object) -> None:
        fcntl.flock(self._file, fcntl.LOCK_UN)
        self._file.close()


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
        wait: float | None = WAIT,
    ):
        self.surface = surface
        self.claim = claim
        self.root = Path(root)
        self.deliverable = deliverable
        self.further = tuple(further)
        self.wait = wait
        self._outcomes: dict[str, Built | NotCurrent | Superseded] = {}
        self._lock = threading.Lock()
        self._building: int | None = None

    def home(self, instance: str) -> Path:
        return self.root / quote(instance, safe="")

    def current(self, instance: str) -> Path | None:
        """The folder of the instance's current product, or None when none was built."""
        pointer = self.home(instance) / CURRENT
        return pointer.resolve() if pointer.exists() else None

    def outcome(self, instance: str) -> Built | NotCurrent | Superseded | None:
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

    def build(self, instance: str, version: str | None = None) -> Built | NotCurrent | Superseded:
        """Build the instance's product at its version now and make it current, or leave the previous one.

        Raises `Reentered` when asked for while this exporter is building in the same thread."""
        me = threading.get_ident()
        if self._building == me:
            raise Reentered(
                f"a build of {instance!r} was asked for during a build in the same thread"
            )
        if not self._lock.acquire(timeout=-1 if self.wait is None else self.wait):
            got = Busy(instance, version, f"this exporter stayed busy for over {self.wait} s")
            self._outcomes[instance] = got
            return got
        try:
            self._building = me
            try:
                try:
                    reading = take(self.surface.session(self.claim, instance), self.deliverable)
                except Stop as stopped:
                    got = NotCurrent(
                        instance, version, f"{stopped.error.kind}: {stopped.error.found}"
                    )
                except Exception as exc:  # noqa: BLE001 (a fault leaves the previous product)
                    got = NotCurrent(instance, version, f"{type(exc).__name__}: {exc}")
                else:
                    got = self._put(reading)
            finally:
                self._building = None
            self._outcomes[instance] = got
            return got
        finally:
            self._lock.release()

    def put(self, reading: Reading) -> Built | NotCurrent | Superseded:
        """Make the product of `reading` current, unless `current` already holds a later one."""
        with self._lock:
            got = self._put(reading)
            self._outcomes[reading.instance] = got
            return got

    def _put(self, reading: Reading) -> Built | NotCurrent | Superseded:
        home = self.home(reading.instance)
        part: Path | None = None
        try:
            outputs = self.outputs(reading)
            blob = manifest.render(reading, outputs)
            with _Held(home, self.wait):
                held = self._held(home)
                if held is not None and held[0] > len(reading.entries):
                    return Superseded(reading.instance, reading.version, held[1])
                builds = home / BUILDS
                builds.mkdir(parents=True, exist_ok=True)
                before = self.current(reading.instance)
                part = Path(tempfile.mkdtemp(prefix=f"{reading.version[:16]}-", dir=builds))
                for name, (_, data) in sorted(outputs.items()):
                    _write(part / name, data)
                _write(part / manifest.NAME, blob)
                _point(home, part)
                keep = {part, before}
                for old in builds.iterdir():
                    if old not in keep:
                        shutil.rmtree(old, ignore_errors=True)
        except _Waited as waited:
            return Busy(reading.instance, reading.version, str(waited))
        except Exception as exc:  # noqa: BLE001 (a fault leaves the previous product, never raises)
            if part is not None and self.current(reading.instance) != part:
                shutil.rmtree(part, ignore_errors=True)
            return NotCurrent(reading.instance, reading.version, f"{type(exc).__name__}: {exc}")
        return Built(reading.instance, reading.version, part)

    @staticmethod
    def _held(home: Path) -> tuple[int, str] | None:
        """The trajectory length and version the current product states, if any can be read."""
        pointer = home / CURRENT
        try:
            got = json.loads((pointer.resolve() / manifest.NAME).read_text())
            return int(got["landings"]), str(got["version"])
        except (OSError, ValueError, KeyError, TypeError):
            return None

    def after_landing(self, instance: str, version: str) -> Built | NotCurrent | Superseded:
        """Rebuild after a write that made `version`; the product states the version it read, which is
        `version` or a later one."""
        return self.build(instance, version)


# ---- the store wrapper ---------------------------------------------------------------------------

STORE_READS = frozenset({"settings", "history", "kept_trial", "kept_trials"})
"""The store's entries that read; forwarded as they are."""
STORE_SIDE = frozenset({"keep_trial"})
"""The store's entries that write side data, which is not state and never moves the version; forwarded."""
VIEW_READS = frozenset({"version", "copy", "trajectory", "process_records"})
"""A view's entries that read; forwarded as they are."""
VIEW_WRITES = frozenset({"replace", "replace_whole"})
"""A view's write entries (the one-act write, and the whole-set write the protocol is to gain): each that
succeeds is followed by the subscribers."""
VIEW_ATTRIBUTES = frozenset({"intent", "written"})
"""A view's attributes: the operation's intent (read and set) and the version last written."""


class WatchedView:
    """A view of the wrapped store whose successful writes are followed by the subscribers."""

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
        self._heard()

    def _heard(self) -> None:
        assert self._inner.written is not None
        self._owner.written(self._instance, self._inner.written)

    def __getattr__(self, name: str) -> Any:
        if name in VIEW_WRITES:
            write = getattr(self._inner, name)

            def then_heard(*args: Any, **kwargs: Any) -> Any:
                got = write(*args, **kwargs)
                self._heard()
                return got

            return then_heard
        if name in VIEW_READS:
            return getattr(self._inner, name)
        raise AttributeError(f"{name!r} is not an entry of the view this wrapper knows")


class Watched:
    """A store whose writes are followed by the callables subscribed to it; otherwise the store it wraps,
    for the entries classified above and no other."""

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
        if name in STORE_READS | STORE_SIDE:
            return getattr(self.store, name)
        raise AttributeError(f"{name!r} is not an entry of the store this wrapper knows")

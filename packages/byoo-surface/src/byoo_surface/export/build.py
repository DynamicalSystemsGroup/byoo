"""Build a product and keep it current: the exporter, an observer of the layer's after-write hook.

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

**Kept current.** `Exporter.attach(surface)` registers the exporter's `observer` with the layer's one
after-write hook (`Surface.observe`): when the outermost operation of a session that wrote returns, the
observer is called once per version written, with that session and the version, on every write path and over
every store, with no store wrapped. It checks that the version is one the instance's history holds, reads the
instance through the layer with that session (the version itself, or a later one if the instance has moved
on, which the product then states), and builds. It answers None when the product is current, and otherwise
the layer's `NotCurrent` (observer `OBSERVER`, the reason, and the exporter's own outcome as the detail: a
failed build, `Superseded`, `Busy`, or `Reentered`), which the operation's result carries in `not_current`.
The write is never undone.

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
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Self
from urllib.parse import quote

from byoo.bounded import bound_fields
from byoo_surface import forms
from byoo_surface.export import manifest, markdown, turtle
from byoo_surface.export import product as shown
from byoo_surface.export.reading import Deliverable, ExportFault, Reading, take, whole_state
from byoo_surface.layer import refusals
from byoo_surface.layer.identity import Claim
from byoo_surface.layer.refusals import BUSY, RAISED, Stop, stop
from byoo_surface.layer.session import Session, Surface

OBSERVER = "export"
"""The name the exporter reports under, as an after-write observer."""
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

    def __post_init__(self) -> None:
        """Its texts are plain texts of at most `TEXT_BOUND` characters (one printable line each)."""
        bound_fields(self, "instance", "version", "reason")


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
        claim: Claim | None,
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
        """Build the instance's product at its version now, reading as the exporter's own identity, and make
        it current, or leave the previous one.

        Raises `Reentered` when asked for while this exporter is building in the same thread."""
        try:
            session = self.surface.session(self.claim, instance)
        except Stop as stopped:
            got = NotCurrent(
                instance, version, forms.bounded(f"{stopped.error.kind}: {stopped.error.found}")
            )
            self._outcomes[instance] = got
            return got
        return self._build(session, version)

    def attach(self, surface: Surface) -> Callable[[Session, str], refusals.NotCurrent | None]:
        """Register this exporter with `surface`'s after-write hook, and offer it to the layer's `export` and
        `product` operations (`surface.products`); the observer registered."""
        surface.products = self
        return surface.observe(self.observer)

    def export(self, session: Session) -> shown.Product:
        """Build the session's instance now, reading as the session's own identity (the layer's `export`),
        and say what the product is. A build that did not finish is a surface error naming why: the previous
        product stands. A reading older than the product already held leaves that product, which is stated."""
        got = self._build(session, None)
        if isinstance(got, Busy):
            raise stop(BUSY, got.reason, self._where(session), self._required())
        if isinstance(got, NotCurrent):
            raise stop(RAISED, got.reason, self._where(session), self._required())
        return self.product(session, rebuilt=isinstance(got, Built))

    def product(self, session: Session, *, rebuilt: bool = False) -> shown.Product:
        """The instance's current product: the folder, the files and the manifest (the layer's `product`)."""
        return shown.read(session.instance, self.root, self.home(session.instance), rebuilt=rebuilt)

    @staticmethod
    def _where(session: Session) -> str:
        return f"the product of instance {forms.shown(session.instance, forms.NAME_SHOWN)}"

    def _required(self) -> str:
        return (
            f"a product folder this user can write: {forms.shown(str(self.root), forms.NAME_SHOWN)}"
        )

    def observer(self, session: Session, version: str) -> refusals.NotCurrent | None:
        """After a write of `version` in `session`: build, and answer None when the product is current, or
        the layer's `NotCurrent` with the reason and the exporter's outcome as its detail."""
        try:
            written = {a.version for a in session.surface.store.history(session.instance)}
            if version not in written:
                got: Built | NotCurrent | Superseded = NotCurrent(
                    session.instance,
                    version,
                    f"version {forms.shown(version, forms.NAME_SHOWN)} is not in the history of "
                    f"instance {forms.shown(session.instance, forms.NAME_SHOWN)}",
                )
                self._outcomes[session.instance] = got
            else:
                got = self._build(session, version)
        except Exception as exc:  # noqa: BLE001 (Reentered, or anything else: reported, never raised)
            return refusals.NotCurrent(
                version, OBSERVER, forms.bounded(f"{type(exc).__name__}: {exc}"), exc
            )
        if isinstance(got, Built):
            return None
        if isinstance(got, Superseded):
            why = f"superseded: the product already states the later version {got.current}"
        else:
            why = got.reason
        return refusals.NotCurrent(version, OBSERVER, why, got)

    def _build(self, session: Session, version: str | None) -> Built | NotCurrent | Superseded:
        instance = session.instance
        me = threading.get_ident()
        if self._building == me:
            raise Reentered(
                f"a build of {forms.shown(instance, forms.NAME_SHOWN)} was asked for during a build in "
                "the same thread"
            )
        if not self._lock.acquire(timeout=-1 if self.wait is None else self.wait):
            got = Busy(instance, version, f"this exporter stayed busy for over {self.wait} s")
            self._outcomes[instance] = got
            return got
        try:
            self._building = me
            try:
                try:
                    reading = take(session, self.deliverable)
                except Stop as stopped:
                    got = NotCurrent(
                        instance,
                        version,
                        forms.bounded(f"{stopped.error.kind}: {stopped.error.found}"),
                    )
                except Exception as exc:  # noqa: BLE001 (a fault leaves the previous product)
                    got = NotCurrent(
                        instance, version, forms.bounded(f"{type(exc).__name__}: {exc}")
                    )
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

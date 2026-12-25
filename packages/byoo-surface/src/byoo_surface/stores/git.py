"""The git store (TS-F2 B): the layer's store protocol over one bare git repository per instance.

**The repository.** One bare repository per instance under the store's root (bare, so no working tree is
shared between writers). The version ref is `refs/heads/state`; the **version** is the commit id it points
at, which changes with every act, never repeats (every commit names its parent) and is the same for every
writer. An instance never written is at the zero id. Each commit's tree holds:

    form/      X_D in the pairing's own form: the `form` part of the installed pairing named by the
               commit's own settings (the surface hands the store its registry's forms, `use_forms`);
               the store's fallback codec (the generic one, one canonical JSON file per record, unless
               another is given) for a pairing that declares none
    stage      the stage, as text (empty for a stageless process)
    records/   X_P and the trajectory: the base's records store, one Turtle file per record named by its id,
               written by the base's own mapping (`RecordsTrialPort`), so a checkout of it is a valid
               `RecordStore` directory
    instance   the instance's settings (its installed pairing and pairing version), as canonical JSON

Other paths a tree holds (written by later acts beside the state) are carried from commit to commit.

**A landing commit, built off any working directory.** `replace(copy, records, entry)` builds the new commit
from the pinned commit and nothing else: the records the landing appends are made by the base's mapping
into a scratch directory private to the call, over the records parsed from the pinned tree; X_D and the
stage are written by the codec; the blobs are written with `git hash-object`, the trees level by level with
`git mktree` (the pinned tree's unchanged subtrees reused), the commit with `git commit-tree`. Nothing in
`records/` is ever removed or changed. Then one ref transaction (`git update-ref --stdin`) moves the version
ref from the pinned commit to the new one, the surface's own last-written ref with it, and creates a
snapshot's tag when the view's intent names one (an intent's `tag` attribute). Git locks every ref of the transaction and aborts it whole
if one has moved or is locked by another writer ("File exists"): then `replace` raises `VersionMoved` and
nothing has changed but unreachable objects. Of two writers from one version, exactly one lands.

**The view** is pinned at its first read (`version`, `copy`, `trajectory` or `process_records`) and reads
everything at the pinned commit. At that first read it also asks `outside` whether the stored content was
changed outside the surface; if so, the read is refused with that report (`surface:outside-change`), unless
the view's intent accepts the change (an admission of it through MX-8, `outside.Accept`).

**Side data, never state.** Kept trials are blobs under `refs/byoo/trials/<handle>`; the surface's last
written version is `refs/byoo/written`; each snapshot taken is also noted under `refs/byoo/taken/<name>`.
None is reachable from the version ref, so none moves the version.

**Local form.** Given a `checkout` directory, the store keeps there a copy of each instance's state files
(`form/` and `stage`) as of the version it last saw, for a person to read; an edit to those files is a
change made outside the surface (`outside`).

Git is run as the `git` program with no user configuration read (`GIT_CONFIG_GLOBAL` is the null device,
the system file is skipped) and with the author and committer given explicitly: the author is the acting
identity, the committer the service.
"""

from __future__ import annotations

import copy as _copy
import dataclasses
import hashlib
import json
import math
import os
import re
import shutil
import signal
import subprocess
import tempfile
import threading
import time
from collections import OrderedDict
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from byoo.records import Declaration, Record, RecordStore, from_turtle
from byoo.step import STEP_KINDS, ProcessRecord, RecordsTrialPort, TrajectoryEntry, TrialCopy
from byoo_surface import forms
from byoo_surface.forms import NAME_SHOWN, shown
from byoo_surface.layer.refusals import (
    BAD_ARGUMENTS,
    BUSY,
    NOT_IN_STATE_SPACE,
    RAISED,
    SNAPSHOT_EXISTS,
    Stop,
    stop,
)
from byoo_surface.layer.session import ENTRY
from byoo_surface.layer.store import (
    CALL_VALUES,
    CALL_VALUES_MAX,
    GIT_TIMEOUT,
    GIT_TIMEOUT_MAX,
    LOCK_WAIT,
    LOCK_WAIT_MAX,
    Act,
    Form,
    Intent,
    VersionMoved,
    call_values_problem,
    git_timeout_problem,
    lock_wait_problem,
)

FORM_CLASH = "surface:form-clash"
"""The store's refusal of a surface that names a pairing in a form other than the one the store holds."""

ZERO = "0" * 40
"""The version of an instance never written: the id git gives a ref that does not exist."""

STATE_REF = "refs/heads/state"
WRITTEN_REF = "refs/byoo/written"
CHECKOUT_REF = "refs/byoo/checkout"
TRIALS_REF = "refs/byoo/trials/"
SNAPSHOT_REF = "refs/tags/snapshot/"
TAKEN_REF = "refs/byoo/taken/"

FORM = "form"
STAGE = "stage"
RECORDS = "records"
SETTINGS = "instance"
SUFFIX = ".ttl"

LOCK_POLL = 0.025
"""Seconds a reader waits between two looks at a ref lock that is held."""

OUTSIDE = "outside"
"""The action of an act in the history that the surface did not make."""

SERVICE = "byoo surface"
MAIL = "surface.invalid"

_HANDLE = re.compile(r"[A-Za-z0-9_-]{1,128}")
_ENCODED = "=json:"


SNAPSHOT_TAKEN = SNAPSHOT_EXISTS
"""The surface's one error for a snapshot name already taken (`surface:snapshot-exists`), which the store
also raises from its write entry for a name clashing with a taken one as a folder of it or a name it is a
folder of (`a` and `a/b`)."""


class GitFailure(RuntimeError):
    """The git program failed for a reason other than a moved or locked ref."""


class GitMissing(GitFailure):
    """The `git` program could not be run: it is not installed, or not on the path."""


# ---- the codec of X_D -------------------------------------------------------------------------------


def canonical(value: Any) -> str:
    """`value` as canonical JSON text (keys sorted, ASCII): the settings, the generic codec, the history."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


class JsonForm:
    """The generic codec: one canonical JSON file per record, named by a hash of the record's name, in a
    folder named by the hash's first two digits (so a landing rebuilds one small folder, not one holding
    every record)."""

    @staticmethod
    def path(name: str) -> str:
        digest = hashlib.sha256(name.encode()).hexdigest()[:32]
        return f"{digest[:2]}/{digest}.json"

    def write(self, records: Mapping[str, Mapping[str, Any]]) -> dict[str, bytes]:
        return {
            self.path(name): canonical({"name": name, "record": rec}).encode()
            for name, rec in records.items()
        }

    def read(self, files: Mapping[str, bytes]) -> dict[str, dict[str, Any]]:
        out = {}
        for blob in files.values():
            got = json.loads(blob)
            out[got["name"]] = got["record"]
        return out


# ---- process records as the records store holds them -------------------------------------------------


def put(content: Any) -> Any:
    """An attachment's content as the records store is given it: as it is, for the base's records port keeps a
    content of any kind it takes, typed (`byoo.step.records_port`). A text that begins with the mark of the
    stores written before typed content (`=json:`) is given marked, its JSON a JSON string, so `got` reads it
    back as that text; no content (None), which the records port keeps as no field, is given as the mark's
    `null`."""
    if (
        content is None
    ):  # no content is no field to the records port: kept as the mark's JSON `null`
        return _ENCODED + "null"
    if isinstance(content, str) and str.startswith(content, _ENCODED):
        return _ENCODED + json.dumps(str.__str__(content), ensure_ascii=True)
    return content


def got(content: Any) -> Any:
    """A content as it was given: a text marked `=json:` (by a store written before typed content, or by
    `put` for a text that begins with the mark) read back from its JSON."""
    if isinstance(content, str) and content.startswith(_ENCODED):
        return json.loads(content[len(_ENCODED) :])
    return content


class _Over(RecordStore):
    """A records store whose held records are given (parsed from a pinned tree); what is appended is
    written to `directory`, a scratch directory private to one call."""

    def __init__(self, directory: Path, held: tuple[Record, ...]):
        super().__init__(directory, Declaration(kinds=STEP_KINDS))
        self._given = held

    def records(self) -> tuple[Record, ...]:
        return tuple(sorted((*self._given, *super().records()), key=lambda r: (r["at"], r.id)))


# ---- git ---------------------------------------------------------------------------------------------


def _environment() -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(
        GIT_CONFIG_NOSYSTEM="1",
        GIT_CONFIG_GLOBAL=os.devnull,
        GIT_TERMINAL_PROMPT="0",
        LC_ALL="C",
    )
    return env


OUTPUT_CAP = 256 * 1024 * 1024
"""The most bytes a git process may write to its standard output before it is stopped: 16 times the default
`file_bytes` (one read of the state is one `cat-file` over all its files); a store with a larger `file_bytes`
allows twice that."""
ERROR_CAP = 1024 * 1024
"""The most bytes a git process may write to its standard error before it is stopped."""
STOP_GRACE = 2.0
"""Seconds a git process asked to end is given to remove its ref locks before it is killed."""
ASK, FORCE = signal.SIGTERM, signal.SIGKILL
WATCH = 0.02
"""Seconds between two looks at a running git process (its output size and its limit)."""
ARG_ELEMENT = 4096
ARG_TOGETHER = 16 * 1024
"""The most bytes one argument of a git process may hold, and the most all its arguments together. Linux refuses a
process one of whose arguments (or environment strings) is over 128 KiB, macOS takes far more, so the store holds
itself to a small bound on both: an argument is a fixed word, a ref or an object name, and any text of a caller's
goes on the standard input."""
IDENTITY_BYTES = 1024
"""The most bytes of one identity string (an author's name, a date, the service's name) the store puts in the
environment of `git commit-tree`, which takes them from nowhere else."""
REFLOG_BYTES = 256
"""The most bytes of an action's name the store puts in a reference log entry (`update-ref -m`, an argument); the
commit's own message holds the name whole."""


BLOB_CACHE_COUNT = 4096
BLOB_CACHE_BYTES = 64 * 1024 * 1024
RECORD_CACHE_COUNT = 4096
RECORD_CACHE_BYTES = 16 * 1024 * 1024
"""The most blobs, and the most blob bytes, the store keeps in memory, and the most parsed records and the most
bytes of the text they were parsed from (a record's size in memory is a few times its text, so its cap is a
quarter of the blobs'). A hosted store a group keeps for months reads far more than this; an entry the cap
evicts is read from the repository again (a blob never changes). A state file is at most `file_bytes` (4 MiB
by default), so a state's files fit well inside the blob cap."""


class _Lru:
    """Values by key, the least recently used dropped past `count` entries or `size` bytes held (a value
    over `size` is not kept). The owner's lock guards every call."""

    def __init__(self, count: int, size: int):
        self.count, self.size, self.held = count, size, 0
        self._items: OrderedDict[str, tuple[Any, int]] = OrderedDict()

    def __len__(self) -> int:
        return len(self._items)

    def get(self, key: str, default: Any = None) -> Any:
        if key not in self._items:
            return default
        self._items.move_to_end(key)
        return self._items[key][0]

    def put(self, key: str, value: Any, size: int) -> None:
        if key in self._items:
            self.held -= self._items.pop(key)[1]
        if size > self.size:
            return
        self._items[key] = (value, size)
        self.held += size
        while len(self._items) > self.count or self.held > self.size:
            self.held -= self._items.popitem(last=False)[1][1]


def _group_of(proc: subprocess.Popen[bytes]) -> int | None:
    """The process group the child leads (it runs in a session of its own), or None when it is not its own
    group's leader or the group is this process's own: that group is never signalled."""
    try:
        if os.getpgid(proc.pid) == proc.pid != os.getpgid(0):
            return proc.pid
    except OSError:
        pass
    return None


def _send(proc: subprocess.Popen[bytes], group: int | None, sig: signal.Signals) -> None:
    """Signal the child's own group (the git process and everything it started, a hook included), or the
    child alone where it has none; a process that is already gone is passed over."""
    try:
        if group is not None:
            os.killpg(group, sig)
        else:
            proc.send_signal(sig)
    except (ProcessLookupError, PermissionError):
        pass


def _stop(proc: subprocess.Popen[bytes], group: int | None) -> None:
    """Ask the process to end (so git removes the ref locks it holds), kill it after `STOP_GRACE`, and kill
    whatever of its group is left."""
    _send(proc, group, ASK)
    try:
        proc.wait(timeout=STOP_GRACE)
    except subprocess.TimeoutExpired:
        _send(proc, group, FORCE)
        proc.wait()
    if group is not None:
        _send(proc, group, FORCE)


def _limited(
    args: Sequence[str],
    *,
    timeout: float,
    cap: int = OUTPUT_CAP,
    input: bytes | None = None,
    env: Mapping[str, str] | None = None,
) -> subprocess.CompletedProcess[bytes]:
    """Run `args`, its output kept, in a session of its own. A process still running after `timeout` seconds,
    or one that writes more than `cap` bytes to its standard output (`ERROR_CAP` to its standard error), is
    stopped (see `_stop`) and refused on one line naming the command; a process that has ended by then
    is a success. The output goes to files, so the memory held stays small until the process ends in time."""
    with (
        tempfile.TemporaryFile() as out,
        tempfile.TemporaryFile() as err,
        tempfile.TemporaryFile() as feed,
    ):
        if input is not None:
            feed.write(input)
            feed.seek(0)
        with subprocess.Popen(
            args,
            stdin=None if input is None else feed,
            stdout=out,
            stderr=err,
            env=env,
            start_new_session=True,
        ) as proc:
            group = _group_of(proc)
            deadline = time.monotonic() + timeout
            try:
                why = None
                while why is None:
                    left = deadline - time.monotonic()
                    try:
                        proc.wait(timeout=max(0.0, min(WATCH, left)))
                        break
                    except subprocess.TimeoutExpired:
                        pass
                    if (
                        os.fstat(out.fileno()).st_size > cap
                        or os.fstat(err.fileno()).st_size > ERROR_CAP
                    ):
                        why = "output"
                    elif left <= 0:
                        why = "time"
                if why is not None:
                    running = proc.poll() is None
                    if running:
                        _stop(proc, group)
                    if why == "output" or (running and proc.returncode != 0):
                        raise _flooded(args, cap) if why == "output" else _hung(args, timeout)
            except BaseException:
                _send(proc, group, FORCE)
                raise
            if os.fstat(out.fileno()).st_size > cap or os.fstat(err.fileno()).st_size > ERROR_CAP:
                raise _flooded(args, cap)
        out.seek(0)
        err.seek(0)
        return subprocess.CompletedProcess(args, proc.returncode, out.read(), err.read())


def _flooded(args: Sequence[str], cap: int) -> Stop:
    """The refusal of a git process that wrote more than it may."""
    rest = [str.__str__(a) for a in args[1:]]  # plain texts: no method of an argument runs
    command = forms.bounded(
        "git " + next((a for a in rest if not a.startswith("-")), "".join(rest[:1]))
    )
    return stop(
        RAISED,
        forms.bounded(
            f"`{command}` wrote output over the limit of {cap} bytes (standard error: {ERROR_CAP}) and was stopped"
        ),
        "the git store's repository",
        "a git command whose output is within the limit",
        detail={"command": command, "output_limit": cap},
    )


def _hung(args: Sequence[str], timeout: float) -> Stop:
    """The refusal of a git process that outlived `timeout` seconds."""
    rest = [str.__str__(a) for a in args[1:]]  # plain texts: no method of an argument runs
    name = next((a for a in rest if not a.startswith("-")), rest[0] if rest else "")
    command = forms.bounded(f"git {name}")
    return stop(
        RAISED,
        forms.bounded(
            f"`{command}` ran longer than the store setting `git_timeout` of {timeout:g} seconds "
            "and was stopped"
        ),
        "the git store's repository",
        f"a git command that ends within the store setting `git_timeout` (up to {GIT_TIMEOUT_MAX} seconds)",
        detail={"command": command, "git_timeout": timeout},
    )


_PROGRAM: list[str] = []


def program(timeout: float = GIT_TIMEOUT) -> str:
    """The `git` program: the binary in git's own exec path when there is one (it skips a launcher
    such as macOS's `/usr/bin/git`, which costs tens of milliseconds a call), else `git` from the path.

    Near-equivalent mutant: dropping this handler survives, since `Repository.raw` raises GitMissing
    for the same missing program a moment later."""
    if not _PROGRAM:
        found = "git"
        try:
            done = _limited(["git", "--exec-path"], timeout=timeout, env=_environment())
        except FileNotFoundError:
            raise GitMissing("the git program is not found on the path") from None
        candidate = Path(done.stdout.decode(errors="replace").strip()) / "git"
        if done.returncode == 0 and candidate.is_file() and os.access(candidate, os.X_OK):
            found = str(candidate)
        _PROGRAM.append(found)
    return _PROGRAM[0]


def blob_id(content: bytes) -> str:
    """The id git gives a blob (sha1 object format)."""
    return hashlib.sha1(b"blob %d\0" % len(content) + content, usedforsecurity=False).hexdigest()


class Repository:
    """One bare repository, driven by the `git` program."""

    def __init__(self, path: Path, timeout: float = GIT_TIMEOUT, cap: int | None = None):
        self.path = path
        self.cap = OUTPUT_CAP if cap is None else cap
        """The most bytes a git process of this repository may write to its standard output."""
        self.timeout = timeout
        """Seconds each git process of this repository may run (the store setting `git_timeout`)."""
        self._env = _environment()

    def raw(
        self, *args: str, input: bytes | None = None, env: Mapping[str, str] | None = None
    ) -> subprocess.CompletedProcess[bytes]:
        _carriable(args)
        try:
            return _limited(
                [program(self.timeout), f"--git-dir={self.path}", *args],
                timeout=self.timeout,
                cap=self.cap,
                input=input,
                env={**self._env, **(env or {})},
            )
        except FileNotFoundError:
            raise GitMissing(f"the git program {program()!r} cannot be run") from None

    def run(
        self,
        *args: str,
        input: str | bytes | None = None,
        env: Mapping[str, str] | None = None,
        check: bool = True,
    ) -> subprocess.CompletedProcess[str]:
        data = input.encode() if isinstance(input, str) else input
        done = self.raw(*args, input=data, env=env)
        out = subprocess.CompletedProcess(
            done.args,
            done.returncode,
            done.stdout.decode("utf-8", "replace"),
            done.stderr.decode("utf-8", "replace"),
        )
        if check and done.returncode != 0:
            raise GitFailure(
                forms.bounded(f"git {args[0]} failed ({done.returncode}): {out.stderr.strip()}")
            )
        return out

    @classmethod
    def ensure(cls, path: Path, timeout: float = GIT_TIMEOUT, cap: int | None = None) -> Repository:
        """The repository at `path`, made (bare, sha1, no automatic collection) if there is none."""
        if not (path / "HEAD").exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            fresh = Path(tempfile.mkdtemp(prefix=".new-", dir=path.parent))
            env = _environment()
            for args in (
                ["init", "--bare", "-q", "--object-format=sha1", str(fresh)],
                [f"--git-dir={fresh}", "config", "gc.auto", "0"],
                [f"--git-dir={fresh}", "config", "core.logAllRefUpdates", "always"],
                [f"--git-dir={fresh}", "symbolic-ref", "HEAD", STATE_REF],
            ):
                try:
                    done = _limited([program(timeout), *args], timeout=timeout, env=env)
                    if done.returncode != 0:
                        raise subprocess.CalledProcessError(
                            done.returncode, done.args, done.stdout, done.stderr
                        )
                except FileNotFoundError:
                    shutil.rmtree(fresh, ignore_errors=True)
                    raise GitMissing(f"the git program {program()!r} cannot be run") from None
                except Stop:  # a command outlived its limit: no half-made repository is left
                    shutil.rmtree(fresh, ignore_errors=True)
                    raise
            try:
                os.rename(fresh, path)
            except OSError:
                shutil.rmtree(fresh, ignore_errors=True)
        return cls(path, timeout, cap)

    def refs(self, *patterns: str) -> dict[str, str]:
        out = self.run("for-each-ref", "--format=%(refname) %(objectname)", *patterns).stdout
        return dict(line.split(" ", 1) for line in out.splitlines() if line)

    def listing(self, commit: str) -> dict[str, tuple[str, str, str]]:
        """Every entry of the commit's tree, trees included: path -> (mode, type, id)."""
        out = self.raw("ls-tree", "-r", "-t", "-z", "--full-tree", commit)
        if out.returncode != 0:
            raise GitFailure(
                forms.bounded(f"git ls-tree failed: {out.stderr.decode(errors='replace').strip()}")
            )
        found = {}
        for item in out.stdout.split(b"\0"):
            if not item:
                continue
            meta, path = item.split(b"\t", 1)
            mode, kind, oid = meta.decode().split()
            found[path.decode()] = (mode, kind, oid)
        return found

    def blobs(self, oids: Iterable[str]) -> dict[str, bytes]:
        unique = list(dict.fromkeys(oids))
        if not unique:
            return {}
        out = self.raw("cat-file", "--batch", input=("\n".join(unique) + "\n").encode())
        if out.returncode != 0:
            raise GitFailure(
                forms.bounded(f"git cat-file failed: {out.stderr.decode(errors='replace').strip()}")
            )
        data, pos, found = out.stdout, 0, {}
        for oid in unique:
            nl = data.index(b"\n", pos)
            header = data[pos:nl].decode().split()
            if len(header) < 3 or header[1] == "missing":
                raise GitFailure(forms.bounded(f"object {oid} is missing"))
            size = int(header[2])
            found[oid] = data[nl + 1 : nl + 1 + size]
            pos = nl + 1 + size + 1
        return found

    def write_blobs(self, contents: Sequence[bytes], scratch: Path) -> list[str]:
        if not contents:
            return []
        paths = []
        for i, content in enumerate(contents):
            p = scratch / f"blob-{i}"
            p.write_bytes(content)
            paths.append(str(p))
        out = self.run("hash-object", "-w", "--stdin-paths", input="\n".join(paths) + "\n")
        return out.stdout.split()

    def make_tree(self, entries: Sequence[tuple[str, str, str, str]]) -> str:
        body = b"".join(
            f"{mode} {kind} {oid}\t{name}".encode() + b"\0" for mode, kind, oid, name in entries
        )
        # Every entry names an object this store has just written or read from the pinned tree, so git's
        # per-entry existence check (one object lookup each) is skipped.
        return self.run("mktree", "-z", "--missing", input=body).stdout.strip()


# ---- what a commit holds -----------------------------------------------------------------------------


class Tree:
    """What one commit of an instance holds, read lazily and kept (a commit never changes)."""

    def __init__(self, store: GitStore, repo: Repository, commit: str):
        self.commit = commit
        self._store = store
        self._repo = repo
        self.listing = {} if commit == ZERO else repo.listing(commit)
        self._copy: TrialCopy | None = None
        self._records: tuple[Record, ...] | None = None
        self._problems: tuple[tuple[str, str], ...] = ()
        self._port: RecordsTrialPort | None = None
        self._settings: tuple[Mapping[str, Any] | None] | None = None

    def blobs(self, prefix: str) -> dict[str, str]:
        """path -> blob id, for the blobs under `prefix` (a directory) or at it (a file)."""
        return {
            p: oid
            for p, (_, kind, oid) in self.listing.items()
            if kind == "blob" and (p == prefix or p.startswith(prefix + "/"))
        }

    def state_files(self) -> dict[str, bytes]:
        """The files of the state (`form/...` and `stage`), as bytes."""
        wanted = {**self.blobs(FORM), **self.blobs(STAGE)}
        found = self._store._contents(self._repo, wanted.values())
        return {p: found[oid] for p, oid in wanted.items()}

    def copy(self) -> TrialCopy:
        if self._copy is None:
            files = self.state_files()
            form = {p[len(FORM) + 1 :]: b for p, b in files.items() if p.startswith(FORM + "/")}
            stage = files.get(STAGE, b"").decode()
            self._copy = TrialCopy(
                stage, self._store.read_form(self._store.form_for(self.settings()), form)
            )
        return TrialCopy(self._copy.stage, _copy.deepcopy(self._copy.records))

    def settings(self) -> Mapping[str, Any] | None:
        if self._settings is None:
            oid = self.blobs(SETTINGS).get(SETTINGS)
            self._settings = (None,) if oid is None else (json.loads(self._repo.blobs([oid])[oid]),)
        return _copy.deepcopy(self._settings[0])

    def records(self) -> tuple[Record, ...]:
        """The records of `records/`, each read from its file and checked against the file's name."""
        if self._records is None:
            found, problems = self._store._parse(self._repo, self.blobs(RECORDS))
            self._records, self._problems = found, problems
        return self._records

    def problems(self) -> tuple[tuple[str, str], ...]:
        """Record files that are unreadable or not named by their record's id: (kind, file)."""
        self.records()
        return self._problems

    def port(self) -> RecordsTrialPort:
        if self._port is None:
            self._port = RecordsTrialPort(_Over(Path(os.devnull) / "none", self.records()))
        return self._port

    def trajectory(self) -> tuple[TrajectoryEntry, ...]:
        return self.port().trajectory()

    def process_records(self) -> tuple[ProcessRecord, ...]:
        return tuple(
            dataclasses.replace(p, content=got(p.content)) for p in self.port().process_records()
        )


# ---- the view and the store --------------------------------------------------------------------------


@dataclass(frozen=True)
class Pinned:
    """What a view read at its first read: the version, the surface's last-written version, and the refs
    of the instance's snapshots."""

    version: str
    written: str
    refs: Mapping[str, str] = field(default_factory=dict)


class GitView:
    """A view of one instance of a `GitStore`, pinned at its first read."""

    def __init__(self, store: GitStore, instance: str):
        self._store = store
        self._instance = instance
        self._pinned: Pinned | None = None
        self.intent: Intent = Intent()
        self.written: str | None = None

    def pinned(self) -> Pinned:
        if self._pinned is None:
            self._pinned = self._store._pin(self._instance, self.intent)
        return self._pinned

    def _tree(self) -> Tree:
        return self._store.tree(self._instance, self.pinned().version)

    def version(self) -> str:
        return self.pinned().version

    def copy(self) -> TrialCopy:
        return self._tree().copy()

    def trajectory(self) -> tuple[TrajectoryEntry, ...]:
        return self._tree().trajectory()

    def process_records(self) -> tuple[ProcessRecord, ...]:
        return self._tree().process_records()

    def replace(
        self, copy: TrialCopy, records: Sequence[ProcessRecord], entry: TrajectoryEntry
    ) -> None:
        self.written = self._store._commit(self, copy, [(tuple(records), entry)])

    def replace_whole(
        self,
        copy: TrialCopy,
        records: Sequence[ProcessRecord],
        entries: Sequence[TrajectoryEntry],
    ) -> None:
        """One conditional write of a whole set of landings: `records` are the set's process records in
        landing order (each landing's are the attachments its entry names), `entries` its trajectory
        entries; one commit and one move of the version ref, or `VersionMoved` and nothing written."""
        self.written = self._store._commit(self, copy, _grouped(records, entries))


def _now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat()


class GitStore:
    """Instances held in bare git repositories under `root`; the layer's store protocol."""

    def __init__(
        self,
        root: Path | str,
        *,
        form: Form | None = None,
        checkout: Path | str | None = None,
        service: str = SERVICE,
        file_bytes: int | None = None,
        expanded_values: int | None = None,
        lock_wait: float | None = None,
        git_timeout: float | None = None,
        call_values: int | None = None,
    ):
        self.on_unsettled: Callable[[Mapping[str, str]], None] | None = None
        self.clock: Callable[[], float] = time.monotonic
        """The clock a reader's wait on a ref lock is measured by (a test seam)."""
        self.sleep: Callable[[float], None] = time.sleep
        """What a reader waits with between two looks at the refs (a test seam: what it raises propagates, as
        what `on_unsettled` raises does)."""
        self.limits = forms.Limits()
        self.lock_wait: float = LOCK_WAIT
        self.git_timeout: float = GIT_TIMEOUT
        self.call_values: int = CALL_VALUES
        self._repos: dict[str, Repository] = {}
        self.set_limits(
            file_bytes=file_bytes,
            expanded_values=expanded_values,
            lock_wait=lock_wait,
            git_timeout=git_timeout,
            call_values=call_values,
        )
        self.root = Path(root)
        self.form: Form = form if form is not None else JsonForm()
        self.forms: dict[str, Form] = {}
        self.checkout = None if checkout is None else Path(checkout)
        self.service = service
        self._lock = threading.Lock()
        self._trees: OrderedDict[tuple[str, str], Tree] = OrderedDict()
        self._parsed = _Lru(RECORD_CACHE_COUNT, RECORD_CACHE_BYTES)
        self._held_blobs = _Lru(BLOB_CACHE_COUNT, BLOB_CACHE_BYTES)

    # ---- the read limits

    def set_limits(
        self,
        *,
        file_bytes: int | None = None,
        expanded_values: int | None = None,
        lock_wait: float | None = None,
        git_timeout: float | None = None,
        call_values: int | None = None,
    ) -> None:
        """Set the read limits: `file_bytes`, the largest state file, and `expanded_values`, the most values
        one page's record holds once its YAML aliases are expanded, which the store's codecs run with; and
        `lock_wait`, how many seconds a reader waits on a ref lock; and `git_timeout`, how many seconds each git
        process the store starts may run before it is stopped; and `call_values`, the most values one call's arguments
        hold (None keeps a limit as it is). A value out of
        range is refused naming the setting, and nothing is set."""
        problem = None if lock_wait is None else lock_wait_problem(lock_wait)
        if problem is not None:
            raise stop(
                BAD_ARGUMENTS,
                problem,
                "store setting `lock_wait`",
                f"a number of seconds from 0 to {LOCK_WAIT_MAX}",
            )
        problem = None if git_timeout is None else git_timeout_problem(git_timeout)
        if problem is not None:
            raise stop(
                BAD_ARGUMENTS,
                problem,
                "store setting `git_timeout`",
                f"a number of seconds above 0 up to {GIT_TIMEOUT_MAX}",
            )
        call_problem = None if call_values is None else call_values_problem(call_values)
        if call_problem is not None:
            raise stop(
                BAD_ARGUMENTS,
                forms.bounded(call_problem),
                "store setting `call_values`",
                f"a whole number from 1 to {CALL_VALUES_MAX}",
            )
        given = {"file_bytes": file_bytes, "expanded_values": expanded_values}
        for setting, value in given.items():
            problem = None if value is None else forms.limit_problem(setting, value)
            if problem is not None:
                raise stop(
                    BAD_ARGUMENTS,
                    problem,
                    f"store setting `{setting}`",
                    f"a whole number from 1 to {forms.LIMIT_MAX[setting]}",
                )
        self.limits = dataclasses.replace(
            self.limits, **{k: v for k, v in given.items() if v is not None}
        )
        if lock_wait is not None:
            self.lock_wait = lock_wait
        if git_timeout is not None:
            self.git_timeout = git_timeout
        if call_values is not None:
            self.call_values = call_values
        for repo in list(self._repos.values()):
            repo.timeout, repo.cap = self.git_timeout, self._cap()

    def _cap(self) -> int:
        """The most a git process of the store may write to its standard output: `OUTPUT_CAP`, or twice the
        largest state file the store reads where that is more."""
        return max(OUTPUT_CAP, 2 * self.limits.file_bytes)

    def read_form(self, form: Form, files: Mapping[str, bytes]) -> dict[str, Any]:
        """The records `files` hold in `form`, read under the store's limits where the form takes them."""
        if getattr(form, "keeps", False):
            return form.read(files, limits=self.limits)
        return form.read(files)

    # ---- the forms

    def use_forms(self, forms: Callable[[str], Form | None], names: Iterable[str]) -> None:
        """Take each instance's form by the name of its installed pairing: `forms(name)` for each of
        `names`, the store's fallback codec where it gives none. Every surface over this store adds its
        registry's forms; a pairing another surface already named with a different form is refused
        (`FORM_CLASH`), with nothing added, since the files the instance holds are in one form only."""
        given = {name: forms(name) or self.form for name in names}
        with self._lock:
            for name, form in given.items():
                held = self.forms.get(name)
                if held is not None and not _same_form(held, form):
                    raise stop(
                        FORM_CLASH,
                        f"the installed pairing {shown(name, NAME_SHOWN)} is held in the form {_form_name(held)} "
                        f"and is now given the form {_form_name(form)}",
                        f"the git store at {shown(str(self.root))}",
                        "one form for each installed pairing, the same in every surface over the store",
                    )
            self.forms.update((n, f) for n, f in given.items() if n not in self.forms)

    def form_for(self, settings: Mapping[str, Any] | None) -> Form:
        """The form of the installed pairing `settings` names, or the store's fallback codec."""
        if settings is not None:
            return self.forms.get(settings.get(ENTRY), self.form)
        return self.form

    # ---- places

    @staticmethod
    def slug(instance: str) -> str:
        safe = re.sub(r"[^A-Za-z0-9._-]", "-", instance)[:40].strip(".-") or "instance"
        return (
            f"{safe}-{hashlib.sha256(instance.encode('utf-8', 'surrogatepass')).hexdigest()[:12]}"
        )

    def repository(self, instance: str) -> Repository:
        with self._lock:
            repo = self._repos.get(instance)
        if repo is None:
            repo = Repository.ensure(
                self.root / f"{self.slug(instance)}.git", self.git_timeout, self._cap()
            )
            with self._lock:
                self._repos[instance] = repo
        return repo

    def found(self, instance: str) -> Repository | None:
        """The instance's repository when there is one; a read never makes one."""
        with self._lock:
            repo = self._repos.get(instance)
        if repo is not None:
            return repo
        path = self.root / f"{self.slug(instance)}.git"
        return self.repository(instance) if (path / "HEAD").exists() else None

    def checkout_dir(self, instance: str) -> Path | None:
        return None if self.checkout is None else self.checkout / self.slug(instance)

    def tree(self, instance: str, commit: str) -> Tree:
        key = (instance, commit)
        with self._lock:
            held = self._trees.get(key)
            if held is not None:
                self._trees.move_to_end(key)
                return held
        made = Tree(self, self.repository(instance), commit)
        with self._lock:
            self._trees[key] = made
            while len(self._trees) > 64:
                self._trees.popitem(last=False)
        return made

    def _contents(self, repo: Repository, oids: Iterable[str]) -> dict[str, bytes]:
        """Blob contents by id, read from the repository and kept while the cache has room (a blob never changes)."""
        wanted = list(oids)
        with self._lock:
            got = {oid: b for oid in wanted if (b := self._held_blobs.get(oid)) is not None}
        found = repo.blobs([oid for oid in wanted if oid not in got])
        with self._lock:
            for oid, content in found.items():
                self._held_blobs.put(oid, content, len(content))
        got.update(found)
        return {oid: got[oid] for oid in wanted}

    def _parse(
        self, repo: Repository, files: Mapping[str, str]
    ) -> tuple[tuple[Record, ...], tuple[tuple[str, str], ...]]:
        """The records of the files (path -> blob id) and the files that are not one record named by its id.
        A parsed record is kept by its blob id, its size taken as the blob's."""
        none = object()
        with self._lock:
            parsed = {
                oid: r for oid in files.values() if (r := self._parsed.get(oid, none)) is not none
            }
        texts = repo.blobs([oid for oid in files.values() if oid not in parsed])
        problems = []
        for oid, text in texts.items():
            try:
                record: Record | None = from_turtle(text.decode("utf-8"), STEP_KINDS)
            except Exception:  # noqa: BLE001 (an unreadable record file is a finding, reported)
                record = None
            parsed[oid] = record
            with self._lock:
                self._parsed.put(oid, record, len(text))
        found = []
        for path, oid in sorted(files.items()):
            record = parsed[oid]
            stem = path.rsplit("/", 1)[-1].removesuffix(SUFFIX)
            if record is None or record.id != stem or not path.endswith(SUFFIX):
                problems.append(("altered", path))
            else:
                found.append(record)
        return tuple(found), tuple(problems)

    # ---- the protocol

    def open(self, instance: str) -> GitView:
        return GitView(self, instance)

    def _refs(self, repo: Repository) -> dict[str, str]:
        return repo.refs(STATE_REF, WRITTEN_REF, CHECKOUT_REF, SNAPSHOT_REF, TAKEN_REF)

    def _stable_refs(self, repo: Repository) -> dict[str, str]:
        """The refs as one consistent pair: in line (the version ref at the last-written version, each
        snapshot tag at its note), or out of line with no ref transaction under way. Git applies one ref
        transaction ref by ref, holding a lock (`<ref>.lock`) on every ref it has not yet moved, so a read
        during another writer's landing can see one ref of a pair moved and its partner not yet. A read
        out of line is taken as the refs stand only when no lock is held on a ref read and a read again
        gives the same refs: a transaction under way at the first read either still holds a lock or, done,
        has moved a ref since. So a change made outside is never reported while a lock is held. Refs that
        changed under the read, with no lock held, are read again with no limit on the reads: the writer's
        last move ends the tear. A lock still held `lock_wait` seconds after it was first met (on `clock`;
        at once for 0) is refused (`BUSY`) on one line naming the lock file, which the store never removes. A
        reader under a held lock looks again every `LOCK_POLL` seconds (on `sleep`). The clock is not trusted:
        a clock that steps back starts the wait again from where it stands, and one that gives no number, raises,
        or never reaches the end of the wait (stands still or runs backward) ends in the same refusal, after at
        most the reads the wait takes at that interval, naming `lock_wait`.
        A git failure in a read again is raised as itself, never read as an empty instance.

        `on_unsettled`, when set, is called with the refs each time they are read again, in place of the wait
        (a test seam)."""
        refs = self._refs(repo)
        first_held: float | None = None
        looks = 0
        while not _in_line(refs):
            held = _ref_lock(Path(repo.path))
            if held is not None:
                now = self._now()
                looks += 1
                if now is None or looks > _looks_in(self.lock_wait):
                    raise _locked(held, self.lock_wait, measured=False)
                if first_held is None or now < first_held:
                    first_held = now
                if now - first_held >= self.lock_wait:
                    raise _locked(held, self.lock_wait)
            again = self._refs(repo)
            if held is None and again == refs:
                return refs
            if self.on_unsettled is not None:
                self.on_unsettled(refs)
            else:
                self.sleep(LOCK_POLL if held is not None else 0.001)  # the writer's time to finish
            refs = again
        return refs

    def _now(self) -> float | None:
        """The clock's time as a plain number, or None when it raises or gives no finite number."""
        try:
            now = self.clock()
            if isinstance(now, bool) or not isinstance(now, int | float):
                return None
            plain = float.__float__(now) if isinstance(now, float) else int.__int__(now)
            return plain if math.isfinite(plain) else None
        except Exception:  # noqa: BLE001 (a clock is a seam: whatever it does, the wait must end)
            return None

    def _pin(self, instance: str, intent: Intent) -> Pinned:
        from byoo_surface.stores import outside

        repo = self.found(instance)
        if repo is None:
            return Pinned(ZERO, ZERO, {})
        refs = self._stable_refs(repo)
        pinned = Pinned(refs.get(STATE_REF, ZERO), refs.get(WRITTEN_REF, ZERO), refs)
        if not isinstance(intent, outside.Accept):
            found = outside.examine(self, instance, pinned)
            if found is not None:
                raise outside.reported(instance, found)
        return pinned

    def held_lock(self, instance: str) -> Path | None:
        """A ref lock held anywhere in the instance's repository, or None: the packed refs' lock, or a
        `*.lock` under `refs/` at any depth (never `objects/`, which holds no ref). Reads, never writes, makes
        no repository, and costs one listing of each folder under `refs/`. A lock file has no owner, so a
        stale one (a git process that died mid-move) is held as far as this can tell."""
        repo = self.found(instance)
        if repo is None:
            return None
        git_dir = Path(repo.path)
        packed = git_dir / "packed-refs.lock"
        try:
            os.lstat(packed)
        except (FileNotFoundError, NotADirectoryError):
            return _lock_under(git_dir / "refs")
        except OSError as exc:
            raise _unreadable(packed.parent, exc) from None
        return packed

    def head(self, instance: str) -> str:
        repo = self.found(instance)
        return ZERO if repo is None else self._refs(repo).get(STATE_REF, ZERO)

    def settings(self, instance: str) -> Mapping[str, Any] | None:
        """The settings at the version ref; None for an instance never started. An instance the surface
        wrote whose version ref is gone was changed outside the surface, and is reported so."""
        from byoo_surface.stores import outside

        repo = self.found(instance)
        if repo is None:
            return None
        refs = self._stable_refs(repo)
        version, written = refs.get(STATE_REF, ZERO), refs.get(WRITTEN_REF, ZERO)
        if version == ZERO:
            if written == ZERO:
                return None
            found = outside.examine(self, instance, Pinned(version, written, refs))
            raise outside.reported(instance, found)  # type: ignore[arg-type]
        return self.tree(instance, version).settings()

    def history(self, instance: str) -> tuple[Act, ...]:
        repo = self.found(instance)
        if repo is None or self.head(instance) == ZERO:
            return ()
        out = repo.run(
            "log", "--first-parent", "--reverse", "--format=%H%x1f%an%x1f%aI%x1f%B%x1e", STATE_REF
        ).stdout
        acts = []
        for item in out.split("\x1e"):
            item = item.strip("\n")
            if not item:
                continue
            commit, author, date, message = item.split("\x1f", 3)
            acts.extend(_acts(commit, author, date, message))
        return tuple(acts)

    def keep_trial(self, instance: str, handle: str, kept: Mapping[str, Any]) -> None:
        if not _HANDLE.fullmatch(handle):
            raise ValueError(f"a trial handle must match {_HANDLE.pattern}")
        repo = self.repository(instance)
        oid = repo.run("hash-object", "-w", "--stdin", input=canonical(kept)).stdout.strip()
        repo.run("update-ref", TRIALS_REF + handle, oid)

    def kept_trial(self, instance: str, handle: str) -> Mapping[str, Any] | None:
        repo = self.found(instance)
        if not _HANDLE.fullmatch(handle) or repo is None:
            return None
        oid = repo.refs(TRIALS_REF + handle).get(TRIALS_REF + handle)
        return None if oid is None else json.loads(repo.blobs([oid])[oid])

    def kept_trials(self, instance: str) -> tuple[tuple[str, Mapping[str, Any]], ...]:
        repo = self.found(instance)
        if repo is None:
            return ()
        refs = repo.refs(TRIALS_REF.rstrip("/"))
        found = repo.blobs(refs.values())
        kept = [(ref[len(TRIALS_REF) :], json.loads(found[oid])) for ref, oid in refs.items()]
        return tuple(sorted(kept, key=lambda k: (str(k[1].get("at")), k[0])))

    # ---- snapshots and states by version

    def snapshots(self, instance: str) -> tuple[tuple[str, str], ...]:
        """The snapshots of the instance: (name, version)."""
        repo = self.found(instance)
        if repo is None:
            return ()
        refs = repo.refs(SNAPSHOT_REF.rstrip("/"))
        return tuple(sorted((r[len(SNAPSHOT_REF) :], v) for r, v in refs.items()))

    def known(self, instance: str, version: str) -> bool:
        """Whether `version` is a commit of the instance's history (reachable from its version ref)."""
        if not re.fullmatch(r"[0-9a-f]{40}", version) or version == ZERO:
            return False
        head = self.head(instance)
        if head == ZERO:
            return False
        repo = self.repository(instance)
        done = repo.run("merge-base", "--is-ancestor", version, head, check=False)
        return done.returncode == 0

    def state_at(self, instance: str, version: str) -> TrialCopy | None:
        """The state (stage and X_D) as it was at `version`: the tree of that commit. None for a version
        that is not a commit of the instance's history (a batch-local `<version>+<n>`, the version of the
        instance before its first act, or any other value)."""
        if not self.known(instance, version):
            return None
        return self.tree(instance, version).copy()

    def settings_at(self, instance: str, version: str) -> Mapping[str, Any] | None:
        """The settings (installed pairing and pairing version) at `version`, or None."""
        return self.tree(instance, version).settings() if self.known(instance, version) else None

    def records_at(
        self, instance: str, version: str
    ) -> tuple[tuple[ProcessRecord, ...], tuple[TrajectoryEntry, ...]] | None:
        """X_P and the trajectory as they were at `version`, or None."""
        if not self.known(instance, version):
            return None
        tree = self.tree(instance, version)
        return tree.process_records(), tree.trajectory()

    # ---- the one write entry

    def _commit(
        self,
        view: GitView,
        copy: TrialCopy,
        landings: Sequence[tuple[tuple[ProcessRecord, ...], TrajectoryEntry]],
    ) -> str:
        from byoo_surface.stores import outside

        if not landings:
            raise GitFailure("a write with no landing")

        instance = view._instance
        repo = self.repository(instance)
        pinned = view.pinned()
        accept = view.intent if isinstance(view.intent, outside.Accept) else None
        if accept is not None and accept.written != pinned.written:
            raise VersionMoved(f"the surface's last write moved from {accept.written[:12]}")
        tag = getattr(view.intent, "tag", None)
        if tag:
            self._check_tag(repo, instance, tag, pinned.refs)
        for _, landed in landings:
            self._check_identity(instance, landed)
        # Everything but the state is carried from the base: the pinned commit, or for an admission of a
        # change made outside the surface, the last commit the surface itself wrote.
        base = self.tree(instance, pinned.written if accept is not None else pinned.version)
        blobs: dict[str, str] = {
            p: oid
            for p, (_, kind, oid) in base.listing.items()
            if kind == "blob" and p != STAGE and p != SETTINGS and not p.startswith(FORM + "/")
        }
        new: dict[str, bytes] = {}
        root = self.root / ".scratch"
        root.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=root) as scratch:
            made = Path(scratch) / RECORDS
            port = RecordsTrialPort(_Over(made, base.records()), copy.stage, {})
            for records, entry in landings:
                port.replace(
                    copy, [dataclasses.replace(p, content=put(p.content)) for p in records], entry
                )
            for f in sorted(made.glob("*" + SUFFIX)) if made.is_dir() else ():
                path = f"{RECORDS}/{f.name}"
                if path in blobs:
                    raise GitFailure(
                        f"a landing would change the held record {forms.shown(f.name, forms.NAME_SHOWN)}"
                    )
                new[path] = f.read_bytes()
            settings = view.intent.settings if view.intent.settings is not None else base.settings()
            form = self.form_for(settings)
            # What the form does not write is kept from the state's files as they stand: as found outside
            # for an admission of them, else as the base holds them.
            if accept is not None and accept.files is not None:
                before = dict(accept.files)
            else:
                held = base.state_files()
                before = {
                    p[len(FORM) + 1 :]: b for p, b in held.items() if p.startswith(FORM + "/")
                }
            try:
                if getattr(form, "keeps", False):
                    written = form.write(copy.records, before, limits=self.limits)
                else:
                    written = form.write(copy.records)
            except ValueError as err:  # a state the form cannot hold: refused, nothing written
                raise stop(
                    NOT_IN_STATE_SPACE,
                    forms.bounded(str(err)),
                    f"the form {_form_name(form)} of instance {shown(instance, NAME_SHOWN)}",
                    "a state the instance's form holds and reads back as written",
                ) from None
            for name, content in written.items():
                new[f"{FORM}/{name}"] = content
            new[STAGE] = copy.stage.encode()
            if view.intent.settings is not None:
                new[SETTINGS] = canonical(dict(view.intent.settings)).encode()
            elif SETTINGS in base.listing:
                blobs[SETTINGS] = base.listing[SETTINGS][2]
            ids = {p: blob_id(b) for p, b in new.items()}
            fresh = sorted(p for p in new if ids[p] != base.listing.get(p, ("", "", ""))[2])
            written = repo.write_blobs([new[p] for p in fresh], Path(scratch))
            if written != [ids[p] for p in fresh]:
                raise GitFailure("git wrote blobs with other ids than computed")
        blobs.update(ids)
        with self._lock:
            for p, content in new.items():
                self._held_blobs.put(ids[p], content, len(content))
        tree = self._make_tree(repo, base, blobs)
        entries = [entry for _, entry in landings]
        # The parent is the version ref's commit, an outside one included, so the history keeps what was
        # done outside; when the version ref is gone, the last commit the surface wrote.
        parent = pinned.version
        if parent == ZERO and accept is not None:
            parent = accept.written
        new_commit = self._commit_tree(repo, tree, parent, entries, view.intent)
        self._move(repo, pinned, new_commit, entries[-1], view.intent, accept, instance)
        try:
            self._refresh_checkout(instance, new_commit)
        except Stop as hung:  # the landing is made; the copy is left as it was, with its ref
            raise _made(hung, new_commit) from None
        return new_commit

    def _make_tree(self, repo: Repository, base: Tree, blobs: Mapping[str, str]) -> str:
        before = {p: oid for p, (_, kind, oid) in base.listing.items() if kind == "blob"}
        changed_dirs = {""}
        for p in set(before) ^ set(blobs) | {p for p in blobs if before.get(p) != blobs[p]}:
            parts = p.split("/")[:-1]
            for i in range(1, len(parts) + 1):
                changed_dirs.add("/".join(parts[:i]))
        children: dict[str, dict[str, tuple[str, str]]] = {}
        for p, oid in blobs.items():
            parts = p.split("/")
            for i in range(len(parts) - 1):
                parent, name = "/".join(parts[:i]), parts[i]
                children.setdefault(parent, {})[name] = ("tree", "/".join(parts[: i + 1]))
            children.setdefault("/".join(parts[:-1]), {})[parts[-1]] = ("blob", oid)

        def build(d: str) -> str:
            listed = base.listing.get(d)
            if d not in changed_dirs and listed is not None and listed[1] == "tree":
                return listed[2]
            rows = []
            for name, (kind, ref) in sorted(children.get(d, {}).items()):
                if kind == "tree":
                    rows.append(("040000", "tree", build(ref), name))
                else:
                    rows.append(("100644", "blob", ref, name))
            return repo.make_tree(rows)

        return build("")

    def _commit_tree(
        self,
        repo: Repository,
        tree: str,
        parent: str,
        entries: Sequence[TrajectoryEntry],
        intent: Intent,
    ) -> str:
        entry = entries[-1]
        lines = [entry.action, "", f"actor: {entry.actor or '-'}", f"role: {entry.role or '-'}"]
        lines.append(f"at: {entry.at}")
        if len(entries) > 1:
            lines.append("set: " + canonical([[e.action, e.actor, e.role, e.at] for e in entries]))
        name = getattr(intent, "tag", None)
        if name:
            lines.append("snapshot: " + str.__str__(name))
        args = ["commit-tree", tree]
        if parent != ZERO:
            args += ["-p", parent]
        env = {
            "GIT_AUTHOR_NAME": entry.actor or "-",
            "GIT_AUTHOR_EMAIL": MAIL,
            "GIT_AUTHOR_DATE": entry.at,
            "GIT_COMMITTER_NAME": self.service,
            "GIT_COMMITTER_EMAIL": MAIL,
            "GIT_COMMITTER_DATE": _now(),
        }
        # The message is read from a file of the store's own scratch folder, never given as an argument.
        scratch_root = self.root / ".scratch"
        scratch_root.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch_root) as scratch:
            note = Path(scratch) / "message"
            note.write_bytes(("\n".join(lines) + "\n").encode())
            args += ["-F", str(note)]
            return repo.run(*args, env=env).stdout.strip()

    def _move(
        self,
        repo: Repository,
        pinned: Pinned,
        new: str,
        entry: TrajectoryEntry,
        intent: Intent,
        accept: Any,
        instance: str = "",
    ) -> None:
        """One ref transaction: the version ref and the last-written ref from what was pinned to `new`,
        and a snapshot's tag created; aborted whole if any ref moved or is locked."""
        lines = [
            f"update {STATE_REF} {new} {pinned.version}",
            f"update {WRITTEN_REF} {new} {pinned.written if accept is not None else pinned.version}",
        ]
        name = getattr(intent, "tag", None)
        if name:
            for ref in (SNAPSHOT_REF + name, TAKEN_REF + name):
                lines.append(f"create {ref} {new}")
        if accept is not None:
            lines += accept.ref_lines
        try:
            done = repo.run(
                "update-ref",
                "-m",
                _clipped(entry.action, REFLOG_BYTES),
                "--stdin",
                input="\n".join(lines) + "\n",
                check=False,
            )
        except Stop as hung:  # stopped at its limit: git may have moved the refs just before
            raise _after_stop(repo, new, hung) from None
        if done.returncode == 0:
            return
        # Tell the cases apart: the version ref (or the last-written ref) moved or is locked by another
        # writer, which is a moved version; or a snapshot name is taken or clashes, which is not.
        now = repo.refs(STATE_REF, WRITTEN_REF, SNAPSHOT_REF, TAKEN_REF)
        written = pinned.written if accept is not None else pinned.version
        moved = now.get(STATE_REF, ZERO) != pinned.version or now.get(WRITTEN_REF, ZERO) != written
        held = None if moved else _ref_lock(Path(repo.path))
        if (
            held is not None
        ):  # another git process holds a ref lock: named, so a stale one can be cleared
            raise VersionMoved(
                "another writer holds a ref lock: " + done.stderr.strip(),
                held=f"the ref lock {forms.shown(str(held), forms.NAME_SHOWN)} is held: {_remove_hint(held)}",
            )
        if moved or any(f"cannot lock ref '{r}'" in done.stderr for r in (STATE_REF, WRITTEN_REF)):
            raise VersionMoved(
                f"the version ref is at {now.get(STATE_REF, ZERO)[:12]}, not {pinned.version[:12]}, "
                "or another writer holds its lock: " + done.stderr.strip()
            )
        # Near-equivalent mutant: this clash check is masked by `_check_tag` before the build; it is
        # reached only when another writer takes the name between that check and this move.
        if name and _clash(name, now):
            raise _taken(name, instance)
        if "File exists" in done.stderr:
            raise VersionMoved(
                "another writer holds a lock of the transaction: " + done.stderr.strip()
            )
        raise GitFailure(forms.bounded(f"git update-ref failed: {done.stderr.strip()}"))

    def _check_identity(self, instance: str, entry: TrajectoryEntry) -> None:
        """The strings of a landing that git takes from its environment (the acting identity, the date, the
        service's name) are text git can be given: refused by name before anything is built."""
        for value in (entry.actor or "-", entry.at, self.service):
            if not _carried_whole(value, IDENTITY_BYTES):
                raise stop(
                    BAD_ARGUMENTS,
                    f"{forms.shown(value, forms.NAME_SHOWN)} cannot be given to git as an identity or a date",
                    f"instance {forms.shown(instance, forms.NAME_SHOWN)}",
                    f"text of at most {IDENTITY_BYTES} bytes, with no NUL and no lone surrogate",
                )

    def _check_tag(
        self, repo: Repository, instance: str, name: str, refs: Mapping[str, str]
    ) -> None:
        """A snapshot name git can hold as a ref, and not taken: refused before anything is built."""
        for ref in (SNAPSHOT_REF + name, TAKEN_REF + name):
            if (
                not _holds_as_ref(ref)
                or repo.run("check-ref-format", ref, check=False).returncode != 0
            ):
                raise stop(
                    BAD_ARGUMENTS,
                    f"{forms.shown(name, forms.NAME_SHOWN)} cannot name a snapshot",
                    f"instance {forms.shown(instance, forms.NAME_SHOWN)}",
                    "a snapshot name git can hold as a ref name",
                )
        if _clash(name, refs):
            raise _taken(name, instance)

    # ---- the local form's copy of the state files

    def _refresh_checkout(self, instance: str, commit: str) -> None:
        """Bring the local copy, and its ref, to `commit`. A git process that outlives its limit leaves the
        copy as it was (the files written are put back), so the copy and its ref still agree."""
        where = self.checkout_dir(instance)
        if where is None:
            return
        files = self.tree(instance, commit).state_files()
        before = self.checkout_files(instance)
        _put_copy(where, files)
        try:
            self.repository(instance).run("update-ref", CHECKOUT_REF, commit)
        except Stop:
            if before is None:
                shutil.rmtree(where, ignore_errors=True)
            else:
                _put_copy(where, before)
            raise

    def checkout_files(self, instance: str) -> dict[str, bytes] | None:
        where = self.checkout_dir(instance)
        if where is None or not where.exists():
            return None
        return {
            p.relative_to(where).as_posix(): p.read_bytes()
            for p in sorted(where.rglob("*"))
            if p.is_file()
        }


def _put_copy(where: Path, files: Mapping[str, bytes]) -> None:
    """Make the local copy at `where` hold exactly `files`."""
    if where.exists():
        for p in sorted(where.rglob("*"), reverse=True):
            if p.is_file() and p.relative_to(where).as_posix() not in files:
                p.unlink()
    for rel, content in files.items():
        target = where / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)


def _made(hung: Stop, commit: str) -> Stop:
    """`hung` (a refusal) said after the landing at `commit` was made: a retry would land it twice."""
    found = f"the landing is made, at version {commit[:12]}; {hung.error.found}"
    return Stop(dataclasses.replace(hung.error, found=forms.bounded(found)))


def _after_stop(repo: Repository, new: str, hung: Stop) -> Stop:
    """The refusal of a move of the version ref stopped at its limit: the refs are read again, and the
    landing is said to be made when the version ref is at `new`; refs that cannot be read are said so."""
    try:
        at = repo.refs(STATE_REF).get(STATE_REF, ZERO)
    except Stop:
        found = f"{hung.error.found}; whether the landing was made is not known: the refs could not be read"
        return Stop(dataclasses.replace(hung.error, found=forms.bounded(found)))
    return _made(hung, new) if at == new else hung


def _form_name(form: Form) -> str:
    """A form as a refusal names it: its codec's key, else its class."""
    key = getattr(form, "key", None)
    return f"`{key}`" if isinstance(key, str) else type(form).__name__


def _same_form(one: Form, other: Form) -> bool:
    """Whether two forms are one: the same object, or of one class with the same settings."""
    if one is other:
        return True
    return type(one) is type(other) and getattr(one, "__dict__", None) == getattr(
        other, "__dict__", 0
    )


def _ref_lock(git_dir: Path) -> Path | None:
    """A lock a ref transaction holds on a ref the store reads (or on the packed refs), or None. Whatever is
    at the lock's name is a lock (a link too, followed or not: git does not take its ref past it). A folder or
    file removed while it is looked at (a concurrent prune) is passed over; one the service cannot read is
    refused naming it."""
    ends = [git_dir / "packed-refs.lock"]
    ends += [git_dir / (ref + ".lock") for ref in (STATE_REF, WRITTEN_REF, CHECKOUT_REF)]
    for lock in ends:
        try:
            os.lstat(lock)
        except (FileNotFoundError, NotADirectoryError):
            continue
        except OSError as exc:
            raise _unreadable(lock.parent, exc) from None
        return lock
    for folder in (SNAPSHOT_REF, TAKEN_REF):
        lock = _lock_under(git_dir / folder.rstrip("/"))
        if lock is not None:
            return lock
    return None


def _looks_in(lock_wait: float) -> int:
    """The most looks at a held lock a wait of `lock_wait` seconds takes at the poll interval, with a margin."""
    return int(lock_wait / LOCK_POLL) + 40


def _lock_under(folder: Path) -> Path | None:
    """The first entry named `*.lock` under `folder`, walked without following links, or None."""
    pending = [str(folder)]
    while pending:
        here = pending.pop()
        try:
            with os.scandir(here) as listing:
                entries = sorted(listing, key=lambda e: e.name)
        except (FileNotFoundError, NotADirectoryError):
            continue  # removed (or replaced) under the walk
        except OSError as exc:
            raise _unreadable(Path(here), exc) from None
        for entry in entries:
            if entry.name.endswith(".lock"):
                return Path(entry.path)
            try:
                if entry.is_dir(follow_symlinks=False):
                    pending.append(entry.path)
            except FileNotFoundError:
                continue
    return None


def _unreadable(folder: Path, exc: OSError) -> Exception:
    return stop(
        RAISED,
        forms.bounded(
            f"{type(exc).__name__}: the ref folder {forms.shown(str(folder))} cannot be read by the "
            "service, so whether a ref lock is held there is not known"
        ),
        "the refs of the instance's repository",
        "every ref folder of the repository readable by the service",
        detail={"folder": forms.bounded(str(folder))},
    )


def _remove_hint(lock: Path) -> str:
    return (
        "a landing is in progress or a git process stopped mid-move; if no git process runs, remove "
        f"{forms.shown(str(lock), forms.NAME_SHOWN)}"
    )


def _locked(lock: Path, waited: float, measured: bool = True) -> Exception:
    """The refusal of a lock still held: one line of at most 4000 characters, the lock file named once."""
    if measured:
        head = f"the ref lock is still held after {waited} seconds: "
    else:
        head = (
            f"the ref lock is held and the store's clock does not measure the store setting `lock_wait` "
            f"of {waited} seconds: "
        )
    head += "a landing is in progress or a git process stopped mid-move; if no git process runs, remove "
    return stop(
        BUSY,
        forms.fitted(head, str(lock)),
        "the refs of the instance's repository",
        "no ref lock held longer than the store setting `lock_wait`",
        detail={"lock": forms.bounded(str(lock))},
    )


def _in_line(refs: Mapping[str, str]) -> bool:
    if refs.get(STATE_REF) != refs.get(WRITTEN_REF):
        return False
    tags = {r[len(SNAPSHOT_REF) :]: v for r, v in refs.items() if r.startswith(SNAPSHOT_REF)}
    taken = {r[len(TAKEN_REF) :]: v for r, v in refs.items() if r.startswith(TAKEN_REF)}
    return tags == taken


def _clash(name: str, refs: Mapping[str, str]) -> bool:
    """Whether `name` is a snapshot name already taken, a folder of one, or one it is a folder of."""
    held = {r[len(p) :] for r in refs for p in (SNAPSHOT_REF, TAKEN_REF) if r.startswith(p)}
    return any(h == name or h.startswith(name + "/") or name.startswith(h + "/") for h in held)


_REF_PART = 200
"""The most bytes of one part of a ref name this store writes: a file system holds a name of at most 255, and a
ref's lock file adds five."""
_REF_BYTES = 1024
"""The most bytes of a whole ref name this store writes (it is an argument of `git check-ref-format`, and a path
of the repository, which macOS holds to 1024)."""


def _holds_as_ref(ref: str) -> bool:
    """A ref name a process argument and a file system can hold: no NUL, no lone surrogate, no part too long,
    and not too long in all."""
    try:
        encoded = ref.encode()
    except UnicodeEncodeError:
        return False
    return (
        b"\0" not in encoded
        and len(encoded) <= _REF_BYTES
        and all(len(p) <= _REF_PART for p in encoded.split(b"/"))
    )


def _carried_whole(text: str, most: int) -> bool:
    """Whether `text` is at most `most` bytes of UTF-8 with no NUL and no lone surrogate."""
    try:
        return len(text) <= most and len(text.encode()) <= most and "\0" not in text
    except UnicodeEncodeError:
        return False


def _clipped(text: str, most: int) -> str:
    """`text`, cut to at most `most` bytes of UTF-8 at a character boundary."""
    return text.encode("utf-8", "replace")[:most].decode("utf-8", "ignore")


def _carriable(args: Sequence[str]) -> None:
    """Refuse (by name) a git command whose arguments are more than the bounds say: such a value is no ref and
    no object name, and the text a command carries is sent on its standard input, never as an argument."""
    together = 0
    for arg in args:
        size = len(arg.encode("utf-8", "surrogatepass"))
        together += size + 1
        if size > ARG_ELEMENT or together > ARG_TOGETHER:
            raise GitFailure(
                forms.bounded(
                    f"git {forms.shown(args[0], forms.NAME_SHOWN)} was given arguments of {together} bytes, "
                    f"one of {size}: at most {ARG_ELEMENT} in one and {ARG_TOGETHER} together"
                )
            )


def _taken(name: str, instance: str) -> Exception:
    return stop(
        SNAPSHOT_EXISTS,
        f"the snapshot name {forms.shown(name, forms.NAME_SHOWN)} is taken, or clashes with a taken one",
        f"snapshot {forms.shown(name, forms.NAME_SHOWN)} on instance {forms.shown(instance, forms.NAME_SHOWN)}",
        "a snapshot name not taken, neither a folder of a taken name nor one a taken name is a folder of",
    )


def _grouped(
    records: Sequence[ProcessRecord], entries: Sequence[TrajectoryEntry]
) -> list[tuple[tuple[ProcessRecord, ...], TrajectoryEntry]]:
    """The set's records split by landing: each entry takes, in order, the records its attachments name."""
    out, at = [], 0
    for entry in entries:
        mine = tuple(records[at : at + len(entry.attachments)])
        if [(r.action, r.name) for r in mine] != [(entry.action, n) for n in entry.attachments]:
            raise GitFailure(
                "the set's records are out of step with its landings at "
                f"{forms.shown(entry.action, forms.NAME_SHOWN)}"
            )
        out.append((mine, entry))
        at += len(mine)
    if at != len(records):
        raise GitFailure("the set holds records no landing of it names")
    return out


def _acts(commit: str, author: str, date: str, message: str) -> list[Act]:
    """The acts one commit made: one for a landing or an admission, one per landing for a whole set (each
    at the commit's version), one marked as made outside for a commit the surface did not make."""
    lines = message.splitlines()
    fields = dict(line.split(": ", 1) for line in lines[2:] if ": " in line)
    if not lines or "at" not in fields or "role" not in fields or "actor" not in fields:
        return [Act(commit, OUTSIDE, author, None, date)]
    if "set" in fields:
        return [Act(commit, a, by, role, at) for a, by, role, at in json.loads(fields["set"])]
    actor = None if fields["actor"] == "-" else fields["actor"]
    role = None if fields["role"] == "-" else fields["role"]
    return [Act(commit, lines[0], actor, role, fields["at"])]


__all__ = [
    "CHECKOUT_REF",
    "OUTSIDE",
    "SNAPSHOT_REF",
    "SNAPSHOT_TAKEN",
    "STATE_REF",
    "TAKEN_REF",
    "TRIALS_REF",
    "WRITTEN_REF",
    "ZERO",
    "Form",
    "GitFailure",
    "GitMissing",
    "GitStore",
    "GitView",
    "JsonForm",
    "Pinned",
    "Repository",
    "Tree",
    "blob_id",
    "got",
    "put",
]

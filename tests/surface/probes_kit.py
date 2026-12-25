"""Helpers for the tests made from a review's reproducing probes; not a test module.

An instance of SCAT or ANT with its own form part over a git store (with or without the local copy), a hash
of a store's files, an outsider that clones the instance's repository, edits files and pushes, and the check
that a refusal's text is one bounded printable line.
"""

from __future__ import annotations

import hashlib
import os
import subprocess
from pathlib import Path

from byoo_surface.layer import operations as ops
from byoo_surface.layer.bundle import installed_of
from byoo_surface.stores import git as gitstore
from byoo_surface.stores.git import GitStore
from forms_kit import ANT_BUNDLE, SCAT_BUNDLE
from surface_kit import ANA, SEED, bindings_for, surface

CASE = "https://w3id.org/ant/cases/hotel-keys/"
XSD = "http://www.w3.org/2001/XMLSchema#"
GRANTS = frozenset({"start", "snapshot", "return", "admit-outside"})
LINE = 4000
"""The most characters a refusal's text holds."""


def opened(
    root: Path, kind: str = "ant", instance: str = "probe", checkout: Path | None = None, **settings
):
    bundle = ANT_BUNDLE if kind == "ant" else SCAT_BUNDLE
    if checkout is not None:
        settings["checkout"] = checkout
    store = GitStore(root, **settings)
    return surface(
        installed_of(bundle), bindings=bindings_for(kind, instance, ana=GRANTS), store=store
    )


def started(
    root: Path, kind: str = "ant", instance: str = "probe", checkout: Path | None = None, **settings
):
    s = opened(root, kind, instance, checkout, **settings)
    begun = ops.start(s.session(ANA, instance), kind, "the first state", SEED[kind])
    assert isinstance(begun, ops.Admitted), begun
    return s


def tree_hash(root: Path) -> str:
    """A digest of every file and folder under `root` (its scratch folder and lock files left out)."""
    h = hashlib.sha256()
    for p in sorted(Path(root).rglob("*")):
        rel = p.relative_to(root).as_posix()
        if rel.startswith(".scratch") or rel.endswith(".lock"):
            continue
        if p.is_file():
            h.update(b"F" + rel.encode() + b"\0" + p.read_bytes())
        else:
            h.update(b"D" + rel.encode())
    return h.hexdigest()


def found_of(got) -> str:
    """The refusal text of an operation's answer: a surface error's or a refusal's `found`."""
    if hasattr(got, "found"):
        return got.found
    refusal = getattr(got, "refusal", None)
    return getattr(refusal, "found", "") if refusal is not None else ""


def one_line(text: str, limit: int = LINE) -> None:
    """`text` is one printable line of at most `limit` characters."""
    assert len(text) <= limit, len(text)
    assert all(c.isprintable() for c in text), ascii(text)[:300]


def _env(tmp: Path) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(
        GIT_CONFIG_GLOBAL=os.devnull,
        GIT_CONFIG_NOSYSTEM="1",
        GIT_AUTHOR_NAME="Mallory",
        GIT_AUTHOR_EMAIL="mallory@outside.invalid",
        GIT_COMMITTER_NAME="Mallory",
        GIT_COMMITTER_EMAIL="mallory@outside.invalid",
        HOME=str(tmp),
    )
    return env


def _git(env, *args, cwd=None):
    return subprocess.run(
        [gitstore.program(), *args], cwd=cwd, env=env, check=True, capture_output=True, text=True
    )


def outsider(s, instance: str, tmp: Path, edit) -> None:
    """Another program clones the instance's repository, changes files with `edit(worktree)`, commits and
    pushes to the version ref."""
    repo = s.store.repository(instance).path
    tmp.mkdir(parents=True, exist_ok=True)
    work = tmp / f"outsider-{len(list(tmp.glob('outsider-*')))}"
    env = _env(tmp)
    _git(env, "clone", "-q", str(repo), str(work))
    edit(work)
    if not getattr(edit, "indexed", False):
        _git(env, "add", "-A", cwd=work)
    _git(env, "commit", "-q", "--allow-empty", "-m", "an edit made outside", cwd=work)
    _git(env, "push", "-q", "origin", "HEAD:" + gitstore.STATE_REF, cwd=work)


def write_file(path: str, data: bytes | str):
    def edit(work: Path) -> None:
        p = work / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data if isinstance(data, bytes) else data.encode())

    return edit


def index_file(path: str, data: str):
    """An edit that adds a file to the commit through git's index alone, as a program on a file system that
    keeps case would (this one may not)."""

    def edit(work: Path) -> None:
        env = _env(work.parent)
        made = subprocess.run(
            ["git", "hash-object", "-w", "--stdin"],
            input=data.encode(),
            cwd=work,
            env=env,
            capture_output=True,
            check=True,
        )
        oid = made.stdout.decode().strip()
        # By standard input, not `--cacheinfo`: one argument may not pass `platform_limits.MAX_ARG_STRLEN` on
        # Linux. With `-z` the entry ends at a zero byte and git takes the path as written (a tab, a newline,
        # quotes, no unquoting).
        subprocess.run(
            [gitstore.program(), "update-index", "--add", "-z", "--index-info"],
            input=f"100644 {oid}\t{path}\0".encode(),
            cwd=work,
            env=env,
            capture_output=True,
            check=True,
        )

    edit.indexed = True
    return edit


def change_first(pattern: str, change):
    """An edit that changes the first state file matching `pattern` (under `form/`)."""

    def edit(work: Path) -> None:
        p = min((work / "form").rglob(pattern))
        p.write_bytes(change(p.read_bytes()))

    return edit


def form_files(s, instance: str) -> dict[str, bytes]:
    """The state's form files at the version ref, by path under `form/`."""
    tree = s.store.tree(instance, s.store.head(instance))
    return {p[5:]: b for p, b in tree.state_files().items() if p.startswith("form/")}

"""The command's Python API and its thin command line (WP5d-U6, TS-5 decision I4). Stub: tests first."""

from __future__ import annotations

EMPTY_STORE_MARKER = ".byoo-store"
ACTOR_SOURCES = ("flag", "env", "git", "os")
EXIT_OK = 0
EXIT_FINDING = 1
EXIT_USAGE = 2
EXIT_REFUSED = 3
EXIT_STORE = 4


def subcommand_name(kind: str) -> str:
    raise NotImplementedError


def subcommand_names(registry=None) -> tuple[str, ...]:
    raise NotImplementedError


def flags_of(kind: str, registry=None) -> tuple[str, ...]:
    raise NotImplementedError


def has_store(vault):
    raise NotImplementedError


def init_store(vault):
    raise NotImplementedError


def append_kind(vault, kind, fields, **sources):
    raise NotImplementedError


def check_store(vault, **options):
    raise NotImplementedError


def main(argv=None, **injected) -> int:
    raise NotImplementedError

"""The history and fork rule and the read interface for waivers and sign-offs (stub)."""

from __future__ import annotations

from byoo.records.kinds import Record


def heads(records, subject: str) -> tuple[Record, ...]:
    raise NotImplementedError


def forks(records):
    raise NotImplementedError


def current_status(records, subject: str):
    raise NotImplementedError


def waivers_applying(records, constraint: str, subject: str, at: str):
    raise NotImplementedError


def signoffs(records, over: str | None = None):
    raise NotImplementedError

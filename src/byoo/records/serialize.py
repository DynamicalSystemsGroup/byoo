"""Deterministic Turtle for one record (stub)."""

from __future__ import annotations

from datetime import datetime

from byoo.records.kinds import KindRegistry, Record


def normalise_instant(value: str | datetime) -> str:
    raise NotImplementedError


def record_id(record: Record) -> str:
    raise NotImplementedError


def to_turtle(record: Record) -> str:
    raise NotImplementedError


def from_turtle(text: str, kinds: KindRegistry | None = None) -> Record:
    raise NotImplementedError

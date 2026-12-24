"""The glossary's worked data, and the synthetic graph of the measured size (WP6b-2 default 9)."""

from __future__ import annotations

from rdflib import Graph

MEASURED_RECORDS = 1_000
TIME_BOUND_SECONDS = 10


def graph() -> Graph:
    return Graph()


def synthetic(size: int = MEASURED_RECORDS) -> Graph:
    return Graph()

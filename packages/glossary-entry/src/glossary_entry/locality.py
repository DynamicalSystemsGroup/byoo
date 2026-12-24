"""The glossary's region route: a change judged over its checked region (DC-15)."""

from __future__ import annotations

from rdflib import Graph

from byoo.domain.region import checked_region

from .domain import REGISTRY


def judged(graph: Graph) -> Graph:
    return graph


def judge_region(before, after, before_findings, *, registry=REGISTRY):
    return checked_region(registry, before, after), ()

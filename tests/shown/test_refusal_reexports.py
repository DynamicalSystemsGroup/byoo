"""The names `byoo.process.refusal` offers are the formatter's and the bound's own, with the ACE's numbers."""

from __future__ import annotations

import byoo.process.refusal as m
from byoo.bounded import NODES, REFUSAL_BYTES
from byoo.shown import bounded_text, shown_name


def test_the_numbers_it_offers_are_the_aces():
    numbers = (
        m.REFUSAL_TEXT_BOUND,
        m.DETAIL_ENTRIES,
        m.DETAIL_NODES,
        m.NAME_SHOWN,
        m.REFUSAL_BYTES,
    )
    assert numbers == (4000, 1000, 10_000, 1000, 52_000)
    assert m.REFUSAL_BYTES == REFUSAL_BYTES and m.DETAIL_NODES == NODES


def test_the_helpers_it_offers_are_the_formatters_own():
    assert m.shown_name is shown_name and m.bounded_text is bounded_text


def test_it_offers_exactly_these_names_and_a_star_import_brings_them_all():
    assert set(m.__all__) == {
        "DETAIL_ENTRIES",
        "DETAIL_NODES",
        "NAME_SHOWN",
        "REFUSAL_BYTES",
        "REFUSAL_TEXT_BOUND",
        "Refusal",
        "RefusalKind",
        "bounded_text",
        "shown_name",
    }
    ns: dict[str, object] = {}
    exec("from byoo.process.refusal import *", ns)  # noqa: S102 (the test is of the star import)
    assert all(n in ns for n in m.__all__)

"""A process refusal is bounded at construction, whoever builds it (PC-25): its found, where, required and cause,
each built from the combined hostile text, are each at most `REFUSAL_TEXT_BOUND` characters and one printable text
(escaped as the formatter escapes, no newline or control left raw)."""

from __future__ import annotations

from support.hostile import combined

from byoo.process.refusal import REFUSAL_TEXT_BOUND, Refusal, RefusalKind


def test_a_refusal_built_from_hostile_texts_holds_each_text_within_the_bound():
    r = Refusal(
        RefusalKind.NOT_ADMISSIBLE,
        found=combined(),
        where=combined(),
        required=combined(),
        cause=combined(),
    )
    for text in (r.found, r.where, r.required, r.cause):
        assert len(text) <= REFUSAL_TEXT_BOUND
        assert text.isprintable(), text[:200]

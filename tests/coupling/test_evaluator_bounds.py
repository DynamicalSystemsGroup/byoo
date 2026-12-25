"""The evaluator's refusals are each one text the formatter returned whole: a second law of a kind on one constraint,
and a recorded status outside the status set, each built with the combined hostile text where the caller's name or
status stands. The name in the text is shown as a name; the whole text is then shown through
`byoo.shown.bounded_text`, so the whole is within the bound however its parts add up (a recorded status outside a set
of long names: the list of the set alone is past the bound). The formatter spy marks each text the formatter returns
and keeps each text it escaped: the refusal is the mark and the last text escaped, the whole refusal, or its head cut
as the formatter cuts a text past the bound (a text that begins with a shown name begins with the mark too, so the
mark alone does not tell)."""

from __future__ import annotations

import re
from dataclasses import replace

import pytest
from support.hostile import HOSTILE_TEXTS, TAG, combined, formatter_spy

from byoo.coupling import Evaluator, Facts, Finding, OwnConstraint, StatusSet
from byoo.shown import TEXT_BOUND

from .shelf import FACTS, STATUSES, TYPE, threshold


def facts_with(constraint: str) -> Facts:
    return replace(
        FACTS, constraints={**FACTS.constraints, constraint: OwnConstraint("flag", "soft")}
    )


def second_law() -> None:
    name = combined()
    Evaluator((threshold(name, "bud", id="a"), threshold(name, "sprout", id="b")), facts_with(name))


def recorded_status_outside() -> None:
    # the set holds every distinct hostile text beside the fixture's statuses: the long ones are each shown by their
    # first `NAME_SHOWN` characters, so the list of the set alone is past `TEXT_BOUND`
    names = (*STATUSES, *dict.fromkeys(HOSTILE_TEXTS.values()))
    ev = Evaluator((threshold("c1", "bud"),), replace(FACTS, statuses={TYPE: StatusSet(names)}))
    ev.evaluate([Finding("c1", "r1")], lambda _r: combined())


def returned_whole(text: str, escaped: list[str]) -> bool:
    """Whether `text` is the formatter's mark and the last text it escaped, whole, or cut as `bounded_text` cuts a
    text past the bound: its first characters and ``... (first <K> shown, <N> characters)``."""
    if not escaped or not text.startswith(TAG):
        return False
    body, last = text[len(TAG) :], escaped[-1]
    cut = re.fullmatch(r"(.*)\.\.\. \(first (\d+) shown, (\d+) characters\)", body, re.DOTALL)
    return body == last or (
        cut is not None
        and len(TAG) + len(cut[1])
        == int(cut[2])  # the mark is the first character of the head kept
        and last.startswith(cut[1])
        and int(cut[3]) > TEXT_BOUND
    )


@pytest.mark.parametrize(
    "refuse",
    [second_law, recorded_status_outside],
    ids=["a second law of a kind on one constraint", "a recorded status outside the set"],
)
def test_a_refusal_of_the_evaluator_is_one_text_the_formatter_returned_whole(monkeypatch, refuse):
    escaped = formatter_spy(monkeypatch)
    with pytest.raises(ValueError) as e:
        refuse()
    text = str(e.value)
    assert returned_whole(text, escaped), text[:200]
    assert len(text) <= TEXT_BOUND

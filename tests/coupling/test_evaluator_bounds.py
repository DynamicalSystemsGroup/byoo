"""The evaluator's refusals are each one text the formatter returned whole: a second law of a kind on one
constraint, and a recorded status outside the status set, each built with the combined hostile text where the
caller's name or status stands. The name in the text is shown as a name; the whole text is then shown through
`byoo.shown.bounded_text`, so a later part (a long kind, a long list of statuses) cannot carry it past the bound. The
formatter spy marks each text the formatter returns: the refusal begins with the mark."""

from __future__ import annotations

from dataclasses import replace

import pytest
from support.hostile import TAG, combined, formatter_spy

from byoo.coupling import Evaluator, Facts, Finding, OwnConstraint
from byoo.shown import TEXT_BOUND

from .shelf import FACTS, threshold


def facts_with(constraint: str) -> Facts:
    return replace(
        FACTS, constraints={**FACTS.constraints, constraint: OwnConstraint("flag", "soft")}
    )


def second_law() -> None:
    name = combined()
    Evaluator((threshold(name, "bud", id="a"), threshold(name, "sprout", id="b")), facts_with(name))


def recorded_status_outside() -> None:
    ev = Evaluator((threshold("c1", "bud"),), FACTS)
    ev.evaluate([Finding("c1", "r1")], lambda _r: combined())


@pytest.mark.parametrize(
    "refuse",
    [second_law, recorded_status_outside],
    ids=["a second law of a kind on one constraint", "a recorded status outside the set"],
)
def test_a_refusal_of_the_evaluator_is_one_text_the_formatter_returned_whole(monkeypatch, refuse):
    formatter_spy(monkeypatch)
    with pytest.raises(ValueError) as e:
        refuse()
    text = str(e.value)
    assert text.startswith(TAG), text[:200]
    assert len(text) <= TEXT_BOUND

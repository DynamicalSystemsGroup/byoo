"""A refusal is a frozen value: it cannot be changed and equal refusals hash alike."""

from __future__ import annotations

import dataclasses

import pytest

from byoo.process import Refusal, RefusalKind


def test_a_refusal_is_frozen_and_equal_refusals_hash_alike():
    r = Refusal(RefusalKind.NOT_PERMITTED, "f", "w", "r")
    with pytest.raises(dataclasses.FrozenInstanceError):
        r.found = "x"  # type: ignore[misc]
    assert hash(r) == hash(Refusal(RefusalKind.NOT_PERMITTED, "f", "w", "r"))

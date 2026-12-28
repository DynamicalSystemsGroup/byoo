"""Fixtures of the logical battery: the one way a test binds the emulated world."""

from __future__ import annotations

import pytest
from logical_emulated_bind import emulated_bind as _emulated_bind


@pytest.fixture
def emulated_bind():
    """``bind`` for a battery test, over the kit's own fillings: any other filling fails the test.

    Takes the arguments of :func:`logical.binding.bind` (no plant: the fillings hold theirs); see
    :func:`logical_emulated_bind.emulated_bind`.
    """
    return _emulated_bind

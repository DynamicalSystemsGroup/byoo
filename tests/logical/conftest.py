"""Fixtures of the logical battery: the one way a test binds a simulator."""

from __future__ import annotations

import pytest
from logical import binding as bd


@pytest.fixture
def simulator_bind():
    """``bind`` for a battery test: the binding it returns has passed :func:`logical.binding.assert_simulator`.

    Takes the arguments of :func:`logical.binding.bind`; a flight binding is not what the battery runs, so a
    ``mode`` other than ``simulator`` fails here.
    """

    def make(*args, **kwargs):
        binding = bd.bind(*args, **kwargs)
        bd.assert_simulator(binding)
        return binding

    return make

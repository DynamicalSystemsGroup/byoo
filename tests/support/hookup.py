"""How a test binds the persisting hookup, or leaves it unbound, on a binding that a deployment made.

``verbose persistence`` is a droppable block whose binding is optional: a callable, or None. An example's
deployment binds the hookup by default or not; :func:`with_persisting_hookup` sets the one entry. The functions
``keep``, ``drop`` and ``own`` read as the case a test is written for, each given a binding and the deployment that
made it: the binding as it is, with no persisting hookup bound, and with the deployment's own bound. They work on a
functional binding and on a logical board.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace


def with_persisting_hookup[B](binding: B, hookup: Callable | None) -> B:
    """The binding with its persisting hookup bound to ``hookup``, or unbound when ``hookup`` is None.

    While no persisting hookup is bound, the block ``verbose persistence`` and its wire W-42 leave the reduced
    resolution. Nothing else of the binding changes.

    Parameters
    ----------
    binding
        A binding of a game's filling: a functional one, or a logical board (it keeps its declarations).
    hookup
        The persisting hookup, or None for none bound.

    Returns
    -------
    Binding
        A copy of the same kind, with the one entry of ``verbose persistence`` set.
    """
    return replace(binding, binds={**binding.binds, "verbose persistence": hookup})


def keep(binding, deployment=None):
    """The binding as its deployment made it."""
    return binding


def drop(binding, deployment=None):
    """The binding with no persisting hookup bound."""
    return with_persisting_hookup(binding, None)


def own(binding, deployment):
    """The binding with the deployment's own persisting hookup (``deployment.persist``) bound."""
    return with_persisting_hookup(binding, deployment.persist)

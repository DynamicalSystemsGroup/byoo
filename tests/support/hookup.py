"""How a test binds the persisting hookup, or leaves it unbound, on a binding that an instance made.

``verbose persistence`` is a droppable block whose binding is optional: a callable, or None. An example's
instance binds the hookup by default or not (:func:`functional.byoo.with_persisting_hookup` sets the entry). These
three read as the case a test is written for, each given a binding and the instance that made it: the binding as
it is, with no persisting hookup bound, and with the instance's own bound. They work on a functional binding and
on a logical board.
"""

from __future__ import annotations

from functional import byoo


def keep(binding, instance=None):
    """The binding as its instance made it."""
    return binding


def drop(binding, instance=None):
    """The binding with no persisting hookup bound."""
    return byoo.with_persisting_hookup(binding, None)


def own(binding, instance):
    """The binding with the instance's own persisting hookup (``instance.persist``) bound."""
    return byoo.with_persisting_hookup(binding, instance.persist)

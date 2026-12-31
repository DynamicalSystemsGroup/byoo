"""Binds or unbinds the specification's block ``verbose persistence`` on a binding, for the tests that read the
records of that block (the derivation trials, the influence map, the resolution's tables).

No rig binds the block. A binding made by :func:`functional.byoo.minimal` or :func:`functional.byoo.full` binds it
to a label; the tests that read the records' tables bind it, or leave it unbound, with
:func:`with_verbose_persistence`.
"""

from __future__ import annotations

from dataclasses import replace


def _nothing(i):
    return {"entries": ()}


def with_verbose_persistence[B](binding: B, bound: bool) -> B:
    """The binding with the block ``verbose persistence`` bound (to a fill that persists nothing), or unbound."""
    return replace(
        binding, binds={**binding.binds, "verbose persistence": _nothing if bound else None}
    )

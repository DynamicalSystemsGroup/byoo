"""How a test reads the record of a run: the events its resolutions raised, whole, as entries.

A resolution's ``raise events.events`` are the events it raised. :func:`record` makes each an entry with the
versions in force of the rig that ran (a rig of a game that declares none has none), as a rig's own entry
factory does. :func:`run` is :func:`functional.evaluate.run` that also keeps each resolution's values, which
the events are read from.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass

from functional import base as ex
from functional.evaluate import Evaluator, Run
from functional.examples import eligibility, minimal, sensing, traceability

_VERSIONS = {
    minimal.Desk: {"document review": minimal.VERSION},
    eligibility.Board: {"eligibility amendment": eligibility.VERSION},
    sensing.Post: sensing.VERSION,
    traceability.Office: traceability.VERSION,
}


def record(rig: object, resolutions: Iterable[Mapping[str, object]]) -> list[ex.Entry]:
    """The entries of every event the resolutions raised, in order, as ``rig`` makes an entry.

    Parameters
    ----------
    rig
        The rig that ran (its kind says which versions are in force).
    resolutions
        Each resolution's values, by ``"block.port"``.

    Returns
    -------
    list
        One entry per event, whole.
    """
    versions = _VERSIONS.get(type(rig))
    return [ex.entry(e, versions=versions) for v in resolutions for e in v["raise events.events"]]


@dataclass(frozen=True)
class Recorded(Run):
    """A :class:`~functional.evaluate.Run` that keeps every resolution's values."""

    values: tuple[Mapping[str, object], ...] = ()


def run(binding, x0, inputs, *, base=None, constants=None, conforms=None) -> Recorded:
    """:func:`functional.evaluate.run`, and each resolution's values kept as :attr:`Recorded.values`."""
    evaluator = Evaluator(binding, base or {}, constants or {}, conforms or {})
    trajectory, outputs, kept = [dict(x0)], [], []
    for given in inputs:
        x, values = evaluator.resolve(trajectory[-1], given)
        trajectory.append(x)
        outputs.append({k: values[k] for k in evaluator.outputs})
        kept.append(values)
    return Recorded(tuple(trajectory), tuple(outputs), tuple(kept))

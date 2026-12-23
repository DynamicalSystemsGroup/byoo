"""Evaluation under a hypothetical status (PC-19, CC-5): the status of one named record is substituted for
one call. Nothing is written: the substitution is a view over the status source the caller hands in."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import TYPE_CHECKING

from byoo.coupling.declaration import Reason
from byoo.coupling.kinds import has, plain, want
from byoo.shown import bounded_text, shown_name, shown_repr

if TYPE_CHECKING:
    from byoo.coupling.evaluate import Evaluator, Finding, Graded


class HypotheticalRefused(ValueError):
    """The substituted status is not in the set; `reason` says what was found and what was required."""

    def __init__(self, reason: Reason):
        self.reason = want(reason, Reason, "the reason", "a reason")
        super().__init__(str(reason))


def overlay(status_of: Callable[[str], str] | None, record: str, status: str):
    """A status source that answers `status` for `record` and defers to `status_of` for every other."""
    record, status = plain(record, "the record"), plain(status, "the status")
    if status_of is not None and not callable(status_of):
        raise ValueError(
            bounded_text(f"the status source: {shown_repr(status_of)}, which is no callable")
        )

    def read(r: str) -> str:
        if issubclass(type(r), str) and str.__eq__(r, record) is True:
            return status
        if status_of is None:
            raise KeyError(shown_name(r))
        return status_of(r)

    return read


def evaluate_as_if(
    evaluator: Evaluator,
    findings: Iterable[Finding],
    status_of: Callable[[str], str] | None,
    record: str,
    status: str,
) -> tuple[Graded, ...]:
    """Evaluate as if `record` had `status`, for this call only."""
    if not has(evaluator, "evaluate"):
        raise ValueError(
            bounded_text(f"the evaluator: {shown_repr(evaluator)}, which cannot evaluate")
        )
    return evaluator.evaluate(findings, status_of, as_if=(record, status))

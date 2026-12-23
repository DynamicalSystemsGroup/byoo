"""Evaluation under a hypothetical status (PC-19, CC-5): the status of one named record is substituted for
one call. Nothing is written: the substitution is a view over the status source the caller hands in."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import TYPE_CHECKING

from byoo.coupling.declaration import Reason
from byoo.coupling.kinds import refused
from byoo.kinds_of import bounded_lines
from byoo.shown import shown_name

if TYPE_CHECKING:
    from byoo.coupling.evaluate import Evaluator, Finding, Graded


class HypotheticalRefused(ValueError):
    """The substituted status is not in the set; `reason` says what was found and what was required."""

    def __init__(self, reason: Reason):
        self.reason = reason
        super().__init__(bounded_lines([str(reason)], "reasons"))


def overlay(status_of: Callable[[str], str] | None, record: str, status: str):
    """A status source that answers `status` for `record` and defers to `status_of` for every other."""

    def read(r: str) -> str:
        if r == record:
            return status
        if status_of is None:
            raise KeyError(shown_name(r))
        try:
            return status_of(r)
        except TypeError as error:
            if callable(status_of):  # a collaborator that raised: its own error passes by
                raise
            raise refused(error, "the status source", status_of, "which is not callable") from None

    return read


def evaluate_as_if(
    evaluator: Evaluator,
    findings: Iterable[Finding],
    status_of: Callable[[str], str] | None,
    record: str,
    status: str,
) -> tuple[Graded, ...]:
    """Evaluate as if `record` had `status`, for this call only."""
    try:
        evaluate = evaluator.evaluate
    except AttributeError as error:
        raise refused(error, "the evaluator", evaluator, "which cannot evaluate") from None
    return evaluate(findings, status_of, as_if=(record, status))

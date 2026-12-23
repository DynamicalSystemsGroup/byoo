"""What a call of the coupling part does when it is handed a value of the wrong kind: the raise the interpreter made
becomes one bounded reason.

A value is never judged by looking first: a collaborator (a status source, an evaluator, an ordered set, a finding, a
pair) is simply called, as it always was, and a value that is not what its place needs makes the call raise (an
attribute that is missing, a value that is no callable or no iterable, a name that is not in a tuple). That raise is
caught at the one call that made it and re-raised as an error of the SAME class (a subclass of it: every old
`except` still catches it) whose text is one printable line of at most the bound, the value shown by `byoo.shown` and
never by a method of its own. A raise by the code of a collaborator is the author's: it passes by as it came
(`byoo.kinds_of.raised_by` tells the two apart). Element held: the well-formedness of what a call is handed (CC-9).
"""

from __future__ import annotations

from byoo.kinds_of import kept_as, raised_by
from byoo.shown import bounded_text, shown_list, shown_repr


def refused(error: BaseException, what: str, value: object, problem: str, frames: int = 1):
    """Called in an `except`: the error to raise in its place, `what: value, problem` as one bounded line.

    When `error` was raised by Python code a collaborator wrote it is raised again as it came."""
    if not raised_by(error, frames):
        raise error
    return kept_as(error, bounded_text(f"{what}: {shown_repr(value)}, {problem}"))


def missed(error: BaseException, what: str, probes: tuple, names: object):
    """As `refused`, for a search of `probes` in `names` that raised: a name that is not there (a `ValueError`) or a
    collection that cannot be searched for it (the other classes)."""
    if not raised_by(error, 1):
        raise error
    probe = " and ".join(shown_repr(p) for p in probes)
    if isinstance(error, ValueError):
        text = f"{what} {probe}, which is not in {shown_list(names, '()')}"
    else:
        text = f"{what} {probe} in {shown_repr(names)}, which cannot be searched for it"
    return kept_as(error, bounded_text(text))

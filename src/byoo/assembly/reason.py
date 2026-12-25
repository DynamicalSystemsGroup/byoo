"""The rejection reason of assembly: what was found, where, and what is required (PC-25 form).

There is one reason type for every check, defined once where check 1 was built (`byoo.process.assembly`, WP5a:
a `Rejection` and the `AssemblyError` that holds every one found) and imported here by the checks of the
domain, the pair and the tiers, so that the composing entry (`byoo.assembly`) reports them all alike. A
rejection carries its code (an `RR-n` of `docs/contracts/assembly-checks.md`) and three parts: the offending
declaration quoted, the place (the check, the ontology and the id or name of the declaration, heading first)
and the condition it had to meet. A check reports every reason it finds, so a run yields a tuple of them.
"""

from byoo.bounded import bound_texts
from byoo.process.assembly import AssemblyError, Rejection

__all__ = ["AssemblyError", "Rejection", "reason"]


def reason(rr: str, found: object, where: object, required: object) -> Rejection:
    """The reason `rr` with its three parts as the assembly checks word them, each shown through `byoo.shown` and
    all three bounded together (`byoo.bounded.bound_texts`): a part is at most `TEXT_BOUND` characters on one
    printable line, whatever name the declaration holds. A part already within bounds is the same text."""
    found, where, required = bound_texts(found, where, required)  # type: ignore[assignment]
    return Rejection(rr, found, where, required)  # type: ignore[arg-type]

"""The name check of check 1 of assembly: does a name pick out one declaration? (RR-74; AX-1, AX-2, AX-5)

A role, a stage and an action are each named, and every other declaration refers to them by name (a decider,
a transition end, an admissibility entry, a permission rule), so a name declared twice leaves those references
ambiguous. The check reads a `ProcessOntology` and reports every name declared more than once among the roles,
the stages and the actions, each as its own reason. It judges form and not policy: any names are accepted if
each is declared once. (The guard and reader names a pairing supplies are the pair check's, RR-75.)
"""

from __future__ import annotations

from collections import Counter

from byoo.assembly.reason import Rejection, reason
from byoo.process import ProcessOntology
from byoo.process.assembly import WHERE  # part of check 1
from byoo.process.kinds import process_kinds
from byoo.shown import quoted, shown_name


def check_names(ontology: ProcessOntology) -> tuple[Rejection, ...]:
    """Every reason `ontology` is refused for a repeated name, in the order roles, stages, actions."""
    wrong = process_kinds(ontology, (), WHERE, reason)
    if wrong:
        return wrong
    out: list[Rejection] = []
    for what, names in (
        ("role", [r.name for r in ontology.roles]),
        ("stage", list(ontology.stages)),
        ("action", [a.name for a in ontology.actions]),
    ):
        for name, n in Counter(names).items():
            if n > 1:
                out.append(
                    reason(
                        "RR-74",
                        f"{n} {what}s declared with the name {quoted(name)}",
                        f"{WHERE}{what} {shown_name(name)}",
                        f"each {what} name declared once",
                    )
                )
    return tuple(out)

"""SCAT's pairing, taken whole as one bundle that the base's composing entry accepts.

`PAIRING` is what SCAT declares, brought together and nothing more: its process instance (`process/instance.py`,
the stages, status changes, admissibility and permission rules), the reader functions it supplies, its domain
ontology (the TBox as `scat.ttl` declares it, with the check rules of `checks/rules.ini` and the requirement of
each field that `coupling.ini` grades by status), its coupling declarations (`coupling.py`), the guards and
operations it supplies, and its tier set (PC-28). The bundle is handed to `byoo.assembly.check` and `assemble`; it holds
no rule of its own, so what the entry accepts is SCAT's.

SCAT's tiers are `error`, which blocks, and `warning`, which does not and only advises. No tier is waivable and
there is no waiver rule (PC-29): SCAT has no waiver and no new tier behaviour, and this bundle adds none.

What SCAT's loader keeps none of is stated here: how a page is identified (by its name in the vault), and the
role name and cardinality of a reference (the field's own key; exactly one when the type requires the field and
any otherwise, which the adapter `declaration_from` reads from the requirement). All 32 rules of `rules.ini` are declared to assembly, none left out. The rules recorded there as exceptions
(a kind that no domain contract names: the written form of a record, the configuration, and the rest) are declared
as constraints of their recorded kind, and the declaration carries the exceptions as `rules.ini` records them, each
with its reason, so that they are judged like any other rule (the kinds the base accepts as exceptions are
`byoo.assembly.domain.DECLARED_EXCEPTIONS`). Three of them are graded by status through a coupling that names them.
"""

from dataclasses import replace

from byoo.assembly import Pairing
from byoo.assembly.domain import (
    Completeness,
    Constraint,
    DomainDeclaration,
    declaration_from,
)
from byoo.assembly.pair import Ask, GuardDecl, PairDeclaration
from byoo.assembly.tiers import TierDecl, TierDeclaration
from byoo.domain import KINDS, load_domain
from byoo.process import Effect
from rdflib import Graph

import scat_tools
from scat_tools import coupling
from scat_tools.checks.problem import REGISTRY
from scat_tools.ops.status import GUARDS
from scat_tools.process import instance
from scat_tools.process import readers as process_readers
from scat_tools.tbox import SCAT, ttl_text

IDENTITY = "by the page's name in the vault"
"""How a page is identified (the domain contract's identity statement): the loader keeps no identity statement."""

TIERS = TierDeclaration(
    tiers=(
        TierDecl("error", blocks=True, waivable=False, advisory=False),
        TierDecl("warning", blocks=False, waivable=False, advisory=True),
    ),
    waiver_rules=(),
)
"""SCAT's tiers, strictest first: no tier is waivable and no waiver rule is declared."""

_FAMILIES = tuple(k for k in KINDS if k.startswith("completeness-"))

# What each function SCAT supplies asks of the domain side.
_ASKS = {
    instance.DONE_CHECK: (Ask("findings-of-scope", status=instance.TOP),),
    process_readers.NARRATIVES_DONE: (
        Ask("count-by-status", status=instance.TOP, status_type="narrative"),
        Ask("findings-of-scope"),
    ),
}


def _domain() -> DomainDeclaration:
    loaded = load_domain(Graph().parse(data=ttl_text(), format="turtle"), SCAT)
    base = declaration_from(loaded)
    types = tuple(replace(t, identity=IDENTITY) for t in base.types)

    def pairs(type_keys, field_keys):
        return tuple((t, f) for t in type_keys for f in field_keys)

    constraints, completeness = [], []
    for r in REGISTRY.rules.values():
        if r.kind in _FAMILIES:
            completeness.append(Completeness(r.id, r.kind, tuple(r.types), r.tier))
        else:  # a kind the base checks, or an exception `rules.ini` records with its reason: none is left out
            constraints.append(
                Constraint(
                    r.id,
                    r.kind,
                    r.tier,
                    r.sense,
                    tuple(r.types),
                    pairs(r.types, r.fields),
                    tuple(r.edge_types),
                    reason=r.note if r.kind in REGISTRY.exceptions else None,
                )
            )
    for c in coupling.COUPLINGS:  # the requirement of a field, graded by status (`field:<key>`)
        if c.constraint.startswith("field:") and all(k.id != c.constraint for k in constraints):
            key = c.constraint.removeprefix("field:")
            own = coupling.FACTS.constraints[c.constraint]
            having = tuple(t.key for t in loaded.record_types.values() if t.field(key))
            constraints.append(
                Constraint(
                    c.constraint,
                    "field-presence",
                    own.tier,
                    own.sense,
                    having,
                    pairs(having, (key,)),
                )
            )
    return replace(
        base,
        exceptions=dict(REGISTRY.exceptions),
        types=types,
        constraints=tuple(constraints),
        completeness=tuple(completeness),
    )


def _pair() -> PairDeclaration:
    actions = instance.ontology().actions
    operations = frozenset(
        a.name
        for a in actions
        if a.effect is Effect.RECORD and callable(getattr(scat_tools, a.name, None))
    )
    guards = tuple(GuardDecl(n, "guard", _ASKS[n]) for n in GUARDS.names())
    guards += tuple(GuardDecl(n, "reader", _ASKS[n]) for n in process_readers.REGISTRY.names())
    state = tuple((t, "status") for t in instance.STATUS_SCHEME.record_types)
    return PairDeclaration(
        state_fields=state,
        operations=operations,
        guards=guards,
        couplings=coupling.COUPLINGS,
    )


def pairing() -> Pairing:
    """SCAT's pairing, built afresh from SCAT's own declarations."""
    return Pairing(
        process=instance.ontology(),
        domain=_domain(),
        tiers=TIERS,
        pair=_pair(),
        readers=process_readers.REGISTRY.names(),
    )


PAIRING = pairing()

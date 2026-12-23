"""The cases of `test_process_scaling.py` and `test_process_scaling_equivalence.py`: large and small process
declarations, and the check each one is run through.

`SCALING` maps a family of declarations to the builder of one case: `build(n)` makes a declaration of about `n`
entries of the kind the family stresses and returns the call that checks it. `findings(check)` is a check's
reasons as the lines of text, in the order found, so that two runs are compared by text and by order. The module
reads nothing outside the base and is imported by the child process of the scaling cases.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
import random
import sys
from collections.abc import Callable

from byoo.assembly import Pairing, check
from byoo.assembly.attributes import check_attributes
from byoo.assembly.domain import Completeness, Constraint, DomainDeclaration, TypeDecl
from byoo.assembly.names import check_names
from byoo.assembly.pair import Ask, GuardDecl, PairDeclaration, check_pair
from byoo.assembly.tiers import TierDecl, TierDeclaration, check_tiers
from byoo.process import (
    ANY,
    REQUIRED_KEYS,
    Action,
    AdmissibilityEntry,
    Attachment,
    Attribute,
    Attribution,
    Citation,
    CitationKind,
    Direction,
    Effect,
    Enforcement,
    Exemption,
    PermissionRule,
    PredicateKind,
    ProcessOntology,
    Role,
    RoleKind,
    StatusChange,
    StatusScheme,
    Transition,
    check_process,
)
from byoo.tiers import WaiverRule

PERSON = Role("p", RoleKind.PERSON)
MACHINE = Role("m", RoleKind.MACHINE)


def findings(found) -> list[str]:
    """The reasons of a check as text, in the order found."""
    return [str(r) for r in found]


def _answers() -> tuple[Attribute, ...]:
    """The four required keys, each declared silent with its reason."""
    return tuple(Attribute(k, silent=True, reason="none") for k in REQUIRED_KEYS)


def _move(i: int, a: str = "a", b: str = "b", decider: str = "p", **kw) -> Transition:
    return Transition(
        f"t{i}",
        a,
        b,
        kw.pop("trigger", PredicateKind.PERSON),
        decider,
        Direction.FORWARD,
        **kw,
    )


def _transition_ids(n: int) -> Callable[[], object]:
    o = ProcessOntology(
        roles=(PERSON,),
        unrecorded="a",
        stages=("b",),
        transitions=tuple(_move(i) for i in range(n)),
    )
    return lambda: check_process(o)


def _status_change_ids(n: int) -> Callable[[], object]:
    o = ProcessOntology(
        roles=(PERSON,),
        status_changes=tuple(StatusChange(f"c{i}", "x", "y", "p") for i in range(n)),
    )
    return lambda: check_process(o)


def _reach_reverse(n: int) -> Callable[[], object]:
    """A chain of stages whose transitions are listed from the far end back to the unrecorded stage."""
    stages = tuple(f"s{i}" for i in range(n))
    moves = [_move(i, f"s{i - 1}", f"s{i}") for i in range(n - 1, 0, -1)]
    moves.append(_move(0, "u", "s0"))
    o = ProcessOntology(roles=(PERSON,), unrecorded="u", stages=stages, transitions=tuple(moves))
    return lambda: check_process(o)


def _reach_any(n: int) -> Callable[[], object]:
    """Many transitions that enter any stage, once the unrecorded stage is left."""
    stages = tuple(f"s{i}" for i in range(n))
    moves = [_move(0, "u", "s0")] + [_move(i, "s0", ANY) for i in range(1, n)]
    o = ProcessOntology(roles=(PERSON,), unrecorded="u", stages=stages, transitions=tuple(moves))
    return lambda: check_process(o)


def _reach_from_any(n: int) -> Callable[[], object]:
    """Many transitions that leave any stage, listed against the order of their entering."""
    stages = tuple(f"s{i}" for i in range(n))
    moves = [_move(i, ANY, f"s{i}") for i in range(n - 1, -1, -1)]
    o = ProcessOntology(roles=(PERSON,), stages=stages, transitions=tuple(moves))
    return lambda: check_process(o)


def _field_names(n: int) -> Callable[[], object]:
    """One type whose status sets each name another field."""
    o = ProcessOntology(
        status_schemes=tuple(StatusScheme(("T",), ("v",), "v", None, f"f{i}") for i in range(n))
    )
    return lambda: check_process(o)


def _attachments(n: int) -> Callable[[], object]:
    act = Action("go", Effect.READ, attachments=tuple(Attachment(f"n{i}") for i in range(n)))
    o = ProcessOntology(actions=(act,))
    return lambda: check_process(o)


def _decider_any(n: int) -> Callable[[], object]:
    """Moves decided by any role, among n roles of which only the last is a person's."""
    o = ProcessOntology(
        roles=(
            *(Role(f"r{i}", RoleKind.MACHINE) for i in range(n - 1)),
            Role("last", RoleKind.PERSON),
        ),
        unrecorded="a",
        stages=("b",),
        transitions=tuple(_move(i, decider=ANY) for i in range(n)),
    )
    return lambda: check_process(o)


def _signed_moves(n: int) -> Callable[[], object]:
    """Machine-decided moves of a process whose actions of that effect attest nothing."""
    o = ProcessOntology(
        roles=(MACHINE,),
        unrecorded="a",
        stages=("b",),
        transitions=tuple(
            _move(i, trigger=PredicateKind.DETECT, decider="m", predicate="r") for i in range(n)
        ),
        status_changes=tuple(StatusChange(f"c{i}", "x", "y", "m") for i in range(n)),
        actions=tuple(Action(f"a{i}", Effect.STAGE) for i in range(n)),
    )
    return lambda: check_process(o, ("r",))


def _readers(n: int) -> Callable[[], object]:
    names = tuple(f"r{i}" for i in range(n))
    o = ProcessOntology(
        roles=(MACHINE,),
        unrecorded="a",
        stages=("b",),
        transitions=tuple(
            _move(i, trigger=PredicateKind.DETECT, decider="m", predicate=names[i])
            for i in range(n)
        ),
    )
    return lambda: check_process(o, names)


def _actions(n: int) -> tuple[Action, ...]:
    return tuple(Action(f"a{i}", Effect.READ) for i in range(n))


def _admissibility(n: int) -> Callable[[], object]:
    o = ProcessOntology(
        actions=_actions(n), admissibility=tuple(AdmissibilityEntry(f"a{i}") for i in range(n))
    )
    return lambda: check_process(o)


def _exemptions(n: int) -> Callable[[], object]:
    o = ProcessOntology(
        actions=_actions(n),
        status_schemes=(StatusScheme(("T",), ("s0",), "s0"),),
        exemptions=tuple(Exemption(f"a{i}", "s0") for i in range(n)),
    )
    return lambda: check_process(o)


def _permissions(n: int) -> Callable[[], object]:
    o = ProcessOntology(
        roles=tuple(Role(f"r{i}", RoleKind.PERSON) for i in range(n)),
        actions=_actions(n),
        permissions=tuple(PermissionRule(f"r{i}", f"a{i}") for i in range(n)),
    )
    return lambda: check_process(o)


def _always_admissible(n: int) -> Callable[[], object]:
    o = ProcessOntology(
        actions=_actions(n), always_admissible=frozenset(f"a{i}" for i in range(0, 2 * n, 2))
    )
    return lambda: check_process(o)


def _status_values(n: int) -> Callable[[], object]:
    values = tuple(f"v{i}" for i in range(n))
    o = ProcessOntology(
        status_schemes=(StatusScheme(("T",), values + values[:5], "v0", "v0"),),
        status_changes=(StatusChange("c", "v1", ANY, "p"),),
        roles=(PERSON,),
    )
    return lambda: check_process(o)


def _status_schemes(n: int) -> Callable[[], object]:
    o = ProcessOntology(
        status_schemes=tuple(
            StatusScheme((f"T{i}",), (f"v{i}", f"w{i}"), f"v{i}") for i in range(n)
        ),
        status_changes=tuple(StatusChange(f"c{i}", f"v{i}", f"w{i}", "p") for i in range(n)),
        roles=(PERSON,),
    )
    return lambda: check_process(o)


def _names(n: int) -> Callable[[], object]:
    o = ProcessOntology(
        roles=tuple(Role(f"r{i}", RoleKind.PERSON) for i in range(n)),
        stages=tuple(f"s{i}" for i in range(n)),
        actions=_actions(n),
    )
    return lambda: check_names(o)


def _tiers_and_rules(n: int) -> tuple[TierDeclaration, ProcessOntology]:
    just = Attachment("j", Attribution.REQUIRED, lands=True)
    actions = tuple(Action(f"a{i}", Effect.PROCESS_RECORD, attachments=(just,)) for i in range(n))
    rules = tuple(WaiverRule(f"t{i}", f"a{i}", "j", None, "c", "r") for i in range(n))
    tiers = tuple(TierDecl(f"t{i}", True, True, False) for i in range(n))
    return TierDeclaration(tiers, rules), ProcessOntology(actions=actions)


def _waiver_rules(n: int) -> Callable[[], object]:
    decl, o = _tiers_and_rules(n)
    return lambda: check_tiers(decl, o)


def _waiver_rules_shared(n: int) -> Callable[[], object]:
    """Every waiver rule names the one action, which declares n attachments."""
    attachments = (
        *(Attachment(f"x{i}") for i in range(n)),
        Attachment("j", Attribution.REQUIRED, lands=True),
    )
    o = ProcessOntology(actions=(Action("go", Effect.PROCESS_RECORD, attachments=attachments),))
    tiers = tuple(TierDecl(f"t{i}", True, True, False) for i in range(n))
    rules = tuple(WaiverRule(f"t{i}", "go", "j", f"x{i}", "c", "r") for i in range(n))
    decl = TierDeclaration(tiers, rules)
    return lambda: check_tiers(decl, o)


def _attribute(cites: list[Citation]) -> tuple[Attribute, ...]:
    return (*_answers(), Attribute("more", "answer", tuple(cites)))


def _cites(kind: CitationKind, n: int, names: Callable[[int], tuple[str, ...]]) -> list[Citation]:
    return [Citation(kind.value, names(i)) for i in range(n)]


def _citation_case(kind: CitationKind) -> Callable[[int], Callable[[], object]]:
    def build(n: int) -> Callable[[], object]:
        tiers = TierDeclaration()
        if kind == CitationKind.ROLE:
            parts = {"roles": tuple(Role(f"r{i}", RoleKind.PERSON) for i in range(n))}
            cites = _cites(kind, n, lambda i: (f"r{i}",))
        elif kind == CitationKind.ACTION:
            parts = {"actions": _actions(n)}
            cites = _cites(kind, n, lambda i: (f"a{i}",))
        elif kind == CitationKind.ATTACHMENT:
            acts = tuple(
                Action(f"a{i}", Effect.READ, attachments=(Attachment("j"),)) for i in range(n)
            )
            parts = {"actions": acts}
            cites = _cites(kind, n, lambda i: (f"a{i}", "j"))
        elif kind == CitationKind.STAGE:
            parts = {"stages": tuple(f"s{i}" for i in range(n))}
            cites = _cites(kind, n, lambda i: (f"s{i}",))
        elif kind == CitationKind.TRANSITION:
            parts = {
                "roles": (PERSON,),
                "unrecorded": "a",
                "stages": ("b",),
                "transitions": tuple(_move(i) for i in range(n)),
            }
            cites = _cites(kind, n, lambda i: (f"t{i}",))
        elif kind == CitationKind.STATUS_CHANGE:
            parts = {
                "roles": (PERSON,),
                "status_changes": tuple(StatusChange(f"c{i}", "x", "y", "p") for i in range(n)),
            }
            cites = _cites(kind, n, lambda i: (f"c{i}",))
        elif kind == CitationKind.PERMISSION_RULE:
            parts = {
                "roles": tuple(Role(f"r{i}", RoleKind.PERSON) for i in range(n)),
                "actions": _actions(n),
                "permissions": tuple(PermissionRule(f"r{i}", f"a{i}") for i in range(n)),
            }
            cites = _cites(kind, n, lambda i: (f"r{i}", f"a{i}"))
        elif kind == CitationKind.ADMISSIBILITY_ENTRY:
            parts = {
                "actions": _actions(n),
                "admissibility": tuple(AdmissibilityEntry(f"a{i}") for i in range(n)),
            }
            cites = _cites(kind, n, lambda i: (f"a{i}",))
        elif kind == CitationKind.TIER:
            tiers = TierDeclaration(tuple(TierDecl(f"t{i}", True, False, False) for i in range(n)))
            parts = {}
            cites = _cites(kind, n, lambda i: (f"t{i}",))
        else:  # a waiver rule is named by its tier
            tiers = TierDeclaration(
                tuple(TierDecl(f"t{i}", True, True, False) for i in range(n)),
                tuple(f"t{i}" for i in range(n)),
            )
            parts = {}
            cites = _cites(kind, n, lambda i: (f"t{i}",))
        o = ProcessOntology(**parts, attributes=_attribute(cites))
        return lambda: check_attributes(o, tiers)

    return build


def _cites_shared_action(n: int) -> Callable[[], object]:
    """Every citation names an attachment of the one action, which declares n attachments."""
    action = Action("go", Effect.READ, attachments=tuple(Attachment(f"x{i}") for i in range(n)))
    cites = [Citation("attachment", ("go", f"x{i}")) for i in range(n)]
    o = ProcessOntology(actions=(action,), attributes=_attribute(cites))
    return lambda: check_attributes(o, TierDeclaration())


def _domain(types: tuple[str, ...] = ("T",), **parts) -> DomainDeclaration:
    return DomainDeclaration(types=tuple(TypeDecl(t) for t in types), **parts)


def _pair_asks(n: int) -> Callable[[], object]:
    """One guard asking at n statuses (none of a named type) of a process whose sets hold n statuses."""
    values = tuple(f"v{i}" for i in range(n))
    o = ProcessOntology(status_schemes=(StatusScheme(("T",), values, "v0"),))
    guard = GuardDecl("g", asks=tuple(Ask("count-by-status", status=v) for v in values))
    pair = PairDeclaration(guards=(guard,))
    return lambda: check_pair(o, _domain(), TierDeclaration(), pair)


def _asks_missing(n: int, values: int, status_type: str | None) -> Callable[[], object]:
    """n asks at statuses that no set holds, of a process whose sets hold `values` statuses: each is a reason."""
    names = tuple(f"v{i}" for i in range(values))
    o = ProcessOntology(status_schemes=(StatusScheme(("T",), names, "v0"),))
    asks = tuple(Ask("count-by-status", status=f"zz{i}", status_type=status_type) for i in range(n))
    pair = PairDeclaration(guards=(GuardDecl("g", asks=asks),))
    return lambda: check_pair(o, _domain(), TierDeclaration(), pair)


def _pair_asks_miss(n: int) -> Callable[[], object]:
    return _asks_missing(n, 2_000, None)


def _pair_asks_miss_typed(n: int) -> Callable[[], object]:
    return _asks_missing(n // 2, 20_000, "T")


def _pair_tier_miss(n: int) -> Callable[[], object]:
    """n tiers on the process side, n domain constraints that name a tier that is none of them."""
    tiers = TierDeclaration(tuple(TierDecl(f"t{i}", True, False, False) for i in range(n)))
    domain = _domain(
        constraints=tuple(Constraint(f"c{i}", "required", "zz", "soft") for i in range(n))
    )
    return lambda: check_pair(ProcessOntology(), domain, tiers, PairDeclaration())


def _pair_guards(n: int) -> Callable[[], object]:
    guards = tuple(GuardDecl(f"g{i}") for i in range(n))
    moves = tuple(_move(i, guard=f"g{i}") for i in range(n))
    o = ProcessOntology(roles=(PERSON,), unrecorded="a", stages=("b",), transitions=moves)
    return lambda: check_pair(o, _domain(), TierDeclaration(), PairDeclaration(guards=guards))


def _whole(n: int) -> Callable[[], object]:
    """Every kind of declaration at n entries, in one ontology, through the whole of check 1."""
    stages = tuple(f"s{i}" for i in range(n))
    att = Attachment("j", Attribution.REQUIRED, lands=True)
    o = ProcessOntology(
        roles=(PERSON, MACHINE),
        unrecorded="u",
        stages=stages,
        transitions=tuple(
            [_move(0, "u", "s0")] + [_move(i, f"s{i - 1}", f"s{i}") for i in range(n - 1, 0, -1)]
        ),
        status_schemes=(StatusScheme(("T",), tuple(f"v{i}" for i in range(n)), "v0"),),
        status_changes=tuple(StatusChange(f"c{i}", f"v{i}", ANY, "p") for i in range(n)),
        actions=tuple(Action(f"a{i}", Effect.READ, attachments=(att,)) for i in range(n)),
        admissibility=tuple(AdmissibilityEntry(f"a{i}", f"s{i}", f"v{i}") for i in range(n)),
        permissions=tuple(PermissionRule("p", f"a{i}") for i in range(n)),
        attributes=_answers(),
    )
    pairing = Pairing(o, _domain(), TierDeclaration())
    return lambda: check(pairing).check1


SCALING: dict[str, Callable[[int], Callable[[], object]]] = {
    "transition-ids": _transition_ids,
    "status-change-ids": _status_change_ids,
    "reach-reverse": _reach_reverse,
    "reach-any": _reach_any,
    "reach-from-any": _reach_from_any,
    "field-names": _field_names,
    "attachments": _attachments,
    "decider-any": _decider_any,
    "signed-moves": _signed_moves,
    "readers": _readers,
    "admissibility": _admissibility,
    "exemptions": _exemptions,
    "permissions": _permissions,
    "always-admissible": _always_admissible,
    "status-values": _status_values,
    "status-schemes": _status_schemes,
    "names": _names,
    "waiver-rules": _waiver_rules,
    "waiver-rules-shared-action": _waiver_rules_shared,
    "cites-shared-action": _cites_shared_action,
    **{f"cites-{k.value.replace(' ', '-')}": _citation_case(k) for k in CitationKind},
    "pair-asks": _pair_asks,
    "pair-asks-miss": _pair_asks_miss,
    "pair-asks-miss-typed": _pair_asks_miss_typed,
    "pair-tier-miss": _pair_tier_miss,
    "pair-guards": _pair_guards,
    "whole": _whole,
}


# ---- equivalence: findings of small declarations, to be equal to those of the code before the change ----

_SEEDS = range(80)
_POOL = ("a", "b", "c", "d", "e", "u", ANY, "zz")
_MIXED = ("p", "m", "x", ANY, "")


def _pick(rng: random.Random, pool: tuple, none: bool = False):
    return None if none and rng.random() < 0.2 else rng.choice(pool)


def _some(rng: random.Random, make: Callable[[int], object], most: int = 7) -> tuple:
    return tuple(make(i) for i in range(rng.randint(0, most)))


def random_pairing(seed: int) -> Pairing:
    """A small pairing whose every name is a text and every flag a bool, with the faults of form the checks look
    for (repeated ids and names, names that resolve to nothing, a stage no move enters, field names that differ,
    attestations decided by machines, asks at statuses of no set). The same seed gives the same pairing."""
    rng = random.Random(seed)
    ids = tuple(f"t{i}" for i in range(4))
    roles = tuple(
        Role(rng.choice(("p", "m", "q", "p")), rng.choice((*RoleKind, "person", "robot")))
        for _ in range(rng.randint(0, 4))
    )
    att = lambda _: Attachment(
        rng.choice(("j", "k", "actor", "j")),
        rng.choice((*Attribution, "maybe")),
        rng.random() < 0.5,
        rng.random() < 0.5,
        rng.random() < 0.4,
    )
    actions = _some(
        rng,
        lambda i: Action(
            rng.choice(("go", "do", "go", f"a{i}")),
            rng.choice((*Effect, "other")),
            rng.choice((*Attribution, "maybe")),
            tuple(rng.sample(("T", "U", "V"), rng.randint(0, 2))),
            _some(rng, att, 4),
            rng.random() < 0.5,
            rng.random() < 0.5,
        ),
    )
    values = ("s0", "s1", "s2", "s0", "s3")
    schemes = _some(
        rng,
        lambda i: StatusScheme(
            tuple(rng.sample(("T", "U", "V"), rng.randint(0, 2))),
            tuple(rng.choice(values) for _ in range(rng.randint(0, 5))),
            rng.choice(values),
            _pick(rng, values, True),
            rng.choice(("status", "status", "state", "type", " ", "x" * 130, "grade")),
        ),
        3,
    )
    o = ProcessOntology(
        roles=roles,
        unrecorded=_pick(rng, _POOL, True),
        stages=tuple(rng.choice(_POOL[:6]) for _ in range(rng.randint(0, 6))),
        transitions=_some(
            rng,
            lambda i: Transition(
                rng.choice(ids),
                rng.choice(_POOL),
                rng.choice(_POOL),
                rng.choice((*PredicateKind, "other")),
                rng.choice(_MIXED),
                rng.choice((*Direction, "sideways")),
                rng.choice(("", "r1", "r2")),
                _pick(rng, ("g1", "g2"), True),
            ),
            9,
        ),
        status_schemes=schemes,
        status_changes=_some(
            rng,
            lambda i: StatusChange(
                rng.choice(("c0", "c1", "c2")),
                rng.choice((*values, ANY, "zz")),
                rng.choice((*values, ANY, "zz")),
                rng.choice(_MIXED),
                _pick(rng, ("g1", "g2"), True),
            ),
        ),
        actions=actions,
        admissibility=_some(
            rng,
            lambda i: AdmissibilityEntry(
                rng.choice(("go", "do", "zz")),
                _pick(rng, _POOL, True),
                _pick(rng, (*values, "zz"), True),
            ),
        ),
        exemptions=_some(
            rng, lambda i: Exemption(rng.choice(("go", "do", "zz")), rng.choice((*values, "zz")))
        ),
        always_admissible=frozenset(rng.sample(("go", "do", "zz", "yy"), rng.randint(0, 3))),
        permissions=_some(
            rng,
            lambda i: PermissionRule(
                rng.choice(("p", "m", ANY, "zz")),
                rng.choice(("go", "do", "zz")),
                rng.random() < 0.5,
                "",
                _pick(rng, (*values, "zz"), True),
                _pick(rng, _POOL, True),
                rng.choice((*Enforcement, "never")),
                _pick(rng, (*values, "zz"), True),
            ),
            6,
        ),
        attributes=_some(rng, _attribute_of(rng), 6),
    )
    tiers = TierDeclaration(
        tuple(
            TierDecl(
                rng.choice(("t1", "t2", "t3")), *(rng.choice((True, False, None)) for _ in range(3))
            )
            for _ in range(rng.randint(0, 4))
        ),
        _some(
            rng,
            lambda i: (
                rng.choice(("t1", "t2", "t9"))
                if rng.random() < 0.4
                else WaiverRule(
                    rng.choice(("t1", "t2", "t3")),
                    _pick(rng, ("go", "do", "zz"), True),
                    _pick(rng, ("j", "k", "zz"), True),
                    _pick(rng, ("j", "k"), True),
                    _pick(rng, ("c", None)),
                    _pick(rng, ("r", None)),
                )
            ),
            4,
        ),
    )
    domain = _domain(
        ("T", "U"),
        constraints=_some(
            rng,
            lambda i: Constraint(
                rng.choice(("c1", "c2", "c3")),
                "required",
                _pick(rng, ("t1", "t2", "t9", " "), True),
                rng.choice(("hard", "soft")),
            ),
            4,
        ),
        completeness=_some(
            rng,
            lambda i: Completeness(
                rng.choice(("k1", "k2")),
                "completeness-types",
                ("T",),
                _pick(rng, ("t1", "t3"), True),
            ),
            3,
        ),
    )
    guards = _some(
        rng,
        lambda i: GuardDecl(
            rng.choice(("g1", "g2", "r1")),
            rng.choice(("guard", "reader")),
            _some(
                rng,
                lambda j: Ask(
                    rng.choice(("count-by-status", "findings-of-check", "bogus")),
                    _pick(rng, ("c1", "zz"), True),
                    _pick(rng, (*values, "zz"), True),
                    _pick(rng, ("T", "U"), True),
                ),
                3,
            ),
            rng.random() < 0.2,
        ),
        3,
    )
    pair = PairDeclaration(
        state_fields=(("T", "f"),) if rng.random() < 0.3 else (),
        operations=frozenset(rng.sample(("go", "do"), rng.randint(0, 2))),
        guards=guards,
    )
    return Pairing(o, domain, tiers, pair, rng.sample(("r1", "r2", "r3"), rng.randint(0, 3)))


def _attribute_of(rng: random.Random) -> Callable[[int], Attribute]:
    kinds = (*(k.value for k in CitationKind), "bogus")
    cite = lambda _: Citation(
        rng.choice(kinds),
        tuple(
            rng.choice(("p", "go", "a", "t1", "c1", "j", "t2", "zz"))
            for _ in range(rng.randint(0, 3))
        ),
    )
    return lambda i: Attribute(
        rng.choice((*REQUIRED_KEYS[:3], "more", "more")),
        rng.choice(("", "answer")),
        _some(rng, cite, 3),
        rng.random() < 0.4,
        rng.choice(("", "because")),
    )


def _runs(p: Pairing) -> dict[str, list[str]]:
    """Every check that reads the process declarations, run on `p`, and the whole run (`check`) with its note."""
    out = check(p)
    return {
        "process": findings(check_process(p.process, p.readers)),
        "names": findings(check_names(p.process)),
        "tiers": findings(check_tiers(p.tiers, p.process)),
        "attributes": findings(check_attributes(p.process, p.tiers)),
        "pair": findings(check_pair(p.process, p.domain, p.tiers, p.pair)),
        "check": [*findings(out.reasons), out.note],
    }


def _fixture_pairings() -> dict[str, Pairing]:
    """The shipped pairings, as they are and each with faults added to the declarations the checks group, count
    and walk."""
    from ant_entry import pairing as ant
    from scat_tools import pairing as scat

    out: dict[str, Pairing] = {}
    for name, p in (("scat", scat.PAIRING), ("ant", ant.PAIRING)):
        o = p.process
        out[name] = p
        out[f"{name}-repeat-transition"] = dataclasses.replace(
            p, process=dataclasses.replace(o, transitions=(*o.transitions, *o.transitions[:1]))
        )
        out[f"{name}-repeat-change"] = dataclasses.replace(
            p,
            process=dataclasses.replace(
                o, status_changes=(*o.status_changes, *o.status_changes[:2])
            ),
        )
        out[f"{name}-stranded-stage"] = dataclasses.replace(
            p, process=dataclasses.replace(o, stages=(*o.stages, "stranded"))
        )
        out[f"{name}-other-field"] = dataclasses.replace(
            p,
            process=dataclasses.replace(
                o,
                status_schemes=(
                    *o.status_schemes,
                    *(dataclasses.replace(s, status_field="other") for s in o.status_schemes[:1]),
                ),
            ),
        )
        out[f"{name}-repeat-action"] = dataclasses.replace(
            p, process=dataclasses.replace(o, actions=(*o.actions, *o.actions[:2]))
        )
        out[f"{name}-no-readers"] = dataclasses.replace(p, readers=())
        out[f"{name}-unknown-citation"] = dataclasses.replace(
            p,
            process=dataclasses.replace(
                o,
                attributes=(
                    *o.attributes,
                    Attribute("more", "answer", (Citation("role", ("nobody",)),)),
                ),
            ),
        )
    return out


def random_graph(seed: int) -> ProcessOntology:
    """A small lifecycle: stages, an unrecorded stage or none, and transitions between them, among them some
    that leave or enter any stage and some that name a stage nobody declared. The same seed gives the same graph."""
    rng = random.Random(seed)
    names = tuple(f"s{i}" for i in range(rng.randint(1, 9)))
    pool = (*names, ANY, "zz")
    return ProcessOntology(
        roles=(PERSON,),
        unrecorded=rng.choice((None, "u", names[0])),
        stages=tuple(rng.sample(names, rng.randint(1, len(names)))),
        transitions=tuple(
            _move(i, rng.choice(("u", *pool)), rng.choice(pool)) for i in range(rng.randint(0, 14))
        ),
    )


def asks_missing_case() -> dict[str, list[str]]:
    """Guards that ask at statuses of no set: asks with no status type (every set's statuses are the allowed ones)
    and asks of each type, of a type no set has and at a status of the type, in two guards."""
    o = ProcessOntology(
        status_schemes=(
            StatusScheme(("T",), ("a", "b", "c"), "a"),
            StatusScheme(("U", "V"), ("x", "y"), "x"),
            StatusScheme(("T",), ("a", "d"), "a"),
        )
    )
    asks = tuple(
        Ask("count-by-status", status=status, status_type=kind)
        for kind in (None, "T", "U", "W")
        for status in ("a", "x", "d", "zz", "b")
    )
    guards = (GuardDecl("g", asks=asks), GuardDecl("r", "reader", asks=asks[::-1]))
    pair = PairDeclaration(guards=guards)
    return {"pair": findings(check_pair(o, _domain(), TierDeclaration(), pair))}


def equivalence_cases() -> dict[str, dict[str, list[str]]]:
    """The findings of every case, by case: the shipped pairings with faults, the seeded small pairings and the
    seeded small lifecycles."""
    cases = {name: _runs(p) for name, p in _fixture_pairings().items()}
    cases["asks-missing"] = asks_missing_case()
    cases.update({f"seed-{s}": _runs(random_pairing(s)) for s in _SEEDS})
    cases.update(
        {f"graph-{s}": {"process": findings(check_process(random_graph(s)))} for s in range(120)}
    )
    return cases


def digests(lines: list[str]) -> list[str]:
    """One short digest for each line, so that a record of what a check found holds its texts and its order."""
    return [hashlib.sha256(line.encode()).hexdigest()[:10] for line in lines]


def recorded_cases() -> dict[str, dict[str, list[str]]]:
    """`equivalence_cases`, each line as its digest: the form of the record the code before the change wrote."""
    return {k: {f: digests(v) for f, v in fams.items()} for k, fams in equivalence_cases().items()}


if __name__ == "__main__":  # write the record: `python process_scaling_cases.py <path>`
    with open(sys.argv[1], "w") as handle:
        json.dump(recorded_cases(), handle, indent=0, sort_keys=True)
        handle.write("\n")

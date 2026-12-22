"""The test pairing at the pair level (WP5c R-21): a fixture pairing of its own, built for the tests of this
directory and shared by them. It is not a test module.

Its process is WP5a's test process pairing (`LAB` of `tests/process/test_pairing_permissions.py`, reused and not
repeated) with a status scheme, transitions and a waiver rule added on a copy; its domain is WP5b's shelf
ontology (`tests/domain/data/shelf.ttl`) with rules of its own; its tiers are `gate`, `flag` and `advisory`; and
it declares two coupling constraints. Beside SCAT's pairing it differs in a permission rule, a tier set and a
stage set, and it shares no record type, status, stage, role, tier, rule or coupling name with it.
"""

from __future__ import annotations

import hashlib
import importlib.util
from dataclasses import replace
from pathlib import Path

from rdflib import Namespace

from byoo.assembly import Pairing
from byoo.assembly.domain import Completeness, Constraint, declaration_from
from byoo.assembly.pair import Ask, GuardDecl, PairDeclaration
from byoo.assembly.tiers import TierDecl, TierDeclaration
from byoo.coupling import Coupling, Rung
from byoo.domain import KINDS, Record, load_domain, load_registry, run
from byoo.process import (
    Action,
    Attachment,
    Attribute,
    Attribution,
    Citation,
    Direction,
    Effect,
    PermissionRule,
    PredicateKind,
    StatusScheme,
    Transition,
)
from byoo.tiers import WaiverRule

ROOT = Path(__file__).resolve().parents[2]
SHELF_TTL = ROOT / "tests/domain/data/shelf.ttl"
SHELF = Namespace("https://example.org/shelf#")
LAB_FILE = ROOT / "tests/process/test_pairing_permissions.py"

STATUSES = (
    "rough",
    "review",
    "approved",
    "sealed",
)  # four, so that a threshold can be in the middle
TIERS = ("gate", "flag", "advisory")  # strictest first

RULES = {
    "rules": {
        "LIB-TITLE": {
            "kind": "field-presence",
            "tier": "gate",
            "sense": "hard",
            "types": ["book", "shelf"],
            "fields": ["title"],
        },
        "LIB-GENRE": {
            "kind": "value-in-set",
            "tier": "flag",
            "sense": "soft",
            "types": ["book"],
            "fields": ["genre"],
        },
        "LIB-REVIEWER": {
            "kind": "field-presence",
            "tier": "flag",
            "sense": "soft",
            "types": ["book"],
            "fields": ["reviewer"],
        },
    }
}

# Each record has a flaw of the kind a rule finds.
RECORDS = (
    Record("b1", "book", {"title": " ", "genre": "novel", "shelf": "s1"}),
    Record("b2", "book", {"title": "Emma", "genre": "thriller", "shelf": "s1"}),
    Record("s1", "shelf", {"title": "Wall"}),
)


def base_digest() -> str:
    """A digest of every source file of the base (WP5b's `test_second_rules.py` pattern)."""
    h = hashlib.sha256()
    for p in sorted((ROOT / "src" / "byoo").rglob("*.py")):
        h.update(p.read_bytes())
    return h.hexdigest()


def lab():
    """WP5a's test process pairing and its guards, loaded from its file under a name of its own."""
    spec = importlib.util.spec_from_file_location("wp5a_lab_pairing", LAB_FILE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.LAB, module.GUARDS


def domain():
    return load_domain(SHELF_TTL, SHELF)


def registry():
    return load_registry(RULES, domain(), tiers=TIERS)


def couplings() -> tuple[Coupling, ...]:
    return (
        # a threshold in the middle of the set: in force from `approved` and silent below it
        Coupling(
            "late-reviewer",
            "threshold",
            "LIB-REVIEWER",
            "book",
            reason="a reviewer is asked for once a book is approved",
            threshold="approved",
        ),
        # a ladder over the whole set: silent in draft, advisory under review, the rule's own tier after
        Coupling(
            "genre-by-status",
            "ladder",
            "LIB-GENRE",
            "book",
            reason="the genre matters more the further a book has come",
            ladder=(
                Rung("rough", None),
                Rung("review", "advisory"),
                Rung("approved", "flag"),
            ),
        ),
    )


def process():
    onto, _ = lab()
    return replace(
        onto,
        unrecorded="nowhere",
        transitions=(
            Transition("go", "nowhere", "room", PredicateKind.PERSON, "editor", Direction.START),
            Transition("up", "room", "review", PredicateKind.PERSON, "editor", Direction.FORWARD),
            Transition(
                "back", "review", "room", PredicateKind.PERSON, "editor", Direction.BACKWARD
            ),
        ),
        status_schemes=(StatusScheme(("book",), STATUSES, STATUSES[0]),),
        # WP6b-1: the waiver appends to X_P only, so it takes the effect of only appending process records
        # (P-1) and lists no written type (RR-84 asks types of record and status effects only); WP6b-A6b:
        # it carries the waiver's justification, required and landing in X_P, as its rule names it (RR-85)
        actions=(
            *onto.actions,
            Action(
                "waive",
                Effect.PROCESS_RECORD,
                attachments=(Attachment("justification", Attribution.REQUIRED, lands=True),),
            ),
        ),
        # who may append a waiver is a permission rule (PC-22): the editor alone, enforced by the base
        permissions=(*onto.permissions, PermissionRule("editor", "waive", allow=True)),
        attributes=ATTRIBUTES,
    )


ATTRIBUTES = (
    Attribute(
        "who-acts",
        "Both: three person roles and one machine role, the machine free to take the top status.",
        (Citation("role", ("author",)), Citation("role", ("editor",)), Citation("role", ("bot",))),
    ),
    Attribute(
        "what-is-carried",
        "Sealing a book passes the guard named by the status change; a stub waits for the review stage.",
        (Citation("status change", ("seal",)), Citation("admissibility entry", ("stub",))),
    ),
    Attribute(
        "how-deep",
        "Findings are graded gate, flag and advisory; the editor may waive a flag.",
        (
            Citation("tier", ("gate",)),
            Citation("tier", ("flag",)),
            Citation("permission rule", ("editor", "waive")),
        ),
    ),
    Attribute(
        "what-is-signed",
        silent=True,
        reason="no action of the test pairing declares an attestation",
    ),
)
"""The when-and-why attributes of the test pairing (PC-33), each citing its own declarations."""


def tiers(waivable_rule: bool = True) -> TierDeclaration:
    return TierDeclaration(
        tiers=(
            TierDecl("gate", blocks=True, waivable=False, advisory=False),
            TierDecl("flag", blocks=False, waivable=True, advisory=False),
            TierDecl("advisory", blocks=False, waivable=False, advisory=True),
        ),
        # WP6b-A6b: the rule names its waive action, justification and parameters (PC-29, RR-85)
        waiver_rules=(
            (WaiverRule("flag", "waive", "justification", None, "rule", "record"),)
            if waivable_rule
            else ()
        ),
    )


def pairing(with_coupling: bool = True) -> Pairing:
    reg = registry()
    dom = declaration_from(domain())
    constraints, completeness = [], []
    for r in reg.rules.values():
        if r.kind.startswith("completeness-") and r.kind in KINDS:
            completeness.append(Completeness(r.id, r.kind, tuple(r.types), r.tier))
        else:
            fields = tuple((t, f) for t in r.types for f in r.fields)
            constraints.append(
                Constraint(
                    r.id, r.kind, r.tier, r.sense, tuple(r.types), fields, tuple(r.edge_types)
                )
            )
    dom = replace(dom, constraints=tuple(constraints), completeness=tuple(completeness))
    return Pairing(
        process=process(),
        domain=dom,
        tiers=tiers(),
        pair=PairDeclaration(
            operations=frozenset({"record_edge", "stub", "waive"}),
            guards=(
                GuardDecl(
                    "signed",
                    asks=(
                        Ask(
                            "findings-of-check",
                            check="LIB-REVIEWER",
                            status="sealed",
                            status_type="book",
                        ),
                    ),
                ),
            ),
            couplings=couplings() if with_coupling else (),
        ),
    )


def findings():
    """The findings the base's domain runner gives on `RECORDS`, at the rules' own tiers."""
    return run(registry(), domain(), RECORDS)

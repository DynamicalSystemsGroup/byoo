"""The two pairs the mission R-11 checks run on (WP5c R-28): a domain (X_D) and a process (X_P), with no
coupling declared between them.

1. `shelf-lab`: WP5b's shelf domain (`tests/domain/data/shelf.ttl`) with WP5a's test process pairing (`LAB`
   of `tests/process/test_pairing_permissions.py`). LAB declares no status scheme and no transition, so
   the scheme and the stage transitions are added to a copy of it here; nothing of LAB itself is edited.
2. `garden`: a minimal second pair built in this directory, sharing no name with the first (the base holds
   no ANT, so the second pair is made small and its own).

The data (turtle text, rule declarations) is plain and imports nothing of the base, so a test may read it
without loading `byoo`; `build_pair` imports the base lazily, from whichever `byoo` is first on `sys.path`.
That is how the probe in `factors_probe.py` runs the same pair against a scratch copy of the base.
"""

from __future__ import annotations

import importlib.util
from dataclasses import dataclass
from pathlib import Path

TESTS = Path(__file__).resolve().parents[1]
SHELF_TTL = TESTS / "domain" / "data" / "shelf.ttl"
SHELF_NS = "https://example.org/shelf#"
LAB_FILE = TESTS / "process" / "test_pairing_permissions.py"

# Rule declarations of the two domains. Neither carries a `status` key: no coupling is declared.
SHELF_RULES = {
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
            "tier": "advisory",
            "sense": "soft",
            "types": ["book"],
            "fields": ["genre"],
        },
        "LIB-SHELF": {
            "kind": "reference-resolves",
            "tier": "advisory",
            "sense": "soft",
            "types": ["book"],
            "fields": ["shelf"],
        },
        "LIB-UNIQUE": {
            "kind": "identity-unique",
            "tier": "gate",
            "sense": "hard",
            "types": ["book"],
            "fields": ["title"],
        },
    }
}
SHELF_TIERS = ("gate", "advisory")

GARDEN_NS = "https://example.org/garden#"
GARDEN_TTL = """
@prefix gdn:  <https://example.org/garden#> .
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .

gdn:Plant a owl:Class ; rdfs:label "Plant" ; skos:definition "Something that grows in a plot." ;
    gdn:key "plant" ; gdn:pageDescription "One record per plant." ;
    gdn:requiredField gdn:f-name, gdn:f-habit ; gdn:optionalField gdn:f-plot .

gdn:Plot a owl:Class ; rdfs:label "Plot" ; skos:definition "A patch of ground." ;
    gdn:key "plot" ; gdn:pageDescription "One record per plot." ;
    gdn:requiredField gdn:f-name .

gdn:Field a owl:Class ; rdfs:label "Field" .
gdn:f-name a gdn:Field ; skos:definition "The name." ; gdn:key "name" .
gdn:f-habit a gdn:Field ; skos:definition "How it grows." ;
    gdn:key "habit" ; gdn:valueSet ( "herb" "shrub" "tree" ) .
gdn:f-plot a gdn:Field ; skos:definition "Where it grows." ; gdn:key "plot" ; gdn:targetType "plot" .

gdn:EdgeType a owl:Class ; rdfs:label "Edge type" .
gdn:Shades a owl:ObjectProperty, gdn:EdgeType ;
    rdfs:label "shades" ; gdn:slug "shades" ; gdn:verb "shades" ;
    skos:definition "One plant shades another." ;
    gdn:endpointOrder ( gdn:Plant gdn:Plant ) .
"""
GARDEN_RULES = {
    "rules": {
        "GDN-NAME": {
            "kind": "field-presence",
            "tier": "blocker",
            "sense": "hard",
            "types": ["plant", "plot"],
            "fields": ["name"],
        },
        "GDN-HABIT": {
            "kind": "value-in-set",
            "tier": "note",
            "sense": "soft",
            "types": ["plant"],
            "fields": ["habit"],
        },
        "GDN-PLOT": {
            "kind": "reference-resolves",
            "tier": "note",
            "sense": "soft",
            "types": ["plant"],
            "fields": ["plot"],
        },
        "GDN-UNIQUE": {
            "kind": "identity-unique",
            "tier": "blocker",
            "sense": "hard",
            "types": ["plot"],
            "fields": ["name"],
        },
    }
}
GARDEN_TIERS = ("blocker", "note")

# Records: each has a flaw of the kinds a rule finds, and NO blank value, so a change that blanks a field is
# a change in X_D and the baseline findings are non-empty (the check is not passing on an empty report).
SHELF_RECORDS = (
    ("b1", "book", {"title": "Dune", "genre": "novel", "shelf": "s1", "reviewer": "r1"}),
    ("b2", "book", {"title": "Emma", "genre": "thriller", "shelf": "s9"}),
    ("b3", "book", {"title": "Dune", "genre": "essay"}),
    ("s1", "shelf", {"title": "Wall"}),
    ("r1", "reader", {"title": "Ann"}),
)
GARDEN_RECORDS = (
    ("p1", "plant", {"name": "Basil", "habit": "herb", "plot": "g1"}),
    ("p2", "plant", {"name": "Oak", "habit": "vine", "plot": "g9"}),
    ("p3", "plant", {"name": "Thyme", "habit": "herb"}),
    ("g1", "plot", {"name": "North bed"}),
    ("g2", "plot", {"name": "North bed"}),
)


@dataclass
class Pair:
    """A domain with its rules and records, and a process with its status scheme: no coupling between them."""

    name: str
    domain: object  # byoo.domain.Domain
    declarations: dict
    tiers: tuple[str, ...]
    records: tuple  # of byoo.domain.Record
    onto: object  # byoo.process.ProcessOntology
    guards: object | None  # byoo.process.GuardRegistry or None
    top: str  # the status a planted cross read keys on: the last of the ordered set


def _load_lab():
    """WP5a's test process pairing, loaded from its file under a name of its own (tests/process is not on
    the import path of this directory)."""
    spec = importlib.util.spec_from_file_location("wp5a_pairing_permissions", LAB_FILE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.LAB, mod.GUARDS


def build_pair(name: str) -> Pair:
    import dataclasses

    from rdflib import Graph, Namespace

    from byoo.domain import Record, load_domain
    from byoo.process import (
        ANY,
        Action,
        AdmissibilityEntry,
        Direction,
        Effect,
        PermissionRule,
        PredicateKind,
        ProcessOntology,
        Role,
        RoleKind,
        StatusChange,
        StatusScheme,
        Transition,
    )

    if name == "shelf-lab":
        lab, guards = _load_lab()
        # LAB has stages, actions, permissions and status changes, but no scheme and no transition.
        onto = dataclasses.replace(
            lab,
            unrecorded="nowhere",
            transitions=(
                Transition(
                    "go", "nowhere", "room", PredicateKind.PERSON, "editor", Direction.START
                ),
                Transition(
                    "up", "room", "review", PredicateKind.PERSON, "editor", Direction.FORWARD
                ),
                Transition(
                    "back", "review", "room", PredicateKind.PERSON, "editor", Direction.BACKWARD
                ),
            ),
            status_schemes=(StatusScheme(("book",), ("open", "checked", "sealed"), "open"),),
        )
        domain = load_domain(SHELF_TTL, Namespace(SHELF_NS))
        decl, tiers, rows = SHELF_RULES, SHELF_TIERS, SHELF_RECORDS
    elif name == "garden":
        onto = ProcessOntology(
            roles=(Role("grower", RoleKind.PERSON), Role("sprinkler", RoleKind.MACHINE)),
            unrecorded="unplanted",
            stages=("dormant", "growing", "fruiting"),
            transitions=(
                Transition(
                    "t0", "unplanted", "dormant", PredicateKind.PERSON, "grower", Direction.START
                ),
                Transition(
                    "t1", "dormant", "growing", PredicateKind.PERSON, "grower", Direction.FORWARD
                ),
                Transition(
                    "t2", "growing", "fruiting", PredicateKind.PERSON, "grower", Direction.FORWARD
                ),
                Transition(
                    "t3", "fruiting", "dormant", PredicateKind.PERSON, "grower", Direction.BACKWARD
                ),
            ),
            status_schemes=(
                StatusScheme(("plant",), ("seed", "sprout", "flower", "fruit"), "seed"),
            ),
            status_changes=(
                StatusChange("grow", "seed", "sprout", "grower"),
                StatusChange("bloom", "sprout", "flower", "grower"),
                StatusChange("set", "flower", "fruit", "grower"),
                StatusChange("any", ANY, ANY, "grower"),
            ),
            actions=(
                Action("water", Effect.RECORD),
                Action("prune", Effect.RECORD),
                Action("pick", Effect.STATUS),
                Action("look", Effect.READ),
            ),
            admissibility=(
                AdmissibilityEntry("prune", stage="growing"),
                AdmissibilityEntry("pick", stage="fruiting", status="fruit"),
                AdmissibilityEntry(
                    "water", status="fruit", admit=False, reason="no water at fruit"
                ),
            ),
            always_admissible=frozenset({"look"}),
            permissions=(
                PermissionRule("sprinkler", "pick", allow=False, reason="machines do not pick"),
                PermissionRule("grower", "prune", stage="growing"),
            ),
        )
        guards = None
        domain = load_domain(Graph().parse(data=GARDEN_TTL, format="turtle"), Namespace(GARDEN_NS))
        decl, tiers, rows = GARDEN_RULES, GARDEN_TIERS, GARDEN_RECORDS
    else:
        raise KeyError(f"no pair named {name!r}; known: {', '.join(PAIR_NAMES)}")
    top = onto.status_schemes[0].values[-1]
    return Pair(
        name, domain, decl, tiers, tuple(Record(i, t, v) for i, t, v in rows), onto, guards, top
    )


PAIR_NAMES = ("shelf-lab", "garden")

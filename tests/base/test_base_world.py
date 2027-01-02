"""The world model (WP42-W2, D-3): C-P1.1 to C-P1.6 and C-P1.12 on the base, each on its whole test form.

Test support, named in the trace: C-P1.1's two adapters are two name bindings, each the kinds one system of record
holds (default 14); C-P1.4's role, stage and metric names are hand-built declared names, the form every part's names
reach the world model's check in (W5a, W3 and W4 declare them).
"""

import collections
import dataclasses
import importlib
import pkgutil

import pytest
from base_minimal import RULES

import byoo
from byoo.assembly import assemble, check
from byoo.declared import AssemblyRefused, DeclaredNames, Refusal
from byoo.game import Declaration
from byoo.world import STATUSES, EventKind, Kind, Update, World, refusals

WORLD = World(
    "fishery",
    1,
    (
        Kind("stock", ("registry",), "write", "deferred", start=100.0),
        Kind("catch", ("registry",), "write", "staged"),
        Kind("quota", ("registry",), "read"),
        Kind("stock_sonar", ("sonar",), "observation"),
        Kind("headroom", ("tally",), "observation", derived_from=("catch", "quota")),
    ),
    (EventKind("harvested", ("catch",)),),
    moves=(Update("harvest", reads=("stock",), writes=("stock", "catch")),),
    observation=Update("sounded", writes=("stock_sonar",)),
)


NONE = DeclaredNames()


def said(world, names=NONE):
    return [str(r) for r in refusals(world, names)]


def but(which, /, **changed):
    """`WORLD` with its kind `which` changed."""
    kinds = tuple(dataclasses.replace(k, **changed) if k.name == which else k for k in WORLD.kinds)
    return dataclasses.replace(WORLD, kinds=kinds)


def test_the_fishery_world_model_assembles_and_its_names_join_the_declared_names():
    game = assemble(Declaration("fishery", rules=RULES, world=WORLD))
    assert game.names.kinds == {"stock", "catch", "quota", "stock_sonar", "headroom"}
    assert game.names.world_event_kinds == {"harvested"}
    sounding = Update("sounded", writes=("headroom",))  # an observation may touch a derived kind
    assert said(dataclasses.replace(WORLD, observation=sounding)) == []


def test_c_p1_1_two_world_models_in_one_game_are_refused():
    for two in ((WORLD, WORLD), [WORLD, dataclasses.replace(WORLD, name="other")]):
        got = [str(r) for r in check(Declaration("fishery", rules=RULES, world=two))]
        assert got == ["a game holds exactly one world model: game (world)"]
    got = [str(r) for r in check(Declaration("fishery", rules=RULES, world="fishery"))]
    assert got == ["a world model is declared as a World: game (world)"]


@dataclasses.dataclass
class Binding:
    """A name binding standing in for an adapter (test support, default 14): it refuses a kind it holds, by system
    of record, that the world model does not declare."""

    held: dict
    calls: list = dataclasses.field(default_factory=list)
    part = "adapter"

    def refusals(self, names):
        self.calls.append(names)
        kinds = [k for held in self.held.values() for k in held if k not in names.kinds]
        return tuple(Refusal("an adapter holds a declared kind", self.part, (k,)) for k in kinds)


def test_c_p1_1_one_world_model_bound_to_two_adapters_assembles():
    registry = {"registry": ("stock", "catch", "quota")}
    gauges = {"sonar": ("stock_sonar",), "tally": ("headroom",)}
    bound = (Binding(registry), Binding(gauges))
    game = assemble(Declaration("fishery", bound, rules=RULES, world=WORLD))
    assert game.declaration.world is WORLD
    assert bound[0].calls == bound[1].calls == [game.names]
    assert {k.authority[0] for k in WORLD.kinds} == registry.keys() | gauges.keys()
    held = {k for binding in (registry, gauges) for kinds in binding.values() for k in kinds}
    assert held == game.names.kinds


def test_the_game_is_frozen_so_a_kind_with_a_list_authority_is_refused():
    one = "a kind names exactly one authority: world model (quota)"
    assert said(but("quota", authority=["registry"])) == [one]
    hash(assemble(Declaration("fishery", rules=RULES, world=WORLD)))


@pytest.mark.parametrize("authority", [(), ("registry", "sonar"), "registry", ("",)])
def test_c_p1_2_a_kind_with_no_authority_or_two_is_refused_naming_the_kind_and_one_assembles(
    authority,
):
    wanted = ["a kind names exactly one authority: world model (quota)"]
    assert said(but("quota", authority=authority)) == wanted
    assert said(but("quota", authority=("registry",))) == []  # no adapter is involved


@pytest.mark.parametrize("status", [None, "dropped", 3, ("deferred",)])
def test_c_p1_3_a_write_with_no_status_or_a_fourth_is_refused_naming_the_kind(status):
    wanted = "a write declares a refused-confirm status of deferred, staged or compensated"
    assert said(but("catch", refused=status)) == [f"{wanted}: world model (catch)"]


@pytest.mark.parametrize("status", STATUSES)
def test_c_p1_3_each_of_the_three_statuses_assembles(status):
    assert said(but("catch", refused=status)) == []


def test_c_p1_3_each_kind_declares_what_byoo_does_with_it_and_only_a_write_a_status():
    assert said(but("quota", does="record")) == [
        "a kind does read, write or observation: world model (quota)"
    ]
    assert said(but("quota", refused="staged")) == [
        "only a write declares a refused-confirm status: world model (quota)"
    ]


OTHERS = [("roles", "role"), ("stages", "stage"), ("metrics", "metric")]


@pytest.mark.parametrize(("field", "word"), OTHERS)
def test_c_p1_4_a_role_a_stage_or_a_metric_name_in_a_kind_is_refused_naming_the_part(field, word):
    names = DeclaredNames(**{field: frozenset({"quota"})})
    assert said(WORLD, names) == [f"the world model names no {word}: world model (quota)"]


def test_c_p1_4_an_event_kind_or_an_update_named_for_a_process_element_is_refused():
    names = DeclaredNames(actions=frozenset({"harvest"}), process_event_kinds={"harvested"})
    assert said(WORLD, names) == [
        "the world model names no process event kind: world model (harvested)",
        "the world model names no action: world model (harvest)",
    ]


def test_c_p1_4_the_world_models_forms_have_no_field_that_could_carry_another_parts_name():
    held = {f.name for form in (World, Kind, EventKind, Update) for f in dataclasses.fields(form)}
    assert held == {
        *("name", "version", "kinds", "event_kinds", "moves", "forecast", "observation"),
        *("authority", "does", "refused", "derived_from", "start", "shape", "payload"),
        *("reads", "writes", "apply"),
    }
    words = ("role", "stage", "action", "condition", "metric") + (
        "coupling",
        "trigger",
        "ledger",
        "place",
    )
    assert not [f for f in held if any(w in f for w in words)]


@dataclasses.dataclass(frozen=True)
class Triggered(EventKind):
    """An event kind carrying a trigger, which is C-K6's."""

    trigger: str = "stage"


def test_c_p1_5_two_event_kinds_with_one_name_or_one_carrying_a_trigger_are_refused():
    twice = (EventKind("harvested", ("catch",)), EventKind("harvested"))
    assert said(dataclasses.replace(WORLD, event_kinds=twice)) == [
        "a declared name is declared once: world model (harvested)"
    ]
    assert said(dataclasses.replace(WORLD, event_kinds=(Triggered("harvested"),))) == [
        "a declaration of the world model carries no trigger (C-K6's): world model (event_kinds[0])"
    ]


def test_c_p1_5_an_event_kinds_name_is_unique_in_the_world_model_and_its_payload_in_its_own_terms():
    named = (EventKind("catch"), EventKind("sounding", ("catch", "weather", 7)))
    assert said(dataclasses.replace(WORLD, event_kinds=named)) == [
        "a declared name is declared once: world model (catch)",
        "a payload names declared kinds: world model (sounding, weather)",
        "a payload names declared kinds: world model (event_kinds[1].payload[2])",
    ]


def test_c_p1_6_the_same_world_model_at_two_versions_is_reported_at_each():
    for version in (1, (2, 0)):
        game = assemble(
            Declaration("fishery", rules=RULES, world=dataclasses.replace(WORLD, version=version))
        )
        assert game.declaration.world.version == version


@pytest.mark.parametrize("version", [None, "1", 1.0, True, (), (1, "2"), [1], 2**63])
def test_c_p1_6_a_missing_or_non_comparable_version_is_refused(version):
    wanted = ["the world model carries a comparable version: world model (version)"]
    assert said(dataclasses.replace(WORLD, version=version)) == wanted
    assert said(World("fishery", kinds=WORLD.kinds)) == wanted


@pytest.mark.parametrize(
    ("planted", "wanted"),
    [
        (dataclasses.replace(WORLD, name=10**400), "a declared name is exact text: world model (name)"),
        (World("fishery", 1, {"stock"}), "the kinds are a tuple: world model (kinds)"),
        (World("fishery", 1, ("stock",)), "an entry is a kind of fact: world model (kinds[0])"),
        (World("fishery", 1, (Kind(7, ("registry",), "read"),)), "a declared name is exact text: world model (kinds[0].name)"),
        (but("stock", start=10**400), "a starting value is finite: world model (stock)"),
        (but("stock", start=float("nan")), "a starting value is finite: world model (stock)"),
        (but("stock", start=(1.0, float("inf"))), "a starting value is finite: world model (stock)"),
        (but("stock", start=[100.0]), "a starting value is frozen: world model (stock)"),
        (but("stock", start=([1.0],)), "a starting value is frozen: world model (stock)"),
        (but("stock", start=collections.deque([1.0])), "a starting value is frozen: world model (stock)"),
        (but("stock", start=((float("nan"),),)), "a starting value is finite: world model (stock)"),
        (World("fishery", 1, [Kind("a", ("r",), "read")]), "the kinds are a tuple: world model (kinds)"),
        (dataclasses.replace(WORLD, event_kinds=(EventKind("harvested", ["catch"]),)), "a payload names declared kinds: world model (harvested)"),
        (but("headroom", derived_from=["catch", "quota"]), "a derived kind names its inputs: world model (headroom)"),
        (but("stock", shape=3), "a shape is a test of a value: world model (stock)"),
        (but("headroom", derived_from=()), "a derived kind names its inputs: world model (headroom)"),
        (but("headroom", derived_from="catch"), "a derived kind names its inputs: world model (headroom)"),
        (but("headroom", derived_from=("tide",)), "a derived kind derives from declared kinds: world model (headroom, tide)"),
        (but("quota", derived_from=("catch",)), "a derived kind is observed, never written: world model (quota)"),
        (dataclasses.replace(WORLD, moves=Update("harvest")), "the moves are a tuple: world model (moves)"),
        (dataclasses.replace(WORLD, observation=Update("sounded", reads=("weather",))), "an update reads and writes declared kinds: world model (sounded, weather)"),
        (dataclasses.replace(WORLD, forecast=Update("harvest")), "a declared name is declared once: world model (harvest)"),
        (dataclasses.replace(WORLD, forecast="ahead"), "an update is declared as an Update: world model (forecast)"),
        (dataclasses.replace(WORLD, moves=(Update("harvest", reads=("weather",)),)), "an update reads and writes declared kinds: world model (harvest, weather)"),
        (dataclasses.replace(WORLD, moves=(Update("harvest", writes=("headroom",)),)), "a derived kind is never written: world model (harvest, headroom)"),
        (dataclasses.replace(WORLD, moves=(Update("harvest", apply="run"),)), "an update applies by a call: world model (harvest)"),
        (dataclasses.replace(WORLD, event_kinds=(Update("x"),)), "an entry is an event kind: world model (event_kinds[0])"),
    ],
)  # fmt: skip
def test_each_planted_fault_of_the_world_model_is_refused_alone(planted, wanted):
    assert said(planted) == [wanted]


def test_every_fault_is_reported_at_once_and_no_value_is_ever_shown():
    secret = "secret value 123"
    planted = dataclasses.replace(
        but("stock", start=10**400, shape=secret, refused=secret),
        version=secret,
        forecast=secret,
    )
    with pytest.raises(AssemblyRefused) as refused:
        assemble(Declaration("fishery", rules=RULES, world=planted))
    assert [str(r) for r in refused.value.refusals] == [
        "the world model carries a comparable version: world model (version)",
        "a write declares a refused-confirm status of deferred, staged or compensated: world model (stock)",
        "a starting value is finite: world model (stock)",
        "a shape is a test of a value: world model (stock)",
        "an update is declared as an Update: world model (forecast)",
    ]
    assert "secret" not in str(refused.value) and "10000" not in str(refused.value)


UNCERTAIN = ("spread", "weight", "prob", "variance", "stdev") + (
    "sigma",
    "confidence",
    "likelihood",
)
OVER_METRICS = {("byoo.metrics", "weighting")}
"""A rule's ``weighting`` (W4, C-P3.5) weights the metrics a move changes, not a fact: no weight over a fact."""


def forms():
    """Every declaration form and record the base defines: each dataclass and named tuple of a module under
    ``src/byoo``, with its fields. Each later unit's forms join the sweep as they are written."""
    found = {}
    for info in pkgutil.walk_packages(byoo.__path__, "byoo."):
        module = importlib.import_module(info.name)
        for form in vars(module).values():
            if isinstance(form, type) and form.__module__ == info.name:
                if dataclasses.is_dataclass(form):
                    found[form] = tuple(f.name for f in dataclasses.fields(form))
                elif hasattr(form, "_fields"):
                    found[form] = tuple(form._fields)
    return found


def test_c_p1_12_no_declaration_form_or_record_of_the_base_has_a_spread_weight_or_probability():
    swept = forms()
    names = {form.__name__ for form in swept}
    assert names >= {
        "Declaration",
        "Game",
        "World",
        "Kind",
        "EventKind",
        "Update",
        "Refusal",
        "Bundle",
    }
    held = [
        (form.__module__, n)
        for form, fields in swept.items()
        for n in (form.__name__, *fields)
        if any(w in n.lower() for w in UNCERTAIN)
    ]
    assert [h for h in held if h not in OVER_METRICS] == []


def test_c_p1_12_a_game_keeping_a_spread_or_a_probability_as_an_ordinary_kind_assembles():
    kept = (
        Kind("stock_spread", ("sonar",), "observation"),
        Kind("closure_probability", ("tally",), "observation", derived_from=("stock_spread",)),
    )
    world = dataclasses.replace(WORLD, kinds=WORLD.kinds + kept)
    game = assemble(Declaration("fishery", rules=RULES, world=world))
    assert {"stock_spread", "closure_probability"} <= game.names.kinds

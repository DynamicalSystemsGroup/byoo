"""R-3's checker, tested on its own: the reduced example is clean, and each way round it is caught (WP14d-U6d)."""

from __future__ import annotations

from pathlib import Path

import pytest
from logical.examples import minimal as lx
from logical.slots import fills_only_slots

BASE = Path(lx.__file__).read_text(encoding="utf-8")


def bound(args: str, before: str = "") -> str:
    """A board assembled with ``args`` in its slots: ``before`` is module-level, the function takes ``desk``."""
    return (
        before
        + "\n\ndef board2(desk):\n    return components.board(desk.review, "
        + args
        + ", custodian=components.Custodian(desk.identify, None))\n"
    )


SNEAKY = "def sneaky(inputs):\n    return {'x': inputs['a']}\n"
SLOTS = "sensors=desk.observation, actuators=desk.actuate"

BYPASSES = {
    "block body, parameter i": "def body(i):\n    return {'verdict': None}\n",
    "block body, another name": "def body(inp):\n    return {'verdict': None}\n",
    "block body, keyword-only i": "def body(*, i):\n    return {}\n",
    "block body, *i": "def body(*i):\n    return {}\n",
    "block body, **i": "def body(**i):\n    return {}\n",
    "block body, positional-only i": "def body(i, /):\n    return {}\n",
    "async block body": "async def body(inp):\n    return {}\n",
    "lambda i": "f = lambda i: {}\n",
    "subscripts i": "x = i['proposal']\n",
    "Wire through a module attribute": "from functional import model as mm\nW = mm.Wire\n",
    "import functional.model": "import functional.model\nW = functional.model.CrossWire\n",
    "aliased from-import": "from functional.model import Wire as W2\n",
    "import ... as": "import functional.model as fm\nz = fm.Block\n",
    "functional.byoo": "from functional import byoo\nB = byoo.RESOLUTION\n",
    "logical.resolution": "from logical.resolution import LoopBinding\n",
    "logical.resolution as a module": "from logical import resolution\n",
    "importlib": "import importlib\nm = importlib.import_module('functional.model')\n",
    "from importlib": "from importlib import import_module\n",
    "__import__": "m = __import__('functional.model')\n",
    "type() class": "T = type('Port', (), {})\n",
    "make_dataclass": "import dataclasses\nT = dataclasses.make_dataclass('P', ['a'])\n",
    "from dataclasses import make_dataclass": "from dataclasses import make_dataclass\nT = make_dataclass('P', ['a'])\n",
    "a class": "class Thing:\n    pass\n",
    "a structural name": "x = Block\n",
    "a structural attribute": "from logical import components\nx = components.Resolution\n",
    "the resolution module as an attribute": "from logical import components\nx = components.resolution.RESOLUTION\n",
    "a helper that is never passed": "def helper(x):\n    return x\n",
    "a helper called by name": "def helper(x):\n    return x\n\n\ndef fill(p):\n    return helper(p)\n",
    "a nested function passed as oracle_calls": "def board2(desk):\n    def body(m):\n        return {}\n"
    "    return components.board(desk.review, sensors=desk.observation, actuators=desk.actuate, oracle_calls=body)\n",
    "a nested function with a parameter not named i": "def make(desk):\n    def body(m):\n        return m\n    return 1\n",
    "a module lambda assigned, then passed as sensors": bound(
        "sensors=body, actuators=desk.actuate", "body = lambda m: {}\n"
    ),
    "a module function passed to board as sensors": bound(
        "sensors=sneaky, actuators=desk.actuate", SNEAKY
    ),
    "a module function passed to board under another parameter name": bound(
        "sensors=desk.observation, actuators=sneaky", SNEAKY
    ),
    "an inline lambda in board": bound("sensors=lambda m: m['a'], actuators=desk.actuate"),
    "an inline lambda in oracle_calls": bound(
        f"{SLOTS}, oracle_calls=components.oracle_calls((lambda c: 1,))"
    ),
    "a lambda inside partial in board": bound(
        "sensors=partial(lambda m: m, desk), actuators=desk.actuate"
    ),
    "an alias of a function, passed to board": bound(
        "sensors=alias, actuators=desk.actuate", SNEAKY + "alias = sneaky\n"
    ),
    "an alias of a function": SNEAKY + "alias = sneaky\n",
    "an alias of board": "b = components.board\n",
    "a ** table splat into board": bound(
        "actuators=desk.actuate, **TABLE", SNEAKY + "TABLE = {'sensors': sneaky}\n"
    ),
    "a ** call splat into board": bound("actuators=desk.actuate, **dict(sensors=desk.observation)"),
    "a * splat into board": bound("*desk.slots"),
    "a module table passed to board": bound(
        "sensors=TABLE['s'], actuators=desk.actuate", SNEAKY + "TABLE = {'s': sneaky}\n"
    ),
    "an augmented table passed to board": bound(
        "sensors=TABLE['s'], actuators=desk.actuate",
        SNEAKY + "TABLE = {}\nTABLE |= {'s': sneaky}\n",
    ),
    "a call of a block-body maker in board": bound(
        "sensors=make(), actuators=desk.actuate", "def make():\n    return None\n"
    ),
    "an augmented table read beside its function": "def cond(x):\n    return True\nT = {}\nT |= {'a': cond}\nok = cond(1)\n",
    "getattr of builtins for type": "import builtins\nK = getattr(builtins, 'ty' + 'pe')('K', (), {})\n",
    "getattr of builtins, no import": "K = getattr(__builtins__, 'ty' + 'pe')\n",
    "import builtins": "import builtins\n",
    "types.new_class": "import types\nK = types.new_class('K')\n",
    "from types import new_class": "from types import new_class\n",
    "types.FunctionType": "import types\nF = types.FunctionType\n",
    "exec": "exec('def zz(inputs): return inputs')\n",
    "eval": "f = eval('lambda m: m')\n",
    "compile": "c = compile('1', 'f', 'eval')\n",
    "setattr": "import logical\nsetattr(logical, 'x', 1)\n",
    "globals": "g = globals()\n",
    "vars": "g = vars(components)\n",
    "getattr of a module for Wire": "import functional.base as fb\nW = getattr(fb, 'Wi' + 're')\n",
    "a dunder dictionary": "import functional.base as fb\nW = fb.__dict__['Wire']\n",
    "a bare structural import": "from functional.base import Block\n",
    "a structural import, aliased": "from functional.base import Wire as W\n",
    "a structural import of a module": "import functional.base.Block\n",
    "a decorated function": "def deco(f):\n    return f\n\n\n@deco\ndef body(x):\n    return x\n",
    "an aliased declaration": "from logical.declarations import GameDeclaration as CD\n",
    "attrgetter with a string-built name": "import operator\nfrom functional import base as fb\nW = operator.attrgetter('Wi' + 're')(fb)\n",
    "sys.modules": "import sys\nm = sys.modules['functional.model']\n",
    "inspect.getmembers": "import inspect\nfrom functional import base as fb\nW = dict(inspect.getmembers(fb))['Wire']\n",
    "methodcaller on a placed function": "import operator\ndef body(m):\n    return m\nT = (body,)\nx = operator.methodcaller('__call__', 1)(T[0])\n",
    "typing.NamedTuple": "import typing\nP = typing.NamedTuple('P', [('a', int)])\n",
    "from typing import NamedTuple": "from typing import NamedTuple\n",
    "enum.Enum": "import enum\nE = enum.Enum('E', 'a b')\n",
    "itemgetter into sensors": bound(
        "sensors=operator.itemgetter('a'), actuators=desk.actuate", "import operator\n"
    ),
    "a body imported from an unchecked module": bound(
        "sensors=body, actuators=desk.actuate", "from scratch_helper import body\n"
    ),
    "a relative import": "from . import helper\n",
    "a name not on the allow-list from an allowed module": "from functools import reduce\n",
    "a plain import of a name-limited module": "import functools\n",
    "a star import of functional.base": "from functional.base import *\n",
    "a star import of components": "from logical.components import *\n",
    "a module reached by attribute of base": "from functional import base\nm = base.b\n",
    "a module reached through components": "from logical import components\nm = components.ex.b\n",
    "sys through components": "from logical import components\nm = components.sys\n",
    "json through base": "from functional import base\nm = base.json\n",
    "NullFill through components": "from logical import components\nm = components.NullFill\n",
    "a star import of an example": "from functional.examples.minimal import *\n",
    "a star import of collections.abc": "from collections.abc import *\n",
    "a non-listed name of functional.base": "from functional.base import b\n",
}


def test_the_reduced_example_is_clean():
    assert fills_only_slots(BASE) == []


@pytest.mark.parametrize("name", BYPASSES)
def test_each_way_round_the_rule_is_caught(name):
    found = fills_only_slots(BASE + "\n" + BYPASSES[name])
    assert found, f"not caught: {name}"


def test_a_resolve_called_in_a_slot_is_a_structural_attribute():
    planted = (
        "from logical.declarations import Action, GameDeclaration\n"
        "def make():\n    return GameDeclaration('c', (Action('a', values=lambda s: s.resolve()),), None)\n"
    )
    found = fills_only_slots(BASE + "\n" + planted)
    assert any("structural attribute: resolve" in f for f in map(str, found)), found


def test_a_function_passed_to_a_declaration_or_in_a_table_is_a_slot():
    ok = (
        "from logical.declarations import Action, GameDeclaration\n"
        "def vals(p):\n    return {}\n"
        "def phi(x):\n    return True\n"
        "TABLE = {'a': (('MUST', phi),)}\n"
        "def make():\n    return GameDeclaration('c', (Action('a', values=vals),), None)\n"
    )
    assert fills_only_slots(ok) == []


def test_slots_of_the_deployment_and_its_imports_are_clean():
    ok = bound(f"{SLOTS}, oracle_calls=components.oracle_calls((desk.measure,))")
    assert fills_only_slots(BASE + ok) == []
    ok = bound("sensors=partial(Desk.observation, desk), actuators=desk.actuate")
    assert fills_only_slots(BASE + ok) == []


def test_the_measures_alone_take_the_examples_own_functions():
    own = "def count(c):\n    return 1\n\n\nMEASURES = (count,)\n"
    ok = bound(f"{SLOTS}, oracle_calls=components.oracle_calls(MEASURES)", own)
    assert fills_only_slots(BASE + ok) == []


def test_a_lambda_that_is_a_direct_argument_of_a_declaration_is_a_slot():
    ok = "from logical.declarations import Condition\nC = Condition('z', lambda x: True)\n"
    assert fills_only_slots(BASE + ok) == []


def test_a_function_in_an_augmented_table_is_placed_like_one_in_a_table():
    ok = "def cond(x):\n    return True\n\n\nT = {}\nT |= {'a': (('MUST', cond),)}\n"
    assert fills_only_slots(BASE + ok) == []


def test_a_function_used_beside_its_table_is_caught_with_its_place():
    src = "def phi(x):\n    return True\n\n\nok = phi(1)\n"
    (line,) = fills_only_slots(src)
    assert "phi" in line and line.startswith("line 5")


def test_the_nine_examples_import_only_from_the_allow_list():
    from logical import slots

    root = Path(lx.__file__).parent
    for path in sorted(root.glob("*.py")):
        if path.name == "__init__.py":
            continue
        assert fills_only_slots(path.read_text(encoding="utf-8")) == [], path.name
    assert slots.ALLOWED_MODULES and slots.ALLOWED_NAMES


def test_the_module_says_what_a_syntactic_check_cannot():
    from logical import slots

    assert "semantics cannot be checked syntactically" in " ".join(slots.__doc__.split())


# One planted source per entry of the table of attributes an example may read off an allowed module: it reads
# an attribute that is not in the entry's set, so the entry alone makes it a violation.
MODULE_ATTR_SOURCES = {
    "functional.base": "from functional import base\nx = base.Jobs\n",
    "logical.components": "from logical import components\nx = components.Jobs\n",
    "logical.declarations": "from logical import declarations\nx = declarations.Jobs\n",
    "logical.oracles": "from logical import oracles\nx = oracles.Jobs\n",
}


def test_each_module_attribute_entry_has_a_planted_source():
    from logical import slots

    assert set(MODULE_ATTR_SOURCES) == set(slots.MODULE_ATTRS)


@pytest.mark.parametrize("module", MODULE_ATTR_SOURCES)
def test_an_attribute_off_an_allowed_module_that_no_example_uses_is_caught(module):
    found = fills_only_slots(BASE + "\n" + MODULE_ATTR_SOURCES[module])
    assert any(f"an attribute of {module} no example uses: Jobs" in f for f in found), found


# One planted source per entry of the tables that forbid something: it is a finding of its own kind, and
# the entry alone makes it one. An attribute read is not a call, so `new_class` is caught by each table separately.
STRUCTURAL = ("Block", "Wire", "CrossWire", "DataType", "Port", "Resolution", "Filling", "Binding")
ATTRS = ("model", "byoo", "resolution", "resolve", "new_class", "FunctionType", "CodeType")
REFLECTING = (
    "exec",
    "eval",
    "compile",
    "getattr",
    "setattr",
    "delattr",
    "globals",
    "locals",
    "vars",
)
BUILDING = ("type", "make_dataclass", "__import__", "new_class")
CALL = "builds a type, reflects or imports dynamically: "
BANS = {
    **{f"name {n}": (f"x = {n}\n", f"structural name: {n}") for n in STRUCTURAL},
    **{f"attribute {a}": (f"x = desk.{a}\n", f"structural attribute: {a}") for a in ATTRS},
    "a structural name read as an attribute": ("x = desk.Wire\n", "structural attribute: Wire"),
    "a bare name of a banned call": ("f = getattr\n", "structural name: getattr"),
    "type aliased": ("T = type\n", "structural name: type"),
    "type passed as an argument": ("f(type)\n", "structural name: type"),
    "type passed to map": ("y = map(type, xs)\n", "structural name: type"),
    "type in a list": ("x = [type]\n", "structural name: type"),
    "type as the first argument of isinstance": (
        "ok = isinstance(type, x)\n",
        "structural name: type",
    ),
    "type returned": ("def g():\n    return type\n", "structural name: type"),
    "a structural name from an allowed module": (
        "from functional.examples.minimal import Block\n",
        "import off the allow-list: from functional.examples.minimal import Block",
    ),
    **{
        f"alias {n} from an allowed module": (
            f"from functional.examples.minimal import {n} as b\n",
            f"import off the allow-list: from functional.examples.minimal import {n} as b",
        )
        for n in ("board", "Custodian", "oracle_calls")
    },
    **{f"reflection {r}": (f"x = {r}()\n", CALL + r) for r in REFLECTING},
    **{f"call {c}": (f"x = {c}()\n", CALL + c) for c in BUILDING},
    "alias Rule": (
        "from logical.declarations import Rule as R\n",
        "import off the allow-list: from logical.declarations import Rule as R",
    ),
    "alias Metrics": (
        "from logical.declarations import Metrics as M\n",
        "import off the allow-list: from logical.declarations import Metrics as M",
    ),
    "alias Roles": (
        "from logical.declarations import Roles as P\n",
        "import off the allow-list: from logical.declarations import Roles as P",
    ),
    "Custodian takes no module function": (
        SNEAKY + "x = components.Custodian(sneaky, None)\n",
        "sneaky, of the module, is bound to a slot of Custodian",
    ),
    "the declarations module is not importable": (
        "from logical import declarations\n",
        "import off the allow-list: from logical import declarations",
    ),
    "oracle_calls takes no splat": (
        "x = components.oracle_calls(*desk.measures)\n",
        "a * splat into oracle_calls",
    ),
}


def test_each_forbidding_entry_has_a_planted_source():
    from logical import slots

    assert set(STRUCTURAL) == slots.BANNED_NAMES
    assert set(ATTRS) == slots.BANNED_ATTRS - slots.BANNED_NAMES
    assert set(REFLECTING) == slots.REFLECTION
    assert set(BUILDING) == slots.BANNED_CALLS - slots.REFLECTION


@pytest.mark.parametrize("entry", BANS)
def test_each_forbidding_entry_makes_its_planted_source_a_finding(entry):
    source, finding = BANS[entry]
    found = fills_only_slots(BASE + "\n" + source)
    assert any(finding in f for f in found), found


def test_a_direct_call_of_type_is_one_finding_of_its_own_kind_and_no_name():
    assert fills_only_slots("kind = type(x)\n") == ["line 1: " + CALL + "type"]


def test_the_call_through_an_alias_of_type_needs_no_finding_of_its_own():
    found = fills_only_slots("T = type\nP = T('Port', (), {})\n")
    assert found == ["line 1: structural name: type"]


@pytest.mark.parametrize(
    "source",
    [
        "x = desk.type\n",
        "f(type=1)\n",
        "def k(type):\n    return 1\n",
        "type = 1\n",
        "ok = isinstance(x, type)\n",
        "ok = isinstance(x, (type, int))\n",
        "ok = issubclass(x, type)\n",
    ],
    ids=[
        "an attribute",
        "a keyword argument",
        "a parameter",
        "a local that is assigned",
        "isinstance",
        "isinstance of a tuple",
        "issubclass",
    ],
)
def test_a_name_type_that_is_not_read_as_the_builtin_is_no_structural_name(source):
    found = fills_only_slots(BASE + "\n" + source)
    assert not any("structural name: type" in f for f in found), found


def test_a_measure_passed_straight_to_oracle_calls_is_placed():
    ok = "def count(c):\n    return 1\n\n\nx = components.oracle_calls(count)\n"
    assert fills_only_slots(BASE + "\n" + ok) == []


# One planted source per entry of the table of calls that make a function an assembling one: the function is
# only ever called, and placed in a table it is reported.
ASSEMBLERS = {
    "GameDeclaration": "def make(desk):\n    return GameDeclaration(desk)\n\n\n",
    "board": "def make(desk):\n    return board(desk)\n\n\n",
}


def test_each_assembling_entry_has_a_planted_source():
    from logical import slots

    assert set(ASSEMBLERS) == slots.ASSEMBLING


@pytest.mark.parametrize("entry", ASSEMBLERS)
def test_an_assembling_function_placed_in_a_table_is_caught_and_called_is_clean(entry):
    assert fills_only_slots(ASSEMBLERS[entry] + "x = make(1)\n") == []
    found = fills_only_slots(ASSEMBLERS[entry] + "T = (make,)\n")
    assert found == ["line 5: assembling function make is used other than by calling it"]

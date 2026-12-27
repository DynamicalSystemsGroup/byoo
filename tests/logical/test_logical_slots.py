"""R-3's checker, tested on its own: the reduced example is clean, and each way round it is caught (WP14d-U6d)."""

from __future__ import annotations

from pathlib import Path

import pytest
from logical.examples import minimal as lx
from logical.slots import fills_only_slots

BASE = Path(lx.__file__).read_text(encoding="utf-8")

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
    "functional.byoo": "from functional import byoo\nB = byoo.STEP\n",
    "logical.step": "from logical.step import LoopBinding\n",
    "logical.step as a module": "from logical import step\n",
    "importlib": "import importlib\nm = importlib.import_module('functional.model')\n",
    "from importlib": "from importlib import import_module\n",
    "__import__": "m = __import__('functional.model')\n",
    "type() class": "T = type('Port', (), {})\n",
    "make_dataclass": "import dataclasses\nT = dataclasses.make_dataclass('P', ['a'])\n",
    "from dataclasses import make_dataclass": "from dataclasses import make_dataclass\nT = make_dataclass('P', ['a'])\n",
    "a class": "class Thing:\n    pass\n",
    "a structural name": "x = Block\n",
    "a structural attribute": "from logical import components\nx = components.Step\n",
    "the step module as an attribute": "from logical import components\nx = components.step.STEP\n",
    "a helper that is never passed": "def helper(x):\n    return x\n",
    "a helper called by name": "def helper(x):\n    return x\n\n\ndef fill(p):\n    return helper(p)\n",
}


def test_the_reduced_example_is_clean():
    assert fills_only_slots(BASE) == []


@pytest.mark.parametrize("name", BYPASSES)
def test_each_way_round_the_rule_is_caught(name):
    found = fills_only_slots(BASE + "\n" + BYPASSES[name])
    assert found, f"not caught: {name}"


def test_a_function_passed_to_a_declaration_or_in_a_table_is_a_slot():
    ok = (
        "from logical.declarations import Action, ClassDecl\n"
        "def vals(p):\n    return {}\n"
        "def phi(x):\n    return True\n"
        "TABLE = {'a': (('MUST', phi),)}\n"
        "def make():\n    return ClassDecl('c', (Action('a', values=vals),), None)\n"
    )
    assert fills_only_slots(ok) == []


def test_a_function_used_beside_its_table_is_caught_with_its_place():
    src = "def phi(x):\n    return True\n\n\nok = phi(1)\n"
    (line,) = fills_only_slots(src)
    assert "phi" in line and line.startswith("line 5")

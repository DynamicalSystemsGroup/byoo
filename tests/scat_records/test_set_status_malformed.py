"""`set_status` on a page whose frontmatter `status` is not a text is what it always was (the malformed-status probe).

SCAT passes the page's status as the frontmatter gave it, so it can be a number, a list, a truth value or a mapping,
and the way to repair such a page is `set_status(name, "draft")`, which writes the status. The base reads a status
left that is not a text by its kind only: it names no status, so only a change declared from any status applies to
it, and no method of it runs; it is no refusal. A status to that is not a text is refused. So on each such page:

- `set_status(name, "draft")` writes `status: draft`, and `set_status(name, "done")` is refused for the page's own
  errors, with what a user sees (the text, the data, the bytes of the page) the same as at the first version of the
  base (`set_status_malformed_at_base.json`, measured there);
- `record_statement` and `record_edge` on the page write the statement and the row, with the same text, data and
  bytes as at the commit that is the base of this unit's measurement (the page is not read as `done`).

The probe stays on the list of the checks of every change that touches the status the operations read.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import scat_tools
from scat_tools.ops import set_status

from byoo.process import (
    Action,
    AdmissibilityEntry,
    Effect,
    GuardRegistry,
    GuardVerdict,
    ProcessOntology,
    Refusal,
    RefusalKind,
    Role,
    RoleKind,
    StatusChange,
    StatusGate,
    StatusScheme,
)
from byoo.process.stage import ANY

BASE = json.loads((Path(__file__).parent / "set_status_malformed_at_base.json").read_text())
STATUSES = ["3", "[a, b]", "true", "1.5", "{a: b}", "2026-12-23", "null"]
DESC = 'description: "d"\n'
PAGES = {
    "scat.toml": "attribution = 'disallowed'\n\n[caps]\nstakeholder = 3\n",
    "stakeholder/g.md": f'---\ntype: stakeholder\nstatus: done\ntitle: "G"\n{DESC}---\n',
    "concern/c.md": f'---\ntype: concern\nstatus: done\ntitle: "C"\n{DESC}---\n',
    "concern/c2.md": f'---\ntype: concern\nstatus: done\ntitle: "C2"\n{DESC}---\n',
    "narrative/n.md": (
        '---\ntype: narrative\nstatus: STATUS\ntitle: "N"\n---\nThe account.\n'
        "\n## Edges told\n\n| from | type | to | note |\n|---|---|---|---|\n| [[g]] | holds | [[c]] | |\n"
    ),
}


def vault(tmp_path, status: str):
    for rel, text in PAGES.items():
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text.replace("STATUS", status), encoding="utf-8")
    return tmp_path


def attempt(fn, *args):
    """What `fn` returns, or the exception it raised (the test says what was raised)."""
    try:
        return fn(*args)
    except Exception as err:  # noqa: BLE001
        return err


def do(op: str, root):
    if op == "statement":
        return scat_tools.record_statement("n", ["g", "c2"], ["holds"], "x", root=root)
    return scat_tools.ops.record_edge("holds", "g", "c2", "n", "x", root=root)


def shown(r) -> dict:
    return {"text": str(r), "data": r.to_dict()}


def user_sees(root, r) -> dict:
    return {**shown(r), "page": (root / "narrative/n.md").read_text(encoding="utf-8")}


@pytest.mark.parametrize("to", ["draft", "done"])
@pytest.mark.parametrize("status", STATUSES)
def test_set_status_on_a_page_whose_status_is_not_a_text_is_what_it_was(tmp_path, status, to):
    root = vault(tmp_path, status)
    r = attempt(lambda: set_status("n", to, root=root))
    assert not isinstance(r, Exception), f"set_status raised {type(r).__name__}: {r}"
    assert user_sees(root, r) == BASE[f"{status}|{to}"]
    assert r.ok is (to == "draft")


@pytest.mark.parametrize("status", STATUSES)
def test_a_draft_is_written_over_a_status_that_is_not_a_text(tmp_path, status):
    root = vault(tmp_path, status)
    r = attempt(lambda: set_status("n", "draft", root=root))
    assert not isinstance(r, Exception), f"set_status raised {type(r).__name__}: {r}"
    assert r.ok and r.changed == ("narrative/n.md",)
    assert "\nstatus: draft\n" in (root / "narrative/n.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("status", STATUSES)
def test_a_statement_and_an_edge_on_such_a_page_say_what_they_said(tmp_path, status):
    for op in ("statement", "edge"):
        root = vault(tmp_path / op, status)
        r = attempt(do, op, root)
        assert not isinstance(r, Exception), f"{op} raised {type(r).__name__}: {r}"
        assert user_sees(root, r) == BASE[f"{status}|{op}"]


def one_gate(account) -> StatusGate:
    ontology = ProcessOntology(
        roles=(Role("keeper", RoleKind.PERSON),),
        status_schemes=(StatusScheme(("doc",), ("open", "locked"), "open"),),
        status_changes=(StatusChange("lock", ANY, "locked", "keeper", guard="g"),),
        actions=(Action("lock", Effect.STATUS, writes=("doc",), supports_trial=True),),
        admissibility=(AdmissibilityEntry("lock"),),
    )
    guards = GuardRegistry({"g": lambda subject: GuardVerdict(False, "found", "required", account)})
    return StatusGate(ontology, guards)


@pytest.mark.parametrize("status", [3, [1], True, 1.5, {"a": "b"}, b"x", None])
def test_a_status_to_of_the_wrong_kind_is_refused_with_a_tuple_as_a_failing_guard_gives(status):
    ordinary = one_gate(("reason",)).guard("open", "locked", None)
    assert isinstance(ordinary, Refusal) and type(ordinary.detail) is tuple
    got = one_gate(("reason",)).guard("open", status, None)
    assert got.kind is RefusalKind.DECLARATION_UNMET
    assert type(got.detail) is type(ordinary.detail), type(got.detail)
    assert not got.detail


@pytest.mark.parametrize("status", [3, [1], True, 1.5, {"a": "b"}, b"x"])
def test_a_status_left_of_the_wrong_kind_meets_the_guard_of_a_change_from_any_status(status):
    got = one_gate(("reason",)).guard(status, "locked", None)
    assert isinstance(got, Refusal) and got.kind is RefusalKind.GUARD_FAILED
    assert got.detail == ("reason",)

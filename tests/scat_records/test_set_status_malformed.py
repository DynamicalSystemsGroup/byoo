"""`set_status` on a page whose frontmatter `status` is not a text returns a refusal and never raises.

SCAT passes the page's status as the frontmatter gave it, so it can be a number, a list, a truth value or a mapping.
The base refuses such a status by its kind (`StatusGate.guard` as `decide` does), and SCAT words that refusal as it
words the refusal of a failing guard, from the refusal's `detail` (a tuple, as the guard of SCAT gives it). So the
refusal of a status of the wrong kind carries a tuple as its detail, and `set_status` answers with a `Result`
that says the page is refused, writes nothing, and can be written as text and as data.
"""

from __future__ import annotations

import pytest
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

STATUSES = ["3", "[a, b]", "true", "1.5", "{a: b}"]
DESC = 'description: "d"\n'
PAGES = {
    "scat.toml": "attribution = 'disallowed'\n\n[caps]\nstakeholder = 3\n",
    "stakeholder/g.md": f'---\ntype: stakeholder\nstatus: done\ntitle: "G"\n{DESC}---\n',
    "concern/c.md": f'---\ntype: concern\nstatus: done\ntitle: "C"\n{DESC}---\n',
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


def attempt(fn):
    """What `fn` returns, or the exception it raised (the test says what was raised)."""
    try:
        return fn()
    except Exception as err:  # noqa: BLE001
        return err


@pytest.mark.parametrize("to", ["draft", "done"])
@pytest.mark.parametrize("status", STATUSES)
def test_a_page_whose_status_is_not_a_text_is_refused_not_raised(tmp_path, status, to):
    root = vault(tmp_path, status)
    before = (root / "narrative/n.md").read_bytes()
    r = attempt(lambda: set_status("n", to, root=root))
    assert not isinstance(r, Exception), f"set_status raised {type(r).__name__}: {r}"
    assert not r.ok and r.refused and not r.changed
    assert (root / "narrative/n.md").read_bytes() == before
    assert str(r) and r.to_dict()  # written as text and as data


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
def test_the_refusal_of_a_guard_for_a_status_of_the_wrong_kind_carries_a_tuple_as_a_failing_guard_does(
    status,
):
    ordinary = one_gate(("reason",)).guard("open", "locked", None)
    assert isinstance(ordinary, Refusal) and type(ordinary.detail) is tuple
    got = one_gate(("reason",)).guard(status, "locked", None)
    if status is None:  # none is no wrong kind for the status left: the guard runs as it always did
        assert got.kind is RefusalKind.GUARD_FAILED
        return
    assert got.kind is RefusalKind.DECLARATION_UNMET
    assert type(got.detail) is type(ordinary.detail), type(got.detail)
    assert list(got.detail) == [] or all(isinstance(x, str) for x in got.detail)

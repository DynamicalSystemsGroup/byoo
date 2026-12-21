"""WP5f R-17: SCAT's process instance, as it is, lets the base's step trial merge and rename.

The base's step bounds the record types a trial touches by the action's declared `writes` (PC-13, OD4 (a);
`check_writes`), so an instance whose merge and rename support trials but list no written types would have
every trial refused with `DECLARATION_UNMET` (cause `write-undeclared`). This test builds SCAT's instance as
it stands (no `dataclasses.replace`), checks that the base's process assembly accepts it, and runs
`Step.trial` for merge and for rename over a small vault made from SCAT's own ops-test fixtures, with the
operations written over the step's plain records as `test_scat_equality.py` writes them.

What the declarations are, and why those types (SCAT's own page types, `scat_tools.tbox`):

- rename rewrites the links to a node in the bodies of the narratives and node pages and the `node` of each
  link page, and moves the node's page: the four node types, the narrative and the link page. It makes no
  index file, and a contributor page is never read or written (a rename refuses when one links the node).
- merge does the same, removes the node's page, and makes sure the index files exist: those types and the
  index.

The type names below are written out here as literals, apart from SCAT's own constants, so a change of the
declaration is seen against a fixed list.

The vaults are SCAT's node-page vault (`research/node-pages`), the same with its index files taken away (so a
merge makes them), and that vault with a link page of the node made by SCAT's own `link_page` (as SCAT's rename
test does). The mutation checks at the end are kept: a declaration narrowed by one type refuses a trial that
touches it; a trial whose operation writes a type outside the declaration is refused, whatever the action.
"""

from __future__ import annotations

import shutil
from collections.abc import Callable, Mapping
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
import scat_tools
from scat_tools.process import instance as scat_instance
from scat_tools.process import readers
from scat_tools.tbox import INDEX_TYPE, LINK_TYPE
from scat_tools.vault import entry_target, read_vault

from byoo.process import RefusalKind, assemble
from byoo.step import InMemoryTrialPort, Request, Step, Trial, TrialCopy

SCAT = Path(scat_tools.__file__).parents[2]  # packages/scat-tools
NODE_VAULT = SCAT / "research" / "node-pages" / "vault" / "disallowed"
STAGE = "synthesise"  # the stage whose tools are merge and rename (SCAT's lifecycle instance)
CODER = "coder"  # a person role of SCAT's instance
INDEX_FOLDER = "index"
CLEAN = ("right-to-be-forgotten", "data-retention")  # SCAT's merge case
RENAME = ("data-retention", "record-keeping")  # SCAT's rename case

NODE_TYPES = ("affordance", "concern", "stakeholder", "technology")
REWRITTEN = (*NODE_TYPES, "link", "narrative")
EXPECTED = {
    "rename": frozenset(REWRITTEN),
    "merge": frozenset((*REWRITTEN, "index")),
}


def records_of(root: Path) -> dict[str, dict[str, Any]]:
    """The step's records for a vault: one per page keyed by its vault path, one per index file."""
    out: dict[str, dict[str, Any]] = {}
    for page in read_vault(root).pages:
        rec: dict[str, Any] = {
            "type": page.type,
            "name": page.name,
            "status": page.status,
            "links": [link.target for link in page.links],
        }
        node = page.fields.get("node")
        if page.type == LINK_TYPE and isinstance(node, str):
            rec["node"] = entry_target(node)
        out[page.path] = rec
    for path in sorted((root / INDEX_FOLDER).glob("*.base")):
        out[f"{INDEX_FOLDER}/{path.name}"] = {"type": INDEX_TYPE, "of": path.stem, "links": []}
    return out


def _point(rec: dict[str, Any], a: str, to: str) -> None:
    rec["links"] = [to if t == a else t for t in rec["links"]]
    if rec.get("node") == a:
        rec["node"] = to


def _path_of(copy: TrialCopy, name: str) -> str:
    (path,) = [p for p, r in copy.records.items() if r.get("name") == name]
    return path


def merge_op(copy: TrialCopy, params: Mapping[str, Any]) -> None:
    """Fold node `a` into node `b`: links and link-page nodes to `a` point at `b`; a goes; index files exist."""
    a, b = params["a"], params["b"]
    del copy.records[_path_of(copy, a)]
    for rec in copy.records.values():
        _point(rec, a, b)
    for kind in (*NODE_TYPES, "narrative"):
        copy.records.setdefault(
            f"{INDEX_FOLDER}/{kind}.base", {"type": INDEX_TYPE, "of": kind, "links": []}
        )


def rename_op(copy: TrialCopy, params: Mapping[str, Any]) -> None:
    """Give node `a` the name `c`: its record moves to `c`'s path in the same folder; links follow."""
    a, c = params["a"], params["c"]
    old = _path_of(copy, a)
    rec = copy.records.pop(old)
    rec["name"] = c
    copy.records[f"{old.rsplit('/', 1)[0]}/{c}.md"] = rec
    for r in copy.records.values():
        _point(r, a, c)


OPERATIONS: dict[str, Callable[[TrialCopy, Mapping[str, Any]], None]] = {
    "merge": merge_op,
    "rename": rename_op,
}
PARAMS = {"merge": {"a": CLEAN[0], "b": CLEAN[1]}, "rename": {"a": RENAME[0], "c": RENAME[1]}}


def _plain(tmp_path: Path) -> Path:
    root = tmp_path / "vault"
    shutil.copytree(NODE_VAULT, root)
    return root


def _without_index(tmp_path: Path) -> Path:
    root = _plain(tmp_path)
    shutil.rmtree(root / INDEX_FOLDER)
    return root


def _with_link_page(tmp_path: Path) -> Path:
    root = _plain(tmp_path)
    narrative = next(n for n in scat_tools.load(root).narratives if RENAME[0] in n.nodes)
    made = scat_tools.link_page(narrative.name, RENAME[0], root=root)
    assert made.ok, str(made)
    return root


VAULTS = {"plain": _plain, "no-index": _without_index, "link-page": _with_link_page}
# what a trial of each action writes on each vault (the node is a concern; the index files exist unless taken
# away; a link page is there only in the third)
WRITTEN = {
    ("merge", "plain"): {"concern", "narrative"},
    ("rename", "plain"): {"concern", "narrative"},
    ("merge", "no-index"): {"concern", "narrative", "index"},
    ("rename", "no-index"): {"concern", "narrative"},
    ("rename", "link-page"): {"concern", "narrative", "link"},
}
CASES = sorted(WRITTEN)
IDS = [f"{a}-{v}" for a, v in CASES]


def run_trial(root: Path, action: str, onto=None, operations=None):
    """`Step.trial` of `action` on the vault's records, over `onto` (default: SCAT's instance as it is)."""
    records = records_of(root)
    port = InMemoryTrialPort(stage=STAGE, records=records)
    step = Step(onto or scat_instance.ontology(), port, operations=operations or OPERATIONS)
    params = PARAMS[action]
    named = [p for p, r in records.items() if r.get("name") in (params["a"], params.get("b"))]
    version = port.version()
    got = step.trial(Request(action, "a coder", CODER, {}, {**params, "records": named}))
    assert port.version() == version and port.trajectory() == ()  # a trial applies nothing
    return got


def _declaring(action: str, writes: tuple[str, ...]):
    onto = scat_instance.ontology()
    actions = tuple(replace(a, writes=writes) if a.name == action else a for a in onto.actions)
    return replace(onto, actions=actions)


def _refused(got, cause: str, detail: str) -> None:
    assert not isinstance(got, Trial), "the trial was not refused"
    assert got.kind is RefusalKind.DECLARATION_UNMET
    assert got.cause == cause and got.detail == detail


# ---- SCAT's instance as it is


def test_scat_s_instance_assembles():
    onto = scat_instance.ontology()
    assert assemble(onto, readers.REGISTRY.names()) is onto


@pytest.mark.parametrize("action", ["merge", "rename"])
def test_the_declared_writes_are_exactly_the_types_the_operation_can_reach(action):
    declared = scat_instance.ontology().action(action).writes
    assert len(declared) == len(set(declared)) and frozenset(declared) == EXPECTED[action]


@pytest.mark.parametrize(("action", "vault"), CASES, ids=IDS)
def test_the_instance_as_it_is_trials_merge_and_rename_without_refusal(tmp_path, action, vault):
    got = run_trial(VAULTS[vault](tmp_path), action)
    assert isinstance(got, Trial), got  # no refusal, in particular no DECLARATION_UNMET
    assert got.touched and got.written == WRITTEN[(action, vault)]
    assert got.written <= set(scat_instance.ontology().action(action).writes)


# ---- the mutation check, kept


@pytest.mark.parametrize(("action", "vault"), CASES, ids=IDS)
def test_narrowing_a_declaration_by_one_type_refuses_the_trial(tmp_path, action, vault):
    """Each type the trial writes, left out of the declaration, is a refusal naming it."""
    root = VAULTS[vault](tmp_path)
    declared = scat_instance.ontology().action(action).writes
    for dropped in sorted(WRITTEN[(action, vault)]):
        narrowed = tuple(t for t in declared if t != dropped)
        got = run_trial(root, action, _declaring(action, narrowed))
        _refused(got, "write-undeclared", dropped)


@pytest.mark.parametrize(("action", "vault"), CASES, ids=IDS)
def test_an_operation_writing_a_type_outside_the_declaration_is_refused(tmp_path, action, vault):
    """A contributor page is never read or written by either action: the declaration leaves it out."""
    real = OPERATIONS[action]

    def stray(copy: TrialCopy, params: Mapping[str, Any]) -> None:
        real(copy, params)
        copy.records["contributor/x.md"] = {"type": "contributor", "name": "x", "links": []}

    got = run_trial(VAULTS[vault](tmp_path), action, operations={**OPERATIONS, action: stray})
    _refused(got, "write-undeclared", "contributor")


def test_a_rename_that_makes_an_index_file_is_refused(tmp_path):
    """The index type is merge's alone: a rename that made an index file would exceed its declaration."""

    def indexing(copy: TrialCopy, params: Mapping[str, Any]) -> None:
        rename_op(copy, params)
        copy.records["index/concern.base"] = {"type": INDEX_TYPE, "of": "concern", "links": []}

    got = run_trial(
        _without_index(tmp_path), "rename", operations={**OPERATIONS, "rename": indexing}
    )
    _refused(got, "write-undeclared", "index")

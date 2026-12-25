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

import os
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

from byoo.process import Effect, RefusalKind, assemble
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


def _make_link_pages(root: Path) -> None:
    """A link page, made by SCAT's own `link_page`, for each node the merge and the rename move."""
    for node in (CLEAN[0], RENAME[0]):
        narrative = next(n for n in scat_tools.load(root).narratives if node in n.nodes)
        made = scat_tools.link_page(narrative.name, node, root=root)
        assert made.ok, str(made)


def _with_link_page(tmp_path: Path) -> Path:
    root = _plain(tmp_path)
    _make_link_pages(root)
    return root


VAULTS = {"plain": _plain, "no-index": _without_index, "link-page": _with_link_page}
# what a trial of each action writes on each vault (the node is a concern; the index files exist unless taken
# away; a link page is there only in the third)
WRITTEN = {
    ("merge", "plain"): {"concern", "narrative"},
    ("rename", "plain"): {"concern", "narrative"},
    ("merge", "no-index"): {"concern", "narrative", "index"},
    ("rename", "no-index"): {"concern", "narrative"},
    ("merge", "link-page"): {"concern", "narrative", "link"},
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


# ---- all twelve writing actions declare what they write

LAYERS = ("affordance", "concern", "stakeholder", "technology")
# the record types each writing action declares, written out here against SCAT's own page types (the
# upper bound of what the operation changes, adds or removes; `packages/scat-tools/src/scat_tools/ops/`)
DECLARED = {
    "stub": {*LAYERS, "narrative", "contributor"},  # creates one page of the type it is given
    "stub_links": set(LAYERS),  # creates the node pages a row end or a statement hop names
    "set_broader": set(LAYERS),  # rewrites `broader` of one node page
    "link_page": {"link"},  # creates one link page
    "index": {"index"},  # creates the Base files
    "set_status": {*LAYERS, "narrative", "contributor"},  # a page of a type that carries a status
    "record_edge": {*LAYERS, "narrative"},  # a row in a narrative; stubs the narrative and the ends
    "remove_edge": {"narrative"},  # deletes rows
    "record_statement": {*LAYERS, "narrative"},  # a statement in a narrative; stubs the nodes
    "remove_statement": {"narrative"},  # deletes a statement
    "merge": EXPECTED["merge"],
    "rename": EXPECTED["rename"],
}


def _unwritten(onto) -> list[str]:
    """The actions whose effect writes (anything but a read) that declare no record type."""
    return sorted(a.name for a in onto.actions if a.effect is not Effect.READ and not a.writes)


def test_there_are_twelve_writing_actions_and_each_declares_the_types_it_writes():
    onto = scat_instance.ontology()
    writing = {a.name for a in onto.actions if a.effect is not Effect.READ}
    assert writing == set(DECLARED) and len(writing) == 12
    for name, types in DECLARED.items():
        declared = onto.action(name).writes
        assert len(declared) == len(set(declared)) and set(declared) == types, name
    assert _unwritten(onto) == []  # the structural check: no writing action lists nothing
    assert all(not a.writes for a in onto.actions if a.effect is Effect.READ)


@pytest.mark.parametrize("name", sorted(DECLARED))
def test_setting_one_declaration_back_to_nothing_fails_the_structural_check(name):
    """The mutation check: any one of the twelve emptied is found."""
    assert _unwritten(_declaring(name, ())) == [name]


def _snapshot(root: Path) -> dict[str, bytes]:
    return {
        str(Path(d, f).relative_to(root)): Path(d, f).read_bytes()
        for d, _, files in os.walk(root)
        for f in files
    }


def _types_of(root: Path) -> dict[str, str]:
    """The record type of each file of a vault: a page's `type`, `index` for a Base file."""
    out = {p.path: p.type for p in read_vault(root).pages}
    for path in (root / INDEX_FOLDER).glob("*.base"):
        out[f"{INDEX_FOLDER}/{path.name}"] = INDEX_TYPE
    return out


def touched_types(root: Path, operation: Callable[[Path], Any]) -> set[str]:
    """Run a real SCAT operation on the vault and name the types of the files it created, changed or
    removed (read from the vault as it was and as it is: the type of a removed file is its old one)."""
    before_files, before_types = _snapshot(root), _types_of(root)
    result = operation(root)
    assert result.ok, str(result)
    after_files, after_types = _snapshot(root), _types_of(root)
    paths = {
        p
        for p in before_files.keys() | after_files.keys()
        if before_files.get(p) != after_files.get(p)
    }
    assert paths, "the operation changed nothing"
    unknown = {p for p in paths if p not in before_types and p not in after_types}
    assert not unknown, f"files that are no record: {sorted(unknown)}"  # e.g. scat.toml
    return {after_types.get(p) or before_types[p] for p in paths}


def _vault(tmp_path: Path, mode: str = "disallowed", index: bool = True) -> Path:
    root = tmp_path / "vault"
    shutil.copytree(NODE_VAULT.parent / mode, root)
    if not index:
        shutil.rmtree(root / INDEX_FOLDER)
    return root


def _first(root: Path, type_: str) -> str:
    return min(p.name for p in read_vault(root).pages if p.type == type_)


S = scat_tools
EDGE = ("holds", "new-holder", "new-concern", ["new-narrative"])


def _record_edge(root: Path):
    return S.record_edge(*EDGE, root=root)


def _with_edge(root: Path) -> None:
    assert S.record_edge(*EDGE, root=root).ok


def _remove_edge(root: Path):
    return S.remove_edge("new-holder", "new-concern", root=root)


def _with_statement(root: Path) -> None:
    assert S.stub("new-narrative", type="narrative", root=root).ok
    assert S.record_statement(
        "new-narrative", ["new-holder", "new-concern"], ["holds"], root=root
    ).ok


def _with_narrative(root: Path) -> None:
    assert S.stub("new-narrative", type="narrative", root=root).ok


def _record_statement(root: Path):
    return S.record_statement("new-narrative", ["new-holder", "new-concern"], ["holds"], root=root)


def _with_dangling_row(root: Path) -> None:
    _with_narrative(root)
    page = root / "narrative" / "new-narrative.md"
    page.write_text(
        page.read_text(encoding="utf-8")
        + "\n## Edges told\n\n| from | type | to | note |\n|---|---|---|---|\n"
        + "| [[ghost-holder]] | holds | [[ghost-concern]] | |\n",
        encoding="utf-8",
    )


def _link_page(root: Path):
    narrative = next(iter(S.load(root).narratives))
    return S.link_page(narrative.name, min(narrative.nodes), root=root)


def _set_broader(root: Path):
    return S.set_broader(
        *sorted(p.name for p in read_vault(root).pages if p.type == "concern")[:2], root=root
    )


def _status(type_: str, to: str):
    return lambda root: S.set_status(_first(root, type_), to, root=root)


def _stub(type_: str):
    return lambda root: S.stub("new-page", type=type_, root=root)


NONE = None
# (action, vault, what is made ready first, the SCAT call), after the cases of `packages/scat-tools/tests/ops`:
# stub (test_ops_stub), set_status (test_ops_status), record_edge and remove_edge (test_ops_edges),
# record_statement, remove_statement, stub_links and set_broader (test_ops_statement), link_page
# (test_ops_link_page), index (test_ops_index), merge and rename (test_ops_merge, test_ops_rename)
SCENARIOS = [
    *[("stub", "disallowed", NONE, _stub(t), t) for t in (*LAYERS, "narrative")],
    ("stub", "optional", NONE, _stub("contributor"), "contributor"),
    ("index", "no-index", NONE, lambda r: S.index(root=r), "index"),
    *[
        ("set_status", m, NONE, _status(t, "stub"), f"{t}-{m}")
        for m in ("disallowed", "optional", "required")
        for t in LAYERS
    ],
    ("set_status", "disallowed", NONE, _status("narrative", "draft"), "narrative"),
    ("set_status", "optional", NONE, _status("contributor", "draft"), "contributor"),
    ("record_edge", "disallowed", NONE, _record_edge, "stubs-ends-and-narrative"),
    ("remove_edge", "disallowed", _with_edge, _remove_edge, "the-row"),
    ("record_statement", "disallowed", _with_narrative, _record_statement, "stubs-nodes"),
    (
        "remove_statement",
        "disallowed",
        _with_statement,
        lambda r: S.remove_statement("new-narrative", 1, root=r),
        "the-statement",
    ),
    ("stub_links", "disallowed", _with_dangling_row, lambda r: S.stub_links(root=r), "row-ends"),
    ("link_page", "disallowed", NONE, _link_page, "one"),
    ("set_broader", "disallowed", NONE, _set_broader, "one-node"),
    ("merge", "no-index", NONE, lambda r: S.merge(*CLEAN, root=r), "makes-index"),
    ("merge", "disallowed", NONE, lambda r: S.merge(*CLEAN, root=r), "plain"),
    ("merge", "disallowed", _make_link_pages, lambda r: S.merge(*CLEAN, root=r), "link-page"),
    ("rename", "disallowed", NONE, lambda r: S.rename(*RENAME, root=r), "plain"),
]


@pytest.mark.parametrize(
    ("action", "mode", "prepare", "call", "label"),
    SCENARIOS,
    ids=[f"{a}-{m}-{n}" for a, m, _, _, n in SCENARIOS],
)
def test_the_declared_types_cover_what_scat_s_own_operation_touches(
    tmp_path, action, mode, prepare, call, label
):
    """Run SCAT's real operation on a vault; every type of file it created, changed or removed is declared."""
    root = _vault(tmp_path, "disallowed" if mode == "no-index" else mode, index=mode != "no-index")
    if prepare:
        prepare(root)
    touched = touched_types(root, call)
    declared = set(scat_instance.ontology().action(action).writes)
    assert touched and touched <= declared, (
        f"{action}: touched {sorted(touched)}, declared {sorted(declared)}"
    )


def test_a_merge_on_a_vault_with_a_link_page_writes_the_link_type(tmp_path):
    """The link type is exercised by SCAT's real merge, not only listed: its link page's `node` is rewritten."""
    root = _vault(tmp_path)
    _make_link_pages(root)
    touched = touched_types(root, lambda r: S.merge(*CLEAN, root=r))
    assert "link" in touched and touched <= set(scat_instance.ontology().action("merge").writes)


def test_every_writing_action_has_a_scenario_that_runs_scat_s_own_operation():
    """No action is left to the structural check alone: each of the twelve has a case above."""
    assert {a for a, *_ in SCENARIOS} == set(DECLARED)

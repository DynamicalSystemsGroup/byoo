"""WP5f R-17, OD5 (a): SCAT's merge and rename trials equal the base's trial of the same action.

SCAT keeps its own merge and rename (OD5 (a)). This test shows that what SCAT's own trial of the operation
(`plan=True`: everything is built and judged in a temporary copy of the vault, nothing is written) says it
would touch is what the base's step finds by comparison when it runs a trial of the same action over the
same state: the same touched set, record for record.

How each side is read.

- SCAT's side: the result of `scat_tools.merge(a, b, plan=True)` or `scat_tools.rename(a, c, plan=True)`.
  A merge reports the pages it would change (`changed`), the page it would remove (`removed`, a's) and the
  pages it would create (`created`, index pages); a rename reports `changed` and the page it would move
  (`moved`: the old path goes, the new one comes). The touched set is the union, as vault paths.
- The base's side: the vault is read through SCAT's loading layer (`read_vault`, the reader the domain
  adapter `tests/domain/scat_vault_adapter.py` uses) into the step's plain records, one per page, keyed by
  its vault path: its type, name, status, the targets of its body links in order (SCAT reads no other link,
  its vault contract section 3) and, for a link page, the node its `node` field names; and one record per
  index file the vault holds (`index/<type>.base`, which is not a page). The operation is the same edit over
  those records, written here and not borrowed from SCAT: every body link to `a` and every link page's
  `node` naming `a` is pointed at `b` (or `c`); a merge removes a's record and, as SCAT's merge does, makes
  sure an index record exists for each indexed type (a vault that has its index files gets none new); a
  rename moves a's record to the new path under the new name. The base's `Step.trial` runs it on a trial
  copy and finds the touched set by comparing the copy with the state (OD4 (a)); this test never tells the
  step what was touched.

The process ontology is SCAT's own instance (`scat_tools.process.instance.ontology()`), at the stage that
offers merge and rename (synthesise), with one change made here and recorded in `WP5f-review.md`: SCAT's
instance declares no record types written for merge and rename (`writes=()`), so the step, which bounds a
trial by the declared types (PC-13, OD4 (a)), would refuse both trials with `DECLARATION_UNMET`
(`write-undeclared`). The test gives the two actions the page types as their written types; nothing else of
the instance is changed.

The cases are the ones SCAT's own tests run merge and rename on (`packages/scat-tools/tests/ops/`,
`mergeutil.py`): the three node-page vaults (attribution disallowed, optional, required) with the clean
merge, the merge of a page with a body, the merge that joins two rows into one, and the rename; the range
vault's clean merge; and the two link-page cases (a merge in the small vault `test_a_link_page_of_a_follows_to_b`
builds, a rename after SCAT's `link_page` makes one, as `test_a_link_page_of_the_node_follows_it` does). The
recorded corpus of the differential (`tests/domain/data/scat_corpus.json.gz`) holds the vault states SCAT's
checks were called on, not the operations, so the operation cases come from SCAT's tests themselves.

The mutants at the end are the mutation check, kept: an operation that touches one record more, or one
fewer, than the real one gives a touched set that differs from SCAT's, so the equality would go red.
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
from scat_tools.tbox import INDEX_TYPE, LINK_TYPE, TBOX
from scat_tools.vault import entry_target, read_vault

from byoo.step import InMemoryTrialPort, Request, Step, Trial, TrialCopy

SCAT = Path(scat_tools.__file__).parents[2]  # packages/scat-tools
NODE_VAULTS = SCAT / "research" / "node-pages" / "vault"
RANGE_VAULT = SCAT / "research" / "range" / "koi" / "vault"
MODES = ("disallowed", "optional", "required")
STAGE = "synthesise"  # the stage whose tools are merge and rename (SCAT's lifecycle instance)
CODER = "coder"  # a person role of SCAT's instance

# the cases of SCAT's tests (`packages/scat-tools/tests/ops/mergeutil.py` and `test_ops_rename.py`)
CLEAN = ("right-to-be-forgotten", "data-retention")
WITH_BODY = ("forum-bot", "scheduler")
DUPLICATE_SEED = ("weekly-digest", "digest-email")
RANGE_CLEAN = ("closing-the-loop", "requisite-variety")
RENAME = ("data-retention", "record-keeping")

PAGE_TYPES = tuple(sorted(set(TBOX.page_types)))
# the types that have an index file (page contracts 9)
INDEXED = (*TBOX.layers, TBOX.table_type.slug)
INDEX_FOLDER = "index"


# ---- the base's state, read from the vault


def records_of(root: Path) -> dict[str, dict[str, Any]]:
    """The step's records for a vault: one per page, keyed by its vault path."""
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
    """Fold node `a` into node `b` over the records: links and link-page nodes to `a` point at `b`; a goes."""
    a, b = params["a"], params["b"]
    del copy.records[_path_of(copy, a)]
    for rec in copy.records.values():
        _point(rec, a, b)
    for kind in INDEXED:  # a merge makes sure the index files exist (SCAT's merge docstring)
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


def ontology():
    """SCAT's process instance, with merge and rename given the page types as their written types (the one
    change, recorded in `WP5f-review.md`: the instance declares none)."""
    onto = scat_instance.ontology()
    actions = tuple(
        replace(a, writes=PAGE_TYPES) if a.name in OPERATIONS else a for a in onto.actions
    )
    return replace(onto, actions=actions)


def base_trial(root: Path, action: str, params: dict[str, Any], operations=None) -> Trial:
    records = records_of(root)
    port = InMemoryTrialPort(stage=STAGE, records=records)
    step = Step(ontology(), port, operations=operations or OPERATIONS)
    named = [p for p, r in records.items() if r.get("name") in (params["a"], params.get("b"))]
    version = port.version()
    got = step.trial(Request(action, "a coder", CODER, {}, {**params, "records": named}))
    assert isinstance(got, Trial), got
    assert port.version() == version and port.trajectory() == ()  # a trial applies nothing
    return got


# ---- SCAT's side


def scat_touched(result) -> frozenset[str]:
    assert result.ok and result.plan, str(result)
    if result.operation == "merge":
        return frozenset(result.changed) | set(result.removed) | set(result.created)
    return frozenset(result.changed) | set(result.moved)


def _copy(source: Path, tmp_path: Path) -> Path:
    dest = tmp_path / "vault"
    shutil.copytree(source, dest)
    return dest


def _link_page_vault(tmp_path: Path) -> Path:
    """The small vault of SCAT's `test_a_link_page_of_a_follows_to_b`, as that test writes it."""
    front = '---\ntype: concern\nstatus: draft\ntitle: "{}"\ndescription: "d"\n---\n'
    narr = (
        '---\ntype: narrative\nstatus: draft\ntitle: "N"\nkind: scenario\nclaim_type: actual\n---\n'
        "[[s]], [[a]] and [[b]].\n\n## Edges told\n\n| from | type | to | note |\n|---|---|---|---|\n"
        "| [[s]] | holds | [[a]] | |\n"
    )
    files = {
        "scat.toml": "attribution = 'disallowed'\n\n[caps]\nstakeholder = 4\n",
        "stakeholder/s.md": '---\ntype: stakeholder\nstatus: draft\ntitle: "S"\ndescription: "d"\n---\n',
        "concern/a.md": front.format("A"),
        "concern/b.md": front.format("B"),
        "narrative/n.md": narr,
        "link/n-a.md": '---\ntype: link\nnarrative: "[[n]]"\nnode: "[[a]]"\n---\nOnly this account says so.\n',
    }
    root = tmp_path / "vault"
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    return root


def _with_link_page(tmp_path: Path) -> Path:
    """A node-page vault with a link page of the node to rename, made by SCAT's `link_page`, as SCAT's
    `test_a_link_page_of_the_node_follows_it` does."""
    root = _copy(NODE_VAULTS / "disallowed", tmp_path)
    narrative = next(n for n in scat_tools.load(root).narratives if RENAME[0] in n.nodes)
    made = scat_tools.link_page(narrative.name, RENAME[0], root=root)
    assert made.ok, str(made)
    return root


MERGES = [
    *[(f"{m}-clean", NODE_VAULTS / m, CLEAN) for m in MODES],
    *[(f"{m}-with-body", NODE_VAULTS / m, WITH_BODY) for m in MODES],
    *[(f"{m}-rows-joined", NODE_VAULTS / m, DUPLICATE_SEED) for m in MODES],
    ("range-clean", RANGE_VAULT, RANGE_CLEAN),
]


def _merge_case(source: Path | None, tmp_path: Path) -> Path:
    return _link_page_vault(tmp_path) if source is None else _copy(source, tmp_path)


# ---- the equality


@pytest.mark.parametrize(
    "source,pair",
    [(s, p) for _, s, p in MERGES] + [(None, ("a", "b"))],
    ids=[i for i, _, _ in MERGES] + ["link-page-merge"],
)
def test_scat_merge_trial_equals_the_base_trial(source, pair, tmp_path):
    root = _merge_case(source, tmp_path)
    a, b = pair
    scat = scat_touched(scat_tools.merge(a, b, plan=True, root=root))
    base = base_trial(root, "merge", {"a": a, "b": b})
    assert base.touched == scat, (
        f"base only: {sorted(base.touched - scat)}; SCAT only: {sorted(scat - base.touched)}"
    )
    assert f"{a}.md" in {p.rsplit("/", 1)[-1] for p in scat}  # a's page goes, on both sides


@pytest.mark.parametrize(
    "make,mode", [*(("node-pages", m) for m in MODES), ("link-page", MODES[0])]
)
def test_scat_rename_trial_equals_the_base_trial(make, mode, tmp_path):
    root = (
        _copy(NODE_VAULTS / mode, tmp_path) if make == "node-pages" else _with_link_page(tmp_path)
    )
    a, c = RENAME
    scat = scat_touched(scat_tools.rename(a, c, plan=True, root=root))
    base = base_trial(root, "rename", {"a": a, "c": c})
    assert base.touched == scat, (
        f"base only: {sorted(base.touched - scat)}; SCAT only: {sorted(scat - base.touched)}"
    )
    if make == "link-page":
        assert any(p.startswith("link/") for p in scat)


# ---- the mutation check, kept


def _one_more(op):
    def mutant(copy: TrialCopy, params: Mapping[str, Any]) -> None:
        held = {n: dict(r, links=list(r["links"])) for n, r in copy.records.items()}
        op(copy, params)
        untouched = sorted(n for n in held if copy.records.get(n) == held[n])
        copy.records[untouched[0]]["links"].append("x")  # one page more, given a link

    return mutant


def _one_fewer(op):
    def mutant(copy: TrialCopy, params: Mapping[str, Any]) -> None:
        held = {n: dict(r, links=list(r["links"])) for n, r in copy.records.items()}
        op(copy, params)
        changed = sorted(n for n in held if n in copy.records and copy.records[n] != held[n])
        copy.records[changed[0]] = held[changed[0]]  # one linking page left as it was

    return mutant


@pytest.mark.parametrize("mutate", [_one_more, _one_fewer], ids=["one-more", "one-fewer"])
@pytest.mark.parametrize("action", ["merge", "rename"])
def test_an_operation_touching_one_record_more_or_fewer_breaks_the_equality(
    mutate, action, tmp_path
):
    root = _copy(NODE_VAULTS / "disallowed", tmp_path)
    if action == "merge":
        params = {"a": CLEAN[0], "b": CLEAN[1]}
        scat = scat_touched(scat_tools.merge(*CLEAN, plan=True, root=root))
    else:
        params = {"a": RENAME[0], "c": RENAME[1]}
        scat = scat_touched(scat_tools.rename(*RENAME, plan=True, root=root))
    ops = dict(OPERATIONS, **{action: mutate(OPERATIONS[action])})
    got = base_trial(root, action, params, operations=ops)
    assert got.touched != scat
    assert len(got.touched ^ scat) == 1

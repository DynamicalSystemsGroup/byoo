"""R-15: the one new check, and nothing else, is new to SCAT's users. Every read `scat` has (the three scopes of
`check`, `status`, `edge_table`, `layered`, `fingerprint`, `trace`, `evidence`, `review`, `attribution`, as in
SCAT's own golden test) is run on a copy of each sample vault with a store and on another without one. The
documents are the same, as printed and as JSON; the only difference in the files is the store; and where a hand
edit leaves page and store disagreeing, the only difference in `check` is the findings of `SCAT-RECORDS`."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest
import scat_tools
from adoptkit import ACTOR, SAMPLES, page_at, tree
from scat_tools import records
from scat_tools.tbox import TBOX
from scat_tools.vault import read_vault

RULE = "SCAT-RECORDS"


def calls(root: Path):
    """Every read the vault supports, as (key, thunk): the list of SCAT's golden test (`test_wp42_golden`)."""
    vault = read_vault(root)
    pages = sorted(vault.pages, key=lambda p: p.path)
    yield "check", lambda: scat_tools.check(root=root)
    yield "status", lambda: scat_tools.status(root=root)
    for p in pages:
        yield f"check:{p.path}", lambda p=p: scat_tools.check(p.path, root=root)
        yield (
            f"check-n:{p.path}",
            lambda p=p: scat_tools.check(p.path, neighborhood=True, root=root),
        )
        yield f"status:{p.path}", lambda p=p: scat_tools.status(p.path, root=root)
    for slug in TBOX.edge_types:
        yield f"edge_table:{slug}", lambda slug=slug: scat_tools.edge_table(slug, root=root)
    yield "layered", lambda: scat_tools.layered(root=root)
    for p in pages:
        name = Path(p.path).stem
        if p.type == "narrative":
            yield f"fingerprint:{name}", lambda name=name: scat_tools.fingerprint(name, root=root)
        if p.type in TBOX.layers:
            yield f"trace:{name}", lambda name=name: scat_tools.trace(name, root=root)
            yield f"evidence:{name}", lambda name=name: scat_tools.evidence(name, root=root)
    yield "review", lambda: scat_tools.review(root=root)
    yield "attribution", lambda: scat_tools.attribution(root=root)


def document(thunk, root: Path) -> tuple[str, str]:
    result = thunk()
    text = str(result).replace(str(root), "<root>")
    data = json.dumps(result.to_dict(), sort_keys=True, default=str).replace(str(root), "<root>")
    return text, data


def vaults():
    for key, (source, subs, _) in SAMPLES.items():
        for sub in subs:
            yield pytest.param(key, sub, id=f"{key}:{sub or 'all'}")


def pair(key, sub, base: Path) -> tuple[Path, Path]:
    """The vault (or sub-vault) twice: the first is adopted, the second is left as it is."""
    source = SAMPLES[key][0] / sub
    out = []
    for name in ("with", "without"):
        root = base / name
        shutil.copytree(source, root)
        out.append(root)
    return out[0], out[1]


@pytest.mark.parametrize(("key", "sub"), vaults())
def test_every_result_is_the_same_with_and_without_a_store(key, sub, tmp_path, ticker):
    with_store, without = pair(key, sub, tmp_path)
    records.adopt(with_store, actor=ACTOR, clock=ticker)
    assert records.has_store(with_store) and not records.has_store(without)
    asked = dict(calls(with_store))
    assert len(asked) > 20
    others = dict(calls(without))
    assert asked.keys() == others.keys()
    differing = [k for k in asked if document(asked[k], with_store) != document(others[k], without)]
    assert differing == []


@pytest.mark.parametrize(("key", "sub"), vaults())
def test_the_only_difference_in_the_files_is_the_store(key, sub, tmp_path, ticker):
    with_store, without = pair(key, sub, tmp_path)
    records.adopt(with_store, actor=ACTOR, clock=ticker)
    after, before = tree(with_store), tree(without)
    assert {k for k in after if k not in before} == {k for k in after if k.startswith(".byoo/")}
    assert {k for k in before if k not in after} == set()
    assert {
        k for k in before if after[k] != before[k]
    } == set()  # no page, index or config rewritten
    written = [k for k in after if k.startswith(".byoo/")]
    # a record per page above the initial status, and the marker
    above = sum(
        1
        for p in read_vault(without).pages
        if isinstance(p.status, str) and p.status != records.initial_status()
    )
    assert len([k for k in written if k.endswith(".ttl")]) == above


def test_where_a_hand_edit_parts_page_and_store_only_the_findings_of_the_rule_differ(
    examples_pair, ticker
):
    with_store, without = examples_pair
    records.adopt(with_store, actor=ACTOR, clock=ticker)
    name = page_at(without, "done", "concern")
    for root in (with_store, without):  # the same hand edit in both
        page = next(root.rglob(f"{name}.md"))
        page.write_text(page.read_text().replace("status: done", "status: draft"), encoding="utf-8")
    a, b = scat_tools.check(root=with_store), scat_tools.check(root=without)
    mine = [p for p in a.problems if p.rule == RULE]
    assert len(mine) == 1 and not [p for p in b.problems if p.rule == RULE]
    rest = [p.to_dict() for p in a.problems if p.rule != RULE]
    assert rest == [p.to_dict() for p in b.problems]
    # and the same at every other scope: the page's own check carries its finding, the others none
    for page in read_vault(without).pages:
        x = scat_tools.check(page.path, root=with_store)
        y = scat_tools.check(page.path, root=without)
        assert [p.to_dict() for p in x.problems if p.rule != RULE] == [
            p.to_dict() for p in y.problems
        ]
        assert [p for p in x.problems if p.rule == RULE] == ([] if page.name != name else mine)

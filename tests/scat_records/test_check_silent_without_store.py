"""R-7, R-15: a vault with no store gets nothing from the reconciliation check, and says nothing. SCAT's output of
`check` is, byte for byte, what it is with the rule not registered, for the five sample vaults (13, 36 and the
three sub-vaults of `node-pages`, 210 pages), at the vault scope, every page and every neighborhood; and the
check creates nothing."""

from __future__ import annotations

import json
import shutil

import pytest
from adoptkit import SAMPLES, tree
import scat_tools
from scat_tools import checks, records
from scat_tools.checks import ctx
from scat_tools.vault import read_vault


RULE = "SCAT-RECORDS"


def samples():
    for key, (source, subs, _) in SAMPLES.items():
        for sub in subs:
            yield pytest.param(source / sub, id=f"{key}:{sub or 'all'}")


def outputs(root):
    """`check` as printed and as the contract's JSON gives it, for the vault, each page, each neighborhood."""
    out = {}
    found = scat_tools.check(root=root)
    out["vault"] = (str(found), json.dumps(found.to_dict(), sort_keys=True))
    for page in sorted(p.path for p in read_vault(root).pages):
        for key, neighborhood in (("page", False), ("neighborhood", True)):
            r = scat_tools.check(page, neighborhood=neighborhood, root=root)
            out[f"{key}:{page}"] = (str(r), json.dumps(r.to_dict(), sort_keys=True))
    return out


@pytest.mark.parametrize("root", samples())
def test_a_vault_with_no_store_is_byte_identical_with_and_without_the_rule(
    root, tmp_path, monkeypatch
):
    copy = tmp_path / "v"
    shutil.copytree(root, copy)
    assert not records.has_store(copy)
    with_rule = outputs(copy)
    assert not any(RULE in text for pair in with_rule.values() for text in pair)
    before = tree(copy)
    with monkeypatch.context() as m:
        from scat_tools.checks import records as new

        mine = {f for f in (*ctx.PAGE_RULES, *ctx.VAULT_RULES) if f.__module__ == new.__name__}
        assert mine
        m.setattr(checks.run, "PAGE_RULES", [f for f in ctx.PAGE_RULES if f not in mine])
        m.setattr(checks.run, "VAULT_RULES", [f for f in ctx.VAULT_RULES if f not in mine])
        assert outputs(copy) == with_rule
    assert tree(copy) == before  # nothing was created, not even `.byoo`


def test_the_rule_is_in_the_registry_and_its_functions_are_registered():
    from scat_tools.checks import records as new

    mine = [f for f in (*ctx.PAGE_RULES, *ctx.VAULT_RULES) if f.__module__ == new.__name__]
    assert len(mine) == 2  # one for the findings of a page, one for those of the records

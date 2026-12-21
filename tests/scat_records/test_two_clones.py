"""Two clones adopt the same vault (the limit stated in docs/records-store.md): each page above the initial status
has two baselines, a fork per page after the merge, and one status change per page clears it."""

from __future__ import annotations

import shutil

from adoptkit import ACTOR, Ticker
from scat_tools import records
from scat_tools.vault import read_vault


def test_two_baselines_of_one_page_are_a_fork_and_one_status_change_per_page_clears_it(
    examples, tmp_path
):
    clone = tmp_path / "clone"
    shutil.copytree(examples, clone)
    records.adopt(examples, actor=ACTOR, clock=Ticker("2026-12-21T10:00:00+00:00"))
    records.adopt(clone, actor="other", clock=Ticker("2026-12-21T11:00:00+00:00"))
    for path in records.store_path(clone).glob(
        "*.ttl"
    ):  # the merge: both clones' files in one folder
        shutil.copy(path, records.store_path(examples) / path.name)
    above = {p.name: p.status for p in read_vault(examples).pages if p.status != "stub"}
    found = records.reconcile(examples)
    assert {(f.kind, f.subject) for f in found} == {("fork", n) for n in above}
    for name, status in above.items():
        # a change follows every head; `from` may name any one head's `to` (both baselines say the same)
        code = records.main(
            ["status-change", "--vault", str(examples), "--subject", name]
            + ["--from", status, "--to", status, "--actor", ACTOR]
        )
        assert code == 0
    assert records.reconcile(examples) == ()

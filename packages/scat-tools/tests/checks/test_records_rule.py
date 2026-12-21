"""SCAT-RECORDS: the seeded-defect test the catalogue's coverage test asks of every rule. The rule's own tests
(each kind of finding, the fixes, silence without a store) are at the repository root, `tests/scat_records/`."""

import shutil

from helpers import EXAMPLES

from scat_tools import records
from scat_tools.checks import check_vault
from scat_tools.vault import read_vault


def test__scat_records__a_hand_edit_of_status_is_one_warning_and_a_vault_with_no_store_none(
    tmp_path,
):
    root = tmp_path / "vault"
    shutil.copytree(EXAMPLES, root)
    assert [p for p in check_vault(read_vault(root)).problems if p.rule == "SCAT-RECORDS"] == []
    records.adopt(root, actor="seed")
    page = root / "concern" / "quick-checkout.md"
    page.write_text(page.read_text().replace("status: done", "status: draft"), encoding="utf-8")
    (found,) = [p for p in check_vault(read_vault(root)).problems if p.rule == "SCAT-RECORDS"]
    assert (found.severity, found.file) == ("warning", "concern/quick-checkout.md")
    assert found.what.startswith("unrecorded-status: ")

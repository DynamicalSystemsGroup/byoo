"""The record readers (`tests/support/records.py`): `declared_ids` reads the one ledger line of a record, and
`table_ids` the ids in the first column of its tables, each with a regex of its own (never the parser a test checks).

A ledger line starts `Issued:` and lists the ids issued as ranges (`FW-1 to FW-9`) or single ids, separated by commas,
then `Withdrawn:` and the ids withdrawn from them (or `none`), and ends with a full stop. The ids of one prefix are
read from it, so that a record that issues several kinds of id states them in its one line.
"""

from __future__ import annotations

import pytest
from support import records

LEDGER = """# A register

Some prose that names FW-99 and a range FW-1 to FW-3 in passing.

Issued: FW-1 to FW-6, FW-9, AX-7 to AX-9, SCAT-NAME. Withdrawn: FW-2, FW-5, AX-8.

| Item | What |
|---|---|
| FW-1 | one |
"""


def write(tmp_path, text):
    path = tmp_path / "record.md"
    path.write_text(text, encoding="utf-8")
    return path


def test_the_issued_range_and_single_ids_less_the_withdrawn_ones(tmp_path):
    path = write(tmp_path, LEDGER)
    assert records.declared_ids(path, "FW") == {"FW-1", "FW-3", "FW-4", "FW-6", "FW-9"}


def test_each_prefix_reads_its_own_ids_from_the_one_line(tmp_path):
    path = write(tmp_path, LEDGER)
    assert records.declared_ids(path, "AX") == {"AX-7", "AX-9"}
    assert records.declared_ids(path, "SCAT") == {"SCAT-NAME"}
    assert records.declared_ids(path, "RR") == frozenset()


def test_a_ledger_that_withdraws_none(tmp_path):
    path = write(tmp_path, "Issued: R6F-obs-1 to R6F-obs-3. Withdrawn: none.\n")
    assert records.declared_ids(path, "R6F-obs") == {"R6F-obs-1", "R6F-obs-2", "R6F-obs-3"}


@pytest.mark.parametrize(
    "text",
    ["no ledger here\n", "Issued: FW-1 to FW-2.\nIssued: FW-3.\n"],
    ids=["none", "two"],
)
def test_a_record_with_no_ledger_line_or_two_is_refused(tmp_path, text):
    with pytest.raises(AssertionError, match="ledger"):
        records.declared_ids(write(tmp_path, text), "FW")


TABLE = """| Id | What |
|---|---|
| [FW-1](https://example.org/1) (was X-1) | linked |
| FW-2 | plain |
| `SCAT-NAME` | in backticks |
| AD-3 | other kind |
| not | FW-4 in a later column |
FW-5 outside any table
"""


def test_the_ids_of_the_first_column_linked_or_plain():
    assert records.table_ids(TABLE, "FW") == {"FW-1", "FW-2"}
    assert records.table_ids(TABLE, "SCAT") == {"SCAT-NAME"}
    assert records.table_ids(TABLE, "AD") == {"AD-3"}

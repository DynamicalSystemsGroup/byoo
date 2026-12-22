"""SN-21 (PC-29, SN-15): an admission landing keeps the parameters it was given.

The surface's own admissions (start, snapshot, return, migrate, and the two acts that resolve an outside
change) land through MX-8's routine, not the step. The base's trajectory entry has no place for a landing's
parameters, so each admission keeps them in its own X_P fact: the `admission` process record, beside the
justification, under `parameters`, exactly as given. They are read back with the trajectory entry, through
the layer's trajectory read: the `admission` record of the entry's action and time.
"""

from __future__ import annotations

import json

import pytest
from byoo_surface.layer import operations as ops
from surface_kit import ANA
from test_after_write import (
    GIT_ONLY,
    STORES,
    _admit_outside,
    _migrate,
    _return,
    _return_to_written,
    _snapshot,
    _start,
)

GIVEN = {
    _start: {"entry": "crates", "justification": "first", "seed": "two"},
    _snapshot: {"name": "one", "justification": "kept"},
    _return: {"name": "one", "justification": "back", "looked_at": None},
    _migrate: {"revision": "crates-2", "justification": "move on", "looked_at": None},
    _admit_outside: {"justification": "corrected"},
    _return_to_written: {"justification": "undone"},
}
"""Each admission path, and the parameters its operation is given there."""

CASES = [
    pytest.param(path, kind, id=f"{path.__name__.strip('_')}-{kind}")
    for path in GIVEN
    for kind in STORES
    if kind == "git" or path not in GIT_ONLY
]


def parameters_read_back(session) -> dict:
    """The parameters of the last trajectory entry, as the trajectory read gives them."""
    read = ops.trajectory(session)
    entry = read.entries[-1]
    (fact,) = [
        r
        for r in read.process_records
        if r.action == entry.action and r.at == entry.at and r.name == "admission"
    ][-1:]
    assert "admission" in entry.attachments
    return json.loads(fact.content)["parameters"]


@pytest.mark.parametrize(("path", "kind"), CASES)
def test_SN21_an_admission_landing_keeps_its_parameters(path, kind, tmp_path):
    s, instance, run = path(kind, tmp_path)
    got = run()
    assert type(got).__name__ in ("Admitted", "Migrated"), got
    assert parameters_read_back(s.session(ANA, instance)) == GIVEN[path]


def test_SN21_the_snapshot_a_migration_takes_keeps_its_parameters_too(tmp_path):
    s, instance, run = _migrate("memory", tmp_path)
    got = run()
    read = ops.trajectory(s.session(ANA, instance))
    entry = read.entries[-2]  # the snapshot, just before the migration's own admission
    (fact,) = [
        r
        for r in read.process_records
        if r.action == entry.action and r.at == entry.at and r.name == "admission"
    ][-1:]
    params = json.loads(fact.content)["parameters"]
    assert params["name"] == got.snapshot
    assert params["justification"].endswith("move on")

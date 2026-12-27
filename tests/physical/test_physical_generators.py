"""The generated physical records are reproducible: each generator's ``--check`` agrees with the file on disk.

``component-map.md`` and ``trace.md`` are written by ``spec/physical/component_map.py`` and ``spec/physical/trace.py``
and never edited by hand (WP15, R-9: a generated record is reproducible).
"""

from __future__ import annotations

import pytest
from physical import component_map, trace

GENERATORS = [component_map, trace]


@pytest.mark.parametrize("gen", GENERATORS, ids=lambda g: g.__name__)
def test_the_record_on_disk_is_what_the_generator_writes(gen):
    assert gen.main(["--check"]) == 0


@pytest.mark.parametrize("gen", GENERATORS, ids=lambda g: g.__name__)
def test_check_fails_on_a_stale_or_missing_file(gen, tmp_path, monkeypatch):
    target = tmp_path / gen.OUT.name
    monkeypatch.setattr(gen, "OUT", target)
    assert gen.main(["--check"]) == 1  # missing
    assert gen.main([]) == 0  # written
    assert gen.main(["--check"]) == 0
    target.write_text(target.read_text(encoding="utf-8") + "edited\n", encoding="utf-8")
    assert gen.main(["--check"]) == 1  # stale

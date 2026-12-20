"""WP5a-U3: SCAT's ordered status set lives in its process-ontology instance, and the status seam of
tbox.py (`statuses`, `NO_STATUS_TYPES`, `carries_status`) reads it."""

import inspect

import pytest
from scat_tools import tbox
from scat_tools.process import status
from scat_tools.tbox import TBOX

from byoo.process import StatusScheme


def test_the_instance_is_a_base_status_scheme_with_the_ordered_set():
    s = status.STATUS_SCHEME
    assert isinstance(s, StatusScheme)
    assert s.values == ("stub", "draft", "done")
    assert s.least == "stub"
    assert s.initial == "stub"
    assert s.at_or_above("done", "draft") and not s.at_or_above("stub", "draft")


def test_the_record_types_are_the_status_bearing_page_types():
    assert set(status.STATUS_SCHEME.record_types) == {
        slug for slug, t in TBOX.page_types.items() if t.carries_status
    }
    assert status.NO_STATUS_TYPES == {tbox.INDEX_TYPE, tbox.LINK_TYPE}
    assert not set(status.STATUS_SCHEME.record_types) & status.NO_STATUS_TYPES


def test_the_seam_reads_the_instance():
    assert TBOX.statuses == status.STATUS_SCHEME.values
    assert tbox.NO_STATUS_TYPES is status.NO_STATUS_TYPES
    for slug, t in TBOX.page_types.items():
        assert t.carries_status == (slug in status.STATUS_SCHEME.record_types)


def test_the_seam_agrees_with_the_ontology_value_set():
    assert TBOX.page_types["concern"].field("status").value_set == status.STATUS_SCHEME.values


def test_tbox_py_no_longer_hard_codes_the_status_words():
    src = inspect.getsource(tbox)
    for word in ("stub", "draft"):
        assert f'"{word}"' not in src


@pytest.mark.parametrize("bad", ["", "Done", "other"])
def test_a_value_outside_the_set_has_no_rank(bad):
    with pytest.raises(ValueError):
        status.STATUS_SCHEME.rank(bad)

"""The parent-replay comparison of a left raise holds across platforms (WP8-CI1-P).

The oracle `data/domain_parent_outcomes.json` was recorded on macOS, where turtle text handed to the loader as a path
raises a plain `OSError` (ENAMETOOLONG); Linux raises `FileNotFoundError` (ENOENT) for the same call, a subclass of
`OSError`. The library's error passes by as raised on both. So where the parent recorded `OSError`, a subclass of it
is the same failure; every other recorded class is still matched by its exact name.
"""

from __future__ import annotations

import errno

from test_domain_parent_replay import LEFT_RAISING, PARENT, raised_as_the_parent

TURTLE_TEXT = "load_domain source:turtle text"


def test_the_case_is_a_left_raise_recorded_as_a_plain_os_error():
    assert TURTLE_TEXT in LEFT_RAISING
    assert PARENT[TURTLE_TEXT][1] == OSError.__name__


def test_a_narrower_os_error_of_another_platform_is_the_recorded_os_error():
    got = FileNotFoundError(errno.ENOENT, "No such file or directory")
    assert raised_as_the_parent(got, PARENT[TURTLE_TEXT][1])


def test_the_recorded_os_error_itself_is_still_accepted():
    got = OSError(errno.ENAMETOOLONG, "File name too long")
    assert raised_as_the_parent(got, PARENT[TURTLE_TEXT][1])


def test_an_error_that_is_not_an_os_error_is_refused_where_the_parent_recorded_one():
    assert not raised_as_the_parent(ValueError("no"), PARENT[TURTLE_TEXT][1])


def test_a_different_class_is_refused_where_the_parent_recorded_a_type_error():
    name = "answer:raises type"
    assert name in LEFT_RAISING and PARENT[name][1] == TypeError.__name__
    assert not raised_as_the_parent(ValueError("no"), PARENT[name][1])


def test_a_subclass_is_refused_where_the_parent_recorded_another_class_than_os_error():
    """Only the recorded `OSError` widens: an `OSError` where the parent recorded `Exception` is refused."""
    name = "load_domain source:int"
    assert name in LEFT_RAISING and PARENT[name][1] == Exception.__name__
    assert not raised_as_the_parent(OSError("no"), PARENT[name][1])


def test_a_broader_or_sibling_os_error_is_refused_where_the_parent_recorded_a_narrow_one():
    missing = "load_domain source:missing"
    assert missing in LEFT_RAISING and PARENT[missing][1] == FileNotFoundError.__name__
    assert not raised_as_the_parent(OSError("no"), PARENT[missing][1])
    assert not raised_as_the_parent(IsADirectoryError(errno.EISDIR, "no"), PARENT[missing][1])

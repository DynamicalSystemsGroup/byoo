"""A record whose file passes `file_bytes` is refused for its size over a file that stands, too.

A write keeps the text of a file as found where it can: a page's prose and unchanged lines, a Turtle file's
statements the entry's reading does not take in. A record whose file is past the store setting `file_bytes` is
refused in the words of the size refusal, whether or not a file stands where it is written, and never as a
change to what the file's own text states; a record within the setting that does change what that text
states is refused with those words still.
"""

from __future__ import annotations

import pytest
from byoo_surface import forms
from forms_kit import ANT_FORM, SCAT_FORM

PAGES = forms.resolve(SCAT_FORM)
TURTLE = forms.resolve(ANT_FORM)
LIMIT = 3_000
LIMITS = forms.Limits(file_bytes=LIMIT, expanded_values=10**9)
KEPT = "the write changes what the file's own text kept as found also states"

BASE = "https://w3id.org/ant/cases/hotel-keys/"
NAME = BASE + "actant/a"
PATH = "cases/hotel-keys/actant.ttl"
LABEL = "http://www.w3.org/2000/01/rdf-schema#label"


def refused(form, records, before=None) -> str:
    with pytest.raises(ValueError) as got:
        form.write(records, before, limits=LIMITS)
    return str(got.value)


def size_words(first: str, path: str) -> str:
    return (
        f"record `{first}`: the files written do not read back: file `{path}`: more than {LIMIT} bytes, "
        f"past the limit of {LIMIT} bytes a file may hold (the store setting `file_bytes` raises it)"
    )


def actant(*words: str) -> dict:
    return {
        "type": "Actant",
        "fields": {"label": ["a"], "description": list(words)},
        "scope": {"case": "hotel-keys"},
    }


# ---- a page --------------------------------------------------------------------------------------------------

PAGE = b'---\ntype: "c"\n---\n\n## Links\n\n- [[a]]\n\nSee [[b]] by hand.\n'
BIG = {"type": "c", "v": ["abc"] * 2_000}


def test_an_oversize_record_over_a_page_that_stands_is_refused_for_its_size_as_with_no_page():
    fresh = refused(PAGES, {"a.md": BIG})
    assert fresh == size_words("a.md", "a.md")
    assert refused(PAGES, {"a.md": BIG}, {"a.md": b'---\ntype: "c"\n---\n'}) == fresh
    assert refused(PAGES, {"a.md": BIG}, {"a.md": PAGE}) == fresh  # a page with prose of its own


def test_an_oversize_record_over_a_page_in_plain_scalars_is_refused_for_its_size():
    page = b"---\ntype: c\nv: [a, b]\n---\n"
    assert refused(PAGES, {"a.md": BIG}, {"a.md": page}) == size_words("a.md", "a.md")


def test_a_record_within_the_limit_that_changes_what_the_kept_prose_states_is_still_refused_for_that():
    rec = {"type": "c", "links": ["a"]}  # the prose names [[b]]: the links cannot lose it
    text = refused(PAGES, {"a.md": rec}, {"a.md": PAGE})
    assert text == f"file `a.md`: {KEPT}"


def test_a_record_within_the_limit_that_changes_what_the_kept_prose_states_is_written_when_it_agrees():
    rec = PAGES.read({"a.md": PAGE})
    rec["a.md"]["links"] = ["a", "c", "b"]
    assert PAGES.write(rec, {"a.md": PAGE}, limits=LIMITS)["a.md"].endswith(b"See [[b]] by hand.\n")


# ---- a Turtle file -------------------------------------------------------------------------------------------

HAND = f'\n# by hand\n<{BASE}actant/zz> <{LABEL}> "hand" .\n'


def _standing() -> dict:
    small = TURTLE.write({NAME: actant("one")}, limits=LIMITS)
    return {PATH: small[PATH] + HAND.encode()}


def test_an_oversize_record_over_a_file_that_stands_is_refused_for_its_size_as_with_no_file():
    big = {NAME: actant(*["z" * 40] * 200)}
    fresh = refused(TURTLE, big)
    assert fresh == size_words(NAME, PATH)
    assert refused(TURTLE, big, TURTLE.write({NAME: actant("one")}, limits=LIMITS)) == fresh


def test_an_oversize_record_over_a_file_with_statements_kept_as_found_is_refused_for_its_size():
    big = {NAME: actant(*["z" * 40] * 200)}
    assert refused(TURTLE, big, _standing()) == size_words(NAME, PATH)


def test_an_oversize_record_that_also_changes_what_a_kept_statement_states_is_refused_for_its_size_first():
    zz = BASE + "actant/zz"
    records = {NAME: actant(*["z" * 40] * 200), zz: actant("x")}
    assert refused(TURTLE, records, _standing()) == size_words(NAME, PATH)


def test_a_record_within_the_limit_that_changes_what_a_kept_statement_states_is_still_refused_for_that():
    zz = BASE + "actant/zz"
    text = refused(TURTLE, {NAME: actant("one"), zz: actant("x")}, _standing())
    assert text == f"file `{PATH}`: {KEPT}"


def test_a_record_within_the_limit_beside_kept_statements_is_written_with_them():
    files = TURTLE.write({NAME: actant("two")}, _standing(), limits=LIMITS)
    assert HAND.strip().encode() in files[PATH]


def test_an_oversize_record_whose_links_the_kept_prose_forbids_is_refused_for_that_as_no_page_can_be_made():
    rec = {"type": "c", "links": ["a"], "v": ["abc"] * 2_000}
    assert refused(PAGES, {"a.md": rec}, {"a.md": PAGE}) == f"file `a.md`: {KEPT}"


def test_pages_within_the_limit_that_do_not_read_back_as_the_record_are_refused_for_the_kept_text(
    monkeypatch,
):
    was = PAGES._one

    def only_the_old(name, blob):
        return None if b'n": 1' in blob else was(name, blob)

    monkeypatch.setattr(PAGES, "_one", only_the_old)
    rec = {"type": "c", "links": ["a", "c", "b"], "n": 1}
    assert refused(PAGES, {"a.md": rec}, {"a.md": PAGE}) == f"file `a.md`: {KEPT}"


# ---- the record fits alone, the file does not once the kept text is added ---------------------------------------


def _words_at(limit: int, first: str, path: str) -> str:
    return size_words(first, path).replace(f"{LIMIT} bytes", f"{limit} bytes")


def _alone_and_kept():
    rec = {NAME: {**actant("one", 1.5, {"k": [1, 2]}), "unknown": [1, 2]}}
    old = TURTLE.write({NAME: actant("x")})
    before = {PATH: old[PATH] + f'\n# by hand\n<{BASE}actant/zz> <{LABEL}> "hand" .\n'.encode()}
    return rec, before


def test_a_record_that_fits_alone_but_not_with_the_text_kept_as_found_is_refused_for_the_size():
    rec, before = _alone_and_kept()
    alone = len(TURTLE.write(rec)[PATH])
    kept = len(TURTLE.write(rec, before)[PATH])
    assert alone < kept - 50
    for limit in range(alone, kept):
        with pytest.raises(ValueError) as got:
            TURTLE.write(rec, before, limits=forms.Limits(file_bytes=limit))
        assert str(got.value) == _words_at(limit, NAME, PATH), limit
    assert TURTLE.write(rec, before, limits=forms.Limits(file_bytes=kept))[PATH]


def test_a_change_to_what_a_kept_statement_states_is_still_refused_for_that_at_limits_that_fit_it():
    zz = BASE + "actant/zz"
    records = {NAME: actant("one"), zz: actant("x")}
    for limit in (1_000, 1_500, 3_000):
        got = refused_at(limit, records, _standing())
        assert got == f"file `{PATH}`: {KEPT}", limit


def refused_at(limit, records, before):
    with pytest.raises(ValueError) as got:
        TURTLE.write(records, before, limits=forms.Limits(file_bytes=limit))
    return str(got.value)


def test_the_size_and_the_kept_text_are_told_apart_at_the_exact_length_of_the_file_with_the_kept_text():
    zz = BASE + "actant/zz"
    records = {NAME: actant("one"), zz: actant("x")}
    # the file the two records and the kept text make is 651 bytes
    assert refused_at(650, records, _standing()) == _words_at(650, NAME, PATH)
    assert refused_at(651, records, _standing()) == f"file `{PATH}`: {KEPT}"

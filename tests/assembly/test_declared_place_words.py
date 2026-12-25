"""A reason says each word of its place once, and says a kind of declaration in plain words.

The place of a reason (`where`) was built from the stem of its check (`check 1, process ontology, `) and the
declaration the reason names, so a reason about the process ontology said `check 1, process ontology, process
ontology, entry 0 of roles`, and one about the pair `check 3, pair, pair, ...`. A place says each word of it once, in
every reason shape: the matrices of the declared names, of the entries that are no declaration, of the flags and the
texts, and of the ordinary content errors, each through every entry point. And the kind of a declaration is said as
a reader says it, from its name in the declarations (`a tier`, `a field`, `a type`, `a guard`, `an edge type`), not
as its class is spelled (`a tier decl`).
"""

from __future__ import annotations

import re

import declared_flags_support as dfs
import pytest

JOBS = ("places", "places_entries", "places_content")
STEMS = {"check 1, process ontology", "check 2, domain ontology", "check 3, pair"}


def repeated(where: str) -> list[str]:
    """What a place says twice: a part of it that follows itself, or two words in a row that come again."""
    parts = [p.strip() for p in where.split(",")]
    out = [p for i, p in enumerate(parts[1:], 1) if p == parts[i - 1]]
    words = re.findall(
        r"[a-z]+", re.sub(r"\([^)]*\)", "", where)
    )  # a shown value says what it shows
    pairs = [" ".join(words[i : i + 2]) for i in range(len(words) - 1)]
    return out + sorted({p for p in pairs if pairs.count(p) > 1})


@pytest.mark.parametrize("job", JOBS)
@pytest.mark.parametrize("group", dfs.GROUPS)
def test_a_place_says_each_word_once(job, group, outcomes):
    wheres = dfs.got(outcomes, job, group)
    assert wheres, (job, group)
    said_twice = {w: repeated(w) for w in wheres if repeated(w)}
    assert not said_twice, list(said_twice.items())[:5]


@pytest.mark.parametrize("group", dfs.GROUPS)
def test_a_place_still_begins_with_the_check_that_found_it(group, outcomes):
    """Dropping a repeated word keeps the stem: the check, and the ontology it judges."""
    wheres = [*dfs.got(outcomes, "places", group), *dfs.got(outcomes, "places_entries", group)]
    plain = [w for w in wheres if not re.match(r"(check [123], |coupling|entry )", w)]
    assert not plain, plain[:5]


@pytest.mark.parametrize("group", dfs.GROUPS)
def test_a_kind_of_declaration_is_said_in_plain_words(group, outcomes):
    """No reason calls a declaration by the spelling of its class: `decl` is not a word of the reader's."""
    spelled = {t for t in dfs.got(outcomes, "words", group) if re.search(r"\bdecl\b", t)}
    assert not spelled, sorted(spelled)[:5]


@pytest.mark.parametrize(
    ("path", "phrase"),
    [
        ("tiers.tiers", "a tier"),
        ("domain.types", "a type"),
        ("domain.types[0].fields", "a field"),
        ("pair.guards", "a guard"),
        ("domain.edges", "an edge type"),
    ],
)
def test_the_entry_of_a_collection_is_called_by_its_plain_name(path, phrase):
    from declared_kinds_support import full, put, steps

    from byoo.assembly import check

    reasons = check(put(full(), [*steps(path), ("idx", 0)], 5)).reasons
    assert len(reasons) == 1, [str(r) for r in reasons]
    assert reasons[0].found.endswith(f", which is not {phrase}"), reasons[0].found
    assert reasons[0].required == phrase, reasons[0].required

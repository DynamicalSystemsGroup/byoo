"""The seam's refusal, its error, the declared names and the assembly check (WP42-W1, D-1; LR-6, K-S2)."""

import dataclasses

import pytest

from byoo.declared import (
    NAME_SHOWN,
    TEXT_BOUND,
    AssemblyCheck,
    AssemblyRefused,
    DeclaredNames,
    Refusal,
    read_names,
)


def test_a_refusal_names_the_check_the_part_and_the_declared_names():
    r = Refusal("a kind is declared once", "world model", ("catch",))
    assert str(r) == "a kind is declared once: world model (catch)"
    assert str(Refusal("a name is exact text", "game")) == "a name is exact text: game"


def test_a_long_or_unprintable_name_is_shown_bounded_and_escaped():
    text = str(Refusal("c", "p", ("x" * 5000, "a\nb\x1b")))
    assert len(text) < NAME_SHOWN + 100 and "(5000 characters)" in text
    assert "a\\nb\\x1b" in text and "\n" not in text


def test_a_refusal_holds_only_text_so_no_value_of_the_authors_reaches_its_words():
    with pytest.raises(TypeError):
        Refusal("c", "p", (10**400,))
    with pytest.raises(TypeError):
        Refusal("c", type("S", (str,), {})("p"))


def test_the_error_holds_every_refusal_and_its_message_is_bounded():
    many = tuple(
        Refusal("a kind is declared once", "world model", (f"k{i}" * 50,)) for i in range(500)
    )
    error = AssemblyRefused(many)
    assert isinstance(error, ValueError) and error.refusals == many
    assert len(str(error)) <= TEXT_BOUND and str(error).endswith("more refusals)")
    assert str(AssemblyRefused(many[:2])) == "\n".join(map(str, many[:2]))
    long = Refusal("c", "p\nq", tuple("n" * 150 for _ in range(100)))
    assert str(AssemblyRefused((long, many[0]))).splitlines()[1] == str(many[0])
    assert str(AssemblyRefused((Refusal("c", "p\nq"), many[0]))).splitlines()[0] == "c: p\\nq"


def test_the_declared_names_are_fixed_and_each_is_empty_until_a_part_declares_it():
    names = DeclaredNames()
    fields = [f.name for f in dataclasses.fields(names)]
    assert fields == [
        "kinds",
        "world_event_kinds",
        "stages",
        "aicc",
        "actions",
        "conditions",
        "process_event_kinds",
        "places",
        "roles",
        "metrics",
        "metric_rules",
        "couplings",
    ]
    assert all(getattr(names, f) == frozenset() for f in fields)
    with pytest.raises(dataclasses.FrozenInstanceError):
        names.kinds = frozenset({"x"})


def test_a_collection_of_names_is_read_with_a_refusal_per_fault_naming_the_place_never_the_value():
    names, refusals = read_names("world model", "kinds", ("catch", 7, "catch", "", "quota"))
    assert names == frozenset({"catch", "quota"})
    assert [str(r) for r in refusals] == [
        "a declared name is exact text: world model (kinds[1])",
        "a declared name is declared once: world model (catch)",
        "a declared name is exact text: world model (kinds[3])",
    ]
    assert read_names("world model", "kinds", ("a",)) == (frozenset({"a"}), ())
    for values in ("catch", frozenset({"catch"}), ["catch"]):  # a list is mutable: tuples only
        names, refusals = read_names("world model", "kinds", values)
        assert names == frozenset() and [str(r) for r in refusals] == [
            "names are a tuple: world model (kinds)"
        ]


def test_a_slot_brings_its_own_check_over_the_declared_names():
    class Ledger:
        part = "ledger"

        def refusals(self, names):
            return (Refusal("a trigger names a declared event kind", self.part, ("x",)),)

    assert isinstance(Ledger(), AssemblyCheck) and not isinstance(object(), AssemblyCheck)

"""WP6b-1 A6c, N-b (ACE, `WP6b-1-decisions.md` 22 Dec 08:00): the step compares the mapped image of a written
record's type with the mapped image of the action's listed types, and a name with no map entry is its own image.

So a state that holds the process side's names (ANT's) and a state that holds the domain's names are both judged
alike, with no change to the entry. The map is the pairing's record-type part (PC-35); with no map every name is
its own image and the step is what it was. The same images are compared where the stage engine asks which
records are of a status-bearing type (`records_of`). The trial and the landing both refuse an unlisted type.
"""

from __future__ import annotations

from dataclasses import replace

import pytest
from step_kit import ONTOLOGY, fixed_clock, req

from byoo.assembly import ConcreteTool, Pairing
from byoo.assembly.domain import DomainDeclaration
from byoo.assembly.pair import NameMap, PairDeclaration
from byoo.assembly.tiers import TierDeclaration
from byoo.process import Refusal, RefusalKind
from byoo.process.attachments import check_writes
from byoo.step import InMemoryTrialPort, Landing, Step, Trial

MAP = {"Book": "book", "Shelf": "shelf"}
"""The process side's names for the things of the domain side, to the domain's names (PC-35)."""


def listing(*types: str):
    """The step kit's ontology with every writing action listing `types`."""
    return replace(
        ONTOLOGY,
        actions=tuple(replace(a, writes=tuple(types)) if a.writes else a for a in ONTOLOGY.actions),
    )


def writing(*types: str):
    """An operation that writes one record of each type given."""

    def op(copy, params):
        for i, t in enumerate(types):
            copy.records[f"w{i}"] = {"type": t, "title": "t", "colour": "c"}

    return op


def step_for(listed, written, names=MAP):
    port = InMemoryTrialPort(stage="", records={})
    ops = dict.fromkeys(("put", "signed", "bulk", "stray", "drop"), writing(*written))
    kw = {} if names is None else {"record_names": names}
    return Step(listing(*listed), port, operations=ops, clock=fixed_clock, **kw), port


def kinds(got):
    return (got.kind, got.cause) if isinstance(got, Refusal) else type(got)


UNLISTED = (RefusalKind.DECLARATION_UNMET, "write-undeclared")


@pytest.mark.parametrize("act", ["trial", "land"])
class TestTheImagesAreCompared:
    def run(self, act, step):
        return getattr(step, act)(req("put"))

    def test_a_state_holding_the_process_sides_names_is_judged_by_the_images(self, act):
        """The action lists the domain's `book`; the state holds `Book`, which the map sends to `book`."""
        step, _ = step_for(["book"], ["Book"])
        assert isinstance(self.run(act, step), Trial if act == "trial" else Landing)

    def test_a_state_holding_the_domains_names_is_judged_by_the_images(self, act):
        """The action lists the process side's `Book`; the state holds `book`, the image of `Book`."""
        step, _ = step_for(["Book"], ["book"])
        assert isinstance(self.run(act, step), Trial if act == "trial" else Landing)

    def test_both_sides_in_process_names_and_both_in_domain_names_are_judged_alike(self, act):
        for listed, written in ((["Book"], ["Book"]), (["book"], ["book"])):
            step, _ = step_for(listed, written)
            assert isinstance(self.run(act, step), Trial if act == "trial" else Landing)

    def test_a_state_naming_both_forms_of_one_type_is_one_listed_type(self, act):
        step, _ = step_for(["Book"], ["Book", "book"])
        assert isinstance(self.run(act, step), Trial if act == "trial" else Landing)

    def test_a_name_with_no_entry_is_its_own_image(self, act):
        step, _ = step_for(["note"], ["note"])
        assert isinstance(self.run(act, step), Trial if act == "trial" else Landing)

    def test_a_name_with_no_entry_is_not_the_image_of_a_name_that_is_not_it(self, act):
        step, _ = step_for(["note"], ["Note"])
        assert kinds(self.run(act, step)) == UNLISTED
        step, _ = step_for(["Note"], ["note"])
        assert kinds(self.run(act, step)) == UNLISTED

    def test_a_type_whose_image_is_not_listed_is_refused_in_either_spelling(self, act):
        for written in ("Shelf", "shelf"):
            step, port = step_for(["Book"], [written])
            got = self.run(act, step)
            assert kinds(got) == UNLISTED and f"`{written}`" in got.found
            assert port.records == {}  # nothing landed

    def test_one_unlisted_type_among_listed_ones_is_refused(self, act):
        step, _ = step_for(["Book"], ["book", "Shelf"])
        got = self.run(act, step)
        assert kinds(got) == UNLISTED and "`Shelf`" in got.found

    def test_the_listed_part_of_the_refusal_still_names_the_types_as_declared(self, act):
        step, _ = step_for(["Book"], ["Shelf"])
        assert "`Book`" in self.run(act, step).required

    def test_with_no_map_every_name_is_its_own_image_and_nothing_changed(self, act):
        for names in (None, {}):
            step, _ = step_for(["Book"], ["book"], names=names)
            assert kinds(self.run(act, step)) == UNLISTED
            step, _ = step_for(["Book"], ["Book"], names=names)
            assert isinstance(self.run(act, step), Trial if act == "trial" else Landing)


def test_the_unmapped_comparison_would_refuse_what_the_images_accept():
    """The pinned difference: unmapped, `Book` is not `book`."""
    assert check_writes(listing("book"), "put", ["Book"]) is not None
    assert check_writes(listing("book"), "put", ["Book"], MAP) is None
    assert check_writes(listing("Book"), "put", ["book"], MAP) is None


def test_check_writes_maps_both_sides_and_refuses_what_is_listed_by_no_image():
    assert check_writes(listing("Book", "Shelf"), "put", ["book", "shelf"], MAP) is None
    got = check_writes(listing("Book"), "put", ["shelf"], MAP)
    assert got is not None and got.cause == "write-undeclared" and got.detail == "shelf"


def test_a_written_type_that_is_not_text_is_refused_not_raised():
    """A record's type that is no name (a list, a number) has no entry and is its own image: not listed."""
    for odd in ([1], {"a": 1}, 7, None, ("Book",)):
        got = check_writes(listing("Book"), "put", [odd], MAP)  # type: ignore[list-item]
        assert got is not None and got.cause == "write-undeclared"


def test_the_stage_engines_records_of_compares_the_images():
    from byoo.step.step import TrialCopy, _CopyPort

    copy = TrialCopy("", {"a": {"type": "book"}, "b": {"type": "Book"}, "c": {"type": "shelf"}})
    port = _CopyPort(copy, None, MAP)
    assert port.records_of("Book") == ("a", "b") and port.records_of("book") == ("a", "b")
    assert port.records_of("shelf") == ("c",) and port.records_of("Shelf") == ("c",)
    assert _CopyPort(copy, None).records_of("Book") == ("b",)  # no map: the identity


def tool(names):
    pair = PairDeclaration(names=NameMap(record_types=names))
    return ConcreteTool(Pairing(listing("book"), DomainDeclaration(), TierDeclaration(), pair))


def test_the_concrete_tool_hands_its_pairings_record_type_part_to_the_step():
    port = InMemoryTrialPort(stage="", records={})
    ops = {"put": writing("Book")}
    step = tool(MAP).step(port, ops, clock=fixed_clock)
    assert isinstance(step.land(req("put")), Landing)
    bare = tool({}).step(InMemoryTrialPort(stage="", records={}), ops, clock=fixed_clock)
    assert kinds(bare.land(req("put"))) == UNLISTED


def test_ants_tool_hands_its_map_to_the_step_and_its_entry_is_unchanged():
    from ant_entry.pairing import NAMES
    from ant_entry.pairing import tool as ant_tool

    step = ant_tool().step(InMemoryTrialPort(stage="", records={}), {})
    assert dict(step.record_names) == dict(NAMES.record_types)
    # the entry's state holds process-side names: each is its own listed name, and its domain image is the same
    for process_name, domain_name in NAMES.record_types.items():
        assert (
            check_writes(
                step.ontology, _writer_of(step, process_name), [process_name], NAMES.record_types
            )
            is None
        )
        assert (
            check_writes(
                step.ontology, _writer_of(step, process_name), [domain_name], NAMES.record_types
            )
            is None
        )


def _writer_of(step, type_name):
    return next(a.name for a in step.ontology.actions if type_name in a.writes)

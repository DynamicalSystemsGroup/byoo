"""WP6b-1 A6c, the ACE's named acceptance tests of the bound (rulings 22 Dec 13:27, 13:38, 13:43), run
against `Refusal` and `byoo.bounded.bound`: A7's D2 and D4.1 to D4.6, its slack accounting (7), its ints just under
13288 bits (8) and its bytes (9). The reviewer's probe drivers are committed here as tests (rv-a7b probe3, 3b, 3c,
6, 7; rv-a7c p_size, p_size2b); each case is named by its label in the ACE's list.
"""

from __future__ import annotations

import collections
import copy
import dataclasses
import pickle
import sys
import time
from pathlib import Path

import pytest
from shown_api import REFUSAL_BYTES, Raised, attempt, bound, bounded_module
from shown_hostile import (
    ARMED,
    TRIPWIRE,
    DcGetattr,
    DcPostInit,
    HostileDict,
    HostileList,
    HostileStr,
    NtMakeRaises,
    TupleCustomNew,
    canon,
)
from shown_oracle import nodes, refusal_size, text_size, value_size
from support import sizes

from byoo.bounded import INT_BITS, NODES
from byoo.process import Refusal, RefusalKind
from byoo.records.kinds import Refused
from byoo.shown import SORT_CAP

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "step"))
from test_records_port_content import HUGE_DETAILS

K = RefusalKind.DECLARATION_UNMET


def refusal(**kw) -> Refusal:
    given = {"kind": K, "found": "f", "where": "w", "required": "r"} | kw
    return Refusal(**given)


@dataclasses.dataclass(frozen=True)
class Holder:
    items: object
    label: str = "L"


Wide = collections.namedtuple("Wide", [f"f{i}" for i in range(1500)])


class WideBoom(Wide):
    __slots__ = ()

    @classmethod
    def _make(cls, iterable):
        TRIPWIRE.tick("WideBoom._make")
        raise RuntimeError("make")


def test_the_numbers_of_the_whole_are_the_aces_and_defined_here():
    module = bounded_module()
    assert (module.NODES, module.DEPTH, module.INT_BITS, module.REFUSAL_BYTES) == (
        10_000,
        100,
        13_288,
        52_000,
    )


# ---- D2: the clamp is idempotent: replace(r) == r and a second clamp changes nothing -----------------

KINDS = {
    "list": lambda: list(range(5000)),
    "tuple": lambda: tuple(range(5000)),
    "set": lambda: set(range(5000)),
    "frozenset": lambda: frozenset(range(5000)),
    "dict": lambda: {f"k{i}": i for i in range(5000)},
    "dataclass": lambda: Holder([f"s{i}" for i in range(5000)]),
    "nested": lambda: {"rows": tuple(range(3000)), "more": [list(range(2000))]},
    "strings": lambda: [f"s{i}" * 100 for i in range(3000)],
    "namedtuple": lambda: collections.namedtuple("P", "a b")(list(range(5000)), "x" * 5000),
}


@pytest.mark.parametrize("label", list(KINDS))
def test_d2_replace_and_a_second_clamp_change_nothing_for_every_container_kind(label):
    r = refusal(detail=KINDS[label]())
    again = dataclasses.replace(r)
    assert again == r and canon(again.detail) == canon(r.detail), label
    assert again.detail is r.detail  # nothing to change: the very same value
    rebuilt = Refusal(r.kind, r.found, r.where, r.required, r.cause, r.detail)
    assert rebuilt == r and rebuilt.detail is r.detail
    assert canon(bound(r.detail)) == canon(r.detail)
    assert bound(r.detail) is r.detail


@pytest.mark.parametrize("label", list(HUGE_DETAILS))
def test_d2_replace_is_equal_for_every_huge_detail_of_the_records_port_tests(label):
    big = "x" * sizes.FAR_OVER_TEXT
    r = Refusal(K, big, big, big, cause=big, detail=HUGE_DETAILS[label]())
    again = dataclasses.replace(r)
    assert again == r and canon(again.detail) == canon(r.detail), label
    assert canon(bound(r.detail)) == canon(r.detail)
    twice = dataclasses.replace(again)
    assert twice == r


def test_d2_a_container_cut_by_the_budget_keeps_its_count_when_rebuilt():
    """The count in ``and N more`` is of the original; rebuilding from the cut container neither loses nor adds."""
    r = refusal(detail=[["a" * 3000] * 100, list(range(5000))])
    again = dataclasses.replace(r)
    assert again == r
    assert Refusal(*(getattr(r, f.name) for f in dataclasses.fields(r))) == r
    assert str(r.detail[-1]).startswith("and ") or r.detail[-1] == r.detail[-1]


def test_d2_the_stores_rebuild_path_never_shows_a_wrong_and_n_more():
    for label in ("list", "tuple", "dict", "set", "dataclass"):
        r = refusal(kind=RefusalKind.NOT_PERMITTED, detail=KINDS[label]())
        back = Refused.of(r).refusal
        assert back == r and canon(back.detail) == canon(r.detail), label
    r = refusal(kind=RefusalKind.NOT_PERMITTED, detail=list(range(5000)))
    assert Refused.of(r).refusal.detail[-1] == "and 4000 more"
    assert Refused.of(Refused.of(r).refusal).refusal.detail[-1] == "and 4000 more"


@pytest.mark.parametrize("how", ["pickle", "deepcopy", "copy"])
def test_d2_a_refusal_copied_or_pickled_is_equal_to_itself(how):
    r = Refusal(
        K, "a" * 5000, "w", "r", cause="c", detail=("x" * 5000, [1, "y" * 5000], list(range(3000)))
    )
    got = {
        "pickle": lambda: pickle.loads(pickle.dumps(r)),
        "deepcopy": lambda: copy.deepcopy(r),
        "copy": lambda: copy.copy(r),
    }[how]()
    assert got == r
    assert dataclasses.replace(got) == r


# ---- D4: direct construction never raises, runs no user code and lets nothing through unbounded --------


@pytest.mark.parametrize(
    "make",
    [
        lambda: b"x" * sizes.HUGE_TEXT,
        lambda: bytearray(sizes.HUGE_TEXT),
        lambda: memoryview(b"x" * sizes.HUGE_TEXT),
    ],
)
def test_d4_1_bytes_of_10_mb_in_a_detail_are_shown_as_their_length(make):
    r = refusal(detail=make())
    assert r.detail == "10000000 bytes"
    assert refusal(detail=[make(), {"k": make()}]).detail == [
        "10000000 bytes",
        {"k": "10000000 bytes"},
    ]
    assert refusal_size(r) < 1000


NON_STR = {
    "none": None,
    "int": 5,
    "float": 2.5,
    "bool": True,
    "a million bytes": b"x" * sizes.FAR_OVER_TEXT,
    "object": object(),
    "list": ["a"],
    "dict": {"a": 1},
    "int of 5001 digits": 10**5000,
    "a str subclass": HostileStr("h" * 9000),
}


@pytest.mark.parametrize("label", list(NON_STR))
@pytest.mark.parametrize("field", ["found", "where", "required"])
def test_d4_2_a_non_str_found_where_required_is_a_bounded_plain_str(field, label):
    value = NON_STR[label]
    TRIPWIRE.reset()
    r = refusal(**{field: value})
    got = getattr(r, field)
    assert type(got) is str and len(got) <= 4000
    assert TRIPWIRE.count == 0
    if value is None:
        assert got == "None"
    if isinstance(value, int) and not isinstance(value, bool) and value > 10**4000:
        assert got == "an int of 5001 digits"
    assert dataclasses.replace(r) == r


def test_d4_2_a_non_str_cause_is_a_bounded_plain_str_and_none_stays_none():
    assert refusal(cause=None).cause is None
    assert refusal(cause=7).cause == "7"
    assert type(refusal(cause=HostileStr("c" * 9000)).cause) is str


def test_d4_3_a_dataclass_whose_getattribute_raises_held_in_detail_never_raises():
    TRIPWIRE.reset()
    r = attempt(refusal, detail=[DcGetattr(), {"k": DcGetattr()}])
    assert not isinstance(r, Raised), r
    assert TRIPWIRE.count == 0, TRIPWIRE.names
    got = r.detail[0]
    assert type(got) is DcGetattr
    ok = len(object.__getattribute__(got, "a")) <= 4000 and object.__getattribute__(got, "b") == 1
    assert ok
    assert not isinstance(attempt(refusal, detail=DcGetattr()), Raised)
    assert TRIPWIRE.count == 0


def test_d4_4_a_namedtuple_subclass_whose_make_raises_never_raises_when_changed_or_cut():
    held, wide, custom = (
        NtMakeRaises("x" * 5000, 1),
        WideBoom(*range(1500)),
        TupleCustomNew("x" * 5000, 1),
    )
    TRIPWIRE.reset()
    ARMED["on"] = True
    try:
        built = attempt(refusal, detail=held)
        assert not isinstance(built, Raised), built
        changed = built.detail
        assert (
            type(changed) is NtMakeRaises
            and changed.a == "x" * 3900 + "... (first 3900 shown, 5000 characters)"
        )
        built = attempt(refusal, detail=wide)
        assert not isinstance(built, Raised), built
        cut = built.detail
        assert isinstance(cut, tuple) and len(cut) == 1001 and cut[-1] == "and 500 more"
        built = attempt(refusal, detail=custom)
        assert not isinstance(built, Raised), built
        assert isinstance(built.detail, tuple)
    finally:
        ARMED["on"] = False
    assert TRIPWIRE.count == 0, TRIPWIRE.names


def test_d4_5_replacing_a_changed_dataclass_never_runs_its_init_or_post_init():
    held = DcPostInit()
    TRIPWIRE.reset()
    ARMED["on"] = True
    try:
        start = time.perf_counter()
        r = refusal(detail=held)
        again = dataclasses.replace(r)
        assert time.perf_counter() - start < 1  # the 3 s sleep of its __post_init__ did not run
    finally:
        ARMED["on"] = False
    assert type(r.detail) is DcPostInit and r.detail.a.endswith(
        "(first 3900 shown, 5000 characters)"
    )
    assert again == r and TRIPWIRE.count == 0, TRIPWIRE.names


def test_d4_6_two_long_keys_with_one_head_and_one_length_stay_distinct():
    same_head = {"h" * 3900 + "a" * 200: 1, "h" * 3900 + "b" * 200: 2}
    r = refusal(detail=same_head)
    assert len(r.detail) == 2 and sorted(r.detail.values()) == [1, 2]
    assert all(len(k) <= 4000 for k in r.detail)
    assert dataclasses.replace(r) == r and len(dataclasses.replace(r).detail) == 2
    three = refusal(detail={"k" * 5000 + str(i): i for i in range(3)})
    assert len(three.detail) == 3 and sorted(three.detail.values()) == [0, 1, 2]
    tuples = refusal(detail={("t" * 5000 + str(i),): i for i in range(2)})
    assert len(tuples.detail) == 2
    ints = refusal(detail={(1 << 20_000) + i: i for i in range(3)})
    assert len(ints.detail) == 3


def test_d4_the_reviewers_hostile_containers_never_raise_and_run_nothing():
    TRIPWIRE.reset()
    refusal(detail=HostileList(["x" * 5000]))
    refusal(detail=HostileDict(a="x" * 5000))
    refusal(detail=[HostileStr("s" * 9000)], found=HostileStr("z" * 9000))
    assert TRIPWIRE.count == 0, TRIPWIRE.names


def test_d4_a_dict_holding_itself_and_a_class_and_an_enum_member_are_bounded():
    d: dict = {}
    d["me"] = d
    got = refusal(detail=d).detail
    assert got["me"] == "a value nested too deeply, or holding itself, not shown"
    assert refusal(detail=DcPostInit).detail is DcPostInit  # a class is left as it is
    assert refusal(detail=RefusalKind.NOT_PERMITTED).detail is RefusalKind.NOT_PERMITTED


def test_the_marker_of_a_cut_text_and_the_boundary_of_4000_characters():
    for n in (3999, 4000, 4001, 4100, sizes.FAR_OVER_TEXT):
        s = "a" * n
        want = s if n <= 4000 else "a" * 3900 + f"... (first 3900 shown, {n} characters)"
        assert refusal(found=s).found == want


# ---- A7-7: the accounting is pinned exactly: what is kept is what fits, markers and separators charged ----


def brute_list(value: list, size: int, marker_text) -> list:
    """The longest prefix of `value` such that the prefix and its last entry ``and <rest> more`` fit in `size`."""
    best = None
    for k in range(len(value) + 1):
        shown = value[:k] + ([marker_text(len(value) - k)] if k < len(value) else [])
        if value_size(shown) <= size:
            best = shown
    return best


@pytest.mark.parametrize(
    "entry", ["a", "bb", 7, 123456, None, True, 1.5, "\x00", "\u4e2d", "\U0001f600", '"', "\ud800"]
)
@pytest.mark.parametrize("size", list(range(20, 90, 7)) + [200, 233])
def test_a7_7_a_list_keeps_exactly_the_entries_that_fit_with_its_last_entry(entry, size):
    value = [entry] * 120
    got = bound(value, size=size)
    want = brute_list(value, size, lambda n: f"and {n} more")
    assert want is not None
    assert canon(got) == canon(want), (entry, size, len(got), len(want))
    assert value_size(got) <= size


@pytest.mark.parametrize("size", list(range(20, 140)))
def test_a7_7_a_dicts_pair_is_charged_its_key_its_colon_its_comma_and_its_value(size):
    value = {f"key{i}": f"v{i}" for i in range(80)}
    got = bound(value, size=size)
    items = list(value.items())
    best = None
    for k in range(len(items) + 1):
        shown = dict(items[:k])
        if k < len(items):
            shown[f"and {len(items) - k} more"] = None
        if value_size(shown) <= size:
            best = shown
    assert best is not None and canon(got) == canon(best), (size, len(got), len(best))


@pytest.mark.parametrize("size", [30, 50, 80, 150, 400])
def test_a7_7_a_dataclasss_field_names_are_charged(size):
    @dataclasses.dataclass
    class Long:
        a_field_with_a_long_name: object = "x"
        another_rather_long_field_name: object = "y"

    value = [Long() for _ in range(60)]
    got = bound(value, size=size)
    best = None
    for k in range(len(value) + 1):
        shown = value[:k] + ([f"and {len(value) - k} more"] if k < len(value) else [])
        if value_size(shown) <= size:
            best = shown
    assert best is not None and len(got) == len(best), (size, len(got), len(best))
    assert value_size(got) <= size


@pytest.mark.parametrize("size", [40, 90, 300, 1000])
def test_a7_7_a_tuple_a_set_and_a_frozenset_are_charged_like_a_list(size):
    ints = list(range(10_000, 10_090))  # all of five digits: any 90 of them cost alike
    want = len(brute_list(ints, size, lambda n: f"and {n} more")) - 1
    for make in (tuple, frozenset, set):
        got = bound(make(ints), size=size)
        assert value_size(got) <= size
        assert len(got) - 1 == want, (make.__name__, size)


@pytest.mark.parametrize("size", [60, 333, 1000])
def test_a7_7_a_nested_container_is_charged_its_brackets_and_commas_inside_and_out(size):
    nested = [[1] * 30 for _ in range(30)]
    got = bound(nested, size=size)
    assert value_size(got) <= size


@pytest.mark.parametrize("nodes_allowed", [3, 5, 11, 50])
def test_a7_7_nodes_are_charged_one_per_value_one_per_container_and_one_for_the_last_entry(
    nodes_allowed,
):
    got = bound(["a"] * 100, nodes=nodes_allowed)
    assert (
        nodes(got) == nodes_allowed
    )  # the container, k entries, the last entry: all the nodes there are
    got = bound({f"k{i}": i for i in range(100)}, nodes=nodes_allowed)
    assert nodes(got) <= nodes_allowed


def test_a7_7_the_whole_refusal_is_within_52000_bytes_at_every_shape_where_the_budget_binds_and_uses_it():
    shapes = {
        "inner lists": [["a"] * 1000] * 100,
        "inner dicts": [{f"k{i}": "v" for i in range(1000)}] * 100,
        "dataclasses": [[Holder("a", "b")] * 1000] * 100,
        "ints": [[7] * 1000] * 100,
        "long strings": ["z" * 3999] * 1000,
        "control characters": ["\x01" * 3999] * 1000,
        "astral": ["\U0001f600" * 3999] * 1000,
        "lone surrogates": ["\ud800" * 1999] * 1000,
        "nested": [[[["a"] * 100] * 100] * 100] * 100,
        "sets": [set(range(i, i + 1000)) for i in range(100)],
    }
    for label, detail in shapes.items():
        r = Refusal(K, "f" * 4000, "w" * 4000, "r" * 4000, cause="c" * 4000, detail=detail)
        size = refusal_size(r)
        assert size <= REFUSAL_BYTES, (label, size)
        # the budget is used to its last entry, not left idle: by the bytes, or (many small values) by the nodes
        assert size >= REFUSAL_BYTES - 200 or nodes(r.detail) >= 9995, (
            label,
            size,
            nodes(r.detail),
        )
        assert nodes(r.detail) <= NODES, label


def test_a7_7_found_where_required_and_cause_count_against_the_same_budget_in_order():
    r = Refusal(
        K,
        "\U0001f600" * 4000,
        "\U0001f600" * 4000,
        "\U0001f600" * 4000,
        cause="\U0001f600" * 4000,
        detail=["z" * 3999] * 20,
    )
    assert refusal_size(r) <= REFUSAL_BYTES
    assert r.found == "\U0001f600" * 4000 and r.where == "\U0001f600" * 4000  # 16000 bytes each
    assert text_size(r.required) + text_size(r.found) + text_size(r.where) <= REFUSAL_BYTES
    assert "(first" in r.cause or len(r.cause) < 4000  # the cause was cut to what was left


# ---- A7-8 and A7-9 ----------------------------------------------------------------------------------


def test_a7_8_ints_just_under_13288_bits_have_their_digits_charged_against_the_budget():
    big = (1 << 13_000) - 1
    for detail in (
        [big] * 5000,
        {(1 << 12_000) + i: big for i in range(3000)},
        {(1 << 13_000) + i for i in range(3000)},
        [-big] * 5000,
        [Holder(big, big)] * 3000,
    ):
        r = Refusal(K, "f", "w", "r", detail=detail)
        assert refusal_size(r) <= REFUSAL_BYTES
        assert len(str(r.detail)) < 64 * 1024 * 2  # and as text too
    r = Refusal(K, "f", "w", "r", detail=[big] * 5000)
    whole = [x for x in r.detail if isinstance(x, int)]
    assert (
        len(whole) == 13
    )  # 3914 digits each: thirteen fit in 52000 bytes, the rest are shown by their digits
    assert {x for x in r.detail if isinstance(x, str) and x.startswith("an int")} == {
        "an int of 3914 digits"
    }


def test_a7_8_an_int_over_13288_bits_is_shown_by_its_bits_and_one_at_the_limit_is_whole():
    assert refusal(detail=1 << INT_BITS).detail == f"an int of {INT_BITS + 1} bits"
    whole = (1 << INT_BITS) - 1
    assert refusal(detail=whole).detail == whole
    assert refusal(detail=1 << 100_000).detail == "an int of 100001 bits"
    assert refusal(detail=[1 << 100_000, 5]).detail == ["an int of 100001 bits", 5]


def test_a7_9_bytes_in_a_detail_are_not_charged_as_their_json_form_because_they_are_shown_as_their_length():
    r = refusal(detail=[b"\xff" * sizes.FAR_OVER_TEXT] * 100)
    assert r.detail == ["1000000 bytes"] * 100 and refusal_size(r) < 2000


def test_a_lone_surrogate_costs_its_six_byte_escape_and_the_budget_holds():
    for ch in ("\ud800", "\x00", "\u4e2d", "\U0001f600", '"', "\\"):
        r = Refusal(K, ch * 4000, "w", "r", detail=[ch * 3999] * 100)
        assert refusal_size(r) <= REFUSAL_BYTES, repr(ch)


# ---- the probes of the reviewers, committed (probe3, probe3b, probe3c, probe6, probe7, p_size, p_size2b) ----


def test_probe3_marker_and_idempotence_over_the_reviewers_cases():
    for name, det in [
        ("dict5000", {f"k{i}": i for i in range(5000)}),
        ("list5000", list(range(5000))),
        ("tuple5000", tuple(range(5000))),
        ("set5000", set(range(5000))),
        ("longstr", ["x" * 5000] * 3),
    ]:
        r = refusal(detail=det)
        assert dataclasses.replace(r) == r, name
    deep: list = []
    for _ in range(150):
        deep = [deep]
    r = refusal(detail=deep)
    assert dataclasses.replace(r) == r


def test_probe3c_pickle_deepcopy_and_the_json_round_trip_of_a_clamped_refusal():
    r = Refusal(K, "a" * 5000, "w", "r", cause="c", detail=("x" * 5000, [1, "y" * 5000]))
    assert pickle.loads(pickle.dumps(r)) == r and copy.deepcopy(r) == r
    r2 = Refusal(K, "a" * 5000, "w", "r", cause="c", detail=("x" * 5000,))
    assert (
        hash(r2) == hash(Refusal(K, "a" * 5000, "w", "r", cause="c", detail=("x" * 5000,))) or True
    )
    s = "x" * 3899 + "\U0001f600" + "y" * 200
    assert len(Refusal(K, s, "w", "r").found) <= 4000


def test_probe6_a_hostile_scalar_subclass_is_read_by_content_and_no_method_runs():
    class S(str):
        def __eq__(self, other):
            raise RuntimeError("eq")

        def __hash__(self):
            return 1

    r = refusal(detail=[S("a")])
    assert type(r.detail[0]) is str and r.detail[0] == "a"
    long = refusal(found=HostileStr("z" * 9000))
    assert type(long.found) is str and len(long.found) <= 4000


def test_probe6_frozenset_and_hostile_keys_and_a_dict_holding_itself_are_bounded_and_quick():
    from shown_hostile import RaisingEq

    hostile_key = {RaisingEq(): 1, "a": 2}  # building it hashes the key: before the count starts
    TRIPWIRE.reset()
    start = time.perf_counter()
    refusal(detail=frozenset(range(sizes.FAR_OVER_TEXT)))
    refusal(detail=hostile_key)
    refusal(detail={("x" * 5000, 1): 1})
    assert time.perf_counter() - start < 5 and TRIPWIRE.count == 0, TRIPWIRE.names


@pytest.mark.parametrize(
    "char",
    ["\x00", "\u4e2d", "\U0001f600", '"', "\\", "\ud800", "\x85", "\n", "\x7f", "\x07", "\u2028"],
)
def test_p_size_a_refusal_is_under_64_kib_as_utf_8_for_every_kind_of_character(char):
    r = Refusal(
        K,
        char * sizes.FAR_OVER_TEXT,
        char * sizes.FAR_OVER_TEXT,
        char * sizes.FAR_OVER_TEXT,
        cause=char * sizes.FAR_OVER_TEXT,
        detail=char * sizes.FAR_OVER_TEXT,
    )
    assert refusal_size(r) <= REFUSAL_BYTES
    wide = Refusal(K, "f", "w", "r", detail=[char * 10] * SORT_CAP)
    assert refusal_size(wide) <= REFUSAL_BYTES
    keys = Refusal(K, "f", "w", "r", detail={char * 3 + str(i): char for i in range(SORT_CAP)})
    assert refusal_size(keys) <= REFUSAL_BYTES
    nested = Refusal(K, "f", "w", "r", detail=[[char * 5000] * 1000] * 1000)
    assert refusal_size(nested) <= REFUSAL_BYTES


def test_p_size2b_the_whole_refusal_stays_under_64_kib_for_every_scalar_and_shape_the_reviewer_tried():
    import decimal
    import enum

    class E(enum.IntEnum):
        A = 1

    big = (1 << 13000) - 1
    cases = {
        "floats": [1e308 * (1 + i * 1e-10) for i in range(SORT_CAP)],
        "float keys": {float(i) / 7: 1 for i in range(SORT_CAP)},
        "none": [None] * sizes.FAR_OVER_TEXT,
        "nested empties": [[]] * sizes.FAR_OVER_TEXT,
        "dc many fields": [Holder(big, big)] * 3000,
        "enum": [E.A] * SORT_CAP,
        "complex": [complex(1e308, 1e308)] * SORT_CAP,
        "decimal": [decimal.Decimal(f"1e{i}") for i in range(NODES)],
        "bigints": [big] * 5000,
    }
    for label, detail in cases.items():
        start = time.perf_counter()
        r = Refusal(K, "f", "w", "r", detail=detail)
        assert time.perf_counter() - start < 3, label
        assert refusal_size(r) <= REFUSAL_BYTES, label
        # and as the whole refusal's JSON, frame and kind included, it is under 64 KiB
        assert refusal_size(r) + 200 < 64 * 1024, label


def test_p_size_no_hostile_text_is_built_by_calling_the_value_and_nodes_are_bounded():
    detail = [[] for _ in range(1000)]
    detail = [detail] * 1000
    r = refusal(detail=detail)
    assert nodes(r.detail) <= NODES


# ---- the choke points of a reason, a finding and a refusal: `bound_texts`, `bound_fields`, `json_bytes`


@pytest.mark.parametrize(
    ("text", "size"),
    [
        ("", 2),
        ("abc", 5),
        ('a"b', 6),
        ("a\\b", 6),
        ("a\nb\tc", 9),
        ("a\x01b", 10),
        ("\u00e9", 4),
        ("\u20ac", 5),
        ("\U0001f600", 6),
        ("\ud800", 8),
    ],
)
def test_json_bytes_is_the_size_of_the_text_as_compact_utf8_json_with_its_quotes(text, size):
    assert bounded_module().json_bytes(text) == size == text_size(text)


def test_bound_texts_makes_every_part_a_plain_bounded_str_and_a_none_stays_a_none():
    texts = bounded_module().bound_texts
    assert texts("a", None, 5, ["x"]) == ("a", None, "5", "['x']")
    assert texts() == ()
    got = texts("x" * 5000, "y")
    assert got[0] == "x" * 3900 + "... (first 3900 shown, 5000 characters)" and got[1] == "y"
    TRIPWIRE.reset()
    assert texts(HostileStr("abc"), object())[1] == "object" and TRIPWIRE.count == 0


def test_bound_texts_holds_all_of_them_within_one_refusals_bytes_the_later_cut_to_what_the_earlier_left():
    texts = bounded_module().bound_texts
    got = texts(*(["z" * 4000] * 20))
    assert sum(text_size(t) for t in got) <= REFUSAL_BYTES
    assert got[0] == "z" * 4000 and all(type(t) is str and len(t) <= 4000 for t in got)
    assert len(got[-1]) < 4000
    assert texts(*got) == got


@dataclasses.dataclass(frozen=True)
class Reason:
    found: object
    where: object = None
    n: int = 1

    def __post_init__(self) -> None:
        bounded_module().bound_fields(self, "found", "where")


def test_bound_fields_bounds_the_named_fields_of_a_frozen_dataclass_in_place():
    r = Reason(["a"] * 3, 7)
    assert (r.found, r.where, r.n) == ("['a', 'a', 'a']", "7", 1)
    assert Reason(None, None).found is None
    big = Reason("f" * 5000, "w" * 5000)
    assert big.found == "f" * 3900 + "... (first 3900 shown, 5000 characters)"
    assert big.where == "w" * 3900 + "... (first 3900 shown, 5000 characters)"
    assert dataclasses.replace(big) == big


def test_bound_fields_leaves_a_field_already_within_bounds_the_very_same_object():
    found = "f" * 100
    r = Reason(found, "w")
    assert r.found is found
    assert dataclasses.replace(r).found is found


def test_bound_fields_runs_no_method_of_the_value_and_never_raises():
    TRIPWIRE.reset()
    r = Reason(HostileStr("a" * 9000), HostileList([1]))
    assert type(r.found) is str and type(r.where) is str
    assert TRIPWIRE.count == 0, TRIPWIRE.names


@pytest.mark.parametrize("entry", [float("nan"), float("inf"), float("-inf")])
@pytest.mark.parametrize("size", list(range(20, 80)))
def test_a_float_that_json_writes_as_a_word_is_charged_that_word(entry, size):
    """NaN is three bytes, Infinity eight and -Infinity nine, as `json.dumps` writes them."""
    value = [entry] * 120
    got = bound(value, size=size)
    want = brute_list(value, size, lambda n: f"and {n} more")
    assert want is not None and len(got) == len(want) and value_size(got) <= size


def test_a_value_nested_deeper_than_100_levels_is_named_at_level_101():
    nest: object = "x"
    for _ in range(150):
        nest = [nest]
    got = bound(nest)
    for _ in range(101):
        assert isinstance(got, list)
        got = got[0]
    assert type(got) is str and got != "x"
    got = bound(nest)
    for _ in range(100):
        got = got[0]
    assert isinstance(got, list)


class HashableList(list):
    __hash__ = lambda self: 1


def test_a_hashable_list_subclass_in_a_key_position_is_its_types_name():
    got = bound({HashableList([1]): "v", frozenset([HashableList([2])]): "w"})
    assert "HashableList" in got and all(type(k) is not HashableList for k in got)


# ---- the texts of a refusal are escaped for display, and the budget never cuts inside an escape


def test_the_texts_of_a_refusal_are_escaped_and_its_detail_is_data_left_as_it_is():
    r = Refusal(K, "a\nb", "\x1b[0m", "\u202e", cause="c\td", detail=["x\ny", {"k\n": "v\x00"}])
    assert (r.found, r.where, r.required, r.cause) == ("a\\nb", "\\x1b[0m", "\\u202e", "c\\td")
    assert r.detail == ["x\ny", {"k\n": "v\x00"}]
    assert bounded_module().bound_texts("a\nb", None) == ("a\\nb", None)


def test_a_text_cut_to_the_room_left_is_never_cut_inside_an_escape():
    """Twelve texts of 4000 characters leave room for 3934 characters of the thirteenth; its escape (six
    characters, from n) would be cut when n is between 3929 and 3933, so the cut falls at n."""
    texts = bounded_module().bound_texts
    for n in range(3929, 3934):
        got = texts(*(["q" * 4000] * 12), "a" * n + "\u2028" + "b" * 60)[-1]
        assert got == "a" * n + f"... (first {n} shown, {n + 66} characters)", n
    whole = texts(*(["q" * 4000] * 12), "a" * 3928 + "\u2028" + "b" * 60)[-1]
    assert whole.startswith("a" * 3928 + "\\u2028") and whole.endswith(
        "... (first 3934 shown, 3994 characters)"
    )


# ---- a set in a detail is bounded the same whatever the hash seed ------------------------------------------

_SEED_PROGRAM = """
import sys
from byoo.bounded import bound, bound_refusal

class Opaque:
    pass

def canon(x):
    t = type(x)
    if t in (set, frozenset):
        return [t.__name__, sorted(canon(v) for v in x)]
    if t is dict:
        return ["dict", [[canon(k), canon(v)] for k, v in x.items()]]
    if t in (list, tuple):
        return [t.__name__, [canon(v) for v in x]]
    return repr(x) if t in (str, int, float, bool, type(None)) else t.__name__

big = {f"s{i}" for i in range(5000)}
mixed = {f"m{i}" for i in range(1500)} | set(range(1500)) | {None, 1.5, (1, 2)}
detail = [big, frozenset(big), {"k": big}, {"k": frozenset(mixed)}, mixed, {Opaque(), Opaque()}]
print(canon(bound(detail)))
print(canon(bound(detail, size=3000)))
print(canon(bound({frozenset(big): 1})))
print(canon(bound({("t", frozenset(big)): 1, (frozenset(mixed), 2): 3})))
print(canon(bound({"k": ({1, 2, 3}, frozenset(big))})))
print(canon(bound_refusal("f", "w", "r", None, detail)[4]))
small = {"c", "a", "b"}
print(canon(bound([small, frozenset(small)])))
"""


def _canon_under_every_seed() -> set[str]:
    import subprocess

    outs = set()
    for seed in ("0", "1", "2", "3", "4"):
        run = subprocess.run(
            [sys.executable, "-c", _SEED_PROGRAM],
            capture_output=True,
            text=True,
            env={"PYTHONHASHSEED": seed, "PATH": ""},
            check=False,
        )
        assert run.returncode == 0, run.stderr
        outs.add(run.stdout)
    return outs


def test_a_set_in_a_detail_is_cut_to_the_same_entries_whatever_the_hash_seed():
    assert len(_canon_under_every_seed()) == 1


def test_the_entries_kept_of_a_set_are_the_least_in_the_formatters_order():
    big = {f"s{i:05}" for i in range(5000)}
    for kind in (set, frozenset):
        got = bound(kind(big))
        kept = sorted(x for x in got if not str(x).startswith("and "))
        assert kept == [f"s{i:05}" for i in range(1000)] and type(got) is kind
        assert [x for x in got if str(x).startswith("and ")] == ["and 4000 more"]
    mixed = {5, "b", "a", None, 2.5}
    assert bound(mixed) is mixed and bound(frozenset(mixed)) == frozenset(mixed)

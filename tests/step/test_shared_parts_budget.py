"""WP6b-1 unit A13, the review round (F3, F4, and the ACE's ruling on F2): one running budget per request.

`SHARING_EXTRA` is 1,000,000: the values the copies of ONE REQUEST hold beyond those they hold once, taken over
every canonical call of the request (each attachment's content, each parameter, and a trial's parameters), may
not pass it. A lookup table (rows that each hold the same small tuple) is a shared part and lands; a thousand
parameters that each hold the same shared mapping of 2 ** 16 places, which the request would write as 65 million
values, is refused, and quickly.

The order of the checks keeps the first problem: a call under a budget never raises for the bound; the step
refuses it after every attachment and every parameter was copied and none had another problem (and it names the
value at which the running total first passed the bound). A call with no budget (the records port, a library
caller) is its own request and raises it at the end of its own walk.

Every case that may not return runs in a child process (killed on a time limit or on 900 MB), and the value is
built there and never shown.
"""

from __future__ import annotations

import pytest
from support import budgets
from test_shared_parts import child, refused, run_child, verdict

from byoo.step.canonical import SHARING_EXTRA, SHARING_TOO_WIDE

LIMIT = 1_000_000


def mib(base: int) -> int:
    """A memory bound of `base` MiB, as `rss_mb` counts them (`budgets.held_under`)."""
    return budgets.held_under(base * 2**20) // 2**20


def share(tenths: int) -> int:
    """That many tenths of the bound (the parts of a request that sum to it)."""
    return SHARING_EXTRA * tenths // 10


CHILD = r"""
import json, os, sys, tempfile, time
from dataclasses import replace
from own_peak import own_peak_bytes
from step_kit import SEED, book, make, req
from byoo.process import Refusal
from byoo.records import Declaration, RecordStore
from byoo.step import STEP_KINDS, Landing, RecordsTrialPort

spec = json.loads(sys.argv[1])


def rss():
    return own_peak_bytes() // (1024 * 1024)


def dag(levels, width):
    cur = []
    for _ in range(levels):
        cur = [cur] * width
    return cur


def twice(extra):  # a list whose copy holds `extra` values beyond those it holds once
    return [[0]] * (extra + 1)


def table(rows):
    tags = ("a", "b", "c", "d", "e")
    return [{"id": i, "tags": tags} for i in range(rows)]


class HK(tuple):  # a key the caller holds cheaply: its copy is a plain tuple
    __hash__ = lambda self: 7  # noqa: E731


class Tw(tuple):  # two of them are distinct in memory and equal once copied
    __hash__ = lambda self: 7  # noqa: E731
    __eq__ = lambda self, other: False  # noqa: E731


def holding(holder, element, two=False):
    elements = [element, type(element)(element)] if two else [element]
    if holder == "dict":
        return {e: i for i, e in enumerate(elements)}
    return (set if holder == "set" else frozenset)(elements)


def one(kind, arg):
    if kind == "widekey":
        part = (0,)
        return {(part,) * arg: 1}
    if kind == "unhash":
        return holding(arg, HK((["x"],)))
    if kind == "twins":
        return holding(arg, Tw((1, 2)), two=True)
    if kind == "list":
        return [one(*x) for x in arg]
    if kind == "twice":
        return twice(arg)
    if kind == "dag":
        return dag(*arg)
    if kind == "object":
        return object()
    if kind == "table":
        return table(arg)
    raise SystemExit("unknown " + kind)


def stepped(port_kind, directory):
    if port_kind == "records":
        port = RecordsTrialPort(
            RecordStore(directory, Declaration(kinds=STEP_KINDS)),
            stage="",
            records=json.loads(json.dumps(SEED)),
        )
        return make(port=port)
    return make()


def texts(r):
    return {"kind": r.kind.value, "found": r.found, "where": r.where, "detail": r.detail}


request_spec = spec["request"]
note = request_spec.get("note")
attachments = {"note": one(*note)} if note else {}
# a name that is given once holds one object; `same` names parameters that hold the same object
params = {}
shared = {}
for name, (kind, arg) in request_spec.get("params", {}).items():
    key = json.dumps([kind, arg])
    if request_spec.get("same") and key in shared:
        params[name] = shared[key]
    else:
        params[name] = shared[key] = one(kind, arg)
request = req("put", attachments=attachments, books={"b3": book("Three")}, **params)

with tempfile.TemporaryDirectory() as directory:
    step, port = stepped(spec.get("port", "memory"), directory + "/r")
    out = {}
    began = time.perf_counter()
    if request_spec.get("trial_params"):
        first = step.trial(req("put", books={"b3": book("Three")}))
        trial = replace(first, params={k: one(*v) for k, v in request_spec["trial_params"].items()})
        got = step.land(request, trial)
    elif spec.get("act") == "twoact":
        first = step.trial(request)
        out["first"] = type(first).__name__
        got = step.land(request, first)
    elif spec.get("act", "trial") == "trial":
        got = step.trial(request)
    else:
        got = step.land(request)
    out["seconds"] = time.perf_counter() - began
    out["type"] = type(got).__name__
    if isinstance(got, Refusal):
        out.update(texts(got))
    if isinstance(got, Landing) and note:
        (landed,) = [r for r in port.process_records() if r.name == "note"]
        out["equal"] = landed.content == attachments["note"]
        if spec.get("port") == "records":
            fresh = RecordsTrialPort(RecordStore(directory + "/r", Declaration(kinds=STEP_KINDS)), stage="")
            (read,) = [r for r in fresh.process_records() if r.name == "note"]
            out["read_equal"] = read.content == attachments["note"]
    out["rss_mb"] = rss()
    print(json.dumps(out))
"""


def request(spec: dict, seconds: float = 0) -> dict:
    return run_child(CHILD, spec, seconds)


def test_the_bound_is_a_million_values_beyond_those_held_once():
    assert SHARING_EXTRA == LIMIT
    assert str(LIMIT) in SHARING_TOO_WIDE or "1000000" in SHARING_TOO_WIDE.replace(",", "")


def test_one_value_is_exact_at_the_bound():
    assert verdict([[0]] * (LIMIT + 1)) == "ok"  # LIMIT values beyond those held once
    assert verdict([[0]] * (LIMIT + 2)) == SHARING_TOO_WIDE


# ---- a lookup table: every row holds the same small tuple ---------------------------------------------------


@pytest.mark.parametrize("port", ["memory", "records"])
def test_a_table_of_25000_rows_that_each_hold_the_same_tuple_lands_and_reads_back(port):
    got = request({"request": {"note": ["table", 25_000]}, "act": "land", "port": port}, seconds=20)
    assert got["type"] == "Landing", got.get("found")
    assert got["equal"] is True
    assert got.get("read_equal", True) is True
    assert got["seconds"] < budgets.seconds(10) and got["rss_mb"] < mib(500)


def test_a_table_just_under_the_bound_lands_in_time_and_memory():
    rows = 1 + LIMIT // 5 - 1  # 5 values beyond those held once for each row after the first
    got = request({"request": {"note": ["table", rows]}, "act": "land"}, seconds=20)
    assert got["type"] == "Landing", got.get("found")
    assert got["equal"] is True
    assert got["seconds"] < budgets.seconds(2) and got["rss_mb"] < mib(500)


def test_a_table_just_over_the_bound_is_refused():
    rows = 2 + LIMIT // 5
    got = request({"request": {"note": ["table", rows]}, "act": "trial"})
    assert got["type"] == "Refusal" and got["found"] == SHARING_TOO_WIDE


# ---- many parameters that hold the same shared part ---------------------------------------------------------


@pytest.mark.parametrize("many", [1000, 4000])
def test_many_parameters_that_hold_the_same_shared_part_are_refused_quickly(many):
    params = {f"p{i}": ["dag", [15, 2]] for i in range(many)}
    got = request({"request": {"params": params, "same": True}, "act": "trial"})
    assert got["type"] == "Refusal"
    assert got["kind"] == "declaration-unmet" and got["found"] == SHARING_TOO_WIDE
    assert got["seconds"] < budgets.seconds(1) and got["rss_mb"] < mib(500)


def test_the_refusal_names_the_value_at_which_the_running_total_passed_the_bound():
    params = {"a": ["twice", share(6)], "b": ["twice", share(3)], "c": ["twice", share(3)]}
    got = request({"request": {"params": params}, "act": "trial"})
    assert got["found"] == SHARING_TOO_WIDE
    assert "`c`" in got["where"]


def test_the_refusal_names_the_first_value_to_pass_the_bound_not_the_last_after_it():
    params = {
        "a": ["twice", share(6)],
        "b": ["twice", share(3)],
        "c": ["twice", share(3)],
        "d": ["twice", 10],
    }
    got = request({"request": {"params": params}, "act": "trial"})
    assert "`c`" in got["where"] and "`d`" not in got["where"]


def test_an_exponential_dag_is_refused_well_under_a_second():
    got = child({"value": ["dag", [30, 2]]})
    assert got["found"] == SHARING_TOO_WIDE and got["seconds"] < budgets.seconds(1)


# ---- the running total, exactly -------------------------------------------------------------------------------


@pytest.mark.parametrize("act", ["trial", "land"])
def test_the_total_of_several_parameters_is_exact_at_the_bound(act):
    parts = {"a": ["twice", share(4)], "b": ["twice", share(3)], "c": ["twice", share(3)]}
    got = request({"request": {"params": parts}, "act": act}, seconds=20)
    assert got["type"] in ("Trial", "Landing"), got.get("found")
    parts["c"] = ["twice", share(3) + 1]
    got = request({"request": {"params": parts}, "act": act}, seconds=20)
    assert got["type"] == "Refusal" and got["found"] == SHARING_TOO_WIDE


def test_the_total_counts_the_attachment_and_the_parameters_together():
    ok = {"note": ["twice", share(6)], "params": {"a": ["twice", share(4)]}}
    assert request({"request": ok, "act": "trial"}, seconds=20)["type"] == "Trial"
    over = {"note": ["twice", share(6)], "params": {"a": ["twice", share(4) + 1]}}
    got = request({"request": over, "act": "trial"}, seconds=20)
    assert got["type"] == "Refusal" and got["found"] == SHARING_TOO_WIDE


def test_the_trials_parameters_are_counted_on_their_own_against_the_same_bound():
    """What a landing is given as the trial's parameters are the values the request carries (a landing refuses
    a trial with other parameters), so they are not added to the request's total; a trial whose parameters
    are over the bound by themselves is refused."""
    over = {
        "request": {
            "params": {"a": ["twice", 10]},
            "trial_params": {"b": ["twice", SHARING_EXTRA + 1]},
        }
    }
    got = request(over | {"act": "land"}, seconds=20)
    assert got["type"] == "Refusal" and got["found"] == SHARING_TOO_WIDE
    assert "`b`" in got["where"]
    both = {
        "request": {
            "params": {"a": ["twice", share(5) + 1]},
            "trial_params": {"b": ["twice", share(5) + 1]},
        }
    }
    got = request(both | {"act": "land"}, seconds=20)
    assert got["type"] != "Refusal" or got["found"] != SHARING_TOO_WIDE


@pytest.mark.parametrize("extra", [share(6), SHARING_EXTRA])
def test_the_two_act_flow_lands_at_the_ceiling_a_single_act_has(extra):
    got = request({"request": {"params": {"a": ["twice", extra]}}, "act": "twoact"}, seconds=30)
    assert got["first"] == "Trial", got.get("found")
    assert got["type"] == "Landing", got.get("found")


def test_the_two_act_flow_refuses_one_value_over_the_bound_at_the_trial():
    got = request(
        {"request": {"params": {"a": ["twice", SHARING_EXTRA + 1]}}, "act": "twoact"}, seconds=30
    )
    assert got["first"] == "Refusal" and got["type"] == "Refusal"
    assert got["found"] == SHARING_TOO_WIDE


# ---- the order of the checks: another problem anywhere in the request is the first problem -------------------


def test_a_problem_in_a_later_parameter_comes_before_the_bound():
    params = {"a": ["twice", 2 * SHARING_EXTRA], "b": ["object", 0]}
    got = request({"request": {"params": params}, "act": "trial"}, seconds=20)
    assert got["type"] == "Refusal" and got["found"] == "a value of kind object"
    assert "`b`" in got["where"]


def test_a_problem_in_a_parameter_comes_before_the_bound_of_an_attachment():
    got = request(
        {
            "request": {"note": ["twice", 2 * SHARING_EXTRA], "params": {"b": ["object", 0]}},
            "act": "trial",
        },
        seconds=20,
    )
    assert got["found"] == "a value of kind object" and "`b`" in got["where"]


def test_a_problem_after_the_bound_in_the_same_value_is_still_the_first_problem():
    assert (
        refused({"value": ["list", [["twice", 2 * SHARING_EXTRA], ["object", 0]]]})
        == "a value of kind object"
    )


# ---- F3: a key held by many small mappings is read once -----------------------------------------------------


@pytest.mark.parametrize("size", [100_000, LIMIT])
def test_a_big_key_held_by_a_thousand_mappings_is_read_once(size):
    got = child({"value": ["keys_dicts", [1000, size]]}, seconds=10)
    assert got["outcome"] == "refused" and got["found"] == SHARING_TOO_WIDE
    assert got["seconds"] < budgets.seconds(2) and got["rss_mb"] < mib(1000)


def test_a_big_key_held_by_a_few_mappings_is_copied():
    got = child({"value": ["keys_dicts", [5, 100_000]]}, seconds=10)
    assert got["outcome"] == "ok" and got["seconds"] < budgets.seconds(2)


# ---- F4: the hash of a key, exactly at the bound --------------------------------------------------------------


@pytest.mark.parametrize("holder", ["dict", "set", "frozenset"])
def test_a_key_whose_hash_reads_the_bound_beyond_what_it_holds_is_copied_and_one_more_is_refused(
    holder,
):
    def held(places: int):
        part = (0,)
        key = (part,) * places  # `places - 1` values beyond those it holds once
        return (
            {key: 1} if holder == "dict" else {"set": {key}, "frozenset": frozenset({key})}[holder]
        )

    assert verdict(held(LIMIT + 1)) == "ok"
    assert verdict(held(LIMIT + 2)) == SHARING_TOO_WIDE

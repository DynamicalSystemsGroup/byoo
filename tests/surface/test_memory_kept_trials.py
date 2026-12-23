"""The store keeps a trial as plain data, copied by kind, and no method of a value in it runs.

A trial the surface keeps is plain data made of the trial's records (`data`), which hands a text or a number of a
subclass on as it is. The store copies it when it keeps it and every time it is read, by the kinds of the base's own port
(a subclass of a plain kind is copied as the plain kind), not with `copy.deepcopy`, which asks each value to copy itself
and so runs methods the author wrote: a pairing's operation that writes such a value into a trial no longer stops the
trial.
"""

from __future__ import annotations

import pytest
from byoo_surface.layer import operations as ops
from byoo_surface.layer.memory import MemoryStore
from entries_kit import CRATES_OPERATIONS, crate
from surface_kit import ANA, SEED, bindings_for, crates_installed, surface

CALLS: list[str] = []


def loud(name):
    def method(self, *a, **k):
        CALLS.append(name)
        raise RuntimeError(f"{name} ran")

    return method


def subclass(base):
    return type(
        f"Loud{base.__name__}",
        (base,),
        {"__deepcopy__": loud("deepcopy"), "__reduce_ex__": loud("reduce_ex")},
    )


VALUES = {
    "a text": (lambda: subclass(str)("x"), "x"),
    "a whole number": (lambda: subclass(int)(3), 3),
    "a float": (lambda: subclass(float)(1.5), 1.5),
    "a list": (lambda: subclass(list)([1]), [1]),
    "a mapping": (lambda: subclass(dict)(a=1), {"a": 1}),
}


@pytest.fixture(autouse=True)
def clean():
    del CALLS[:]
    yield
    del CALLS[:]


@pytest.mark.parametrize("kind", VALUES)
def test_a_trial_whose_operation_writes_a_subclass_of_a_plain_kind_is_tried_and_kept(kind):
    value = VALUES[kind][0]()

    def write(copy, params):
        body = dict(params["crate"])
        body["note"] = {"deep": [value]}
        copy.records[params["name"]] = body

    inst = crates_installed(operations={**CRATES_OPERATIONS, "pack": write})
    s = surface(inst, bindings=bindings_for("crates", "crates-1"))
    ops.start(s.session(ANA, "crates-1"), "crates", "first", SEED["crates"])
    del CALLS[:]
    try:
        got = ops.act(
            s.session(ANA, "crates-1"), "pack", "trial", params={"name": "c9", "crate": crate()}
        )
    except Exception as err:  # noqa: BLE001 (the test says what was raised)
        got = err
    assert type(got).__name__ == "Tried", type(got).__name__
    assert CALLS == []


@pytest.mark.parametrize("kind", VALUES)
def test_a_kept_trial_is_read_back_as_plain_data_that_shares_nothing_with_the_store(kind):
    value, plain = VALUES[kind][0](), VALUES[kind][1]
    store = MemoryStore()
    del CALLS[:]
    try:
        store.keep_trial("i", "h", {"trial": {"v": [value]}})
        first = store.kept_trial("i", "h")
        many = store.kept_trials("i")
    except Exception as err:  # noqa: BLE001 (the test says what was raised)
        raise AssertionError(f"{type(err).__name__}: {err}") from None
    assert first == {"trial": {"v": [plain]}} and many == (("h", first),)
    assert type(first["trial"]["v"][0]) is type(plain)
    first["trial"]["v"].append("moved")
    again = store.kept_trial("i", "h")
    assert again == {"trial": {"v": [plain]}} and CALLS == []


@pytest.mark.parametrize("kind", VALUES)
def test_a_trial_held_with_a_subclass_in_it_is_read_by_kind(kind):
    value, plain = VALUES[kind][0](), VALUES[kind][1]
    store = MemoryStore()
    store._get("i").trials["h"] = {"trial": {"v": [value]}}
    del CALLS[:]
    try:
        one = store.kept_trial("i", "h")
        many = store.kept_trials("i")
    except Exception as err:  # noqa: BLE001 (the test says what was raised)
        raise AssertionError(f"{type(err).__name__}: {err}") from None
    assert one == {"trial": {"v": [plain]}} and many == (("h", one),)
    assert type(one["trial"]["v"][0]) is type(plain) and CALLS == []

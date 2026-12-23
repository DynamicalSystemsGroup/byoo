"""A state that holds a value of a standard kind whose `repr` is a function of its value keeps its version.

`state_version` writes a value JSON cannot hold by its own `repr` when the kind is a standard one whose `repr`
runs no method of anything an author wrote, and by kind and identity otherwise (see `test_step_version_values`).
The standard kinds below are written by their `repr`, as they always were: the version of a state and of a copy of
it are equal (an identity text would make them differ, and a landing pinned at the version would be refused as
moved), and each is the text the code before the change made (`EXPECTED`, produced by that code). A slice of plain
bounds is one of them; a slice that holds an author's object is not, and runs no method of it.
"""

from __future__ import annotations

import copy
import fractions
import ipaddress
import pathlib
import uuid
from datetime import UTC, timedelta, timezone

import pytest

from byoo.step.state import state_version

CALLS: list[str] = []

KINDS = {
    "uuid": lambda: uuid.UUID(int=12345),
    "fraction": lambda: fractions.Fraction(1, 3),
    "range": lambda: range(1, 10, 2),
    "pure posix path": lambda: pathlib.PurePosixPath("a/b"),
    "pure windows path": lambda: pathlib.PureWindowsPath("a\\b"),
    "posix path": lambda: pathlib.PosixPath("a/b"),
    "ipv4 address": lambda: ipaddress.ip_address("10.0.0.1"),
    "ipv6 address": lambda: ipaddress.ip_address("::1"),
    "ipv4 network": lambda: ipaddress.ip_network("10.0.0.0/8"),
    "ipv6 network": lambda: ipaddress.ip_network("::/64"),
    "ipv4 interface": lambda: ipaddress.ip_interface("10.0.0.1/8"),
    "ipv6 interface": lambda: ipaddress.ip_interface("::1/64"),
    "utc": lambda: UTC,
    "a zone": lambda: timezone(timedelta(hours=2), "x"),
    "a slice": lambda: slice(1, None, 3),
    "ellipsis": lambda: ...,
    "not implemented": lambda: NotImplemented,
}
EXPECTED: dict[str, str] = {
    "uuid": ("cd6dc2fb6af997d39ba78f44857b01f75368c41de8044a45687db01cb7f34250"),
    "fraction": ("ab1f8b25237551afbbade916388cdbd84c2320bb78bfb490cee3f8c193120a5e"),
    "range": ("acfc76b5d31588f97ab3c66096d91c3ca8ce683db692ddc2ee4549a8f0c6c0fe"),
    "pure posix path": ("5f5e44bf5e0d7282b78a86676627c31f4ab384fe8486926bc5c99476d04a6e28"),
    "pure windows path": ("ad7312dce2652319588d3093015d5afeba994dbe9581763566760ff540e7900a"),
    "posix path": ("61e2ea4258ec481755f8505f537ecbaeec426e149b385f07a777c73e1adb66c6"),
    "ipv4 address": ("a6814cc262c93eb16f86e4eaf63b42ea6ddd8074f2fb92da40827e6c778479fa"),
    "ipv6 address": ("e5f2abd07cc5bb3c08d9ddf90334541b6ff9d5ecc47a4fbdfd022bc7e0f9d1f6"),
    "ipv4 network": ("e4c960c858f3046bdf79aab7d9131d3a3435e70748e07c24cc62ffba94f24eac"),
    "ipv6 network": ("dbf068662f2e799cd04938dada723e14c936d59a6bf4ae4945f37007cb0edb10"),
    "ipv4 interface": ("bb5f96fa8f00788cc3f6e748cdfbbdf8758e3a6a8bad8ff76e274c4a5adc7aaf"),
    "ipv6 interface": ("246590707877361aedce9b10be674aae85e348386f7a76163b3eb93ccdfee0ee"),
    "utc": ("05d6268b88d2cf43cf73932739a518d442043763711bd496bd93c676ce30e9ee"),
    "a zone": ("4f1a5427f0a5925552bdef0e232480a95364f257f581caa525e3c0350a167434"),
    "a slice": ("5eeb5860bfada78387b8e75251216900eb537677159784e84de987c0d555f716"),
    "ellipsis": ("c5f49d9b1b35206b3214e7e492c755c20e54c28f58f580571476b8949fec9952"),
    "not implemented": ("07e23d428c426c04b66a0663f8750bfe73aeeef98469660438bec1fd7bf1e89d"),
}


@pytest.fixture(autouse=True)
def clean():
    del CALLS[:]
    yield
    del CALLS[:]


@pytest.mark.parametrize("kind", KINDS)
def test_the_version_of_a_state_that_holds_the_kind_is_that_of_its_copy(kind):
    state = ("", {"a": {"type": "x", "v": KINDS[kind]()}})
    assert state_version(*state) == state_version(*copy.deepcopy(state))


@pytest.mark.parametrize("kind", KINDS)
def test_the_version_of_a_state_that_holds_the_kind_is_the_text_it_always_was(kind):
    assert state_version("", {"a": {"type": "x", "v": KINDS[kind]()}}) == EXPECTED[kind]


def test_a_slice_that_holds_an_authors_object_is_written_without_a_method_of_it():
    class Mine:
        def __repr__(self):
            CALLS.append("repr")
            raise RuntimeError("the repr of a value ran")

    try:
        got = state_version("", {"a": {"v": slice(Mine())}})
    except Exception as err:  # noqa: BLE001 (the test says what was raised)
        got = err
    assert isinstance(got, str) and len(got) == 64, repr(got)[:100]
    assert CALLS == []


def test_a_kind_of_an_author_that_takes_the_name_of_an_address_kind_is_written_without_its_repr():
    class IPv4Address:
        def __repr__(self):
            CALLS.append("repr")
            raise RuntimeError("the repr of a value ran")

    try:
        got = state_version("", {"a": {"v": IPv4Address()}})
    except Exception as err:  # noqa: BLE001 (the test says what was raised)
        got = err
    assert isinstance(got, str) and len(got) == 64, repr(got)[:100]
    assert CALLS == []

"""A subclass of an address, an interface or a network of `ipaddress` is held as the plain kind, as any subclass is.

The copy is a value of exactly the standard kind (the address it holds read from the value's own storage, not through
a method of the subclass), the state it came from is not shared with it, the version of a state that holds one is the
version of the state with the plain kind in its place, and no method of the subclass runs.
"""

from __future__ import annotations

import ipaddress

import pytest

from byoo.step import InMemoryTrialPort

CALLS: list[str] = []
METHODS = [
    "__str__",
    "__repr__",
    "__eq__",
    "__hash__",
    "__int__",
    "__lt__",
    "__format__",
    "__reduce__",
    "__deepcopy__",
    "__getattr__",
]


def loud(name):
    def method(self, *a, **k):
        CALLS.append(name)
        raise RuntimeError(f"{name} ran")

    return method


def subclass(base):
    body = {m: loud(m) for m in METHODS if m != "__hash__"}

    def __hash__(self):
        CALLS.append("__hash__")
        return base.__hash__(self)

    return type(f"Loud{base.__name__}", (base,), {**body, "__hash__": __hash__})


KINDS = {
    "an IPv4 address": (ipaddress.IPv4Address, "1.2.3.4"),
    "an IPv6 address": (ipaddress.IPv6Address, "fe80::1"),
    "an IPv6 address with a scope": (ipaddress.IPv6Address, "fe80::1%eth0"),
    "an IPv4 interface": (ipaddress.IPv4Interface, "1.2.3.4/24"),
    "an IPv6 interface": (ipaddress.IPv6Interface, "fe80::1/64"),
    "an IPv4 network": (ipaddress.IPv4Network, "1.2.0.0/16"),
    "an IPv6 network": (ipaddress.IPv6Network, "fe80::/64"),
}
PLACES = {
    "a field": lambda v: v,
    "a list member": lambda v: [1, v],
    "a mapping value": lambda v: {"k": {"deep": v}},
    "a set member": lambda v: {v},
}


@pytest.fixture(autouse=True)
def clean():
    del CALLS[:]
    yield
    del CALLS[:]


def made(kind, cls_of=None):
    base, text = KINDS[kind]
    return (cls_of or base)(text)


@pytest.mark.parametrize("place", PLACES)
@pytest.mark.parametrize("kind", KINDS)
def test_a_subclass_of_an_address_kind_is_copied_as_the_standard_kind(kind, place):
    base, text = KINDS[kind]
    value = PLACES[place](subclass(base)(text))
    plain = PLACES[place](base(text))
    port = InMemoryTrialPort(stage="", records={"b1": {"type": "book", "note": value}})
    plain_port = InMemoryTrialPort(stage="", records={"b1": {"type": "book", "note": plain}})
    del CALLS[:]
    got = port.copy().records["b1"]["note"]
    assert got == plain
    seen = {type(m) for m in (got if isinstance(got, (list, set)) else [got])}
    assert all(not t.__name__.startswith("Loud") for t in seen)
    if isinstance(got, dict):
        assert type(got["k"]["deep"]) is base
    assert port.version() == plain_port.version()
    assert CALLS == []

"""A key of a mapping or a member of a set that is of a held kind comes back as that kind, in every copy.

A held kind is a standard kind the port holds as it is when its type is exactly that kind (a date and time, a time of
day, a date, a duration, a decimal, a fraction, a complex number, an identifier, an address, an interface or a block of
addresses, a path, bytes, a text, a number, a truth value, none), and a tuple or a frozen set of held kinds. Used as a
key, as a member of a set or of a frozen set, as a part of a tuple that is a key, or two deep, one comes back from a
copy of the state as the same kind and equal to what it was, whether the copy is the port's own (which refuses what is
not plain data) or the lenient one the version and a kept trial are read through (which writes a key or a member that
holds a value of no plain kind as text rather than ask it for its hash, and nothing else); and the version of a state
that holds one is what it was. The versions pinned are those that do not depend on the hash seed of the run.
"""

from __future__ import annotations

import datetime
import decimal
import fractions
import ipaddress
import pathlib
import uuid
import zoneinfo

import pytest

from byoo.step import InMemoryTrialPort
from byoo.step.state import plain_copy, state_version

UTC = datetime.UTC
KINDS = {
    "an aware date and time": lambda: datetime.datetime(2026, 1, 1, 7, 5, tzinfo=UTC),
    "a naive date and time": lambda: datetime.datetime(2026, 1, 1, 7, 5),
    "a date and time in a named zone": lambda: datetime.datetime(
        2026, 1, 1, tzinfo=zoneinfo.ZoneInfo("Europe/Paris")
    ),
    "a time of day": lambda: datetime.time(7, 5, tzinfo=UTC),
    "a date": lambda: datetime.date(2026, 1, 1),
    "a duration": lambda: datetime.timedelta(1, 2, 3),
    "a decimal": lambda: decimal.Decimal("1.50"),
    "a fraction": lambda: fractions.Fraction(1, 3),
    "a complex number": lambda: complex(1, 2),
    "an identifier": lambda: uuid.UUID(int=5),
    "an IPv4 address": lambda: ipaddress.IPv4Address("10.1.0.5"),
    "an IPv6 address": lambda: ipaddress.IPv6Address("fe80::5"),
    "a block of addresses": lambda: ipaddress.IPv4Network("10.1.0.0/16"),
    "an interface": lambda: ipaddress.IPv4Interface("10.1.0.5/16"),
    "a path": lambda: pathlib.PurePosixPath("a/b"),
    "a path of the other flavour": lambda: pathlib.PureWindowsPath("a/b"),
    "bytes": lambda: b"ab",
    "a text": lambda: "open",
    "a whole number": lambda: 7,
    "a float": lambda: 1.5,
    "a truth value": lambda: True,
    "none": lambda: None,
}
PLACES = {
    "a key": lambda v: {v: 1},
    "a member of a set": lambda v: {v},
    "a member of a frozen set": lambda v: frozenset({v}),
    "a part of a tuple that is a key": lambda v: {(1, v): 1},
    "a part of a tuple that is a member of a set": lambda v: {(1, v)},
    "two deep as a key": lambda v: {((v,), 2): 1},
    "two deep as a member of a frozen set": lambda v: frozenset({(v,)}),
    "a member of a frozen set that is a key": lambda v: {frozenset({v}): 1},
}

PINNED: dict[str, str] = {
    "an aware date and time as a key": "bf6cbe2a4994a11602fae27df825986cbe8aae46f40c412b17e8ea508779a54f",
    "an aware date and time as a part of a tuple that is a key": "6c281943b56cdeba9266f0ecacfb04ef21f5083c28e2ab4b70d2920fceac90d8",
    "an aware date and time as two deep as a key": "19d12d9689265f69ab2507ba1e33b8beb2ef8a2cea75cce6b5c8624e93c765b0",
    "a naive date and time as a key": "dbaaef8a526031b1d839b47a0cc8d48581b3af0ddb8004bf36e9c73247569dd1",
    "a naive date and time as a part of a tuple that is a key": "3ad68ab904bb1f98b80bba29c7910880df94ee4a9fe2e8c865da1f0c8fb5e42a",
    "a naive date and time as two deep as a key": "052b5324768eb7dde1b3f4d7841efa1506b82624bbfd9e326c6a850a0ce0e6ad",
    "a time of day as a key": "7a9d1d84a7014f957d03ddbdf1cbb20d0af866983e57e0ae7b973c61d88d8ec5",
    "a time of day as a part of a tuple that is a key": "69e6dd7cd8c8880676425218ee80b029282e2c3b5638c076bfc8b1bc862668e4",
    "a time of day as two deep as a key": "f48c94f9fe59a155063b22a45006a987264553b9e7ed53821287259d7ffeae9f",
    "a date as a key": "2f0a2608d1ab883c28fcabe73892721e5e2eb62e116f3ad3cd64ef38ab4cf4fb",
    "a date as a part of a tuple that is a key": "aaf9a02ff73176cc2bafb50c814b180f72a271683324e93dfe84e501d0559fe3",
    "a date as two deep as a key": "eeb4f1f33a2a77f2a0dd59a1d80aff721776bea616908bf4e7e85b1bb27dace5",
    "a duration as a key": "d5c92eb978daf13be9ac218beb98d8db8facbdbd84f6697b11c03cba39d643e3",
    "a duration as a part of a tuple that is a key": "275c02002ce94581c9aa9f7aca79bad2790281e9fc11ee657d9fed221f069a43",
    "a duration as two deep as a key": "4c16bf3c4147730de88788addbbfebc5ff054e4b293b4818d1222b1461ecd27b",
    "a decimal as a key": "cd042188cde91b6ea5df6531e366223fb641db534e2cc65b2341aae8ad3ca151",
    "a decimal as a part of a tuple that is a key": "88b4cc3db7498b567045908d6ee56cf8810614ca7ed2a4a7c1242a59b5d3432d",
    "a decimal as two deep as a key": "022ea353ec56cf6bac8c5aa7d2d48835555c9d4e68bd32632cadce5dd9946b54",
    "a fraction as a key": "15e01c9c011c86eff294fdbe4bb2b2914b89996ad21c32b3c66bf00bdd9c738c",
    "a fraction as a part of a tuple that is a key": "17a35b8070e2e191be16c5646f54bc394c2dff902b9f86675be3eeaa058573f0",
    "a fraction as two deep as a key": "5d2ba9a1814337c45685d0bbda0cf60421f9a03fb02288d72a1f4decec752508",
    "a complex number as a key": "c370fff54897eb6a50caf4f4a93b9ec8985792e2d188ea41a819347c036c09e8",
    "a complex number as a part of a tuple that is a key": "3d90a3b71d2012fba59c671f7356ab76b96c652d755bdc96fc40ca466a60654c",
    "a complex number as two deep as a key": "4539a8531c242ed2c068e31dfdfb532f86985ecaadaf2bd6f94fca46364e0a4d",
    "an identifier as a key": "65cc8335d21d8e1557ab11e237bf977494e9d8a7d077c4dacb953fca77e876fc",
    "an identifier as a part of a tuple that is a key": "e03481f3d025d572fdda582bda0a83d715589621c6821d5295f07c69c5fe6e75",
    "an identifier as two deep as a key": "59cef7a976b43a08ab1f5ec238704814862f9d97cd706cb0f116fb5e56b69258",
    "an IPv4 address as a key": "7461ac970dcc17c31bb4f043215355a7924801b7d72f744aa8ce2e16299034d2",
    "an IPv4 address as a part of a tuple that is a key": "ac63544535821618e5e3dd58bd45ba9b89a372fae7af3a73d4564d916c796ae8",
    "an IPv4 address as two deep as a key": "0afcec4d7750df6cd715dd2dfa66039fa9d833bb0f048ddcdf2c4ee61834674f",
    "an IPv6 address as a key": "d7662414780c6c60bd28f96f891a45f8b3b61af97fa4b9fdcc7a8ef6001b4d56",
    "an IPv6 address as a part of a tuple that is a key": "f141342e2d705d7a58662e77c7eaa705b8bb418e3f24ecbc6517a8832cbe36f2",
    "an IPv6 address as two deep as a key": "aa4e1bc92b194509429ec8b5babc18032d99236d07d56d9a63066f1e6182d615",
    "a block of addresses as a key": "1aa7301f651bb6c2a95027ae8e7ac1e2ce54cec0a9606d8a1a22734cb3152ee5",
    "a block of addresses as a part of a tuple that is a key": "c549109a4fee50898e55402cd20b7feef4547fb579b93672589d7f938749cbfc",
    "a block of addresses as two deep as a key": "7991c002704890ec9bab5d4180040be25718b2f5ce2bcec007aa0a9c92029856",
    "an interface as a key": "b4c3449edf9e09b445c1dec6b0fec9b5a191d79a85b3b2465e1560df62732525",
    "an interface as a part of a tuple that is a key": "4fd287a0853070109db390220f5df681beedbf0ce06d78634fdee72b7007c5db",
    "an interface as two deep as a key": "434cf04abef1800d783540d7ee40160d66c3d5ec0ef7b4a26736c88ae5f02502",
    "a path as a key": "f0ee0b1c9090d2dc100332caec1b62823f49b9e45a3fec179f0b0a1717113242",
    "a path as a part of a tuple that is a key": "94737c9f315e33b62b295d8e2a76a087546e97c8866d375e31046883f1514672",
    "a path as two deep as a key": "c8b1e342f5924613541ec813c94dbe7d268340e5afc068855ddb45ed8fab3da6",
    "a path of the other flavour as a key": "ad9687e5f068bd63cad05c0c203447be47f44a8c61313a856fb13e051d2040f8",
    "a path of the other flavour as a part of a tuple that is a key": "05f3d48bb8e67c11640f6e174c73ac4d0e76ab5eada4a74979d35808838f5607",
    "a path of the other flavour as two deep as a key": "a6527dcce75704213d26bb8e7e1cc7f3be2bc981bfdb93029c089d4d0dc933f8",
    "bytes as a key": "e788c2af5c1f66595a0e42a0fa1a50fd52e3248c0555d0ba12ced48467f4b7cd",
    "bytes as a member of a set": "fbc4400b3b911aa6014b0a03a2be0cfb404db488d2279ef903d3f69fadd3c333",
    "bytes as a member of a frozen set": "6c837f6888cc6e7dacd6981dd7fae4316a49619706febc22b240636dcec6c3e5",
    "bytes as a part of a tuple that is a key": "37e7a9020db3d5b4b375c2a6bfbc6958d9bf04e387c82680a9b4973697078885",
    "bytes as two deep as a key": "b54527925370d352942996129f84732eecf9ba7d1fd70369974140fca5e68d00",
    "bytes as a member of a frozen set that is a key": "3d6547beddf415e1cf0402e69db3b4a6c58096dee8e601cbd8350bcb31a4eba9",
    "a text as a key": "0272892b3fafcf2ad5101730b1658bab21c65e77ce678fe670463ac8e7a7e1a3",
    "a text as a member of a set": "f3143dca41831ce1e423f0755873ca3097f84099f4b1e6c34c902cdf6560f8aa",
    "a text as a member of a frozen set": "624fc16a5ac9505f5ee4f497855b1c4048967ff9146d9fcedf2cfbd386cca2c5",
    "a text as a part of a tuple that is a key": "970036dc59e3a9a0a5b7c9d58ac1686ca65dd6233dc037131d7ecf640cd57703",
    "a text as two deep as a key": "f182286238344f1261bdc0df79617170a4f6b1609ec0675be7fa1b02d8914adb",
    "a text as a member of a frozen set that is a key": "3ffb748cbf583e1da368efd00a51d4ce7c0894f47baa70cb071fe036d1bd7f04",
    "a whole number as a key": "33c3e0c3f73d26e1251cacbd3d9fe20cd13bacd1d449258dfe4778b32ed4821b",
    "a whole number as a member of a set": "15e32639a6f9a0718512a8103d7b9e3b2097bafdcbd60fa77fbffd72c3bf0312",
    "a whole number as a member of a frozen set": "4c9da80531c501fbc2b68ba0ffce022def3f8699f1b5fa087f82bc4d387fc0a9",
    "a whole number as a part of a tuple that is a key": "17cf79cfbd42fbd8ab2ac07e43fd6bf84100b5a9292f604cf8dc2b285e369e89",
    "a whole number as two deep as a key": "ae15a13dd4c0df90b7118412396545fe15832b0f4b3cd2babfc6d219b52edb0d",
    "a whole number as a member of a frozen set that is a key": "4820107c541f656cfdb3760af986afe8600cc411365df1fe1c8af71979ea4ac8",
    "a float as a key": "85d0e0fe4aad4b3055eeeee627196222905acc2218423415050f7d5afe02401b",
    "a float as a member of a set": "a605907ce909e21ee8807cee6486d9365a8938b0d30eeb5185ff1880241b52da",
    "a float as a member of a frozen set": "702b88a035088af92e779721a4ae197df9a535577bcd6a581a7ef9298079c357",
    "a float as a part of a tuple that is a key": "a221496b4fdf2104cd30024c851b406ca2ed32eb25a01a1cd9837b76d8aaa14b",
    "a float as two deep as a key": "0d08d25fc7f40dbe8f11c742fc9d858ce2d4bfd1050a9513c01355a49c14e316",
    "a float as a member of a frozen set that is a key": "39aef42301a42b98bdc04e484e8da469d7943a587176afc32563ef3be5a285fd",
    "a truth value as a key": "8b138d29b539d23b7db26fca10b74bd2973c4a087c7fd4e228c4e4752281dd4e",
    "a truth value as a member of a set": "49611097a96c6071f82fa000c225a6a254f6591e76dedf6e71928589cbd3f9b6",
    "a truth value as a member of a frozen set": "ca251097ddea960c6e9308f6d857b75872946e3d214d632d80664c280147ff24",
    "a truth value as a part of a tuple that is a key": "7e2b10bc473a5ff5c07a9a496876f0347b8379284717ccecfdcd46e925bd89bb",
    "a truth value as two deep as a key": "cd3425a32e232a1ecef7009cc12ab73f2d5645ab20c4146464683ffe5e8d9935",
    "a truth value as a member of a frozen set that is a key": "6c1324dafdbe3be9d06a313fc10d18e001abaa3fa611c5b55ea3565ebab10d2e",
    "none as a key": "9664794c9e471b1bc90bbcda76b7521658111c405c5159ca46c8645b4fbcb9af",
    "none as a member of a set": "f319a6497d0c87e226ceb5b0cc0f7a98fcd04d3f25677f1ce9ddc0cb7205fb78",
    "none as a member of a frozen set": "0335534aebd8a5a1aa7d3859b2a51492efa852d97511321a14ef2d98eff77b4a",
    "none as a part of a tuple that is a key": "4657e0f0d60ea1a4dcfc538099496ad5ef13375f5e60200a918dfb7f808d3c0d",
    "none as two deep as a key": "20bc4fa76852b8f12dfb0b112b2d29b0bb00f9927a4724f25962fe91f71607f2",
    "none as a member of a frozen set that is a key": "f4804eabac149837a859dfb9c71fef4ee1830680ce2d828a8bc6732f72de6ce6",
}


def shape(value):
    """`value` as (kind, content) pairs down to its keys and members, in a fixed order: it is equal when the kinds and
    the values are."""
    t = type(value)
    if t is dict:
        return (t, sorted(((shape(k), shape(m)) for k, m in value.items()), key=repr))
    if t in (set, frozenset):
        return (t, sorted(map(shape, value), key=repr))
    if t is tuple:
        return (t, [shape(m) for m in value])
    return (t, value)


CASES = [pytest.param(k, p, id=f"{k} as {p}") for k in KINDS for p in PLACES]
PINNED_CASES = [pytest.param(*key.split(" as ", 1), id=key) for key in PINNED]


@pytest.mark.parametrize("lenient", (False, True), ids=("the port's copy", "the lenient copy"))
@pytest.mark.parametrize(("kind", "place"), CASES)
def test_a_member_of_a_held_kind_comes_back_as_that_kind(kind, place, lenient):
    value = PLACES[place](KINDS[kind]())
    got = plain_copy(value, None, "the state", lenient)
    assert shape(got) == shape(value)


@pytest.mark.parametrize(("kind", "place"), CASES)
def test_the_copy_the_port_makes_of_such_a_state_keeps_the_kind(kind, place):
    value = PLACES[place](KINDS[kind]())
    got = (
        InMemoryTrialPort("", {"b1": {"type": "book", "note": value}}).copy().records["b1"]["note"]
    )
    assert shape(got) == shape(value)


@pytest.mark.parametrize(("kind", "place"), PINNED_CASES)
def test_the_version_of_such_a_state_is_what_it_was(kind, place):
    value = PLACES[place](KINDS[kind]())
    assert (
        state_version("", {"b1": {"type": "book", "note": value}}) == PINNED[f"{kind} as {place}"]
    )

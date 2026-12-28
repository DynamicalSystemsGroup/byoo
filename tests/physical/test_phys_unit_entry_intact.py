"""UT-6 (test design 2): R-9 on today's form, an entry is intact on the spec's own hash and tampering breaks it.

The spec's hash is ``functional.base``'s (SHA-256 over the type-tagged form, the id the first 16 hex digits). PD-3 later
replaces the byte form; this case stays as the check of the form the spec holds, and a second implementation of
``intact`` passes the same four facts.
"""

from __future__ import annotations

from dataclasses import replace

from functional import base as ex
from functional.base import Entry, Event, Who

ANN = Who("ann", ("staff",))
VERSIONS = {"desk": "1", "policy": "3"}
PAYLOAD = {"text": "héllo", "n": 3, "ratio": 0.5, "tags": ("a", "b")}


def made(**changes) -> Entry:
    event = Event("actuation", "c1", 4, ANN, frozenset({"agent", "lead"}), PAYLOAD)
    return ex.entry(replace(event, **changes), versions=VERSIONS)


def test_an_entry_made_on_the_spec_hash_is_intact_and_its_id_is_its_hash_prefix():
    z = made()
    assert ex.intact(z)
    assert z.env.id == f"z-{z.env.hash[:16]}" and len(z.env.hash) == 64


def test_changing_one_payload_value_breaks_intact():
    z = made()
    for key, other in {"text": "hello", "n": 4, "ratio": 0.25, "tags": ("a",)}.items():
        assert not ex.intact(replace(z, payload={**z.payload, key: other})), key


def test_changing_the_actor_or_one_version_breaks_intact():
    z = made()
    assert not ex.intact(replace(z, env=replace(z.env, actor=Who("bob", ("staff",)))))
    assert not ex.intact(replace(z, env=replace(z.env, actor=Who("ann", ("lead",)))))
    assert not ex.intact(replace(z, env=replace(z.env, versions={**VERSIONS, "policy": "4"})))
    assert not ex.intact(replace(z, env=replace(z.env, versions={"desk": "1"})))


def test_a_hash_or_an_id_that_does_not_follow_the_content_is_not_intact():
    z = made()
    assert not ex.intact(replace(z, env=replace(z.env, hash="0" * 64)))
    assert not ex.intact(replace(z, env=replace(z.env, id="z-0000000000000000")))


def test_the_same_entry_rebuilt_gives_the_same_id_and_hash_and_a_changed_one_does_not():
    a, b = made(), made()
    assert (a.env.id, a.env.hash) == (b.env.id, b.env.hash) and a == b
    assert made(n=5).env.hash != a.env.hash
    assert made(actor=Who("bob", ())).env.id != a.env.id

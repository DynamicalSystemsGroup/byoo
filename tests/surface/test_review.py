"""R-12 (F-6): flags held as instance data, and sign-off by batch, on the synthetic pairing.

**Pairing.** The extended `crates` pairing of `sets_kit`: neither SCAT's nor ANT's entry marks a record type as
a flag, or declares a sign-off over a batch (need SN-8). Its marks part makes `remark` records flags; its
`endorse` action carries one signature by a person over `params["records"]`.

The seed holds a batch of two flags of two categories. They are listed with category, record, before and
after; they stay in the instance's data and the product (the deliverable as the layer presents it, which the
export reads) holds none of them. A sign-off is one landing: one trajectory entry, one signature whose
attestation names the action and every flag of the batch and none outside; the same act by a machine role is
the base's refusal (PC-21). No per-item status is asked for, since the process declares none. A pairing with no
marks has no flags and forces nothing.
"""

from __future__ import annotations

import json
import sys

from byoo_surface.layer import flags, promote
from byoo_surface.layer import operations as ops
from byoo_surface.layer.memory import MemoryView
from byoo_surface.layer.refusals import Refused
from sets_kit import SetMarks, held, started
from surface_kit import ANA, BOT

from byoo.process import RefusalKind
from byoo.step import Step


def test_R12_flags_are_listed_with_category_record_before_and_after():
    s, instance = started()
    got = flags.listed(s.session(BOT, instance))
    assert isinstance(got, flags.FlagsRead)
    assert got.version == held(s, instance)[0]
    assert [(f.name, f.category, f.record, f.before, f.after) for f in got.flags] == [
        ("q1", "spelling", "c2", "bleu", "blue"),
        ("q2", "figure", "c3", 8, 9),
    ]
    assert len({f.category for f in got.flags}) == 2


def test_R12_flags_are_instance_data_and_absent_from_the_product():
    s, instance = started()
    session = s.session(BOT, instance)
    assert {"q1", "q2"} <= set(held(s, instance)[1].records)  # kept as data of the instance
    product = promote.deliverable(session)
    assert isinstance(product, promote.Deliverable)
    names = {p.name for p in product.records}
    assert not names & {"q1", "q2"}
    text = json.dumps([p.record for p in product.records])
    assert "spelling" not in text and "bleu" not in text and "remark" not in text


def test_R12_no_flag_is_presented_in_the_product_whatever_else_its_marks_say():
    class Everything(SetMarks):
        def deliverable(self, name, record):
            return True

    s, instance = started(marks=Everything())
    names = {p.name for p in promote.deliverable(s.session(BOT, instance)).records}
    assert not names & {"q1", "q2"} and not names & {"s2"}  # flags and working material stay out
    assert {"c1", "s1", "r1"} <= names


def test_R12_a_batch_sign_off_is_one_landing_naming_the_batch():
    s, instance = started()
    before = held(s, instance)
    got = flags.signoff(s.session(ANA, instance), "endorse", {"sign": "Ana signs the batch"})
    assert isinstance(got, flags.Signed), got
    assert got.batch == ("q1", "q2")
    _, copy, process, trajectory = held(s, instance)
    assert len(trajectory) == len(before[3]) + 1  # one landing
    (entry,) = trajectory[len(before[3]) :]
    assert (entry.action, entry.actor, entry.role) == ("endorse", "Ana", "keeper")
    (signature,) = process[len(before[2]) :]
    assert signature.attests and signature.actor == "Ana" and signature.role == "keeper"
    action, _, params = signature.over.partition(" ")
    assert action == "endorse" and json.loads(params)["records"] == ["q1", "q2"]
    assert copy.records == before[1].records  # no per-item status asked or set


def test_R12_a_sign_off_names_the_batch_given_and_none_outside():
    s, instance = started()
    got = flags.signoff(s.session(ANA, instance), "endorse", {"sign": "Ana signs"}, ["q2"])
    (signature,) = [r for r in held(s, instance)[2] if r.name == "sign"]
    assert got.batch == ("q2",) and json.loads(signature.over.partition(" ")[2]) == {
        "records": ["q2"]
    }


def test_R12_the_same_sign_off_by_a_machine_role_is_the_base_s_refusal():
    s, instance = started()
    before = held(s, instance)
    got = flags.signoff(s.session(BOT, instance), "endorse", {"sign": "Bot signs"})
    assert isinstance(got, Refused)
    assert got.refusal.kind is RefusalKind.MACHINE_DECIDES_PERSON
    assert held(s, instance) == before


def test_R12_a_pairing_with_no_marks_has_no_flags_and_forces_nothing():
    s, instance = started(marks=False)
    session = s.session(BOT, instance)
    assert flags.listed(session).flags == ()
    presented = promote.deliverable(session).records
    assert {p.name for p in presented} == set(held(s, instance)[1].records)  # nothing kept out
    assert all(p.current for p in presented)
    got = flags.signoff(s.session(ANA, instance), "endorse", {"sign": "Ana signs"}, [])
    assert isinstance(got, flags.Signed) and got.batch == ()


def test_R3_a_sign_off_writes_only_through_the_step(monkeypatch):
    s, instance = started()
    calls, original = [], MemoryView.replace

    def replace(view, *args):
        calls.append(sys._getframe(1).f_code)
        return original(view, *args)

    monkeypatch.setattr(MemoryView, "replace", replace)
    flags.listed(s.session(BOT, instance))
    promote.deliverable(s.session(BOT, instance))
    assert calls == []  # reads write nothing
    flags.signoff(s.session(ANA, instance), "endorse", {"sign": "Ana signs"})
    assert calls == [Step.land.__code__]
    assert isinstance(ops.trajectory(s.session(ANA, instance)), ops.TrajectoryRead)

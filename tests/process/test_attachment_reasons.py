"""The assembly reasons for attachments (AX-21) and the signature half of RR-8 (AX-2): RR-8 (BI-9), RR-76
(BI-79), RR-77 (BI-80), and the closed set of a requirement (RR-25), each with its broken instance.

Each test asserts that the reason named is the only one raised and that it has the three parts, in order
(`rejected_only` of the assembly tests), on the neutral instances of `docs/contracts/assembly-checks.md`
(roles R1 and M1, actions a1 and a2).
"""

from test_assembly_process import (
    GOOD,
    READERS,
    broken,
    check_process,
    codes,
    rejected_only,
    replace_at,
)

from byoo.process import ACTOR_ATTACHMENT, Action, Attachment, Attribution, Effect

SIGN = Attachment("n2", Attribution.REQUIRED, lands=True, person_only=True, attests=True)


def with_action(*actions: Action, **over):
    return broken(actions=(*GOOD.actions, *actions), **over)


# ---- RR-8, the signature half ----


def test_rr8_signature_required_and_machine_decider():
    """BI-9: a stage move whose action declares an attestation, whose only decider is the machine M1.

    The attestation is declared person-only, so RR-77 is not raised. In GOOD the move B to A (t2) is decided by M1.
    """
    got = rejected_only("RR-8", with_action(Action("a4", Effect.STAGE, attachments=(SIGN,))))
    assert len(got) == 1
    assert "t2" in got[0].where and "n2" in got[0].found and "a4" in got[0].found


def test_rr8_a_signed_status_change_with_a_machine_decider():
    """The same for a status change: its action's effect is a status."""
    acts = Action("a5", Effect.STATUS, writes=("T1",), attachments=(SIGN,))
    changes = replace_at(GOOD.status_changes, 1, decider="M1")
    got = rejected_only("RR-8", with_action(acts, status_changes=changes))
    assert [r.where.rsplit(", ", 1)[1] for r in got] == ["status change c2"]


def test_rr8_a_person_among_the_deciders_is_enough():
    """A decider of any role includes a person; a person decider is accepted."""
    moves = replace_at(GOOD.transitions, 2, decider="R1")
    assert (
        check_process(
            with_action(Action("a4", Effect.STAGE, attachments=(SIGN,)), transitions=moves), ("r1",)
        )
        == ()
    )
    moves = replace_at(GOOD.transitions, 2, decider="*")
    assert (
        codes(with_action(Action("a4", Effect.STAGE, attachments=(SIGN,)), transitions=moves)) == []
    )


def test_rr8_only_a_move_of_the_action_s_effect_is_read():
    """An attestation on an action that makes no move (a record write) does not constrain the deciders."""
    assert (
        codes(with_action(Action("a4", Effect.RECORD, writes=("T1",), attachments=(SIGN,)))) == []
    )


def test_rr8_an_optional_attestation_is_still_an_attestation():
    """The reason reads the declaration of kind attestation, whatever its requirement."""
    optional = Attachment("n2", Attribution.OPTIONAL, person_only=True, attests=True)
    assert codes(with_action(Action("a4", Effect.STAGE, attachments=(optional,)))) == ["RR-8"]


# ---- RR-76 ----


def test_rr76_an_attachment_named_twice_on_one_action():
    """BI-79: action a1 declares n1 required and a second attachment also named n1, optional."""
    twice = (Attachment("n1", Attribution.REQUIRED), Attachment("n1", Attribution.OPTIONAL))
    got = rejected_only("RR-76", broken(actions=replace_at(GOOD.actions, 0, attachments=twice)))
    assert len(got) == 1 and "n1" in got[0].found and "action a1, attachment n1" in got[0].where


def test_rr76_the_same_name_on_two_actions_is_not_a_repeat():
    """BI-79: names are per action."""
    one = (Attachment("n1", Attribution.REQUIRED),)
    acts = replace_at(replace_at(GOOD.actions, 0, attachments=one), 1, attachments=one)
    assert check_process(broken(actions=acts), READERS) == ()


def test_rr76_each_repeat_is_reported():
    three = tuple(Attachment("n1", Attribution.OPTIONAL) for _ in range(3))
    assert codes(broken(actions=replace_at(GOOD.actions, 0, attachments=three))) == ["RR-76"] * 2


def test_rr76_an_attachment_named_as_the_actor_collides_with_it():
    """The actor is the one attachment the base names (PC-32): another of its name is a repeat, whatever
    the action's attribution says."""
    clash = (Attachment(ACTOR_ATTACHMENT, Attribution.OPTIONAL),)
    for attribution in (Attribution.NONE, Attribution.REQUIRED):
        acts = replace_at(GOOD.actions, 0, attachments=clash, attribution=attribution)
        got = rejected_only("RR-76", broken(actions=acts))
        assert len(got) == 1 and "the actor's" in got[0].found


# ---- RR-77 ----


def test_rr77_an_attestation_that_a_machine_may_supply():
    """BI-80: action a1 makes a move decided by the person R1 and declares n2 of kind attestation, stated as
    one the machine M1 may supply (not person-only). RR-8 is not raised: the decider is a person."""
    open_att = Attachment("n2", Attribution.REQUIRED, person_only=False, attests=True)
    moves = replace_at(GOOD.transitions, 2, decider="R1")
    over = with_action(Action("a4", Effect.STAGE, attachments=(open_att,)), transitions=moves)
    got = rejected_only("RR-77", over)
    assert len(got) == 1 and "n2" in got[0].found and "action a4, attachment n2" in got[0].where


def test_rr77_person_only_non_attestations_and_attestations_are_accepted():
    plain = Attachment("n3", Attribution.OPTIONAL, person_only=False)
    person = Attachment("n4", Attribution.OPTIONAL, person_only=True)
    acts = replace_at(GOOD.actions, 0, attachments=(plain, person, SIGN))
    assert check_process(broken(actions=acts), READERS) == ()


# ---- RR-25 (the requirement of an attachment is in the closed set of attribution) ----


def test_rr25_an_attachment_requirement_outside_its_closed_set():
    bad = (Attachment("n1", "maybe"), Attachment("n2", None))
    got = rejected_only("RR-25", broken(actions=replace_at(GOOD.actions, 0, attachments=bad)))
    assert len(got) == 2


# ---- AX-21 as a whole ----


def test_ax21_every_reason_is_reported_not_the_first():
    clash = Attachment(ACTOR_ATTACHMENT, Attribution.OPTIONAL)
    open_att = Attachment("n2", Attribution.REQUIRED, attests=True)
    twice = (Attachment("n1"), Attachment("n1"), clash, open_att)
    acts = replace_at(GOOD.actions, 0, attachments=twice, trial_default=True)
    assert sorted(codes(broken(actions=acts))) == ["RR-23", "RR-76", "RR-76", "RR-77"]


def test_ax21_a_declaration_with_no_attachment_is_unchanged():
    """Every action of GOOD declares none, and is accepted: the existing declarations mean what they meant."""
    assert all(a.attachments == () for a in GOOD.actions)
    assert check_process(GOOD, ("r1", "r2")) == ()

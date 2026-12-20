"""The stage engine (PC-7 to PC-12, PC-21, PC-25; C-3, C-5, C-9) on a pairing of the test's own.

The engine reads and moves the stage through the port, moves only by a listed transition, refuses
any other move with a typed refusal that names the move, enforces or only records the decider, and
never lets a detect predicate move state.
"""

import pytest

from byoo.process import (
    ANY,
    Advice,
    DetectRegistry,
    Direction,
    InMemoryPort,
    Moved,
    PredicateKind,
    ProcessOntology,
    Refusal,
    RefusalKind,
    Role,
    RoleKind,
    StageEngine,
    Transition,
)
from byoo.process.stage import MoveCause

NONE = "nowhere"


def pairing(extra: tuple[Transition, ...] = ()) -> ProcessOntology:
    return ProcessOntology(
        roles=(
            Role("boss", RoleKind.PERSON),
            Role("worker", RoleKind.PERSON),
            Role("bot", RoleKind.MACHINE),
        ),
        unrecorded=NONE,
        stages=("a", "b", "c"),
        transitions=(
            Transition("T0", NONE, ANY, PredicateKind.PERSON, "boss", Direction.START, "boss says"),
            Transition("T1", "a", "b", PredicateKind.DETECT, "worker", Direction.FORWARD, "ready"),
            Transition("T2", "b", "a", PredicateKind.PERSON, "boss", Direction.BACKWARD, "again"),
            Transition("T3", "b", "c", PredicateKind.PERSON, "bot", Direction.FORWARD, "bot says"),
            *extra,
        ),
    )


class SpyPort(InMemoryPort):
    """An in-memory port that counts writes."""

    writes: int = 0

    def write_stage(self, stage: str) -> None:
        self.writes += 1
        super().write_stage(stage)


def engine(stage="a", role="", enforce=False, holds=True, ontology=None):
    port = SpyPort(stage=stage, role=role)
    registry = DetectRegistry({"ready": lambda subject: Advice(holds, f"subject {subject}")})
    return StageEngine(ontology or pairing(), port, registry, enforce_deciders=enforce), port


def test_pc7_reads_the_stage_through_the_port_and_the_unrecorded_stage():
    """PC-7: the engine reads the stage from the port; the unrecorded stage is a pseudo-stage."""
    eng, port = engine(stage=NONE)
    assert eng.current() == NONE
    port.stage = "b"
    assert eng.current() == "b"


def test_pc8_exits_are_the_listed_transitions_from_a_stage():
    eng, _ = engine()
    assert [t.id for t in eng.exits("b")] == ["T2", "T3"]
    assert [t.id for t in eng.exits()] == ["T1"]  # from the current stage
    assert eng.exits("c") == ()


def test_pc8_a_listed_move_is_made_through_the_port():
    eng, port = engine(stage="b")
    done = eng.move("a")
    assert isinstance(done, Moved)
    assert (done.transition.id, done.from_, done.to) == ("T2", "b", "a")
    assert port.stage == "a" and port.writes == 1


def test_pc8_start_transition_may_name_any_stage():
    """The unrecorded stage leaves by a transition whose target is the wildcard."""
    eng, port = engine(stage=NONE)
    done = eng.move("c")
    assert isinstance(done, Moved) and done.transition.id == "T0" and port.stage == "c"


@pytest.mark.parametrize(
    ("frm", "to", "cause"),
    [
        ("a", "c", MoveCause.NO_TRANSITION),
        ("a", "a", MoveCause.ALREADY_THERE),
        ("a", "zzz", MoveCause.NOT_A_STAGE),
        (NONE, NONE, MoveCause.NOT_A_STAGE),
    ],
)
def test_pc8_any_other_move_is_refused_naming_the_move_and_writes_nothing(frm, to, cause):
    eng, port = engine(stage=frm)
    refusal = eng.move(to)
    assert isinstance(refusal, Refusal)
    assert refusal.kind is RefusalKind.UNDECLARED_MOVE and refusal.cause is cause
    assert to in refusal.found and frm in refusal.where
    assert port.stage == frm and port.writes == 0


def test_pc25_the_refusal_kinds_are_a_closed_set_of_nine():
    assert len(list(RefusalKind)) == 9


def test_pc12_decider_enforced_when_declared():
    """A move by another role is refused when enforcement is declared."""
    eng, port = engine(stage="b", role="worker", enforce=True)
    refusal = eng.move("a")  # T2 is decided by boss
    assert isinstance(refusal, Refusal) and refusal.kind is RefusalKind.DECIDER_NOT_ALLOWED
    assert "worker" in refusal.found and "boss" in refusal.required
    assert port.stage == "b" and port.writes == 0
    port.role = "boss"
    done = eng.move("a")
    assert isinstance(done, Moved) and done.decider_checked and done.decider == "boss"


def test_pc12_decider_only_recorded_as_claimed_when_not_enforced():
    eng, port = engine(stage="b", role="worker", enforce=False)
    done = eng.move("a")
    assert isinstance(done, Moved)
    assert done.decider == "boss" and done.decider_checked is False and port.stage == "a"


def test_pc12_explicit_role_overrides_the_port_identity():
    eng, _ = engine(stage="b", role="worker", enforce=True)
    assert isinstance(eng.move("a", role="boss"), Moved)


def test_pc10_pc21_a_machine_role_never_satisfies_a_person_predicate():
    """Even with enforcement off, a machine role cannot decide a person predicate."""
    for enforce in (True, False):
        eng, port = engine(stage="b", role="bot", enforce=enforce)
        refusal = eng.move("c")
        assert isinstance(refusal, Refusal)
        assert refusal.kind is RefusalKind.MACHINE_DECIDES_PERSON
        assert port.stage == "b" and port.writes == 0


def test_pc10_a_person_predicate_with_only_a_machine_decider_cannot_be_satisfied():
    """T3's decider is the machine role: no person can satisfy it either, when enforced."""
    eng, _ = engine(stage="b", role="boss", enforce=True)
    refusal = eng.move("c")
    assert isinstance(refusal, Refusal) and refusal.kind is RefusalKind.DECIDER_NOT_ALLOWED


def test_pc9_a_failed_detect_advises_and_does_not_stop_the_move():
    eng, port = engine(stage="a", holds=False)
    done = eng.move("b", subject="s")
    assert isinstance(done, Moved)
    assert done.advice == Advice(False, "subject s") and port.stage == "b"


def test_pc9_a_holding_detect_is_reported_and_the_move_is_not_made():
    """C-9: detect never moves state. Evaluating the advice writes nothing to the port."""
    eng, port = engine(stage="a", holds=True)
    t = eng.exits()[0]
    assert eng.advise(t, "s") == Advice(True, "subject s")
    assert port.writes == 0 and port.stage == "a"


def test_pc9_a_person_predicate_has_no_advice():
    eng, _ = engine(stage="b")
    assert eng.advise(eng.exits()[0], None) is None


def test_pc9_every_read_path_leaves_the_state_untouched():
    """C-9, R-13: reading, exits, advice, a refused move and a plan write nothing."""
    eng, port = engine(stage="a", holds=True)
    eng.current()
    eng.exits()
    eng.advise(eng.exits()[0], "s")
    eng.resolve_move("b")
    eng.resolve_move("c")
    eng.move("c")
    assert port.writes == 0 and port.stage == "a"


def test_pc11_registry_dispatches_by_name_and_knows_its_names():
    reg = DetectRegistry({"x": lambda s: Advice(True, str(s))})
    reg.register("y", lambda s: Advice(False, "no"))
    assert reg.names() == ("x", "y") and "x" in reg and "z" not in reg
    assert reg.evaluate("x", 5) == (True, "5")
    with pytest.raises(KeyError):
        reg.evaluate("z", 1)


def test_pc11_registry_rejects_a_repeated_name():
    reg = DetectRegistry({"x": lambda s: Advice(True, "")})
    with pytest.raises(ValueError, match="x"):
        reg.register("x", lambda s: Advice(True, ""))


def test_c5_a_pairing_with_no_stage_and_no_transition_is_well_formed():
    eng = StageEngine(ProcessOntology(), InMemoryPort(stage=""))
    assert eng.exits() == () and eng.current() == ""
    refusal = eng.move("a")
    assert isinstance(refusal, Refusal) and refusal.cause is MoveCause.NOT_A_STAGE


def test_c5_a_pairing_with_one_stage_and_no_transition():
    onto = ProcessOntology(stages=("only",))
    eng = StageEngine(onto, InMemoryPort(stage="only"))
    assert eng.exits() == ()
    refusal = eng.move("only")
    assert isinstance(refusal, Refusal) and refusal.cause is MoveCause.ALREADY_THERE


def test_a_detect_without_a_registry_is_a_lookup_error_not_a_silent_pass():
    eng = StageEngine(pairing(), InMemoryPort(stage="a"))
    with pytest.raises(KeyError):
        eng.advise(eng.exits()[0], None)

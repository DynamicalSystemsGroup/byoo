"""Every text of the process package that echoes a name or a value is shown through `byoo.shown`: whatever name a
declaration, an action, a stage, a status, a role, an attachment or a record type holds, the refusal, the finding
(`Rejection`), the reason (`Admission.reason`) or the exception message is at most the documented bound
(`TEXT_BOUND` characters in each part), is one printable line (no newline, escape, bidirectional control or lone
surrogate is written raw), and holds the name as the formatter shows it (`shown_name`, or `shown_repr` where a text
was shown with `!r`: escaped, its first 1000 characters and its length when longer). A list of names in a text lists
at most `LISTED` of them and counts the rest.

SN-22 (the process side): an unknown action, stage, status, role, attachment or record type holding a newline, an
escape, a NUL, a bidirectional control, a lone surrogate, an astral character or 10^6 characters is one printable
escaped line within the bound, in the `Refusal` and in every exception message, through the real entry points of
the package: `Admissibility.check`, `Permissions.check` and `require_actor`, `check_attachments`, `check_writes`
and `check_trial_supported`, `StageEngine`, `StatusGate`, the registries and `check_process` and `assemble`.

Each echo site runs two names: one text holding a newline, an escape, a NUL, a right-to-left override,
bidirectional controls, a C1 control, a line separator, a lone surrogate and an astral character, then 10^6
characters (`hostile.combined`); and an astral character alone, which is printable and shown unchanged. The full set
of hostile texts runs once at the formatter (tests/shown/test_shown_echo_differential.py), and each site that shows
the name is checked to hand it to the formatter (`hostile.formatter_spy`). `member_of` reads a value through the
enumeration's own table of values.
"""

from __future__ import annotations

import importlib
import unicodedata

import pytest
from child import run_child
from engine_kit_a14e import routed
from support import budgets, hostile

from byoo.process import (
    Action,
    Admissibility,
    AdmissibilityEntry,
    Admission,
    AssemblyError,
    Attachment,
    Attribution,
    DetectRegistry,
    Direction,
    Effect,
    Exemption,
    GuardRegistry,
    GuardVerdict,
    InMemoryPort,
    PermissionRule,
    Permissions,
    PredicateKind,
    ProcessOntology,
    Refusal,
    Rejection,
    Role,
    RoleKind,
    StageEngine,
    StatusChange,
    StatusGate,
    StatusScheme,
    Transition,
    assemble,
    check_attachments,
    check_process,
    check_trial_supported,
    check_writes,
)
from byoo.process.assembly import member_of
from byoo.shown import NAME_SHOWN, TEXT_BOUND, shown_name, shown_repr

NAMES = {"combined": hostile.combined(), "astral": hostile.HOSTILE_TEXTS["astral"]}
"""The names each site runs (see the docstring)."""
BIDI = set("\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")
LISTED = 50

PERSON, MACHINE = RoleKind.PERSON, RoleKind.MACHINE


def printable_line(text: str) -> bool:
    return not any(
        unicodedata.category(ch) in ("Cc", "Cs", "Zl", "Zp") or ch in BIDI for ch in text
    )


def written(text: str) -> str:
    """`text` as the formatter writes it: each character `str.isprintable` rejects as `ascii` writes it."""
    return "".join(c if c.isprintable() else ascii(c)[1:-1] for c in text)


def hold(texts, name, *, shown: bool = True, whole: bool = True) -> None:
    """Each text is at most the bound and one printable line; unless `shown` is off, one of them holds the name
    as the formatter shows it; unless `whole` is off, no text holds more of a name than a name shows (a text
    that holds the name inside a container, or as a part cut at the bound, is judged by the bound alone)."""
    texts = list(texts)
    assert texts
    for t in texts:
        assert isinstance(t, str)
        assert len(t) <= TEXT_BOUND, len(t)
        assert printable_line(t), repr(t[:80])
    more = (
        written(name[: NAME_SHOWN + 1])[: NAME_SHOWN + 1] if whole and isinstance(name, str) else ""
    )
    if len(more) > NAME_SHOWN:
        # no echo of a name holds more of it, as the formatter writes it, than a name shows: the bound of a text
        # is not what cuts it
        assert all(more not in t for t in texts), [t[:80] for t in texts]
    if shown:
        forms = (shown_name(name), shown_repr(name))
        assert any(form in t for t in texts for form in forms), [t[:200] for t in texts]


def caught(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except Exception as err:  # noqa: BLE001 (the test reads what was raised)
        return err


def parts(got) -> list[str]:
    """The texts of a refusal, or the message of an exception (a `KeyError`'s is its argument)."""
    if isinstance(got, Refusal):
        return [got.found, got.where, got.required, *([got.cause] if got.cause else [])]
    assert isinstance(got, Exception), repr(got)[:200]
    return [str(got.args[0]) if isinstance(got, KeyError) and got.args else str(got)]


class RaisingRepr:
    """A name that is no text, whose `repr`, `str` and `format` raise."""

    def __repr__(self):
        raise RuntimeError("a hostile __repr__ ran")

    __str__ = __repr__
    __format__ = lambda self, spec: self.__repr__()


# ---- the ontologies -----------------------------------------------------------------------------------------


def transition(
    id="t9",
    from_="s1",
    to="s2",
    trigger=PredicateKind.PERSON,
    decider="keeper",
    direction=Direction.FORWARD,
    predicate="say on",
):
    return Transition(id, from_, to, trigger, decider, direction, predicate)


BASE_TRANSITIONS = (
    Transition("t0", "none", "s1", PredicateKind.PERSON, "keeper", Direction.START, "say go"),
    Transition("t1", "s1", "s2", PredicateKind.PERSON, "keeper", Direction.FORWARD, "say on"),
)
BASE_ROLES = (Role("keeper", PERSON), Role("bot", MACHINE))
BASE_SCHEMES = (StatusScheme(("doc",), ("draft", "final"), "draft"),)
BASE_CHANGES = (StatusChange("c1", "draft", "final", "keeper"),)
BASE_ACTIONS = (Action("edit", Effect.RECORD, writes=("doc",)),)

BASE = {
    "roles": BASE_ROLES,
    "unrecorded": "none",
    "stages": ("s1", "s2"),
    "transitions": BASE_TRANSITIONS,
    "status_schemes": BASE_SCHEMES,
    "status_changes": BASE_CHANGES,
    "actions": BASE_ACTIONS,
    "admissibility": (AdmissibilityEntry("edit"),),
}


def make(**over) -> ProcessOntology:
    return ProcessOntology(**{**BASE, **over})


def test_the_base_ontology_is_accepted():
    assert check_process(make(), ()) == ()


# ---- assembly: the findings and the message of an assembly error -----------------------------------------


def att(name, **kw):
    return Attachment(name, **kw)


def stage_move(action_name, attachment_name):
    return {
        "roles": (*BASE_ROLES, Role("sig-bot", MACHINE)),
        "actions": (
            *BASE_ACTIONS,
            Action(
                action_name,
                Effect.STAGE,
                writes=("doc",),
                attachments=(att(attachment_name, person_only=True, attests=True),),
            ),
        ),
        "transitions": (
            *BASE_TRANSITIONS,
            transition(id="t8", trigger=PredicateKind.DETECT, decider="sig-bot", predicate="rd"),
        ),
    }


def status_move(action_name, attachment_name):
    return {
        "roles": (*BASE_ROLES, Role("sig-bot", MACHINE)),
        "actions": (
            *BASE_ACTIONS,
            Action(
                action_name,
                Effect.STATUS,
                writes=("doc",),
                attachments=(att(attachment_name, person_only=True, attests=True),),
            ),
        ),
        "status_changes": (*BASE_CHANGES, StatusChange("c8", "draft", "final", "sig-bot")),
    }


def with_action(**kw):
    """The base ontology and one more action; `kw` are the arguments of `Action` after its name."""
    return lambda n: {"actions": (*BASE_ACTIONS, Action(n, **kw))}


# the sites of check 1 that echo a name: (reason id, the declarations that carry the name `n`)
ASSEMBLY_SITES = {
    "RR-1 from stage": (
        "RR-1",
        lambda n: {"transitions": (*BASE_TRANSITIONS, transition(from_=n))},
    ),
    "RR-1 to stage": ("RR-1", lambda n: {"transitions": (*BASE_TRANSITIONS, transition(to=n))}),
    "RR-2 transition id": (
        "RR-2",
        lambda n: {"transitions": (*BASE_TRANSITIONS, transition(id=n), transition(id=n))},
    ),
    "RR-5 kind": ("RR-5", lambda n: {"transitions": (*BASE_TRANSITIONS, transition(trigger=n))}),
    "RR-5 direction": (
        "RR-5",
        lambda n: {"transitions": (*BASE_TRANSITIONS, transition(direction=n))},
    ),
    "RR-6 decider": ("RR-6", lambda n: {"transitions": (*BASE_TRANSITIONS, transition(decider=n))}),
    "RR-7 no decider": (
        "RR-7",
        lambda n: {"transitions": (*BASE_TRANSITIONS, transition(id=n, decider=""))},
    ),
    "RR-8 person predicate of a machine": (
        "RR-8",
        lambda n: {
            "roles": (*BASE_ROLES, Role(n, MACHINE)),
            "transitions": (*BASE_TRANSITIONS, transition(decider=n)),
        },
    ),
    "RR-8 stage move, the action": ("RR-8", lambda n: stage_move(n, "att")),
    "RR-8 stage move, the attachment": ("RR-8", lambda n: stage_move("act", n)),
    "RR-8 status change, the action": ("RR-8", lambda n: status_move(n, "att")),
    "RR-8 status change, the attachment": ("RR-8", lambda n: status_move("act", n)),
    "RR-10 reader": (
        "RR-10",
        lambda n: {
            "transitions": (
                *BASE_TRANSITIONS,
                transition(trigger=PredicateKind.DETECT, decider="bot", predicate=n),
            )
        },
    ),
    "RR-3 stage no transition enters": ("RR-3", lambda n: {"stages": ("s1", "s2", n)}),
    "RR-2 status change id": (
        "RR-2",
        lambda n: {
            "status_changes": (
                *BASE_CHANGES,
                StatusChange(n, "draft", "final", "keeper"),
                StatusChange(n, "draft", "final", "keeper"),
            )
        },
    ),
    "RR-9 role name": ("RR-9", lambda n: {"roles": (*BASE_ROLES, Role(n, "weird"))}),  # type: ignore[arg-type]
    "RR-9 role kind": ("RR-9", lambda n: {"roles": (*BASE_ROLES, Role("odd", n))}),  # type: ignore[arg-type]
    "RR-16 type with no status set": (
        "RR-16",
        lambda n: {"status_schemes": (*BASE_SCHEMES, StatusScheme((n,), (), "x"))},
    ),
    "RR-16 set for no type": (
        "RR-16",
        lambda n: {"status_schemes": (*BASE_SCHEMES, StatusScheme((), (n,), n))},
    ),
    "RR-90 names of one type": (
        "RR-90",
        lambda n: {
            "status_schemes": (
                StatusScheme((n,), ("a",), "a", status_field="f1"),
                StatusScheme((n,), ("a",), "a", status_field="f2"),
            )
        },
    ),
    "RR-12 no order": (
        "RR-12",
        lambda n: {
            "status_schemes": (
                *BASE_SCHEMES,
                StatusScheme(("t2",), frozenset({n, "x"}), "x"),  # type: ignore[arg-type]
            )
        },
    ),
    "RR-14 repeated": (
        "RR-14",
        lambda n: {"status_schemes": (*BASE_SCHEMES, StatusScheme(("t2",), ("a", n, n), "a"))},
    ),
    "RR-13 least": (
        "RR-13",
        lambda n: {
            "status_schemes": (
                *BASE_SCHEMES,
                StatusScheme(("t2",), ("a", "b"), "a", declared_least=n),
            )
        },
    ),
    "RR-15 initial": (
        "RR-15",
        lambda n: {"status_schemes": (*BASE_SCHEMES, StatusScheme(("t2",), ("a", "b"), n))},
    ),
    "RR-17 status of a change": (
        "RR-17",
        lambda n: {"status_changes": (*BASE_CHANGES, StatusChange("c9", n, "final", "keeper"))},
    ),
    "RR-18 admissibility action": (
        "RR-18",
        lambda n: {"admissibility": (AdmissibilityEntry("edit"), AdmissibilityEntry(n))},
    ),
    "RR-19 admissibility status": (
        "RR-19",
        lambda n: {
            "admissibility": (AdmissibilityEntry("edit"), AdmissibilityEntry("edit", status=n))
        },
    ),
    "RR-20 admissibility stage": (
        "RR-20",
        lambda n: {
            "admissibility": (AdmissibilityEntry("edit"), AdmissibilityEntry("edit", stage=n))
        },
    ),
    "RR-21 exemption action": ("RR-21", lambda n: {"exemptions": (Exemption(n, "draft"),)}),
    "RR-21 exemption status": ("RR-21", lambda n: {"exemptions": (Exemption("edit", n),)}),
    "RR-84 no type written": ("RR-84", with_action(effect=Effect.RECORD)),
    "RR-22 always admissible": (
        "RR-22",
        lambda n: {"always_admissible": frozenset({n})},
    ),
    "RR-24 permission role": (
        "RR-24",
        lambda n: {"permissions": (PermissionRule(n, "edit"),)},
    ),
    "RR-24 permission action": (
        "RR-24",
        lambda n: {"permissions": (PermissionRule("keeper", n),)},
    ),
    "RR-24 permission stage": (
        "RR-24",
        lambda n: {"permissions": (PermissionRule("keeper", "edit", stage=n),)},
    ),
    "RR-24 permission status": (
        "RR-24",
        lambda n: {"permissions": (PermissionRule("keeper", "edit", status=n),)},
    ),
    "RR-24 permission status left": (
        "RR-24",
        lambda n: {"permissions": (PermissionRule("keeper", "edit", from_status=n),)},
    ),
    "RR-25 enforcement": (
        "RR-25",
        lambda n: {"permissions": (PermissionRule("keeper", "edit", enforcement=n),)},  # type: ignore[arg-type]
    ),
    "RR-25 attribution, the value": (
        "RR-25",
        lambda n: {"actions": (*BASE_ACTIONS, Action("a9", Effect.READ, attribution=n))},  # type: ignore[arg-type]
    ),
    "RR-25 attribution, the action": (
        "RR-25",
        lambda n: {"actions": (*BASE_ACTIONS, Action(n, Effect.READ, attribution="weird"))},  # type: ignore[arg-type]
    ),
    "RR-25 requirement, the value": (
        "RR-25",
        lambda n: {
            "actions": (
                *BASE_ACTIONS,
                Action("a9", Effect.READ, attachments=(att("x", requirement=n),)),  # type: ignore[arg-type]
            )
        },
    ),
    "RR-25 requirement, the attachment": (
        "RR-25",
        lambda n: {
            "actions": (
                *BASE_ACTIONS,
                Action("a9", Effect.READ, attachments=(att(n, requirement="weird"),)),  # type: ignore[arg-type]
            )
        },
    ),
    "RR-23 trial by default": ("RR-23", with_action(effect=Effect.READ, trial_default=True)),
    "RR-76 attachment again": (
        "RR-76",
        lambda n: {
            "actions": (*BASE_ACTIONS, Action("a9", Effect.READ, attachments=(att(n), att(n))))
        },
    ),
    "RR-77 attestation": (
        "RR-77",
        lambda n: {
            "actions": (
                *BASE_ACTIONS,
                Action("a9", Effect.READ, attachments=(att(n, attests=True, person_only=False),)),
            )
        },
    ),
}


def lines_of(message: str) -> list[str]:
    return message.split("\n")


@pytest.mark.parametrize("name", NAMES.values(), ids=NAMES)
@pytest.mark.parametrize("site", ASSEMBLY_SITES)
def test_a_finding_of_check_1_is_shown_as_one_bounded_printable_line(site, name):
    code, declared = ASSEMBLY_SITES[site]
    found = check_process(make(**declared(name)), ("rd",))
    ours = [r for r in found if r.id == code]
    assert ours, [r.id for r in found]
    for r in found:
        hold([r.id, r.found, r.where, r.required], name, shown=False)
    hold([t for r in ours for t in (r.found, r.where, r.required)], name)


@pytest.mark.parametrize("name", NAMES.values(), ids=NAMES)
@pytest.mark.parametrize("site", ASSEMBLY_SITES)
def test_the_message_of_an_assembly_error_is_bounded_and_its_lines_are_printable(site, name):
    code, declared = ASSEMBLY_SITES[site]
    err = caught(assemble, make(**declared(name)), ("rd",))
    assert isinstance(err, AssemblyError), repr(err)[:200]
    message = str(err)
    assert len(message) <= TEXT_BOUND, len(message)
    assert all(printable_line(line) for line in lines_of(message))
    assert code in message
    assert any(r.id == code for r in err.rejections)


ROUTED = NAMES["combined"]
"""The name the routing checks run: while `hostile.formatter_spy` is on, each text the formatter returns begins with
`hostile.TAG`, so a place that holds the name in another form shows a site that wrote it by code of its own."""


def through_formatter(places, name=ROUTED) -> bool:
    """No place holds `name` in a form the formatter did not return (`hostile.bypassed`), and one place shows it
    as the formatter returned it (`hostile.shown_through_formatter`)."""
    places = list(places)
    assert [ascii(p[:300]) for p in places if hostile.bypassed(p, name)] == []
    return any(hostile.shown_through_formatter(p, name) for p in places)


@pytest.mark.parametrize("site", ASSEMBLY_SITES)
def test_a_finding_of_check_1_and_the_message_hand_the_name_to_the_formatter(site, monkeypatch):
    """The parts of the site's finding hold the name only as the formatter returned it, and one part shows it; no
    line of the assembly error's message holds it in another form (the spy marks a finding's id too: the formatter
    shows it)."""
    code, declared = ASSEMBLY_SITES[site]
    hostile.formatter_spy(monkeypatch)
    onto = make(**declared(ROUTED))
    ours = [r for r in check_process(onto, ("rd",)) if str.replace(r.id, hostile.TAG, "") == code]
    assert ours, site
    assert through_formatter(t for r in ours for t in (r.found, r.where, r.required)), site
    err = caught(assemble, onto, ("rd",))
    assert isinstance(err, AssemblyError), repr(err)[:200]
    lines = lines_of(str(err))
    assert [ascii(line[:300]) for line in lines if hostile.bypassed(line, ROUTED)] == [], site


def test_an_assembly_error_holds_every_reason_and_cuts_its_message_at_the_bound_of_a_text():
    ids = tuple(transition(id=f"t{i:03d}") for i in range(300))
    ids += tuple(transition(id=f"t{i:03d}") for i in range(300))
    err = caught(assemble, make(transitions=(*BASE_TRANSITIONS, *ids)), ())
    assert isinstance(err, AssemblyError), repr(err)[:200]
    assert len(err.rejections) >= 300
    message = str(err)
    assert len(message) <= TEXT_BOUND, len(message)
    assert all(printable_line(line) for line in lines_of(message))
    assert message.startswith(str(err.rejections[0])), message[:200]
    kept = len(lines_of(message)) - 1
    assert 1 <= kept < len(err.rejections)
    assert lines_of(message)[-1] == f"and {len(err.rejections) - kept} more", message[-80:]


def test_the_message_of_an_assembly_error_keeps_whole_lines_up_to_the_bound_and_counts_the_rest():
    base = len(str(Rejection("RR-1", "", "w", "r")))
    rejections = tuple(Rejection("RR-1", "f" * (129 - base), "w", "r") for _ in range(40))
    assert all(len(str(r)) == 129 for r in rejections)
    message = str(AssemblyError(rejections))
    assert lines_of(message) == [str(rejections[0])] * 30 + ["and 10 more"]
    assert len(message) <= TEXT_BOUND


def test_the_message_of_an_assembly_error_within_the_bound_is_its_reasons_and_notes_as_before():
    rejections = (Rejection("RR-1", "f1", "w1", "r1"), Rejection("RR-2", "f2", "w2", "r2"))
    err = AssemblyError(rejections, ("a note",))
    assert (
        str(err)
        == "RR-1: found f1; at w1; required r1.\nRR-2: found f2; at w2; required r2.\na note"
    )
    assert err.rejections is rejections and err.notes == ("a note",)


# ---- a finding is bounded where it is built --------------------------------------------------------------


@pytest.mark.parametrize("name", NAMES.values(), ids=NAMES)
@pytest.mark.parametrize("part", ["id", "found", "where", "required"])
def test_a_rejection_built_from_a_hostile_text_is_bounded_and_one_printable_line(part, name):
    texts = {"id": "RR-1", "found": "f", "where": "w", "required": "r", part: name}
    r = Rejection(**texts)
    hold([r.id, r.found, r.where, r.required], name, shown=False, whole=False)
    assert len(str(r)) <= 4 * TEXT_BOUND + 60
    assert printable_line(str(r))


@pytest.mark.parametrize("part", ["id", "found", "where", "required"])
def test_a_rejection_hands_a_hostile_text_to_the_formatter(part, monkeypatch):
    hostile.formatter_spy(monkeypatch)
    r = Rejection(**{"id": "RR-1", "found": "f", "where": "w", "required": "r", part: ROUTED})
    assert through_formatter([getattr(r, part)]), part


def test_a_rejection_within_the_bound_is_the_text_it_was_built_from():
    r = Rejection("RR-1", "found", "where", "required")
    assert (r.id, r.found, r.where, r.required) == ("RR-1", "found", "where", "required")
    assert str(r) == "RR-1: found found; at where; required required."
    assert r == Rejection("RR-1", "found", "where", "required")


# ---- the reason of an admission ---------------------------------------------------------------------------


@pytest.mark.parametrize("name", NAMES.values(), ids=NAMES)
def test_the_reason_of_an_exemption_is_bounded_and_one_printable_line(name):
    onto = make(
        admissibility=(AdmissibilityEntry("edit", status="draft", admit=False, reason="no"),),
        exemptions=(Exemption("edit", "draft", reason=name),),
    )
    got = Admissibility(onto).check("edit", status="draft")
    assert isinstance(got, Admission) and got.status_kept, got
    hold([got.reason], name, shown=False, whole=False)


def test_the_reason_of_an_exemption_is_handed_to_the_formatter(monkeypatch):
    hostile.formatter_spy(monkeypatch)
    onto = make(
        admissibility=(AdmissibilityEntry("edit", status="draft", admit=False, reason="no"),),
        exemptions=(Exemption("edit", "draft", reason=ROUTED),),
    )
    got = Admissibility(onto).check("edit", status="draft")
    assert isinstance(got, Admission) and got.status_kept, got
    assert through_formatter([got.reason])


def test_the_reason_of_an_exemption_within_the_bound_is_the_text_declared():
    onto = make(
        admissibility=(AdmissibilityEntry("edit", status="draft", admit=False, reason="no"),),
        exemptions=(Exemption("edit", "draft", reason="a record may be touched"),),
    )
    got = Admissibility(onto).check("edit", status="draft")
    assert got == Admission(status_kept=True, reason="a record may be touched")
    assert Admission().reason == ""


# ---- the refusals and the messages of the entry points ---------------------------------------------------


def adm(onto):
    return Admissibility(onto)


def entry_for(stage=None, status=None, action="edit"):
    return {"admissibility": (AdmissibilityEntry(action, stage=stage, status=status),)}


def action_named(n, **kw):
    return {"actions": (Action(n, Effect.READ, **kw),)}


def rule_deny(role="keeper", action="edit", **kw):
    return PermissionRule(role, action, allow=False, reason="no", **kw)


def engine(onto, *, stage="s1", enforce=False):
    return StageEngine(onto, InMemoryPort(stage), enforce_deciders=enforce)


def gate(onto, **kw):
    return StatusGate(onto, **kw)


def guard_registry(name):
    return GuardRegistry({name: lambda subject: GuardVerdict(False, "f", "r")})


SITES = {
    # admissibility
    "admissibility, an action not declared": lambda n: adm(make()).check(n),
    "admissibility, the stage asked": lambda n: adm(make(**entry_for(stage="s1"))).check(
        "edit", stage=n
    ),
    "admissibility, the status asked": lambda n: adm(make(**entry_for(status="draft"))).check(
        "edit", status=n
    ),
    "admissibility, the action in the entry wanted": lambda n: adm(
        make(
            actions=(Action(n, Effect.READ),),
            admissibility=(AdmissibilityEntry(n, stage="s1"),),
        )
    ).check(n, stage="s2"),
    "admissibility, the unrecorded stage": lambda n: adm(
        make(unrecorded=n, **entry_for(stage="s1"))
    ).check("edit", stage=n),
    # permissions
    "permission, a deny rule, the role": lambda n: Permissions(
        make(permissions=(rule_deny("*"),))
    ).check(n, "edit"),
    "permission, a deny rule, the action": lambda n: Permissions(
        make(**action_named(n), permissions=(rule_deny("*", n),))
    ).check("keeper", n),
    "permission, a deny rule, the stage asked": lambda n: Permissions(
        make(permissions=(rule_deny(),))
    ).check("keeper", "edit", stage=n),
    "permission, a deny rule, the status asked": lambda n: Permissions(
        make(permissions=(rule_deny(),))
    ).check("keeper", "edit", status=n),
    "permission, a deny rule, the status left": lambda n: Permissions(
        make(permissions=(rule_deny(),))
    ).check("keeper", "edit", from_status=n),
    "permission, no rule allows, the role": lambda n: Permissions(
        make(permissions=(PermissionRule("keeper", "edit"),))
    ).check(n, "edit"),
    "permission, no rule allows, the action": lambda n: Permissions(
        make(**action_named(n), permissions=(PermissionRule("keeper", n),))
    ).check("other", n),
    "permission, no rule allows, the roles listed": lambda n: Permissions(
        make(permissions=(PermissionRule(n, "edit"),))
    ).check("keeper", "edit"),
    "permission, an actor is missing, the action": lambda n: Permissions(
        make(**action_named(n, attribution=Attribution.REQUIRED))
    ).require_actor(n, None),
    "permission, an actor of an action not declared": lambda n: Permissions(make()).require_actor(
        n, None
    ),
    # attachments
    "attachments, an action not declared": lambda n: check_attachments(make(), n, {}, "keeper"),
    "attachments, an attachment not declared": lambda n: check_attachments(
        make(), "edit", {n: 1}, "keeper"
    ),
    "attachments, an attachment not declared, the action": lambda n: check_attachments(
        make(**action_named(n)), n, {"x": 1}, "keeper"
    ),
    "attachments, an attachment not declared, those declared": lambda n: check_attachments(
        make(**action_named("e2", attachments=(att(n),))), "e2", {"x": 1}, "keeper"
    ),
    "attachments, declared as none, the attachment": lambda n: check_attachments(
        make(**action_named("e2", attachments=(att(n, requirement=Attribution.NONE),))),
        "e2",
        {n: 1},
        "keeper",
    ),
    "attachments, declared as none, the action": lambda n: check_attachments(
        make(**action_named(n, attachments=(att("x", requirement=Attribution.NONE),))),
        n,
        {"x": 1},
        "keeper",
    ),
    "attachments, an attestation of a machine, the attachment": lambda n: check_attachments(
        make(**action_named("e2", attachments=(att(n, person_only=True, attests=True),))),
        "e2",
        {n: 1},
        "bot",
    ),
    "attachments, an attestation of a machine, the role": lambda n: check_attachments(
        make(
            roles=(*BASE_ROLES, Role(n, MACHINE)),
            **action_named("e2", attachments=(att("sig", person_only=True, attests=True),)),
        ),
        "e2",
        {"sig": 1},
        n,
    ),
    "attachments, an attestation of a machine, the action": lambda n: check_attachments(
        make(**action_named(n, attachments=(att("sig", person_only=True, attests=True),))),
        n,
        {"sig": 1},
        "bot",
    ),
    "attachments, for a person only, the attachment": lambda n: check_attachments(
        make(**action_named("e2", attachments=(att(n, person_only=True),))), "e2", {n: 1}, "bot"
    ),
    "attachments, for a person only, the role": lambda n: check_attachments(
        make(**action_named("e2", attachments=(att("po", person_only=True),))),
        "e2",
        {"po": 1},
        n,
    ),
    "attachments, for a person only, the action": lambda n: check_attachments(
        make(**action_named(n, attachments=(att("po", person_only=True),))), n, {"po": 1}, "bot"
    ),
    "attachments, a required one is missing, the attachment": lambda n: check_attachments(
        make(**action_named("e2", attachments=(att(n),))), "e2", {}, "keeper"
    ),
    "attachments, a required one is missing, the action": lambda n: check_attachments(
        make(**action_named(n, attachments=(att("x"),))), n, {}, "keeper"
    ),
    "writes, a type not listed": lambda n: check_writes(make(), "edit", [n]),
    "writes, a type not listed, the action": lambda n: check_writes(
        make(actions=(Action(n, Effect.RECORD, writes=("doc",)),)), n, ["other"]
    ),
    "writes, a type not listed, those listed": lambda n: check_writes(
        make(actions=(Action("edit", Effect.RECORD, writes=(n,)),)), "edit", ["other"]
    ),
    "writes, an action not declared": lambda n: check_writes(make(), n, []),
    "trial, an action that does not support it": lambda n: check_trial_supported(
        make(**action_named(n)), n
    ),
    "trial, an action not declared": lambda n: check_trial_supported(make(), n),
    # the stage engine
    "stage, a stage not declared": lambda n: engine(make()).resolve_move(n),
    "stage, already there": lambda n: engine(make(stages=(n, "s2")), stage=n).resolve_move(n),
    "stage, no transition, the stage left": lambda n: engine(
        make(stages=(n, "s2"), transitions=()), stage=n
    ).resolve_move("s2"),
    "stage, no transition, the stage entered": lambda n: engine(
        make(stages=("s1", n), transitions=())
    ).resolve_move(n),
    "stage, the stages listed": lambda n: engine(make(stages=(n, "s1", "s2"))).resolve_move("zz"),
    "stage, a machine role decides a person predicate, the role": lambda n: engine(
        make(roles=(*BASE_ROLES, Role(n, MACHINE)))
    ).move("s2", role=n),
    "stage, a machine role decides a person predicate, the words": lambda n: engine(
        make(transitions=(transition(predicate=n),))
    ).move("s2", role="bot"),
    "stage, a machine role decides a person predicate, the move": lambda n: engine(
        make(transitions=(transition(id=n),))
    ).move("s2", role="bot"),
    "stage, a role that is not the decider, the role": lambda n: engine(make(), enforce=True).move(
        "s2", role=n
    ),
    "stage, a role that is not the decider, the decider": lambda n: engine(
        make(transitions=(transition(decider=n),)), enforce=True
    ).move("s2", role="keeper"),
    "stage, no reader registry": lambda n: engine(
        make(transitions=(transition(trigger=PredicateKind.DETECT, decider="bot", predicate=n),))
    ).move("s2", role="bot"),
    # the status gate
    "status, no change declared, the status left": lambda n: gate(make()).decide(
        "edit", n, "final", role="keeper"
    ),
    "status, no change declared, the status entered": lambda n: gate(make()).decide(
        "edit", "draft", n, role="keeper"
    ),
    "status, a role that is not the decider, the role": lambda n: gate(
        make(), enforce_deciders=True
    ).decide("edit", "draft", "final", role=n),
    "status, a role that is not the decider, the decider": lambda n: gate(
        make(status_changes=(StatusChange("c1", "draft", "final", n),)), enforce_deciders=True
    ).decide("edit", "draft", "final", role="keeper"),
    "status, a role that is not the decider, the change": lambda n: gate(
        make(status_changes=(StatusChange(n, "draft", "final", "bot"),)), enforce_deciders=True
    ).decide("edit", "draft", "final", role="keeper"),
    "status, no guard registry": lambda n: gate(
        make(status_changes=(StatusChange("c1", "draft", "final", "keeper", guard=n),))
    ).guard("draft", "final", None),
    "status, a guard fails, the change": lambda n: gate(
        make(status_changes=(StatusChange(n, "draft", "final", "keeper", guard="g"),)),
        guards=guard_registry("g"),
    ).guard("draft", "final", None),
    "status, a guard fails, the status left": lambda n: gate(
        make(status_changes=(StatusChange("c1", n, "final", "keeper", guard="g"),)),
        guards=guard_registry("g"),
    ).guard(n, "final", None),
    "status, a guard fails, the status entered": lambda n: gate(
        make(status_changes=(StatusChange("c1", "draft", n, "keeper", guard="g"),)),
        guards=guard_registry("g"),
    ).guard("draft", n, None),
    # the registries, the port, the declarations
    "a guard registered twice": lambda n: guard_registry(n).register(n, lambda s: None),  # type: ignore[arg-type]
    "a reader registered twice": lambda n: DetectRegistry({n: lambda s: (True, "")}).register(
        n, lambda s: (True, "")
    ),
    "a record not in the state": lambda n: InMemoryPort("s1").read_status(n),
    "a status not in the set": lambda n: StatusScheme(("doc",), ("a", "b"), "a").rank(n),
    "a status above a status not in the set": lambda n: StatusScheme(
        ("doc",), ("a", "b"), "a"
    ).at_or_above("a", n),
    "an attachment not declared, the name": lambda n: Action("edit", Effect.READ).attachment(n),
    "an attachment not declared, the action": lambda n: Action(n, Effect.READ).attachment("x"),
    "an action not declared": lambda n: make().action(n),
}
ECHO_SITES = [site for site in SITES if site != "an action not declared"]
"""The sites checked here: `make().action(n)` raises the same text that "writes, an action not declared" reaches
(`check_writes` calls it), so it adds no check; it stays in `SITES` for the net's driver."""


@pytest.mark.parametrize("name", NAMES.values(), ids=NAMES)
@pytest.mark.parametrize("site", ECHO_SITES)
def test_a_refusal_or_a_message_that_echoes_a_name_is_one_bounded_printable_line(site, name):
    got = caught(SITES[site], name)
    assert isinstance(got, (Refusal, KeyError, ValueError)), repr(got)[:200]
    hold(parts(got), name)


@pytest.mark.parametrize("site", ECHO_SITES)
def test_a_refusal_or_a_message_hands_the_name_to_the_formatter(site, monkeypatch):
    """Each text of the refusal, or the message, holds the name only as the formatter returned it, and one shows
    it: a site that writes the name by code of its own fails here."""
    hostile.formatter_spy(monkeypatch)
    got = caught(SITES[site], ROUTED)
    assert isinstance(got, (Refusal, KeyError, ValueError)), repr(got)[:200]
    assert through_formatter(parts(got)), site


@pytest.mark.parametrize("name", NAMES.values(), ids=NAMES)
def test_the_set_a_status_is_not_in_is_one_bounded_printable_line(name):
    err = caught(StatusScheme(("doc",), (name, "b"), "b").rank, "zz")
    assert isinstance(err, ValueError), repr(err)[:200]
    hold(parts(err), name, shown=False, whole=False)


# a text that lists the names of a declaration shows them as the formatter does and lists at most `LISTED`
def many(count):
    return [f"n{i:03d}" for i in range(count)]


# the roles, the attachments and the types an action may write: their exact text over the same 200 names is
# `test_a_list_in_a_text_shows_exactly_fifty_names_and_counts_the_rest`
LISTS = {
    "the stages a move may go to": (
        lambda: engine(make(stages=("s1", "s2", *many(200)))).resolve_move("zz"),
        "required",
    ),
}


@pytest.mark.parametrize("site", LISTS)
def test_the_names_a_text_lists_are_at_most_as_many_as_a_text_lists_and_counted(site):
    make_got, field = LISTS[site]
    got = make_got()
    assert isinstance(got, Refusal), repr(got)[:200]
    text = getattr(got, field)
    assert len(text) <= TEXT_BOUND
    shown = text.count("n0") + text.count("n1")
    assert shown >= LISTED - 2 and "n199" not in text, text[:400]
    assert text.rstrip(")").endswith("more"), text[-100:]
    count = int(text.rstrip(")").rsplit("and ", 1)[1].split()[0])
    assert 140 <= count <= 160, text[-100:]


def test_the_roles_that_allow_an_action_are_listed_in_the_order_of_their_texts():
    onto = make(permissions=(PermissionRule("b", "edit"), PermissionRule("a", "edit")))
    got = Permissions(onto).check("keeper", "edit")
    assert isinstance(got, Refusal)
    assert got.required == "one of the roles the rules allow: a, b"


# the ordinary texts, written once so that no site is changed by accident
def test_the_ordinary_texts_of_the_entry_points_are_as_they_were():
    assert adm(make()).check("zz").found == "action `zz` anywhere"
    got = adm(make(**entry_for(stage="s1"))).check("edit", stage="s2", status="draft")
    assert isinstance(got, Refusal)
    assert got.found == "action `edit` at stage `s2` on a record with status `draft`"
    assert got.required == (
        "an entry admitting `edit` at stage `s2` on a record with status `draft`"
    )
    refused = Permissions(make(permissions=(rule_deny(),))).check(
        "keeper", "edit", stage="s1", status="final", from_status="draft"
    )
    assert isinstance(refused, Refusal)
    assert refused.found == (
        "role 'keeper' may not `edit` at stage `s1` from status `draft` to status `final`"
    )
    assert check_attachments(make(), "edit", {"x": 1}, "keeper").found == (  # type: ignore[union-attr]
        "attachment `x`, which `edit` does not declare"
    )
    moved = engine(make()).resolve_move("zz")
    assert isinstance(moved, Refusal)
    assert (moved.found, moved.where, moved.required) == (
        "'zz' is not a declared stage",
        "move s1 to zz",
        "one of s1, s2",
    )
    err = caught(make().action, "zz")
    assert isinstance(err, KeyError) and err.args == ("action 'zz' is not declared",)


# ---- a name that is no text is shown without running a method of it -----------------------------------------

KINDS = {
    **{k: hostile.impostor(k) for k in ("a raising repr", "an int", "a float")},
    "a tuple": ("a", "b"),
}

KIND_SITES = {
    "admissibility, the stage asked": lambda k: adm(make(**entry_for(stage="s1"))).check(
        "edit", stage=k
    ),
    "admissibility, the status asked": lambda k: adm(make(**entry_for(status="draft"))).check(
        "edit", status=k
    ),
    "permission, the status asked": lambda k: Permissions(make(permissions=(rule_deny(),))).check(
        "keeper", "edit", status=k
    ),
    "permission, the status left": lambda k: Permissions(make(permissions=(rule_deny(),))).check(
        "keeper", "edit", from_status=k
    ),
    "permission, the role": lambda k: Permissions(make(permissions=(rule_deny("*"),))).check(
        k, "edit"
    ),
    "stage, a stage not declared": lambda k: engine(make()).resolve_move(k),
    "status, no change declared": lambda k: gate(make()).decide("edit", k, "final", role="keeper"),
    "a record not in the state": lambda k: InMemoryPort("s1").read_status(k),
    "a status not in the set": lambda k: StatusScheme(("doc",), ("a", "b"), "a").rank(k),
}


# Each site keeps one value that is no text (a raising repr); every value runs once at the shared showing
# (`shown_name`, `shown_repr`), and each site is checked to hand the value to it, as its own module holds it.
ONE_KIND = {"a raising repr": KINDS["a raising repr"]}


@pytest.mark.parametrize("kind", ONE_KIND.values(), ids=ONE_KIND)
@pytest.mark.parametrize("site", KIND_SITES)
def test_a_value_that_is_no_text_is_shown_without_running_a_method_of_it(site, kind):
    got = caught(KIND_SITES[site], kind)
    assert isinstance(got, (Refusal, KeyError, ValueError)), repr(got)[:200]
    hold(parts(got), kind, shown=False)


EVERY_KIND = {
    **{k: (lambda v=v: v) for k, v in KINDS.items() if k not in hostile.IMPOSTORS},
    **{k: (lambda k=k: hostile.impostor(k)) for k in hostile.IMPOSTORS},
}


@pytest.mark.parametrize("make", EVERY_KIND.values(), ids=EVERY_KIND)
def test_every_value_is_shown_by_the_shared_showing_without_running_a_method_of_it(make):
    hostile.quiet()
    value = make()
    hold([shown_name(value), shown_repr(value)], value, shown=False, whole=False)
    assert not hostile.CALLS, hostile.CALLS


SHOWN_BY = {
    "admissibility, the stage asked": ("admissibility", "shown_name"),
    "admissibility, the status asked": ("admissibility", "shown_name"),
    "permission, the status asked": ("refusal", "shown_repr"),
    "permission, the status left": ("permission", "shown_name"),
    "permission, the role": ("stage", "shown_repr"),
    "stage, a stage not declared": ("stage", "shown_name"),
    "status, no change declared": ("status", "shown_name"),
    "a record not in the state": ("port", "shown_repr"),
    "a status not in the set": ("ontology", "shown_repr"),
}


@pytest.mark.parametrize("site", KIND_SITES)
def test_each_site_hands_a_value_that_is_no_text_to_the_shared_showing(site, monkeypatch):
    module, name = SHOWN_BY[site]
    where = importlib.import_module(f"byoo.process.{module}")
    assert routed(monkeypatch, where, name, KIND_SITES[site], ONE_KIND["a raising repr"]), site


# ---- member_of ------------------------------------------------------------------------------------------


class HostileHash:
    """Neither hashable nor comparable: its `__hash__`, `__eq__` and `__repr__` raise."""

    def __hash__(self):
        raise RuntimeError("a hostile __hash__ ran")

    def __eq__(self, other):
        raise RuntimeError("a hostile __eq__ ran")

    def __repr__(self):
        raise RuntimeError("a hostile __repr__ ran")


class HostileStr(str):
    """A text equal to `person` whose `__hash__`, `__eq__`, `__str__` and `__repr__` raise."""

    def __hash__(self):
        raise RuntimeError("a hostile __hash__ ran")

    def __eq__(self, other):
        raise RuntimeError("a hostile __eq__ ran")

    def __str__(self):
        raise RuntimeError("a hostile __str__ ran")

    __repr__ = __str__


def test_member_of_a_member_is_the_member_and_a_value_of_a_member_is_that_member():
    assert member_of(RoleKind, RoleKind.PERSON) is RoleKind.PERSON
    assert member_of(RoleKind, "person") is RoleKind.PERSON
    assert member_of(Direction, "backward") is Direction.BACKWARD
    assert member_of(RoleKind, "nobody") is None
    assert member_of(RoleKind, "") is None
    assert member_of(RoleKind, 5) is None
    assert member_of(RoleKind, None) is None
    assert member_of(RoleKind, PredicateKind.PERSON) is RoleKind.PERSON  # the same text, as before


@pytest.mark.parametrize(
    "value",
    [[], {}, {"a"}, ["person"], HostileHash(), RaisingRepr(), ("person",), b"person", 1.5],
    ids=[
        "list",
        "dict",
        "set",
        "list of one",
        "hostile hash",
        "hostile repr",
        "tuple",
        "bytes",
        "float",
    ],
)
def test_member_of_a_value_that_names_no_member_is_none_and_runs_no_method_of_it(value):
    assert caught(member_of, RoleKind, value) is None


def test_member_of_a_text_subclass_is_read_as_its_text_without_a_method_of_it():
    assert caught(member_of, RoleKind, HostileStr("person")) is RoleKind.PERSON
    assert caught(member_of, RoleKind, HostileStr("nobody")) is None


@pytest.mark.parametrize("name", NAMES.values(), ids=NAMES)
def test_member_of_a_hostile_text_is_none(name):
    assert member_of(RoleKind, name) is None
    assert member_of(Effect, name) is None


def test_a_declaration_whose_kind_is_no_text_is_refused_without_running_a_method_of_it():
    onto = make(roles=(*BASE_ROLES, Role("odd", RaisingRepr())))  # type: ignore[arg-type]
    found = caught(check_process, onto, ())
    assert isinstance(found, tuple), repr(found)[:200]
    assert [r.id for r in found] == ["RR-9"]
    hold([found[0].found, found[0].where, found[0].required], "odd")


# ---- the registries: a name that is not registered ----------------------------------------------------------


def advise_unregistered(name):
    """A detect transition whose reader is not registered, through `StageEngine.advise`."""
    t = transition(trigger=PredicateKind.DETECT, decider="bot", predicate=name)
    return StageEngine(make(), InMemoryPort("s1"), DetectRegistry({})).advise(t, None)


def guard_unregistered(name):
    """A status change whose guard is not registered, through `StatusGate.guard`."""
    changes = (StatusChange("c1", "draft", "final", "keeper", guard=name),)
    return StatusGate(make(status_changes=changes), GuardRegistry({})).guard("draft", "final", None)


REGISTRY_SITES = {
    "StageEngine.advise": advise_unregistered,
    "StatusGate.guard": guard_unregistered,
    "DetectRegistry.evaluate": lambda n: DetectRegistry({}).evaluate(n, None),
    "GuardRegistry.run": lambda n: GuardRegistry({}).run(n, None),
}


ENTRY_SITES = [site for site in REGISTRY_SITES if site.startswith(("StageEngine.", "StatusGate."))]
"""The sites whose hostile names are checked here: `advise` and `guard` reach `DetectRegistry.evaluate` and
`GuardRegistry.run` with the same empty registry, name and subject, so the direct calls add no check; they stay
in `REGISTRY_SITES` for the ordinary name below and for the net's driver."""


@pytest.mark.parametrize("name", NAMES.values(), ids=NAMES)
@pytest.mark.parametrize("site", ENTRY_SITES)
def test_a_name_that_is_not_registered_is_one_bounded_printable_line_in_the_message(site, name):
    err = caught(REGISTRY_SITES[site], name)
    assert isinstance(err, KeyError), repr(err)[:200]
    hold([str(err)], name, shown=False)
    assert len(err.args) == 1 and isinstance(err.args[0], str)
    hold([err.args[0]], name, shown=False)


@pytest.mark.parametrize("site", ENTRY_SITES)
def test_a_name_that_is_not_registered_is_handed_to_the_formatter(site, monkeypatch):
    """The key error's one argument holds the name as the formatter returned it (its text, `repr` of that
    argument, writes each backslash twice, so the argument is what is read)."""
    hostile.formatter_spy(monkeypatch)
    err = caught(REGISTRY_SITES[site], ROUTED)
    assert isinstance(err, KeyError), repr(err)[:200]
    assert through_formatter([err.args[0]]), site


@pytest.mark.parametrize("site", REGISTRY_SITES)
def test_an_ordinary_name_that_is_not_registered_is_the_key_error_it_was(site):
    err = caught(REGISTRY_SITES[site], "reader-x")
    assert isinstance(err, KeyError)
    assert err.args == ("reader-x",)
    assert str(err) == "'reader-x'"


def test_a_registered_reader_or_guard_that_raises_a_key_error_raises_it_unchanged():
    def reader(subject):
        raise KeyError("inside the reader")

    def guard(subject):
        raise KeyError("inside the guard")

    err = caught(DetectRegistry({"r": reader}).evaluate, "r", None)
    assert isinstance(err, KeyError) and err.args == ("inside the reader",)
    err = caught(GuardRegistry({"g": guard}).run, "g", None)
    assert isinstance(err, KeyError) and err.args == ("inside the guard",)


# ---- the cut of an assembly error's message, pinned at its boundary ----------------------------------------


def cut_message(count, width, *, letter="x"):
    """The message of an assembly error whose lines are `count` notes of `width` characters each."""
    return str(AssemblyError((), tuple(letter * width for _ in range(count))))


@pytest.mark.parametrize(
    ("count", "width", "kept"),
    [
        (21, 198, 19),  # the 20th line would end at 3980: past the room (3970) and within the bound
        (41, 98, 40),  # the 40th ends at 3960: within the room, the 41st at 4059 is not
        (11, 396, 10),  # the 10th ends exactly at 3970, the room: kept
        (12, 395, 10),  # the 10th ends at 3960, the 11th at 4356
    ],
)
def test_the_message_of_an_assembly_error_is_cut_at_the_room_it_keeps_for_the_count(
    count, width, kept
):
    message = cut_message(count, width)
    assert lines_of(message) == ["x" * width] * kept + [f"and {count - kept} more"]
    assert len(message) <= TEXT_BOUND


def test_the_message_of_a_hundred_thousand_lines_is_within_the_bound_with_its_count():
    message = cut_message(100_000, 3)
    assert lines_of(message)[-1] == "and 99008 more"
    assert len(lines_of(message)) == 993
    assert len(message) == 3982 <= TEXT_BOUND


def test_the_message_of_lines_that_fit_the_bound_is_not_cut():
    message = cut_message(40, 99)  # 40 * 100 - 1 = 3999 characters
    assert len(message) == 3999 and "more" not in message


# ---- the lists of a text, exactly -------------------------------------------------------------------------


def names(count):
    return [f"n{i:03d}" for i in range(count)]


def quoted_list(items):
    return ", ".join(f"`{n}`" for n in items)


@pytest.mark.parametrize("count", [49, 50, 51, 200])
@pytest.mark.parametrize("site", ["declared", "writes", "roles", "stages"])
def test_a_list_in_a_text_shows_exactly_fifty_names_and_counts_the_rest(site, count):
    items = names(count)
    shown = items[:LISTED]
    rest = f" and {count - LISTED} more" if count > LISTED else ""
    if site == "declared":
        onto = make(**action_named("e2", attachments=tuple(att(n) for n in items)))
        got = check_attachments(onto, "e2", {"x": 1}, "keeper")
        want = f"only the attachments the action declares ({quoted_list(shown)}{rest})"
    elif site == "writes":
        onto = make(actions=(Action("edit", Effect.RECORD, writes=tuple(items)),))
        got = check_writes(onto, "edit", ["other"])
        want = (
            f"only the record types the action declares it may write ({quoted_list(shown)}{rest})"
        )
    elif site == "roles":
        onto = make(permissions=tuple(PermissionRule(n, "edit") for n in items))
        got = Permissions(onto).check("keeper", "edit")
        want = f"one of the roles the rules allow: {', '.join(shown)}{rest}"
    else:
        got = engine(make(stages=tuple(items))).resolve_move("zz")
        want = f"one of {', '.join(shown)}{rest}"
    assert isinstance(got, Refusal), repr(got)[:200]
    assert got.required == want


@pytest.mark.parametrize("count", [2, 50, 51, 60])
def test_the_status_field_names_of_one_type_are_listed_fifty_at_most_and_counted(count):
    fields = [f"f{i:03d}" for i in range(count)]
    schemes = tuple(StatusScheme(("doc",), ("a",), "a", status_field=f) for f in fields)
    found = [r for r in check_process(make(status_schemes=schemes), ()) if r.id == "RR-90"]
    assert len(found) == 1, [r.found for r in found]
    rest = f" and {count - LISTED} more" if count > LISTED else ""
    shown = ", ".join(repr(f) for f in fields[:LISTED])
    assert found[0].found == f"status field names {shown}{rest} for one type"


# ---- member_of does not ask a value what it is --------------------------------------------------------------


def spoof(claims):
    """A value whose `__class__` says `claims` and that counts how often it is asked."""
    asked = []

    class Spoof:
        @property
        def __class__(self):
            asked.append(1)
            return claims

    return Spoof(), asked


@pytest.mark.parametrize("claims", [str, RoleKind], ids=["claims text", "claims the enumeration"])
def test_member_of_a_value_that_claims_a_class_is_judged_by_its_type_and_not_asked(claims):
    value, asked = spoof(claims)
    assert caught(member_of, RoleKind, value) is None
    assert asked == []


# ---- the message of an assembly error is built only up to the bound --------------------------------------

MEMORY_CHILD = """
import json, tracemalloc
from byoo.process import AssemblyError, Rejection

LINE = "f" * 3000  # one text shared by every reason: the child holds only the reasons' own objects
rejections = tuple(Rejection("RR-1", LINE, "w", "r") for _ in range(100_000))
tracemalloc.start()
before, _ = tracemalloc.get_traced_memory()
tracemalloc.reset_peak()
err = AssemblyError(rejections)
_, peak = tracemalloc.get_traced_memory()
message = str(err)
print(json.dumps({"added": peak - before, "length": len(message), "lines": message.split("\\n"),
                  "all": len(err.rejections), "same": err.rejections is rejections}))
"""
MEMORY_LIMIT = (
    100_000  # bytes added while the message is built: 14 KB measured, 611 MB before the fix
)


def test_the_message_of_a_hundred_thousand_long_reasons_is_built_up_to_the_bound_only():
    done = run_child(MEMORY_CHILD, timeout=10, ceiling=budgets.CHILD_CEILING)
    assert done.returncode == 0, (done.returncode, done.stderr[-300:])
    got = done.data
    print("peak memory added by the message:", got["added"], "bytes")
    assert got["all"] == 100_000 and got["same"]
    assert got["length"] <= TEXT_BOUND
    assert got["lines"][-1].startswith("and 9999") and got["lines"][-1].endswith(" more")
    assert got["added"] < budgets.held_under(MEMORY_LIMIT), got["added"]


class Counted:
    """A stand-in for a reason that counts how often its text is asked for."""

    asked = 0

    def __init__(self, text):
        self.text = text

    def __str__(self):
        Counted.asked += 1
        return self.text


def test_the_reasons_are_read_one_at_a_time_and_reading_stops_once_the_cut_is_known():
    Counted.asked = 0
    reasons = tuple(Counted("x" * 99) for _ in range(100_000))
    err = AssemblyError(reasons)  # type: ignore[arg-type]
    assert err.rejections is reasons
    assert lines_of(str(err)) == ["x" * 99] * 39 + ["and 99961 more"]
    print("texts asked for:", Counted.asked)
    assert 40 <= Counted.asked <= 100, Counted.asked

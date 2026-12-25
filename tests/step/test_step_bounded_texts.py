"""Every text of the step package that echoes a name or a value is shown through `byoo.shown`: whatever name an
action, a record, an attachment, a parameter, a scope dimension or a kind holds, the refusal, finding or message is
at most the documented bound (`TEXT_BOUND` characters in each part), is one printable line (no newline, escape,
bidirectional control or lone surrogate is written raw), and holds the name as the formatter shows it
(`shown_name`, or `shown_repr` where a text was shown with `!r`: escaped, its first 1000 characters and its length
when longer). A list of names in a text lists at most `LISTED` of them and counts the rest.

One parametrized case for each echo site of the package, reached through the real entry points (`Step.trial`,
`Step.land`, `ScopeDeclaration`, `canonical`, the judge's refusal): the unknown action (SN-22's action-name half),
an always-admissible action that is not declared, an action with no operation, a status change and a stage move
with no `to`, the refusal of a landing whose state moved, the second act on another trial, on no trial and by a
role that is no person, an attestation with no acting identity, the refusal of a result outside the state space,
a finding built by anyone, the name of a kind in what cannot be copied, the malformed scope declarations, the
scope refusal's lists, and a tagged value that is no tag.

The names: 10^6 characters; a newline; an escape; an astral character; a right-to-left override; a C1 control; a
NUL; a lone surrogate; bidirectional controls; a line separator. Each site runs two of them: one text that holds
them all (`support.hostile.combined`, less what the site refuses before it shows a name), and the astral one,
which is printable and shown unchanged. Every hostile text runs once at the formatter itself
(`tests/shown/test_shown_echo_differential.py`), and a routing check per site (the last test) finds the formatter's
own writing of the name in the place where the site echoes it.
"""

from __future__ import annotations

import dataclasses
import unicodedata

import pytest
from step_kit import make, put
from support import sizes
from support.hostile import HOSTILE_TEXTS, combined

from byoo import shown as formatter
from byoo.process import (
    Action,
    AdmissibilityEntry,
    Attachment,
    Attribution,
    Effect,
    ProcessOntology,
    Refusal,
    RefusalKind,
    Role,
    RoleKind,
)
from byoo.shown import TEXT_BOUND, shown_name, shown_repr
from byoo.step import (
    Finding,
    InMemoryTrialPort,
    Judgement,
    Request,
    ScopeDeclaration,
    Step,
    StepRefusalKind,
    introduced,
)
from byoo.step.canonical import Uncopyable, canonical
from byoo.step.judge import refuse_outside
from byoo.step.records_port import _untag

NAMES = {
    k: HOSTILE_TEXTS[k]
    for k in (
        "long",
        "newline",
        "esc",
        "astral",
        "rtl",
        "c1",
        "nul",
        "surrogate",
        "bidi",
        "line-separator",
    )
}
# the names a class can carry (`type` refuses a NUL and a lone surrogate)
CLASS_NAMES = {k: v for k, v in NAMES.items() if k not in ("nul", "surrogate")}
BIDI = set("\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")
LISTED = 50


def kept(*leave_out: str) -> dict[str, str]:
    """The names a site runs: the combined text (less the parts named, which the site refuses before it shows a
    name) and the astral name, shown unchanged."""
    label = "combined" + "".join(f" less {part}" for part in leave_out)
    return {label: combined(*leave_out), "astral": NAMES["astral"]}


SITE = kept()
CLASS_SITE = kept("nul", "surrogate")  # what a class's name can hold (CLASS_NAMES)


MARK = "\u2983"
_ESCAPE = formatter._escape


def tagged(monkeypatch) -> None:
    """Every text the formatter writes begins with `MARK` from now on, so that a test finds where a site put the
    formatter's own writing of a name (a stand-in for the shared tagging spy)."""
    monkeypatch.setattr(formatter, "_escape", lambda text: MARK + _ESCAPE(text))


def echoed(place: str, text: str) -> bool:
    """Whether `place`, where a site echoes `text`, holds the formatter's writing of it: the mark, then the escaped
    first characters of `text`."""
    return MARK + _ESCAPE(text[:20]) in place


def untagged(place: str, text: str) -> list[str]:
    """The traces of `text` in `place` that are not the formatter's writing of it (empty when every one is): an
    escaped head with no mark before it, or the head raw or as `ascii` writes it."""
    head = _ESCAPE(text[:20])
    bad = [head] * (place.count(head) - place.count(MARK + head))
    return bad + [t for t in {text[:20], ascii(text[:20])[1:-1]} - {head} if t in place]


def printable_line(text: str) -> bool:
    """No character that would break a line or drive a terminal: a control, a surrogate, a line or paragraph
    separator, a bidirectional control."""
    return not any(
        unicodedata.category(ch) in ("Cc", "Cs", "Zl", "Zp") or ch in BIDI for ch in text
    )


def hold(texts, name, *, shown: bool = True) -> None:
    """Each text is at most the bound and one printable line; unless `shown` is off, one of them holds the name
    as the formatter shows it."""
    texts = list(texts)
    assert texts
    for t in texts:
        assert isinstance(t, str)
        assert len(t) <= TEXT_BOUND, len(t)
        assert printable_line(t), repr(t[:80])
    if shown:
        forms = (shown_name(name), shown_repr(name))
        assert any(form in t for t in texts for form in forms), [t[:200] for t in texts]


def caught(fn, *args, **kwargs):
    """What `fn` returned, or the exception it raised (a test asserts which it was)."""
    try:
        return fn(*args, **kwargs)
    except Exception as err:  # noqa: BLE001 (the test reads what was raised)
        return err


def parts(got) -> list[str]:
    """The texts of a refusal (found, where, required, cause) or the message of any exception."""
    if isinstance(got, Refusal):
        return [got.found, got.where, got.required, *([got.cause] if got.cause else [])]
    assert isinstance(got, Exception), repr(got)[:200]
    return [str(got)]


def ontology(name, effect, *, attachments=(), trial_default=False, always=(), roles=None):
    return ProcessOntology(
        roles=roles or (Role("keeper", RoleKind.PERSON),),
        actions=(
            Action(
                name,
                effect,
                writes=("book",) if effect is Effect.RECORD else (),
                attachments=attachments,
                supports_trial=True,
                trial_default=trial_default,
            ),
        ),
        admissibility=(AdmissibilityEntry(name),),
        always_admissible=frozenset(always),
    )


def noop(copy, params):
    return None


def write_book(copy, params):
    copy.records["w"] = {"type": "book", "title": "t", "colour": "c"}


def step_of(onto, operations=None, **kw):
    return Step(onto, InMemoryTrialPort(records={}), operations or {}, **kw)


def ask(name, **params):
    return Request(name, "Kim", "keeper", {}, params)


def both(step):
    return (("trial", step.trial), ("land", step.land))


# ---- the unknown action: SN-22's action-name half, through the real entry points ----------------------------


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_sn22_an_unknown_action_is_refused_as_one_printable_escaped_line_within_the_bound(name):
    """SN-22: an unknown action name holding a newline, an escape, a NUL, bidirectional controls, a lone surrogate,
    an astral character or a million characters appears in the refusal as one printable escaped line."""
    step, _ = make()
    for entry, act in both(step):
        got = act(ask(name))
        assert isinstance(got, Refusal), (entry, repr(got)[:200])
        hold(parts(got), name, shown=False)
        head = shown_name(name)[:100]
        assert any(head in t for t in parts(got)), (entry, [t[:200] for t in parts(got)])


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_sn22_an_always_admissible_action_that_is_not_declared_raises_one_printable_escaped_line(
    name,
):
    """SN-22: the same name where the action is admissible in every state yet declared nowhere."""
    step = step_of(ontology("look", Effect.READ, always=(name,)))
    for entry, act in both(step):
        err = caught(act, ask(name))
        assert isinstance(err, LookupError), (entry, repr(err)[:200])
        hold(parts(err), name)


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_an_action_with_no_operation_raises_one_printable_escaped_line(name):
    step = step_of(ontology(name, Effect.RECORD))
    for entry, act in both(step):
        err = caught(act, ask(name))
        assert isinstance(err, LookupError), (entry, repr(err)[:200])
        hold(parts(err), name)


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_a_status_change_with_no_record_or_no_to_raises_one_printable_escaped_line(name):
    step = step_of(ontology(name, Effect.STATUS), {name: noop})
    for entry, act in both(step):
        err = caught(act, ask(name))
        assert isinstance(err, ValueError), (entry, repr(err)[:200])
        hold(parts(err), name)


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_a_stage_move_with_no_to_raises_one_printable_escaped_line(name):
    step = step_of(ontology(name, Effect.STAGE), {name: noop})
    for entry, act in both(step):
        err = caught(act, ask(name))
        assert isinstance(err, ValueError), (entry, repr(err)[:200])
        hold(parts(err), name)


# ---- the refusals of a landing ----------------------------------------------------------------------------


def moved(name, **params):
    """A trial of `name`, then a change of the state, then the landing of the same request on that trial."""
    onto = ontology(name, Effect.RECORD)
    port = InMemoryTrialPort(records={})
    step = Step(onto, port, {name: write_book})
    request = ask(name, **params)
    trial = step.trial(request)
    assert not isinstance(trial, Refusal), trial
    port.records["moved"] = {"type": "book"}
    return step.land(request, trial)


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_the_action_of_a_landing_whose_state_moved_is_shown_as_one_bounded_printable_line(name):
    got = moved(name)
    assert isinstance(got, Refusal) and got.kind == StepRefusalKind.STATE_CHANGED, got
    hold(parts(got), name)


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_a_record_a_landing_names_is_shown_as_one_bounded_printable_line(name):
    got = moved("put", record=name)
    assert isinstance(got, Refusal) and got.kind == StepRefusalKind.STATE_CHANGED, got
    hold(parts(got), name)


def test_the_records_a_landing_names_are_listed_at_most_as_many_as_a_text_lists_and_counted():
    names = [f"r{i:03d}" for i in range(200)]
    got = moved("put", records=names)
    assert isinstance(got, Refusal) and got.kind == StepRefusalKind.STATE_CHANGED, got
    hold(parts(got), "r000")
    assert "`r049`" in got.where and "`r050`" not in got.where, got.where
    assert f"and {200 - LISTED} more" in got.where, got.where


def a_trial_of(step, request):
    trial = step.trial(request)
    assert not isinstance(trial, Refusal), trial
    return trial


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_a_trial_of_another_action_is_shown_as_one_bounded_printable_line(name):
    step, _ = make()
    request = put({})
    trial = dataclasses.replace(a_trial_of(step, request), action=name)
    got = step.land(request, trial)
    assert isinstance(got, Refusal) and got.cause == "not-a-trial-of-this-request", got
    hold(parts(got), name)


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_a_landing_with_no_trial_shows_the_action_as_one_bounded_printable_line(name):
    step = step_of(ontology(name, Effect.RECORD, trial_default=True), {name: write_book})
    got = step.land(ask(name))
    assert isinstance(got, Refusal) and got.cause == "no-trial", got
    hold(parts(got), name)


@pytest.mark.parametrize("name", NAMES.values(), ids=NAMES)
def test_the_role_of_a_second_act_that_is_no_person_is_shown_as_one_bounded_printable_line(name):
    onto = ontology(
        "act",
        Effect.RECORD,
        trial_default=True,
        roles=(Role("keeper", RoleKind.PERSON), Role(name, RoleKind.MACHINE)),
    )
    step = step_of(onto, {"act": write_book})
    request = Request("act", "Kim", name, {}, {})
    trial = a_trial_of(step, request)
    got = step.land(request, trial)
    assert isinstance(got, Refusal) and got.cause == "not-a-person", got
    hold(parts(got), name)


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_an_attestation_with_no_acting_identity_shows_its_name_as_one_bounded_printable_line(name):
    stamp = Attachment(name, Attribution.OPTIONAL, lands=True, person_only=True, attests=True)
    step = step_of(ontology("sign", Effect.RECORD, attachments=(stamp,)), {"sign": write_book})
    got = step.land(Request("sign", None, "keeper", {name: "x"}, {}))
    assert isinstance(got, Refusal) and got.kind is RefusalKind.ACTOR_MISSING, got
    hold(parts(got), name)


class Hostile(str):
    """A text whose comparison and hash raise: no method of it may run."""

    def __eq__(self, other):
        raise RuntimeError("a hostile __eq__ ran")

    def __ne__(self, other):
        raise RuntimeError("a hostile __ne__ ran")

    def __hash__(self):
        raise RuntimeError("a hostile __hash__ ran")

    def __getitem__(self, key):
        raise RuntimeError("a hostile __getitem__ ran")

    def __str__(self):
        raise RuntimeError("a hostile __str__ ran")

    __repr__ = __str__


@pytest.mark.parametrize(
    "version",
    [5, None, ["a"], {"a": 1}, b"\x00", "x" * sizes.FAR_OVER_TEXT, "a\nb", Hostile("v")],
    ids=["int", "none", "list", "dict", "bytes", "long", "newline", "hostile-text"],
)
def test_a_trial_given_with_a_version_that_is_no_text_is_a_changed_state_not_a_raise(version):
    step, _ = make()
    request = put({})
    trial = dataclasses.replace(a_trial_of(step, request), version=version)
    got = caught(step.land, request, trial)
    assert isinstance(got, Refusal) and got.kind == StepRefusalKind.STATE_CHANGED, repr(got)[:200]
    hold(parts(got), "x", shown=False)


def test_a_trial_given_with_an_action_whose_comparison_raises_is_another_trial_not_a_raise():
    step, _ = make()
    request = put({})
    trial = dataclasses.replace(a_trial_of(step, request), action=Hostile("put"))
    got = caught(step.land, request, trial)
    assert isinstance(got, Refusal) and got.cause == "not-a-trial-of-this-request", repr(got)[:200]
    hold(parts(got), "x", shown=False)


# ---- the refusal of a result outside the state space -------------------------------------------------------


def hard(**over):
    fields = {
        "kind": "constraint",
        "id": "rule",
        "record": "rec",
        "tier": "violation",
        "sense": "hard",
        "message": "no title",
    }
    return Finding(**{**fields, **over})


@pytest.mark.parametrize("field", ["kind", "id", "record", "message"])
@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_the_findings_of_a_refusal_outside_the_state_space_show_a_name_as_one_bounded_line(
    field, name
):
    got = refuse_outside("act", Judgement((), (hard(**{field: name}),)))
    assert isinstance(got, Refusal)
    # a message is a text, shown to the bound of a text; the other fields are names, shown to the bound of a name
    hold(parts(got), name, shown=not (field == "message" and len(name) > TEXT_BOUND))


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_a_record_of_a_landing_outside_the_state_space_is_shown_as_one_bounded_printable_line(name):
    step, port = make()
    got = step.land(put({name: {"type": "book", "colour": "red"}}))
    assert isinstance(got, Refusal) and got.kind.value == "not-in-state-space", got
    hold(parts(got), name)
    assert name not in port.records


def test_a_refusal_outside_the_state_space_lists_at_most_as_many_findings_as_a_text_lists():
    findings = tuple(hard(id=f"rule{i:03d}", record=f"rec{i:03d}") for i in range(200))
    got = refuse_outside("act", Judgement((), findings))
    assert isinstance(got, Refusal) and len(introduced(Judgement((), findings))) == 200
    for text in (got.found, got.where, got.required):
        assert "049" in text and "050" not in text, text[:300]
        assert f"and {200 - LISTED} more" in text, text[-120:]


@pytest.mark.parametrize("field", ["message", "place"])
@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_a_finding_built_by_anyone_holds_its_texts_bounded_and_on_one_printable_line(field, name):
    finding = hard(**{field: name})
    hold([getattr(finding, field)], name, shown=len(name) <= TEXT_BOUND)


# ---- what cannot be copied: the name of a kind -------------------------------------------------------------


def named(label, bases=()):
    return type({**CLASS_NAMES, **CLASS_SITE}[label], bases, {})


def cut(name):
    """A kind's name as the step shows it: its first 80 characters and an ellipsis when longer."""
    return name if len(name) <= 80 else name[:80] + "..."


@pytest.mark.parametrize("label", CLASS_SITE)
def test_the_name_of_a_kind_that_cannot_be_copied_is_one_printable_escaped_line(label):
    for value in (named(label)(), named(label, (str,))("x")):
        err = caught(canonical, value)
        assert isinstance(err, Uncopyable), (label, repr(err)[:200])
        hold([str(err), err.found], cut(CLASS_SITE[label]))


@pytest.mark.parametrize("label", CLASS_SITE)
def test_the_name_of_a_kind_the_request_holds_is_one_printable_escaped_line(label):
    step, _ = make()
    value = named(label)()
    for entry, act in both(step):
        for request in (
            Request("put", "Kim", "keeper", {"note": value}, {"books": {}}),
            Request("put", "Kim", "keeper", {}, {"books": {}, "k": value}),
        ):
            got = act(request)
            assert isinstance(got, Refusal), (entry, repr(got)[:200])
            hold(parts(got), cut(CLASS_SITE[label]))


# ---- the scope declaration ---------------------------------------------------------------------------------

BAD_TEXTS = {k: v for k, v in NAMES.items() if k != "astral"}
"""The names that are no text the records hold as a scope name (an astral character is one)."""


class RaisingRepr:
    """A name that is no text, whose `repr` raises: no method of it may run."""

    def __repr__(self):
        raise RuntimeError("a hostile __repr__ ran")

    __str__ = __repr__


@pytest.mark.parametrize("name", BAD_TEXTS.values(), ids=BAD_TEXTS)
def test_a_scope_dimension_that_is_no_text_is_shown_as_one_bounded_printable_line(name):
    err = caught(ScopeDeclaration, dimensions={name: ()})
    assert isinstance(err, ValueError), repr(err)[:200]
    hold(parts(err), name)


@pytest.mark.parametrize("name", BAD_TEXTS.values(), ids=BAD_TEXTS)
def test_a_record_type_that_is_no_text_is_shown_as_one_bounded_printable_line(name):
    err = caught(ScopeDeclaration, dimensions={"d": ()}, uses={name: ("d",)})
    assert isinstance(err, ValueError), repr(err)[:200]
    hold(parts(err), name)


@pytest.mark.parametrize("kind", [RaisingRepr(), 5, None, ("a", "b"), b"x"])
def test_a_scope_name_that_is_no_text_is_shown_without_running_its_repr(kind):
    for err in (
        caught(ScopeDeclaration, dimensions={kind: ()}),
        caught(ScopeDeclaration, dimensions={"d": ()}, uses={kind: ("d",)}),
    ):
        assert isinstance(err, ValueError), repr(err)[:200]
        hold(parts(err), kind, shown=False)


LONG_TEXT = "d" * 1000


@pytest.mark.parametrize("name", ["d", LONG_TEXT])
def test_the_malformed_members_and_uses_of_a_valid_name_are_one_bounded_printable_line(name):
    for given in (
        {"dimensions": {name: 5}},
        {"dimensions": {name: ("m", "m")}},
        {"dimensions": {name: ()}, "uses": {"t": 5}},
        {"dimensions": {name: ()}, "uses": {"t": (name, name)}},
        {"dimensions": {name: ()}, "uses": {"t": ("e",)}},
    ):
        err = caught(ScopeDeclaration, **given)
        assert isinstance(err, ValueError), (given, repr(err)[:200])
        hold(parts(err), "t", shown=False)


def scoped_step(dimensions, uses, op):
    scopes = ScopeDeclaration({d: () for d in dimensions}, {"t": tuple(uses)} if uses else {})
    onto = ontology("put", Effect.RECORD)
    onto = dataclasses.replace(onto, actions=(dataclasses.replace(onto.actions[0], writes=("t",)),))
    return step_of(onto, {"put": op}, scopes=scopes)


def test_the_dimensions_a_record_is_missing_are_listed_at_most_as_many_as_a_text_lists():
    dimensions = [f"d{i:03d}" for i in range(200)]

    def op(copy, params):
        copy.records["r"] = {"type": "t"}

    got = scoped_step(dimensions, dimensions, op).trial(ask("put"))
    assert isinstance(got, Refusal) and got.cause == "scope-value", got
    hold(parts(got), "d000")
    assert "`d049`" in got.found and "`d050`" not in got.found, got.found[:300]
    assert f"and {200 - LISTED} more" in got.found, got.found[-120:]


def test_the_problems_of_a_record_are_listed_at_most_as_many_as_a_text_lists():
    def op(copy, params):
        copy.records["r"] = {"type": "t", "scopes": {f"x{i:03d}": "v" for i in range(200)}}

    got = scoped_step(["d"], ["d"], op).trial(ask("put"))
    assert isinstance(got, Refusal) and got.cause == "scope-value", got
    hold(parts(got), "x000")
    assert f"and {200 + 1 - LISTED} more" in got.found, got.found[-160:]


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_a_record_whose_name_is_hostile_is_shown_as_one_bounded_printable_line_by_the_scope_check(
    name,
):
    def op(copy, params):
        copy.records[name] = {"type": "t"}

    got = scoped_step(["d"], ["d"], op).trial(ask("put"))
    assert isinstance(got, Refusal) and got.cause == "scope-value", got
    hold(parts(got), name, shown=False)


# ---- a tagged value that is no tag (the message of the reading of the store) --------------------------------


@pytest.mark.parametrize("name", NAMES.values(), ids=NAMES)
def test_an_object_that_is_no_tag_is_shown_as_one_bounded_printable_line(name):
    err = caught(_untag, {name: 1})
    assert isinstance(err, ValueError), repr(err)[:200]
    hold(parts(err), name)


def test_an_object_that_is_no_tag_lists_at_most_as_many_keys_as_a_text_lists():
    err = caught(_untag, {f"k{i:03d}": 1 for i in range(200)})
    assert isinstance(err, ValueError), repr(err)[:200]
    hold(parts(err), "k000")
    assert "'k049'" in str(err) and "'k050'" not in str(err), str(err)[:300]
    assert f"and {200 - LISTED} more" in str(err), str(err)[-120:]


# ---- an exception message that lists names is cut at the bound of a text ------------------------------------


def test_an_object_that_is_no_tag_stays_within_the_bound_of_a_text_whatever_the_keys():
    err = caught(_untag, {f"k{i:02d}" + "x" * 2000: 1 for i in range(60)})
    assert isinstance(err, ValueError), repr(err)[:200]
    assert len(str(err)) <= TEXT_BOUND, len(str(err))
    assert printable_line(str(err))
    assert "'k00" in str(err)


def test_the_message_of_an_object_that_is_no_tag_is_unchanged_for_short_keys():
    err = caught(_untag, {"b": 1, "a": 2})
    assert str(err) == "an object that is not a tagged value: ['a', 'b']"


def test_a_stored_object_that_is_no_tag_is_a_store_error_within_the_bound_of_a_text(tmp_path):
    import json

    from byoo.records import Declaration, RecordStore, StoreError
    from byoo.step import STEP_KINDS, RecordsTrialPort

    store = RecordStore(tmp_path / "r", Declaration(kinds=STEP_KINDS))
    content = json.dumps({f"k{i:02d}" + "x" * 2000: 1 for i in range(60)})
    store.append(
        "Attached",
        at="2026-01-01T00:00:00+00:00",
        action="put",
        name="note",
        content=content,
        seq="00000001.001",
        typed="content",
    )
    err = caught(RecordsTrialPort(store, stage="").process_records)
    assert isinstance(err, StoreError), repr(err)[:200]
    assert len(str(err)) <= TEXT_BOUND and printable_line(str(err)), len(str(err))


# ---- the routing check: each site echoes the formatter's own writing of the name, in the place it echoes it


def texts(got) -> dict[str, str]:
    if isinstance(got, Refusal):
        return {"found": got.found, "where": got.where, "required": got.required}
    assert isinstance(got, Exception), repr(got)[:200]
    return {"message": str(got)}


def acts(step, request) -> list[dict[str, str]]:
    return [texts(caught(act, request)) for _, act in both(step)]


def another(n):
    step, _ = make()
    request = put({})
    return step.land(request, dataclasses.replace(a_trial_of(step, request), action=n))


def attested(n):
    stamp = Attachment(n, Attribution.OPTIONAL, lands=True, person_only=True, attests=True)
    step = step_of(ontology("sign", Effect.RECORD, attachments=(stamp,)), {"sign": write_book})
    return step.land(Request("sign", None, "keeper", {n: "x"}, {}))


def scoped(n):
    def op(copy, params):
        copy.records[n] = {"type": "t"}

    return scoped_step(["d"], ["d"], op).trial(ask("put"))


def held(n):
    step, _ = make()
    value = type(n, (), {})()
    requests = (
        Request("put", "Kim", "keeper", {"note": value}, {"books": {}}),
        Request("put", "Kim", "keeper", {}, {"books": {}, "k": value}),
    )
    return [place for request in requests for place in acts(step, request)]


ROUTES = {  # site: (the texts it runs, what it echoes of a text, the places it echoes it in)
    "an unknown action": (SITE, lambda n: n, lambda n: acts(make()[0], ask(n))),
    "an always admissible action that is not declared": (
        SITE, lambda n: n, lambda n: acts(step_of(ontology("look", Effect.READ, always=(n,))), ask(n)),
    ),
    "an action with no operation": (SITE, lambda n: n, lambda n: acts(step_of(ontology(n, Effect.RECORD)), ask(n))),
    "a status change with no record or no to": (
        SITE, lambda n: n, lambda n: acts(step_of(ontology(n, Effect.STATUS), {n: noop}), ask(n)),
    ),
    "a stage move with no to": (
        SITE, lambda n: n, lambda n: acts(step_of(ontology(n, Effect.STAGE), {n: noop}), ask(n)),
    ),
    "the action of a landing whose state moved": (SITE, lambda n: n, lambda n: [texts(moved(n))]),
    "a record a landing names": (SITE, lambda n: n, lambda n: [texts(moved("put", record=n))]),
    "a trial of another action": (SITE, lambda n: n, lambda n: [texts(another(n))]),
    "a landing with no trial": (
        SITE, lambda n: n,
        lambda n: [texts(step_of(ontology(n, Effect.RECORD, trial_default=True), {n: write_book}).land(ask(n)))],
    ),
    "an attestation with no acting identity": (SITE, lambda n: n, lambda n: [texts(attested(n))]),
    **{
        f"the {field} of a finding of a refusal outside the state space": (
            SITE, lambda n: n, lambda n, f=field: [texts(refuse_outside("act", Judgement((), (hard(**{f: n}),))))],
        )
        for field in ("kind", "id", "record", "message")
    },
    "a record of a landing outside the state space": (
        SITE, lambda n: n, lambda n: [texts(make()[0].land(put({n: {"type": "book", "colour": "red"}})))],
    ),
    **{
        f"the {field} of a finding built by anyone": (
            SITE, lambda n: n, lambda n, f=field: [{f: getattr(hard(**{f: n}), f)}],
        )
        for field in ("message", "place")
    },
    "the name of a kind that cannot be copied": (
        CLASS_SITE, cut, lambda n: [texts(caught(canonical, v)) for v in (type(n, (), {})(), type(n, (str,), {})("x"))],
    ),
    "the name of a kind the request holds": (CLASS_SITE, cut, held),
    "a record by the scope check": (SITE, lambda n: n, lambda n: [texts(scoped(n))]),
}  # fmt: skip
PLACES = {  # the place each site echoes the name in
    "an unknown action": "found",
    "an always admissible action that is not declared": "message",
    "an action with no operation": "message",
    "a status change with no record or no to": "message",
    "a stage move with no to": "message",
    "the action of a landing whose state moved": "where",
    "a record a landing names": "where",
    "a trial of another action": "found",
    "a landing with no trial": "found",
    "an attestation with no acting identity": "found",
    "the kind of a finding of a refusal outside the state space": "where",
    "the id of a finding of a refusal outside the state space": "where",
    "the record of a finding of a refusal outside the state space": "found",
    "the message of a finding of a refusal outside the state space": "found",
    "a record of a landing outside the state space": "found",
    "the message of a finding built by anyone": "message",
    "the place of a finding built by anyone": "place",
    "the name of a kind that cannot be copied": "message",
    "the name of a kind the request holds": "found",
    "a record by the scope check": "found",
}


@pytest.mark.parametrize(
    ("site", "name"),
    [
        pytest.param(s, n, id=f"{s}-{k}")
        for s, (names, _, _) in ROUTES.items()
        for k, n in names.items()
    ],
)
def test_each_site_echoes_the_formatters_own_writing_of_the_name(site, name, monkeypatch):
    """The site shows the name through `byoo.shown`, in the place it echoes it: the formatter's writing of the name
    (marked by the spy) is there, not a writing of the site's own beside some other text the formatter wrote, and each
    part the site gives holds no trace of the name but the formatter's writing of it."""
    _, shown_of, places = ROUTES[site]
    tagged(monkeypatch)
    for got in places(name):
        stray = {k: untagged(v, shown_of(name)) for k, v in got.items()}
        assert not any(stray.values()), (
            site,
            {k: ascii(v[:120]) for k, v in got.items() if stray[k]},
        )
        found = sorted(k for k, v in got.items() if echoed(v, shown_of(name)))
        assert PLACES[site] in found, (site, found, {k: ascii(v[:120]) for k, v in got.items()})

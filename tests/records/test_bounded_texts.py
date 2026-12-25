"""Every text of the records package that echoes a name or a value is shown through `byoo.shown`: whatever name a
record, a page, a declaration or a file of the store holds, the refusal, finding, problem or message is at most the
documented bound (`TEXT_BOUND` characters in each part), is one printable line (no newline, escape, bidirectional
control or lone surrogate is written raw), and holds the name as the formatter shows it (`shown_name`, or
`shown_repr` where a text was shown with `!r`: escaped, its first 1000 characters and its length when longer).

One parametrized case for each echo site of the package: the structural checks of `build` (the kind, a field the
kind does not have, a text, an id, a list of ids, an instant), the registry's own refusals of a declaration, the
Turtle reader and writer, the store's checks of a status change (a status outside the declared set, a name a
renaming carried away, a change with no `from`, a `from` that is no head), the store's integrity message, the
reconciliation findings (fork, orphan, unrecorded status), the fork error, the ledger and the command's lines.
The names: 10^6 characters; a newline; an escape; an astral character; a right-to-left override; a C1 control; a
NUL; a lone surrogate; bidirectional controls; a line separator. Each site runs two of them: one text that holds
them all (`support.hostile.combined`, less what the site refuses before it shows a name; both, where the whole
text takes another branch), and the astral one, which is printable and shown unchanged. Every hostile text runs
once at the formatter itself (`tests/shown/test_shown_echo_differential.py`), and a routing check per site (the
last test) finds the formatter's own writing of the name in the place where the site echoes it.
"""

from __future__ import annotations

import io
import unicodedata
from datetime import UTC, datetime

import pytest
from rdflib import Graph
from support import sizes
from support.hostile import HOSTILE_TEXTS, combined

from byoo import shown as formatter
from byoo.process import RefusalKind
from byoo.records import (
    KINDS,
    Declaration,
    ForkError,
    KindRegistry,
    KindSpec,
    Record,
    RecordLedger,
    Refused,
    StoreError,
    from_turtle,
    normalise_instant,
    to_turtle,
)
from byoo.records import command as cmd
from byoo.records.history import Fork, current_status
from byoo.records.kinds import TEXT, AlteredRecord, Field, FieldType, build
from byoo.records.reconcile import Finding, reconcile_records
from byoo.shown import TEXT_BOUND, shown_name, shown_repr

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
# the names a text field takes (the store refuses a C0 control but tab, line feed and carriage return, and a
# lone surrogate, in a text field before any check of the status is reached)
TEXT_NAMES = [k for k, v in NAMES.items() if k not in ("esc", "nul", "surrogate")]
BIDI = set("\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")
AT = "2026-01-01T00:00:00+00:00"


def kept(*leave_out: str) -> dict[str, str]:
    """The names a site runs: the combined text (less the parts named, which the site refuses before it shows a
    name) and the astral name, shown unchanged."""
    label = "combined" + "".join(f" less {part}" for part in leave_out)
    return {label: combined(*leave_out), "astral": NAMES["astral"]}


SITE = kept()
TEXT_SITE = kept("esc", "nul", "surrogate")  # what a text field takes (TEXT_NAMES)
READER_SITE = kept("long", "nul", "surrogate")  # what a Turtle file can hold (READER_NAMES)


MARK = "\u2983"
_ESCAPE = formatter._escape


def tagged(monkeypatch) -> None:
    """Every text the formatter writes begins with `MARK` from now on, so that a test finds where a site put the
    formatter's own writing of a name (a stand-in for the shared tagging spy)."""
    monkeypatch.setattr(formatter, "_escape", lambda text: MARK + _ESCAPE(text))


def echoed(place: str, text: str, *, whole: bool = False) -> bool:
    """Whether `place`, where a site echoes `text`, holds the formatter's writing of it: the mark, then the escaped
    first characters of `text` (`whole`: the formatter wrote the whole place, so the mark is first)."""
    head = _ESCAPE(text[:20])
    if whole:
        return place.startswith(MARK) and head in place
    return MARK + head in place


def untagged(place: str, text: str, *, whole: str | None = None) -> list[str]:
    """The traces of `text` in `place` that are not the formatter's writing of it (empty when every one is): an
    escaped head with no mark before it (`whole`: outside `whole`, a text the formatter wrote whole), or the head
    raw or as `ascii` writes it."""
    head = _ESCAPE(text[:20])
    if whole is None:
        bad = [head] * (place.count(head) - place.count(MARK + head))
    else:
        bad = [head] * (place.count(head) - (whole.count(head) if whole.startswith(MARK) else 0))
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


def caught(fn, *args, **kwargs) -> BaseException | None:
    try:
        fn(*args, **kwargs)
    except Exception as err:  # noqa: BLE001 (the test reads what was raised)
        return err
    return None


def parts(err: BaseException | None) -> list[str]:
    """The texts of a refusal (found, where, required) or the message of any other exception."""
    assert isinstance(err, Refused | StoreError | ValueError | TypeError | ForkError), repr(err)[
        :200
    ]
    if isinstance(err, Refused):
        out = [err.found, err.where, err.required, str(err)]
        if err.cause:
            out.append(err.cause)
        return out
    return [str(err)]


def waiver(**over):
    fields = {"constraint": "c", "subject": "s", "justification": "j", "at": AT}
    return {**fields, **over}


def change(subject, to, **more):
    return Record("StatusChange", {"at": AT, "subject": subject, "to": to, **more})


# ---- build: the structural checks (the real entry point is the store's append)


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_an_unknown_kind_is_shown_as_one_bounded_printable_line(name):
    err = caught(build, KINDS, name, {"at": AT})
    hold(parts(err), name)
    assert isinstance(err, Refused)


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_a_field_the_kind_does_not_have_is_shown_as_one_bounded_printable_line(name):
    err = caught(build, KINDS, "Waiver", waiver(**{name: "x"}))
    hold(parts(err), name)
    assert isinstance(err, Refused)


# the whole combined text is refused as a text with a control character; the one less those reaches the choices
@pytest.mark.parametrize("name", (SITE | TEXT_SITE).values(), ids=SITE | TEXT_SITE)
def test_a_value_outside_the_choices_is_shown_as_one_bounded_printable_line(name):
    err = caught(build, KINDS, "Renaming", {"at": AT, "from": "a", "to": "b", "how": name})
    hold(parts(err), name, shown=not set(name) & set("\x1b\x00\ud800"))
    assert isinstance(err, Refused)


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_a_text_with_a_control_character_is_shown_as_one_bounded_printable_line(name):
    err = caught(build, KINDS, "Waiver", waiver(subject=name + "\x00"))
    hold(parts(err), name + "\x00")
    assert isinstance(err, Refused)


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_a_value_that_is_not_an_id_is_shown_as_one_bounded_printable_line(name):
    for kind, field in (("Participation", "signoff"),):
        err = caught(build, KINDS, kind, {"at": AT, "who": "w", "role": "r", field: name})
        hold(parts(err), name)
        assert isinstance(err, Refused)


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_a_list_of_ids_with_a_bad_member_is_shown_as_one_bounded_printable_line(name):
    ok = "0" * 32
    for raw in (name, [ok, name]):
        err = caught(
            build, KINDS, "StatusChange", {"at": AT, "subject": "s", "to": "t", "after": raw}
        )
        hold(parts(err), name)
        assert isinstance(err, Refused)


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_an_instant_that_is_not_one_is_shown_as_one_bounded_printable_line(name):
    err = caught(normalise_instant, name)
    hold(parts(err), name)
    assert isinstance(err, Refused)
    err = caught(build, KINDS, "Waiver", waiver(expires=name))
    hold(parts(err), name)


class Evil:
    """A value whose methods all raise: no text may call one."""

    def __repr__(self):
        raise RuntimeError("repr")

    __str__ = __repr__

    def __iter__(self):
        raise RuntimeError("iter")

    def __hash__(self):
        raise RuntimeError("hash")


@pytest.mark.parametrize("field", ["constraint", "subject", "expires", "at"])
def test_a_value_of_a_hostile_class_is_shown_by_its_type_and_none_of_its_methods_runs(field):
    err = caught(build, KINDS, "Waiver", waiver(**{field: Evil()}))
    assert isinstance(err, Refused), repr(err)
    hold(parts(err), "Evil")


def test_a_list_of_ids_with_members_of_different_types_is_refused_as_a_text_not_raised():
    err = caught(
        build, KINDS, "StatusChange", {"at": AT, "subject": "s", "to": "t", "after": [1, "x"]}
    )
    assert isinstance(err, Refused), repr(err)
    hold(parts(err), "x")


# ---- the registry's own refusals of a declaration


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_a_kind_or_field_name_that_is_not_plain_is_shown_as_one_bounded_printable_line(name):
    bad = name + "-"  # a name of letters of any length is plain
    err = caught(KindRegistry, [KindSpec(bad, required={})])
    assert isinstance(err, ValueError)
    hold(parts(err), bad)
    err = caught(KindRegistry, [KindSpec("Ok", required={bad: TEXT})])
    assert isinstance(err, ValueError)
    hold(parts(err), bad)


# ---- the Turtle writer and reader


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_a_record_the_registry_does_not_know_is_not_written_and_is_shown_as_one_bounded_printable_line(
    name,
):
    err = caught(to_turtle, Record(name, {"at": AT}))
    assert isinstance(err, StoreError)
    hold(parts(err), name)
    err = caught(to_turtle, Record("Waiver", {"at": AT, name: "x"}))
    assert isinstance(err, StoreError)
    hold(parts(err), name)


def uchars(name: str) -> str:
    """`name` written in a Turtle IRI or string: every character but a letter or digit as a `\\u` escape."""
    return "".join(
        c
        if c.isascii() and c.isalnum()
        else f"\\u{ord(c):04X}"
        if ord(c) < 0x10000
        else f"\\U{ord(c):08X}"
        for c in name
    )


def turtle(kind="Waiver", pred="constraint", obj='"x"', datatype=""):
    return f"<urn:byoo:rec/{'0' * 32}> a <urn:byoo:{kind}> ; <urn:byoo:{pred}> {obj}{datatype} ."


XSD_TIME = "^^<http://www.w3.org/2001/XMLSchema#dateTime>"
READER_NAMES = [k for k in NAMES if k not in ("long", "nul", "surrogate")]
TEXT_LINE_SITE = kept("esc", "nul", "surrogate", "long")  # a subject of a command line
SINCE_SITE = kept("nul", "surrogate")  # a since (cut to a long text)


@pytest.mark.parametrize("key", READER_SITE)
def test_a_file_that_holds_a_hostile_name_is_refused_as_one_bounded_printable_line(key):
    name = READER_SITE[key]
    cases = {
        "kind": turtle(kind=uchars(name)),
        "predicate": turtle(pred=uchars(name)),
        "reference": turtle("StatusChange", "after", f"<urn:byoo:rec/{uchars(name)}>"),
        "instant": turtle("Waiver", "expires", f'"{uchars(name)}"', XSD_TIME),
    }
    for label, text in cases.items():
        err = caught(from_turtle, text)
        assert isinstance(err, StoreError), (label, repr(err))
        hold(parts(err), name)


def test_a_file_that_is_not_turtle_is_shown_as_one_bounded_printable_line():
    for text in ("a\nb @@ ??", "x" * sizes.FAR_OVER_TEXT, "<urn:a\x1b> .", "\ud800 ."):
        err = caught(from_turtle, text)
        assert isinstance(err, StoreError)
        hold(parts(err), "", shown=False)


def test_a_file_with_many_subjects_says_how_many_in_a_bounded_text():
    g = Graph()
    text = "\n".join(f"<urn:byoo:rec/{i:032x}> a <urn:byoo:Waiver> ." for i in range(2000))
    g.parse(data=text, format="turtle")
    err = caught(from_turtle, text)
    assert isinstance(err, StoreError)
    hold(parts(err), "", shown=False)
    assert "2000" in str(err)


# ---- the store's checks of a status change


@pytest.mark.parametrize("key", TEXT_SITE)
def test_a_status_outside_the_declared_set_is_shown_as_one_bounded_printable_line(make_store, key):
    name = TEXT_SITE[key]
    store = make_store(Declaration(statuses=lambda subject: {"ok", name}))
    err = caught(store.status_change, name, name + "!")
    assert isinstance(err, Refused), repr(err)[:200]
    hold(parts(err), name)
    hold(parts(err), name + "!", shown=False)


@pytest.mark.parametrize("key", TEXT_SITE)
def test_a_name_a_renaming_carried_away_is_shown_as_one_bounded_printable_line(make_store, key):
    name = TEXT_SITE[key]
    store = make_store()
    store.append("Renaming", **{"from": name}, to=name + "2", how="carries")
    err = caught(store.status_change, name, "x")
    assert isinstance(err, Refused), repr(err)[:200]
    assert err.kind is RefusalKind.NOT_ADMISSIBLE
    hold(parts(err), name)
    hold(parts(err), name + "2", shown=False)
    detail = err.detail
    assert set(detail) == {"subject", "carried_to"}
    assert all(
        len(v) <= TEXT_BOUND for v in detail.values()
    )  # the detail is data: bounded, not escaped


@pytest.mark.parametrize("key", TEXT_SITE)
def test_a_change_with_no_from_on_a_subject_with_a_head_is_shown_as_one_bounded_printable_line(
    make_store, key
):
    name = TEXT_SITE[key]
    store = make_store()
    store.status_change(name, name + "1")
    err = caught(store.status_change, name, "x")
    assert isinstance(err, Refused), repr(err)[:200]
    assert err.cause == "from-missing"
    hold(parts(err), name)
    hold(parts(err), name + "1", shown=False)
    assert all(len(v) <= TEXT_BOUND for v in [err.detail["subject"], *err.detail["heads"]])


@pytest.mark.parametrize("key", TEXT_NAMES)
def test_a_from_that_is_no_head_is_shown_as_one_bounded_printable_line(make_store, key):
    name = NAMES[key]
    store = make_store()
    store.status_change(name, name + "1")
    err = caught(store.status_change, name, "x", from_=name + "2")
    assert isinstance(err, Refused), repr(err)[:200]
    assert err.cause == "from-not-head"
    hold(parts(err), name)
    held = [err.detail["subject"], err.detail["from"], *err.detail["heads"]]
    assert all(len(v) <= TEXT_BOUND for v in held)


def test_a_reference_to_a_record_the_store_does_not_hold_names_a_kind_in_one_bounded_line(
    make_store,
):
    kinds = KindRegistry(
        [
            KindSpec(
                "Note",
                required={
                    "ref": Field(FieldType.ID, refers="Other\nkind" + "k" * sizes.FAR_OVER_TEXT)
                },
            ),
            KindSpec("Other", required={"x": TEXT}),
        ]
    )
    store = make_store(Declaration(kinds=kinds))
    err = caught(store.append, "Note", ref="0" * 32)
    assert isinstance(err, Refused)
    hold(parts(err), "Other\nkind" + "k" * sizes.FAR_OVER_TEXT)


def test_a_hook_that_returns_a_value_that_is_no_refusal_is_shown_by_its_type(make_store):
    store = make_store(hooks=[lambda record, store: Evil()])
    err = caught(store.append, "SignOff", over="x")
    assert isinstance(err, TypeError), repr(err)
    hold(parts(err), "Evil")


# ---- the store's integrity message and the problems


@pytest.mark.parametrize("key", READER_SITE)
def test_a_file_a_store_cannot_read_is_named_in_one_bounded_printable_line(make_store, key):
    name = READER_SITE[key]
    store = make_store()
    store.append("SignOff", over="x")
    (store.directory / f"{name}.ttl").write_text("x", encoding="utf-8")
    problems = store.verify()
    assert [p.kind for p in problems] == ["foreign"]
    err = caught(store.records)
    assert isinstance(err, StoreError)
    hold(parts(err), name)
    assert "1 problem(s)" in str(err)


# ---- the reconciliation findings and the fork error


def finding_texts(f: Finding) -> list[str]:
    return [f.found, f.where, f.required, f.message]


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_a_fork_finding_shows_the_subject_and_the_heads_in_one_bounded_printable_line(name):
    records = [change(name, name + "A"), change(name, name + "B")]
    (finding,) = reconcile_records(records, {name: None})
    assert finding.kind == "fork"
    hold(finding_texts(finding), name)


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_an_orphan_finding_shows_the_name_in_one_bounded_printable_line(name):
    (finding,) = reconcile_records([change(name, "open")], {})
    assert finding.kind == "orphan-record"
    hold(finding_texts(finding), name)


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_an_unrecorded_status_finding_shows_names_in_one_bounded_printable_line(name):
    (finding,) = reconcile_records([change(name, name + "to")], {name: name + "page"})
    assert finding.kind == "unrecorded-status"
    hold(finding_texts(finding), name)
    hold(finding_texts(finding), name + "page", shown=False)
    (finding,) = reconcile_records([], {name: name + "page"}, initial=name + "initial")
    hold(finding_texts(finding), name)


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_a_fork_error_shows_the_subject_and_the_statuses_in_one_bounded_printable_line(name):
    heads = (change(name, name + "A"), change(name, name + "B"))
    hold([str(ForkError(Fork(name, heads)))], name)
    err = caught(current_status, list(heads), name)
    assert isinstance(err, ForkError)
    hold(parts(err), name)


# ---- the ledger


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_a_waiver_whose_instant_is_not_written_canonically_is_shown_as_one_bounded_printable_line(
    make_store, name
):
    class W:
        constraint, subject, justification, by = "c", "s", "j", "alice"
        at, expires, id = "2026-01-01T00:00:00Z", None, "id"

    err = caught(RecordLedger(make_store(), lambda *a: a).append, W)
    assert isinstance(err, Refused)
    hold(parts(err), "2026-01-01T00:00:00Z")


# ---- the command's lines


def run(*argv, **more):
    out, err = io.StringIO(), io.StringIO()
    code = cmd.main(
        list(argv),
        env={},
        git_config=lambda key: None,
        os_user=lambda: "osuser",
        clock=lambda: datetime(2026, 1, 1, tzinfo=UTC),
        stdout=out,
        stderr=err,
        **more,
    )
    return code, out.getvalue(), err.getvalue()


def lines_hold(text: str, name: str, *, shown: bool = True) -> None:
    lines = text.split("\n")
    for line in lines:
        assert len(line) <= TEXT_BOUND, len(line)
        assert printable_line(line), repr(line[:80])
    if shown:
        assert any(shown_name(name) in line or shown_repr(name) in line for line in lines), text[
            :400
        ]


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_the_check_lines_show_a_hostile_page_name_in_bounded_printable_lines(tmp_path, name):
    cmd.init_store(tmp_path)
    code, out, err = run("check", "--vault", str(tmp_path), pages={name: name + "x"}, initial=name)
    assert code == cmd.EXIT_FINDING, (code, out[:200], err[:200])
    lines_hold(out, name)
    assert out.count("\n") == 3, out[:300]  # the finding and its two fixes, one line each


# a store is made at each of these paths, so each is an accepted text: never pruned
@pytest.mark.parametrize("key", READER_NAMES)
def test_the_command_shows_a_hostile_vault_path_and_file_name_in_bounded_printable_lines(
    tmp_path, key
):
    name = NAMES[key]
    vault = tmp_path / name
    code, out, err = run("check", "--vault", str(vault))
    assert code == cmd.EXIT_NO_STORE
    lines_hold(out, str(vault))
    code, out, err = run("init", "--vault", str(vault))
    assert code == cmd.EXIT_OK
    lines_hold(out, str(cmd.store_directory(vault)))
    code, out, err = run("sign-off", "--vault", str(tmp_path / (name + "none")), "--over", "x")
    assert code == cmd.EXIT_REFUSED
    lines_hold(err, str(cmd.store_directory(tmp_path / (name + "none"))))
    (cmd.store_directory(vault) / f"{name}.ttl").write_text("x", encoding="utf-8")
    code, out, err = run("check", "--vault", str(vault))
    assert code == cmd.EXIT_FINDING
    lines_hold(out, name)


# each actor is accepted (the append is made): never pruned
@pytest.mark.parametrize("key", [k for k in TEXT_NAMES if k != "long"])
def test_the_line_that_reports_an_append_shows_a_hostile_actor_in_one_bounded_printable_line(
    tmp_path, key
):
    name = NAMES[key]
    cmd.init_store(tmp_path)
    code, out, err = run("sign-off", "--vault", str(tmp_path), "--over", "x", "--actor", name)
    assert code == cmd.EXIT_OK, (out, err)
    lines_hold(out, name)
    assert out.count("\n") == 1


@pytest.mark.parametrize("key", TEXT_LINE_SITE)
def test_the_line_of_a_refusal_is_bounded_and_one_printable_line(tmp_path, key):
    name = TEXT_LINE_SITE[key]
    cmd.init_store(tmp_path)
    code, out, err = run(
        "status-change", "--vault", str(tmp_path), "--subject", name, "--to", "x", "--from", name
    )
    assert code == cmd.EXIT_REFUSED, (out, err)
    lines_hold(err, name)
    assert err.count("\n") == 1


@pytest.mark.parametrize("key", SINCE_SITE)
def test_a_since_that_names_no_copy_is_shown_as_one_bounded_printable_line(tmp_path, key):
    name = SINCE_SITE[key][: sizes.LONG_TEXT]
    cmd.init_store(tmp_path)
    try:
        code, out, err = run("check", "--vault", str(tmp_path), "--since", name)
    except OSError as stop:  # a name too long for the file system is no directory
        pytest.fail(repr(stop)[:200])
    assert code == cmd.EXIT_SINCE, (code, out[:200], err[:200])
    lines_hold(err, name, shown=False)
    assert err.count("\n") == 1


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_a_finding_built_by_anyone_holds_its_three_texts_bounded_and_on_one_line(name):
    """The finding is a choke point of its own: a pairing that builds one with a hostile text holds it bounded."""
    finding = Finding("fork", "s", (), name, name, name, ())
    hold([finding.found, finding.where, finding.required, finding.message], "", shown=False)
    clean = Finding("fork", "s", (), "f", "w", "r", ())
    assert (clean.found, clean.where, clean.required) == ("f", "w", "r")
    assert clean.message == "fork: s: found: f; where: w; required: r"


@pytest.mark.parametrize("name", SITE.values(), ids=SITE)
def test_a_store_error_built_by_anyone_holds_its_message_bounded_and_on_one_line(name):
    for error in (StoreError, AlteredRecord):
        hold([str(error(name))], "", shown=False)
    assert str(StoreError("a short message")) == "a short message" and str(StoreError()) == ""


# ---- the routing check: each site echoes the formatter's own writing of the name, in the place it echoes it


def refusal(err) -> dict[str, str]:
    assert isinstance(err, Refused | StoreError | ValueError | TypeError | ForkError), repr(err)[
        :200
    ]
    if isinstance(err, Refused):
        return {"found": err.found, "where": err.where, "required": err.required}
    return {"message": str(err)}


def finding(f: Finding) -> dict[str, str]:
    return {"found": f.found, "where": f.where, "required": f.required}


def statuses(make_store, name):
    return make_store(Declaration(statuses=lambda subject: {"ok", name}))


def carried(make_store, name):
    store = make_store()
    store.append("Renaming", **{"from": name}, to=name + "2", how="carries")
    return store


def headed(make_store, name):
    store = make_store()
    store.status_change(name, name + "1")
    return store


def unreadable(make_store, name):
    store = make_store()
    store.append("SignOff", over="x")
    (store.directory / f"{name}.ttl").write_text("x", encoding="utf-8")
    return store


def each_line(text: str) -> list[dict[str, str]]:
    """Each line of `text`, every one of which echoes the name (a finding on the record and its fixes)."""
    return [{"out": line} for line in text.split("\n") if line] or [{}]


def command(tmp_path, *argv, **more) -> dict[str, str]:
    cmd.init_store(tmp_path)
    _code, out, err = run(*argv, **more)
    return {"out": out, "err": err}


ROUTES = {  # site: (the text it runs, what it echoes of it, the places it echoes it in)
    "an unknown kind": (SITE, lambda n: n, lambda n, s, t: [refusal(caught(build, KINDS, n, {"at": AT}))]),
    "a field the kind does not have": (
        SITE, lambda n: n, lambda n, s, t: [refusal(caught(build, KINDS, "Waiver", waiver(**{n: "x"})))],
    ),
    "a value outside the choices": (
        TEXT_SITE, lambda n: n,
        lambda n, s, t: [refusal(caught(build, KINDS, "Renaming", {"at": AT, "from": "a", "to": "b", "how": n}))],
    ),
    "a value with a control character outside the choices": (
        SITE, lambda n: n,
        lambda n, s, t: [refusal(caught(build, KINDS, "Renaming", {"at": AT, "from": "a", "to": "b", "how": n}))],
    ),
    "a text with a control character": (
        SITE, lambda n: n + "\x00",
        lambda n, s, t: [refusal(caught(build, KINDS, "Waiver", waiver(subject=n + "\x00")))],
    ),
    "a value that is not an id": (
        SITE, lambda n: n,
        lambda n, s, t: [
            refusal(caught(build, KINDS, "Participation", {"at": AT, "who": "w", "role": "r", "signoff": n}))
        ],
    ),
    "a list of ids with a bad member": (
        SITE, lambda n: n,
        lambda n, s, t: [
            refusal(caught(build, KINDS, "StatusChange", {"at": AT, "subject": "s", "to": "t", "after": raw}))
            for raw in (n, ["0" * 32, n])
        ],
    ),
    "an instant that is not one": (
        SITE, lambda n: n,
        lambda n, s, t: [
            refusal(caught(normalise_instant, n)), refusal(caught(build, KINDS, "Waiver", waiver(expires=n)))
        ],
    ),
    "a kind or field name that is not plain": (
        SITE, lambda n: n + "-",
        lambda n, s, t: [
            refusal(caught(KindRegistry, [KindSpec(n + "-", required={})])),
            refusal(caught(KindRegistry, [KindSpec("Ok", required={n + "-": TEXT})])),
        ],
    ),
    "a record the registry does not know": (
        SITE, lambda n: n,
        lambda n, s, t: [
            refusal(caught(to_turtle, Record(n, {"at": AT}))),
            refusal(caught(to_turtle, Record("Waiver", {"at": AT, n: "x"}))),
        ],
    ),
    "a file that holds a hostile name": (
        READER_SITE, lambda n: n,
        lambda n, s, t: [
            refusal(caught(from_turtle, text))
            for text in (
                turtle(kind=uchars(n)),
                turtle("StatusChange", "after", f"<urn:byoo:rec/{uchars(n)}>"),
                turtle("Waiver", "expires", f'"{uchars(n)}"', XSD_TIME),
            )
        ],
    ),
    "a file that holds a hostile field name": (
        READER_SITE, lambda n: "urn:byoo:" + n, lambda n, s, t: [refusal(caught(from_turtle, turtle(pred=uchars(n))))],
    ),
    "a status outside the declared set": (
        TEXT_SITE, lambda n: n, lambda n, s, t: [refusal(caught(statuses(s, n).status_change, n, n + "!"))],
    ),
    "a name a renaming carried away": (
        TEXT_SITE, lambda n: n, lambda n, s, t: [refusal(caught(carried(s, n).status_change, n, "x"))],
    ),
    "a change with no from on a subject with a head": (
        TEXT_SITE, lambda n: n, lambda n, s, t: [refusal(caught(headed(s, n).status_change, n, "x"))],
    ),
    "a file a store cannot read": (
        READER_SITE, lambda n: n, lambda n, s, t: [refusal(caught(unreadable(s, n).records))],
    ),
    "a fork finding": (
        SITE, lambda n: n,
        lambda n, s, t: [finding(f) for f in reconcile_records([change(n, n + "A"), change(n, n + "B")], {n: None})],
    ),
    "an orphan finding": (
        SITE, lambda n: n, lambda n, s, t: [finding(f) for f in reconcile_records([change(n, "open")], {})],
    ),
    "an unrecorded status finding": (
        SITE, lambda n: n,
        lambda n, s, t: [
            *(finding(f) for f in reconcile_records([change(n, n + "to")], {n: n + "page"})),
            *(finding(f) for f in reconcile_records([], {n: n + "page"}, initial=n + "initial")),
        ],
    ),
    "a fork error": (
        SITE, lambda n: n,
        lambda n, s, t: [
            {"message": str(ForkError(Fork(n, (change(n, n + "A"), change(n, n + "B")))))},
            refusal(caught(current_status, [change(n, n + "A"), change(n, n + "B")], n)),
        ],
    ),
    "the check lines": (
        SITE, lambda n: n,
        lambda n, s, t: each_line(command(t, "check", "--vault", str(t), pages={n: n + "x"}, initial=n)["out"]),
    ),
    "the line of a refusal": (
        TEXT_LINE_SITE, lambda n: n,
        lambda n, s, t: [command(t, "status-change", "--vault", str(t), "--subject", n, "--to", "x", "--from", n)],
    ),
    "a since that names no copy": (
        SINCE_SITE, lambda n: n[: sizes.LONG_TEXT],
        lambda n, s, t: [command(t, "check", "--vault", str(t), "--since", n[: sizes.LONG_TEXT])],
    ),
    "a finding built by anyone": (
        SITE, lambda n: n, lambda n, s, t: [finding(Finding("fork", "s", (), n, n, n, ()))],
    ),
    "a store error built by anyone": (
        SITE, lambda n: n, lambda n, s, t: [{"message": str(error(n))} for error in (StoreError, AlteredRecord)],
    ),
}  # fmt: skip
PLACES = {  # the place each site echoes the name in
    "an unknown kind": "found",
    "a field the kind does not have": "found",
    "a value outside the choices": "found",
    "a value with a control character outside the choices": "found",
    "a text with a control character": "found",
    "a value that is not an id": "found",
    "a list of ids with a bad member": "found",
    "an instant that is not one": "found",
    "a kind or field name that is not plain": "message",
    "a record the registry does not know": "message",
    "a file that holds a hostile name": "message",
    "a file that holds a hostile field name": "message",
    "a status outside the declared set": "where",
    "a name a renaming carried away": "where",
    "a change with no from on a subject with a head": "where",
    "a file a store cannot read": "message",
    "a fork finding": "found",
    "an orphan finding": "found",
    "an unrecorded status finding": "found",
    "a fork error": "message",
    "the check lines": "out",
    "the line of a refusal": "err",
    "a since that names no copy": "err",
    "a finding built by anyone": "found",
    "a store error built by anyone": "message",
}


@pytest.mark.parametrize(
    ("site", "name"),
    [
        pytest.param(s, n, id=f"{s}-{k}")
        for s, (texts, _, _) in ROUTES.items()
        for k, n in texts.items()
    ],
)
def test_each_site_echoes_the_formatters_own_writing_of_the_name(
    site, name, make_store, tmp_path, monkeypatch
):
    """The site shows the name through `byoo.shown`, in the place it echoes it: the formatter's writing of the name
    (marked by the spy) is there, not a writing of the site's own beside some other text the formatter wrote, and each
    part the site gives holds no trace of the name but the formatter's writing of it."""
    _, shown_of, places = ROUTES[site]
    tagged(monkeypatch)
    for got in places(name, make_store, tmp_path):
        stray = {k: untagged(v, shown_of(name)) for k, v in got.items()}
        assert not any(stray.values()), (
            site,
            {k: ascii(v[:120]) for k, v in got.items() if stray[k]},
        )
        held = sorted(k for k, v in got.items() if echoed(v, shown_of(name)))
        assert PLACES[site] in held, (site, held, {k: ascii(v[:120]) for k, v in got.items()})

"""Every text of the coupling package that echoes a name or a value is shown through `byoo.shown`: whatever name a
declaration or a status source holds, the reason or the message is at most the documented bound (`TEXT_BOUND`
characters in each part), is one printable line (no newline, escape, bidirectional control or lone surrogate is
written raw), and holds the name as the formatter shows it (`shown_name`, or `shown_repr` where a text was shown
with `!r`: escaped, its first 1000 characters and its length when longer).

One case for each echo site of the package: the reasons RR-56 to RR-68 of `verify_couplings`, the refusals of the
evaluator (a second law on a constraint, two status types, a hypothetical status outside the set, a missing
status source, a recorded status outside the set), `derive_status` and `HypotheticalRefused`. Each case builds the
declaration with one hostile name at one place and asserts the texts of that site. The names: one text holding a
newline, an escape, a NUL, a right-to-left override, bidirectional controls, a C1 control, a line separator, a lone
surrogate and an astral character, then 10^6 characters; and an astral character alone. Each site is also checked
to hand the name to the formatter.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import types
import unicodedata
from dataclasses import replace
from typing import ClassVar

import pytest
from support.hostile import (
    HOSTILE_TEXTS,
    TAG,
    bypassed,
    combined,
    formatter_spy,
    shown_through_formatter,
)

from byoo.coupling import (
    Coupling,
    CouplingError,
    Evaluator,
    Facts,
    Finding,
    HypotheticalRefused,
    OwnConstraint,
    Reason,
    StatusSet,
    TierSet,
    derive_status,
    verify_couplings,
)
from byoo.shown import TEXT_BOUND, shown_name, shown_repr

from .shelf import FACTS, TYPE, ladder, threshold

# Each site runs one text that holds every hostile part (`combined`) and "astral", which is printable and shown
# unchanged; the full set of hostile texts runs once at the formatter (tests/shown/test_shown_echo_differential.py).
KEPT = {"combined": combined(), "astral": HOSTILE_TEXTS["astral"]}


def routed(parts, text, given=None, also=()) -> bool:
    """Each part on its own holds `text` (or a short id the site built from it, `also`) only as the formatter
    returned it; and the first characters of the text as the caller gave it (`given`, by default `text`) stand in
    it only where the formatter returned them (the tag, a short id or prefix between), never raw or as `ascii` writes
    them. One part shows it. Call it while `formatter_spy` is on."""
    parts, forms = list(parts), (text, *also)
    short = (text if given is None else given)[:8]
    written = "".join(c if c.isprintable() else ascii(c)[1:-1] for c in short)
    traces = {short, ascii(short)[1:-1]} - {written}
    returned = re.compile(re.escape(TAG) + r"[\w:-]{0,12}" + re.escape(written))
    return all(
        any(not bypassed(p, f) for f in forms)
        and not any(t in p for t in traces)
        and p.count(written) == len(returned.findall(p))
        for p in parts
    ) and any(shown_through_formatter(p, f) for p in parts for f in forms)


BIDI = set("\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")


def printable_line(text: str) -> bool:
    """No character that would break a line or drive a terminal: a control, a surrogate, a line or paragraph
    separator, a bidirectional control."""
    return not any(
        unicodedata.category(ch) in ("Cc", "Cs", "Zl", "Zp") or ch in BIDI for ch in text
    )


def hold(texts, name) -> None:
    """Each text is at most the bound and one printable line, and one of them holds the name as shown."""
    texts = list(texts)
    assert texts
    for t in texts:
        assert isinstance(t, str)
        assert len(t) <= TEXT_BOUND, len(t)
        assert printable_line(t), repr(t[:80])
    forms = (shown_name(name), shown_repr(name))
    assert any(form in t for t in texts for form in forms), [t[:200] for t in texts]


def parts(reasons) -> list[str]:
    out = []
    for r in reasons:
        out += [r.found, r.where, r.required]
    return out


def with_status_names(*names: str) -> Facts:
    return replace(FACTS, statuses={TYPE: StatusSet(names)})


def with_tiers(*names: str) -> Facts:
    return replace(FACTS, tiers=TierSet(names))


def reasons_of(couplings, facts=FACTS, code=None):
    got = verify_couplings(couplings, facts)
    if code is not None:
        assert code in {r.id for r in got}, [r.id for r in got]
        got = tuple(r for r in got if r.id == code)
    return got


CASES = {}


def site(label):
    def register(fn):
        CASES[label] = fn
        return fn

    return register


@site("RR-56 id")
def _(n):
    return parts(
        reasons_of((threshold("c1", "bud", id=n), threshold("c3", "bud", id=n)), code="RR-56")
    )


@site("RR-61 kind")
def _(n):
    return parts(reasons_of((replace(threshold("c1", "bud"), kind=n),), code="RR-61"))


@site("RR-62 direction")
def _(n):
    return parts(reasons_of((replace(threshold("c1", "bud"), direction=n),), code="RR-62"))


@site("RR-62 where holds the id")
def _(n):
    return parts(reasons_of((replace(threshold("c1", "bud", id=n), direction="x"),), code="RR-62"))


@site("RR-63 where holds the id")
def _(n):
    return parts(reasons_of((replace(threshold("c1", "bud", id=n), reason=""),), code="RR-63"))


@site("RR-57 threshold constraint")
def _(n):
    return parts(reasons_of((threshold(n, "bud"),), code="RR-57"))


@site("RR-57 aggregate constraint")
def _(n):
    agg = Coupling("ag", "aggregate", n, TYPE, "least advanced", tier="flag")
    return parts(reasons_of((agg,), code="RR-57"))


@site("RR-58 status type")
def _(n):
    return parts(reasons_of((replace(threshold("c1", "bud"), status_type=n),), code="RR-58"))


@site("RR-59 threshold")
def _(n):
    return parts(reasons_of((threshold("c1", n),), code="RR-59"))


@site("RR-59 the set's names")
def _(n):
    return parts(reasons_of((threshold("c1", "zz9"),), with_status_names(n, "b"), "RR-59"))


@site("RR-59 rung status")
def _(n):
    return parts(reasons_of((ladder("c1", [(n, "note")]),), code="RR-59"))


@site("RR-59 rung status, the set's names")
def _(n):
    return parts(reasons_of((ladder("c1", [("zz9", "note")]),), with_status_names(n, "b"), "RR-59"))


@site("RR-60 aggregate tier")
def _(n):
    agg = Coupling("ag", "aggregate", "d1", TYPE, "least advanced", tier=n)
    return parts(reasons_of((agg,), code="RR-60"))


@site("RR-60 aggregate tier, the tiers' names")
def _(n):
    agg = Coupling("ag", "aggregate", "d1", TYPE, "least advanced", tier="zz9")
    return parts(reasons_of((agg,), with_tiers(n, "note"), "RR-60"))


@site("RR-60 rung tier")
def _(n):
    return parts(reasons_of((ladder("c1", [("sprout", n)]),), code="RR-60"))


@site("RR-60 rung tier, the tiers' names")
def _(n):
    return parts(reasons_of((ladder("c1", [("sprout", "zz9")]),), with_tiers(n, "note"), "RR-60"))


@site("RR-67 constraint")
def _(n):
    facts = replace(FACTS, derived=frozenset({n}), written_by={n: ("a1",)})
    agg = Coupling("ag", "aggregate", n, TYPE, "least advanced", tier="flag")
    return parts(reasons_of((agg,), facts, "RR-67"))


@site("RR-67 action")
def _(n):
    facts = replace(FACTS, written_by={"d1": (n,)})
    agg = Coupling("ag", "aggregate", "d1", TYPE, "least advanced", tier="flag")
    return parts(reasons_of((agg,), facts, "RR-67"))


@site("RR-64 tier names")
def _(n):
    facts = replace(
        FACTS, tiers=TierSet((n, "m", "z")), constraints={"c1": OwnConstraint("z", "soft")}
    )
    return parts(reasons_of((ladder("c1", [("bud", n)]),), facts, "RR-64"))


@site("RR-64 own tier name")
def _(n):
    facts = replace(FACTS, tiers=TierSet(("a", n)), constraints={"c1": OwnConstraint(n, "soft")})
    return parts(reasons_of((ladder("c1", [("bud", "a")]),), facts, "RR-64"))


@site("RR-64 where holds the rung status and the ladder id")
def _(n):
    facts = with_status_names(n, "bud")
    return parts(reasons_of((ladder("c1", [(n, "block")], id=n),), facts, "RR-64"))


@site("RR-68 tier and constraint")
def _(n):
    facts = replace(
        FACTS,
        tiers=TierSet(("block", n)),
        constraints={n: OwnConstraint("block", "hard")},
    )
    return parts(reasons_of((ladder(n, [("seed", n)]),), facts, "RR-68"))


@site("RR-65 status and ladder id")
def _(n):
    facts = with_status_names(n, "bud")
    return parts(reasons_of((ladder("c1", [(n, None), (n, "note")], id=n),), facts, "RR-65"))


@site("RR-66 rung status and threshold")
def _(n):
    facts = with_status_names("seed", n, "bloom")
    return parts(
        reasons_of((threshold("c1", n, id="t"), ladder("c1", [(n, None)], id=n)), facts, "RR-66")
    )


CASES = types.MappingProxyType(CASES)  # filled once, by the registrations above: a later one raises


@pytest.mark.parametrize("label", sorted(CASES))
@pytest.mark.parametrize("name", KEPT.values(), ids=KEPT)
def test_a_reason_shows_a_name_as_the_formatter_does(label, name):
    """RR-56 to RR-68: each part of each reason is at most the bound, one printable line, and holds the name as
    shown (escaped; a long name by its first 1000 characters and its length)."""
    hold(CASES[label](name), name)


ROUTED = KEPT["combined"]
IDS = (f"th-{ROUTED}", f"ld-{ROUTED}")  # the ids the shelf builds from a constraint's name


@pytest.mark.parametrize("label", sorted(CASES))
def test_a_reason_hands_the_name_to_the_formatter(label, monkeypatch):
    """A part of the reason holds the name as the formatter returned it: a site that writes it by code of its own
    fails here."""
    formatter_spy(monkeypatch)
    assert routed(CASES[label](ROUTED), ROUTED, also=IDS), label


# ---- the evaluator, derive_status and the hypothetical refusal

MESSAGES = {}


def message(label):
    def register(fn):
        MESSAGES[label] = fn
        return fn

    return register


def raised(call, kind=ValueError):
    """The error `call` raises; a method of a hostile value that ran is an assertion failure, not an error."""
    try:
        with pytest.raises(kind) as e:
            call()
    except RuntimeError as run:
        raise AssertionError(f"a method of the value ran: {run}") from run
    return e.value


def facts_with(constraint: str, status_names=("seed", "sprout", "bud", "bloom")) -> Facts:
    return replace(
        FACTS,
        statuses={TYPE: StatusSet(tuple(status_names))},
        constraints={**FACTS.constraints, constraint: OwnConstraint("flag", "soft")},
    )


@message("a second law of a kind on one constraint")
def _(n):
    couplings = (threshold(n, "bud", id="a"), threshold(n, "sprout", id="b"))
    return [str(raised(lambda: Evaluator(couplings, facts_with(n))))]


@message("two status types on one constraint")
def _(n):
    facts = replace(
        facts_with(n),
        statuses={TYPE: StatusSet(("seed", "bud")), "other": StatusSet(("x", "y"))},
    )
    other = replace(ladder(n, [("x", "note")], id="l"), status_type="other")
    return [str(raised(lambda: Evaluator((threshold(n, "bud", id="t"), other), facts)))]


@message("no status source, constraint and record")
def _(n):
    ev = Evaluator((threshold(n, "bud"),), facts_with(n))
    return [str(raised(lambda: ev.evaluate([Finding(n, n)])))]


@message("a recorded status outside the set")
def _(n):
    ev = Evaluator((threshold("c1", "bud"),), FACTS)
    return [str(raised(lambda: ev.evaluate([Finding("c1", "r1")], lambda _r: n)))]


@message("a recorded status outside a set that holds the name")
def _(n):
    facts = facts_with("c1", ("seed", n, "bud"))
    ev = Evaluator((threshold("c1", "bud"),), facts)
    return [str(raised(lambda: ev.evaluate([Finding("c1", "r1")], lambda _r: "zz9")))]


@message("a recorded status of a record that holds the name")
def _(n):
    ev = Evaluator((threshold("c1", "bud"),), FACTS)
    return [str(raised(lambda: ev.evaluate([Finding("c1", n)], lambda _r: "zz9")))]


@message("a hypothetical status outside the set (status)")
def _(n):
    ev = Evaluator((threshold("c1", "bud"),), FACTS)
    return [
        str(
            raised(
                lambda: ev.evaluate([Finding("c1", "r1")], None, as_if=("r1", n)),
                HypotheticalRefused,
            )
        )
    ]


@message("a hypothetical status outside the set (record)")
def _(n):
    ev = Evaluator((threshold("c1", "bud"),), FACTS)
    return [
        str(
            raised(
                lambda: ev.evaluate([Finding("c1", n)], None, as_if=(n, "zz9")), HypotheticalRefused
            )
        )
    ]


@message("a hypothetical status outside the set (the set's names)")
def _(n):
    facts = facts_with("c1", ("seed", n))
    ev = Evaluator((threshold("c1", "seed"),), facts)
    return [
        str(
            raised(
                lambda: ev.evaluate([Finding("c1", "r1")], None, as_if=("r1", "zz9")),
                HypotheticalRefused,
            )
        )
    ]


@message("a hypothetical status in another type's set")
def _(n):
    facts = replace(
        facts_with("c1"),
        statuses={TYPE: StatusSet(("seed", "bud")), "other": StatusSet((n, "y"))},
        constraints={
            "c1": OwnConstraint("flag", "soft"),
            "c2": OwnConstraint("block", "hard"),
        },
    )
    other = replace(threshold("c2", "y", id="o"), status_type="other")
    ev = Evaluator((threshold("c1", "bud", id="t"), other), facts)
    return [
        str(
            raised(lambda: ev.evaluate([Finding("c1", n)], None, as_if=(n, n)), HypotheticalRefused)
        )
    ]


@message("derive_status: a status outside the set")
def _(n):
    return [str(raised(lambda: derive_status(StatusSet(("a", "b")), [n])))]


@message("derive_status: the set's names")
def _(n):
    return [str(raised(lambda: derive_status(StatusSet((n, "b")), ["zz9"])))]


@message("the error of an invalid declaration (the reason's own text)")
def _(n):
    with pytest.raises(CouplingError) as e:
        Evaluator((threshold("c1", n),), FACTS)
    return [str(e.value)]


MESSAGES = types.MappingProxyType(
    MESSAGES
)  # filled once, by the registrations above: a later one raises


@pytest.mark.parametrize("label", sorted(MESSAGES))
@pytest.mark.parametrize("name", KEPT.values(), ids=KEPT)
def test_a_message_shows_a_name_as_the_formatter_does(label, name):
    """The messages of the evaluator and of `derive_status`: at most the bound, one printable line, holding the
    name as shown."""
    hold(MESSAGES[label](name), name)


@pytest.mark.parametrize("label", sorted(MESSAGES))
def test_a_message_hands_the_name_to_the_formatter(label, monkeypatch):
    formatter_spy(monkeypatch)
    assert routed(MESSAGES[label](ROUTED), ROUTED, also=IDS), label


# ---- several long names in one text, and the shape of the whole


def test_several_long_names_in_one_reason_are_each_shown_and_the_whole_is_bounded():
    """A mutant that bounds only the first name, or only the whole, is caught: three distinct long names stand in
    one `where` and `required`, and each shows by its own head and length."""
    a, b, c = "a" * 10**6, "b" * 10**6, "c" * 10**6
    facts = replace(
        FACTS, tiers=TierSet((a, b, "z")), constraints={"c1": OwnConstraint("z", "soft")}
    )
    (r,) = reasons_of((ladder("c1", [("bud", a)], id=c),), facts, "RR-64")
    for part in (r.found, r.where):
        assert len(part) <= TEXT_BOUND and printable_line(part)
    assert shown_name(a) in r.found and shown_name(c) in r.where
    agg = Coupling("ag", "aggregate", "d1", TYPE, "least advanced", tier=b)
    facts = replace(facts, tiers=TierSet((a, c)))
    (r,) = reasons_of((agg,), facts, "RR-60")
    assert shown_name(b) in r.found and shown_name(a) in r.required and shown_name(c) in r.required
    assert len(r.required) <= TEXT_BOUND


def test_a_long_status_set_is_shown_by_its_first_names_within_the_bound():
    names = tuple(f"s{i}" for i in range(100_000))
    (r,) = reasons_of((threshold("c1", "zz9"),), with_status_names(*names), "RR-59")
    assert len(r.required) <= TEXT_BOUND and r.required.startswith("members of ['s0', 's1', ")
    assert "first 3900 shown" in r.required and "'s99999'" not in r.required
    err = raised(lambda: derive_status(StatusSet(names), ["zz9"]))
    assert len(str(err)) <= TEXT_BOUND and str(err).startswith(
        "status 'zz9' is not in the set ('s0'"
    )


def test_reason_bounds_its_parts_when_built_directly():
    """The reason is the choke point of its own parts: a long or odd text is bounded whoever builds it."""
    r = Reason("RR-1", "x" * 10**6, "a\nb\x1b", "ok")
    assert len(r.found) <= TEXT_BOUND and r.where == "a\\nb\\x1b" and r.required == "ok"
    assert len(str(r)) <= 3 * TEXT_BOUND + 100 and "\n" not in str(r)


def test_a_reason_within_the_bound_is_unchanged():
    r = Reason("RR-1", "status 'x'", "coupling constraint c1", "members of ['a', 'b']")
    assert (r.found, r.where, r.required) == (
        "status 'x'",
        "coupling constraint c1",
        "members of ['a', 'b']",
    )
    assert str(r) == (
        "RR-1: found status 'x'; where coupling constraint c1; required members of ['a', 'b']"
    )


def test_real_texts_are_worded_as_before():
    """The words of ordinary declarations are byte for byte what they were."""
    (r,) = reasons_of((threshold("c1", "s7"),), code="RR-59")
    assert (r.found, r.where, r.required) == (
        "status 's7'",
        "coupling constraint th-c1",
        "members of ['seed', 'sprout', 'bud', 'bloom']",
    )
    (r,) = reasons_of((ladder("c1", [("sprout", "t5")]),), code="RR-60")
    assert (r.found, r.where, r.required) == (
        "tier 't5'",
        "rung sprout of ladder ld-c1",
        "a declared tier of ['block', 'flag', 'note']",
    )
    err = raised(lambda: derive_status(StatusSet(("a", "b")), ["c"]))
    assert str(err) == "status 'c' is not in the set ('a', 'b')"
    ev = Evaluator((threshold("c1", "bud"),), FACTS)
    err = raised(lambda: ev.evaluate([Finding("c1", "r1")], lambda _r: "zz"))
    assert str(err) == ("recorded status 'zz' of r1 is not in ['seed', 'sprout', 'bud', 'bloom']")
    err = raised(lambda: ev.evaluate([Finding("c1", "r1")]))
    assert str(err) == "a status source is needed to grade c1 on r1"
    err = raised(
        lambda: ev.evaluate([Finding("c1", "r1")], None, as_if=("r1", "zz")), HypotheticalRefused
    )
    assert str(err) == (
        "PC-19: found status 'zz'; where hypothetical status of r1; "
        "required a member of ['seed', 'sprout', 'bud', 'bloom']"
    )


# ---- a value that is not a name: its type, never its methods


class Hostile:
    """A status a caller's source returns: every method that would show it raises."""

    ran: ClassVar[list[str]] = []

    def __repr__(self):
        Hostile.ran.append("repr")
        raise RuntimeError("repr ran")

    def __str__(self):
        Hostile.ran.append("str")
        raise RuntimeError("str ran")

    def __format__(self, spec):
        Hostile.ran.append("format")
        raise RuntimeError("format ran")


def test_a_status_that_is_no_text_is_shown_by_its_type_and_none_of_its_methods_runs():
    Hostile.ran.clear()
    ev = Evaluator((threshold("c1", "bud"),), FACTS)
    err = raised(lambda: ev.evaluate([Finding("c1", "r1")], lambda _r: Hostile()))
    assert "recorded status Hostile of r1" in str(err)
    err = raised(
        lambda: ev.evaluate([Finding("c1", "r1")], None, as_if=("r1", Hostile())),
        HypotheticalRefused,
    )
    assert "found status Hostile;" in str(err)
    err = raised(lambda: derive_status(StatusSet(("a", "b")), [Hostile()]))
    assert str(err).startswith("status Hostile is not in")
    assert Hostile.ran == []


def test_a_declared_name_that_is_no_text_is_shown_by_its_type_and_does_not_raise():
    """The formatter's rule (a name that is not a text shows as its type); the declared name kinds are
    another unit's (a name that is not a text is not refused here)."""
    Hostile.ran.clear()
    coupling = replace(threshold("c1", "bud"), status_type=Hostile(), kind="waive")
    try:
        got = verify_couplings((coupling,), FACTS)
    except RuntimeError as run:
        raise AssertionError(f"a method of the value ran: {run}") from run
    assert any("Hostile" in r.found for r in got if r.id == "RR-58")
    assert Hostile.ran == []


# ---- the hypothetical tie order: the same words whatever the hash seed

ORDER = """
import sys
from byoo.coupling import Coupling, Evaluator, Facts, Finding, OwnConstraint, StatusSet, TierSet, HypotheticalRefused

facts = Facts(
    statuses={"A": StatusSet(("a", "b")), "B": StatusSet(("c", "d"))},
    tiers=TierSet(("block", "flag")),
    constraints={"c1": OwnConstraint("flag", "soft"), "c2": OwnConstraint("flag", "soft")},
)
def law(constraint, type_):
    return Coupling(id="t-" + constraint, kind="threshold", constraint=constraint, status_type=type_,
                    threshold="b" if type_ == "A" else "d", reason="r")
ev = Evaluator((law("c1", "A"), law("c2", "B")), facts)
try:
    ev.evaluate([Finding("c1", "r")], None, as_if=("r", "zz"))
except HypotheticalRefused as e:
    print(e.reason.required)
"""


def test_the_required_statuses_of_a_hypothetical_refusal_are_in_the_same_order_whatever_the_hash_seed():
    """Names of two status types share ranks: the order of equal ranks is the order the laws were declared, not
    the order of a set, which changes with the hash seed."""
    seen = set()
    for seed in ("0", "1", "2", "3", "4", "5", "6", "7"):
        out = subprocess.run(
            [sys.executable, "-c", ORDER],
            capture_output=True,
            text=True,
            timeout=10,
            env={**os.environ, "PYTHONHASHSEED": seed},
            check=True,
        )
        seen.add(out.stdout.strip())
    assert seen == {"a member of ['a', 'c', 'b', 'd']"}, seen

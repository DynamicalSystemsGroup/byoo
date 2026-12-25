"""Fixtures for the tests of work on sets (bulk, flags and sign-off, promotion, staleness); not a test module.

**Which pairing.** Neither real pairing declares what these functions need: neither SCAT's nor ANT's entry
marks a record type as a flag, working material, part of the deliverable or an interpretation with grounds,
and neither states a sign-off over a batch or a promotion as an act of its own (need SN-8 in
`docs/surface/needs.md`). So these tests run on the synthetic pairing, as the scope's "good enough" allows: the
`crates` pairing of `surface_kit`, extended here with what the four functions need. Its names share no word
with SCAT's, ANT's or the agentic list.

The extension, over the crates' roles (`keeper`, a person; `robot`, a machine) and stages (`yard`, `dock`):

- record types: `crate` (the deliverable; statuses `open`, `shut`, `shipped`), `scrap` (working material while
  `rough`, checked once `fair`), `remark` (a flag: a category, the record it is about, a before and an after)
  and `reading` (an interpretation resting on the records named in its `grounds`, and, for the claims variant,
  stating a claim that one crate is the heaviest);
- actions: `stow` (put a crate in place; the process refuses it on a `shut` or `shipped` crate, so reviewed
  work is never overwritten), `hoist` (as `stow`, but a trial by default and stamped by a person), `unstow`
  (take a crate away), `seal` (a status change `open` to `shut`, stamped by a person: the review),
  `check` (a scrap `rough` to `fair`), `endorse` (the sign-off by batch: one signature by a person over
  `params["records"]`), `lift` (the promotion: each named scrap becomes the crate `lifted-<scrap>`; a trial by
  default, stamped by a person) and `restate` (rewrite a reading);
- `SetMarks`, the installed pairing's marks part, which says which records are flags, working material, part
  of the deliverable, and interpretations with their grounds; `ClaimMarks` also states each reading's claim.

The installed pairing carries its marks part (`Installed.marks`, need SN-18). `SetStore` is the core's in-memory
store, which offers the two capabilities this work asks of a store (need SN-17: the state at each version of
the history and one conditional write of a whole set), with a count of whole writes beside it; `Lacking` is a
store that offers neither.
"""

from __future__ import annotations

import dataclasses
from collections.abc import Iterable, Mapping, Sequence
from typing import Any

from byoo_surface.layer import operations as ops
from byoo_surface.layer.memory import MemoryStore, MemoryView
from byoo_surface.layer.registry import Installed
from surface_kit import ANA, ROLES, bindings_for, clock, crate, surface

from byoo.assembly import Pairing
from byoo.assembly.domain import Constraint, DomainDeclaration, FieldDecl, TypeDecl
from byoo.assembly.pair import PairDeclaration
from byoo.assembly.tiers import TierDecl, TierDeclaration
from byoo.process import (
    Action,
    AdmissibilityEntry,
    Attachment,
    Attribute,
    Attribution,
    Citation,
    Direction,
    Effect,
    PermissionRule,
    PredicateKind,
    ProcessOntology,
    Role,
    RoleKind,
    StatusChange,
    StatusScheme,
    Transition,
)
from byoo.step import Finding, TrialCopy, WholeJudge
from byoo.tiers import WaiverRule

NAME = "crates"

STAMP = Attachment("stamp", Attribution.REQUIRED, lands=True, person_only=True, attests=True)
SIGN = Attachment("sign", Attribution.REQUIRED, lands=True, person_only=True, attests=True)
WORDS = Attachment("words", Attribution.REQUIRED, lands=True, person_only=True)

PROCESS = ProcessOntology(
    roles=(Role("keeper", RoleKind.PERSON), Role("robot", RoleKind.MACHINE)),
    unrecorded="nowhere",
    stages=("yard", "dock"),
    transitions=(
        Transition("arrive", "nowhere", "yard", PredicateKind.PERSON, "keeper", Direction.START),
        Transition("shift", "yard", "dock", PredicateKind.PERSON, "keeper", Direction.FORWARD),
    ),
    status_schemes=(
        StatusScheme(("crate",), ("open", "shut", "shipped"), "open"),
        StatusScheme(("scrap",), ("rough", "fair"), "rough"),
    ),
    status_changes=(
        StatusChange("seal", "open", "shut", "keeper"),
        StatusChange("check", "rough", "fair", "*"),
    ),
    actions=(
        Action("stow", Effect.RECORD, Attribution.REQUIRED, writes=("crate",), supports_trial=True),
        Action(
            "hoist",
            Effect.RECORD,
            Attribution.REQUIRED,
            writes=("crate",),
            attachments=(STAMP,),
            supports_trial=True,
            trial_default=True,
        ),
        Action("unstow", Effect.RECORD, Attribution.REQUIRED, writes=("crate",)),
        Action(
            "seal", Effect.STATUS, Attribution.REQUIRED, writes=("crate",), attachments=(STAMP,)
        ),
        Action("check", Effect.STATUS, Attribution.REQUIRED, writes=("scrap",)),
        # the sign-off appends its signature to X_P only and writes no record (PC-13, RR-84)
        Action("endorse", Effect.PROCESS_RECORD, Attribution.REQUIRED, attachments=(SIGN,)),
        # the waive action of the nudge tier (PC-29, RR-85): its words land in X_P
        Action("excuse", Effect.PROCESS_RECORD, Attribution.REQUIRED, attachments=(WORDS,)),
        Action(
            "lift",
            Effect.RECORD,
            Attribution.REQUIRED,
            writes=("scrap", "crate"),
            attachments=(STAMP,),
            supports_trial=True,
            trial_default=True,
        ),
        Action("restate", Effect.RECORD, Attribution.REQUIRED, writes=("reading",)),
    ),
    admissibility=(
        AdmissibilityEntry(
            "stow", status="shut", admit=False, reason="a shut crate stays as it is"
        ),
        AdmissibilityEntry("stow", status="shipped", admit=False, reason="a shipped crate is gone"),
        AdmissibilityEntry("stow"),
        AdmissibilityEntry(
            "hoist", status="shut", admit=False, reason="a shut crate stays as it is"
        ),
        AdmissibilityEntry("hoist"),
        AdmissibilityEntry("unstow"),
        AdmissibilityEntry("seal"),
        AdmissibilityEntry("check"),
        AdmissibilityEntry("endorse"),
        AdmissibilityEntry("lift", status="open", admit=False, reason="a crate is no scrap"),
        AdmissibilityEntry("lift"),
        AdmissibilityEntry("restate"),
        AdmissibilityEntry("excuse"),
    ),
    permissions=(
        PermissionRule("robot", "unstow", allow=False, reason="a keeper takes crates away"),
    ),
    attributes=(
        Attribute(
            "who-acts",
            "Both: a keeper, a person, seals, signs off and takes crates away; a robot, a machine, stows.",
            (
                Citation("role", ("keeper",)),
                Citation("role", ("robot",)),
                Citation("permission rule", ("robot", "unstow")),
            ),
        ),
        Attribute(
            "what-is-carried",
            "Hoisting, sealing and lifting carry a keeper's stamp; a sign-off carries one signature over a "
            "batch; an excuse carries the keeper's words.",
            (
                Citation("attachment", ("hoist", "stamp")),
                Citation("attachment", ("seal", "stamp")),
                Citation("attachment", ("endorse", "sign")),
                Citation("attachment", ("excuse", "words")),
            ),
        ),
        Attribute(
            "how-deep",
            "Findings are graded stop, which blocks, and nudge, which a keeper may excuse; a seal is the review.",
            (
                Citation("tier", ("stop",)),
                Citation("tier", ("nudge",)),
                Citation("waiver rule", ("nudge",)),
                Citation("status change", ("seal",)),
            ),
        ),
        Attribute(
            "what-is-signed",
            "A batch, by one signature of a person over the records named; hoists, seals and lifts by a stamp.",
            (
                Citation("attachment", ("endorse", "sign")),
                Citation("attachment", ("lift", "stamp")),
            ),
        ),
    ),
)

DOMAIN = DomainDeclaration(
    types=(
        TypeDecl(
            "crate",
            identity="by its name",
            fields=(FieldDecl("weight"), FieldDecl("colour"), FieldDecl("status")),
        ),
        TypeDecl(
            "scrap",
            identity="by its name",
            fields=(FieldDecl("weight"), FieldDecl("colour"), FieldDecl("status")),
        ),
        TypeDecl(
            "remark",
            identity="by its name",
            fields=(
                FieldDecl("category"),
                FieldDecl("record"),
                FieldDecl("before"),
                FieldDecl("after"),
            ),
        ),
        TypeDecl(
            "reading",
            identity="by its name",
            fields=(FieldDecl("text"), FieldDecl("grounds"), FieldDecl("claim")),
        ),
    ),
    constraints=(
        Constraint(
            "crate-weight", "field-presence", "stop", "hard", ("crate",), (("crate", "weight"),)
        ),
        Constraint(
            "crate-colour", "field-presence", "nudge", "soft", ("crate",), (("crate", "colour"),)
        ),
    ),
)

TIERS = TierDeclaration(
    (TierDecl("stop", True, False, False), TierDecl("nudge", False, True, False)),
    # PC-29: a waiver of a nudge lands through the step as an `excuse` whose parameters name the finding
    waiver_rules=(WaiverRule("nudge", "excuse", "words", None, "rule", "record"),),
)

PAIR = PairDeclaration(
    state_fields=(("crate", "status"), ("scrap", "status")),
    operations=frozenset({"stow", "hoist", "unstow", "endorse", "lift", "restate"}),
)

PAIRING = Pairing(PROCESS, DOMAIN, TIERS, PAIR)


def _stow(copy: TrialCopy, params: Mapping[str, Any]) -> None:
    copy.records[params["record"]] = dict(params["crate"])


def _unstow(copy: TrialCopy, params: Mapping[str, Any]) -> None:
    del copy.records[params["record"]]


def _status(copy: TrialCopy, params: Mapping[str, Any]) -> None:
    copy.records[params["record"]]["status"] = params["to"]


def _endorse(copy: TrialCopy, params: Mapping[str, Any]) -> None:
    return None


def lifted(scrap: str) -> str:
    return f"lifted-{scrap}"


def _lift(copy: TrialCopy, params: Mapping[str, Any]) -> None:
    for name in params["records"]:
        rec = copy.records.pop(name)
        copy.records[lifted(name)] = {
            "type": "crate",
            "status": "open",
            "weight": rec["weight"],
            "colour": rec["colour"],
        }


def _restate(copy: TrialCopy, params: Mapping[str, Any]) -> None:
    copy.records[params["record"]] = {**copy.records[params["record"]], **params["fields"]}


OPERATIONS = {
    "stow": _stow,
    "hoist": _stow,
    "unstow": _unstow,
    "seal": _status,
    "check": _status,
    "endorse": _endorse,
    "lift": _lift,
    "restate": _restate,
}


def findings_of(copy: TrialCopy) -> Iterable[Finding]:
    for name, rec in sorted(copy.records.items()):
        if rec.get("type") != "crate":
            continue
        if "weight" not in rec:
            yield Finding("constraint", "crate-weight", name, "stop", "hard", "no weight", "weight")
        if "colour" not in rec:
            yield Finding(
                "constraint", "crate-colour", name, "nudge", "soft", "no colour", "colour"
            )


def scrap(weight: Any = 2, colour: str = "grey", status: str = "rough") -> dict[str, Any]:
    return {"type": "scrap", "weight": weight, "colour": colour, "status": status}


def remark(category: str, record: str, before: Any, after: Any) -> dict[str, Any]:
    return {
        "type": "remark",
        "category": category,
        "record": record,
        "before": before,
        "after": after,
    }


def reading(text: str, grounds: Sequence[str], heaviest: str | None = None) -> dict[str, Any]:
    out: dict[str, Any] = {"type": "reading", "text": text, "grounds": list(grounds)}
    if heaviest is not None:
        out["claim"] = {"heaviest": heaviest}
    return out


def seed() -> TrialCopy:
    """Crates (`c1` to be reviewed), two flags of two categories, scraps rough and fair, three readings."""
    return TrialCopy(
        "yard",
        {
            "c1": crate(weight=4, colour="red"),
            "c2": crate(weight=5, colour="blue"),
            "c3": crate(weight=9, colour="green"),
            "c4": crate(weight=6, colour="black"),
            "q1": remark("spelling", "c2", "bleu", "blue"),
            "q2": remark("figure", "c3", 8, 9),
            "s1": scrap(status="fair"),
            "s2": scrap(weight=3, status="rough"),
            "r1": reading("c1 and c2 weigh nine together", ["c1", "c2"]),
            "r2": reading("c4 is lighter than c3", ["c3", "c4"]),
            "r3": reading("c3 is the heaviest crate", ["c3"], heaviest="c3"),
        },
    )


class SetMarks:
    """The marks part: which records are flags, working material, the deliverable, interpretations."""

    def flag(self, name: str, record: Mapping[str, Any]) -> tuple[str, str, Any, Any] | None:
        if record.get("type") != "remark":
            return None
        return (record["category"], record["record"], record["before"], record["after"])

    def working(self, name: str, record: Mapping[str, Any]) -> str | None:
        if record.get("type") == "scrap" and record.get("status") == "rough":
            return "a rough scrap is working material, not yet checked"
        return None

    def deliverable(self, name: str, record: Mapping[str, Any]) -> bool:
        return record.get("type") in {"crate", "reading"}

    def grounds(self, name: str, record: Mapping[str, Any]) -> tuple[str, ...] | None:
        if record.get("type") != "reading":
            return None
        return tuple(record["grounds"])


class ClaimMarks(SetMarks):
    """The marks part of a pairing that also states its readings' claims, as checkable statements."""

    def claim(self, name: str, record: Mapping[str, Any], copy: TrialCopy) -> bool | None:
        said = record.get("claim")
        if record.get("type") != "reading" or not said:
            return None
        weights = {
            n: r.get("weight", 0) for n, r in copy.records.items() if r.get("type") == "crate"
        }
        return bool(weights) and max(weights, key=lambda n: weights[n]) == said["heaviest"]


def installed(marks: Any = None, **changes) -> Installed:
    """The extended crates; `marks` None gives `SetMarks`, False gives no marks part at all."""
    base = Installed(
        name=NAME,
        pairing=PAIRING,
        operations=OPERATIONS,
        judge=WholeJudge(findings_of),
        versions={"process": "crates-process 1 with sets", "domain": "crates-domain 1 with sets"},
        enforce_deciders=True,
        seeds={"sets": seed},
        marks=None if marks is False else SetMarks() if marks is None else marks,
    )
    return dataclasses.replace(base, **changes)


# ---- the store -----------------------------------------------------------------------------------------


class SetView(MemoryView):
    """A view of a `SetStore`: the core's in-memory view as it is (its `replace_whole` included)."""


class SetStore(MemoryStore):
    """The core's in-memory store, with a count of its whole writes beside it.

    A whole write records the set's N acts at ONE version, as one commit of the git store holds them; the
    history is then N acts sharing a version. Staleness and a refusal's acts since a trial read history by
    version, so both shapes give the same answer
    (`test_staleness.py::test_R15_a_whole_set_and_the_same_acts_one_by_one_give_the_same_staleness`)."""

    def __init__(self) -> None:
        super().__init__()
        self.wholes = 0

    def open(self, instance: str) -> SetView:
        return SetView(self, instance)

    def _write_whole(self, *args, **kwargs) -> str:
        version = super()._write_whole(*args, **kwargs)
        self.wholes += 1
        return version


class LackingView(MemoryView):
    """A view that offers no whole write."""

    replace_whole = None  # type: ignore[assignment]


class Lacking(MemoryStore):
    """A store that offers neither the state by version nor a whole write: what the layer says of a store
    without them (`surface:no-past`, `surface:no-whole-write`)."""

    state_at = None  # type: ignore[assignment]

    def open(self, instance: str) -> LackingView:
        return LackingView(self, instance)


# ---- surfaces -------------------------------------------------------------------------------------------

assert ROLES[NAME] == ("keeper", "keeper", "robot")


def started(instance: str = "sets-1", *, marks: Any = None, store: Any = None, **changes):
    """A surface with the extended crates installed and one instance started from its seed by `ana`."""
    s = surface(
        installed(marks, **changes),
        bindings=bindings_for(NAME, instance),
        store=SetStore() if store is None else store,
    )
    got = ops.start(s.session(ANA, instance), NAME, "the first state", "sets")
    assert type(got).__name__ == "Admitted", got
    return s, instance


def land(s, who, instance, action, params, **attachments):
    """Land `action` with no trial, as `who`; the landing (asserted landed)."""
    got = ops.act(s.session(who, instance), action, "land", attachments=attachments, params=params)
    assert isinstance(got, ops.Landed), got
    return got


def held(s, instance):
    """Everything the store holds for the instance: version, state, X_P and the trajectory."""
    view = s.store.open(instance)
    return (view.version(), view.copy(), view.process_records(), view.trajectory())


__all__ = ["clock"]

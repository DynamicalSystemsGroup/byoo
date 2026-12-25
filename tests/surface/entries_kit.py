"""The entries the surface's tests install, each as an entry would export it: a bundle of the base's own types
(`EntryBundle`); not a test module. It imports nothing from the surface.

`EntryBundle` stands in for the bundle type an entry imports from the base (to be placed in the base; until
then it lives here): its fields are base types and functions the entry supplies, and the surface's adapter
(`byoo_surface.layer.bundle.installed_of`) turns it into the surface's installed pairing.

- `crates`: a small synthetic pairing written here, whose names share no word with SCAT's, ANT's or the
  agentic list. A stage set (`yard`, `dock`), a status scheme on the one record type `crate` (`open`,
  `shut`, `shipped`) with a guarded change, a person role (`keeper`) and a machine role (`robot`), deciders
  enforced, a trial-by-default action carrying an attestation, a waiver action (`excuse`) whose attachment
  whose parameters name the finding it excuses, and one reader (`tally`). Its judge finds a crate with no weight (hard, tier
  `stop`) and a crate with no colour (soft, tier `nudge`, waivable).
- `scat`: SCAT's pairing as it is, with operations written here over plain records for the actions the
  tests use, a guard standing in for its done check, a judge standing in for its page checks (a narrative
  with no rows is a soft finding) and a function for its one declared reader.
- `ant`: ANT's pairing as it is, with its own operations, judge, attributes and worked case `hotel-keys` as
  a seed. Its waivers are read as the step reads them, through the pairing's waiver route: the landing's
  parameters name the finding and the justification is plain text.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field
from typing import Any

from byoo.assembly import Pairing
from byoo.assembly.domain import Constraint, DomainDeclaration, FieldDecl, TypeDecl
from byoo.assembly.pair import Ask, GuardDecl, PairDeclaration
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
    GuardRegistry,
    GuardVerdict,
    PermissionRule,
    PredicateKind,
    ProcessOntology,
    Role,
    RoleKind,
    StatusChange,
    StatusScheme,
    Transition,
)
from byoo.step import Finding, Judge, Operation, TrialCopy, WholeJudge
from byoo.tiers import WaiverRule


@dataclass(frozen=True)
class EntryBundle:
    """What an entry exports for an operator to install: the base's declarations and the functions the
    entry supplies beside them. Every field is a base type, a plain value or a function; none is the
    surface's."""

    name: str
    pairing: Pairing
    operations: Mapping[str, Operation]
    judge: Judge
    versions: Mapping[str, str]
    guards: GuardRegistry | None = None
    enforce_deciders: bool = False
    readers: Mapping[str, Callable[[TrialCopy], Any]] = field(default_factory=dict)
    seeds: Mapping[str, Callable[[], TrialCopy]] = field(default_factory=dict)
    attributes: Any = None
    waivers: Any = None
    marks: Any = None
    form: Any = None
    migrations: Callable[[TrialCopy], Any] | None = None
    params: Mapping[str, Mapping[str, Mapping[str, Any]]] = field(default_factory=dict)


# ---- the synthetic pairing: crates ------------------------------------------------------------------

SCHEME = StatusScheme(("crate",), ("open", "shut", "shipped"), "open")
STAMP = Attachment("stamp", Attribution.REQUIRED, lands=True, person_only=True, attests=True)
WORDS = Attachment("words", Attribution.REQUIRED, lands=True, person_only=True)

CRATES_PROCESS = ProcessOntology(
    roles=(Role("keeper", RoleKind.PERSON), Role("robot", RoleKind.MACHINE)),
    unrecorded="nowhere",
    stages=("yard", "dock"),
    transitions=(
        Transition("arrive", "nowhere", "yard", PredicateKind.PERSON, "keeper", Direction.START),
        Transition("shift", "yard", "dock", PredicateKind.PERSON, "keeper", Direction.FORWARD),
    ),
    status_schemes=(SCHEME,),
    status_changes=(
        StatusChange("ship", "shut", "shipped", "keeper", guard="weighed"),
        StatusChange("close", "open", "shut", "*"),
    ),
    actions=(
        Action("weigh", Effect.READ),
        Action("pack", Effect.RECORD, Attribution.REQUIRED, writes=("crate",), supports_trial=True),
        Action("unpack", Effect.RECORD, Attribution.REQUIRED, writes=("crate",)),
        Action(
            "load_all",
            Effect.RECORD,
            Attribution.REQUIRED,
            writes=("crate",),
            attachments=(STAMP,),
            supports_trial=True,
            trial_default=True,
        ),
        Action("seal", Effect.STATUS, Attribution.REQUIRED, writes=("crate",)),
        Action("move", Effect.STAGE, Attribution.REQUIRED),
        # appends to X_P only (PC-13): a waiver lands its words and writes no record type (RR-84)
        Action("excuse", Effect.PROCESS_RECORD, Attribution.REQUIRED, attachments=(WORDS,)),
    ),
    admissibility=(
        AdmissibilityEntry("pack", stage="yard"),
        AdmissibilityEntry("unpack"),
        AdmissibilityEntry("load_all", stage="yard"),
        AdmissibilityEntry("seal"),
        AdmissibilityEntry("move"),
        AdmissibilityEntry("excuse"),
    ),
    always_admissible=frozenset({"weigh"}),
    permissions=(PermissionRule("robot", "unpack", allow=False, reason="a keeper unpacks"),),
    attributes=(
        Attribute(
            "who-acts",
            "Both: a keeper, a person, decides the moves and unpacks; a robot, a machine, packs.",
            (
                Citation("role", ("keeper",)),
                Citation("role", ("robot",)),
                Citation("permission rule", ("robot", "unpack")),
            ),
        ),
        Attribute(
            "what-is-carried",
            "Every writing action carries its actor; loading all crates carries a keeper's stamp on a "
            "trial; an excuse carries the keeper's words; shipping passes the weighed guard.",
            (
                Citation("attachment", ("load_all", "stamp")),
                Citation("attachment", ("excuse", "words")),
                Citation("status change", ("ship",)),
            ),
        ),
        Attribute(
            "how-deep",
            "Findings are graded stop, which blocks, and nudge, which a keeper may excuse.",
            (
                Citation("tier", ("stop",)),
                Citation("tier", ("nudge",)),
                Citation("waiver rule", ("nudge",)),
            ),
        ),
        Attribute(
            "what-is-signed",
            "A load of all crates, by the keeper's stamp.",
            (Citation("attachment", ("load_all", "stamp")),),
        ),
    ),
)

CRATES_DOMAIN = DomainDeclaration(
    types=(
        TypeDecl(
            "crate",
            identity="by its name",
            fields=(FieldDecl("weight"), FieldDecl("colour"), FieldDecl("status")),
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

CRATES_TIERS = TierDeclaration(
    (TierDecl("stop", True, False, False), TierDecl("nudge", False, True, False)),
    # PC-29: a waiver of a nudge lands through the step as an `excuse` whose parameters name the finding
    waiver_rules=(WaiverRule("nudge", "excuse", "words", None, "rule", "record"),),
)

CRATES_PAIR = PairDeclaration(
    state_fields=(("crate", "status"),),
    operations=frozenset({"pack", "unpack", "load_all", "excuse"}),
    guards=(GuardDecl("weighed", "guard", (Ask("findings-of-check", check="crate-weight"),)),),
)

CRATES_PAIRING = Pairing(
    CRATES_PROCESS, CRATES_DOMAIN, CRATES_TIERS, CRATES_PAIR, readers=("tally",)
)


def crate(weight: Any = 3, colour: str | None = "red", status: str = "open") -> dict[str, Any]:
    out: dict[str, Any] = {"type": "crate", "status": status}
    if weight is not None:
        out["weight"] = weight
    if colour is not None:
        out["colour"] = colour
    return out


def _pack(copy: TrialCopy, params: Mapping[str, Any]) -> None:
    copy.records[params["name"]] = dict(params["crate"])


def _unpack(copy: TrialCopy, params: Mapping[str, Any]) -> None:
    del copy.records[params["record"]]


def _load_all(copy: TrialCopy, params: Mapping[str, Any]) -> None:
    for name, rec in params["crates"].items():
        copy.records[name] = dict(rec)


def _seal(copy: TrialCopy, params: Mapping[str, Any]) -> None:
    copy.records[params["record"]]["status"] = params["to"]


def _move(copy: TrialCopy, params: Mapping[str, Any]) -> None:
    copy.stage = params["to"]


def _excuse(copy: TrialCopy, params: Mapping[str, Any]) -> None:
    return None


CRATES_OPERATIONS = {
    "pack": _pack,
    "unpack": _unpack,
    "load_all": _load_all,
    "seal": _seal,
    "move": _move,
    "excuse": _excuse,
}


def crate_findings(copy: TrialCopy) -> Iterable[Finding]:
    for name, rec in sorted(copy.records.items()):
        if rec.get("type") != "crate":
            continue
        if "weight" not in rec:
            yield Finding("constraint", "crate-weight", name, "stop", "hard", "no weight", "weight")
        if "colour" not in rec:
            yield Finding(
                "constraint", "crate-colour", name, "nudge", "soft", "no colour", "colour"
            )


def _weighed(subject) -> GuardVerdict:
    rec = subject.records.get(subject.record, {})
    weight = rec.get("weight")
    if isinstance(weight, int | float) and weight > 0:
        return GuardVerdict(True)
    return GuardVerdict(
        False, f"crate weighs {weight!r}", "a crate that weighs more than 0", weight
    )


def waiver_params(rule: str, record: str) -> dict[str, str]:
    """The parameters of a waive landing that name the finding (the kits' waiver rules: `rule`, `record`)."""
    return {"rule": rule, "record": record}


def crates_seeds() -> dict[str, Any]:
    return {
        "two": lambda: TrialCopy("yard", {"c1": crate(), "c2": crate(colour=None)}),
        "shut": lambda: TrialCopy(
            "yard", {"c1": crate(status="shut"), "c0": crate(weight=0, status="shut")}
        ),
        "weightless": lambda: TrialCopy("yard", {"c9": crate(weight=None)}),
    }


def crates_bundle() -> EntryBundle:
    return EntryBundle(
        name="crates",
        pairing=CRATES_PAIRING,
        operations=CRATES_OPERATIONS,
        judge=WholeJudge(crate_findings),
        versions={"process": "crates-process 1", "domain": "crates-domain 1"},
        guards=GuardRegistry({"weighed": _weighed}),
        enforce_deciders=True,
        readers={"tally": lambda copy: len(copy.records)},
        seeds=crates_seeds(),
        attributes={"who acts": {"answer": "keepers and robots", "cites": (("role", "keeper"),)}},
    )


# ---- SCAT -------------------------------------------------------------------------------------------


def _scat():
    from scat_tools.pairing import PAIRING
    from scat_tools.process import instance, readers

    return PAIRING, instance, readers


def _scat_stub(copy: TrialCopy, params: Mapping[str, Any]) -> None:
    copy.records[params["name"]] = {"type": params["type"], "status": "stub", "links": []}


def _scat_status(copy: TrialCopy, params: Mapping[str, Any]) -> None:
    copy.records[params["record"]]["status"] = params["to"]


def _scat_edge(copy: TrialCopy, params: Mapping[str, Any]) -> None:
    copy.records[params["record"]]["links"].append(params["node"])


def scat_findings(copy: TrialCopy) -> Iterable[Finding]:
    for name, rec in sorted(copy.records.items()):
        if rec.get("type") == "narrative" and not rec.get("links"):
            yield Finding("constraint", "narrative-rows", name, "warning", "soft", "no rows")


def _scat_done_check(subject) -> GuardVerdict:
    rec = subject.records.get(subject.record, {})
    if rec.get("links"):
        return GuardVerdict(True)
    return GuardVerdict(False, "a page with no rows", "a page with rows", subject.record)


def scat_seed() -> TrialCopy:
    return TrialCopy(
        "code",
        {
            "narratives/n1.md": {"type": "narrative", "name": "n1", "status": "draft", "links": []},
            "narratives/n2.md": {
                "type": "narrative",
                "name": "n2",
                "status": "done",
                "links": ["c1"],
            },
            "concerns/c1.md": {"type": "concern", "name": "c1", "status": "stub", "links": []},
        },
    )


def scat_bundle() -> EntryBundle:
    pairing, instance, _ = _scat()
    (reader,) = pairing.readers
    return EntryBundle(
        name="scat",
        pairing=pairing,
        operations={"stub": _scat_stub, "set_status": _scat_status, "record_edge": _scat_edge},
        judge=WholeJudge(scat_findings),
        versions={"process": "scat lifecycle", "domain": "scat tbox"},
        guards=GuardRegistry({instance.DONE_CHECK: _scat_done_check}),
        readers={
            reader: lambda copy: all(
                r.get("status") == instance.TOP
                for r in copy.records.values()
                if r.get("type") == "narrative"
            )
        },
        seeds={"small": scat_seed},
    )


# ---- ANT --------------------------------------------------------------------------------------------


def ant_bundle() -> EntryBundle:
    from ant_entry import attributes, cases, domain, pairing

    return EntryBundle(
        name="ant",
        pairing=pairing.PAIRING,
        operations=pairing.OPERATIONS,
        judge=cases.judge(),
        versions={"process": "ant light process", "domain": f"{domain.NAME} {domain.VERSION}"},
        seeds={"hotel-keys": lambda: TrialCopy("", cases.read_case("hotel-keys"))},
        attributes=attributes.ATTRIBUTES,
    )


CRATES_BUNDLE = crates_bundle()
"""The synthetic pairing's bundle as an operator reference names it (`entries_kit:CRATES_BUNDLE`)."""

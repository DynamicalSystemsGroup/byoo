"""Fixtures shared by the surface's tests; not a test module.

Three installed pairings, each in the layer's installed-pairing form:

- `crates`: a small synthetic pairing written here, whose names share no word with SCAT's, ANT's or the agentic
  list. A stage set (`yard`, `dock`), a status scheme on the one record type `crate` (`open`, `shut`,
  `shipped`) with a guarded change, a person role (`keeper`) and a machine role (`robot`), deciders enforced,
  a trial-by-default action carrying an attestation, a waiver action (`excuse`) whose attachment carries the
  finding it names, and one reader (`tally`). Its judge finds a crate with no weight (hard, tier `stop`) and a
  crate with no colour (soft, tier `nudge`, waivable).
- `scat`: SCAT's pairing as it is, with operations written here over plain records for the actions the tests
  use, a guard standing in for its done check, a judge standing in for its page checks (a narrative with no
  rows is a soft finding) and a function for its one declared reader.
- `ant`: ANT's pairing as it is, with its own operations, judge, attributes and worked case `hotel-keys` as a
  seed; the waiver part reads a waiver from the landed justification, whose content names the rule and the
  record.

Identities: two persons (`ana`, `bo`) and one agent (`bot`) per instance, each with a client of its own; `bot`
is also bound as a test identity on the `-test` instances.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
from collections.abc import Iterable, Mapping
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from byoo_surface.layer.identity import Binding, Bindings, Claim
from byoo_surface.layer.memory import MemoryStore
from byoo_surface.layer.registry import Installed, Registry
from byoo_surface.layer.session import Surface

from byoo.assembly import Pairing
from byoo.assembly.domain import Constraint, DomainDeclaration, FieldDecl, TypeDecl
from byoo.assembly.pair import Ask, GuardDecl, PairDeclaration
from byoo.assembly.tiers import TierDecl, TierDeclaration
from byoo.process import (
    Action,
    AdmissibilityEntry,
    Attachment,
    Attribution,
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
from byoo.step import (
    Finding,
    InMemoryTrialPort,
    ProcessRecord,
    Step,
    TrialCopy,
    WholeJudge,
)
from byoo.tiers import Finding as WaivableFinding
from byoo.tiers import InMemoryLedger, Waiver

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "packages" / "byoo-surface"

T0 = datetime(2026, 12, 21, 12, 0, 0, tzinfo=UTC)


def clock() -> datetime:
    return T0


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
        Action("excuse", Effect.RECORD, Attribution.REQUIRED, attachments=(WORDS,)),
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
    waiver_rules=("nudge",),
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


class ExcuseWaivers:
    """The crates' waiver part: a landed `words` attachment of `excuse` names the rule and the record.

    The rule and record come from the justification's content and are not checked against the landing's
    params (which the step does not keep: need SN-15 in docs/surface/needs.md), so the text decides the
    waiver's subject.
    """

    action = "excuse"

    def ledger(self, records: tuple[ProcessRecord, ...]) -> InMemoryLedger:
        return InMemoryLedger(
            Waiver(r.content["rule"], r.content["record"], r.content["words"], r.actor, r.at)
            for r in records
            if r.action == self.action and r.name == "words"
        )

    def finding(self, finding: Finding) -> WaivableFinding:
        return WaivableFinding(finding.id, finding.record, finding.tier)


def crates_seeds() -> dict[str, Any]:
    return {
        "two": lambda: TrialCopy("yard", {"c1": crate(), "c2": crate(colour=None)}),
        "shut": lambda: TrialCopy(
            "yard", {"c1": crate(status="shut"), "c0": crate(weight=0, status="shut")}
        ),
        "weightless": lambda: TrialCopy("yard", {"c9": crate(weight=None)}),
    }


def crates_installed(**changes) -> Installed:
    base = Installed(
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
        waivers=ExcuseWaivers(),
    )
    return dataclasses.replace(base, **changes)


CRATES = crates_installed()
"""The synthetic pairing as an operator reference names it (`surface_kit:CRATES`)."""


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


def scat_installed() -> Installed:
    pairing, instance, _ = _scat()
    (reader,) = pairing.readers
    return Installed(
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


class JustificationWaivers:
    """ANT's waiver part, as these tests install it: a landed `justification` of `waive` whose content
    names the rule and the record (`{"rule", "record", "words"}`).

    The rule and record come from the justification's content and are not checked against the landing's
    params (which the step does not keep: need SN-15 in docs/surface/needs.md), so the text decides the
    waiver's subject.
    """

    def ledger(self, records: tuple[ProcessRecord, ...]) -> InMemoryLedger:
        return InMemoryLedger(
            Waiver(r.content["rule"], r.content["record"], r.content["words"], r.actor, r.at)
            for r in records
            if r.action == "waive" and r.name == "justification"
        )

    def finding(self, finding: Finding) -> WaivableFinding:
        return WaivableFinding(finding.id, finding.record, finding.tier)


def ant_installed() -> Installed:
    from ant_entry import attributes, cases, domain, pairing

    return Installed(
        name="ant",
        pairing=pairing.PAIRING,
        operations=pairing.OPERATIONS,
        judge=cases.judge(),
        versions={"process": "ant light process", "domain": f"{domain.NAME} {domain.VERSION}"},
        seeds={"hotel-keys": lambda: TrialCopy("", cases.read_case("hotel-keys"))},
        attributes=attributes.ATTRIBUTES,
        waivers=JustificationWaivers(),
    )


# ---- identities and surfaces ------------------------------------------------------------------------

ISSUER = "https://issuer.example.test"
ANA = Claim(ISSUER, "ana", "ana-client")
BO = Claim(ISSUER, "bo", "bo-client")
BOT = Claim(ISSUER, "bot", "bot-client")
BOT_MARKED = Claim(ISSUER, "bot", "bot-client", marked=True)

ROLES = {
    "crates": ("keeper", "keeper", "robot"),
    "scat": ("coder", "organiser", "assistant"),
    "ant": ("ethnographer", "ethnographer", "scribe"),
}


def bindings_for(kind: str, instance: str, *, test: bool = False, **capabilities) -> list[Binding]:
    """Two persons and one agent bound on `instance`, in the roles of pairing `kind`."""
    ana, bo, bot = ROLES[kind]
    out = []
    for claim, role in ((ANA, ana), (BO, bo), (BOT, bot)):
        out.append(
            Binding(
                instance,
                claim.issuer,
                claim.subject,
                actor=claim.subject.capitalize(),
                role=role,
                clients=frozenset({claim.client}),
                capabilities=capabilities.get(claim.subject),
                test=test and claim.subject == "bot",
            )
        )
    return out


def surface(*installed: Installed, bindings: Iterable[Binding] = (), store=None) -> Surface:
    return Surface(
        Registry(installed),
        store if store is not None else MemoryStore(),
        Bindings(bindings),
        clock=clock,
    )


def kind_installed(kind: str) -> Installed:
    return {"crates": crates_installed, "scat": scat_installed, "ant": ant_installed}[kind]()


SEED = {"crates": "two", "scat": "small", "ant": "hotel-keys"}


def started(kind: str, instance: str | None = None, **kw):
    """A surface with pairing `kind` installed and one instance started from its seed by `ana`."""
    from byoo_surface.layer import operations

    instance = instance or f"{kind}-1"
    s = surface(kind_installed(kind), bindings=bindings_for(kind, instance, **kw))
    got = operations.start(s.session(ANA, instance), kind, "the first state", SEED[kind])
    assert type(got).__name__ == "Admitted", got
    return s, instance


def direct_step(installed: Installed, copy: TrialCopy, version: str | None = None) -> Step:
    """The base's step called directly on a port holding `copy` (whose version is `version` when given)."""
    from byoo.assembly import ConcreteTool

    class Pinned(InMemoryTrialPort):
        def version(self) -> str:
            return version if version is not None else super().version()

    port = Pinned(copy.stage, json.loads(json.dumps(copy.records)))
    return ConcreteTool(installed.pairing).step(
        port,
        installed.operations,
        guards=installed.guards,
        enforce_deciders=installed.enforce_deciders,
        judge=installed.judge,
        clock=clock,
    )


def package_digest() -> str:
    """A digest of every file of the surface's package."""
    h = hashlib.sha256()
    for p in sorted(PACKAGE.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts:
            h.update(str(p.relative_to(PACKAGE)).encode())
            h.update(p.read_bytes())
    return h.hexdigest()

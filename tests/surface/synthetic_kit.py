"""A synthetic third pairing, `hives`, built from a table of its names; not a test module.

The surface is shown to be derived, not written, on a pairing whose names share nothing with SCAT's or ANT's
(R-5's synthetic pairing; G2). Every name the pairing declares (its record type and fields, statuses, stages,
roles, actions, attachments, transitions, status changes, guard, check ids, tiers and reader) is looked up in
one table (the status field excepted: its key is the base's convention, `STATUS`), `NAMES`, so that `bundle(renamed())` is the same pairing with every declared name replaced by a
fresh one (R-5's rename test), and nothing else changed.

It is built as the base on this tree requires: the four when-and-why attributes, each citing its own
declarations (RR-80, RR-81); every action that changes a record lists the record types it may write (RR-84),
and the waiver appends to X_P only (`Effect.PROCESS_RECORD`); the waiver rule names its tier, action,
justification and the two parameters that name the finding (RR-85). It imports nothing from the surface: it is
a bundle (`entries_kit.EntryBundle`), as an entry exports one, and a pairing that declares no form, so the git
store keeps its X_D with the generic JSON codec.

The pairing: one record type `hive` with a status scheme (`quiet`, `busy`, `swarmed`) and two fields; a
stage set (`meadow`, `orchard`); a person role (`apiarist`) and a machine role (`drone`) with deciders
enforced; a trial-by-default action carrying an attestation (`settle_all`, attachment `brand`); a guarded
status change (`swarm`); a waiver action (`pardon`, attachment `plea`); one reader (`census`). Its judge finds
a hive with no queens (hard, tier `halt`) and a hive with no hue (soft, tier `hint`, waivable).
"""

from __future__ import annotations

import hashlib
from collections.abc import Iterable, Mapping
from typing import Any

from entries_kit import EntryBundle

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
from byoo.step import Finding, ProcessRecord, TrialCopy, WholeJudge
from byoo.tiers import Finding as WaivableFinding
from byoo.tiers import InMemoryLedger, Waiver, WaiverRule

KIND = "hives"

STATUS = "status"
"""The key under which a record holds its status: the base's own convention for a record (`byoo.step.state`
reads it), so it is the one field name the table does not hold."""

NAMES: dict[str, str] = {
    n: n
    for n in (
        # the record type, its fields, its statuses
        "hive",
        "queens",
        "hue",
        "quiet",
        "busy",
        "swarmed",
        # stages and the unrecorded stage
        "meadow",
        "orchard",
        "unhived",
        # roles
        "apiarist",
        "drone",
        # actions
        "count",
        "found_hive",
        "smoke",
        "settle_all",
        "rouse",
        "carry",
        "pardon",
        # attachments
        "brand",
        "plea",
        # transitions and status changes
        "arrive",
        "haul",
        "swarm",
        "stir",
        # the guard, the check ids, the tiers
        "queened",
        "hive-queens",
        "hive-hue",
        "halt",
        "hint",
        # the reader
        "census",
        # the waiver rule's parameters
        "rule",
        "record",
    )
}
"""Every name the pairing declares, each to itself; `renamed()` maps each to a fresh one."""

ROLE_OF = {"ana": "apiarist", "bo": "apiarist", "bot": "drone"}
"""The role each test identity takes, by canonical name."""

SEEDS = ("two",)


def fresh(name: str) -> str:
    """A fresh name for `name`: no word of it is any declared name of the pairing."""
    return "z" + hashlib.sha256(name.encode()).hexdigest()[:7] + "q"


def renamed() -> dict[str, str]:
    """The table with every declared name replaced by a fresh one."""
    return {k: fresh(k) for k in NAMES}


def hive(n: Mapping[str, str], queens: Any = 1, hue: str | None = "amber", mood: str = "quiet"):
    out: dict[str, Any] = {"type": n["hive"], STATUS: n[mood]}
    if queens is not None:
        out[n["queens"]] = queens
    if hue is not None:
        out[n["hue"]] = hue
    return out


def pairing(n: Mapping[str, str] = NAMES) -> Pairing:
    """The pairing, every declared name read from `n`."""
    scheme = StatusScheme((n["hive"],), (n["quiet"], n["busy"], n["swarmed"]), n["quiet"])
    brand = Attachment(n["brand"], Attribution.REQUIRED, lands=True, person_only=True, attests=True)
    plea = Attachment(n["plea"], Attribution.REQUIRED, lands=True, person_only=True)
    process = ProcessOntology(
        roles=(Role(n["apiarist"], RoleKind.PERSON), Role(n["drone"], RoleKind.MACHINE)),
        unrecorded=n["unhived"],
        stages=(n["meadow"], n["orchard"]),
        transitions=(
            Transition(
                n["arrive"],
                n["unhived"],
                n["meadow"],
                PredicateKind.PERSON,
                n["apiarist"],
                Direction.START,
            ),
            Transition(
                n["haul"],
                n["meadow"],
                n["orchard"],
                PredicateKind.PERSON,
                n["apiarist"],
                Direction.FORWARD,
            ),
        ),
        status_schemes=(scheme,),
        status_changes=(
            StatusChange(n["swarm"], n["busy"], n["swarmed"], n["apiarist"], guard=n["queened"]),
            StatusChange(n["stir"], n["quiet"], n["busy"], "*"),
        ),
        actions=(
            Action(n["count"], Effect.READ),
            Action(
                n["found_hive"],
                Effect.RECORD,
                Attribution.REQUIRED,
                writes=(n["hive"],),
                supports_trial=True,
            ),
            Action(n["smoke"], Effect.RECORD, Attribution.REQUIRED, writes=(n["hive"],)),
            Action(
                n["settle_all"],
                Effect.RECORD,
                Attribution.REQUIRED,
                writes=(n["hive"],),
                attachments=(brand,),
                supports_trial=True,
                trial_default=True,
            ),
            Action(n["rouse"], Effect.STATUS, Attribution.REQUIRED, writes=(n["hive"],)),
            Action(n["carry"], Effect.STAGE, Attribution.REQUIRED),
            Action(n["pardon"], Effect.PROCESS_RECORD, Attribution.REQUIRED, attachments=(plea,)),
        ),
        admissibility=(
            AdmissibilityEntry(n["found_hive"], stage=n["meadow"]),
            AdmissibilityEntry(n["smoke"]),
            AdmissibilityEntry(n["settle_all"], stage=n["meadow"]),
            AdmissibilityEntry(n["rouse"]),
            AdmissibilityEntry(n["carry"]),
            AdmissibilityEntry(n["pardon"]),
        ),
        always_admissible=frozenset({n["count"]}),
        permissions=(
            PermissionRule(n["drone"], n["smoke"], allow=False, reason="an apiarist smokes a hive"),
        ),
        attributes=(
            Attribute(
                "who-acts",
                "Both: a person role and a machine role; the machine may not smoke a hive.",
                (
                    Citation("role", (n["apiarist"],)),
                    Citation("role", (n["drone"],)),
                    Citation("permission rule", (n["drone"], n["smoke"])),
                ),
            ),
            Attribute(
                "what-is-carried",
                "A swarm passes its guard; settling many carries a person's attestation.",
                (
                    Citation("status change", (n["swarm"],)),
                    Citation("attachment", (n["settle_all"], n["brand"])),
                ),
            ),
            Attribute(
                "how-deep",
                "Findings are graded halt and hint; a hint may be pardoned.",
                (
                    Citation("tier", (n["halt"],)),
                    Citation("tier", (n["hint"],)),
                    Citation("waiver rule", (n["hint"],)),
                ),
            ),
            Attribute(
                "what-is-signed",
                "The attestation of a settling, and the plea of a pardon.",
                (
                    Citation("attachment", (n["settle_all"], n["brand"])),
                    Citation("attachment", (n["pardon"], n["plea"])),
                ),
            ),
        ),
    )
    domain = DomainDeclaration(
        types=(
            TypeDecl(
                n["hive"],
                identity="by its name",
                fields=(FieldDecl(n["queens"]), FieldDecl(n["hue"]), FieldDecl(STATUS)),
            ),
        ),
        constraints=(
            Constraint(
                n["hive-queens"],
                "field-presence",
                n["halt"],
                "hard",
                (n["hive"],),
                ((n["hive"], n["queens"]),),
            ),
            Constraint(
                n["hive-hue"],
                "field-presence",
                n["hint"],
                "soft",
                (n["hive"],),
                ((n["hive"], n["hue"]),),
            ),
        ),
    )
    tiers = TierDeclaration(
        (TierDecl(n["halt"], True, False, False), TierDecl(n["hint"], False, True, False)),
        waiver_rules=(
            WaiverRule(
                n["hint"],
                action=n["pardon"],
                justification=n["plea"],
                constraint=n["rule"],
                record=n["record"],
            ),
        ),
    )
    pair = PairDeclaration(
        state_fields=((n["hive"], STATUS),),
        operations=frozenset({n["found_hive"], n["smoke"], n["settle_all"], n["pardon"]}),
        guards=(
            GuardDecl(n["queened"], "guard", (Ask("findings-of-check", check=n["hive-queens"]),)),
        ),
    )
    return Pairing(process, domain, tiers, pair, readers=(n["census"],))


def operations(n: Mapping[str, str] = NAMES) -> dict[str, Any]:
    def found_hive(copy: TrialCopy, params: Mapping[str, Any]) -> None:
        copy.records[params["name"]] = dict(params[n["hive"]])

    def smoke(copy: TrialCopy, params: Mapping[str, Any]) -> None:
        del copy.records[params["record"]]

    def settle_all(copy: TrialCopy, params: Mapping[str, Any]) -> None:
        for name, rec in params["hives"].items():
            copy.records[name] = dict(rec)

    def rouse(copy: TrialCopy, params: Mapping[str, Any]) -> None:
        copy.records[params["record"]][STATUS] = params["to"]

    def carry(copy: TrialCopy, params: Mapping[str, Any]) -> None:
        copy.stage = params["to"]

    def pardon(copy: TrialCopy, params: Mapping[str, Any]) -> None:
        return None

    return {
        n["found_hive"]: found_hive,
        n["smoke"]: smoke,
        n["settle_all"]: settle_all,
        n["rouse"]: rouse,
        n["carry"]: carry,
        n["pardon"]: pardon,
    }


def judge(n: Mapping[str, str] = NAMES) -> WholeJudge:
    def findings(copy: TrialCopy) -> Iterable[Finding]:
        for name, rec in sorted(copy.records.items()):
            if rec.get("type") != n["hive"]:
                continue
            if n["queens"] not in rec:
                yield Finding(
                    "constraint",
                    n["hive-queens"],
                    name,
                    n["halt"],
                    "hard",
                    "no queens",
                    n["queens"],
                )
            if n["hue"] not in rec:
                yield Finding(
                    "constraint", n["hive-hue"], name, n["hint"], "soft", "no hue", n["hue"]
                )

    return WholeJudge(findings)


class PleaWaivers:
    """The waiver part: a landed plea of the pardon action names the rule and the record it excuses."""

    def __init__(self, n: Mapping[str, str] = NAMES):
        self.n = n

    def ledger(self, records: tuple[ProcessRecord, ...]) -> InMemoryLedger:
        n = self.n
        return InMemoryLedger(
            Waiver(r.content[n["rule"]], r.content[n["record"]], r.content["words"], r.actor, r.at)
            for r in records
            if r.action == n["pardon"] and r.name == n["plea"]
        )

    def finding(self, finding: Finding) -> WaivableFinding:
        return WaivableFinding(finding.id, finding.record, finding.tier)


def bundle(n: Mapping[str, str] = NAMES, name: str = KIND) -> EntryBundle:
    """The pairing as an entry would export it, every declared name read from `n`."""

    def queened(subject) -> GuardVerdict:
        rec = subject.records.get(subject.record, {})
        queens = rec.get(n["queens"])
        if isinstance(queens, int) and queens > 0:
            return GuardVerdict(True)
        return GuardVerdict(False, f"a hive with {queens!r} queens", "a hive with a queen", queens)

    return EntryBundle(
        name=name,
        pairing=pairing(n),
        operations=operations(n),
        judge=judge(n),
        versions={"process": f"{name}-process 1", "domain": f"{name}-domain 1"},
        guards=GuardRegistry({n["queened"]: queened}),
        enforce_deciders=True,
        readers={n["census"]: lambda copy: len(copy.records)},
        seeds={
            "two": lambda: TrialCopy(
                n["meadow"], {"h1": hive(n), "h2": hive(n, hue=None, mood="busy")}
            )
        },
        attributes={"who acts": {"answer": "apiarists and drones"}},
        waivers=PleaWaivers(n),
    )


BUNDLE = bundle()
"""The synthetic pairing's bundle as an operator reference names it (`synthetic_kit:BUNDLE`)."""

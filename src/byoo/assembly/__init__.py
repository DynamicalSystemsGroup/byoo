"""The composing entry of assembly (WP5c R-19): equip the base with a pairing, or refuse it.

Assembly runs three checks over what a pairing declares (`docs/contracts/assembly-checks.md`): check 1, the
process ontology (WP5a's `check_process`, the tier half and the name check), check 2, the domain ontology, and
check 3, the pair. The entry runs check 1 and check 2 independently and reports every reason each finds. It
runs check 3 only when both accepted their instance, since a pair cannot be judged when a side is malformed,
and it says in its report whether check 3 ran or did not. It accepts the pairing or rejects it with the whole
list of reasons; it never accepts with a repair, and it never changes what it was given.

A pairing that passes all three yields the concrete tool: the base equipped with that one instance, which hands
out the engines that read it (admissibility, permissions, the status gate, the coupling evaluator, the tiers,
the waiver desk and the step). Assembly judges form and not policy: a pairing with another permission rule, stage set or
tier set is accepted equally if it is well formed and compatible, and one that declares no coupling is accepted
and then runs as two independent factors (CC-1).

Elements held: the composition of check 1 (the tier half, AX-7, and the attribute half, AX-22, beside WP5a's
AX-1 to AX-6), check 2 (AX-8 to AX-14) and check 3 (AX-15 to AX-20), whose reasons include RR-26 to RR-28,
RR-29 to RR-70 and RR-80 to RR-85 (RR-85 judged against the process ontology); and ASM-7, the pairing version the concrete tool reports (PC-34, DC-14).
"""

from __future__ import annotations

from collections.abc import Callable, Collection, Mapping
from dataclasses import dataclass, field
from datetime import datetime

from byoo.assembly.attributes import check_attributes
from byoo.assembly.domain import (
    DomainDeclaration,
    RecordedException,
    check_domain,
    recorded_exceptions,
)
from byoo.assembly.kinds import domain_kinds
from byoo.assembly.names import check_names
from byoo.assembly.pair import PairDeclaration, check_pair, facts_of
from byoo.assembly.reason import AssemblyError, Rejection
from byoo.assembly.tiers import TierDeclaration, check_tiers, waiver_route
from byoo.coupling import Evaluator
from byoo.process import (
    Admissibility,
    GuardRegistry,
    Permissions,
    ProcessOntology,
    StatusGate,
    check_process,
)
from byoo.process.stage import read_declaration
from byoo.shown import bounded_text, joined, shown_name
from byoo.step import Judge, Operation, ScopeDeclaration, Step, TrialPort
from byoo.tiers import (
    InMemoryLedger,
    Tier,
    TierSet,
    WaiverDesk,
    WaiverLedger,
    WaiverRoute,
    WaiverRule,
)
from byoo.tiers.waiver import ACTION as WAIVE_ACTION

__all__ = [
    "AssemblyError",
    "ConcreteTool",
    "Label",
    "Outcome",
    "PairDeclaration",
    "Pairing",
    "PairingVersion",
    "Rejection",
    "assemble",
    "check",
]

RAN = "check 3, pair, ran"
NOT_RAN = "check 3, pair, did not run: check 1 or check 2 rejected its instance, and a pair cannot be judged when a side is malformed"


@dataclass(frozen=True)
class Pairing:
    """What a pairing declares: its process ontology, its domain ontology, its tiers and waiver rules, what it
    declares beside them (`PairDeclaration`) and the names of the reader functions it supplies (PC-11)."""

    process: ProcessOntology
    domain: DomainDeclaration
    tiers: TierDeclaration
    pair: PairDeclaration = field(default_factory=PairDeclaration)
    readers: Collection[str] = ()


@dataclass(frozen=True)
class Label:
    """A name and a version an ontology states (PC-34, DC-14), each None where it states none."""

    name: str | None = None
    version: str | None = None


@dataclass(frozen=True)
class PairingVersion:
    """ASM-7: what an assembled tool reports as its pairing version, the labels its two ontologies state.
    Labels are found by equality; the base compares no versions."""

    process: Label
    domain: Label


@dataclass(frozen=True)
class Outcome:
    """What a run of assembly found. `check1` holds the reasons of the process ontology, its tiers, its
    names and its attributes; `check2` those of the domain ontology; `check3` those of the pair, or None when check 3 did not run."""

    check1: tuple[Rejection, ...]
    check2: tuple[Rejection, ...]
    check3: tuple[Rejection, ...] | None
    exceptions: tuple[RecordedException, ...] = ()

    @property
    def check3_ran(self) -> bool:
        return self.check3 is not None

    @property
    def reasons(self) -> tuple[Rejection, ...]:
        """Every reason found, in the order of the checks."""
        return (*self.check1, *self.check2, *(self.check3 or ()))

    @property
    def accepted(self) -> bool:
        return not self.reasons

    @property
    def note(self) -> str:
        """The line that says whether check 3 ran."""
        return RAN if self.check3_ran else NOT_RAN

    def __str__(self) -> str:
        recorded = [
            line
            for e in self.exceptions
            for line in map(
                bounded_text,
                (
                    f"exception recorded: {shown_name(e.kind)} ({shown_name(e.reason)}); "
                    + (f"used by {joined(e.used_by)}" if e.used_by else "used by no constraint"),
                    *(f"  {shown_name(rule)}: {shown_name(why)}" for rule, why in e.rule_reasons),
                ),
            )
        ]
        return "\n".join([*(str(r) for r in self.reasons), *recorded, self.note])


def check(pairing: Pairing) -> Outcome:
    """Run assembly on `pairing` and report; the instance is not changed and nothing is raised."""
    p = pairing
    # each check reads the same names, so a name that is not exactly a text is reported once, not once per check
    check1 = tuple(
        dict.fromkeys(
            (
                *check_process(p.process, p.readers),
                *check_names(p.process),
                *check_tiers(p.tiers, p.process),
                *(check_attributes(p.process, p.tiers) if p.tiers is not None else ()),
            )
        )
    )
    check2 = check_domain(p.domain)
    check3 = None if check1 or check2 else check_pair(p.process, p.domain, p.tiers, p.pair)
    kept = () if domain_kinds(p.domain) else recorded_exceptions(p.domain)
    return Outcome(check1, tuple(check2), check3, kept)


@dataclass(frozen=True)
class ConcreteTool:
    """The base equipped with one accepted pairing. It reads the declarations and holds no rule of its own."""

    pairing: Pairing

    def __post_init__(self) -> None:
        """A pairing is what the tool reads: a value that is no pairing, or a pairing one of whose four parts is no
        declaration of its kind, is a `ValueError` here, of one bounded line (what each part holds is judged by `check`,
        which `assemble` runs; a tool built by hand reads it as the engines read what they are handed)."""
        read_declaration(self.pairing, Pairing, "the pairing")
        for part, kind in (
            ("process", ProcessOntology),
            ("domain", DomainDeclaration),
            ("tiers", TierDeclaration),
            ("pair", PairDeclaration),
        ):
            read_declaration(getattr(self.pairing, part), kind, f"the pairing's {part}")

    @property
    def pairing_version(self) -> PairingVersion:
        """ASM-7: the name and version each of the two ontologies states, as its own label."""
        p, d = self.pairing.process, self.pairing.domain
        return PairingVersion(Label(p.name, p.version), Label(d.name, d.version))

    def admissibility(self) -> Admissibility:
        return Admissibility(self.pairing.process)

    def permissions(self) -> Permissions:
        return Permissions(self.pairing.process)

    def status_gate(self, guards: GuardRegistry | None = None) -> StatusGate:
        return StatusGate(self.pairing.process, guards)

    def evaluator(self) -> Evaluator:
        p = self.pairing
        return Evaluator(p.pair.couplings, facts_of(p.process, p.domain, p.tiers, p.pair))

    def tier_set(self) -> TierSet:
        return TierSet(
            tuple(Tier(t.name, t.blocks, t.waivable, t.advisory) for t in self.pairing.tiers.tiers)
        )

    def step(
        self,
        port: TrialPort,
        operations: Mapping[str, Operation],
        *,
        guards: GuardRegistry | None = None,
        enforce_deciders: bool = False,
        judge: Judge | None = None,
        clock: Callable[[], datetime] | None = None,
        scopes: ScopeDeclaration | None = None,
    ) -> Step:
        """The step over this pairing's process ontology and `port` (MX-1 to MX-5): `operations` are the
        domain side's operations by action name; `judge` judges a trial copy, with the couplings in force
        when it is given `evaluator()` (CC-7(c)). `scopes` is the declaration of scope values to ask of a written
        record (`scope_declaration()`); none given, none is asked."""
        return Step(
            self.pairing.process,
            port,
            operations,
            guards,
            enforce_deciders,
            judge=judge,
            clock=clock,
            waivers=self.waiver_route(),
            scopes=scopes,
            record_names=self.pairing.pair.names.record_types,
        )

    def scope_declaration(self) -> ScopeDeclaration:
        """DC-7: the scope dimensions the pairing's domain declares and the dimensions each type uses; empty where
        it declares none. A pairing's entry gives it to `step` to have the values of a written record asked."""
        return ScopeDeclaration.of(self.pairing.domain)

    def waiver_route(self) -> WaiverRoute | None:
        """The step's waiver route (PC-29, MX-6): the pairing's waiver rules, its tiers and its domain rules'
        tiers, read through the tier part of the name map (PC-35); None where it declares no waiver rule."""
        p = self.pairing
        if not any(isinstance(r, WaiverRule) for r in p.tiers.waiver_rules):
            return None
        return waiver_route(p.tiers, p.domain, p.pair.names.tiers)

    def waiver_desk(
        self, ledger: WaiverLedger | None = None, *, action: str | None = None
    ) -> WaiverDesk:
        """The waiver desk, an append outside the step: who may append is the pairing's permission rule
        (PC-22), and the desk goes through the waiver rules as the step does (PC-29): `action` may append a
        waiver only at a tier whose rule names it. `action` defaults to the one waive action the rules name,
        and to `waive` where they name none or several."""
        route = self.waiver_route()
        if action is None:
            named = {r.action for r in route.rules} if route is not None else set()
            action = named.pop() if len(named) == 1 else WAIVE_ACTION
        return WaiverDesk(
            ledger if ledger is not None else InMemoryLedger(),
            route.domain_tiers if route is not None else self.tier_set(),
            self.permissions(),
            action,
            route=route,
            admissibility=self.admissibility() if route is not None else None,
        )


def assemble(pairing: Pairing) -> ConcreteTool:
    """Accept `pairing` and return the concrete tool, or refuse it with every reason found (`AssemblyError`)."""
    report = check(pairing)
    if not report.accepted:
        raise AssemblyError(report.reasons, (report.note,))
    return ConcreteTool(pairing)

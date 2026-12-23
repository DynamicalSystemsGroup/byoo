"""The judgement of a trial copy (MX-4) and the refusal of a result outside the state space (DC-16).

A judge is handed the state before and the trial copy and gives the findings of each. The step then counts
the hard findings the action *introduces*: a finding is named by its kind (a constraint, a completeness rule
or a coupling constraint), its id and its record, and a hard finding of the trial copy whose name has no hard
finding in the state before is introduced. If any is, the step refuses with the domain side's one kind,
`NOT_IN_STATE_SPACE`, carrying them; hard findings already present are carried as `present` and do not
refuse; a soft finding never refuses.

Two judges are given. `WholeJudge` runs a function of the pairing over each whole state. `RegionJudge` runs
the domain's rules over the checked region (R-12, U4's `checked_region` and `judge_region`): record and
neighbourhood rules on the touched set widened by their reach, global rules whole, the findings outside the
region carried from the state before; the rules a shape states through the engine, and, given the domain and
its reader of records, the rules no shape states by the base's checkers (DC-15, N-15); and it grades every finding by the pairing's couplings, in force on
the trial copy (CC-7(c)), reading a status from the trial copy only where a coupling is declared (CC-1).
Couplings have no locality: they are judged over all the findings of the trial copy.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from enum import StrEnum
from typing import TYPE_CHECKING, Any, Protocol

from byoo.bounded import bound_fields
from byoo.coupling import Evaluator
from byoo.coupling import Finding as CouplingFinding
from byoo.domain import CONFORM, CheckedRegion, Registry, checked_region, conform, judge_region
from byoo.domain.registry import CHECKERS, run
from byoo.process import Refusal
from byoo.records.kinds import LISTED
from byoo.shown import bounded_text, shown_name

if TYPE_CHECKING:
    from rdflib import Graph, URIRef

    from byoo.domain.loader import Domain
    from byoo.domain.registry import Record
    from byoo.step.state import TrialCopy

CONSTRAINT = "constraint"
COMPLETENESS_RULE = "completeness rule"
COUPLING_CONSTRAINT = "coupling constraint"
HARD = "hard"


class DomainRefusalKind(StrEnum):
    """DC-16: the one kind of refusal the base issues on behalf of the domain ontology."""

    NOT_IN_STATE_SPACE = "not-in-state-space"


@dataclass(frozen=True)
class Finding:
    """A finding of a state: its `kind` (`constraint`, `completeness rule` or `coupling constraint`), the `id`
    of the rule or coupling constraint, the `record`, the `tier` and `sense` (hard or soft, DC-9), what was
    found (`message`) and the field it is about (`place`). `coupling` and `status` say which coupling
    constraint graded it and the status it read; both None when none did."""

    kind: str
    id: str
    record: str
    tier: str
    sense: str
    message: str = ""
    place: str | None = None
    coupling: str | None = None
    status: str | None = None

    def __post_init__(self) -> None:
        # the message and the place are texts and are bounded; the rest names a rule, a record and a tier and is
        # kept as given (it is the finding's key)
        bound_fields(self, "message", "place")

    @property
    def key(self) -> tuple[str, str, str]:
        """DC-16's name of a finding: kind, id and record."""
        return (self.kind, self.id, self.record)

    @property
    def hard(self) -> bool:
        return self.sense == HARD


@dataclass(frozen=True)
class Judgement:
    """The findings of the state before and of the trial copy."""

    before: tuple[Finding, ...]
    after: tuple[Finding, ...]


class Judge(Protocol):
    def __call__(self, before: TrialCopy, after: TrialCopy) -> Judgement: ...


def introduced(judgement: Judgement) -> tuple[Finding, ...]:
    """The hard findings of the trial copy whose (kind, id, record) has no hard finding in the state before."""
    held = {f.key for f in judgement.before if f.hard}
    return tuple(f for f in judgement.after if f.hard and f.key not in held)


def present(judgement: Judgement) -> tuple[Finding, ...]:
    """The hard findings of the trial copy that were already in the state before."""
    held = {f.key for f in judgement.before if f.hard}
    return tuple(f for f in judgement.after if f.hard and f.key in held)


@dataclass(frozen=True)
class StateSpaceRefusal(Refusal):
    """DC-16: the result lies outside X by the action's doing. `findings` are the introduced hard findings;
    `present` the hard findings that were already in the state before (reported, not refusing)."""

    findings: tuple[Finding, ...] = ()
    present: tuple[Finding, ...] = ()


def refuse_outside(action: str, judgement: Judgement) -> StateSpaceRefusal | None:
    """The refusal of DC-16 for `action`, or None when it introduces no hard finding. Its texts list at most
    `LISTED` findings and count the rest."""
    new = introduced(judgement)
    if not new:
        return None
    shown = new[:LISTED]
    more = f" and {len(new) - LISTED} more" if len(new) > LISTED else ""
    kinds = sorted({f"{shown_name(f.kind)} `{shown_name(f.id)}`" for f in new})
    return StateSpaceRefusal(
        DomainRefusalKind.NOT_IN_STATE_SPACE,  # type: ignore[arg-type]  (the domain side's kind)
        found="; ".join(
            f"record `{shown_name(f.record)}`: {bounded_text(f.message) or 'a hard finding'}"
            for f in shown
        )
        + more,
        where="; ".join(
            f"{shown_name(f.kind)} `{shown_name(f.id)}` on record `{shown_name(f.record)}`"
            for f in shown
        )
        + more,
        required="no hard finding that the state before did not have: "
        + ", ".join(kinds[:LISTED])
        + (f" and {len(kinds) - LISTED} more" if len(kinds) > LISTED else ""),
        cause=DomainRefusalKind.NOT_IN_STATE_SPACE.value,
        detail=action,
        findings=new,
        present=present(judgement),
    )


class WholeJudge:
    """Judges each whole state by a function of the pairing: `findings_of(copy) -> findings`."""

    def __init__(self, findings_of: Callable[[TrialCopy], Iterable[Finding]]):
        self.findings_of = findings_of

    def __call__(self, before: TrialCopy, after: TrialCopy) -> Judgement:
        return Judgement(tuple(self.findings_of(before)), tuple(self.findings_of(after)))


def _digest(copy: TrialCopy) -> str:
    blob = json.dumps([copy.stage, copy.records], sort_keys=True, default=repr)
    return hashlib.sha256(blob.encode()).hexdigest()


class RegionJudge:
    """Judges a trial copy by the domain's shapes over the checked region, with the couplings in force.

    `graph_of(copy)` is the pairing's map of a state to the graph its shapes read; `name_of(record)` maps a
    finding's record (as the engine names it) to the record's name in the state (identity by default).
    `evaluator` holds the pairing's couplings (`ConcreteTool.evaluator()`), and `status_of(copy, name)`
    reads a record's status from a state; both are needed only where couplings are declared. `domain` and
    `records_of` (the domain and the pairing's reader of records from a graph, given together or not at all)
    let it run the rules no shape states whose kind has a checker of the base, over the region of the trial
    copy and over the whole state before, as the whole check does (DC-15: the checked region covers every
    rule). Without them only the rules a shape states are run, and the result is not the whole check's where
    the domain has such rules; a rule with neither a shape nor a checker of the base is never run here.

    The state before is judged whole once per state and kept; `whole_runs` counts those runs and
    `last_region` holds the last checked region, for inspection.
    """

    def __init__(
        self,
        registry: Registry,
        shapes: Graph,
        graph_of: Callable[[TrialCopy], Graph],
        *,
        name_of: Callable[[str], str] | None = None,
        tiers: Mapping[URIRef, str] | None = None,
        evaluator: Evaluator | None = None,
        status_of: Callable[[TrialCopy, str], Any] | None = None,
        domain: Domain | None = None,
        records_of: Callable[[Graph], Iterable[Record]] | None = None,
    ):
        if (domain is None) != (records_of is None):
            raise ValueError("a domain and a reader of records are given together, or neither")
        self.domain = domain
        self.records_of = records_of
        self.registry = registry
        self.shapes = shapes
        self.graph_of = graph_of
        self.name_of = name_of or (lambda record: record)
        self.tiers = tiers
        self.evaluator = evaluator
        self.status_of = status_of
        self.whole_runs = 0
        self.last_region: CheckedRegion | None = None
        self._held: tuple[str, Graph, tuple] | None = None

    def __call__(self, before: TrialCopy, after: TrialCopy) -> Judgement:
        digest = _digest(before)
        if self._held is not None and self._held[0] == digest:
            _, before_graph, raw_before = self._held
        else:
            before_graph = self.graph_of(before)
            raw_before = conform(
                before_graph, self.shapes, registry=self.registry, tiers=self.tiers
            ) + self._checked(before_graph)
            self.whole_runs += 1
            self._held = (digest, before_graph, raw_before)
        after_graph = self.graph_of(after)
        region = checked_region(self.registry, before_graph, after_graph)
        self.last_region = region
        raw_after = judge_region(
            self.registry,
            self.shapes,
            after_graph,
            region,
            raw_before,
            tiers=self.tiers,
            domain=self.domain,
            records_of=self.records_of,
        )
        return Judgement(self._grade(raw_before, before), self._grade(raw_after, after))

    def _checked(self, graph: Graph) -> tuple:
        """The findings, on the whole of `graph`, of the rules no shape states that a checker of the base runs
        (none without the domain and its reader)."""
        if self.domain is None or self.records_of is None:
            return ()
        stated = {str(r) for r in self.shapes.objects(None, CONFORM.rule)}
        rules = {
            i: r for i, r in self.registry.rules.items() if i not in stated and r.kind in CHECKERS
        }
        if not rules:
            return ()
        return run(Registry(rules, self.registry.exceptions), self.domain, self.records_of(graph))

    def _grade(self, raw: Iterable[Any], copy: TrialCopy) -> tuple[Finding, ...]:
        out = []
        for f in raw:
            rule = self.registry.rules[f.rule]
            kind = COMPLETENESS_RULE if rule.kind.startswith("completeness-") else CONSTRAINT
            name = self.name_of(f.record)
            base = Finding(kind, f.rule, name, f.tier, f.sense, f.message, f.place)
            graded = self._graded(f.rule, name, copy)
            if graded is False:
                continue  # a law of a coupling silences it
            if graded is None:
                out.append(base)
                continue
            law, status, tier = graded
            out.append(
                Finding(
                    COUPLING_CONSTRAINT if law else kind,
                    law or f.rule,
                    name,
                    tier,
                    f.sense,
                    f.message,
                    f.place,
                    coupling=law,
                    status=status,
                )
            )
        return tuple(out)

    def _graded(self, rule: str, name: str, copy: TrialCopy):
        """None when no coupling is in force on `rule`; False when a law silences the finding; else the
        law's id (or None), the status read and the tier."""
        ev = self.evaluator
        if ev is None or rule not in ev.facts.constraints:
            return None

        def read(record: str):
            if self.status_of is None:
                raise LookupError(
                    f"a coupling reads the status of {shown_name(record)}, and no reader is given"
                )
            return self.status_of(copy, record)

        got = ev.evaluate([CouplingFinding(rule, name)], read)
        if not got:
            return False
        g = got[0]
        if g.law is None:
            return None
        return g.law, g.status, g.tier

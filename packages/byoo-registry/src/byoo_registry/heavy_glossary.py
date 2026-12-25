"""The pairing `heavy-glossary`: the heavy process (SCAT's lifecycle) imposed on the glossary knowledge complex.

The two entries are the registry's own: the process `heavy` and the domain `glossary`, each reached through the
descriptor that lists it (`catalogue`), so the process is SCAT's as SCAT's pairing declares it. What the pairing
adds beside them, in `agentic-glossary`'s form (`pairing`), whose parts it reuses where they fit:

- the actions offered: those that change a record and that a glossary record can carry, each with an operation
  on records held as plain dicts (`stub` adds a record, `record_statement` writes its fields, which are its
  statements in the complex's graph, and may be trialled first, and `set_status` moves its status). SCAT's own bundle offers no action whose
  effect is on a page's body text, its link pages or its generated index, and neither does this one: the other
  writing actions, their admissibility entries, exemptions and the citations of those entries are left out;
- the name map (PC-35). Its record-type part reads each type the offered actions write as the glossary type whose
  definition plays the same part (`NAMES`, each entry with its reason); its tier part reads the heavy process's
  `error` as the glossary's `problem` (both block and neither is waived; kcg refuses the change), and `warning`
  is the same name on both sides;
- the done check the top status names (`reach-done`'s guard) and the reader the stage move from coding names,
  each over the glossary's findings;
- the sign-off coupling, the same rule as `agentic-glossary`'s: a canonical definition (a face) is explicit, and
  signed off, only by a person's act, here the coder's move to the top status carrying a person's signature (an
  attestation, PC-26). Below the top status a face that is explicit or carries `signedOffBy` or `signedOffAt` is a
  hard finding of the pairing's judgement (`UNATTESTED`), which the base refuses as outside the state space
  (DC-16); from it a CC-3 threshold puts `GLO-SIGNOFF` in force, and the operation of `set_status` writes the
  sign-off with the status in the person's one step. A face at the top status is not revised (the heavy
  process's lock on `record_statement`); a face moved back below it gives its sign-off up;
- the judge: each whole state through the glossary entry's findings, graded by the base's evaluator under this
  pairing's couplings (CC-7), judged whole (OD5 (a));
- the seed `lanterns`, the glossary entry's worked data at the stage of coding, each face it shows signed off
  at the top status and every other record at the initial one; the deciders enforced (PC-12).

`BUNDLE` is what an operator installs, as `byoo_registry.heavy_glossary:BUNDLE`.
"""

from __future__ import annotations

import functools
import hashlib
import json
from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from importlib.metadata import version
from typing import Any

from byoo.assembly import ConcreteTool, Pairing
from byoo.assembly.pair import Ask, GuardDecl, NameMap, PairDeclaration
from byoo.process import Effect, GuardRegistry, GuardVerdict, PredicateKind
from byoo.step import COUPLING_CONSTRAINT, Finding, TrialCopy, WholeJudge
from byoo_registry import catalogue, pairing
from byoo_registry.pairing import EXPLICIT, FACE, SIGNATURE, UNATTESTED

NAME = "heavy-glossary"
_HEAVY = catalogue.read().find("process", "heavy")
DOMAIN = pairing.DOMAIN
_WHOLE = catalogue.declared(_HEAVY.declaration)
(_SCHEME,) = _WHOLE.status_schemes
TOP = _SCHEME.values[-1]
"""The top status, which a person's signed move reaches past the done check (the order runs upward)."""
INFERRED = "inferred"
"""The provenance of a face no person has signed off (the glossary's value set)."""
STAGE = "code"
"""The stage of coding: its tools include every action offered here."""

NAMES = NameMap(
    record_types={
        # a group of people that holds the rest: SCAT's "group of individuals or organizations" with an
        # interest, the glossary's "group of readers, who use terms and trust sources"
        "stakeholder": "audience",
        # what that group holds: SCAT's interest held by a stakeholder, the glossary's word or phrase an
        # audience uses, to be defined
        "concern": "term",
        # what provides: SCAT's part of a system that provides an affordance, the glossary's document,
        # standard or authority that states a definition
        "technology": "source",
        # to whom an account is attributed: SCAT's person a narrative is attributed to, the glossary's
        # authority a definition is stated by
        "contributor": "source",
        # the relation from what provides to what is held: SCAT's affordance, "a relation" a technology offers
        # that addresses a concern, the glossary's edge by which a source defines a term
        "affordance": "definition",
        # the element bounded by edges that a person signs: SCAT's narrative, the union of the edges it
        # tells, set `done` with a person's signature; the glossary's face, closed by three edges and made
        # explicit by a person's sign-off
        "narrative": FACE,
    },
    tiers={"error": "problem"},
)
"""The name map: each record type the offered actions write read as a glossary type, and the tiers."""
_SIGNED_TYPE = next(t for t, d in NAMES.record_types.items() if d == FACE)

SIGN_OFF = replace(
    pairing.SIGN_OFF,
    status_type=_SIGNED_TYPE,
    threshold=TOP,
    reason=f"from the coder's signed move to `{TOP}` a face carries the sign-off given, as the glossary "
    "requires",
)
"""`agentic-glossary`'s threshold on `GLO-SIGNOFF`, read at the heavy process's top status."""


def _stub(copy: TrialCopy, params: Mapping[str, Any]) -> None:
    pairing._new(copy, params)
    copy.records[params["record"]][_SCHEME.status_field] = _SCHEME.initial


def _set_status(copy: TrialCopy, params: Mapping[str, Any]) -> None:
    held = pairing._held(copy, params["record"])
    held[_SCHEME.status_field] = params["to"]
    if held.get("type") != FACE:
        return
    if params["to"] == TOP:
        held["provenance"] = EXPLICIT
        held.update(
            {f: params[k] for f, k in zip(SIGNATURE, ("by", "at"), strict=True) if k in params}
        )
    elif held.get("provenance") == EXPLICIT:  # below the top status no face is signed off
        held["provenance"] = INFERRED
        for f in SIGNATURE:
            held.pop(f, None)


OPERATIONS = {"stub": _stub, "record_statement": pairing._revise, "set_status": _set_status}
"""One operation per action offered that changes X_D."""
TRIALLED = ("record_statement",)
"""The actions offered that also support a trial (PC-30): the revision, a rewrite of a record as SCAT's merge
and rename are of pages. A trial changes nothing, so this adds a way to look before landing and forces none."""


def _offered(whole):
    """The heavy process without the writing actions offered no operation, their admissibility entries and
    exemptions, and the citations of those entries, and with the revision trialled (`TRIALLED`); every other
    declaration as the process states it."""
    gone = {
        a.name
        for a in whole.actions
        if a.effect not in (Effect.READ, Effect.PROCESS_RECORD) and a.name not in OPERATIONS
    }
    cited = {("admissibility entry", n) for n in gone}
    return replace(
        whole,
        actions=tuple(
            replace(a, supports_trial=a.supports_trial or a.name in TRIALLED)
            for a in whole.actions
            if a.name not in gone
        ),
        admissibility=tuple(e for e in whole.admissibility if e.action not in gone),
        exemptions=tuple(e for e in whole.exemptions if e.action not in gone),
        attributes=tuple(
            replace(a, cites=tuple(c for c in a.cites if (c.kind, c.names[0]) not in cited))
            for a in whole.attributes
        ),
    )


PROCESS = _offered(_WHOLE)
GUARD = next(c.guard for c in PROCESS.status_changes if c.guard)
READER = next(t.predicate for t in PROCESS.transitions if t.trigger is PredicateKind.DETECT)

PAIRING = Pairing(
    process=PROCESS,
    domain=DOMAIN,
    tiers=catalogue.declared(_HEAVY.tiers),
    pair=PairDeclaration(
        operations=frozenset(OPERATIONS),
        guards=(
            GuardDecl(GUARD, "guard", (Ask("findings-of-scope", status=TOP),)),
            GuardDecl(
                READER,
                "reader",
                (
                    Ask("count-by-status", status=TOP, status_type=_SIGNED_TYPE),
                    Ask("findings-of-scope"),
                ),
            ),
        ),
        couplings=(SIGN_OFF,),
        names=NAMES,
    ),
    readers=(READER,),
)

# ---- the judge, the guard and the reader -------------------------------------------------------------------


def unattested(copy: TrialCopy) -> tuple[Finding, ...]:
    """Each face that is explicit or carries a sign-off while its status is below the top: hard, on the field."""
    out = []
    for name, rec in copy.records.items():
        status = copy.status_of(name)
        held = [k for k in SIGNATURE if rec.get(k)]
        held = ["provenance", *held] if rec.get("provenance") == EXPLICIT else held
        if rec.get("type") == FACE and status != TOP and held:
            said = f"it holds {', '.join(held)} at status {status}"
            message = f"a face is explicit or signed off only by a person's signed move to `{TOP}`; {said}"
            law = {"coupling": UNATTESTED, "status": status}
            out.append(
                Finding(
                    COUPLING_CONSTRAINT, UNATTESTED, name, "error", "hard", message, held[0], **law
                )
            )
    return tuple(out)


@functools.cache
def evaluator():
    """The base's evaluator over the pairing's couplings (built once)."""
    return ConcreteTool(PAIRING).evaluator()


def findings(copy: TrialCopy) -> tuple[Finding, ...]:
    """The glossary's findings on a whole state, graded by this pairing's evaluator as `agentic-glossary` grades
    them, with the sign-off read at this process's statuses (`unattested`) in place of that pairing's."""
    kept = [f for f in pairing.findings(copy, evaluator()) if f.id != UNATTESTED]
    out = [*kept, *unattested(copy)]
    return tuple(sorted(out, key=lambda f: (f.id, f.record, f.place or "", f.message)))


def judge() -> WholeJudge:
    """The step's judge: each whole state through `findings`, judged once."""
    held: dict[str, tuple[Finding, ...]] = {}

    def findings_of(copy: TrialCopy) -> tuple[Finding, ...]:
        key = hashlib.sha256(json.dumps(copy.records, sort_keys=True).encode()).hexdigest()
        if key not in held:
            held[key] = findings(copy)
        return held[key]

    return WholeJudge(findings_of)


def _done_check(subject: Any) -> GuardVerdict:
    """The guard on the top status: the record, read at it, has no hard finding of the glossary's rules, but
    the sign-off that the move itself writes (`GLO-SIGNOFF` from the top status)."""
    records = dict(subject.records)
    if subject.record not in records:
        return GuardVerdict(False, "the record is not held", "a record of the state")
    records[subject.record] = {**records[subject.record], _SCHEME.status_field: TOP}
    hard = sorted(
        {
            f.id
            for f in findings(TrialCopy(STAGE, records))
            if f.record == subject.record and f.sense == "hard" and f.id != SIGN_OFF.id
        }
    )
    if not hard:
        return GuardVerdict(True)
    found = f"the record has hard findings at `{TOP}`: {', '.join(hard)}"
    return GuardVerdict(False, found, f"no hard finding on the record at `{TOP}`", tuple(hard))


def _faces_done(copy: TrialCopy) -> tuple[bool, str]:
    """Holds when there is a face, every face is at the top status, and the state has no hard finding."""
    faces = [n for n, r in copy.records.items() if r.get("type") == FACE]
    done = sum(copy.status_of(n) == TOP for n in faces)
    hard = sum(f.sense == "hard" for f in findings(copy))
    detail = f"{done} of {len(faces)} faces {TOP}; {hard} hard findings"
    return bool(faces) and done == len(faces) and hard == 0, detail


def seed() -> TrialCopy:
    """The glossary entry's worked data at the stage of coding: a face it shows signed off is at the top status,
    every other record at the initial one."""
    records = {}
    for name, rec in pairing.seed().records.items():
        top = rec["type"] == FACE and rec.get("provenance") == EXPLICIT
        records[name] = {**rec, _SCHEME.status_field: TOP if top else _SCHEME.initial}
    return TrialCopy(STAGE, records)


# ---- the bundle ------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Bundle(pairing.Bundle):
    """`agentic-glossary`'s bundle with the guard and the reader the heavy process names."""

    guards: GuardRegistry | None = None
    readers: Mapping[str, Any] = field(default_factory=dict)


_WRITTEN = sorted({NAMES.record_types.get(t, t) for t in PROCESS.action("stub").writes})
PARAMS = {
    "stub": {
        "record": pairing.PARAMS["add_entry"]["record"],
        "type": pairing._row(f"the record's type, one of {', '.join(_WRITTEN)}"),
        "fields": pairing.PARAMS["add_entry"]["fields"],
    },
    "record_statement": pairing.PARAMS["revise_entry"],
    "set_status": {
        "record": pairing.PARAMS["accept"]["record"],
        "to": pairing._row(f"the status it moves to, one of {', '.join(_SCHEME.values)}"),
        "by": pairing.PARAMS["accept"]["by"],
        "at": pairing.PARAMS["accept"]["at"],
    },
}
"""The members of a request's `params` each offered action reads."""

BUNDLE = Bundle(
    name=NAME,
    pairing=PAIRING,
    operations=OPERATIONS,
    judge=judge(),
    versions={
        "byoo-registry": version("byoo-registry"),
        "byoo": version("byoo"),
        "process": f"{PROCESS.name} {PROCESS.version}",
        "domain": f"{DOMAIN.name} {DOMAIN.version}",
    },
    seeds={"lanterns": seed},
    attributes={
        pairing.QUESTIONS[a.key]: {
            "answer": a.answer,
            "cites": tuple((c.kind, *c.names) for c in a.cites),
        }
        for a in PROCESS.attributes
    },
    params=PARAMS,
    enforce_deciders=True,
    guards=GuardRegistry({GUARD: _done_check}),
    readers={READER: _faces_done},
)

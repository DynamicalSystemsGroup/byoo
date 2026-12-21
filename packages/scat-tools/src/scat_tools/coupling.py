"""SCAT's coupling declarations, read from `coupling.ini` and evaluated by the base (CC-3, CC-4, CC-8).

What a page's status does to what SCAT's domain constraints ask is declared here and nowhere else: the status from
which each field is required, the eleven rules whose severity follows status, and the rule that exists only from
the top status. The base's evaluator (`byoo.coupling`) reads the declarations through the order of the status set
and never by a name; SCAT's checks ask this module for the tier a finding carries at a status (`tier_at`) and for
the declared threshold of a field (`FIELD_THRESHOLDS`).

The declarations are checked by the base when this module is imported (CC-9): one the base refuses stops the
import with its reasons. The rules and their own tiers are those of `checks/rules.ini` (read here as text; the
registry that checks them against the TBox is `checks/problem.py`'s), the fields are those of `ontology/scat.ttl`,
the status set and the page types that carry a status are the process ontology's (`process/status.py`).
"""

import configparser
from functools import cache
from pathlib import Path

from byoo.coupling import (
    Coupling,
    Evaluator,
    Facts,
    Finding,
    OwnConstraint,
    Rung,
    StatusSet,
    TierSet,
    evaluate_as_if,
)
from byoo.domain import parse_declarations

from scat_tools.process.status import STATUS_SCHEME

COUPLING_FILE = Path(__file__).with_name("coupling.ini")
RULES_FILE = Path(__file__).with_name("checks") / "rules.ini"

TIERS = TierSet(("error", "warning"))  # strictest first
STATUSES = StatusSet(STATUS_SCHEME.values)  # least advanced first
# The top of the status set: the status a page is judged at when it is judged as it would stand at the end of its
# life (`Ctx`'s hypothetical status, handed to the evaluator; PC-19).
TOP = STATUSES.names[-1]
# The tier a finding carries when the status of its page is not read (missing, invalid, or no such page): the
# least strict tier of the set.
NOT_JUDGED_TIER = TIERS.names[-1]

_KEYS = {
    "threshold": {"kind", "constraint", "status_type", "from", "field", "reason"},
    "ladder": {"kind", "constraint", "status_type", "rungs", "reason"},
}
SILENT = "silent"


def _read(text: str) -> configparser.ConfigParser:
    cp = configparser.ConfigParser(
        interpolation=None, delimiters=("=",), comment_prefixes=("#",), inline_comment_prefixes=None
    )
    cp.optionxform = str
    cp.read_string(text)
    return cp


def _rungs(text: str, where: str) -> tuple[Rung, ...]:
    out = []
    for item in text.split(","):
        status, _, tier = (x.strip() for x in item.partition(":"))
        if not status or not tier:
            raise ValueError(f"{where}: rung `{item.strip()}` is not `status:tier`")
        out.append(Rung(status, None if tier == SILENT else tier))
    return tuple(out)


def load(text: str) -> tuple[tuple[Coupling, ...], dict[str, tuple[str, str]], tuple[str, str]]:
    """The declarations of `coupling.ini` text: the coupling constraints, the field each threshold is of
    (field key -> (constraint id, status)), and the tier and sense of a field's requirement."""
    cp = _read(text)
    own = (cp["fields"]["own_tier"], cp["fields"]["own_sense"])
    couplings: list[Coupling] = []
    fields: dict[str, tuple[str, str]] = {}
    for sid in (s for s in cp.sections() if s != "fields"):
        raw = {k: " ".join(v.split()) for k, v in cp[sid].items()}
        kind = raw.get("kind")
        if kind not in _KEYS:
            raise ValueError(f"{sid}: kind `{kind}` is not one of {sorted(_KEYS)}")
        unknown = sorted(set(raw) - _KEYS[kind])
        if unknown:
            raise ValueError(f"{sid}: `{unknown[0]}` is not a key of a {kind}")
        if kind == "threshold":
            couplings.append(
                Coupling(
                    sid,
                    kind,
                    raw["constraint"],
                    raw["status_type"],
                    raw["reason"],
                    threshold=raw["from"],
                )
            )
            if "field" in raw:
                fields[raw["field"]] = (raw["constraint"], raw["from"])
        else:
            couplings.append(
                Coupling(
                    sid,
                    kind,
                    raw["constraint"],
                    raw["status_type"],
                    raw["reason"],
                    ladder=_rungs(raw["rungs"], sid),
                )
            )
    return tuple(couplings), fields, own


def _facts(couplings, own: tuple[str, str]) -> Facts:
    rules = parse_declarations(RULES_FILE.read_text(encoding="utf-8"))["rules"]
    constraints = {rid: OwnConstraint(r["tier"], r["sense"]) for rid, r in rules.items()}
    for c in couplings:
        if c.constraint.startswith("field:"):
            constraints[c.constraint] = OwnConstraint(*own)
    return Facts(
        statuses={t: STATUSES for t in STATUS_SCHEME.record_types},
        tiers=TIERS,
        constraints=constraints,
    )


COUPLINGS, _FIELDS, _OWN = load(COUPLING_FILE.read_text(encoding="utf-8"))
FACTS = _facts(COUPLINGS, _OWN)
EVALUATOR = Evaluator(COUPLINGS, FACTS)  # refuses an invalid declaration with its reasons (CC-9)

# field key -> the status from which a page type that lists it as required requires it (the TBox's `required_from`)
FIELD_THRESHOLDS: dict[str, str] = {k: status for k, (_, status) in _FIELDS.items()}
# field key -> the domain constraint its threshold is declared on
FIELD_CONSTRAINT: dict[str, str] = {k: constraint for k, (constraint, _) in _FIELDS.items()}
# the constraints whose tier follows status: the rules marked `BY_STATUS` in `checks/problem.py`
LADDERED = frozenset(c.constraint for c in COUPLINGS if c.kind == "ladder")


@cache
def tier_at(constraint: str, status: str) -> str | None:
    """The tier a finding of `constraint` carries on a page whose status is `status`, or None when the
    declarations leave it silent at that status."""
    graded = EVALUATOR.evaluate([Finding(constraint, "")], lambda _record: status)
    return graded[0].tier if graded else None


def tier_judged(
    constraint: str, record: str, status: str, as_if: tuple[str, str] | None = None
) -> str | None:
    """The tier a finding of `constraint` on `record` carries when `status` is the status the record is read at.
    Under `as_if` (record, status) the base's evaluator judges the record as if it had that status, for the call
    only (PC-19, CC-5); with none this is `tier_at`."""
    if as_if is None:
        return tier_at(constraint, status)
    graded = evaluate_as_if(
        EVALUATOR, [Finding(constraint, record)], lambda _record: status, *as_if
    )
    return graded[0].tier if graded else None


def in_force_at_every_status(constraint: str) -> bool:
    """Whether the constraint is in effect at every status of the set (a threshold at the least status)."""
    return all(tier_at(constraint, s) is not None for s in STATUSES.names)


def graded_field(key: str) -> bool:
    """Whether the requirement of the field `key` is graded by status: it is not in effect at every status."""
    return not in_force_at_every_status(FIELD_CONSTRAINT[key])

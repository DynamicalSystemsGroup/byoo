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

The words of a fix or a message that follow status (form F10, R-10) are declared in the same file and read here:
the wording of a finding on each rung of its ladder (`wording`), the sentences that say how to do an action the
process refuses at a status (`STEPS_WORDS`, with the steps themselves read from the process instance's admissibility
table: `steps`, `reopened`), the words that name each status in the options of a fix (`status_words`), and the status
a page is born with (`INITIAL`). The base reads none of them; the text a check emits from them is the text it wrote
by hand before.
"""

import configparser
from dataclasses import dataclass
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
# The status a page is born with (the process ontology's `initial`): the born-with status a fix writes.
INITIAL = STATUS_SCHEME.initial
# The tier a finding carries when the status of its page is not read (missing, invalid, or no such page): the
# least strict tier of the set.
NOT_JUDGED_TIER = TIERS.names[-1]

_KEYS = {
    "threshold": {"kind", "constraint", "status_type", "from", "field", "reason"},
    "ladder": {"kind", "constraint", "status_type", "rungs", "reason"},
}
SILENT = "silent"
STEP_FORMS = ("with-middle", "advisory", "named")  # the forms of [steps] the checks use
WORDING_KINDS = ("wording", "status-words")  # sections that word a text and constrain no finding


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
    for sid in (s for s in cp.sections() if s not in ("fields", "steps")):
        raw = {k: " ".join(v.split()) for k, v in cp[sid].items()}
        kind = raw.get("kind")
        if kind in WORDING_KINDS:
            continue  # read by `load_wording`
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


@dataclass(frozen=True)
class Wording:
    """What a finding says on one rung of a ladder: its message, the words after the line it asks to put, and
    whether its fix also offers to set the page back."""

    what: str
    tail: str
    later: bool


_WORDING_KEYS = {"kind", "constraint", "tier", "what", "tail", "later", "reason"}
_STATUS_WORDS_KEYS = {"kind", "case", "reason"}


def load_wording(
    text: str, couplings
) -> tuple[dict[tuple[str, str], Wording], dict[str, str], dict[str, tuple[tuple[str, str], ...]]]:
    """The words of `coupling.ini` text that follow status: the wording of a finding on each rung (by rule and tier),
    the sentences for the steps that make an action admissible (by form), and the words that name each status
    (by case). The wording of a rule must be that of its ladder: one for each tier the ladder gives and none for
    another (a rule with no ladder is worded for the tier it has of its own); the words of a case must name each
    status of the set, in order. Anything else raises ValueError."""
    cp = _read(text)
    wording: dict[tuple[str, str], Wording] = {}
    status_words: dict[str, tuple[tuple[str, str], ...]] = {}
    for sid in (s for s in cp.sections() if s not in ("fields", "steps")):
        raw = {k: " ".join(v.split()) for k, v in cp[sid].items()}
        kind = raw.get("kind")
        if kind == "wording":
            if unknown := sorted(set(raw) - _WORDING_KEYS):
                raise ValueError(f"{sid}: `{unknown[0]}` is not a key of a wording")
            if missing := sorted(_WORDING_KEYS - set(raw)):
                raise ValueError(f"{sid}: a wording needs `{missing[0]}`")
            if raw["later"] not in ("yes", "no"):
                raise ValueError(f"{sid}: `later` is yes or no, not `{raw['later']}`")
            key = (raw["constraint"], raw["tier"])
            if key in wording:
                raise ValueError(f"{sid}: a second wording for {key[0]} at tier {key[1]}")
            wording[key] = Wording(raw["what"], raw["tail"], raw["later"] == "yes")
        elif kind == "status-words":
            if unknown := sorted(set(raw) - _STATUS_WORDS_KEYS - set(STATUSES.names)):
                raise ValueError(f"{sid}: `{unknown[0]}` is not a status of the set")
            words = tuple((s, raw[s]) for s in raw if s in STATUSES.names)
            if tuple(s for s, _ in words) != tuple(STATUSES.names):
                raise ValueError(f"{sid}: the words must name each status of the set, in order")
            status_words[raw["case"]] = words
    ladders = {c.constraint: c for c in couplings if c.kind == "ladder"}
    for rule in sorted({r for r, _ in wording} & set(ladders)):
        # a rule with no ladder gives its own tier at every status, and its wording is for that tier
        tiers = {r.tier for r in ladders[rule].ladder if r.tier is not None}
        worded = {t for r, t in wording if r == rule}
        if worded != tiers:
            raise ValueError(
                f"{rule}: its wording is for tiers {sorted(worded)}, its ladder gives {sorted(tiers)}"
            )
    steps = {k: " ".join(v.split()) for k, v in cp["steps"].items()} if "steps" in cp else {}
    if set(steps) != set(STEP_FORMS):
        raise ValueError(
            f"[steps]: the forms are {sorted(STEP_FORMS)}, the file has {sorted(steps)}"
        )
    return wording, steps, status_words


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

WORDING, STEPS_WORDS, STATUS_WORDS = load_wording(
    COUPLING_FILE.read_text(encoding="utf-8"), COUPLINGS
)
for _rule, _tier in WORDING:
    if _rule not in FACTS.constraints or _tier not in TIERS.names:
        raise ValueError(
            f"{_rule}: wording for a rule or a tier ({_tier}) the pairing does not have"
        )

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


# ---- the words that follow status (R-10)


def wording(constraint: str, tier: str) -> Wording:
    """What a finding of `constraint` says on the rung that gives it `tier` (the tier the evaluator gave it)."""
    return WORDING[(constraint, tier)]


def status_words(case: str) -> tuple[tuple[str, str], ...]:
    """Each status of the set with the words that name it in the options of a fix, in order."""
    return STATUS_WORDS[case]


@dataclass(frozen=True)
class Steps:
    """How to do `command` on a page at `status`, where the process refuses it: set the page to `away`, do it, and
    set it back to `back`."""

    status: str
    command: str
    away: str
    back: str


def _admitting_below(status: str, refused) -> str | None:
    """The nearest status below `status` at which `refused(status)` is false."""
    below = STATUSES.names[: STATUSES.names.index(status)]
    return next((s for s in reversed(below) if not refused(s)), None)


def steps(action: str, status: str | None) -> Steps | None:
    """The steps that make `action` admissible for a page at `status`, read from the process instance's
    admissibility table (the stage is not asked): None when the process does not refuse it there, and a
    ValueError when it does and no status below admits it. The command is the action as the tool names it."""
    from scat_tools.process import (
        instance,
    )  # not at import: the process instance imports the operations

    if status is None or not instance.refuses_status(action, status):
        return None
    away = _admitting_below(status, lambda s: instance.refuses_status(action, s))
    if away is None:
        raise ValueError(f"no status below `{status}` admits `{action}`: there is no way round")
    return Steps(status, action.replace("_", "-"), away, status)


@cache
def reopened() -> str:
    """The status a page at the top status is set back to, to be worked on again: the nearest one below the top
    at which none of the actions the process locks at the top status is refused (the process instance's)."""
    from scat_tools.process import instance  # as in `steps`

    got = _admitting_below(
        TOP, lambda s: any(instance.refuses_status(a, s) for a in instance.LOCKS)
    )
    if got is None:
        raise ValueError(f"no status below `{TOP}` leaves its locked actions admitted")
    return got

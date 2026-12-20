"""The rule registry: a domain's rules as declared data, and the runner that applies them (DC-9, DC-10, DC-11).

A rule is a declaration, not code: its id, its kind (DC-10, DC-11, or a recorded exception), its tier and sense
(DC-9), the record types, fields and edge types it names, and how it behaves along the status axis. The
registry checks every declaration against the domain ontology it was written for when it is loaded, and
refuses a malformed one with the reason, the place and what was required (R-10). It reports every refusal of
a declaration at once.

Status is opaque here. A rule that follows status, or exists only from some status, says so with a form
(`threshold`, `ladder` or `only-from`) and the name of a status that it stores as the text it is. The
registry never orders, compares or looks up a status: reading a record's status and judging whether it has
reached the named one is the pairing's, and the pairing hands the outcome to the runner through `tier_of`.

The base holds the checkers of a few kinds of constraint (the ones that need only the records and the domain).
A rule of any other kind, or a rule a pairing wants to check its own way, is run through a function the pairing
supplies by rule id; the base then only carries the declaration and the finding. Nothing here reads or writes
a file: `parse_declarations` takes text and the runner takes records.
"""

from __future__ import annotations

import configparser
from collections.abc import Callable, Collection, Iterable, Mapping
from dataclasses import dataclass

from byoo.domain import completeness
from byoo.domain.loader import Domain

# DC-10: the kinds of constraint the base provides a checker for; DC-11: the completeness families.
KINDS = (
    "field-presence",
    "value-in-set",
    "reference-cardinality",
    "reference-resolves",
    "edge-ends",
    "identity-unique",
    "identity-equal-across-scopes",
    "completeness-reference-resolution",
    "completeness-connectivity",
    "completeness-coverage",
)
# The one exception class recorded by the base itself (domain contract, open point 1). A declaration may
# record others, each with its reason, in its `exceptions` table.
BASE_EXCEPTIONS = {
    "written-form": "the rule checks how a record is written, not what it means; it moves with the written "
    "form that storage chooses (domain contract, open point 1)",
}
SENSES = ("hard", "soft")
STATUS_FORMS = ("threshold", "ladder", "only-from")
_FOLLOWING = ("threshold", "ladder")  # the forms whose tier changes with status
_RULE_KEYS = {"kind", "tier", "sense", "types", "fields", "edge_types", "status", "note", "count"}
_STATUS_KEYS = {"form", "from", "tier_from", "sense_from"}


@dataclass(frozen=True)
class Refusal:
    """One reason a declaration is refused."""

    place: str  # where: the rule and the key
    reason: str  # what is wrong
    required: str  # what was required

    def __str__(self) -> str:
        return f"{self.place}: {self.reason}; required: {self.required}"


class DeclarationError(ValueError):
    """A declaration was refused when the registry was loaded; `refusals` holds every reason."""

    def __init__(self, refusals: Iterable[Refusal]):
        self.refusals = tuple(refusals)
        super().__init__("; ".join(str(r) for r in self.refusals) or "declaration refused")

    def __str__(self) -> str:
        return "\n".join(str(r) for r in self.refusals)


@dataclass(frozen=True)
class StatusBehaviour:
    """How a rule behaves along the status axis. Every status is a name this module never compares."""

    form: str  # one of STATUS_FORMS
    from_status: str  # the status the behaviour starts from, as written
    tier_from: str | None = None  # the tier at and above that status (threshold, ladder)
    sense_from: str | None = None  # the sense at and above it


@dataclass(frozen=True)
class Rule:
    id: str
    kind: str
    tier: str  # the tier of a finding; for a rule that follows status, the tier below its status
    sense: str  # hard or soft, at that tier
    types: tuple[str, ...] = ()
    fields: tuple[str, ...] = ()
    edge_types: tuple[str, ...] = ()
    status: StatusBehaviour | None = None
    note: str | None = None
    count: int | None = None  # DC-11: the least number a connectivity or coverage rule asks for

    @property
    def follows_status(self) -> bool:
        return self.status is not None and self.status.form in _FOLLOWING


@dataclass(frozen=True)
class Registry:
    rules: dict[str, Rule]  # by id, in the order declared
    exceptions: dict[str, str]  # exception kind -> reason, the base's and the declaration's

    def following_status(self) -> tuple[str, ...]:
        """The ids of the rules whose tier follows status."""
        return tuple(i for i, r in self.rules.items() if r.follows_status)

    def with_status_behaviour(self) -> tuple[str, ...]:
        """The ids of every rule that declares a behaviour along the status axis."""
        return tuple(i for i, r in self.rules.items() if r.status is not None)

    def tier_table(self, follows_status: str) -> dict[str, str]:
        """id -> tier, in declared order; `follows_status` stands for the tier of a rule that follows status."""
        return {i: (follows_status if r.follows_status else r.tier) for i, r in self.rules.items()}


def _text(v) -> str | None:
    return v.strip() if isinstance(v, str) and v.strip() else None


def _names(v) -> list[str] | None:
    if isinstance(v, str):
        v = [v]
    if isinstance(v, (list, tuple)) and all(isinstance(x, str) and x.strip() for x in v):
        return [x.strip() for x in v]
    return None


def load_registry(
    declarations: Mapping, domain: Domain, tiers: Collection[str] | None = None
) -> Registry:
    """Read declared rules against the domain ontology they are written for.

    `declarations` is `{"rules": {id: {...}}, "exceptions": {kind: reason}}`; the keys of a rule are `kind`,
    `tier`, `sense`, `types`, `fields`, `edge_types`, `status` (`form`, `from`, `tier_from`, `sense_from`)
    and `note`. `tiers` is the tier set the pairing declares (DC-9: the process side owns it); None accepts any
    tier named. Raises DeclarationError, holding every refusal, when any declaration is malformed.
    """
    bad: list[Refusal] = []
    exceptions = dict(BASE_EXCEPTIONS)
    for name, reason in (declarations.get("exceptions") or {}).items():
        if _text(reason) is None:
            bad.append(
                Refusal(
                    f"exceptions, key `{name}`", "an exception with no reason", "a reason in words"
                )
            )
            reason = ""
        exceptions[name] = reason
    raw_rules = declarations.get("rules") or {}
    if not raw_rules:
        bad.append(
            Refusal("declaration", "it declares no rules", "at least one rule under `rules`")
        )
    tier_list = ", ".join(sorted(tiers)) if tiers is not None else None
    tier_need = f"one of the declared tiers: {tier_list}" if tiers is not None else "a tier name"
    rules: dict[str, Rule] = {}
    for rid, raw in raw_rules.items():

        def refuse(key: str, reason: str, required: str, rid=rid):
            bad.append(Refusal(f"rule {rid}, key `{key}`", reason, required))

        def tier_ok(key: str, value, rid=rid) -> str | None:
            t = _text(value)
            if t is None:
                refuse(key, "no tier", tier_need)
            elif tiers is not None and t not in tiers:
                refuse(key, f"tier `{t}` is not declared", tier_need)
            else:
                return t
            return None

        def sense_ok(key: str, value) -> str | None:
            s = _text(value)
            if s is None:
                refuse(key, "no sense", "hard or soft")
            elif s not in SENSES:
                refuse(key, f"sense `{s}` is neither hard nor soft", "hard or soft")
            else:
                return s
            return None

        for k in sorted(set(raw) - _RULE_KEYS):
            refuse(
                k, f"`{k}` is not a key of a rule declaration", f"keys among {sorted(_RULE_KEYS)}"
            )
        kind = _text(raw.get("kind"))
        if kind is None:
            refuse("kind", "no kind", "a kind of DC-10 or DC-11, or a recorded exception")
        elif kind not in KINDS and kind not in exceptions:
            refuse(
                "kind",
                f"kind `{kind}` is outside DC-10 and DC-11 and no exception is recorded for it",
                "a kind of DC-10 or DC-11, or a recorded exception with its reason "
                f"(recorded: {', '.join(sorted(exceptions))})",
            )
        tier = tier_ok("tier", raw.get("tier"))
        sense = sense_ok("sense", raw.get("sense"))

        types = _names(raw.get("types", []))
        if types is None:
            refuse("types", "not a list of names", "a list of record type keys")
            types = []
        for t in types:
            if domain.record_type(t) is None:
                refuse(
                    "types", f"type `{t}` is not declared by the domain", "a declared record type"
                )
        fields = _names(raw.get("fields", []))
        if fields is None:
            refuse("fields", "not a list of names", "a list of field keys")
            fields = []
        if fields and not types:
            refuse("fields", "it names fields and no type", "the types whose fields these are")
        for t in (x for x in types if domain.record_type(x) is not None):
            for f in fields:
                if domain.record_type(t).field(f) is None:
                    refuse(
                        "fields",
                        f"field `{f}` is not declared by type `{t}`",
                        f"a field declared by every type the rule names ({', '.join(types)})",
                    )
        edges = _names(raw.get("edge_types", []))
        if edges is None:
            refuse("edge_types", "not a list of names", "a list of edge type slugs")
            edges = []
        for e in edges:
            if domain.edge_type(e) is None:
                refuse(
                    "edge_types",
                    f"edge type `{e}` is not declared by the domain",
                    "a declared edge type",
                )

        status = _status(raw.get("status"), refuse, tier_ok, sense_ok)
        for key, reason, required in completeness.refusals(
            kind, types, fields, raw.get("count"), domain
        ):
            refuse(key, reason, required)
        if kind is not None and tier is not None and sense is not None:
            rules[rid] = Rule(
                rid, kind, tier, sense, tuple(types), tuple(fields), tuple(edges), status,
                _text(raw.get("note")), completeness.read_count(raw.get("count"))[0],
            )  # fmt: skip
    if bad:
        raise DeclarationError(bad)
    return Registry(rules, exceptions)


def _status(raw, refuse, tier_ok, sense_ok) -> StatusBehaviour | None:
    if raw is None:
        return None
    if not isinstance(raw, Mapping):
        refuse(
            "status",
            "not a mapping",
            "form, from, and for a threshold or ladder tier_from, sense_from",
        )
        return None
    for k in sorted(set(raw) - _STATUS_KEYS):
        refuse(
            f"status.{k}",
            f"`{k}` is not a key of a status behaviour",
            f"keys among {sorted(_STATUS_KEYS)}",
        )
    form = _text(raw.get("form"))
    if form is None or form not in STATUS_FORMS:
        refuse("status.form", f"form `{form}` is not known", f"one of {', '.join(STATUS_FORMS)}")
        return None
    frm = _text(raw.get("from"))
    if frm is None:
        refuse("status.from", "no status named", "the name of the status the behaviour starts from")
    tier_from = sense_from = None
    if form in _FOLLOWING:
        tier_from = tier_ok("status.tier_from", raw.get("tier_from"))
        sense_from = sense_ok("status.sense_from", raw.get("sense_from"))
    if frm is None or (form in _FOLLOWING and (tier_from is None or sense_from is None)):
        return None
    return StatusBehaviour(form, frm, tier_from, sense_from)


_LISTS = ("types", "fields", "edge_types")
_STATUS_OPTIONS = {"status_form": "form", "status_from": "from", "status_tier_from": "tier_from",
                   "status_sense_from": "sense_from"}  # fmt: skip


def parse_declarations(text: str) -> dict:
    """Read declarations written as INI text into the mapping `load_registry` takes.

    A section is a rule id; the section `exceptions` holds `kind = reason` lines. In a rule, `types`,
    `fields` and `edge_types` are comma-separated lists and the `status_*` options form its `status`.
    An option the form does not know is passed on as it is, to be refused by the loader.
    """
    cp = configparser.ConfigParser(
        interpolation=None, delimiters=("=",), comment_prefixes=("#",), inline_comment_prefixes=None
    )
    cp.optionxform = str
    cp.read_string(text)
    out: dict = {"rules": {}, "exceptions": {}}
    for section in cp.sections():
        items = dict(cp.items(section))
        if section == "exceptions":
            out["exceptions"] = {k: " ".join(v.split()) for k, v in items.items()}
            continue
        rule: dict = {}
        status: dict = {}
        for k, v in items.items():
            v = " ".join(v.split())
            if k in _LISTS:
                rule[k] = [x.strip() for x in v.split(",") if x.strip()]
            elif k in _STATUS_OPTIONS:
                status[_STATUS_OPTIONS[k]] = v
            else:
                rule[k] = v
        if status:
            rule["status"] = status
        out["rules"][section] = rule
    return out


# the runner


@dataclass(frozen=True)
class Record:
    """A record of X_D handed to the runner: an id, a record type key and its field values."""

    id: str
    type: str
    values: Mapping[str, object]


@dataclass(frozen=True)
class Finding:
    rule: str
    tier: str
    sense: str
    record: str
    message: str
    place: str | None = None  # the field the finding is about


def _blank(v) -> bool:
    return (
        v is None
        or (isinstance(v, str) and not v.strip())
        or (isinstance(v, (list, tuple)) and not v)
    )


def _values(v) -> list:
    return [] if v is None else list(v) if isinstance(v, (list, tuple)) else [v]


def _field_presence(rule, domain, records):
    for r in records:
        if r.type in rule.types:
            for f in rule.fields:
                if _blank(r.values.get(f)):
                    yield r.id, f"field `{f}` is missing or blank", f


def _value_in_set(rule, domain, records):
    for r in records:
        if r.type in rule.types:
            for f in rule.fields:
                allowed = domain.value_set(r.type, f)
                for v in _values(r.values.get(f)) if allowed is not None else ():
                    if v not in allowed:
                        yield r.id, f"`{v}` is not in the value set of `{f}`", f


def _reference_resolves(rule, domain, records):
    by_id = {r.id: r.type for r in records}
    for r in records:
        if r.type in rule.types:
            for f in rule.fields:
                decl = domain.record_type(r.type).field(f)
                target = decl.target_type if decl else None
                for v in _values(r.values.get(f)) if target else ():
                    if by_id.get(v) != target:
                        yield r.id, f"`{v}` does not reach a `{target}` record", f


def _identity_unique(rule, domain, records):
    seen: dict[tuple, list[str]] = {}
    for r in records:
        if r.type in rule.types:
            key = (r.type, *(str(r.values.get(f, "")).strip() for f in rule.fields))
            if all(key[1:]):
                seen.setdefault(key, []).append(r.id)
    for ids in seen.values():
        if len(ids) > 1:
            for i in ids:
                yield i, f"identity ({', '.join(rule.fields)}) is shared by {', '.join(ids)}", None


CHECKERS: dict[str, Callable] = {
    "field-presence": _field_presence,
    "value-in-set": _value_in_set,
    "reference-resolves": _reference_resolves,
    "identity-unique": _identity_unique,
    **completeness.CHECKERS,  # DC-11: the three completeness families
}


def run(
    registry: Registry,
    domain: Domain,
    records: Iterable[Record],
    checks: Mapping[str, Callable] | None = None,
    tier_of: Callable[[Rule, Record], str | None] | None = None,
) -> tuple[Finding, ...]:
    """Apply every rule of the registry to the records and return the findings, rule by rule.

    `checks` maps a rule id to a function `(rule, domain, records) -> iterable of (record id, message)` that the
    pairing supplies in place of the base's checker of the rule's kind. `tier_of(rule, record)` is where a
    pairing evaluates status behaviour: it returns the tier to report, or None to report nothing; the default
    reports the declared tier. A rule with neither a checker of its kind nor a supplied function raises
    LookupError before anything is checked.
    """
    records = list(records)
    checks = checks or {}
    plan = []
    for rule in registry.rules.values():
        fn = checks.get(rule.id) or CHECKERS.get(rule.kind)
        if fn is None:
            raise LookupError(
                f"rule {rule.id} of kind `{rule.kind}` has no checker: none in the base, none supplied"
            )
        plan.append((rule, fn))
    by_id = {r.id: r for r in records}
    out: list[Finding] = []
    for rule, fn in plan:
        for item in fn(rule, domain, records):
            rid, message, place = (*item, None)[:3]
            rec = by_id[rid]
            tier = rule.tier if tier_of is None else tier_of(rule, rec)
            if tier is None:
                continue
            high = rule.status is not None and tier == rule.status.tier_from
            sense = rule.status.sense_from if high and tier != rule.tier else rule.sense
            out.append(Finding(rule.id, tier, sense, rid, message, place))
    return tuple(out)

"""The rule registry: a domain's rules as declared data, and the runner that applies them (DC-9, DC-10, DC-11).

A rule is a declaration, not code: its id, its kind (DC-10, DC-11, or a recorded exception), its tier and sense
(DC-9), and the record types, fields and edge types it names. The
registry checks every declaration against the domain ontology it was written for when it is loaded, and
refuses a malformed one with the reason, the place and what was required (R-10). It reports every refusal of
a declaration at once.

A rule declares no behaviour along the status axis: what a status does to a rule is the pairing's, declared as a
coupling constraint (the base's coupling part) and handed to the runner through `tier_of`. The registry holds the
rule's own tier and sense (DC-9) and never reads, orders or compares a status.

The base holds the checkers of a few kinds of constraint (the ones that need only the records and the domain).
A rule of any other kind, or a rule a pairing wants to check its own way, is run through a function the pairing
supplies by rule id; the base then only carries the declaration and the finding. Nothing here reads or writes
a file: `parse_declarations` takes text and the runner takes records.
"""

from __future__ import annotations

import configparser
import re
from collections.abc import Callable, Collection, Iterable, Mapping
from dataclasses import dataclass

from byoo.bounded import bound_fields
from byoo.domain import completeness
from byoo.domain.loader import Domain
from byoo.shown import bounded_text, joined, shown_name, shown_names, sorted_names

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
LOCALITIES = ("record", "neighbourhood", "global")
_RULE_KEYS = {
    "kind",
    "tier",
    "sense",
    "types",
    "fields",
    "edge_types",
    "note",
    "count",
    "locality",
    "existence",
}
# The one value of the optional key `existence` of a `reference-resolves` rule (DC-9): existence is checked by a
# completeness rule of reference resolution (DC-11) over the same types and fields, so the rule reports only a
# value that reaches a record of a type its reference does not list, or a blank value, which the completeness
# rule reads as absent (a fault is reported once).
EXISTENCE_ELSEWHERE = "elsewhere"
_EXISTENCE_KIND = "reference-resolves"
_LOCALITY_FORMS = "record, neighbourhood <n> (n hops, 1 or more) or global: <reason>"
NOT_DECLARED = "no locality is declared, so the rule is read as global"


@dataclass(frozen=True)
class Refusal:
    """One reason a declaration is refused."""

    place: str  # where: the rule and the key
    reason: str  # what is wrong
    required: str  # what was required

    def __post_init__(self) -> None:
        bound_fields(self, "place", "reason", "required")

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
class Rule:
    id: str
    kind: str
    tier: str  # the tier of a finding (DC-9): the rule's own tier, which a coupling constraint may lower
    sense: str  # hard or soft, at that tier
    types: tuple[str, ...] = ()
    fields: tuple[str, ...] = ()
    edge_types: tuple[str, ...] = ()
    note: str | None = None
    count: int | None = None  # DC-11: the least number a connectivity or coverage rule asks for
    # How far the rule looks from the record it judges: `record` (the record alone), `neighbourhood` (the
    # record and the records within `reach` hops along references and edges, in either direction) or `global`
    # (the whole state; `locality_reason` says why it cannot be less). A rule that states none is global: the
    # safe reading, which changes cost only (`locality_declared` is False then).
    locality: str = "global"
    reach: int | None = None
    locality_reason: str | None = NOT_DECLARED
    locality_declared: bool = False
    # DC-9: a `reference-resolves` rule declaring `existence = elsewhere` reports only a value that reaches a
    # record of an unlisted type, or a blank value; with the key absent (the default) it reports a value that
    # reaches no record too.
    existence_elsewhere: bool = False


@dataclass(frozen=True)
class Registry:
    rules: dict[str, Rule]  # by id, in the order declared
    exceptions: dict[str, str]  # exception kind -> reason, the base's and the declaration's

    def tier_table(self) -> dict[str, str]:
        """id -> tier, in declared order."""
        return {i: r.tier for i, r in self.rules.items()}


def _text(v) -> str | None:
    return v.strip() if isinstance(v, str) and v.strip() else None


def _names(v) -> list[str] | None:
    if isinstance(v, str):
        v = [v]
    if isinstance(v, (list, tuple)) and all(isinstance(x, str) and x.strip() for x in v):
        return [x.strip() for x in v]
    return None


def read_locality(
    value,
) -> tuple[tuple[str, int | None, str | None] | None, tuple[str, str] | None]:
    """Read the statement of a rule's locality: `record`, `neighbourhood <n>` or `global: <reason>`.

    Returns `((locality, reach, reason), None)`, or `(None, (reason, required))` for a malformed statement.
    """
    if not isinstance(value, str):
        return None, ("it is not text", _LOCALITY_FORMS)
    text = " ".join(value.split())
    if not text:
        return None, ("no locality", _LOCALITY_FORMS)
    word, _, rest = text.partition(" ")
    head, _, tail = text.partition(":")
    if head.strip() == "global" or word == "global":
        reason = tail.strip() if head.strip() == "global" else ""
        if not reason:
            return None, ("a global rule gives no reason", "global: <reason>, the reason in words")
        return ("global", None, reason), None
    if word == "record":
        if rest:
            return None, (
                f"a record rule is given a reach (`{shown_name(rest)}`)",
                "record alone: a record rule looks at the record only and has no reach",
            )
        return ("record", None, None), None
    if word == "neighbourhood":
        if not rest:
            return None, (
                "a neighbourhood rule gives no reach",
                "neighbourhood <n>, n the whole number of hops, 1 or more",
            )
        if rest.isascii() and rest.isdigit() and int(rest) >= 1:
            return ("neighbourhood", int(rest), None), None
        return None, (
            f"the reach `{shown_name(rest)}` is not a whole number of hops",
            "neighbourhood <n>, n the whole number of hops, 1 or more",
        )
    return None, (f"locality `{shown_name(word)}` is none of the three", _LOCALITY_FORMS)


def load_registry(
    declarations: Mapping, domain: Domain, tiers: Collection[str] | None = None
) -> Registry:
    """Read declared rules against the domain ontology they are written for.

    `declarations` is `{"rules": {id: {...}}, "exceptions": {kind: reason}}`; the keys of a rule are `kind`,
    `tier`, `sense`, `types`, `fields`, `edge_types`, `note`, `count`, `locality` and `existence`. `tiers` is the tier set the pairing declares (DC-9: the process side owns it); None accepts any
    tier named. Raises DeclarationError, holding every refusal, when any declaration is malformed.
    """
    bad: list[Refusal] = []
    exceptions = dict(BASE_EXCEPTIONS)
    for name, reason in (declarations.get("exceptions") or {}).items():
        if _text(reason) is None:
            bad.append(
                Refusal(
                    f"exceptions, key `{shown_name(name)}`",
                    "an exception with no reason",
                    "a reason in words",
                )
            )
            reason = ""
        exceptions[name] = reason
    raw_rules = declarations.get("rules") or {}
    if not raw_rules:
        bad.append(
            Refusal("declaration", "it declares no rules", "at least one rule under `rules`")
        )
    tier_list = joined(sorted_names(tiers)) if tiers is not None else None
    tier_need = f"one of the declared tiers: {tier_list}" if tiers is not None else "a tier name"
    rules: dict[str, Rule] = {}
    for rid, raw in raw_rules.items():

        def refuse(key: str, reason: str, required: str, rid=rid):
            place = f"rule {shown_name(rid)}, key `{shown_name(key)}`"
            bad.append(Refusal(place, reason, required))

        def tier_ok(key: str, value, rid=rid) -> str | None:
            t = _text(value)
            if t is None:
                refuse(key, "no tier", tier_need)
            elif tiers is not None and t not in tiers:
                refuse(key, f"tier `{shown_name(t)}` is not declared", tier_need)
            else:
                return t
            return None

        def sense_ok(key: str, value) -> str | None:
            s = _text(value)
            if s is None:
                refuse(key, "no sense", "hard or soft")
            elif s not in SENSES:
                refuse(key, f"sense `{shown_name(s)}` is neither hard nor soft", "hard or soft")
            else:
                return s
            return None

        for k in sorted(set(raw) - _RULE_KEYS):
            refuse(
                k,
                f"`{shown_name(k)}` is not a key of a rule declaration",
                f"keys among {sorted(_RULE_KEYS)}",
            )
        kind = _text(raw.get("kind"))
        if kind is None:
            refuse("kind", "no kind", "a kind of DC-10 or DC-11, or a recorded exception")
        elif kind not in KINDS and kind not in exceptions:
            refuse(
                "kind",
                f"kind `{shown_name(kind)}` is outside DC-10 and DC-11 and no exception is "
                "recorded for it",
                "a kind of DC-10 or DC-11, or a recorded exception with its reason "
                f"(recorded: {joined(sorted_names(exceptions))})",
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
                    "types",
                    f"type `{shown_name(t)}` is not declared by the domain",
                    "a declared record type",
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
                        f"field `{shown_name(f)}` is not declared by type `{shown_name(t)}`",
                        f"a field declared by every type the rule names ({joined(types)})",
                    )
        edges = _names(raw.get("edge_types", []))
        if edges is None:
            refuse("edge_types", "not a list of names", "a list of edge type slugs")
            edges = []
        for e in edges:
            if domain.edge_type(e) is None:
                refuse(
                    "edge_types",
                    f"edge type `{shown_name(e)}` is not declared by the domain",
                    "a declared edge type",
                )

        for key, reason, required in completeness.refusals(
            kind, types, fields, raw.get("count"), domain
        ):
            refuse(key, reason, required)
        stated = {}
        if "locality" in raw:
            read, why = read_locality(raw["locality"])
            if why is not None:
                refuse("locality", *why)
            else:
                stated = dict(
                    zip(("locality", "reach", "locality_reason"), read, strict=True),
                    locality_declared=True,
                )
        if "existence" in raw:
            value = raw["existence"]
            if kind is not None and kind != _EXISTENCE_KIND:
                refuse(
                    "existence",
                    f"a rule of kind `{shown_name(kind)}` takes no `existence`",
                    f"the key on a `{_EXISTENCE_KIND}` rule only",
                )  # RR-87
            elif _text(value) != EXISTENCE_ELSEWHERE:
                refuse(
                    "existence",
                    f"existence `{shown_name(value)}` is not `{EXISTENCE_ELSEWHERE}`",
                    f"{EXISTENCE_ELSEWHERE}, or the key left out",
                )  # RR-86
            elif kind is not None:
                stated["existence_elsewhere"] = True
        if kind is not None and tier is not None and sense is not None:
            rules[rid] = Rule(
                rid, kind, tier, sense, tuple(types), tuple(fields), tuple(edges),
                _text(raw.get("note")), completeness.read_count(raw.get("count"))[0],
                **stated,
            )  # fmt: skip
    bad.extend(_existence_left_to_no_rule(rules))
    if bad:
        raise DeclarationError(bad)
    return Registry(rules, exceptions)


def _existence_left_to_no_rule(rules: Mapping[str, Rule]) -> list[Refusal]:
    """RR-88: a rule that leaves existence elsewhere, for each type and field no completeness rule of reference
    resolution covers (one listing no fields covers every reference field of its types)."""
    resolving = [r for r in rules.values() if r.kind == completeness.REFERENCE_RESOLUTION]
    out = []
    for r in rules.values():
        if not r.existence_elsewhere:
            continue
        for t in r.types:
            for f in r.fields:
                if not any(t in c.types and (not c.fields or f in c.fields) for c in resolving):
                    out.append(
                        Refusal(
                            f"rule {shown_name(r.id)}, key `existence`",
                            "existence is left elsewhere, and no completeness rule of reference "
                            f"resolution covers type `{shown_name(t)}`, field `{shown_name(f)}`",
                            f"a `{completeness.REFERENCE_RESOLUTION}` rule over each of the rule's "
                            "types and fields, or the key left out",
                        )
                    )
    return out


_LISTS = ("types", "fields", "edge_types")


def _sections_written_twice(text: str) -> dict[str, int]:
    """The sections that the INI text opens more than once, with how many times (a comment opens none)."""
    seen: dict[str, int] = {}
    for line in text.splitlines():
        m = re.match(r"\[([^\]]+)\]", line)
        if m:
            seen[m.group(1)] = seen.get(m.group(1), 0) + 1
    return {name: n for name, n in seen.items() if n > 1}


def parse_declarations(text: str) -> dict:
    """Read declarations written as INI text into the mapping `load_registry` takes.

    A section is a rule id; the section `exceptions` holds `kind = reason` lines. In a rule, `types`,
    `fields` and `edge_types` are comma-separated lists. An option the form does not know is passed on as it
    is, to be refused by the loader.
    """
    twice = _sections_written_twice(text)
    if twice:  # a rule id used twice: a refusal or a finding would not name one rule
        raise DeclarationError(
            Refusal(
                "exceptions" if name == "exceptions" else f"rule {shown_name(name)}",
                f"an id used more than once: the section `{shown_name(name)}` is written {count} "
                "times",
                "rule ids unique, so that a refusal or a finding names one rule",
            )
            for name, count in twice.items()
        )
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
        for k, v in items.items():
            v = " ".join(v.split())
            rule[k] = [x.strip() for x in v.split(",") if x.strip()] if k in _LISTS else v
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

    def __post_init__(self) -> None:
        # the message is text and is bounded; the rest names a rule, a record and a field and is kept as given
        bound_fields(self, "message")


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
                    yield r.id, f"field `{shown_name(f)}` is missing or blank", f


def _value_in_set(rule, domain, records):
    for r in records:
        if r.type in rule.types:
            for f in rule.fields:
                allowed = domain.value_set(r.type, f)
                for v in _values(r.values.get(f)) if allowed is not None else ():
                    if v not in allowed:
                        yield (
                            r.id,
                            f"`{shown_name(v)}` is not in the value set of `{shown_name(f)}`",
                            f,
                        )


def _reached(by_id: dict, v) -> str | None:
    """The type of the record `v` names; None when it names none (a mapping or a nested list names none)."""
    try:
        return by_id.get(v)
    except TypeError:
        return None


def _read_as_absent(v) -> bool:
    """A blank text (empty, or white space only), which a completeness rule reads as absent (`_present`)."""
    return isinstance(v, str) and not v.strip()


def _reference_resolves(rule, domain, records):
    by_id = {r.id: r.type for r in records}
    words: dict[
        tuple, tuple[tuple, str]
    ] = {}  # (type, field) -> its targets and their words, built once
    for r in records:
        if r.type in rule.types:
            for f in rule.fields:
                if (r.type, f) not in words:
                    decl = domain.record_type(r.type).field(f)
                    targets = decl.target_types if decl and decl.target_type else ()
                    words[r.type, f] = (targets, shown_names(targets))
                targets, reach = words[r.type, f]
                for v in _values(r.values.get(f)) if targets else ():
                    reached = _reached(by_id, v)
                    if reached is None and rule.existence_elsewhere and not _read_as_absent(v):
                        continue  # existence is another rule's (DC-9, `existence = elsewhere`)
                    if reached not in targets:
                        yield r.id, f"`{shown_name(v)}` does not reach a {reach} record", f


def _identity_unique(rule, domain, records):
    seen: dict[tuple, list[str]] = {}
    for r in records:
        if r.type in rule.types:
            key = (r.type, *(str(r.values.get(f, "")).strip() for f in rule.fields))
            if all(key[1:]):
                seen.setdefault(key, []).append(r.id)
    for ids in seen.values():
        if len(ids) > 1:
            # one text for the group, bounded once here: each finding then holds it at the cost of the bound
            shared = bounded_text(f"identity ({joined(rule.fields)}) is shared by {joined(ids)}")
            for i in ids:
                yield i, shared, None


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
    pairing applies its coupling constraints: it returns the tier to report, or None to report nothing; the
    default reports the declared tier. A rule with neither a checker of its kind nor a supplied function raises
    LookupError before anything is checked.
    """
    records = list(records)
    checks = checks or {}
    plan = []
    for rule in registry.rules.values():
        fn = checks.get(rule.id) or CHECKERS.get(rule.kind)
        if fn is None:
            raise LookupError(
                f"rule {shown_name(rule.id)} of kind `{shown_name(rule.kind)}` has no checker: "
                "none in the base, none supplied"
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
            out.append(Finding(rule.id, tier, rule.sense, rid, message, place))
    return tuple(out)

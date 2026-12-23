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
from byoo.kinds_of import bounded_lines, kept_as, raised_by
from byoo.shown import (
    bounded_text,
    joined,
    shown_name,
    shown_names,
    shown_repr,
    sorted_names,
)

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
    """A declaration was refused when the registry was loaded; `refusals` holds every reason. The text of the error
    is the reasons one to a line, at most the bound of a text: those that do not fit are named by their count in a
    last line."""

    def __init__(self, refusals: Iterable[Refusal]):
        self.refusals = tuple(refusals)
        super().__init__(bounded_lines(self.refusals, "refusals", "; ") or "declaration refused")

    def __str__(self) -> str:
        return bounded_lines(self.refusals, "refusals") or "declaration refused"


_ALSO: dict[tuple, type] = {}


def _class_of(*errors: BaseException | type) -> type[DeclarationError]:
    """`DeclarationError`, or a class of it that is also the class of each of `errors` (an exception or its class: an
    `AttributeError`, a `TypeError`..), so that every `except` of the parent's class still catches it."""
    classes = tuple(e if isinstance(e, type) else type(e) for e in errors)
    classes = tuple(c for c in dict.fromkeys(classes) if not issubclass(DeclarationError, c))
    if not classes:
        return DeclarationError
    if classes not in _ALSO:
        name, module = "DeclarationError", DeclarationError.__module__
        _ALSO[classes] = type(name, (DeclarationError, *classes), {"__module__": module})
    return _ALSO[classes]


def _wrong(
    error: BaseException | type | tuple, place: str, value: object, required: str
) -> DeclarationError:
    """One bounded reason for a value of the wrong kind: where the call raised `error` (an exception, or its class),
    a `DeclarationError` that is also of that class, so that every old `except` still catches it. The value is
    named by its kind (`shown_repr`), never by a method of its own."""
    return _class_of(*(error if isinstance(error, tuple) else (error,)))(
        [Refusal(place, f"it is {shown_repr(value)}", required)]
    )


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
        try:
            return {i: r.tier for i, r in self.rules.items()}
        except (AttributeError, TypeError) as e:  # the registry's rules are no mapping of rules
            if not raised_by(e):
                raise
            raise _wrong(e, "registry, rules", self.rules, "a mapping of rules") from None


def _declared(declarations: object, key: str):
    """What the declarations hold under `key`, none given as empty: `declarations.get(key) or {}`. Declarations
    with no `get` are one bounded reason."""
    try:
        return declarations.get(key) or {}  # type: ignore[attr-defined]
    except (AttributeError, TypeError) as e:  # no `get`, or a class (an unbound `get`) in its place
        if not raised_by(e):
            raise
        what = "a mapping with `rules` and `exceptions`"
        raise _wrong(e, "declarations", declarations, what) from None


def _pairs_of(held: object, key: str, what: str):
    """The pairs of the mapping `held` under `key`, as `held.items()` gives them. A value with no `items`, or whose
    `items` is no iterable, is one bounded reason."""
    try:
        return iter(held.items())  # type: ignore[attr-defined]
    except (AttributeError, TypeError) as e:
        if not raised_by(e):
            raise
        raise _wrong(e, f"declarations, key `{key}`", held, f"a mapping of {what}") from None


def _declares(domain: object, lookup: str, name: str):
    """What the domain's `record_type` or `edge_type` gives for `name`. A domain with no such lookup is one bounded
    reason."""
    try:
        found = getattr(domain, lookup)
    except AttributeError as e:
        if not raised_by(e):
            raise
        raise _wrong(e, "the domain", domain, f"a domain with `{lookup}`") from None
    return found(name)


def _in_order(names: Collection, wrong: list) -> list:
    """The names in their own order. Names that cannot be compared (a number among texts) are told in the order
    `sorted_names` gives, and the raise of the comparison is kept in `wrong` for the class of the error."""
    try:
        return sorted(names)
    except TypeError as e:
        if not raised_by(e):
            raise
        wrong.append(e)
        return sorted_names(names)


def _missing(tier: str, tiers: object) -> bool:
    """`tier not in tiers`; tiers that are no collection are one bounded reason."""
    try:
        return tier not in tiers  # type: ignore[operator]
    except TypeError as e:
        if not raised_by(e):
            raise
        raise _wrong(e, "tiers", tiers, "a collection of tier names") from None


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
        if rest.isascii() and rest.isdigit():
            try:
                reach = int(rest)
            except ValueError:  # more digits than the interpreter reads as a number
                return None, (
                    f"the reach has {len(rest)} digits, more than a whole number is read from",
                    "neighbourhood <n>, n the whole number of hops, 1 or more",
                )
            if reach >= 1:
                return ("neighbourhood", reach, None), None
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
    # the raises of a value of the wrong kind that the parent let out, in order
    wrong: list[BaseException] = []
    exceptions = dict(BASE_EXCEPTIONS)
    for name, reason in _pairs_of(_declared(declarations, "exceptions"), "exceptions", "reasons"):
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
    raw_rules = _declared(declarations, "rules")
    if not raw_rules:
        bad.append(
            Refusal("declaration", "it declares no rules", "at least one rule under `rules`")
        )
    tier_list = joined(sorted_names(tiers)) if tiers is not None else None
    tier_need = f"one of the declared tiers: {tier_list}" if tiers is not None else "a tier name"
    rules: dict[str, Rule] = {}
    for rid, raw in _pairs_of(raw_rules, "rules", "rules"):

        def refuse(key: str, reason: str, required: str, rid=rid):
            place = f"rule {shown_name(rid)}, key `{shown_name(key)}`"
            bad.append(Refusal(place, reason, required))

        try:
            keys, _ = set(raw), raw.get
        except (AttributeError, TypeError) as e:  # a rule that is no mapping of keys
            if not raised_by(e):
                raise
            wrong.append(e)
            bad.extend(_wrong(e, f"rule {shown_name(rid)}", raw, "a mapping of keys").refusals)
            continue

        def tier_ok(key: str, value, rid=rid) -> str | None:
            t = _text(value)
            if t is None:
                refuse(key, "no tier", tier_need)
            elif tiers is not None and _missing(t, tiers):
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

        for k in _in_order(keys - _RULE_KEYS, wrong):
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
            if _declares(domain, "record_type", t) is None:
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
        for t in (x for x in types if _declares(domain, "record_type", x) is not None):
            declared = _declares(domain, "record_type", t)
            for f in fields:
                if declared.field(f) is None:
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
            if _declares(domain, "edge_type", e) is None:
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
        # the error is also of the class of each raise of a value of the wrong kind that the parent let out
        raise _class_of(*wrong)(bad)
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
    # the reader takes text: bytes, lines or a file are none (it never took them)
    if not isinstance(text, str):
        raise _wrong((AttributeError, TypeError), "declarations text", text, "text in INI form")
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
    try:
        cp.read_string(text)
    except configparser.Error as e:
        # the reader's own error, kept as its class, and also a refusal of bounded text
        found = f"the text is not INI ({type(e).__name__}, line {getattr(e, 'lineno', None)})"
        refusal = Refusal("declarations text", found, "sections of `key = value` lines")
        out = kept_as(e, str(refusal), DeclarationError)
        out.refusals = (refusal,)  # type: ignore[attr-defined]
        raise out from None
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
    try:
        records = list(records)
    except TypeError as e:  # records that are no iterable
        if not raised_by(e):
            raise
        raise _wrong(e, "records", records, "an iterable of records") from None
    checks = checks or {}
    try:
        rules = registry.rules.values()
    except AttributeError as e:  # a registry that holds no mapping of rules
        if not raised_by(e):
            raise
        raise _wrong(e, "the registry", registry, "a registry") from None
    plan = []
    for rule in rules:
        try:
            rule_id = rule.id
        except AttributeError as e:  # an entry of the rules that is no rule
            if not raised_by(e):
                raise
            raise _wrong(e, "the rules of the registry", rule, "a rule") from None
        try:
            supplied = checks.get(rule_id)
        except AttributeError as e:  # checks that have no `get`
            if not raised_by(e):
                raise
            raise _wrong(e, "checks", checks, "a mapping of functions") from None
        if supplied:
            fn = supplied
        else:
            try:
                rule_kind = rule.kind  # read only where no check is supplied
            except AttributeError as e:  # an entry of the rules that is no rule
                if not raised_by(e):
                    raise
                raise _wrong(e, "the rules of the registry", rule, "a rule") from None
            fn = CHECKERS.get(rule_kind)
        if fn is None:
            raise LookupError(
                f"rule {shown_name(rule.id)} of kind `{shown_name(rule.kind)}` has no checker: "
                "none in the base, none supplied"
            )
        plan.append((rule, fn))
    by_id = {}
    for k, r in enumerate(records):
        try:
            by_id[r.id] = r
        except (AttributeError, TypeError) as e:  # no record, or an id that cannot be a key
            if not raised_by(e):
                raise
            raise _wrong(e, f"entry {k} of the records", r, "a record") from None
    out: list[Finding] = []
    for rule, fn in plan:
        place_of = f"the check of rule {shown_name(rule.id)}"
        try:
            answer = iter(fn(rule, domain, records))
        except TypeError as e:  # not a function of three values, or an answer no iterable
            if not raised_by(e):
                raise
            raise _wrong(e, place_of, fn, "a function answering an iterable of pairs") from None
        for item in answer:
            try:
                rid, message, place = (*item, None)[:3]
            except (TypeError, ValueError) as e:  # an answer that is no pair
                if not raised_by(e):
                    raise
                raise _wrong(e, f"an answer of {place_of}", item, "a pair") from None
            try:
                rec = by_id[rid]
            except (KeyError, TypeError) as e:  # the id of no record of the run
                if not raised_by(e):
                    raise
                raise _wrong(e, f"an answer of {place_of}", rid, "the id of a record") from None
            try:
                tier = rule.tier if tier_of is None else tier_of(rule, rec)
            except TypeError as e:  # a `tier_of` that is no function of a rule and a record
                if not raised_by(e):
                    raise
                raise _wrong(e, "tier_of", tier_of, "a function of a rule and a record") from None
            if tier is None:
                continue
            out.append(Finding(rule.id, tier, rule.sense, rid, message, place))
    return tuple(out)

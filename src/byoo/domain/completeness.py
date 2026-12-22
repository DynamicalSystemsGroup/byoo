"""Completeness rules as data: the checkers of the three families of DC-11 and the refusals of RR-45 and RR-46.

A pairing states a completeness rule as a declaration (kind, tier, sense, types, fields, edge types, count) and
this module runs it over records; the pairing supplies no code. Elements held: DC-11 (the families), RR-45 (a
rule names declared types, fields and edge types, and a well-formed count), RR-46 (a family outside the three
is refused: that refusal is the registry's refusal of an unknown kind).

The three families, over the records handed to the runner:

- `completeness-reference-resolution`: every value of the listed reference fields (all the reference fields the
  type declares, when none is listed) of a record of a listed type names a record that exists.
- `completeness-connectivity`: a record of a listed type has at least `count` (default 1) connections: values of
  the listed reference fields (all of its reference fields when neither fields nor edge types are listed) that
  name a record that exists, and edges of the listed edge types that end at it.
- `completeness-coverage`: a record of the first listed type has at least `count` (default 1) related records
  of the other listed types. A record is related when either holds a reference to the other (through a
  reference field its type declares) or an edge of the listed edge types joins them.

An edge is a record whose type is the slug of an edge type and whose values `from` and `to` name its ends.
Status is not read here: a rule that exists only from some status is the registry's `status` declaration,
evaluated by the pairing's `tier_of`.

The module imports nothing of the registry: the checkers take the rule and the records by shape, and the refusal
function returns plain triples that the registry wraps.
"""

from __future__ import annotations

from collections.abc import Iterable

from byoo.shown import joined as joined_names
from byoo.shown import shown_name, sorted_names

REFERENCE_RESOLUTION = "completeness-reference-resolution"
CONNECTIVITY = "completeness-connectivity"
COVERAGE = "completeness-coverage"
FAMILIES = (REFERENCE_RESOLUTION, CONNECTIVITY, COVERAGE)
FROM, TO = "from", "to"  # the keys by which an edge record names its ends


def plain(value: object) -> bool:
    """Whether `value` is a text, a number or bytes whose hash and equality are the built-in kind's: one that can
    be held in a table and compared with no method of its own running (a record's value is data, and may be any
    object; one of another kind names no record)."""
    t = type(value)
    for base in (str, int, float, bytes):
        if issubclass(t, base):
            return t.__hash__ is base.__hash__ and t.__eq__ is base.__eq__
    return value is None


def held(value: object, container) -> bool:
    """`value in container` for a container of names: false for a value that names nothing (not plain, or
    unhashable)."""
    if not plain(value):
        return False
    try:
        return value in container
    except TypeError:
        return False


def listed(v) -> list:
    """The values of a field: a list or tuple's members (read through the built-in kind's own iteration), else the
    one value; none is no value."""
    if v is None:
        return []
    if isinstance(v, list):
        return list(list.__iter__(v))
    if isinstance(v, tuple):
        return list(tuple.__iter__(v))
    return [v]


def _values(v) -> list:
    return listed(v)


def _present(values, field) -> list:
    return [v for v in _values(values.get(field)) if not (isinstance(v, str) and not v.strip())]


def _reference_fields(domain, type_key: str, listed: Iterable[str]) -> list[str]:
    """The reference fields a rule means for a type: those listed, or all the type declares."""
    rt = domain.record_type(type_key)
    if rt is None:
        return []
    keys = list(listed)
    return keys if keys else [f.key for f in rt.fields if f.target_type is not None]


def check_reference_resolution(rule, domain, records):
    ids = {r.id for r in records}
    for r in records:
        if r.type in rule.types:
            for f in _reference_fields(domain, r.type, rule.fields):
                for v in _present(r.values, f):
                    missing = not held(
                        v, ids
                    )  # a mapping, a nested list or an object names no record
                    if missing:
                        yield r.id, f"`{shown_name(v)}` in `{shown_name(f)}` reaches no record", f


def _edges_at(rule, records) -> dict[str, list]:
    """The edge records of the rule's edge types, by each end."""
    at: dict[str, list] = {}
    for e in records:
        if e.type in rule.edge_types:
            for end in (e.values.get(FROM), e.values.get(TO)):
                if isinstance(end, str):
                    at.setdefault(end, []).append(e)
    return at


def check_connectivity(rule, domain, records):
    need = rule.count or 1
    ids = {r.id for r in records}
    edges = _edges_at(rule, records)
    for r in records:
        if r.type not in rule.types:
            continue
        counted = rule.fields or not rule.edge_types
        fields = _reference_fields(domain, r.type, rule.fields) if counted else []
        refs = sum(1 for f in fields for v in _present(r.values, f) if held(v, ids))
        have = refs + len(edges.get(r.id, ()))
        if have < need:
            yield (
                r.id,
                f"it has {shown_name(have)} connections and needs at least {shown_name(need)}",
                None,
            )


def _refers(domain, a, b) -> bool:
    """Whether record `a` holds a reference to record `b`, through a reference field `a`'s type declares."""
    return any(held(b.id, _present(a.values, f)) for f in _reference_fields(domain, a.type, ()))


def check_coverage(rule, domain, records):
    need = rule.count or 1
    subject, covering = rule.types[0], set(rule.types[1:])
    edges = _edges_at(rule, records)
    for s in records:
        if s.type != subject:
            continue
        joined = {
            end
            for e in edges.get(s.id, ())
            for end in (e.values.get(FROM), e.values.get(TO))
            if end != s.id
        }
        related = {
            q.id
            for q in records
            if q.type in covering
            and (_refers(domain, q, s) or _refers(domain, s, q) or q.id in joined)
        }
        if len(related) < need:
            kinds = joined_names(sorted_names(covering), "/")
            yield (
                s.id,
                f"it has {len(related)} related {shown_name(kinds)} records and needs {shown_name(need)}",
                None,
            )


CHECKERS = {
    REFERENCE_RESOLUTION: check_reference_resolution,
    CONNECTIVITY: check_connectivity,
    COVERAGE: check_coverage,
}


def read_count(raw) -> tuple[int | None, bool]:
    """(count, well formed): None for no count; an integer of 1 or more, or text of digits, is well formed."""
    if raw is None:
        return None, True
    if isinstance(raw, str) and raw.strip().isdigit():
        raw = int(raw.strip())
    if isinstance(raw, int) and not isinstance(raw, bool) and raw >= 1:
        return raw, True
    return None, False


def refusals(kind, types, fields, raw_count, domain) -> list[tuple[str, str, str]]:
    """(key, reason, required) for each way a declaration is malformed beyond what every rule must be (RR-45): the
    types it names, its fields, its count. Declared types and edge types are checked for every rule by the
    registry; an unknown family is its refusal of an unknown kind (RR-46)."""
    out = []
    count, ok = read_count(raw_count)
    if not ok:
        need = "an integer of 1 or more"
        out.append(("count", f"count `{shown_name(raw_count)}` is not a positive integer", need))
    elif raw_count is not None and kind not in FAMILIES:
        out.append(("count", "only a completeness rule takes a count", "a completeness kind"))
    if kind not in FAMILIES:
        return out
    if count is not None and kind == REFERENCE_RESOLUTION:
        out.append(("count", "reference resolution takes no count", "no count"))
    if not types:
        out.append(("types", "a completeness rule names no type", "the record types it applies to"))
    if kind == COVERAGE and len(types) == 1:
        need = "the type covered first, then at least one type that covers it"
        out.append(("types", "a coverage rule names one type", need))
    for t in types:
        rt = domain.record_type(t)
        for f in fields if rt is not None else ():
            decl = rt.field(f)
            if decl is not None and decl.target_type is None:
                out.append(
                    (
                        "fields",
                        f"field `{shown_name(f)}` of `{shown_name(t)}` is not a reference",
                        "a reference field",
                    )
                )
    return out

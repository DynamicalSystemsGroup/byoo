"""The cases of the base's own text producers, registered with `shown_registry` (WP6b-1 A6c).

Three generic drivers reach most of them. `poison` walks a valid declaration and puts one hostile value in
place of each text in turn (a name, a key, a reason, a tier), so that every check that reads a text meets the
hostile value where a name should be. `step_sites` puts a hostile value at each site of a request, on both
ports. `registry_poison` does the same for a domain registry's declaration and for the records it judges. The
rest construct what they hold directly.
"""

from __future__ import annotations

import dataclasses
import enum
import json
import shutil
import sys
import tempfile
from collections.abc import Iterator
from pathlib import Path
from typing import Any

from shown_hostile import DECLARATION
from shown_registry import register

TESTS = Path(__file__).resolve().parents[1]
for sub in ("pairings", "step", "shown"):
    if str(TESTS / sub) not in sys.path:
        sys.path.insert(0, str(TESTS / sub))

import lab_pairing  # noqa: E402
import test_records_port_content as a7  # noqa: E402

from byoo.assembly import check  # noqa: E402
from byoo.domain import DeclarationError, Record, load_registry, run  # noqa: E402

SKIPPED = {"variants": 0, "built": 0}
"""How many variants of a declaration the walker could build (a declaration refuses a hostile value of its own
accord at construction: that is the declaration's, and is counted, not judged)."""


# ---- the walker ----------------------------------------------------------------------------------------------


def leaves(x: Any, path: tuple = ()) -> Iterator[tuple[tuple, str]]:
    """The texts (exact `str`) of a declaration, with the path to each."""
    if type(x) is str:
        yield path, x
    elif dataclasses.is_dataclass(x) and not isinstance(x, type):
        for f in dataclasses.fields(x):
            yield from leaves(getattr(x, f.name), (*path, ("f", f.name)))
    elif isinstance(x, tuple | list):
        for i, v in enumerate(x):
            yield from leaves(v, (*path, ("i", i)))
    elif isinstance(x, frozenset | set):
        for i, v in enumerate(sorted(x, key=repr)):
            yield from leaves(v, (*path, ("s", i)))
    elif isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, (*path, ("k", k)))


def put(x: Any, path: tuple, value: object) -> Any:
    """`x` with the text at `path` replaced by `value`."""
    if not path:
        return value
    (kind, key), rest = path[0], path[1:]
    if kind == "f":
        return dataclasses.replace(x, **{key: put(getattr(x, key), rest, value)})
    if kind == "i":
        items = list(x)
        items[key] = put(items[key], rest, value)
        return type(x)(items) if isinstance(x, tuple) else items
    if kind == "s":
        items = sorted(x, key=repr)
        items[key] = put(items[key], rest, value)
        return type(x)(items)
    return {**x, key: put(x[key], rest, value)}


def poisoned(x: Any, value: object) -> Iterator[Any]:
    for path, _ in list(leaves(x)):
        SKIPPED["variants"] += 1
        try:
            variant = put(x, path, value)
        except Exception:  # noqa: BLE001 (the declaration refuses it on its own, as it is built)
            continue
        SKIPPED["built"] += 1
        yield variant


# ---- assembly ------------------------------------------------------------------------------------------------

PAIRING = lab_pairing.pairing()


def poison_pairing(value: object) -> Iterator[object]:
    for variant in poisoned(PAIRING, value):
        outcome = check(variant)
        yield from outcome.reasons
        yield from outcome.exceptions
        str(outcome)


# ---- the domain registry and its runner -----------------------------------------------------------------------

DOMAIN = lab_pairing.domain()
TIERS = lab_pairing.TIERS
RULES = {
    "rules": {
        **lab_pairing.RULES["rules"],
        "LIB-SHELF": {
            "kind": "reference-resolves",
            "tier": "flag",
            "sense": "soft",
            "types": ["book"],
            "fields": ["shelf"],
            "existence": "elsewhere",
        },
        "LIB-RESOLVE": {
            "kind": "completeness-reference-resolution",
            "tier": "gate",
            "sense": "hard",
            "types": ["book"],
            "fields": ["shelf", "reviewer"],
        },
        "LIB-CONNECTED": {
            "kind": "completeness-connectivity",
            "tier": "advisory",
            "sense": "soft",
            "types": ["book"],
            "fields": ["shelf", "reviewer"],
            "edge_types": ["likes"],
            "count": 2,
        },
        "LIB-COVERED": {
            "kind": "completeness-coverage",
            "tier": "advisory",
            "sense": "soft",
            "types": ["shelf", "book"],
            "count": 2,
        },
        "LIB-UNIQUE": {
            "kind": "identity-unique",
            "tier": "gate",
            "sense": "hard",
            "types": ["book"],
            "fields": ["title"],
        },
    },
    "exceptions": {"configuration": "the rule reads a configuration, not a meaning"},
}
RECORDS = (
    *lab_pairing.RECORDS,
    Record("r1", "reader", {"title": "Ann"}),
    Record("e1", "likes", {"from": "r1", "to": "b2"}),
)


def registry_poison(value: object) -> Iterator[object]:
    for variant in poisoned(RULES, value):
        try:
            registry = load_registry(variant, DOMAIN, tiers=TIERS)
        except DeclarationError as e:
            yield e
            yield from e.refusals
            continue
        yield from run(registry, DOMAIN, RECORDS)


def records_poison(value: object) -> Iterator[object]:
    registry = load_registry(RULES, DOMAIN, tiers=TIERS)
    for rec in poisoned_records(value):
        yield from run(registry, DOMAIN, rec)


def _name_like(value: object) -> bool:
    """Whether `value` could stand where a record's id, type or a field's name stands: a text (or a subclass of
    one), a number, a truth value, none, bytes or an enum member. A record's identity is a key, held in tables:
    an object that cannot be hashed, or whose hash raises, is not one (the values of a record are data, and are
    poisoned with every hostile value)."""
    t = type(value)
    if value is None or issubclass(t, enum.Enum):
        return True
    return any(
        issubclass(t, base) and t.__hash__ is base.__hash__ and t.__eq__ is base.__eq__
        for base in (str, int, float, bytes)
    )


def poisoned_records(value: object) -> Iterator[list[Record]]:
    """The records with one text (an id, a type, a field's name or value) replaced by `value`."""
    base = list(RECORDS)
    for i, r in enumerate(base):
        if _name_like(value):
            for what in ("id", "type"):
                SKIPPED["variants"] += 1
                yield [*base[:i], dataclasses.replace(r, **{what: value}), *base[i + 1 :]]
        for key in list(r.values):
            SKIPPED["variants"] += 1
            yield [
                *base[:i],
                dataclasses.replace(r, values={**r.values, key: value}),
                *base[i + 1 :],
            ]
            if _name_like(value):
                renamed = {(value if k == key else k): v for k, v in r.values.items()}
                yield [*base[:i], dataclasses.replace(r, values=renamed), *base[i + 1 :]]


# ---- the step, on both ports ---------------------------------------------------------------------------------


def step_sites(value: object) -> Iterator[object]:
    tmp = Path(tempfile.mkdtemp(prefix="shown-step-"))
    try:
        for site in a7.SITES:
            request = a7._site_request(site, value)
            for kind, port in a7._ports(tmp / site.replace(" ", "-")).items():
                step, _ = a7.make(port=port)
                for how in ("land", "trial"):
                    got = getattr(step, how)(request)
                    yield got
                    yield from getattr(got, "findings", ())
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def waiver_sites(value: object) -> Iterator[object]:
    tmp = Path(tempfile.mkdtemp(prefix="shown-waiver-"))
    try:
        kit = a7._waiver_kit()
        for site in a7.WAIVER_SITES:
            rule, record = kit.rule_of("flag"), "b1"
            if site in ("rule", "rule and record"):
                rule = value
            if site in ("record", "rule and record"):
                record = value
            expiry = value if site == "expiry" else "not a time"
            justification = value if site == "justification" else "known"
            request = kit.waive(rule, record, justification=justification, expiry=expiry)
            for kind, port in a7._waiver_ports(tmp / site.replace(" ", "-")).items():
                step = a7._waiver_world(port)
                for how in ("land", "trial"):
                    yield getattr(step, how)(request)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def landed_state(value: object) -> Iterator[object]:
    """A hostile text as a record's name, a type and a field value on the records port."""
    tmp = Path(tempfile.mkdtemp(prefix="shown-state-"))
    try:
        for kind, port in a7._ports(tmp).items():
            step, _ = a7.make(port=port)
            for name in (value, "b9"):
                request = a7.put({name: {"type": value, "title": value}})
                got = step.trial(request)
                yield got
                yield from getattr(got, "findings", ())
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ---- the records store ---------------------------------------------------------------------------------------


def store_calls(value: object) -> Iterator[object]:
    from byoo.records import Declaration, RecordStore
    from byoo.records.kinds import Refused

    tmp = Path(tempfile.mkdtemp(prefix="shown-store-"))
    try:
        store = RecordStore(tmp / "s", Declaration())
        calls = [
            lambda: store.append(value, id="x"),
            lambda: store.append("Note", id=value),
            lambda: store.append("Note", **{value if type(value) is str else "k": value}),
            lambda: store.append("Note", id="n1", note=value),
            lambda: store.status_change(value, "a", "b"),
            lambda: store.status_change("subject", value, "b"),
            lambda: store.status_change("subject", "a", value),
        ]
        for call in calls:
            try:
                yield call()
            except Refused as refusal:
                yield refusal
            except (
                TypeError,
                ValueError,
                KeyError,
            ) as err:  # a refusal of the call's own, in words
                yield err
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ---- classes that hold the choke point and are built from what a pairing gives ------------------------------


def _choke(value: object) -> Iterator[object]:
    from byoo.coupling.declaration import Reason
    from byoo.coupling.evaluate import Finding as CouplingFinding
    from byoo.domain.registry import Finding as DomainFinding
    from byoo.domain.registry import Refusal as DomainRefusal
    from byoo.process.assembly import Rejection
    from byoo.process.refusal import Refusal, RefusalKind
    from byoo.records.kinds import Refused
    from byoo.records.reconcile import Finding as ReconcileFinding
    from byoo.step.judge import Finding as JudgeFinding
    from byoo.tiers.waiver import Finding as WaiverFinding

    v = value
    yield Refusal(RefusalKind.DECLARATION_UNMET, v, v, v, cause=v, detail=v)  # type: ignore[arg-type]
    yield Refused(v, v, v, RefusalKind.DECLARATION_UNMET, v, v)  # type: ignore[arg-type]
    yield Rejection(v, v, v, v)  # type: ignore[arg-type]
    yield Reason(v, v, v, v)  # type: ignore[arg-type]
    yield DomainRefusal(v, v, v)  # type: ignore[arg-type]
    yield DomainFinding(v, v, v, v, v, v)  # type: ignore[arg-type]
    yield JudgeFinding(v, v, v, v, v, v, v, v, v)  # type: ignore[arg-type]
    yield WaiverFinding(v, v, v)  # type: ignore[arg-type]
    yield CouplingFinding(v, v)  # type: ignore[arg-type]
    yield ReconcileFinding(v, v, (v,), v, v, v, ())  # type: ignore[arg-type]


# ---- the registrations ---------------------------------------------------------------------------------------

for source in (
    "byoo/assembly/__init__.py",
    "byoo/assembly/attributes.py",
    "byoo/assembly/domain.py",
    "byoo/assembly/names.py",
    "byoo/assembly/pair.py",
    "byoo/assembly/tiers.py",
    "byoo/process/assembly.py",
    "byoo/coupling/validate.py",
):
    register(source, "each text of a valid pairing in turn", poison_pairing, labels=DECLARATION)

for source in ("byoo/domain/registry.py", "byoo/domain/completeness.py"):
    register(
        source, "each text of a registry declaration and of the records it judges", registry_poison
    )

for source in (
    "byoo/step/step.py",
    "byoo/step/records_port.py",
    "byoo/process/admissibility.py",
    "byoo/process/permission.py",
    "byoo/process/stage.py",
    "byoo/process/status.py",
    "byoo/process/attachments.py",
):
    register(source, "a hostile value at each site of a request, on both ports", step_sites)

register("byoo/step/judge.py", "findings of a hostile record", landed_state)
register("byoo/step/records_port.py", "a hostile record on the records port", landed_state)
for source in ("byoo/tiers/route.py", "byoo/tiers/waiver.py", "byoo/coupling/evaluate.py"):
    register(
        source, "a waiver naming a hostile rule, record, expiry and justification", waiver_sites
    )

for source in (
    "byoo/records/kinds.py",
    "byoo/records/ledger.py",
    "byoo/records/serialize.py",
    "byoo/records/store.py",
):
    register(source, "store calls with a hostile kind, id, field and status", store_calls)

for source in (
    "byoo/coupling/declaration.py",
    "byoo/domain/conform.py",
    "byoo/records/reconcile.py",
    "byoo/step/judge.py",
    "byoo/tiers/waiver.py",
    "byoo/coupling/evaluate.py",
    "byoo/process/assembly.py",
    "byoo/domain/registry.py",
    "byoo/records/kinds.py",
):
    register(source, "the classes of texts built from hostile values", _choke, how="choke-point")

_ = json  # (kept for the cases a package adds)

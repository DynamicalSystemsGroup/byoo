"""The drivers of the base's text producers (`shown_drivers.driver`): each calls the real entry points that
build a text with one hostile value placed where the producer echoes it, and returns what came out.

The sites of the packages that tabulated their echo sites (the assembly, process, domain and coupling texts) are the
tables of those packages' own tests, imported here and run with every hostile value, so that a site added to a table is
driven at once; the other packages (records, step, tiers and the few loose producers) are driven below.
"""

from __future__ import annotations

import importlib
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import Any

from shown_drivers import driver

TESTS = Path(__file__).resolve().parent.parent


def slice_module(directory: str, module: str) -> Any:
    """A test module of another directory of `tests`, imported as pytest imports it (its directory on the path)."""
    for path in (TESTS / directory, TESTS):
        if str(path) not in sys.path:
            sys.path.insert(0, str(path))
    return importlib.import_module(module)


def caught(fn: Callable[..., Any], *args: Any, **kwargs: Any) -> Any:
    """What `fn` returns, or the exception it raised (the property is asserted on it)."""
    try:
        return fn(*args, **kwargs)
    except Exception as error:  # noqa: BLE001 (a raised text is what a driver collects)
        return error


def thrown(fn: Callable[..., Any], *args: Any, **kwargs: Any) -> Any:
    """The exception `fn` raised, or none: for a call whose result is data and whose error is the text."""
    got = caught(fn, *args, **kwargs)
    return got if isinstance(got, Exception) else None


def texts_of(result: Any) -> Any:
    """What a call returned if it is a text, a refusal or an exception; none for a success (which holds copies of
    what it was given: a million-entry value kept for each of dozens of calls is a gigabyte)."""
    if isinstance(result, BaseException) or "found" in getattr(
        type(result), "__dataclass_fields__", {}
    ):
        return result
    return None


def each(table: dict[str, Callable[[Any], Any]], value: Any) -> list[Any]:
    """Every site of a table run with `value`: what each returned or raised."""
    return [caught(site, value) for site in table.values()]


# ---- the tabulated packages -------------------------------------------------------------------------------


@driver("assembly-sites", values="names")
def assembly_sites(value: Any) -> list[Any]:
    echo = slice_module("assembly", "test_echo_sites")
    out = [caught(make, value) for _rr, make in echo.ALL.values()]
    out.append(caught(echo.outcome_lines, value))
    out.append(
        caught(
            echo._reason_of,
            echo.SimpleNamespace(id="RR-56", found=value, where=value, required=value),
        )
    )
    return out


@driver("assembly-entry", values="names")
def assembly_entry(value: Any) -> list[Any]:
    from byoo.assembly import Pairing, assemble

    check3 = slice_module("assembly", "test_check3")
    from dataclasses import replace

    from byoo.process import Role, RoleKind

    process = replace(
        check3.process(), roles=(Role(value, RoleKind.PERSON), Role(value, RoleKind.MACHINE))
    )
    pairing = Pairing(process, check3.domain(), check3.TIERS, check3.pair())
    return [caught(assemble, pairing)]


@driver("process-sites", values="names")
def process_sites(value: Any) -> list[Any]:
    proc = slice_module("process", "test_process_bounded_texts")
    from byoo.process import assemble, check_process

    out = each(proc.SITES, value) + each(proc.REGISTRY_SITES, value)
    for _code, declared in proc.ASSEMBLY_SITES.values():
        onto = caught(lambda d=declared: proc.make(**d(value)))
        if not isinstance(onto, Exception):
            out.append(caught(check_process, onto, ("rd",)))
            out.append(caught(assemble, onto, ("rd",)))
    out.append(caught(proc.StatusScheme(("doc",), (value, "b"), "b").rank, "zz"))
    return out


@driver("domain-registry", values="names", unfit=("empty",))
def domain_registry(value: Any) -> list[Any]:
    dom = slice_module("domain", "test_bounded_texts")
    out = [r[0] if isinstance(r, tuple) else r for r in each(dom.REGISTRY, value)]
    out += each(dom.FINDING, value)
    out += each(dom.LOADER, value)
    out += each(dom.CONFORMANCE, value)
    out += each(dom.GUIDANCE, value)
    twice = caught(dom.twice_parts, value)
    out.append(twice[0] if isinstance(twice, tuple) else twice)
    return out


@driver("kinds-domain", values="names")
def kinds_domain(value: Any) -> list[Any]:
    """A value where the registry and the loader read a source, declarations, a rule, a domain, tiers, records, checks
    and a `tier_of`: each of the wrong kind is one bounded reason."""
    from rdflib import Namespace

    from byoo.domain import (
        Record,
        Registry,
        Rule,
        load_domain,
        load_registry,
        parse_declarations,
        run,
    )

    ns = Namespace("https://example.org/shelf#")
    dom = load_domain(TESTS / "domain" / "data" / "shelf.ttl", ns)
    spec = {"kind": "field-presence", "tier": "strict", "sense": "hard"}
    rule = {**spec, "types": ["book"], "fields": ["title"]}
    reg = Registry(
        {"R-1": Rule("R-1", "field-presence", "strict", "hard", ("book",), ("title",), ())}, {}
    )
    records = [Record("b1", "book", {})]
    return [
        caught(load_domain, value, ns),
        caught(load_domain, TESTS / "domain" / "data" / "shelf.ttl", ns, value),
        caught(parse_declarations, value),
        caught(load_registry, value, dom),
        caught(load_registry, {"rules": value, "exceptions": value}, dom),
        caught(load_registry, {"rules": {"R-1": value}}, dom),
        caught(load_registry, {"rules": {"R-1": rule}}, value),
        caught(load_registry, {"rules": {"R-1": rule}}, dom, value),
        caught(Registry(value, {}).tier_table),
        caught(run, value, dom, records),
        caught(run, reg, dom, value),
        caught(run, Registry({"R-1": value}, {}), dom, records),
        caught(run, reg, dom, records, value),
        caught(run, reg, dom, records, {"R-1": value}),
        caught(run, reg, dom, records, {"R-1": lambda r, d, rs: value}),
        caught(run, reg, dom, records, {"R-1": lambda r, d, rs: [value]}),
        caught(run, reg, dom, records, {"R-1": lambda r, d, rs: [(value, "m")]}),
        caught(run, reg, dom, records, tier_of=value),
        caught(run, Registry({"R-1": value}, {}), dom, [Record(value, "book", {})]),
    ]


@driver("coupling-sites", values="names")
def coupling_sites(value: Any) -> list[Any]:
    cpl = slice_module("coupling", "coupling.test_bounded_texts")
    from byoo.coupling.hypothetical import overlay

    return [
        *each(cpl.CASES, value),
        *each(cpl.MESSAGES, value),
        caught(overlay(None, "r", "s"), value),
    ]


@driver("coupling-facts", values="names")
def coupling_facts(value: Any) -> list[Any]:
    """`Facts` holding the value as a whole, as a key, as a member, as a name of each field."""
    import dataclasses

    from byoo.coupling.declaration import OwnConstraint, StatusSet, TierSet
    from byoo.coupling.facts import facts_kinds

    base = slice_module("coupling", "coupling.test_bounded_texts").FACTS
    mapped = {value: None} if _hashable(value) else {"k": value}
    parts = [
        value,
        dataclasses.replace(base, statuses=mapped),
        dataclasses.replace(base, statuses={"t": value}),
        dataclasses.replace(base, statuses={"t": StatusSet((value, "b"))}),
        dataclasses.replace(base, statuses={"t": StatusSet(value)}),  # type: ignore[arg-type]
        dataclasses.replace(base, tiers=TierSet((value, "a"))),
        dataclasses.replace(base, tiers=value),
        dataclasses.replace(base, constraints=mapped),
        dataclasses.replace(base, constraints={"c": OwnConstraint(value, "soft")}),
        dataclasses.replace(base, constraints={"c": OwnConstraint("a", value)}),  # type: ignore[arg-type]
        dataclasses.replace(base, constraints={value if _hashable(value) else "k": value}),
        dataclasses.replace(base, derived=[value]),
        dataclasses.replace(base, derived=value),
        dataclasses.replace(base, written_by=mapped),
        dataclasses.replace(base, written_by={"d": (value,)}),
        dataclasses.replace(base, written_by={"d": value}),
    ]
    return [caught(facts_kinds, f) for f in parts]


def _hashable(value: Any) -> bool:
    try:
        hash(value)
    except Exception:  # noqa: BLE001
        return False
    return True


# ---- the step -----------------------------------------------------------------------------------------------


def _step_sites() -> dict[str, Callable[[Any], Any]]:
    import dataclasses
    import json

    t = slice_module("step", "test_step_bounded_texts")
    from types import SimpleNamespace

    from byoo.process import Attachment as Att
    from byoo.process import Attribution, Effect, Role, RoleKind
    from byoo.records import Declaration, Record, RecordStore
    from byoo.shown import shown_name as shown_class
    from byoo.step import STEP_KINDS, RecordsTrialPort, ScopeDeclaration
    from byoo.step.canonical import canonical
    from byoo.step.judge import RegionJudge, refuse_outside
    from byoo.step.records_port import _entry, _untag, _written

    def acts(n: Any, step: Any = None, request: Any = None) -> list[Any]:
        step = step or t.make()[0]
        request = request or t.ask(n)
        return [caught(act, request) for _label, act in t.both(step)]

    def trial_of(n: Any, **changed: Any) -> Any:
        step, _ = t.make()
        request = t.put({})
        trial = dataclasses.replace(t.a_trial_of(step, request), **changed)
        return caught(step.land, request, trial)

    def second_act(n: Any) -> Any:
        onto = t.ontology(
            "act",
            Effect.RECORD,
            trial_default=True,
            roles=(Role("keeper", RoleKind.PERSON), Role(n, RoleKind.MACHINE)),
        )
        step = t.step_of(onto, {"act": t.write_book})
        request = t.Request("act", "Kim", n, {}, {})
        return caught(step.land, request, t.a_trial_of(step, request))

    def attestation(n: Any) -> Any:
        stamp = Att(n, Attribution.OPTIONAL, lands=True, person_only=True, attests=True)
        step = t.step_of(
            t.ontology("sign", Effect.RECORD, attachments=(stamp,)), {"sign": t.write_book}
        )
        return caught(step.land, t.Request("sign", None, "keeper", {n: "x"}, {}))

    def scoped(n: Any) -> Any:
        def op(copy: Any, params: Any) -> None:
            copy.records[n] = {"type": "t"}

        return caught(t.scoped_step(["d"], ["d"], op).trial, t.ask("put"))

    def stored(n: Any) -> Any:
        directory = scratch() / "r"
        store = RecordStore(directory, Declaration(kinds=STEP_KINDS))
        content = json.dumps({n if isinstance(n, str) else "k": 1})
        store.append(
            "Attached",
            at="2026-01-01T00:00:00+00:00",
            action="put",
            name="note",
            content=content,
            seq="00000001.001",
            typed="content",
        )
        return caught(RecordsTrialPort(store, stage="").process_records)

    def value_kind(n: Any) -> Any:
        value = type(n if isinstance(n, str) and n.isidentifier() else "Odd", (), {})()
        request = t.Request("put", "Kim", "keeper", {"note": value}, {"books": {}})
        store = RecordStore(scratch() / "r", Declaration(kinds=STEP_KINDS))
        on_records = t.make(port=RecordsTrialPort(store, stage=""))[0]
        return [
            caught(canonical, value),
            caught(_written, "note", value, "Attached"),
            *acts(n, request=request),
            *acts(n, on_records, request),
        ]

    return {
        "an unknown action": lambda n: acts(n),
        "an action admissible everywhere and declared nowhere": lambda n: acts(
            n, t.step_of(t.ontology("look", Effect.READ, always=(n,)))
        ),
        "an action with no operation": lambda n: acts(n, t.step_of(t.ontology(n, Effect.RECORD))),
        "a status change with no record": lambda n: acts(
            n, t.step_of(t.ontology(n, Effect.STATUS), {n: t.noop})
        ),
        "a stage move with no target": lambda n: acts(
            n, t.step_of(t.ontology(n, Effect.STAGE), {n: t.noop})
        ),
        "a landing whose state moved": lambda n: caught(t.moved, n),
        "a record a landing names": lambda n: caught(t.moved, "put", record=n),
        "a trial of another action": lambda n: trial_of(n, action=n),
        "a trial with a version that is no text": lambda n: trial_of(n, version=n),
        "a landing with no trial": lambda n: caught(
            t.step_of(t.ontology(n, Effect.RECORD, trial_default=True), {n: t.write_book}).land,
            t.ask(n),
        ),
        "a second act by a machine": second_act,
        "an attestation with no identity": attestation,
        "a finding outside the state space": lambda n: [
            caught(refuse_outside, "act", t.Judgement((), (t.hard(**{f: n}),)))
            for f in ("kind", "id", "record", "message")
        ],
        "a record outside the state space": lambda n: caught(
            t.make()[0].land, t.put({n: {"type": "book", "colour": "red"}})
        ),
        "a kind that cannot be copied": value_kind,
        "a scope declaration": lambda n: [
            caught(ScopeDeclaration, dimensions={n: ()}),
            caught(ScopeDeclaration, dimensions={"d": ()}, uses={n: ("d",)}),
            caught(ScopeDeclaration, dimensions={"d": 5}),
            caught(ScopeDeclaration, dimensions={"d": ("m", "m")}),
            caught(ScopeDeclaration, dimensions={"d": ()}, uses={"t": ("e",)}),
        ],
        "a record the scope check names": scoped,
        "a value that is no tag": lambda n: [caught(_untag, {n: 1}), stored(n)],
        "an actor, a role and a version the records cannot hold": lambda n: caught(
            t.make()[0].land, dataclasses.replace(t.put({}), actor=n, role=n, guidance_version=n)
        ),
        "a scope to read": lambda n: [
            caught(ScopeDeclaration({"d": ()}, {"t": ("d",)}).restriction, {n: "x"}),
            caught(ScopeDeclaration({"d": ()}, {"t": ("d",)}).restriction, {"d": n}),
            caught(ScopeDeclaration({"d": ()}, {"t": ("d",)}).restriction, n),
        ],
        "a scalar subclass": lambda n: [
            caught(canonical, type(shown_class(n), (base,), {})(base()))
            for base in (str, int, float)
        ],
        "a landed entry": lambda n: caught(
            _entry,
            Record(
                "Landed",
                {
                    "action": "a",
                    "at": "2026-01-01T00:00:00+00:00",
                    "findings": json.dumps(
                        [
                            {
                                "kind": n,
                                "id": n,
                                "record": n,
                                "tier": n,
                                "sense": "hard",
                                "message": n,
                            }
                        ]
                    ),
                },
            ),
        ),
        "the grading of a finding": lambda n: [
            caught(
                RegionJudge._grade,
                SimpleNamespace(
                    registry=SimpleNamespace(rules={"r": SimpleNamespace(kind="x")}),
                    name_of=lambda r: r,
                    _graded=lambda *a: None,
                ),
                [SimpleNamespace(rule="r", record=n, tier=n, sense="hard", message=n, place=n)],
                None,
            ),
            caught(
                RegionJudge._graded,
                SimpleNamespace(
                    evaluator=SimpleNamespace(
                        facts=SimpleNamespace(constraints={"r": 1}),
                        evaluate=lambda found, read: read(n),
                    ),
                    status_of=None,
                ),
                "r",
                n,
                None,
            ),
        ],
    }


STEP_SITES = _step_sites


@driver("step-sites", values="names")
def step_sites(value: Any) -> list[Any]:
    return each(STEP_SITES(), value)


def _unless_huge_range(value: Any, *calls: Callable[[], Any]) -> tuple[Callable[[], Any], ...]:
    """`calls`, or none when `value` is a range of over 10**6 (`len` of a range is safe: it is called on no other)."""
    return () if isinstance(value, range) and len(value) > 10**6 else calls


@driver("engine-kinds", values="data")
def engine_kinds(value: Any) -> list[Any]:
    """The value handed by hand where an ontology, a declaration, a name map, the attachments supplied, the record
    types written or the operations of a step are expected: each answers with a one-line reason, not an error of
    its own. A range of more than 10**6 is not handed as the record types written: the step reads them whole, so
    a range of 10**18 is no input it could take (the cases of 10**6 stay)."""
    import dataclasses

    from byoo.assembly import ConcreteTool
    from byoo.process import (
        Admissibility,
        Permissions,
        StageEngine,
        StatusGate,
        check_attachments,
        check_trial_supported,
        check_writes,
        pending_attachments,
    )
    from byoo.step import InMemoryTrialPort, Request, Step

    kit = slice_module("process", "engine_kit_a14e")
    onto, act = kit.ONTOLOGY, kit.ONTOLOGY.action("act")
    request = Request(action="act", actor="p", role="R", attachments={"n": 1}, params={})

    def step(**over: Any) -> Any:
        return Step(onto, InMemoryTrialPort("A", {}), **{"operations": {}, **over})

    # the value handed as a name, a request or a trial is judged by its type: no method of it runs
    calls: list[Callable[[], Any]] = [
        lambda: Permissions(onto).check(value, "act", stage="A"),
        lambda: Permissions(onto).require_actor("sign", value),
        lambda: check_trial_supported(onto, value),
        lambda: step().land(value),
        lambda: step().land(request, value),
    ]
    # the value handed as a collaborator (an ontology, a declaration, a pairing, the attachments supplied, the
    # types written, a name map, the operations) is simply called as it was before the kinds were judged: an author's
    # object that overrides the lookup, or a subclass of a built-in collection that is the author's own kind and is
    # read by its own methods, answers with its own raise, which is its own and is not driven there
    own = (
        issubclass(type(value), (list, tuple, set, frozenset, dict))
        and type(value) not in (list, tuple, set, frozenset, dict)
    ) or any(
        "__getattribute__" in vars(c) for c in type(value).__mro__ if c.__module__ != "builtins"
    )
    if not own:
        calls += [
            lambda: Permissions(value).check("R", "act", stage="A"),
            lambda: Admissibility(value).check("act", stage="A"),
            lambda: StatusGate(value).change("s0", "s1"),
            lambda: StageEngine(value, kit.port()).exits(),
            lambda: StageEngine(onto, kit.port()).advise(value, "p"),
            lambda: StageEngine(onto, kit.port()).check_decider(value, "R"),
            lambda: check_attachments(value, "act", {"n": 1}, "R"),
            lambda: pending_attachments(value, {}),
            lambda: step(scopes=value),
            lambda: step(waivers=value),
            lambda: Step(value, InMemoryTrialPort("A", {}), {}),
            lambda: ConcreteTool(value).admissibility(),
            lambda: ConcreteTool(dataclasses.replace(kit.pairing(), process=value)).admissibility(),
            lambda: ConcreteTool(dataclasses.replace(kit.pairing(), tiers=value)).tier_set(),
            lambda: check_attachments(onto, "act", value, "R"),
            *_unless_huge_range(
                value,
                lambda: check_writes(onto, "act", value),
                lambda: check_writes(onto, "act", ["T"], value),
            ),
            lambda: pending_attachments(act, value),
            lambda: step(operations=value),
            lambda: step(record_names=value),
        ]
    return [texts_of(caught(call)) for call in calls]


@driver("step-state", values="data")
def step_state(value: Any) -> list[Any]:
    """The state's own copies and a port holding the value: as a status, a kind, a key, a field, a whole record."""
    from byoo.step.state import InMemoryTrialPort, plain_copy, plain_records

    t = slice_module("step", "test_step_bounded_texts")
    out: list[Any] = [
        thrown(plain_copy, value),
        thrown(plain_copy, {"k": [value]}, None, "the place"),
        thrown(plain_records, {"a": {"type": "book", "status": value}}, {}, "the records"),
        thrown(
            plain_records, {"a": {"type": value, "status": "x"}}, {"book": "state"}, "the records"
        ),
        thrown(
            plain_records, {"a": {"type": "book", "state": value}}, {"book": "state"}, "the records"
        ),
        thrown(plain_records, {"a": value}, {}, "the records"),
        thrown(plain_records, value, {}, "the records"),
    ]
    big = type(value) in (list, tuple, set, dict) and len(value) > 100_000
    held = [
        {"b": {"type": "book", "status": value}},
        {"b": value},
        {"b": {"type": "book", "note": value}},
    ]
    if _hashable(value):  # the record's name is echoed by the refusal of its status
        held.append({value: {"type": "book", "status": object()}})
    for records in held[:1] if big else held:
        step, port = t.make(port=InMemoryTrialPort(stage="", records=records))
        out.append(thrown(port.copy))
        for request in (t.put({"b": {"type": "book"}}), t.put({})):
            out += [texts_of(caught(step.trial, request)), texts_of(caught(step.land, request))]
    return out


@driver("step-data", values="data")
def step_data(value: Any) -> list[Any]:
    """A request holding a hostile value, as a parameter, an attachment, an actor or a role, on both ports."""
    import dataclasses

    from byoo.records import Declaration, RecordStore
    from byoo.step import STEP_KINDS, RecordsTrialPort
    from byoo.step.canonical import canonical

    t = slice_module("step", "test_step_bounded_texts")
    out: list[Any] = [thrown(canonical, value), thrown(canonical, {"k": [value]})]
    base = t.put({"b": {"type": "book"}})
    requests = [
        t.Request("put", "Kim", "keeper", {"note": value}, {"books": {}}),
        t.Request("put", "Kim", "keeper", {}, {"books": {"b": value}}),
        t.Request("put", "Kim", "keeper", {}, {"books": {}, "other": value}),
        dataclasses.replace(base, actor=value),
        dataclasses.replace(base, role=value),
        dataclasses.replace(base, guidance_version=value),
    ]
    try:  # a name that is a key of the attachments must be hashable to be written there at all
        requests.append(t.Request("put", "Kim", "keeper", {value: "x"}, {"books": {}}))
    except Exception:  # noqa: BLE001, S110
        pass
    store = RecordStore(scratch() / "r", Declaration(kinds=STEP_KINDS))
    big = type(value) in (list, tuple, set, dict) and len(value) > 100_000
    # a container of 10^6 entries is read whole (about 1.5 s and 300 MB a call): two requests on the plain port
    ports = (
        (t.make()[0],) if big else (t.make()[0], t.make(port=RecordsTrialPort(store, stage=""))[0])
    )
    for step in ports:
        for request in requests[:2] if big else requests:
            out += [texts_of(caught(step.trial, request)), texts_of(caught(step.land, request))]
    wide = value  # a part held in 10^7 places is refused as too wide, naming where the total passed the bound
    for _ in range(7):
        wide = [wide] * 10
    out.append(
        texts_of(
            caught(
                t.make()[0].trial, t.Request("put", "Kim", "keeper", {"note": wide}, {"books": {}})
            )
        )
    )
    return out


@driver("records-data", values="data")
def records_data(value: Any) -> list[Any]:
    """A record, a kind or a time holding a hostile value, built, written and read."""
    t = slice_module("records", "records.test_bounded_texts")
    from byoo.records import KINDS, Record, RecordStore, normalise_instant, to_turtle
    from byoo.records.kinds import build

    at = t.AT
    store = RecordStore(scratch() / "r", None, actor=lambda: "alice")
    out: list[Any] = [thrown(normalise_instant, value)]
    for field in ("constraint", "subject", "justification", "by", "expires", "at"):
        out.append(thrown(build, KINDS, "Waiver", t.waiver(**{field: value})))
    for kind, given in (
        ("StatusChange", {"after": value}),
        ("StatusChange", {"after": [value]}),
        ("Renaming", {"how": value}),
        ("Participation", {"signoff": value}),
    ):
        base = {"StatusChange": {"subject": "s", "to": "t"}, "Renaming": {"from": "a", "to": "b"}}
        base = base.get(kind, {"who": "w", "role": "r"})
        out.append(thrown(build, KINDS, kind, {"at": at, **base, **given}))
    # a Record is made by `build` (which reads every value); a Record made by hand is checked at its names
    for make in (lambda: Record(value, {"at": at}), lambda: Record("Waiver", {value: "x"})):
        try:
            record = make()
        except Exception:  # noqa: BLE001, S112 (a value that cannot be a name or a key is no name of a record)
            continue
        out.append(thrown(to_turtle, record))
    out.append(thrown(store.append, "Waiver", **t.waiver(subject=value)))
    out.append(thrown(store.status_change, value, "x"))
    out.append(thrown(KINDS.__getitem__, value))
    return out


# ---- the tiers ----------------------------------------------------------------------------------------------


def _tier_sites() -> dict[str, Callable[[Any], Any]]:
    t = slice_module("tiers", "test_tiers_bounded_texts")
    from types import SimpleNamespace

    from byoo.tiers import Finding, Tier, TierSet, Waiver
    from byoo.tiers.waiver import waiver_finding

    at = t.AT

    def waive(n: Any, fields: dict[str, Any], tiers: list[Any], route: Any = None) -> Any:
        return caught(
            t.desk(tiers, route=route).waive, "keeper", Finding(**fields), "why", "Kim", at
        )

    def other_tier(n: Any) -> Any:
        tiers = [t.tier("a"), t.tier("b")]
        rules = [t.rule_for(n, "a"), t.rule_for("other", "b")]
        desk = t.desk(tiers, route=t.route_of(tiers, rules), action=n)
        return caught(desk.waive, "keeper", Finding("c", "s", "b"), "why", "Kim", at)

    return {
        "an advisory tier that blocks": lambda n: caught(
            Tier, n, blocks=True, waivable=False, advisory=True
        ),
        "a tier declared twice": lambda n: caught(TierSet, (t.tier(n), t.tier(n))),
        "a tier not declared": lambda n: [
            caught(TierSet((t.tier("a"), t.tier(n))).tier, "x"),
            caught(TierSet((t.tier("a"), t.tier("b"))).tier, n),
        ],
        "a value that is no time": lambda n: caught(Waiver, "c", "s", "j", "by", n),
        "a tier that is not waivable": lambda n: [
            waive(n, {"constraint": "c", "subject": "s", "tier": n}, [t.tier(n, waivable=False)]),
            waive(
                n, {"constraint": n, "subject": n, "tier": "hard"}, [t.tier("hard", waivable=False)]
            ),
        ],
        "a tier the desk does not read": lambda n: [
            waive(
                n,
                {"constraint": n, "subject": n, "tier": n},
                [t.tier("soft")],
                t.route_of([t.tier("soft")]),
            ),
            waive(
                n,
                {"constraint": "c", "subject": "s", "tier": "unread"},
                [t.tier(n), t.tier("soft")],
                t.route_of([t.tier(n), t.tier("soft")]),
            ),
        ],
        "a tier no rule of the action is for": other_tier,
        "a landing of a waiver": lambda n: [
            caught(t.landing, action=n, params={}),
            caught(t.landing, rule_name=n, params={}),
            caught(t.landing, record_name=n, params={}),
            caught(t.landing, action=n, attachments={}),
            caught(t.landing, justification=n, attachments={n: " "}),
            caught(t.landing, expiry=n, attachments={"j": "because", n: "never"}),
            caught(
                t.landing, expiry=n, attachments={"j": "because", n: "2000-01-01T00:00:00+00:00"}
            ),
            caught(t.landing, expiry="ex", attachments={"j": "because", "ex": object()}),
        ],
        "the time of a landing": lambda n: caught(t.expired_check, n),
        "a finding a waiver names": lambda n: caught(
            waiver_finding, SimpleNamespace(id=n, record=n, tier=n)
        ),
    }


@driver("tiers-sites", values="names")
def tiers_sites(value: Any) -> list[Any]:
    return each(_tier_sites(), value)


# ---- the records --------------------------------------------------------------------------------------------


def _record_sites() -> dict[str, Callable[[Any], Any]]:
    t = slice_module("records", "records.test_bounded_texts")
    from byoo.records import (
        KINDS,
        Declaration,
        ForkError,
        KindRegistry,
        KindSpec,
        Record,
        RecordLedger,
        RecordStatusReader,
        RecordStore,
        StoreError,
        from_turtle,
        normalise_instant,
        to_turtle,
    )
    from byoo.records.history import Fork, current_status
    from byoo.records.kinds import TEXT, Field, FieldType, build
    from byoo.records.reconcile import reconcile_records

    at = t.AT

    def store(declaration: Any = None, **kw: Any) -> Any:
        return RecordStore(scratch() / "r", declaration, actor=lambda: "alice", **kw)

    def statuses(n: Any) -> Any:
        s = store(Declaration(statuses=lambda subject: {"ok", n}))
        return caught(s.status_change, n, n + "!") if isinstance(n, str) else None

    def changes(n: Any) -> Any:
        if not isinstance(n, str):
            return None
        s = store()
        s.append("Renaming", **{"from": n}, to=n + "2", how="carries")
        out = [caught(s.status_change, n, "x")]
        s2 = store()
        s2.status_change(n, n + "1")
        out += [caught(s2.status_change, n, "x"), caught(s2.status_change, n, "x", from_=n + "2")]
        return out

    def forks(n: Any) -> Any:
        if not isinstance(n, str):
            return None
        heads = (t.change(n, n + "A"), t.change(n, n + "B"))
        return [
            caught(lambda: str(ForkError(Fork(n, heads)))),
            caught(current_status, list(heads), n),
            caught(reconcile_records, list(heads), {n: None}),
            caught(reconcile_records, [t.change(n, "open")], {}),
            caught(reconcile_records, [t.change(n, n + "to")], {n: n + "page"}),
            caught(reconcile_records, [], {n: n + "page"}, initial=n + "initial"),
        ]

    def ledger(n: Any) -> Any:
        class Waived:
            constraint, subject, justification, by = "c", "s", "j", "alice"
            at, expires, id = "2026-01-01T00:00:00Z", None, "id"

        return caught(RecordLedger(store(), lambda *a: a).append, Waived)

    def command(n: Any) -> Any:
        if not isinstance(n, str):
            return None
        n = n[:100_000]
        d = scratch()
        t.cmd.init_store(d)
        return [
            caught(t.run, "check", "--vault", str(d), pages={n: n + "x"}, initial=n),
            caught(t.run, "check", "--vault", str(d), "--since", n),
            caught(t.run, n),
            caught(t.run, "sign-off", "--vault", str(d), "--over", "x", "--actor", n),
            caught(
                t.run, "status-change", "--vault", str(d), "--subject", n, "--to", "x", "--from", n
            ),
            caught(t.cmd.append_kind, d / n[:50], n, {}),
            caught(t.cmd.init_store, d / n[:50] / "x"),
        ]

    def reader(n: Any) -> Any:
        if not isinstance(n, str):
            return None
        heads = (t.change(n, n + "A"), t.change(n, n + "B"))
        return caught(RecordStatusReader(heads).read_status_marked, n)

    def turtle(n: Any) -> Any:
        if not isinstance(n, str):
            return None
        u = t.uchars(n)
        return [
            caught(from_turtle, t.turtle(kind=u)),
            caught(from_turtle, t.turtle(pred=u)),
            caught(from_turtle, t.turtle("StatusChange", "after", f"<urn:byoo:rec/{u}>")),
            caught(from_turtle, t.turtle("Waiver", "expires", f'"{u}"', t.XSD_TIME)),
            caught(from_turtle, n),
        ]

    return {
        "an unknown kind": lambda n: caught(build, KINDS, n, {"at": at}),
        "a field the kind does not have": lambda n: caught(
            build, KINDS, "Waiver", t.waiver(**{n: "x"}) if isinstance(n, str) else {}
        ),
        "a value outside the choices": lambda n: caught(
            build, KINDS, "Renaming", {"at": at, "from": "a", "to": "b", "how": n}
        ),
        "a text with a control character": lambda n: caught(
            build, KINDS, "Waiver", t.waiver(subject=n)
        ),
        "a value that is not an id": lambda n: caught(
            build, KINDS, "Participation", {"at": at, "who": "w", "role": "r", "signoff": n}
        ),
        "a list of ids with a bad member": lambda n: [
            caught(
                build, KINDS, "StatusChange", {"at": at, "subject": "s", "to": "t", "after": raw}
            )
            for raw in (n, ["0" * 32, n], [1, n])
        ],
        "an instant that is not one": lambda n: [
            caught(normalise_instant, n),
            caught(build, KINDS, "Waiver", t.waiver(expires=n)),
        ],
        "a field of a value of another class": lambda n: [
            caught(build, KINDS, "Waiver", t.waiver(**{f: n}))
            for f in ("constraint", "subject", "at")
        ],
        "a kind or field name that is not plain": lambda n: [
            caught(KindRegistry, [KindSpec(n, required={})]),
            caught(KindRegistry, [KindSpec("Ok", required={n: TEXT})]),
        ],
        "a record the registry does not know": lambda n: [
            caught(to_turtle, Record(n, {"at": at})),
            caught(to_turtle, Record("Waiver", {"at": at, n: "x"})),
        ],
        "a file that holds a hostile name": turtle,
        "a status outside the declared set": statuses,
        "a rename, a missing from and a from that is no head": changes,
        "a reference to a record the store does not hold": lambda n: caught(
            store(
                Declaration(
                    kinds=KindRegistry(
                        [
                            KindSpec("Note", required={"ref": Field(FieldType.ID, refers=n)}),
                            KindSpec("Other", required={"x": TEXT}),
                        ]
                    )
                )
            ).append,
            "Note",
            ref="0" * 32,
        ),
        "a hook that returns no refusal": lambda n: caught(
            store(hooks=[lambda record, store: n]).append, "SignOff", over="x"
        ),
        "a fork and the findings of a reconciliation": forks,
        "a waiver whose instant is not canonical": ledger,
        "the lines of the command": command,
        "a status read over a fork": reader,
        "the refusal of a refused append": lambda n: caught(
            lambda: caught(build, KINDS, n, {"at": at}).refusal
        ),
        "a text a store error is built from": lambda n: [
            caught(lambda e=e: str(e(n))) for e in (StoreError,)
        ],
    }


@driver("records-sites", values="names")
def records_sites(value: Any) -> list[Any]:
    return each(_record_sites(), value)


# ---- the root of the package ------------------------------------------------------------------------------


@driver("root", values="names")
def root(value: Any) -> list[Any]:
    import byoo

    return [caught(getattr, byoo, value)]


@driver("registry", values="names")
def registry(value: Any) -> list[Any]:
    from byoo.shown_registry import Producer, Registry

    r = Registry()
    first = caught(Producer, "p", value, value, "exception", "d")
    caught(r.register, first) if not isinstance(first, Exception) else None
    return [
        first,
        caught(Producer, "p", "m", "n", value, "d"),
        caught(Producer, "p", "m", "n", "exception", "d", bound=value),
        caught(r.register, first),
        caught(r.register, value),
    ]


SCRATCH: Path | None = None
"""The folder the drivers make their stores under (`scratch`): set by each importer that runs the drivers, from
pytest's `tmp_path_factory` (a child is given its parent's); nothing is made when this module is imported."""


def scratch() -> Path:
    """A new empty folder under `SCRATCH`, one for each store a driver makes."""
    assert SCRATCH is not None, "the drivers make their stores under the importer's SCRATCH"
    return Path(tempfile.mkdtemp(prefix="byoo-shown-", dir=SCRATCH))

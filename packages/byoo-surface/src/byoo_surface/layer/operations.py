"""The generic surface operations of set, read, trial and land (F-1 to F-4, F-13), and the one dispatcher.

Every operation returns its result, the base's refusal (in `Refused`, unchanged) or a `SurfaceError`; none
raises a surface error. The operations over an instance take a `Session`, whose bound identity gives the
actor and role of every request.

- **Set.** `entries` lists the installed pairings with assembly's outcome, every reason unchanged.
  `attributes` returns an entry's when-and-why attributes as the entry states them. `start` admits an
  instance's first state from a seed of the installed pairing (or the empty state) through `admit` (MX-8),
  with the instance's settings written in the same act.
- **Read.** `state` (stage, records, version, digest), `findings` (the judge's findings of the state, by
  declared tier, each marked waived where a waiver landed names it: read through the tool's waiver route from
  the trajectory and the process records, as the step reads it; none where the pairing declares no waiver
  rule), `outstanding` (findings not waived, trials not landed), `trajectory`, `pairing_version`, `whoami`,
  and `read`, which runs a declared reader over the state at one version.
- **Trial and land.** `act` runs a declared action through the base's step: `trial` returns the base's
  `Trial` and keeps it under a handle; `land` rebuilds a named trial and calls `Step.land`. When the store's
  version moved between the step's read and its write (`VersionMoved`), the landing is run again on a fresh
  view, at most three times, so that the step itself compares the trial's version with the new one and
  returns its own `STATE_CHANGED` refusal; the acts landed since the trial are carried beside it. A landing
  still stopped at the last run is refused `BUSY`, naming what the store says another process holds (a ref
  lock, and how to clear it) when it says so. Waiving is
  the pairing's declared waiver action, landed like any other: the surface never appends to X_P itself.
- `call(surface, claim, instance, name, arguments)` binds the claim and runs the catalogue's operation called
  `name`: the one entry the adapters use. An exception the pairing's code raises becomes `surface:raised`.
"""

from __future__ import annotations

from collections import OrderedDict
from collections.abc import Callable, Mapping
from dataclasses import dataclass, fields
from typing import Any

from byoo.assembly import Rejection
from byoo.process import Refusal
from byoo.shown import plain_text
from byoo.step import (
    Finding,
    Landing,
    MissingParam,
    NoSuchRecord,
    ProcessRecord,
    StepRefusalKind,
    TrajectoryEntry,
    Trial,
    TrialCopy,
)
from byoo.step.state import carriers
from byoo.tiers import WaiverLedger
from byoo_surface import forms
from byoo_surface.layer import catalogue, trials
from byoo_surface.layer.admission import Admitted, admit
from byoo_surface.layer.identity import Claim
from byoo_surface.layer.refusals import (
    BAD_ARGUMENTS,
    BUSY,
    INSTANCE_EXISTS,
    NO_OPERATION,
    RAISED,
    NotCurrent,
    Refused,
    Stop,
    SurfaceError,
    answers,
    stop,
)
from byoo_surface.layer.registry import Entry
from byoo_surface.layer.session import (
    CURRENT,
    ENTRY,
    MADE_UNDER,
    TERM_FORMS,
    MissingParameter,
    Session,
    Surface,
    refuse_kinds,
)
from byoo_surface.layer.store import CALL_VALUES, Act, Intent, VersionMoved, digest

TRIAL = "trial"
LAND = "land"
RETRIES = 3


# ---- results


@dataclass(frozen=True)
class Listed:
    """One installed pairing as listed: its name, versions, whether it is offered, and every reason."""

    name: str
    versions: Mapping[str, str]
    accepted: bool
    reasons: tuple[Rejection, ...]
    note: str
    problems: tuple[SurfaceError, ...]
    seeds: tuple[str, ...] = ()


@dataclass(frozen=True)
class Stated:
    """An entry's when-and-why attributes, as the entry states them, and the names of its seeds."""

    entry: str
    attributes: Any
    seeds: tuple[str, ...] = ()


@dataclass(frozen=True)
class Described:
    """Every operation offered for an entry, and its attributes."""

    entry: str
    operations: tuple[catalogue.Spec, ...]
    attributes: Any


@dataclass(frozen=True)
class StateRead:
    stage: str
    records: Mapping[str, Any]
    version: str
    digest: str


@dataclass(frozen=True)
class Reported:
    """A finding of the state, and whether a waiver in force excuses it (and which)."""

    finding: Finding
    waived: bool
    waiver: str | None = None


@dataclass(frozen=True)
class FindingsRead:
    """The findings of the state at one version, in the order of the declared tiers."""

    version: str
    at: str
    findings: tuple[Reported, ...]


@dataclass(frozen=True)
class Pending:
    """A trial not landed: its handle, action, who made it, when, and whether the state moved since."""

    handle: str
    action: str
    actor: str | None
    role: str | None
    at: str
    stale: bool


@dataclass(frozen=True)
class Outstanding:
    version: str
    findings: tuple[Reported, ...]
    trials: tuple[Pending, ...]


@dataclass(frozen=True)
class CarriedRecord(ProcessRecord):
    """A process record as the trajectory answer shows it: the record as held, and `entry`, the position
    (counted from 0) in the answer's `entries` of the landing or admission that carries it
    (`byoo.step.state.carriers`; None only for a record past the last entry's share, which X_P in step with
    the trajectory never holds)."""

    entry: int | None = None


@dataclass(frozen=True)
class TrajectoryRead:
    """The trajectory answer: `entries` in order, and `process_records` in landing order, each naming in
    `entry` the entry that carries it."""

    version: str
    entries: tuple[TrajectoryEntry, ...]
    process_records: tuple[ProcessRecord, ...]


@dataclass(frozen=True)
class PairingVersion:
    entry: str
    made_under: Mapping[str, str]
    current: Mapping[str, str]


@dataclass(frozen=True)
class Whoami:
    actor: str
    role: str
    test: bool
    issuer: str
    subject: str


@dataclass(frozen=True)
class Tried:
    """A trial (PC-30's artefact, the base's own) and the handle it is kept under; nothing was applied."""

    handle: str
    trial: Trial


@dataclass(frozen=True)
class Landed:
    """A landing (the base's own) and the version it made."""

    landing: Landing
    version: str
    not_current: tuple[NotCurrent, ...] = ()


@dataclass(frozen=True)
class Answer:
    """A declared reader's answer over the state at one version."""

    reader: str
    version: str
    answer: Any


# ---- set


@answers
def entries(surface: Surface) -> tuple[Listed, ...]:
    """The installed pairings, each accepted or refused with every reason, unchanged."""
    return tuple(
        Listed(
            e.name,
            dict(e.installed.versions) if e.installed is not None else {},
            e.accepted,
            e.outcome.reasons,
            e.outcome.note,
            e.problems,
            tuple(e.installed.seeds) if e.installed is not None else (),
        )
        for e in surface.registry.entries()
    )


@answers
def attributes(surface: Surface, entry: str) -> Stated:
    """The entry's when-and-why attributes, as it states them, with no wording added."""
    found = surface.registry.lookup(entry)
    if found.installed is None:  # a bundle the adapter refused: every reason, as `accepted` gives
        found = surface.registry.accepted(entry)
    return Stated(entry, found.installed.attributes, tuple(found.installed.seeds))


@answers
def describe(surface: Surface, entry: str) -> Described:
    """Every operation offered for the entry, from its declarations, and its attributes."""
    found = surface.registry.accepted(entry)
    return Described(
        entry,
        catalogue.catalogue(found.installed.pairing, found.installed.params),
        found.installed.attributes,
    )


@answers
def start(
    session: Session, entry: str, justification: str, seed: str | None = None
) -> Admitted | Refused:
    """Start the session's instance from the installed pairing `entry`, admitting its first state (MX-8).

    "Never written" is part of the conditional write: the version of the unstarted instance is read before
    its settings are checked, and the admission lands only at that version, so of two starts that race, the
    second meets a moved version, finds the instance started, and writes nothing."""
    found = session.surface.registry.accepted(entry)
    session.bound = session.surface.place(session.bound, entry)
    unstarted = session.view().version()
    exists = stop(
        INSTANCE_EXISTS,
        f"instance {forms.shown(session.instance, forms.NAME_SHOWN)} is already started",
        f"{forms.shown(entry, forms.NAME_SHOWN)} on instance {forms.shown(session.instance, forms.NAME_SHOWN)}",
        "a start of an instance that holds no state yet",
    )
    if session.surface.store.settings(session.instance) is not None:
        raise exists
    inst = found.installed
    if seed is None:
        candidate = TrialCopy(stage="", records={})
    elif seed in inst.seeds:
        candidate = inst.seeds[seed]()
    else:
        raise stop(
            BAD_ARGUMENTS,
            f"installed pairing {forms.shown(entry, forms.NAME_SHOWN)} supplies no seed "
            f"{forms.shown(seed, forms.NAME_SHOWN)}",
            forms.shown(entry, forms.NAME_SHOWN),
            f"one of: {forms.bounded(', '.join(inst.seeds) or 'no seed')}, or none",
        )
    versions = dict(inst.versions)
    settings = {ENTRY: entry, MADE_UNDER: versions, CURRENT: versions}
    facts = {ENTRY: entry, MADE_UNDER: versions, "seed": seed, "digest": digest(candidate)}
    try:
        return admit(
            "start",
            candidate,
            facts,
            justification,
            session,
            found,
            expected_version=unstarted,
            intent=Intent(settings),
            parameters={"entry": entry, "justification": justification, "seed": seed},
        )
    except Stop as stopped:
        if session.surface.store.settings(session.instance) is not None:
            raise exists from None
        raise stopped from None


# ---- read


@answers
def state(session: Session) -> StateRead:
    session.entry()
    view = session.view()
    copy = view.copy()
    return StateRead(copy.stage, copy.records, view.version(), digest(copy))


def waivers_landed(entry: Entry, view) -> WaiverLedger | None:
    """The waivers landed on the instance, read as the step reads them: through the tool's waiver route, from
    the trajectory (each waive landing's parameters name the finding) and the process records (its
    justification), so a waiver excuses the finding its landing's parameters name and nothing its words say.
    None when the pairing declares no waiver rule: the step then admits no waiver."""
    route = entry.tool.waiver_route() if entry.tool is not None else None
    if route is None:
        return None
    return route.ledger(view.trajectory(), view.process_records())


def _reported(session: Session, entry: Entry, view, at: str) -> tuple[Reported, ...]:
    copy = entry.installed.read_as_declared(view.copy())
    found = entry.installed.judge(copy, copy).after
    route = entry.tool.waiver_route() if entry.tool is not None else None
    if route is None:
        return tuple(Reported(f, False) for f in found)
    marked = route.marked(found, route.ledger(view.trajectory(), view.process_records()), at=at)
    return tuple(Reported(f, r.waived, r.waiver_id) for f, r in zip(found, marked, strict=True))


@answers
def findings(session: Session) -> FindingsRead:
    entry = session.entry()
    view = session.view()
    at = session.surface.now()
    return FindingsRead(view.version(), at, _reported(session, entry, view, at))


@answers
def outstanding(session: Session) -> Outstanding:
    entry = session.entry()
    view = session.view()
    version = view.version()
    open_findings = tuple(
        r for r in _reported(session, entry, view, session.surface.now()) if not r.waived
    )
    pending = tuple(
        Pending(k.handle, k.trial.action, k.actor, k.role, k.at, k.trial.version != version)
        for k in trials.all_kept(session.surface.store, session.instance)
        if k.landed is None
    )
    return Outstanding(version, open_findings, pending)


@answers
def trajectory(session: Session) -> TrajectoryRead:
    session.entry()
    view = session.view()
    entries, records = view.trajectory(), view.process_records()
    carried = tuple(
        CarriedRecord(**{f.name: getattr(r, f.name) for f in fields(ProcessRecord)}, entry=i)
        for r, i in zip(records, carriers(entries, len(records)), strict=True)
    )
    return TrajectoryRead(view.version(), entries, carried)


@answers
def pairing_version(session: Session) -> PairingVersion:
    got = session.settings()
    return PairingVersion(got[ENTRY], dict(got[MADE_UNDER]), dict(got[CURRENT]))


@answers
def whoami(session: Session) -> Whoami:
    b = session.bound
    return Whoami(b.actor, b.role, b.test, b.claim.issuer, b.claim.subject)


@answers
def read(session: Session, reader: str) -> Answer:
    """Run the declared reader `reader` over the state at one version; it writes nothing."""
    entry = session.entry()
    if reader not in entry.installed.readers:
        raise stop(
            NO_OPERATION,
            f"no reader called {forms.shown(reader, forms.NAME_SHOWN)} is declared",
            f"instance {forms.shown(session.instance, forms.NAME_SHOWN)}",
            "a reader the pairing declares",
        )
    view = session.view()
    function = entry.installed.readers[reader]
    return Answer(reader, view.version(), function(entry.installed.read_as_declared(view.copy())))


# ---- trial and land


def _since(session: Session, version: str) -> tuple[Act, ...]:
    """The acts landed after the act that made `version` (all of them when none made it)."""
    acts = session.surface.store.history(session.instance)
    made = [i for i, a in enumerate(acts) if a.version == version]
    return acts[made[-1] + 1 :] if made else acts


def _land(session: Session, entry: Entry, request, trial: Trial | None):
    held = None
    for _ in range(RETRIES):
        view = session.view()
        try:
            got = session.step(view, entry).land(request, trial)
        except VersionMoved as moved:
            held = moved.held
            continue
        return got, view
    raise stop(
        BUSY,
        f"the instance moved under the landing {RETRIES} times"
        if held is None
        else f"{forms.bounded(held, 3800)} (the landing was tried {RETRIES} times)",
        f"action {forms.shown(request.action, forms.NAME_SHOWN)} on instance {forms.shown(session.instance, forms.NAME_SHOWN)}",
        "the landing again, when the instance is quieter",
    )


@answers
def act(
    session: Session,
    action: str,
    mode: str,
    trial: str | None = None,
    attachments: Mapping[str, Any] | None = None,
    params: Mapping[str, Any] | None = None,
) -> Tried | Landed | Refused:
    """Trial or land the declared action `action` through the base's step. A request whose attachments or
    parameters hold an ill-formed RDF term (`forms.terms_problem`) is refused before the step runs. Each part
    is walked once for its sharing and once for its terms; the request is made on the session's private path
    with the very parts found sound (`sound`), and walks only the others (one that shares parts, to refuse it;
    the parameters of the trial a landing takes up)."""
    sound: dict[str, Any] = {}
    for given, what in ((attachments, "attachment"), (params, "parameter")):
        if not given:
            continue
        shared = forms.sharing_problem(given)  # judged first: it costs one walk of each part
        problem = forms.terms_problem(given, forms.NODES if shared else None)
        if problem is not None:
            raise stop(
                BAD_ARGUMENTS,
                f"{what} {problem}",
                f"action {forms.shown(action, forms.NAME_SHOWN)}",
                TERM_FORMS,
            )
        if shared is None:  # the walk for terms had no budget: it found no kind that is refused
            sound[what] = given
    entry = session.entry()
    store = session.surface.store
    if mode == TRIAL:
        request = session._request(action, attachments or {}, params or {}, sound)
        got = session.step(session.view(), entry).trial(request)
        if isinstance(got, Refusal):
            return Refused(got)
        kept = trials.keep(
            store, session.instance, request.actor, request.role, session.surface.now(), got
        )
        return Tried(kept.handle, kept.trial)
    if mode != LAND:
        raise stop(
            BAD_ARGUMENTS,
            f"mode {forms.shown(mode, forms.NAME_SHOWN)}",
            f"action {forms.shown(action, forms.NAME_SHOWN)}",
            f"mode `{TRIAL}` or `{LAND}`",
        )
    earlier = None if trial is None else trials.kept(store, session.instance, trial)
    given = params if params is not None else (earlier.trial.params if earlier else {})
    request = session._request(action, attachments or {}, given, sound)
    got, view = _land(session, entry, request, None if earlier is None else earlier.trial)
    if isinstance(got, Refusal):
        moved = got.kind == StepRefusalKind.STATE_CHANGED and earlier is not None
        return Refused(got, _since(session, earlier.trial.version) if moved else ())
    assert view.written is not None
    if earlier is not None:
        trials.mark_landed(store, session.instance, earlier.handle, view.written)
    return Landed(got, view.written)


# ---- the dispatcher


ARGUMENT_DEPTH = 500
"""How deeply an argument may nest before the call refuses it (the base's own check, at 200 levels of a
parameter, comes first for one that nests less)."""
KINDS: dict[str, tuple[Any, str]] = {
    catalogue.TEXT: (str, "a text"),
    catalogue.HANDLE: (str, "a handle"),
    catalogue.OBJECT: (Mapping, "an object"),
    catalogue.LIST: ((list, tuple), "a list"),
}
"""The kinds of an argument the call checks: what each is a value of, and how a refusal names it."""
ITEMS = {
    ("surface.bulk-trial", "candidates"): catalogue.OBJECT,
    ("surface.bulk-land", "handles"): catalogue.TEXT,
    ("surface.bulk-land", "attachments"): catalogue.OBJECT,
    ("surface.promote-trial", "records"): catalogue.TEXT,
    ("surface.signoff", "batch"): catalogue.TEXT,
}
"""The kind of each member of the lists an operation takes, by the operation and the parameter."""


def _nested(value: Any, limit: int = ARGUMENT_DEPTH) -> bool:
    """Whether `value` nests more than `limit` levels of lists and mappings (a value that holds itself does,
    at the `limit`th turn), by walking it without recursion; a value met again at a depth it was met at, or
    a greater one, is not walked again. The exact containers and scalars are told by identity, before the
    abstract `Mapping`'s check, which is asked only of any other kind."""
    stack: list[tuple[Any, int]] = [(value, 0)]
    met: dict[int, int] = {}
    while stack:
        item, depth = stack.pop()
        kind = type(item)
        if kind is dict or kind is list or kind is tuple:
            mapping, empty = kind is dict, not item
        elif forms.is_scalar_kind(kind) or not issubclass(kind, Mapping | list | tuple):
            continue
        else:
            mapping, empty = issubclass(kind, Mapping), False
        if depth > limit:
            return True
        if empty or met.get(id(item), -1) >= depth:
            continue
        met[id(item)] = depth
        stack.extend((v, depth + 1) for v in (item.values() if mapping else item))
    return False


def _holds_more_than(value: Any, most: int) -> bool:
    """Whether `value` holds more than `most` values: each scalar where it stands and each list, tuple or dict
    once (a container met again is not walked again, so a value that holds itself, or shares its parts, is
    counted by its distinct parts; nesting is followed to `ARGUMENT_DEPTH` levels, the refusal of what is
    deeper being the nesting check's). Counted as each value is met, without recursion, stopping at the first
    value over `most`: what it holds is the ids of the containers counted (at most `most`) and one iterator a
    level of nesting, whatever the width of a level; the steps it takes are those of the entries met, a part
    met again included, never more than the entries `value` holds. No method of a subclass of a container runs."""
    met: set[int] = set()
    counted = 0
    levels: list[tuple[Any, int]] = [(iter((value,)), -1)]
    while levels:
        children, depth = levels[-1]
        for item in children:
            kind = type(item)
            plain = issubclass(kind, dict | list | tuple)
            if plain:
                if id(item) in met:
                    continue
                met.add(id(item))
            counted += 1
            if counted > most:
                return True
            if plain and depth + 1 <= ARGUMENT_DEPTH + 1:
                if issubclass(kind, dict):
                    below = iter(dict.values(item))
                elif issubclass(kind, list):
                    below = list.__iter__(item)
                else:
                    below = tuple.__iter__(item)
                levels.append((below, depth + 1))
                break
        else:
            levels.pop()
    return False


def _parameters(spec: catalogue.Spec) -> str:
    return f"the parameters of `{spec.name}`: " + ", ".join(
        f"{p.name}{'' if p.required else ' (optional)'}" for p in spec.parameters
    )


def _kinds(arguments: Mapping[str, Any], spec: catalogue.Spec) -> None:
    """Refuse an argument that nests without end, or is not of the kind its parameter is declared as (and a
    list one of whose items is not of its kind), naming the argument and the kind: the layer's functions
    take a text, an object or a list, and raise something else on a value of another kind."""
    for p in spec.parameters:
        if p.name not in arguments or (arguments[p.name] is None and not p.required):
            continue
        value = arguments[p.name]
        refusal = None
        if _nested(value):
            refusal = f"argument `{p.name}` is nested more than {ARGUMENT_DEPTH} levels"
        elif p.kind in KINDS and not issubclass(type(value), KINDS[p.kind][0]):
            refusal = f"argument `{p.name}` is {type(value).__name__}, not {KINDS[p.kind][1]}"
        elif (spec.name, p.name) in ITEMS:
            of = KINDS[ITEMS[spec.name, p.name]]
            for i, item in enumerate(value):
                if not issubclass(type(item), of[0]):
                    refusal = (
                        f"argument `{p.name}` at position {i} is {type(item).__name__}, not {of[1]}"
                    )
                    break
        if refusal is not None:
            raise stop(BAD_ARGUMENTS, refusal, f"operation `{spec.name}`", _parameters(spec))


def _need(arguments: Mapping[str, Any], spec: catalogue.Spec) -> None:
    allowed = {p.name for p in spec.parameters}
    named = {str.__str__(k) if issubclass(type(k), str) else plain_text(k) for k in arguments}
    extra = sorted(named - allowed)
    missing = [
        p.name
        for p in spec.parameters
        if p.required and p.kind != catalogue.ATTACHMENT and p.name not in arguments
    ]
    if extra or missing:
        parts = []
        if extra:
            parts.append("arguments not declared: " + forms.bounded(", ".join(extra)))
        if missing:
            parts.append(f"required arguments missing: {', '.join(missing)}")
        raise stop(BAD_ARGUMENTS, "; ".join(parts), f"operation `{spec.name}`", _parameters(spec))
    _kinds(arguments, spec)


GENERIC: dict[str, Callable[..., Any]] = {
    "entries": lambda s, a: entries(s.surface),
    "attributes": lambda s, a: attributes(s.surface, a["entry"]),
    "describe": lambda s, a: describe(s.surface, a["entry"]),
    "start": lambda s, a: start(s, a["entry"], a["justification"], a.get("seed")),
    "state": lambda s, a: state(s),
    "findings": lambda s, a: findings(s),
    "outstanding": lambda s, a: outstanding(s),
    "trajectory": lambda s, a: trajectory(s),
    "pairing-version": lambda s, a: pairing_version(s),
    "whoami": lambda s, a: whoami(s),
}
"""Each of the core's generic operations, and the layer call it is; `wiring.CALLS` joins every module's."""


def _spec(session: Session, name: str) -> catalogue.Spec:
    from byoo_surface.layer import wiring

    by_name = {s.name: s for s in wiring.specs()}
    text = issubclass(type(name), str)  # by type: no method of a value that is no name runs
    if not (text and name in by_name):
        offered = catalogue.catalogue(session.entry().installed.pairing)
        by_name = {s.name: s for s in offered}
    if not (text and name in by_name):
        raise stop(
            NO_OPERATION,
            f"no operation called {forms.shown(name, forms.NAME_SHOWN)} is offered",
            f"instance {forms.shown(session.instance, forms.NAME_SHOWN)}",
            "an operation of the catalogue",
        )
    return by_name[name]


def _missing(spec: catalogue.Spec, member: Any) -> SurfaceError:
    """The refusal of a request that left out a member of `params` the operation's action reads."""
    key = f"`{forms.shown(member, forms.NAME_SHOWN)}`"
    return SurfaceError(
        BAD_ARGUMENTS,
        f"required parameter missing: {key} of `params`",
        f"operation `{spec.name}`",
        f"{_parameters(spec)}; `params` must hold {key}",
    )


def _run(session: Session, spec: catalogue.Spec, arguments: Mapping[str, Any]) -> Any:
    kind, declared = spec.source
    if kind == "generic":
        from byoo_surface.layer import wiring

        return wiring.CALLS[declared](session, arguments)
    if kind == "reader":
        return read(session, declared)
    named = {p.name for p in spec.parameters if p.kind == catalogue.ATTACHMENT}
    return act(
        session,
        declared,
        arguments["mode"],
        trial=arguments.get("trial"),
        attachments={k: v for k, v in arguments.items() if k in named},
        params=arguments.get("params"),
    )


def _copy_of(arguments: Mapping[str, Any] | None, name: Any) -> dict[str, Any]:
    """The arguments as a plain dict. A `dict` or a subclass of it that iterates as a `dict` does is copied as
    stored (`dict.copy` on the base type); one that iterates as an `OrderedDict` does, in that order, by the
    base iteration and `dict.__getitem__`; in both no method of a subclass runs. A subclass that overrides its
    iteration itself is refused unless it is empty, which gives `{}`. Any other mapping is read through its
    own methods."""
    if arguments is None:
        return {}
    kind = type(arguments)
    if not issubclass(kind, dict):
        return dict(arguments)
    walk = type.__getattribute__(kind, "__iter__")
    if walk is dict.__iter__:
        return dict.copy(arguments)
    if walk is OrderedDict.__iter__:
        return {k: dict.__getitem__(arguments, k) for k in OrderedDict.__iter__(arguments)}
    if not dict.__len__(arguments):
        return {}
    raise stop(
        BAD_ARGUMENTS,
        forms.bounded(
            f"the arguments are {forms.shown(type.__getattribute__(kind, '__name__'), forms.NAME_SHOWN)}, "
            "a dict that iterates itself in its own way"
        ),
        f"operation {forms.shown(name, forms.NAME_SHOWN)}",
        "a plain object of the operation's arguments by name",
    )


def _refuse_many(surface: Surface, given: Mapping[str, Any], name: Any) -> None:
    """Refuse arguments that hold more values than the store setting `call_values` allows (the default
    `CALL_VALUES`), before any of them is read: the count names the limit and the setting, never a value."""
    most = getattr(surface.store, "call_values", CALL_VALUES)
    if _holds_more_than(given, most):
        raise stop(
            BAD_ARGUMENTS,
            forms.bounded(
                f"the arguments hold more than {most} values, the most one call takes "
                "(the store setting `call_values` raises it)"
            ),
            f"operation {forms.shown(name, forms.NAME_SHOWN)}",
            forms.bounded(f"arguments of at most {most} values in all"),
        )


def call(
    surface: Surface,
    claim: Claim | None,
    instance: str,
    name: str,
    arguments: Mapping[str, Any] | None = None,
) -> Any:
    """Bind `claim` on `instance` and run the operation called `name` with `arguments`."""
    if arguments is not None and not issubclass(type(arguments), Mapping):
        return SurfaceError(
            BAD_ARGUMENTS,
            f"the arguments are {type(arguments).__name__}, not an object",
            f"operation {forms.shown(name, forms.NAME_SHOWN)}",
            "an object of the operation's arguments by name",
        )
    try:
        given = _copy_of(arguments, name)
        _refuse_many(surface, given, name)
        refuse_kinds(given, "argument", f"operation {forms.shown(name, forms.NAME_SHOWN)}")
        session = surface.session(claim, instance)
        spec = _spec(session, name)
        _need(given, spec)
        return _run(session, spec, given)
    except Stop as stopped:
        return stopped.error
    except MissingParameter as missing:
        return _missing(spec, missing.args[0])
    except MissingParam as missing:
        return _missing(spec, missing.param)
    except NoSuchRecord as absent:
        return SurfaceError(
            BAD_ARGUMENTS,
            str(absent),
            f"operation `{spec.name}`",
            "the name of a record the state holds",
        )
    except Exception as exc:  # noqa: BLE001 (the pairing's code raised: reported, never a refusal or a pass)
        return SurfaceError(
            RAISED,
            f"{type(exc).__name__}: {forms.bounded(str(exc))}",
            f"operation {forms.shown(name, forms.NAME_SHOWN)} on instance {forms.shown(instance, forms.NAME_SHOWN)}",
            "a request the pairing's functions can run",
            detail=type(exc).__name__,
        )


__all__ = [
    "Answer",
    "CarriedRecord",
    "Described",
    "FindingsRead",
    "Landed",
    "Listed",
    "Outstanding",
    "PairingVersion",
    "Pending",
    "Reported",
    "StateRead",
    "Stated",
    "TrajectoryRead",
    "Tried",
    "Whoami",
    "act",
    "attributes",
    "call",
    "describe",
    "entries",
    "findings",
    "outstanding",
    "pairing_version",
    "read",
    "start",
    "state",
    "trajectory",
    "whoami",
]

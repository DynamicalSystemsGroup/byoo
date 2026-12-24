"""The drivers of the layer's text producers (the dispatcher, identity, registry, bundles, memory store); not a
test module. A driver calls a real entry point with a hostile value placed where a producer echoes it, and
returns every text that came out, the errors caught among them (`surface_checks.problems` judges them)."""

from __future__ import annotations

import dataclasses
import sys
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
for folder in (HERE, HERE.parent / "shown", HERE.parent / "support"):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

from byoo_surface.cli import local
from byoo_surface.export.reading import ExportFault
from byoo_surface.layer import catalogue, staleness, wiring
from byoo_surface.layer import operations as ops
from byoo_surface.layer import store as store_module
from byoo_surface.layer.bundle import as_installed, installed_of
from byoo_surface.layer.identity import Binding, Bindings, Claim
from byoo_surface.layer.memory import MemoryStore
from byoo_surface.layer.refusals import Stop
from byoo_surface.layer.registry import Registry
from byoo_surface.layer.store import VersionMoved
from byoo_surface.mcp import sdk, tools
from byoo_surface.stores.git import GitFailure
from entries_kit import crates_bundle
from probes_kit import GRANTS
from shown_drivers import driver
from shown_hostile import _ticking, register_hostile
from surface_kit import ANA, ISSUER, bindings_for, kind_installed, surface

from byoo.process import Attachment, Attribution

INSTANCE = "crates-1"
REFUSALS = (ValueError, Stop, sdk.Unbindable, GitFailure, ExportFault, VersionMoved)
"""The ways the surface refuses besides the dispatcher's own outcomes: a `ValueError` (a codec's, a setting's),
a `Stop`, a bind that cannot be had, a git store's failure, the exporter's fault, a write the instance moved
under. Any other raise out of an entry point is a finding."""


def refused(fn: Callable[..., Any], *args: Any, **kwargs: Any) -> list[Any]:
    """What `fn(*args, **kwargs)` refuses with (its error as an object) or, when it returns a list, that list
    (the problems a check found); an undocumented raise propagates."""
    try:
        result = fn(*args, **kwargs)
    except REFUSALS as error:
        return [error.error if isinstance(error, Stop) else error]
    return list(result) if isinstance(result, list) else []


def started_crates(instance: Any = INSTANCE):
    """A surface over the synthetic pairing with one instance (named `instance`) started by `ana`, in memory."""
    s = surface(kind_installed("crates"), bindings=bindings_for("crates", instance, ana=GRANTS))
    seed = {"entry": "crates", "justification": "j", "seed": "two"}
    assert type(ops.call(s, ANA, instance, "surface.start", seed)).__name__ == "Admitted"
    return s


def call(s, name: Any, arguments: Any = None, *, instance: Any = INSTANCE, claim: Any = ANA):
    """An outcome of the dispatcher and the tool result the MCP adapter serialises from it (not a result that
    echoes a million entries of the caller's data back: that is data, not a text, and a driver keeps many)."""
    outcome = ops.call(s, claim, instance, name, arguments)
    rendered = tools.result(outcome)
    return [outcome, rendered] if rendered.is_error or len(rendered.text) < 10**6 else []


def named_in(value: Any) -> list[Any]:
    """The value where a record's name or a key stands: only a text can (a key is hashable)."""
    return [value] if issubclass(type(value), str) else []


class _Key:
    """A hashable value that is no text; the methods that make a text of it tick the tripwire and raise."""

    __slots__ = ()

    def __hash__(self) -> int:
        return 7

    def __eq__(self, other: object) -> bool:
        return self is other


_ticking(_Key, "__repr__", "__str__", "__format__")


class _Iterates(dict):
    """Arguments that iterate themselves their own way: refused unread, so no method of them may run."""


_ticking(_Iterates, "__iter__", "keys", "items", "copy", "__getitem__", "__len__")
register_hostile("a key that is no text", _Key)
register_hostile("a tuple key holding such a key", lambda: (_Key(),))
register_hostile("a list at the call limit", lambda: [[] for _ in range(99_990)])
register_hostile("a dict at the call limit", lambda: {str(i): [0] for i in range(49_990)})


def _iterating() -> dict:
    held = _Iterates()
    dict.__setitem__(held, "x", 1)
    return held


def keys_in(value: Any) -> list[Any]:
    """The value where a key stands: a text, or one of the two hostile keys that are no text."""
    held = type(value) is tuple and len(value) == 1 and type(value[0]) is _Key
    return [*named_in(value), *([value] if type(value) is _Key or held else [])]


# ---- the dispatcher: the value as a name ----------------------------------------------------------------------

TEXT_SLOTS = (
    ("surface.attributes", "entry"),
    ("surface.describe", "entry"),
    ("surface.start", "entry"),
    ("surface.start", "seed"),
    ("act.weigh", "mode"),
    ("act.weigh", "trial"),
    ("surface.snapshot", "name"),
    ("surface.snapshot-read", "name"),
    ("surface.return", "name"),
    ("surface.migrate-look", "revision"),
    ("surface.migrate", "revision"),
    ("surface.signoff", "action"),
    ("surface.signoff", "trial"),
    ("surface.promote-trial", "action"),
    ("surface.promote", "handle"),
)
"""Each operation's text parameter that a refusal names."""
DATA_SLOTS = (
    ("act.weigh", "params"),
    ("act.weigh", "mode"),
    ("act.weigh", "trial"),
    ("act.load_all", "stamp"),
    ("act.excuse", "words"),
    ("surface.bulk-trial", "candidates"),
    ("surface.bulk-land", "handles"),
    ("surface.bulk-land", "attachments"),
    ("surface.promote-trial", "records"),
    ("surface.promote-trial", "attachments"),
    ("surface.signoff", "attachments"),
    ("surface.signoff", "batch"),
    ("surface.signoff", "params"),
    ("surface.signoff", "trial"),
    ("surface.start", "entry"),
    ("surface.start", "justification"),
    ("surface.snapshot", "name"),
    ("surface.migrate", "revision"),
)
"""Each operation's parameter that takes data (an object, a list, an attachment) or a text given wrongly."""
FILLED = {
    "entry": "crates",
    "justification": "a justification",
    "name": "a-name",
    "revision": "r",
    "mode": "trial",
    "action": "weigh",
    "handle": "h",
    "records": ["r"],
}
PACK = {"crate": {"type": "crate", "status": "open", "weight": 3, "colour": "red"}}


def _slot_calls(s, slots: Iterable[tuple[str, str]], value: Any) -> list[Any]:
    """Each operation of `slots` called with `value` in its slot and the other parameters filled in."""
    by_name = {
        c.name: c for c in (*wiring.specs(), *catalogue.catalogue(kind_installed("crates").pairing))
    }
    out: list[Any] = []
    for operation, slot in slots:
        accepted = {p.name for p in by_name[operation].parameters}
        arguments = {k: v for k, v in FILLED.items() if k != slot and k in accepted}
        out += call(s, operation, {**arguments, slot: value})
    return out


@driver("layer-call-names", values="names")
def layer_call_names(value: Any) -> Iterable[Any]:
    s = started_crates()
    out: list[Any] = []
    out += call(s, value, {})
    out += call(s, value, _iterating())
    out += call(s, "surface.state", {value: 1})
    out += call(s, "act.weigh", {"mode": "trial", value: 1, "params": {}})
    out += call(s, "act.weigh", {"mode": "land", "params": {value: 1}})
    out += call(s, "surface.state", {}, instance=value)
    for claim in (Claim(value, "ana", "ana-client"), Claim(ISSUER, value, "ana-client")):
        out += call(s, "surface.state", {}, claim=claim)
    out += call(s, "surface.state", {}, claim=Claim(ISSUER, "ana", value))
    out += _slot_calls(s, TEXT_SLOTS, value)
    out += call(s, "surface.bulk-land", {"handles": [value]})
    out += call(s, "surface.bulk-trial", {"candidates": [{"action": value}]})
    return out + _ordinary_flow(s, value)


def _ordinary_flow(s, value: Any) -> list[Any]:
    """A trial kept and landed, a set trialled and landed, a snapshot taken, read and returned to, and the reads
    that follow, with the value as a record's name and as the name of the snapshot."""
    pack = {"name": value, **PACK}
    tried = ops.call(s, ANA, INSTANCE, "act.pack", {"mode": "trial", "params": pack})
    out = [tried, tools.result(tried)]
    if getattr(tried, "handle", None) is not None:
        for _ in range(2):
            out += call(s, "act.pack", {"mode": "land", "trial": tried.handle})
    candidates = {"candidates": [{"action": "pack", "params": pack}]}
    trial = ops.call(s, ANA, INSTANCE, "surface.bulk-trial", candidates)
    out += [trial, tools.result(trial)]
    kept = [c.handle for c in getattr(trial, "candidates", ()) if c.handle]
    out += call(s, "surface.bulk-land", {"handles": kept})
    out += call(s, "surface.bulk-land", {"handles": [*kept, value]})
    for justification in (value, "j"):
        out += call(s, "surface.snapshot", {"name": value, "justification": justification})
    out += call(s, "surface.snapshots")
    out += call(s, "surface.snapshot-read", {"name": value})
    out += call(s, "act.pack", {"mode": "land", "params": {**pack, "name": "another"}})
    out += call(s, "surface.return", {"name": value, "justification": "j"})
    for name in ("surface.stale", "surface.deliverable", "surface.flags", "surface.outstanding"):
        out += call(s, name)
    for name in ("surface.export", "surface.product"):
        out += call(s, name)  # no exporter is attached to this surface: the refusal that says so
    for name in ("surface.findings", "surface.trajectory", "surface.state", "read.tally"):
        out += call(s, name)
    return out


@driver("layer-call-data", values="data")
def layer_call_data(value: Any) -> Iterable[Any]:
    s = started_crates()
    out: list[Any] = []
    out += call(
        s, "surface.state", value
    )  # the arguments themselves: a container subclass among them
    out += call(s, value, {})
    out += _slot_calls(s, DATA_SLOTS, value)
    for mode in ("trial", "land"):
        out += call(s, "act.pack", {"mode": mode, "params": {"crate": value}})
        for field in ("weight", "colour", "status", "type"):
            crate = {**PACK["crate"], field: value}
            out += call(s, "act.pack", {"mode": mode, "params": {"name": "c", "crate": crate}})
    for candidate in (
        {"action": "pack", "params": value},
        {"action": "pack", "attachments": value},
        value,
    ):
        out += call(s, "surface.bulk-trial", {"candidates": [candidate]})
    out += call(s, "surface.bulk-trial", {"candidates": value})
    for key in keys_in(value):
        out += call(s, "surface.state", {key: 1})
        out += call(s, "act.weigh", {"mode": "land", "params": {key: 1}})
        out += call(
            s,
            "act.pack",
            {"mode": "trial", "params": {"name": "c", "crate": {**PACK["crate"], key: 1}}},
        )
    return out


# ---- the layer's identity, registry, bundles and settings ----------------------------------------------------


class _Bundle:
    """A bundle (the parts an entry exports) with parts given by name."""

    def __init__(self, **parts: Any) -> None:
        self.__dict__.update(parts)


def _pairing_with(**declared: Any):
    """The synthetic pairing with its first action replaced by one holding the declaration `declared`."""
    installed = kind_installed("crates")
    pairing = installed.pairing
    first = dataclasses.replace(pairing.process.actions[0], **declared)
    process = dataclasses.replace(pairing.process, actions=(first, *pairing.process.actions[1:]))
    return dataclasses.replace(installed, pairing=dataclasses.replace(pairing, process=process))


NOT_PLACED = {
    "a name": "a name is a text or a plain number or bytes: a registry keys its entries by it, so the layer "
    "hashes it, and a hash a value gives itself (a list, a dict or a set has none; an int subclass, a record "
    "or a hostile key has its own) is a method of the value the layer runs by design",
    "a part": "a part of a bundle is read by the layer as what it is declared to be (a mapping of readers or "
    "seeds, a record): a mapping subclass whose items raise, or a record whose attributes raise, is read by "
    "its own methods, which is the reading a declaration is for",
}
"""Where `layer-declared` cannot place a hostile value, each with its reason: there it is given a plain text
instead (the value is given to every other place that shows it)."""


def _is_record(value: Any) -> bool:
    return dataclasses.is_dataclass(type(value))


def _as_name(value: Any) -> Any:
    plain = type(value) in (int, float, bool, bytes, type(None)) or issubclass(type(value), str)
    return value if plain else "x"


def _as_part(value: Any) -> Any:
    own_reading = issubclass(type(value), dict) and type(value) is not dict
    return "x" if own_reading or _is_record(value) else value


@driver("layer-declared", values="data")
def layer_declared(value: Any) -> Iterable[Any]:
    """A pairing's declarations (its name, an action's name, an attachment's name, a part of its bundle);
    where a value cannot be placed (`NOT_PLACED`) a text stands in its place."""
    out: list[Any] = []
    named, part = _as_name(value), _as_part(value)
    parts = ("readers", "seeds", "form", "enforce_deciders", "attributes")
    for bundle in (
        dataclasses.replace(crates_bundle(), name=named),
        _Bundle(name=named),
        *(dataclasses.replace(crates_bundle(), **{p: part}) for p in parts),
    ):
        out.append(installed_of(bundle))
        out += refused(Registry, [bundle, bundle])
        out += refused(as_installed, bundle)
    for declared in ({"name": named}, {"attachments": (Attachment(named, Attribution.OPTIONAL),)}):
        installed = _pairing_with(**declared)
        out += refused(catalogue.problems, installed.pairing)
        out += refused(Registry, [installed])
    registry = Registry([dataclasses.replace(kind_installed("crates"), name=named)])
    out += call(
        surface(kind_installed("crates"), bindings=bindings_for("crates", INSTANCE)),
        "surface.entries",
    )
    for entry in registry.entries():
        out += [entry.outcome, *entry.problems]
    return out + refused(registry.lookup, named) + refused(registry.accepted, named)


@driver("layer-named", values="names")
def layer_named(value: Any) -> Iterable[Any]:
    """A name where the layer's identity, registry references and settings take one."""
    out: list[Any] = []
    entry = Binding(value, "i", "s", "a", "r")
    out += refused(Bindings, [entry, entry])
    bindings = Bindings([Binding(INSTANCE, "i", "s", "a", "r", clients=frozenset({"c"}))])
    for claim in (Claim("i", "s", value), Claim(value, "s", "c"), Claim("i", value, "c"), None):
        out += refused(bindings.bind, claim, value)
        out += refused(bindings.bind, claim, INSTANCE)
    out += refused(bindings.bind, Claim("i", "s", "c", marked=True), INSTANCE)
    for reference in (value, "surface_kit:" + value):
        out += refused(local.read_registry, (reference,))
    out += refused(Registry.load, [value])
    for variable in ("BYOO_SURFACE_FILE_BYTES", "BYOO_SURFACE_GIT_TIMEOUT"):
        out += refused(store_module.limits_from, {variable: value})
    out += refused(store_module.apply_limits, MemoryStore(), {"file_bytes": 1}, "the store")
    return out + refused(
        wiring.joined, (catalogue.Spec(value, "d", (), "r", False, ("generic", value)),), {}
    )


class _NoPast:
    """A store that holds a state's history but not the state at each version."""

    def __init__(self, store: Any) -> None:
        self._store = store

    def __getattr__(self, name: str) -> Any:
        if name == "state_at":
            raise AttributeError(name)
        return getattr(self._store, name)


@driver("layer-memory", values="names")
def layer_memory(value: Any) -> Iterable[Any]:
    """A write on a view the instance moved under, and a store asked about an instance it does not hold."""
    out: list[Any] = []
    s = surface(kind_installed("crates"), bindings=bindings_for("crates", value, ana=GRANTS))
    out += call(s, "surface.start", {"entry": "crates", "justification": "j"}, instance=value)
    view = s.store.open(value)
    other = s.store.open(value)
    for _ in range(2):
        other.copy()
        out += refused(lambda: s.store.open(value + "!").copy())
    for name in ("surface.snapshot", "surface.stale", "surface.snapshots"):
        out += call(
            s,
            name,
            {"name": "n", "justification": "j"} if name.endswith("shot") else {},
            instance=value,
        )
    out += refused(staleness._last_changes, s.session(ANA, value), "v")
    s.store = _NoPast(s.store)
    out += refused(staleness._last_changes, s.session(ANA, value), "v")
    return out + refused(view.copy)

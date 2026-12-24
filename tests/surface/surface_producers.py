"""The surface's text producers in the registry of the bounded-text property test; not a test module.

`byoo.shown_registry` holds every place that builds a text a person reads; this module adds those of
`byoo_surface` (`register_rows`), each with the driver (`surface_layer`, `surface_forms`, `surface_stores`)
that reaches it, and finds the producers in the source (`discover_surface`). The base `discover` finds the
constructors of refusals and raises; the surface also builds texts with `stop(...)`, `SurfaceError(...)`,
`one_line(...)` and its own exceptions, so the finder here names those callees as well."""

from __future__ import annotations

import ast
from pathlib import Path

import byoo_surface
import shown_drivers
import surface_forms  # noqa: F401 (registers its drivers)
import surface_layer  # noqa: F401
import surface_stores  # noqa: F401
from shown_hostile import ODD, register_hostile

from byoo.shown_registry import register_rows

register_hostile("a short odd mixed text", lambda: ODD[:2000], name_like=True)
register_hostile("an odd text", lambda: ODD[:300] + "one", name_like=True)
register_hostile("another odd text", lambda: ODD[:300] + "two", name_like=True)
"""Every awkward character in a text of two thousand, for the runs that cannot afford a million."""

PACKAGE = "byoo_surface"
ROOT = Path(byoo_surface.__file__).resolve().parent
EXTRA_CALLEES = frozenset(
    {
        "stop",
        "Stop",
        "SurfaceError",
        "NotCurrent",
        "one_line",
        "SettingsError",
        "GitFailure",
        "Unbindable",
    }
)
"""What the surface builds a text with besides the base's constructors."""

ROWS = """
export.attach refusal export-build: check
export.build reason export-build: Exporter._build Exporter._put Exporter.build
    Exporter.observer
export.build exception export-build: Exporter.outputs _Held.__enter__
export.build refusal export-build: Exporter.export
export.reading exception export-build: _got take
forms exception codec-write: MarkdownFrontMatter._file MarkdownFrontMatter._front_lines
    MarkdownFrontMatter._kept MarkdownFrontMatter._write RdfTurtle._conflict
    RdfTurtle._grouped RdfTurtle._held RdfTurtle._parse RdfTurtle._write _guard _plain
    _text_bounded _yaml plain
forms exception codec-read: MarkdownFrontMatter._read RdfTurtle._parsed RdfTurtle._seen
    _read_bounded
forms exception forms-settings: resolve
layer.discover exception layer-named: resolve
layer.admission refusal layer-call-names: admit
layer.bulk refusal layer-call-data: _candidates land
layer.bundle refusal layer-declared: as_installed installed_of
layer.catalogue refusal layer-declared: problems
layer.identity exception layer-named: Bindings.__init__
layer.identity refusal layer-named: Bindings.bind
layer.memory exception layer-call-names: MemoryStore._write MemoryStore._write_whole
layer.migrate refusal layer-call-names: _look migrate
layer.operations refusal layer-call-names: _copy_of _kinds _land _need _refuse_many _spec act call read start
layer.operations refusal layer-call-data: _missing
layer.product refusal layer-call-names: _products
layer.promote refusal layer-call-data: land
layer.refusals refusal layer-call-names: stop
layer.registry exception layer-declared: Registry.__init__
layer.registry refusal layer-declared: Registry.accepted Registry.lookup _formed
    _problems
layer.registry exception layer-named: Registry.load
layer.session refusal layer-call-names: Session._request Session.entry Session.request
    Session.settings refuse_kinds
layer.session reason layer-call-names: Surface.after_write
layer.session exception layer-call-data: _Params.__missing__
layer.snapshot exception layer-call-names: _finding
layer.snapshot refusal layer-call-names: _named _pairing_of return_to take
layer.staleness refusal layer-memory: _last_changes
layer.store refusal layer-named: apply_limits limits_from
layer.trials exception layer-call-names: _trial
layer.trials refusal layer-call-names: kept
layer.wiring exception layer-named: joined
stores.git refusal git-store: GitStore._check_identity GitStore._check_tag GitStore._commit
    GitStore.set_limits GitStore.use_forms _after_stop _flooded _hung _locked _made _taken
    _unreadable
stores.git exception git-store: GitStore._move GitStore._pin GitStore._stable_refs
    GitStore.held_lock GitStore.keep_trial GitStore.settings Repository.blobs
    Repository.ensure Repository.listing Repository.raw Repository.run _carriable _grouped
    _limited _lock_under _ref_lock
stores.outside refusal git-store: _entry _found _outside_state reported
    return_to_written
"""
"""Every place of the surface that builds a text, by module (under `byoo_surface.`): the kind of text, the driver
that reaches it and its functions. A new producer in the source that is not here (or in `COVERED_BY_U14B`)
fails `test_surface_bounded.py::test_every_producer_of_the_surface_is_registered`."""

# FW-17 (work-packages/future-work.md): register the eight producers cli.local git_store_adapter, cli.outside
# asked and run, cli.remote Guarded._run, connect and explained, mcp.operator _attached and mcp.sdk http_client
# with the shown-text net, and take them off this list. They are unregistered, not found to produce unbounded text.
COVERED_BY_U14B = """
cli.__main__: <module>
cli.local: build git_store_adapter read_bindings read_registry
cli.main: _guard _json_value _raised _session
cli.outside: asked run
cli.remote: Guarded._run connect explained
mcp.__main__: _bindable _refused _start_failures main store_limits
mcp.lines: _Line.format _shown bounded
mcp.oidc: _fetch_once fetch_json
mcp.operator: _attached _in_empty_folder installed named read_bindings token_hook
mcp.sdk: _Caught.__call__ bindable http_client
mcp.server: Service.__init__ Service._found
mcp.settings: _Parser.error _bind_host _entries _grace _log_detail _no_wildcard
    _port_number _shown_entry _switch _url_host naming resolve
"""
"""The producers of the command line, the service's start, its operator, identity and OIDC paths and its log
lines: they are registered with their drivers by the unit that follows this one, which removes them from here
(the registration test fails for a name here that is not a producer or is already registered)."""


class _Finder(shown_drivers._Finder):
    """The base's finder that also counts a call of any of `EXTRA_CALLEES` as building a text."""

    def visit_Call(self, node: ast.Call) -> None:
        if shown_drivers._callee(node) in EXTRA_CALLEES:
            self.found.add(self._here())
        super().visit_Call(node)


def discover_surface(root: Path = ROOT) -> set[tuple[str, str]]:
    """The `(module, name)` of every function of the surface that builds a text."""
    found: set[tuple[str, str]] = set()
    for path in sorted(root.rglob("*.py")):
        parts = [PACKAGE, *path.relative_to(root).with_suffix("").parts]
        if parts[-1] == "__init__":
            parts.pop()
        finder = _Finder(".".join(parts), shown_drivers.CONSTRUCTORS, True)
        finder.visit(ast.parse(path.read_text(encoding="utf-8")))
        found |= finder.found
    return found


def _table(text: str) -> list[tuple[list[str], list[str]]]:
    """A table of lines `heading words: names`, a line indented by four spaces continuing the one before."""
    out: list[tuple[list[str], list[str]]] = []
    for line in text.strip().splitlines():
        if line.startswith("    "):
            out[-1][1].extend(line.split())
        else:
            heading, _, names = line.partition(":")
            out.append((heading.split(), names.split()))
    return out


def covered_by_next(text: str = COVERED_BY_U14B) -> set[tuple[str, str]]:
    """The producers of `text` (the command line and the service: no other family is left out)."""
    if any(head[0].split(".")[0] not in ("cli", "mcp") for head, _ in _table(text)):
        raise ValueError(
            "only a producer of the cli or the mcp family can be left to the next unit"
        )
    return {(f"{PACKAGE}.{head[0]}", name) for head, names in _table(text) for name in names}


def rows() -> list[tuple[str, str, str, str]]:
    """Each producer as (module, name, kind, driver)."""
    return [
        (f"{PACKAGE}.{module}", name, kind, driver)
        for (module, kind, driver), names in _table(ROWS)
        for name in names
    ]


def register_all() -> None:
    for module in dict.fromkeys(m for m, *_ in rows()):
        register_rows(PACKAGE, module, [(n, k, d) for m, n, k, d in rows() if m == module])


register_all()

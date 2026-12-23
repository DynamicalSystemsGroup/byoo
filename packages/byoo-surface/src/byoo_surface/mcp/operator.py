"""The hosted operator: a service built from its settings alone (design 12.1; the environment reference).

From the checked `settings.Settings`:

- `surface(s)`: the operator's surface reference when given; otherwise the registry of the installed pairings
  (`installed`), the git store at the store root, and the binding file. Locally, with no store root, the store
  is held in memory for the one process. It writes nothing: `prepare(s)` makes the store's root, and the
  entry point calls it only once every setting is checked and the service is built.
- The product: the same `export.attach.attach` the local form calls attaches the exporter, with the product
  folder `BYOO_SURFACE_EXPORT`, else the folder next to the store root; none with no store root in memory.
- `installed(references)`: the registry. Today the installed pairings are `module:attribute` references; this
  is the one place where the registry's own descriptors of installed pairings will be read once the registry
  offers them.
- `read_bindings(path, issuer)`: the binding file, the command line's format with two optional fields for the
  hosted form: `{"bindings": [{"instance", "subject", "actor", "role", "issuer", "clients", "capabilities",
  "test"}]}`. `issuer` defaults to the service's issuer (hosted) or `local` (stdio); `clients` lists the
  clients the subject may use (none listed: any). Roles come from this file only, never from a token.
- `token_hook(s)`: the built-in verifier of the provider's tokens (`oidc.Verifier`, audience the resource
  URL, the key grace the settings give), or the operator's own hook when one is named; either way wrapped by `guarded`, which refuses a claim
  marked as a test identity unless test identities are allowed.
- `startup_lines(s)`: the lines written when the service starts. The last names the instance, the resource,
  the issuer, the bind address and the hosts answered; it never holds a token or a credential, and a URL's
  user and password, if any, are dropped. With test identities allowed it is preceded by a warning line, and
  so it is with a key grace above `settings.KEY_GRACE_WARNING` (3600 s), and with a resource, issuer or key
  set URL on the local machine while the service binds a wider address. The entry point writes each through
  `lines.one_line`.
"""

from __future__ import annotations

import importlib
import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit, urlunsplit

from byoo_surface import forms
from byoo_surface.export import attach
from byoo_surface.layer.discover import EntryNotFound
from byoo_surface.layer.identity import LOCAL, Binding, Bindings
from byoo_surface.layer.memory import MemoryStore
from byoo_surface.layer.refusals import Stop
from byoo_surface.layer.registry import Registry
from byoo_surface.layer.session import Surface
from byoo_surface.layer.store import Store
from byoo_surface.mcp import lines
from byoo_surface.mcp.identity import TokenHook, Verified
from byoo_surface.mcp.oidc import KEY_SET_TTL, Verifier, url_host
from byoo_surface.mcp.settings import (
    BINDINGS_VARIABLE,
    EXPORT_VARIABLE,
    INSTALLED_VARIABLE,
    ISSUER_VARIABLE,
    JWKS_VARIABLE,
    KEY_GRACE_VARIABLE,
    KEY_GRACE_WARNING,
    LOG_DETAIL_VARIABLE,
    RESOURCE_VARIABLE,
    STORE_VARIABLE,
    SURFACE_VARIABLE,
    TOKEN_HOOK_VARIABLE,
    Settings,
    SettingsError,
    naming,
    on_local_machine,
)
from byoo_surface.stores.git import GitStore

TEST_WARNING = (
    "WARNING: test identities are accepted (tokens marked as test identities bind test entries): "
    "a disposable environment only, never a hosted service"
)


def _in_empty_folder(exc: ModuleNotFoundError) -> SettingsError | None:
    """The refusal for a module not found while the working directory is empty, else None.

    A container's working directory holds the operator's module by a mount; a runtime that runs in a virtual
    machine mounts a folder it does not share with the machine as an empty one, and the module is then not
    found. The one line names that likely cause."""
    try:
        empty = not any(Path.cwd().iterdir())
        where = lines.one_line(str(Path.cwd()), 100)
    except OSError:
        return None
    if not empty:
        return None
    return SettingsError(
        f"the working directory {where} is empty, so the module {lines.one_line(str(exc.name), 100)!r} "
        "cannot be found: the container runtime probably does not share the folder mounted there with "
        "its virtual machine (Colima shares only the home directory and /tmp/colima)"
    )


def _imported(module: str) -> Any:
    try:
        return importlib.import_module(module)
    except ModuleNotFoundError as exc:
        if exc.name is not None and module.split(".")[0] == exc.name.split(".")[0]:
            refusal = _in_empty_folder(exc)
            if refusal is not None:
                raise refusal from None
        raise


def named(reference: str) -> Any:
    """The attribute a `module:attribute` reference names (importing the module runs its code)."""
    module, _, attribute = reference.partition(":")
    if not module or not attribute:
        raise SettingsError(
            f"a reference is MODULE:ATTRIBUTE, not {forms.shown(reference, forms.NAME_SHOWN)}"
        )
    return getattr(_imported(module), attribute)


def installed(references: Sequence[str]) -> Registry:
    """The registry of the installed pairings: the extension point for the registry's own descriptors."""
    try:
        return Registry.load(references)
    except ModuleNotFoundError as exc:
        modules = {ref.partition(":")[0].split(".")[0] for ref in references}
        refusal = _in_empty_folder(exc) if (exc.name or "").split(".")[0] in modules else None
        if refusal is None:
            raise SettingsError(
                f"the installed pairings cannot be loaded: {type(exc).__name__}"
            ) from exc
        raise refusal from None
    except EntryNotFound as exc:
        raise SettingsError(str(exc)) from None
    except Exception as exc:
        raise SettingsError(
            f"the installed pairings cannot be loaded: {type(exc).__name__}"
        ) from exc


def read_bindings(path: str | None, issuer: str) -> Bindings:
    """The operator's binding file at `path`, entries under `issuer` unless an entry names its own."""
    if path is None:
        return Bindings(())
    try:
        rows = json.loads(Path(path).read_text())["bindings"]
        return Bindings(
            Binding(
                row["instance"],
                row.get("issuer", issuer),
                row["subject"],
                actor=row["actor"],
                role=row["role"],
                clients=frozenset(row.get("clients") or ()),
                capabilities=(
                    None if row.get("capabilities") is None else frozenset(row["capabilities"])
                ),
                test=bool(row.get("test", False)),
            )
            for row in rows
        )
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise SettingsError(
            f"the binding file cannot be read ({type(exc).__name__}): "
            '{"bindings": [{"instance", "subject", "actor", "role"}, ...]}'
        ) from None


def surface(s: Settings) -> Surface:
    """The service's surface, from the settings alone."""
    if s.surface is not None:
        with naming(SURFACE_VARIABLE):
            got = named(s.surface)
            made = got if isinstance(got, Surface) else got()
        if (
            s.export is not None
        ):  # the operator's own surface has no store root to put a folder next to
            _attached(made, None, s.export)
        return made
    issuer = s.issuer if s.http and s.issuer else LOCAL
    with naming(INSTALLED_VARIABLE):
        registry = installed(s.installed)
    with naming(BINDINGS_VARIABLE):
        bindings = read_bindings(s.bindings, issuer)
    with naming(STORE_VARIABLE):
        if s.store is not None:
            Path(s.store).exists()  # raises on a path the system cannot take (too long, say)
        store: Store = MemoryStore() if s.store is None else GitStore(s.store)
    made = Surface(registry, store, bindings)
    _attached(made, s.store, s.export)
    return made


def _attached(made: Surface, store: str | None, export: str | None) -> None:
    """Attach the exporter, by the function the local form calls (`export.attach`): the product folder is
    `--export`, else next to the store root. It reads each instance through the session of the write that
    asked for a build, so it needs no identity of its own."""
    with naming(EXPORT_VARIABLE):
        try:
            attach.attach(made, store=store, export=export)
        except Stop as stopped:
            raise SettingsError(forms.bounded(stopped.error.found)) from None


def prepare(s: Settings) -> None:
    """Make the store's root, once everything else has been checked and built: a failed start touches
    nothing on disk."""
    if s.surface is None and s.store is not None:
        with naming(STORE_VARIABLE):
            Path(s.store).mkdir(parents=True, exist_ok=True)


def guarded(hook: TokenHook, test_identities: bool) -> TokenHook:
    """`hook`, refusing a claim marked as a test identity unless test identities are allowed."""

    def checked(token: str) -> Verified | None:
        got = hook(token)
        if got is not None and got.claim.marked and not test_identities:
            return None
        return got

    return checked


def token_hook(s: Settings) -> TokenHook:
    """The hosted form's token hook: the operator's own, or the built-in verifier; guarded."""
    if s.token_hook is not None:
        with naming(TOKEN_HOOK_VARIABLE):
            hook = named(s.token_hook)
    elif s.issuer is None or s.resource is None:
        raise SettingsError("the built-in verifier needs the issuer and the resource URL")
    else:
        hook = Verifier(s.issuer, s.resource, s.jwks_url, grace=s.key_grace)
    return guarded(hook, s.test_identities)


def _shown(url: str | None) -> str:
    if url is None:
        return "-"
    parts = urlsplit(url)
    host = url_host(url) or "-"
    if parts.port is not None:
        host = f"{host}:{parts.port}"
    return urlunsplit((parts.scheme, host, parts.path, "", ""))


def address(host: str, port: int) -> str:
    """`host:port` as it is written, an IPv6 host in brackets."""
    return f"[{host}]:{port}" if ":" in host else f"{host}:{port}"


def startup_lines(s: Settings, hosts: Sequence[str]) -> list[str]:
    """The lines written at start: any warnings, then what is served and where; nothing secret."""
    verifier = "operator's token hook" if s.token_hook else "OpenID Connect tokens"
    line = (
        f"byoo-surface: instance {s.instance} at {_shown(s.resource)} on {address(s.host, s.port)}; "
        f"issuer {_shown(s.issuer)} ({verifier}); hosts {', '.join(hosts)}"
    )
    warnings = [TEST_WARNING] if s.test_identities else []
    if s.log_detail == lines.FULL:
        warnings.append(
            f"WARNING: {LOG_DETAIL_VARIABLE}=full: log records show what requests carry (tokens aside), "
            "each one bounded line; for the local machine only"
        )
    if s.http and s.token_hook is None and s.key_grace > KEY_GRACE_WARNING:
        warnings.append(
            f"WARNING: a revoked key stays acceptable for {KEY_SET_TTL + s.key_grace} s while the "
            f"issuer is unreachable ({KEY_GRACE_VARIABLE}={s.key_grace})"
        )
    if s.http and not on_local_machine(s.host):
        near = [
            variable
            for value, variable in (
                (s.resource, RESOURCE_VARIABLE),
                (s.issuer, ISSUER_VARIABLE),
                (s.jwks_url, JWKS_VARIABLE),
            )
            if value and on_local_machine(url_host(value))
        ]
        if near:
            warnings.append(
                f"WARNING: {', '.join(near)} on the local machine while the service binds {s.host}: "
                "a loopback issuer is unreachable from inside a container; container deployments need "
                "a real issuer host"
            )
    return [*warnings, line]

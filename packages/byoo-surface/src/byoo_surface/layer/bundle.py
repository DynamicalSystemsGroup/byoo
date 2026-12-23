"""The bundle-to-installed adapter: an entry's exported bundle turned into the surface's installed pairing.

An entry depends on the base only. It exports a **bundle** of the base's own types, and the registry's
descriptor names that bundle; the surface turns it into `registry.Installed` here, so no entry imports the
surface and the registry imports no surface type. `Bundle` is the bundle's shape, read structurally (any
object with these attributes is one; the entry imports nothing from here):

| part | type | required |
|---|---|---|
| `name` | non-empty text | yes |
| `pairing` | `byoo.assembly.Pairing` | yes |
| `operations` | mapping of action name to the base's `Operation` (a function) | yes |
| `judge` | the base's `Judge` (a function) | yes |
| `versions` | mapping of text to text: the entries' names and versions | yes |
| `guards` | `byoo.process.GuardRegistry` or None | no |
| `enforce_deciders` | bool | no (False) |
| `readers` | mapping of declared reader name to a function of a `TrialCopy` | no |
| `seeds` | mapping of seed name to a function giving a `TrialCopy` | no |
| `attributes` | the when-and-why attributes, as the entry states them | no |
| `marks` | an object with `flag`, `working`, `deliverable`, `grounds` (`registry.Marks`) or None | no |
| `form` | a named form: a mapping with `key` naming one of the surface's codecs (`byoo_surface.forms`) and the settings it takes, or None | no |
| `params` | mapping of action name to a mapping of a member of `params` to `{"required": bool, "description": text}`: the members the action's operation reads, shown by `describe` | no |
| `migrations` | a function from a `TrialCopy` to the revised state (`migrate.Carried`), or None | no |

A bundle has no waiver part: the surface reads the waivers landed through the pairing's waiver route, as the
step reads them (a waiver rule the pairing declares), so a bundle that still carries a `waivers` part other
than None is refused, naming the part.

The named form is resolved to its codec when the registry installs the pairing (`registry`), so an unknown key
refuses the pairing at start with one line naming it.

`installed_of(bundle)` checks every part and returns the installed pairing (`migrate.Revised` when the
bundle carries a migration part), or the surface's error `surface:not-installed` naming the part that is
missing or of the wrong type. It never raises for a malformed bundle.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any, Protocol

from byoo.assembly import Pairing
from byoo.process import GuardRegistry
from byoo.step import Judge, Operation
from byoo_surface import forms
from byoo_surface.forms import is_spec
from byoo_surface.layer.refusals import NOT_INSTALLED, Stop, SurfaceError
from byoo_surface.layer.registry import Installed


class Bundle(Protocol):
    """What an entry exports for an operator to install (see the module note)."""

    name: str
    pairing: Pairing
    operations: Mapping[str, Operation]
    judge: Judge
    versions: Mapping[str, str]


REQUIRED = ("name", "pairing", "operations", "judge", "versions")
"""The parts a bundle must have."""

DEFAULTS: dict[str, Any] = {
    "guards": None,
    "enforce_deciders": False,
    "readers": {},
    "seeds": {},
    "attributes": None,
    "marks": None,
    "form": None,
    "params": {},
    "migrations": None,
}
"""The optional parts, and what a bundle without one has."""


def _functions(value: Any) -> bool:
    return isinstance(value, Mapping) and all(
        isinstance(k, str) and callable(v) for k, v in value.items()
    )


def _params(value: Any) -> bool:
    """A table of the members each action's operation reads: action -> member -> required and described."""
    return isinstance(value, Mapping) and all(
        isinstance(action, str)
        and isinstance(members, Mapping)
        and all(
            isinstance(member, str)
            and isinstance(row, Mapping)
            and isinstance(row.get("required"), bool)
            and isinstance(row.get("description"), str)
            for member, row in members.items()
        )
        for action, members in value.items()
    )


def _with(*names: str) -> Callable[[Any], bool]:
    return lambda value: value is None or all(callable(getattr(value, n, None)) for n in names)


CHECKS: dict[str, tuple[Callable[[Any], bool], str]] = {
    "name": (lambda v: isinstance(v, str) and bool(v), "a non-empty text"),
    "pairing": (lambda v: isinstance(v, Pairing), "the base's `Pairing`"),
    "operations": (_functions, "a mapping of action names to functions"),
    "judge": (callable, "the base's judge, a function"),
    "versions": (
        lambda v: (
            isinstance(v, Mapping)
            and all(isinstance(k, str) and isinstance(x, str) for k, x in v.items())
        ),
        "a mapping of texts to texts",
    ),
    "guards": (lambda v: v is None or isinstance(v, GuardRegistry), "a `GuardRegistry`, or none"),
    "enforce_deciders": (lambda v: isinstance(v, bool), "true or false"),
    "readers": (_functions, "a mapping of reader names to functions"),
    "seeds": (_functions, "a mapping of seed names to functions"),
    "attributes": (lambda v: True, "anything"),
    "marks": (
        _with("flag", "working", "deliverable", "grounds"),
        "an object with `flag`, `working`, `deliverable` and `grounds`, or none",
    ),
    "form": (
        lambda v: v is None or is_spec(v),
        "a named form (a mapping with `key` naming a codec of `byoo_surface.forms`), or none",
    ),
    "params": (
        _params,
        'a mapping of action names to mappings of member names to `{"required": true or false, "description": text}`',
    ),
    "migrations": (lambda v: v is None or callable(v), "a function of a state, or none"),
}
"""Each part's check, and what it requires."""

PARTS = (*REQUIRED, *DEFAULTS)
"""Every part of a bundle, in the installed pairing's order."""

_MISSING = object()


def installed_of(bundle: Any) -> Installed | SurfaceError:
    """The installed pairing `bundle` gives, or `surface:not-installed` naming the part that keeps it."""
    label = getattr(bundle, "name", None)
    where = (
        f"the bundle {forms.shown(label, forms.NAME_SHOWN)}"
        if isinstance(label, str) and label
        else "a bundle"
    )
    retired = getattr(bundle, "waivers", None)
    if retired is not None:
        return SurfaceError(
            NOT_INSTALLED,
            f"a `waivers` part ({type(retired).__name__})"[:300],
            where,
            "no waiver part: the surface reads waivers through the pairing's waiver route "
            "(declare a waiver rule)",
        )
    parts: dict[str, Any] = {}
    for part in PARTS:
        value = getattr(bundle, part, _MISSING)
        if value is _MISSING:
            if part in REQUIRED:
                return SurfaceError(
                    NOT_INSTALLED,
                    f"no `{part}` part",
                    where,
                    f"a bundle with every required part: {', '.join(REQUIRED)}",
                )
            value = DEFAULTS[part]
        check, required = CHECKS[part]
        if not check(value):
            return SurfaceError(
                NOT_INSTALLED,
                f"the `{part}` part is {type(value).__name__} {forms.bounded(repr(value), 300)}",
                where,
                f"`{part}`: {required}",
            )
        parts[part] = value
    migrations = parts.pop("migrations")
    if migrations is None:
        return Installed(**parts)
    from byoo_surface.layer.migrate import Revised  # the revision form, which imports the session

    return Revised(**parts, migrations=migrations)


def as_installed(given: Any) -> Installed:
    """`given` when it is an installed pairing, else the installed pairing its bundle gives; a malformed
    bundle stops with the surface's error."""
    if isinstance(given, Installed):
        return given
    got = installed_of(given)
    if isinstance(got, SurfaceError):
        raise Stop(got)
    return got


__all__ = ["CHECKS", "DEFAULTS", "PARTS", "REQUIRED", "Bundle", "as_installed", "installed_of"]

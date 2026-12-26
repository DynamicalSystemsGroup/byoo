"""The catalogue: the operations offered for one pairing, derived from its declarations (R-5, R-6).

One list of operation specifications, which every adapter renders and nothing else:

- one operation per declared action (`ProcessOntology.actions`), in declaration order, named `act.<action>`;
  its parameters are `mode` (trial or land), `trial` (the handle of a trial, for a second act), `params` (the
  object the step hands to the action's operation) and one parameter per declared attachment, required or
  optional as the declaration says;
- one read operation per reader the pairing declares (`Pairing.readers`, PC-11), named `read.<reader>`;
- the generic operations, the same for every pairing, named `surface.<name>`: the core's (`GENERIC_SPECS`)
  and every other module's, joined in `wiring`.

A declared name becomes an operation name by keeping letters, digits, `_` and `-` and joining the rest with
`_`; the specification keeps the declared name, which is what the call carries to the base. The schema
describes and never gates what a value is: no parameter carries a set of allowed values, so a value the
pairing did not declare still reaches the base and comes back as the base's refusal. Only the kind of an
argument is checked before the call (a text, a handle, an object or a list, and the kind of the items of a
list: `operations.ITEMS`), so a mapping where a text is named is refused naming the argument, never raised inside
the layer. An attachment's requirement is described, never enforced before the base, which checks attachments
when an action lands (and lists the missing ones at a trial). No operation is hidden, reordered or offered by
role, and the catalogue reads the declarations only, never the state.

`problems(pairing)` lists what keeps a pairing from being offered at all, as surface errors: a declared action
whose name starts with `@` (the admissions' mark), a declared name that forms no operation name, two
declared names that form the same one, and a declared attachment whose name is reserved (`RESERVED`): one of
the layer's own arguments of an action's operation (`LAYER_ARGUMENTS`, read from the specification this
module builds) or a name the adapters reserve (`ADAPTER_RESERVED`), compared with `_` and `-` read alike
and letter case ignored.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass, replace
from typing import Any

from byoo.assembly import Pairing
from byoo.process import Action, Attribution
from byoo_surface import forms
from byoo_surface.layer.refusals import NOT_INSTALLED, SurfaceError

ACT = "act."
READ = "read."
GENERIC = "surface."
ADMISSION_MARK = "@"
ATTACHMENT = "attachment"
TEXT = "text"
HANDLE = "handle"
OBJECT = "object"
LIST = "list"


@dataclass(frozen=True)
class Parameter:
    """One parameter of an operation: its name, the kind of value, whether it is required, and what it is."""

    name: str
    kind: str
    required: bool
    description: str


@dataclass(frozen=True)
class Spec:
    """One operation: its name, description, parameters, what it returns, whether it may change state, and
    its source: (`action`, declared name), (`reader`, declared name) or (`generic`, name)."""

    name: str
    description: str
    parameters: tuple[Parameter, ...]
    returns: str
    changes_state: bool
    source: tuple[str, str]


def _p(name: str, kind: str, required: bool, description: str) -> Parameter:
    return Parameter(name, kind, required, description)


ENTRY = _p("entry", "text", True, "the name of an installed pairing")

GENERIC_SPECS = (
    Spec(
        GENERIC + "entries",
        "The installed pairings, each accepted by assembly or refused with every reason, unchanged.",
        (),
        "each pairing's name, versions, whether it is accepted, and the reasons",
        False,
        ("generic", "entries"),
    ),
    Spec(
        GENERIC + "attributes",
        "An installed pairing's when-and-why attributes, as the pairing states them.",
        (ENTRY,),
        "the attributes, unchanged",
        False,
        ("generic", "attributes"),
    ),
    Spec(
        GENERIC + "describe",
        "Every operation offered for an installed pairing, with its parameters and returns.",
        (ENTRY,),
        "the operations, and the pairing's attributes",
        False,
        ("generic", "describe"),
    ),
    Spec(
        GENERIC + "start",
        "Start this instance from an installed pairing: its first state is admitted only if it is in X "
        "(MX-8), and the start is recorded in the trajectory.",
        (
            ENTRY,
            _p("justification", "text", True, "the words recorded with the start"),
            _p("seed", "text", False, "the name of a seed the installed pairing supplies"),
        ),
        "the admission, or the refusal",
        True,
        ("generic", "start"),
    ),
    Spec(
        GENERIC + "state",
        "The state: the stage, the records, the version and the digest.",
        (),
        "the state at one version",
        False,
        ("generic", "state"),
    ),
    Spec(
        GENERIC + "findings",
        "The findings of the state, by tier, each marked waived or not.",
        (),
        "the findings at one version",
        False,
        ("generic", "findings"),
    ),
    Spec(
        GENERIC + "outstanding",
        "What is outstanding: the findings not waived, and the trials not landed.",
        (),
        "the findings and the trials, each trial marked stale when the state moved since",
        False,
        ("generic", "outstanding"),
    ),
    Spec(
        GENERIC + "trajectory",
        "The trajectory in order, landings and admissions alike, with the process records they carried.",
        (),
        "the entries, with actor, role and time; and process_records, in landing order, each with entry, the "
        "position (counted from 0) in the entries of the landing or admission that carried it",
        False,
        ("generic", "trajectory"),
    ),
    Spec(
        GENERIC + "pairing-version",
        "The pairing and pairing version the instance was made under, and the ones it has.",
        (),
        "the entry and the two versions",
        False,
        ("generic", "pairing-version"),
    ),
    Spec(
        GENERIC + "whoami",
        "The identity this call is bound to: actor, role, and whether it is a test identity.",
        (),
        "the bound identity",
        False,
        ("generic", "whoami"),
    ),
)
"""The core's generic operations, the same for every pairing; `wiring.SPECS` joins every module's."""


def operation_name(declared: str) -> str:
    """The operation name a declared name forms (empty when it forms none)."""
    return re.sub(r"[^A-Za-z0-9_-]+", "_", declared).strip("_")


def _flag(value: bool) -> str:
    return "yes" if value else "no"


def _own_parameters() -> list[Parameter]:
    """The layer's own arguments of an action's operation, beside its declared attachments."""
    return [
        _p("mode", "text", True, "`trial` runs the action without applying it; `land` applies it"),
        _p("trial", "handle", False, "the handle of a trial, when this landing is its second act"),
        _p("params", "object", False, "the parameters handed to the action's operation, as given"),
    ]


LAYER_ARGUMENTS = frozenset(p.name for p in _own_parameters())
"""The layer's own argument names of an action's operation."""

ADAPTER_RESERVED = ("help", "json", "arguments-json", "argument")
"""The names the adapters reserve: names a command line takes for itself, which no declared attachment may
take. The command-line and MCP adapters import this tuple rather than keeping a copy."""

RESERVED = LAYER_ARGUMENTS | frozenset(ADAPTER_RESERVED)
"""Every name a declared attachment may not take."""


def _spelt(name: str) -> str:
    return name.lower().replace("_", "-")


def _members(keys: Mapping[str, Mapping[str, Any]]) -> str:
    """The members of `params` an action's operation reads, as one sentence: required first, then optional."""
    ordered = sorted(keys.items(), key=lambda kv: not kv[1]["required"])
    held = "; ".join(
        f"`{name}` ({'required' if row['required'] else 'optional'}): {row['description']}"
        for name, row in ordered
    )
    return f". It reads these members: {held}."


def _action_spec(a: Action, keys: Mapping[str, Mapping[str, Any]] | None = None) -> Spec:
    lines = [
        f"Declared action `{a.name}`.",
        f"Effect: {a.effect.value}.",
        f"Record types it may write: {', '.join(a.writes) or 'none'}.",
        f"Carries its actor: {a.attribution.value}.",
        f"Supports a trial: {_flag(a.supports_trial)}; a trial by default: {_flag(a.trial_default)}.",
    ]
    params = _own_parameters()
    if keys:  # the entry states the members its operation reads: they describe `params`
        params = [
            replace(p, description=p.description + _members(keys)) if p.name == "params" else p
            for p in params
        ]
    for at in a.attachments:
        params.append(
            _p(
                at.name,
                ATTACHMENT,
                at.requirement is Attribution.REQUIRED,
                f"declared attachment `{at.name}`: requirement {at.requirement.value}; "
                f"lands: {_flag(at.lands)}; attests: {_flag(at.attests)}; "
                f"a person role only: {_flag(at.person_only)}",
            )
        )
    return Spec(
        ACT + operation_name(a.name),
        " ".join(lines),
        tuple(params),
        "with `trial`: the trial and its handle; with `land`: the landing; or the base's refusal",
        True,
        ("action", a.name),
    )


def _reader_spec(name: str) -> Spec:
    return Spec(
        READ + operation_name(name),
        f"Declared reader `{name}`, run over the state at one version.",
        (),
        "the reader's answer",
        False,
        ("reader", name),
    )


def catalogue(
    pairing: Pairing, params: Mapping[str, Mapping[str, Mapping[str, Any]]] | None = None
) -> tuple[Spec, ...]:
    """The operations offered for `pairing`: its actions, its readers, then every generic operation (the
    core's and the other modules', joined in `wiring`). `params` is the installed pairing's table of the
    members of `params` each action's operation reads; it describes `params` and gates nothing."""
    table = params or {}
    from byoo_surface.layer import (
        wiring,  # joined after every module that states operations is loaded
    )

    return (
        *(_action_spec(a, table.get(a.name)) for a in pairing.process.actions),
        *(_reader_spec(r) for r in pairing.readers),
        *wiring.specs(),
    )


def problems(pairing: Pairing) -> tuple[SurfaceError, ...]:
    """What keeps `pairing` from being offered by the surface (empty when nothing does)."""
    out: list[SurfaceError] = []
    seen: dict[str, str] = {}
    declared = [(ACT, a.name) for a in pairing.process.actions]
    declared += [(READ, r) for r in pairing.readers]
    for prefix, name in declared:
        where = f"declared name {forms.shown(name, forms.NAME_SHOWN)}"
        if not issubclass(type(name), str):
            out.append(
                SurfaceError(
                    NOT_INSTALLED,
                    f"a declared name that is {type(name).__name__}, not a text",
                    where,
                    "a declared name that is a text",
                )
            )
            continue
        if prefix == ACT and name.startswith(ADMISSION_MARK):
            out.append(
                SurfaceError(
                    NOT_INSTALLED,
                    f"a declared action named {forms.shown(name, forms.NAME_SHOWN)}",
                    where,
                    f"no declared action whose name starts with `{ADMISSION_MARK}`, the mark of an "
                    "admission",
                )
            )
            continue
        formed = operation_name(name)
        if not formed:
            out.append(
                SurfaceError(
                    NOT_INSTALLED,
                    f"{forms.shown(name, forms.NAME_SHOWN)} forms no operation name",
                    where,
                    "a name holding at least one letter, digit, `_` or `-`",
                )
            )
            continue
        full = prefix + formed
        if full in seen:
            out.append(
                SurfaceError(
                    NOT_INSTALLED,
                    f"{forms.shown(name, forms.NAME_SHOWN)} and {forms.shown(seen[full], forms.NAME_SHOWN)} both form the operation name {forms.shown(full, forms.NAME_SHOWN)}",
                    where,
                    "declared names that form distinct operation names",
                )
            )
            continue
        seen[full] = name
    reserved = {_spelt(r): r for r in RESERVED}
    for a in pairing.process.actions:
        for at in a.attachments:
            if not issubclass(type(at.name), str):
                out.append(
                    SurfaceError(
                        NOT_INSTALLED,
                        f"an attachment name that is {type(at.name).__name__}, not a text",
                        f"declared attachment of action {forms.shown(a.name, forms.NAME_SHOWN)}",
                        "an attachment name that is a text",
                    )
                )
                continue
            if _spelt(at.name) in reserved:
                out.append(
                    SurfaceError(
                        NOT_INSTALLED,
                        f"{forms.shown(at.name, forms.NAME_SHOWN)} is a name the surface reserves "
                        f"(as {forms.shown(reserved[_spelt(at.name)], forms.NAME_SHOWN)})",
                        f"declared attachment {forms.shown(at.name, forms.NAME_SHOWN)} of action {forms.shown(a.name, forms.NAME_SHOWN)}",
                        "an attachment name none of the surface's reserved names takes: "
                        + ", ".join(sorted(RESERVED)),
                    )
                )
    return tuple(out)

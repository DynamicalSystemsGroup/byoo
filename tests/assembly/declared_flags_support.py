"""The matrix of the declared-flags-and-texts test: the flags, the labels and the texts a declaration holds, found by
introspection, the place of each in the full pairing, and the values that are not exactly a `bool` or a `str`, put at
each place in turn.

A flag is a field annotated `bool`; a label is the name or the version an ontology states about itself; a text is a
reason, an answer or a statement in words. The classification of every `bool` or `str` field of every declaration is
the table `FIELDS`, checked against the dataclasses themselves by the test (a field the base gains is a failure
there until it is classified). The module is imported by the test and by the child process that runs a group of
cases (`python -c`, killed on a time limit), so that a case that hangs or grows is a failure and never a hang.
"""

from __future__ import annotations

import dataclasses
import importlib
import json
import pkgutil
import subprocess
import sys
import types
import typing
from dataclasses import dataclass
from pathlib import Path

import declaration_entries_support as des
import declared_kinds_support as dks
import support.hostile

from byoo.assembly.kinds import CHECK1
from byoo.assembly.reason import reason
from byoo.process import ProcessOntology, Role, RoleKind
from byoo.process.kinds import Names

HERE = Path(__file__).resolve().parent
LIMIT_S = 10
CALLS = dks.CALLS
Probe = dks.Probe


# ---- the dataclasses of the base, and what the base does with each: found by introspection

DECLARATIONS = frozenset(
    f"byoo.{m}"
    for m in (
        "assembly.domain.Completeness",
        "assembly.domain.Constraint",
        "assembly.domain.DomainDeclaration",
        "assembly.domain.EdgeDecl",
        "assembly.domain.FieldDecl",
        "assembly.domain.TypeDecl",
        "assembly.pair.Ask",
        "assembly.pair.GuardDecl",
        "assembly.pair.NameMap",
        "assembly.pair.PairDeclaration",
        "assembly.tiers.TierDecl",
        "assembly.tiers.TierDeclaration",
        "coupling.declaration.Coupling",
        "coupling.declaration.Rung",
        "process.ontology.Action",
        "process.ontology.AdmissibilityEntry",
        "process.ontology.Attachment",
        "process.ontology.Attribute",
        "process.ontology.Citation",
        "process.ontology.Exemption",
        "process.ontology.PermissionRule",
        "process.ontology.ProcessOntology",
        "process.ontology.Role",
        "process.ontology.StatusChange",
        "process.ontology.StatusScheme",
        "process.ontology.Transition",
        "tiers.waiver.WaiverRule",
    )
)
"""The dataclasses a pairing's author declares (the ones `full()` holds)."""
RUNTIME = frozenset(
    f"byoo.{m}"
    for m in (
        # what the base builds from accepted declarations, or reports: not read from an author's pairing
        "assembly.domain.RecordedException",
        "coupling.declaration.Facts",
        "coupling.declaration.OwnConstraint",
        "coupling.declaration.Reason",
        "coupling.declaration.StatusSet",
        "coupling.declaration.TierSet",
        "coupling.evaluate.Finding",
        "coupling.evaluate.Graded",
        "domain.loader.Domain",
        "domain.loader.EdgeTypeDecl",
        "domain.loader.FieldDecl",
        "domain.loader.RecordTypeDecl",
        "domain.region.CheckedRegion",
        "domain.registry.Finding",
        "domain.registry.Record",
        "domain.registry.Refusal",
        "domain.registry.Registry",
        "domain.registry.Rule",
        "process.admissibility.Admission",
        "process.assembly.Rejection",
        "process.permission.Permitted",
        "process.port.InMemoryPort",
        "process.refusal.Refusal",
        "process.stage.Moved",
        "process.stage.ResolvedMove",
        "process.status.StatusAllowed",
        "tiers.tierset.Tier",
        "tiers.tierset.TierSet",
        "tiers.waiver.Finding",
        "tiers.waiver.Reported",
        "tiers.waiver.Waiver",
    )
)
"""The dataclasses the base builds or returns (a result, a runtime tier, what a loader reads from the domain's own
file): their flags are results, not declarations."""

# the fields of the declarations that are names (judged by the declared-name rule already), by class: the rest of a
# class's `bool` and `str` fields are the flags, the labels and the texts of `FIELDS`
NAMES = {
    "assembly.domain.Completeness": "id family tier",
    "assembly.domain.Constraint": "id kind tier sense",
    "assembly.domain.EdgeDecl": "key opposes",
    "assembly.domain.FieldDecl": "key kind value_set target role cardinality",
    "assembly.domain.TypeDecl": "key initial_status",
    "assembly.pair.Ask": "question check status status_type",
    "assembly.pair.GuardDecl": "name kind",
    "assembly.tiers.TierDecl": "name",
    "coupling.declaration.Coupling": "id kind constraint status_type direction threshold tier",
    "coupling.declaration.Rung": "status tier",
    "process.ontology.Action": "name",
    "process.ontology.AdmissibilityEntry": "action stage status",
    "process.ontology.Attachment": "name",
    "process.ontology.Attribute": "key",
    "process.ontology.Citation": "kind",
    "process.ontology.Exemption": "action status",
    "process.ontology.PermissionRule": "role action status stage from_status",
    "process.ontology.ProcessOntology": "unrecorded",
    "process.ontology.Role": "name",
    "process.ontology.StatusChange": "id from_ to decider guard",
    "process.ontology.StatusScheme": "initial declared_least status_field",
    "process.ontology.Transition": "id from_ to decider predicate guard",
    "tiers.waiver.WaiverRule": "tier action justification expiry constraint record",
}


@dataclass(frozen=True)
class At:
    """A flag, a label or a text of the full pairing: `field` is `Class.field`, `role` says what it is (`flag`,
    `flag-unsaid` for a flag whose none is the declaration's way of not saying, which a check of its own refuses,
    `label`, `text`, `text-opt` for a text that may be none), `path` is the place, `rr` the row of the contract the
    reason is of, `decl` and `what` the words the reason names the place by."""

    field: str
    role: str
    path: str
    rr: str
    decl: str
    what: str
    group: str
    points: tuple[str, ...]

    @property
    def optional(self) -> bool:
        return self.role in ("label", "text-opt")

    @property
    def is_flag(self) -> bool:
        return self.role.startswith("flag")


def _at(field, role, path, rr, decl, what, points=None):
    group = path.split(".")[0]
    default = {
        "process": des._PROCESS,
        "tiers": des._TIERS,
        "domain": des._DOMAIN,
        "pair": des._PAIR,
    }
    return At(field, role, path, rr, decl, what, group, points or default[group])


_O = "assembly.domain."
_P = "process.ontology."
FIELDS: tuple[At, ...] = (
    # flags
    _at(
        f"{_P}Action.supports_trial",
        "flag",
        "process.actions[0].supports_trial",
        "RR-23",
        "action a1",
        "supports trial",
    ),
    _at(
        f"{_P}Action.trial_default",
        "flag",
        "process.actions[0].trial_default",
        "RR-23",
        "action a1",
        "trial default",
    ),
    _at(
        f"{_P}Attachment.lands",
        "flag",
        "process.actions[0].attachments[0].lands",
        "RR-76",
        "action a1",
        "attachment 0, lands",
    ),
    _at(
        f"{_P}Attachment.person_only",
        "flag",
        "process.actions[0].attachments[0].person_only",
        "RR-76",
        "action a1",
        "attachment 0, person only",
    ),
    _at(
        f"{_P}Attachment.attests",
        "flag",
        "process.actions[0].attachments[0].attests",
        "RR-77",
        "action a1",
        "attachment 0, attests",
    ),
    _at(
        f"{_P}AdmissibilityEntry.admit",
        "flag",
        "process.admissibility[0].admit",
        "RR-18",
        "admissibility entry 0",
        "admit",
    ),
    _at(
        f"{_P}PermissionRule.allow",
        "flag",
        "process.permissions[0].allow",
        "RR-24",
        "permission rule 0",
        "allow",
    ),
    _at(
        f"{_P}Attribute.silent",
        "flag",
        "process.attributes[0].silent",
        "RR-80",
        "attribute who-acts",
        "silent",
    ),
    _at(
        "assembly.tiers.TierDecl.blocks",
        "flag-unsaid",
        "tiers.tiers[0].blocks",
        "RR-28",
        "tier t1",
        "blocks",
    ),
    _at(
        "assembly.tiers.TierDecl.waivable",
        "flag-unsaid",
        "tiers.tiers[1].waivable",
        "RR-28",
        "tier t2",
        "waivable",
    ),
    _at(
        "assembly.tiers.TierDecl.advisory",
        "flag-unsaid",
        "tiers.tiers[2].advisory",
        "RR-28",
        "tier t3",
        "advisory",
    ),
    _at(
        f"{_O}TypeDecl.shareable",
        "flag",
        "domain.types[0].shareable",
        "RR-40",
        "type T1",
        "shareable",
    ),
    _at(
        f"{_O}TypeDecl.status_bearing",
        "flag",
        "domain.types[0].status_bearing",
        "RR-47",
        "type T1",
        "status bearing",
    ),
    _at(
        "assembly.pair.GuardDecl.writes",
        "flag",
        "pair.guards[0].writes",
        "RR-52",
        "guard g1",
        "writes",
    ),
    # labels
    _at(f"{_P}ProcessOntology.name", "label", "process.name", "RR-74", "process ontology", "name"),
    _at(
        f"{_P}ProcessOntology.version",
        "label",
        "process.version",
        "RR-74",
        "process ontology",
        "version",
    ),
    _at(f"{_O}DomainDeclaration.name", "label", "domain.name", "RR-29", "domain ontology", "name"),
    _at(
        f"{_O}DomainDeclaration.version",
        "label",
        "domain.version",
        "RR-29",
        "domain ontology",
        "version",
    ),
    # texts
    _at(
        f"{_P}AdmissibilityEntry.reason",
        "text",
        "process.admissibility[0].reason",
        "RR-18",
        "admissibility entry 0",
        "reason",
    ),
    _at(
        f"{_P}Exemption.reason",
        "text",
        "process.exemptions[0].reason",
        "RR-21",
        "exemption 0",
        "reason",
    ),
    _at(
        f"{_P}PermissionRule.reason",
        "text",
        "process.permissions[0].reason",
        "RR-24",
        "permission rule 0",
        "reason",
    ),
    _at(
        f"{_P}PermissionRule.remedy",
        "text",
        "process.permissions[0].remedy",
        "RR-24",
        "permission rule 0",
        "remedy",
    ),
    _at(
        f"{_P}Attribute.answer",
        "text",
        "process.attributes[0].answer",
        "RR-80",
        "attribute who-acts",
        "answer",
    ),
    _at(
        f"{_P}Attribute.reason",
        "text",
        "process.attributes[0].reason",
        "RR-80",
        "attribute who-acts",
        "reason",
    ),
    _at(
        f"{_O}TypeDecl.identity",
        "text-opt",
        "domain.types[0].identity",
        "RR-30",
        "type T1",
        "identity statement",
    ),
    _at(
        f"{_O}Constraint.reason",
        "text-opt",
        "domain.constraints[3].reason",
        "RR-41",
        "constraint c4",
        "reason",
    ),
    _at(
        "coupling.declaration.Coupling.reason",
        "text-opt",
        "pair.couplings[0].reason",
        "RR-63",
        "coupling k1",
        "reason",
        des._COUPLING,
    ),
)
"""The flags, the labels and the texts that are fields of a declaration."""

# the mappings whose values are texts (a template, a guidance text, the reason of a declared exception)
VALUES: tuple[At, ...] = (
    _at(
        "domain.templates",
        "text",
        "domain.templates{T1}",
        "RR-32",
        "domain ontology",
        "template T1",
    ),
    _at(
        "domain.guidance",
        "text",
        "domain.guidance{T2}",
        "RR-32",
        "domain ontology",
        "guidance text T2",
    ),
    _at(
        "domain.exceptions",
        "text",
        "domain.exceptions{written-form}",
        "RR-41",
        "domain ontology",
        "exception written-form, reason",
    ),
)
"""The values of the mappings of a domain declaration that are texts."""


# ---- the introspection


def introspect() -> tuple[set[str], set[str]]:
    """(the qualified names of every dataclass of `byoo.{process,tiers,domain,assembly,coupling}`; the qualified
    names `Class.field` of every field of a declaration whose annotation is `bool` or `str` (alone, or in a union
    with none or another kind))."""
    classes: set[str] = set()
    fields: set[str] = set()
    for pkg in ("process", "tiers", "domain", "assembly", "coupling"):
        top = importlib.import_module(f"byoo.{pkg}")
        for info in pkgutil.walk_packages(top.__path__, f"byoo.{pkg}."):
            mod = importlib.import_module(info.name)
            for cls in vars(mod).values():
                if not (isinstance(cls, type) and dataclasses.is_dataclass(cls)):
                    continue
                if cls.__module__ != mod.__name__:
                    continue
                name = f"{cls.__module__}.{cls.__qualname__}"
                classes.add(name)
                hints = typing.get_type_hints(cls)
                for f in dataclasses.fields(cls):
                    hint = hints[f.name]
                    union = typing.get_origin(hint) in (typing.Union, types.UnionType)
                    held = typing.get_args(hint) if union else (hint,)
                    if bool in held or str in held:
                        fields.add(f"{name}.{f.name}")
    return classes, fields


def classified() -> set[str]:
    """Every `Class.field` the table accounts for: a name, a flag, a label or a text, of a declaration."""
    out = {f"byoo.{a.field}" for a in FIELDS}
    for cls, names in NAMES.items():
        out |= {f"byoo.{cls}.{n}" for n in names.split()}
    return out


# ---- the values that are not exactly a bool: the catalogue's (`support.hostile`), and the ids it leaves to this file


LOCAL = {
    "a list": lambda r: [1],
    "a dict": lambda r: {"a": 1},
    "bytes": lambda r: b"x",
    "a probe": lambda r: Probe(),
}
FLAG_KINDS = {
    k: LOCAL.get(k) or support.hostile.IMPOSTORS[k]
    for k in (
        "the text false",
        "the text true",
        "the empty text",
        "int 0",
        "int 1",
        "float 1.0",
        "none",
        "an empty list",
        "a list",
        "a dict",
        "bytes",
        "an int subclass",
        "a probe",
        "an object whose truth raises",
        "a subclass of str whose methods raise",
    )
}
KEPT_FLAG = "an int subclass"
"""The one kind each flag takes (and `dks.KEPT` each label and text); every kind runs once at the reader of `Names`
itself (`run_readers`). A place a check of its own reads (`reader` is empty) takes them all."""
BOOLS = (True, False)


def values_for(at: At) -> dict[str, object]:
    """The values to put at a place, each built fresh (so that the record of the methods that ran is its own)."""
    if at.is_flag:
        kinds = FLAG_KINDS
        skip = {"none"} if at.role == "flag-unsaid" else set()
        return {k: make("false") for k, make in kinds.items() if k not in skip}
    skip = {"none"} if at.optional else set()
    return {k: make("x") for k, (make, _) in dks.KINDS.items() if k not in skip}


def reader(at: At) -> str:
    """The reader of `Names` that judges the kind at `at`; empty for a coupling's text, which `coupling_kinds`
    judges (src/byoo/coupling/validate.py:24)."""
    if at.path.startswith("pair.couplings"):
        return ""
    return "flag" if at.is_flag else "text"


def all_cases(whole: bool = True) -> list[tuple[At, str]]:
    """Each place with each value it takes; not `whole`, the one that runs at the place (`KEPT_FLAG`)."""
    out = []
    for at in (*FIELDS, *VALUES):
        kept = KEPT_FLAG if at.is_flag else dks.KEPT
        out += [(at, k) for k in values_for(at) if whole or k == kept or not reader(at)]
    return out


def run_case(at: At, kind: str, followed: bool = True) -> dict[str, dict]:
    value = values_for(at)[kind]
    return des.observe(des.with_value(at.path, value), at.points, value if followed else dks.UNSEEN)


def run_group(group: str, whole: bool = False) -> dict[str, dict]:
    return {
        f"{at.path}|{kind}": run_case(at, kind, not whole)
        for at, kind in all_cases(whole)
        if at.group == group
    }


# ---- the readers of `Names`, each given every kind its places took


def reader_values(name: str) -> dict[str, object]:
    """The kinds the places a reader of `Names` judges took, each built fresh: they all run at the reader."""
    if name in ("name", "text", "closed"):
        out = {k: make("R1") for k, (make, _) in dks.KINDS.items()}
        if name == "name":  # a type's initial status took it too
            out["a subclass of str whose methods raise"] = support.hostile.IMPOSTORS[
                "a subclass of str whose methods raise"
            ]("R1")
        return out
    if name == "flag":
        return {k: make("false") for k, make in FLAG_KINDS.items()}
    if name in ("single", "entries"):
        full = dks.full()
        return des.hostile(full.process if name == "single" else full.process.roles[0])
    held = {k: Probe() if k == "a probe" else v for k, v in dks.NOT_COLLECTIONS.items()}
    if name == "mapping":
        return held
    held |= {k: v for k, v in des.NOT_COLLECTIONS.items() if k not in held}
    if name == "pair":  # a pair that is no collection
        return {k: held[k] for k in ("an int", "a text", "none", "a set", "bytes")}
    return held | {k: make({5, "x"}) for k, make in des.SETS.items()}


_READ = {
    "name": lambda w, v: w.name("RR-1", "role", "name", v),
    "text": lambda w, v: w.text("RR-80", "attribute who-acts", "reason", v),
    "closed": lambda w, v: w.closed("RR-1", "role", "kind", v, RoleKind),
    "flag": lambda w, v: w.flag("RR-23", "action a1", "supports trial", v),
    "single": lambda w, v: w.single("RR-74", "process ontology", v, ProcessOntology),
    "entries": lambda w, v: w.entries("RR-1", "process ontology", "roles", (v,), Role),
    "items": lambda w, v: w.items("RR-1", "process ontology", "roles", v),
    "mapping": lambda w, v: w.mapping("RR-31", "domain ontology", "value sets", v),
    "pair": lambda w, v: w.pair("RR-44", "constraint c1", "field 0", v, ("type", "field")),
}
READERS = tuple(_READ)
REFUSAL = {
    "name": "which is not exactly a str",
    "text": "which is not exactly a str",
    "closed": "which is not exactly a str (nor a member of RoleKind)",
    "flag": "which is not exactly a bool",
    "single": "which is not a process ontology",
    "entries": "which is not a role",
    "items": "which is not a tuple or a list",
    "mapping": "which is not a mapping",
    "pair": "which is not a tuple or a list",
}
"""What the reason of each reader says of a value that is not of its kind."""


def run_readers(name: str) -> dict[str, dict]:
    """What the reader `name` of `Names` did with each kind: what it raised, whether it refused the value, its
    reasons, and the methods of the value that ran."""
    out = {}
    for kind, value in reader_values(name).items():
        del CALLS[:]
        w = Names(CHECK1, reason)
        raised, gave = None, True
        try:
            gave = _READ[name](w, value)
        except Exception as err:  # noqa: BLE001 (the test says what was raised)
            raised = f"{type(err).__name__}: {str(err)[:200]}"
        out[kind] = {
            "raised": raised,
            "refused": gave is None or gave is False or (type(gave) is list and not gave),
            "reasons": [[r.id, r.found, r.where, r.required] for r in w.out],
            "calls": list(CALLS),
        }
    return out


def run_accepted(group: str) -> dict[str, dict]:
    """What each entry point did with the place holding a value that is right: a flag as true and as false, a text
    of a million characters, a text that is empty, a label that is none."""
    out: dict[str, dict] = {}
    for at in (*FIELDS, *VALUES):
        if at.group != group:
            continue
        right = (True, False) if at.is_flag else ("x" * 10**6, "")
        if at.optional:
            right = (*right, None)
        for i, value in enumerate(right):
            out[f"{at.path}|right {i}"] = des.observe(des.with_value(at.path, value), at.points)
    return out


GROUPS = ("process", "tiers", "domain", "pair")


def _wheres(matrix: dict, into: set[str]) -> None:
    for case in matrix.values():
        for seen in case.values() if "reasons" not in case else [case]:
            into |= {r[2] for r in seen["reasons"]}


def run_places(group: str) -> list[str]:
    """The place (`where`) of every reason of the matrices of the declared names and of these flags and texts."""
    wheres: set[str] = set()
    _wheres(dks.run_group(group, whole=True), wheres)
    _wheres(run_group(group, whole=True), wheres)
    return sorted(wheres)


def run_places_entries(group: str) -> list[str]:
    """The place of every reason of the matrix of the entries that are no declaration."""
    wheres: set[str] = set()
    _wheres(des.run_group(group, whole=True), wheres)
    return sorted(wheres)


def run_places_content(group: str) -> list[str]:
    """The place of every reason of an ordinary content error: a name no declaration holds, an empty one."""
    wheres: set[str] = set()
    for pos in dks.POSITIONS:
        if dks.group_of(pos) != group:
            continue
        for value in ("zzz", ""):
            if pos.hashed and value == "":
                continue
            p = dks.put(dks.full(), dks.steps(pos.path), value)
            wheres |= {r.where for r in dks.check(p).reasons}
    return sorted(wheres)


def run_words(group: str) -> list[str]:
    """Every `found` and `required` of the matrices of the declared names, the entries and these flags and texts
    (for the words a reason uses for a kind of declaration)."""
    texts: set[str] = set()
    for matrix in (
        dks.run_group(group, whole=True),
        run_group(group, whole=True),
        des.run_group(group, whole=True),
    ):
        for case in matrix.values():
            for seen in case.values() if "reasons" not in case else [case]:
                for _, found, _, required in seen["reasons"]:
                    texts |= {found, required}
    return sorted(texts)


# ---- the child process that runs a job: killed on a time limit, and by itself above 1 GB

_CHILD = """
import json, os, sys, threading, time
sys.path.insert(0, {support!r})
sys.path.insert(0, os.path.dirname({support!r}))
from budgets import CHILD_CEILING
from own_peak import own_peak_bytes
def _guard():
    while True:
        if own_peak_bytes() > CHILD_CEILING:
            os._exit(97)
        time.sleep(0.05)
threading.Thread(target=_guard, daemon=True).start()
sys.path.insert(0, {here!r})
import declared_flags_support as dfs
print(json.dumps(dfs.JOBS[{job!r}]({group!r})))
"""


def outcome(job: str, group: str) -> dict | list | str:
    """What a job of the support module gave for a group, run in a child process; or why the child gave none.
    Each run is a new child: the session fixture `outcomes` (`tests/assembly/conftest.py`) holds what it gave."""
    try:
        done = subprocess.run(
            [
                sys.executable,
                "-c",
                _CHILD.format(
                    here=str(HERE), support=str(HERE.parent / "support"), job=job, group=group
                ),
            ],
            check=False,
            capture_output=True,
            text=True,
            timeout=LIMIT_S,
        )
    except subprocess.TimeoutExpired:
        return f"{job} of the group {group} did not finish in {LIMIT_S} s (the child was killed)"
    if done.returncode == 97:
        return f"{job} of the group {group} grew past 1 GB (the child stopped itself)"
    if done.returncode != 0:
        return f"the child of {job} of the group {group} failed: {done.stderr[-1500:]}"
    return json.loads(done.stdout.strip().splitlines()[-1])


def got(outcomes, job: str, group: str, key: str | None = None):
    """What `job` gave for `group` (through the fixture `outcomes`), or its entry `key`."""
    result = outcomes(job, group)
    assert isinstance(result, dict | list), result
    return result if key is None else result[key]


JOBS = {
    "cases": run_group,
    "right": run_accepted,
    "places": run_places,
    "places_entries": run_places_entries,
    "places_content": run_places_content,
    "words": run_words,
    "readers": run_readers,
}

if __name__ == "__main__":
    print(json.dumps(JOBS[sys.argv[1]](sys.argv[2])))

"""SCAT as an installable bundle: what an operating surface installs to run SCAT, built from SCAT's own modules.

`BUNDLE` is the entry's export, found by name through the entry-point group `byoo_surface.entries` (`scat`) or
as `scat_tools.bundle:BUNDLE`. It is read structurally and imports nothing of any surface; it needs no extra
(not matplotlib, not mcp).

SCAT's work is done on a vault, a folder of pages. A surface keeps the state as records, one per page: the
page's front matter and, where the page lists them, its links (`pairing.FORM`, the form this bundle names). Each
operation, the guard and the judge here therefore lay the records out as a vault in a scratch folder, call
SCAT's own function on it (`stub`, `set_status`, `check`, the done check), and read back only what changed. So
SCAT's rules are applied by SCAT's code, and none is written again here. What a record does not hold, a page's
body text, is not carried, so only the actions that change fields and links are offered as operations:
the ones below. The vault's configuration (`scat.toml`) is no record: the scratch vault takes the
public example vault's, `CONFIG`.

The seed `small` is the public example vault's two smallest pages (`contracts/examples`, a community tool library).
"""

from __future__ import annotations

import tempfile
import unicodedata
from collections.abc import Callable, Iterable, Mapping
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from pathlib import Path, PurePosixPath
from typing import Any

import yaml
from byoo.assembly import Pairing
from byoo.process import REQUIRED_KEYS, Effect, GuardRegistry, GuardVerdict
from byoo.step import Finding, Judge, Operation, TrialCopy, WholeJudge

import scat_tools
from scat_tools import pairing
from scat_tools.checks.problem import REGISTRY
from scat_tools.ops.status import GUARDS
from scat_tools.process import instance
from scat_tools.process import readers as process_readers
from scat_tools.vault import read_vault

CONFIG = 'attribution = "disallowed"\n\n[caps]\nstakeholder = 3\n'
"""The scratch vault's `scat.toml`: the public example vault's (no attribution, three stakeholders at most)."""

QUESTIONS = (
    "who acts, agents or people",
    "what a decision must carry to be admitted",
    "how deep review goes",
    "what is signed and by whom",
)
"""The question of mission amendment 1 each required attribute key (PC-33) answers, in the same words as the
other entries state them."""

_SHORT = {"permission rule": "permission", "admissibility entry": "admissibility"}


@dataclass(frozen=True)
class Bundle:
    """What SCAT exports for an operator to install: the base's own types and functions SCAT supplies."""

    name: str
    pairing: Any
    operations: Mapping[str, Operation]
    judge: Judge
    versions: Mapping[str, str]
    guards: GuardRegistry | None = None
    enforce_deciders: bool = False
    readers: Mapping[str, Callable[[TrialCopy], Any]] = field(default_factory=dict)
    seeds: Mapping[str, Callable[[], TrialCopy]] = field(default_factory=dict)
    attributes: Any = None
    form: Any = None
    params: Mapping[str, Mapping[str, Mapping[str, Any]]] = field(default_factory=dict)


def _plain(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {str(k): _plain(v) for k, v in value.items()}
    if isinstance(value, list | tuple):
        return [_plain(v) for v in value]
    return value


def _page(record: Mapping[str, Any]) -> bytes:
    fields = {k: v for k, v in _plain(record).items() if k != pairing.LINKS}
    text = "---\n" + yaml.safe_dump(fields, sort_keys=False, allow_unicode=True) + "---\n"
    if pairing.LINKS in record:
        links = "".join(f"- [[{t}]]\n" for t in record[pairing.LINKS])
        text += f"\n{pairing.FORM['heading']}\n\n{links}"
    return text.encode()


def _shown(name: Any) -> str:
    return ascii(str(name)[:60])


def _refuse_unlayable(names: Iterable[str]) -> None:
    """Refuse, before anything is written, a name that is no page's place in a vault (SCAT's own rule, and no
    way out of the folder) and two names a file system may take for one file (the same text after Unicode
    normalisation and case folding), so every platform lays the same vault."""
    held: dict[str, str] = {}
    for name in names:
        path = PurePosixPath(name)
        if path.is_absolute() or ".." in path.parts or not pairing.page_file(name, None):
            raise ValueError(f"the record name {_shown(name)} is not a page place inside a vault")
        key = unicodedata.normalize("NFC", name).casefold()
        if key in held:
            raise ValueError(
                f"the record names {_shown(held[key])} and {_shown(name)} are one file to a file system"
            )
        held[key] = name


def _lay(records: Mapping[str, Mapping[str, Any]], root: Path) -> dict[str, bytes]:
    """The records as page files under `root` (and the configuration), each by its own name; the files."""
    _refuse_unlayable(records)
    files = {name: _page(rec) for name, rec in records.items()}
    (root / "scat.toml").write_text(CONFIG, encoding="utf-8")
    for name, blob in files.items():
        held = root.joinpath(*PurePosixPath(name).parts)
        held.parent.mkdir(parents=True, exist_ok=True)
        held.write_bytes(blob)
    return files


@contextmanager
def _vault(records: Mapping[str, Mapping[str, Any]]):
    """A scratch vault of `records`: its folder and the files laid."""
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        yield root, _lay(records, root)


def _then(copy: TrialCopy, call: Callable[[Path], Any]) -> None:
    """Run SCAT's function `call(root)` on a scratch vault of the copy's records, and take back the pages it
    made or changed (a refusal of SCAT's is raised, in SCAT's words)."""
    with _vault(copy.records) as (root, before):
        result = call(root)
        if not result.ok:
            raise ValueError("; ".join(str(r) for r in result.refused))
        after = {
            p.relative_to(root).as_posix(): p.read_bytes()
            for p in sorted(root.rglob("*.md"))
            if pairing.page_file(p.relative_to(root).as_posix(), None)
        }
        changed = {n: b for n, b in after.items() if before.get(n) != b}
        read = pairing.read_pages({**changed, "scat.toml": CONFIG.encode()})
        for name in before.keys() - after.keys():
            del copy.records[name]
        copy.records.update(read)


def _stub(copy: TrialCopy, params: Mapping[str, Any]) -> None:
    _then(copy, lambda root: scat_tools.stub(params["name"], params.get("type"), root=root))


def _set_status(copy: TrialCopy, params: Mapping[str, Any]) -> None:
    _then(copy, lambda root: scat_tools.set_status(params["record"], params["to"], root=root))


OPERATIONS: dict[str, Operation] = {"stub": _stub, "set_status": _set_status}
"""The operations that change what a record holds (its fields and links): SCAT's own `stub` and `set_status`."""

NOT_OFFERED = frozenset(
    a.name
    for a in pairing.PAIRING.process.actions
    if a.effect not in (Effect.READ, Effect.PROCESS_RECORD) and a.name not in OPERATIONS
)
"""The actions SCAT's process declares that change the state and have no operation here: the bundle does not
offer them, so none is offered that cannot run. Their effects are on a page's body text (the statements and the
`Edges told` rows, the link pages, the generated index, a rewrite of links through the rows), or reach it, and a
record holds a page's front matter and links only."""


def _offered(whole: Pairing) -> Pairing:
    """SCAT's pairing without the actions the state cannot carry: their declarations, their admissibility
    entries and exemptions, and the citations of those entries; every other declaration as SCAT states it."""
    process = whole.process
    cited = {("admissibility entry", n) for n in NOT_OFFERED}
    attributes = tuple(
        replace(a, cites=tuple(c for c in a.cites if (c.kind, c.names[0]) not in cited))
        for a in process.attributes
    )
    process = replace(
        process,
        actions=tuple(a for a in process.actions if a.name not in NOT_OFFERED),
        admissibility=tuple(e for e in process.admissibility if e.action not in NOT_OFFERED),
        exemptions=tuple(e for e in process.exemptions if e.action not in NOT_OFFERED),
        attributes=attributes,
    )
    pair = replace(whole.pair, operations=whole.pair.operations - NOT_OFFERED)
    return replace(whole, process=process, pair=pair)


PARAMS: dict[str, dict[str, dict[str, Any]]] = {
    "stub": {
        "name": {
            "required": True,
            "description": "the name of the new page: a-z, 0-9 and single hyphens (its file name without `.md`)",
        },
        "type": {
            "required": True,
            "description": "the page's type, such as `concern`; SCAT refuses a stub with none",
        },
    },
    "set_status": {
        "record": {"required": True, "description": "the page, by its record name (its path)"},
        "to": {
            "required": True,
            "description": "the status to set the page to, such as `draft` or `done`",
        },
    },
}
"""The members of a request's `params` each offered action reads (`_stub`, `_set_status`): each required (the
operation indexes it, or SCAT refuses the call without it: `stub` reads `type` with `get` and SCAT refuses a
stub with none) or optional, with one plain description."""

PAIRING = _offered(pairing.PAIRING)
"""SCAT's pairing as the bundle offers it."""


def _done_check(subject: Any) -> GuardVerdict:
    """SCAT's guard on the top status, on the records laid out as a vault."""
    with _vault(subject.records) as (root, _):
        vault = read_vault(root)
        page = next((p for p in vault.pages if p.path == subject.record), None)
        if page is None:
            return GuardVerdict(
                False, "the record is no page of the vault", "a page of the vault", None
            )
        return GUARDS.run(instance.DONE_CHECK, (vault, page))


def _findings(copy: TrialCopy) -> Iterable[Finding]:
    """SCAT's check of the records laid out as a vault, each problem as a finding: an error is hard, a warning
    soft (the tiers `error` and `warning` of `pairing.TIERS`)."""
    with _vault(copy.records) as (root, _):
        for p in scat_tools.check(root=root).problems:
            rule = REGISTRY.rules.get(p.rule)
            kind = (
                "completeness rule"
                if rule and rule.kind.startswith("completeness-")
                else "constraint"
            )
            yield Finding(
                kind,
                p.rule,
                p.file,
                p.severity,
                "hard" if p.severity == "error" else "soft",
                f"{p.where}: {p.what}",
                p.field,
            )


def _seed() -> TrialCopy:
    return TrialCopy(
        "code",
        {
            "stakeholder/funders.md": {"type": "stakeholder", "status": "stub", "title": "Funders"},
            "concern/quick-checkout.md": {
                "type": "concern",
                "status": "done",
                "title": "Quick checkout",
                "description": "Borrowers want to leave with a tool in a minute.",
            },
        },
    )


def _attributes() -> dict[str, dict[str, Any]]:
    """The four questions, each with its answer and the declarations it cites, as SCAT's process states them."""
    asked = dict(zip(REQUIRED_KEYS, QUESTIONS, strict=True))
    return {
        asked.get(a.key, a.key): {
            "answer": a.answer,
            "cites": tuple((_SHORT.get(c.kind, c.kind), *c.names) for c in a.cites),
        }
        for a in PAIRING.process.attributes
    }


def _readers() -> dict[str, Callable[[TrialCopy], Any]]:
    """Each reader the pairing declares, read from the state as SCAT's own reader reads a vault."""

    def narratives_done(copy: TrialCopy) -> Any:
        with _vault(copy.records) as (root, _):
            return process_readers.narratives_done(root)

    return {process_readers.NARRATIVES_DONE: narratives_done}


BUNDLE = Bundle(
    name="scat",
    pairing=PAIRING,
    operations=OPERATIONS,
    judge=WholeJudge(_findings),
    versions={
        "process": f"{instance.NAME} {instance.VERSION}",
        "domain": f"{PAIRING.domain.name} {PAIRING.domain.version}",
    },
    guards=GuardRegistry({instance.DONE_CHECK: _done_check}),
    enforce_deciders=True,
    readers=_readers(),
    seeds={"small": _seed},
    attributes=_attributes(),
    form=pairing.FORM,
    params=PARAMS,
)
"""SCAT, installable: the pairing as it is, SCAT's own operations, guard and judge over the records of a state,
the public example's seed, SCAT's attributes, and its form (pages with front matter)."""

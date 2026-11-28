"""The one-time migration of a vault from the old name of the S layer to the stakeholder.

An old vault keeps its stakeholders in a `group/` folder, as pages of `type: group`, with an index file
`index/group.base` and the cap in the top-level key `stakeholder_group_cap` of `scat.toml`. The migration renames the
folder, rewrites the `type` line of each such page, rewrites the index file and moves the cap into the `stakeholder`
entry of the `[caps]` table. It touches no other text: not a link, not a status, not a page's body or description.

It is safe to run twice: the second run finds nothing to do and says `unchanged`. It refuses, and writes nothing, when
both `group/` and `stakeholder/` exist (or both index files, or the cap in both places), because it cannot tell which
is meant. With `plan=True` it writes nothing and says what it would do.
"""

import os
import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from scat_tools.ops.common import open_vault
from scat_tools.ops.result import Refusal, Result, refused, reports_mode
from scat_tools.vault import CAP_KEY, CAPS_TABLE

OP = "migrate-stakeholder"
OLD, NEW = "group", "stakeholder"
OLD_CAP_KEY = "stakeholder_group_cap"
INDEX = "index"

_TYPE_LINE = re.compile(rb"^(type:[ \t]*)([\"']?)group\2([ \t]*(?:#[^\r\n]*)?)(\r?)$", re.MULTILINE)
_CAP_LINE = re.compile(rb"^[ \t]*stakeholder_group_cap[ \t]*=[ \t]*(.*?)(\r?)$", re.MULTILINE)
_TABLE_HEADER = re.compile(rb"^[ \t]*\[", re.MULTILINE)
_CAPS_HEADER = re.compile(rb"^[ \t]*\[[ \t]*caps[ \t]*\][ \t]*(?:#[^\r\n]*)?\r?$", re.MULTILINE)


def _front(data: bytes) -> tuple[int, int] | None:
    """The byte span of a page's frontmatter block (between its first two `---` lines), or None."""
    if not data.startswith(b"---"):
        return None
    first = data.find(b"\n")
    if first < 0 or data[:first].rstrip(b"\r \t") != b"---":
        return None
    m = re.compile(rb"^---[ \t]*\r?$", re.MULTILINE).search(data, first + 1)
    return (first + 1, m.start()) if m else None


def retype(data: bytes) -> bytes | None:
    """The page with its `type: group` line changed to `type: stakeholder`; None when it has no such line."""
    span = _front(data)
    if span is None:
        return None
    head = data[span[0] : span[1]]
    new, n = _TYPE_LINE.subn(rb"\1\2" + NEW.encode() + rb"\2\3\4", head, count=1)
    return data[: span[0]] + new + data[span[1] :] if n else None


def reindex(data: bytes) -> bytes:
    """The Base file with the type filter and the view name of the S layer renamed; every other byte is kept."""
    data = data.replace(b'note.type == "group"', b'note.type == "stakeholder"')
    return re.sub(rb"^(\s*name:\s*)Groups\b", rb"\1Stakeholders", data, flags=re.MULTILINE)


def recap(data: bytes) -> bytes | None:
    """`scat.toml` with the cap moved into `[caps]`; None when it has no old cap key."""
    first_table = _TABLE_HEADER.search(data)
    m = _CAP_LINE.search(data, 0, first_table.start() if first_table else len(data))
    if m is None:
        return None
    nl = b"\r\n" if m.group(2) else b"\n"
    value = m.group(1)
    entry = f"{CAP_KEY} = ".encode() + value
    start, end = m.start(), m.end() + (1 if data[m.end() : m.end() + 1] == b"\n" else 0)
    rest = data[:start] + data[end:]
    header = _CAPS_HEADER.search(rest)
    if header:
        if rest[header.end() : header.end() + 1] != b"\n":
            rest += nl  # the header is the last line and has no newline
        at = header.end() + (1 if rest[header.end() : header.end() + 1] == b"\n" else 0)
        return rest[:at] + entry + nl + rest[at:]
    if rest and not rest.endswith(b"\n"):
        rest += nl
    gap = nl if rest.strip() else b""
    return rest + gap + f"[{CAPS_TABLE}]".encode() + nl + entry + nl


@dataclass
class _Plan:
    folder: bool = False  # `group/` exists and is to be renamed
    retyped: dict[str, bytes] = field(default_factory=dict)  # vault path -> new bytes
    index: bytes | None = None  # new text of the index file (to be written under its new name)
    toml: bytes | None = None
    problems: list[Refusal] = field(default_factory=list)

    def empty(self) -> bool:
        return not (self.folder or self.retyped or self.index is not None or self.toml is not None)


def _walk(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if not d.startswith("."))
        for name in sorted(filenames):
            if name.endswith(".md"):
                yield Path(dirpath, name)


def _inspect(root: Path) -> _Plan:
    plan = _Plan()
    old, new = root / OLD, root / NEW
    if old.is_dir():
        if new.exists():
            plan.problems.append(
                Refusal(
                    f"{OLD}/ and {NEW}/",
                    "both folders exist, so the migration cannot tell which holds the stakeholders",
                    f"move the pages of `{OLD}/` into `{NEW}/` by hand, or remove the folder that is not wanted, "
                    f"then run `scat {OP}` again",
                )
            )
        else:
            plan.folder = True
    elif old.exists():
        plan.problems.append(
            Refusal(
                OLD, "something that is not a folder has this name", f"rename or remove `{OLD}`"
            )
        )
    for path in _walk(root):
        data = path.read_bytes()
        changed = retype(data)
        if changed is not None:
            plan.retyped[path.relative_to(root).as_posix()] = changed
    old_index, new_index = root / INDEX / f"{OLD}.base", root / INDEX / f"{NEW}.base"
    if old_index.is_file():
        if new_index.exists():
            plan.problems.append(
                Refusal(
                    f"{INDEX}/{OLD}.base and {INDEX}/{NEW}.base",
                    "both index files exist, so the migration cannot tell which is wanted",
                    f"delete `{INDEX}/{OLD}.base` (`scat index` writes the new file if it is missing), then run "
                    f"`scat {OP}` again",
                )
            )
        else:
            plan.index = reindex(old_index.read_bytes())
    toml = root / "scat.toml"
    if toml.is_file():
        data = toml.read_bytes()
        try:
            parsed = tomllib.loads(data.decode("utf-8"))
        except (tomllib.TOMLDecodeError, UnicodeDecodeError):
            parsed = None
        if parsed is not None and OLD_CAP_KEY in parsed:
            caps = parsed.get(CAPS_TABLE)
            if isinstance(caps, dict) and CAP_KEY in caps:
                plan.problems.append(
                    Refusal(
                        "scat.toml",
                        f"it has both `{OLD_CAP_KEY}` and `{CAPS_TABLE}.{CAP_KEY}`, so the migration cannot tell "
                        "which value is wanted",
                        f"delete the line `{OLD_CAP_KEY}` or the entry `{CAP_KEY}` under `[{CAPS_TABLE}]`, then run "
                        f"`scat {OP}` again",
                    )
                )
            elif not isinstance(caps, dict) and CAPS_TABLE in parsed:
                plan.problems.append(
                    Refusal(
                        "scat.toml",
                        f"`{CAPS_TABLE}` is not a table, so the cap cannot be moved into it",
                        f"make `{CAPS_TABLE}` a table, or remove it, then run `scat {OP}` again",
                    )
                )
            else:
                plan.toml = recap(data)
                if plan.toml is None:
                    plan.problems.append(
                        Refusal(
                            "scat.toml",
                            f"the key `{OLD_CAP_KEY}` is not written as a plain `{OLD_CAP_KEY} = <value>` line",
                            f"write it as `{CAP_KEY} = <value>` under `[{CAPS_TABLE}]` and delete the old key",
                        )
                    )
    return plan


def _unchanged(root: Path) -> tuple[str, ...]:
    return tuple(
        p
        for p in (NEW, f"{INDEX}/{NEW}.base", "scat.toml")
        if (root / p).exists() and (p != "scat.toml" or _has_caps(root / p))
    )


def _has_caps(path: Path) -> bool:
    try:
        return CAP_KEY in (tomllib.loads(path.read_text(encoding="utf-8")).get(CAPS_TABLE) or {})
    except (tomllib.TOMLDecodeError, UnicodeDecodeError, AttributeError, TypeError):
        return False


def _renamed(rel: str) -> str:
    return NEW + rel[len(OLD) :] if rel.startswith(OLD + "/") else rel


@reports_mode
def migrate_stakeholder(*, plan: bool = False, root: str | Path = ".") -> Result:
    """Move an old-shape vault to the stakeholder: folder, page types, index file and cap. With `plan=True`, write nothing."""
    if not isinstance(plan, bool):
        return refused(OP, repr(plan), "plan must be True or False", "pass True or False")
    vault, bad = open_vault(OP, root)
    if bad:
        return bad
    base = vault.root
    work = _inspect(base)
    if work.problems:
        return Result(OP, refused=tuple(work.problems))
    if work.empty():
        return Result(OP, unchanged=_unchanged(base))
    steps = []
    if work.folder:
        steps.append(f"rename the folder `{OLD}/` to `{NEW}/`")
    if work.retyped:
        steps.append(f"rewrite `type: {OLD}` to `type: {NEW}` in {len(work.retyped)} page(s)")
    if work.index is not None:
        steps.append(f"replace `{INDEX}/{OLD}.base` with `{INDEX}/{NEW}.base`")
    if work.toml is not None:
        steps.append(
            f"move `{OLD_CAP_KEY}` into the `{CAP_KEY}` entry of `[{CAPS_TABLE}]` in `scat.toml`"
        )
    if plan:
        return Result(
            OP,
            notes=(f"plan: nothing is written; the migration would {'; '.join(steps)}",),
        )
    for rel, data in work.retyped.items():
        (base / rel).write_bytes(data)
    if work.toml is not None:
        (base / "scat.toml").write_bytes(work.toml)
    if work.index is not None:
        old_index = base / INDEX / f"{OLD}.base"
        (base / INDEX / f"{NEW}.base").write_bytes(work.index)
        old_index.unlink()
    if work.folder:
        (base / OLD).rename(base / NEW)
    changed = [_renamed(p) for p in work.retyped]
    if work.index is not None:
        changed.append(f"{INDEX}/{NEW}.base")
    if work.toml is not None:
        changed.append("scat.toml")
    return Result(OP, changed=tuple(sorted(changed)))

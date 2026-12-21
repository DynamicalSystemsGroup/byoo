"""rename: give one node page a new name, and rewrite every link and table row that names it.

`rename(a, c)` moves the page of node `a` to the name `c` (in the same folder, the same type), and points every link
to `a` in the bodies of the narratives and node pages, every `from` and `to` cell of an `Edges told` table, and the
`node` of each link page at `c`. It is the simplest abstraction move: "broken drill" becomes "unsafe equipment". The
page's `title` is kept unless `title` is given. A name that is taken is refused: two pages that are one node are
made one by `merge`. A contributor page is never read or written, and a rename refuses when one links `a`.

Nothing is written until the whole rename has been tried out in a temporary copy of the vault: the check must show no
error the vault did not have, no link to `a` may remain, and the knowledge graph must equal the old one with `a`
called `c`. `plan=True` does all of that and writes nothing.
"""

import shutil
import tempfile
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from scat_tools.checks import check_vault
from scat_tools.graph import load
from scat_tools.ops.common import open_vault
from scat_tools.ops.files import NotUtf8, replace_file
from scat_tools.ops.merge import (
    _error_key,
    _fm,
    _graph_differences,
    error_refusals,
    link_pages_of,
    linking_pages,
    resolve_node,
    rewrite_pages,
)
from scat_tools.ops.names import name_problem, quote
from scat_tools.ops.result import Refusal, Result, refused, reports_mode
from scat_tools.ops.stub import holders
from scat_tools.process import instance as process_instance
from scat_tools.tbox import LINK_TYPE
from scat_tools.vault import CONTRIBUTOR, Page, Vault, read_vault

OP = "rename"


@dataclass(frozen=True)
class RenameResult(Result):
    """What `rename` returns when it ran (or, with `plan`, when it would run)."""

    a: str = ""
    c: str = ""
    plan: bool = False
    moved: tuple[str, str] = ("", "")  # the page's path before and after
    done_narratives: tuple[str, ...] = ()  # `done` narratives whose text changed (they stay `done`)
    links_rewritten: tuple[tuple[str, int], ...] = ()  # (file, links) for each file that holds some

    def to_dict(self) -> dict:
        out = super().to_dict()
        if self.ok:
            out["plan"] = self.plan
            out["moved"] = {"from": self.moved[0], "to": self.moved[1]}
            out["done_narratives"] = list(self.done_narratives)
            out["links_rewritten"] = [{"file": f, "links": n} for f, n in self.links_rewritten]
        return out

    def lines(self) -> list[str]:
        if self.refused:
            return super().lines()
        count = dict(self.links_rewritten)
        total = sum(count.values())
        w = self.plan
        links = f"{total} link{'' if total == 1 else 's'}"
        if w:
            out = [
                f"rename plan: `{self.a}` would be called `{self.c}`; nothing is written",
                f"  {links} to `{self.a}` would be rewritten",
            ]
        else:
            out = [f"renamed `{self.a}` to `{self.c}`: {links} rewritten"]
        out.append(f"{'would move' if w else 'moved'} {self.moved[0]} to {self.moved[1]}")
        for p in self.changed:
            n = count.get(p)
            head = f"{'would change' if w else 'changed'} {p}"
            out.append(head + (f" ({n} link{'' if n == 1 else 's'})" if n else ""))
        if self.done_narratives:
            k = len(self.done_narratives)
            top = process_instance.TOP
            out.append(
                f"{'would change' if w else 'changed'} {k} `{top}` narrative{'' if k == 1 else 's'} "
                f"(they stay `{top}`): " + ", ".join(self.done_narratives)
            )
        out += [f"note: {n}" for n in self.notes]
        return out


def _retitle(data: bytes, title: str) -> bytes:
    """The page's bytes with the `title:` line of its frontmatter set to `title` (added when there is none)."""
    lines = data.decode("utf-8").split("\n")
    close = next(i for i in range(1, len(lines)) if lines[i].rstrip("\r") == "---")
    line = f"title: {quote(title)}"
    for i in range(1, close):
        if lines[i].startswith("title:"):
            eol = "\r" if lines[i].endswith("\r") else ""
            lines[i] = line + eol
            break
    else:
        eol = "\r" if lines[0].endswith("\r") else ""
        lines.insert(close, line + eol)
    return "\n".join(lines).encode("utf-8")


def _new_name_refusal(vault: Vault, a: Page, c: object) -> Refusal | None:
    if not isinstance(c, str):
        return Refusal(repr(c), "a page is named by a string", "pass the new name")
    if c == a.name:
        return Refusal(c, f"`{a.name}` already has this name", "give a different name")
    if problem := name_problem(c):
        return Refusal(
            f"name `{c}`",
            problem,
            "use only a-z, 0-9 and single hyphens, as in `unsafe-equipment`",
        )
    if held := holders(vault, c):
        return Refusal(
            f"name `{c}`",
            f"a Markdown file already has this name ({', '.join(held)}); names are compared without regard to case",
            f"to make `{a.name}` and `{c}` one node, run `scat merge {a.name} {c}`; "
            "otherwise give a name that is free",
        )
    return None


def _try_out(
    vault: Vault, before, a: Page, c: str, new: dict[str, bytes], a_new: bytes, c_path: str
) -> list[str]:
    """Write the rename into a temporary copy of the vault and judge it: why not (empty when it is sound)."""
    with tempfile.TemporaryDirectory(prefix="scat-rename-") as td:
        tmp = Path(td) / "vault"
        shutil.copytree(vault.root, tmp, ignore=shutil.ignore_patterns(".*"))
        for path, data in new.items():
            replace_file(tmp / path, data)
        (tmp / a.path).unlink()
        (tmp / c_path).write_bytes(a_new)
        after = read_vault(tmp)
        problems: list[str] = []
        new_errors = Counter(map(_error_key, check_vault(after).errors)) - Counter(
            map(_error_key, check_vault(vault).errors)
        )
        problems += [
            f"the rename would add an error: [{k[0]}] {k[1]}, {k[2]}: {k[3]}" for k in new_errors
        ]
        left = [
            f"{p.path} line {link.line}"
            for p in after.pages
            for link in p.links
            if link.target == a.name
        ]
        if left:
            problems.append(f"a link to `{a.name}` would remain: " + ", ".join(left))
        problems += _graph_differences(before, load(tmp), a.name, c)
        return problems


def _write(
    vault: Vault, a: Page, c_path: str, new: dict[str, bytes], old: dict[str, bytes], a_new: bytes
) -> Refusal | None:
    """Write the changed files, make the page under its new name and remove the old; on a failure put it all back."""
    root = vault.root
    for path, was in old.items():
        if (root / path).read_bytes() != was:
            return Refusal(
                path, "the file changed while the rename was being prepared", "run this again"
            )
    a_was = (root / a.path).read_bytes()
    done: list[str] = []
    made = False
    try:
        for path, data in sorted(new.items()):
            replace_file(root / path, data)
            done.append(path)
        with open(root / c_path, "xb") as f:
            made = True
            f.write(a_new)
        (root / a.path).unlink()
    except BaseException as e:
        lost = []
        for path in done:
            try:
                replace_file(root / path, old[path])
            except OSError:
                lost.append(path)
        try:
            if made:
                (root / c_path).unlink(missing_ok=True)
            if not (root / a.path).exists():
                (root / a.path).write_bytes(a_was)
        except OSError:
            lost.append(a.path)
        if not isinstance(e, OSError):
            if lost:
                e.add_note("could not be restored: " + ", ".join(lost))
            raise
        why = f"could not write: {e}"
        if lost:
            why += "; these files could not be put back as they were: " + ", ".join(lost)
        return Refusal("the vault", why, "check the files' permissions")
    return None


@reports_mode
def rename(
    a: str, c: str, *, title: str | None = None, plan: bool = False, root: str | Path = "."
) -> Result:
    """Rename node page `a` to `c`, pointing every link and row that names it at `c`. With `plan=True`, write nothing."""
    if not isinstance(plan, bool):
        return refused(OP, repr(plan), "plan must be True or False", "pass True or False")
    if title is not None and not (isinstance(title, str) and title.strip()):
        return refused(OP, repr(title), "a title is one line of text", "pass a title, or none")
    vault, bad = open_vault(OP, root)
    if bad:
        return bad
    pa, ra = resolve_node(OP, vault, a)
    if ra:
        return Result(OP, refused=(ra,))
    if bad_name := _new_name_refusal(vault, pa, c):
        return Result(OP, refused=(bad_name,))
    pages, contributors = linking_pages(vault, pa.name)
    at: dict[str, list[int]] = {}
    for page, line in contributors:
        at.setdefault(page.path, []).append(line)
    refusals = [
        Refusal(
            path,
            f"this contributor page links `{pa.name}` at line "
            + ", ".join(str(n) for n in sorted(set(lines)))
            + ", and a rename never writes one",
            "take the link out of the contributor page by hand, then run this again",
        )
        for path, lines in sorted(at.items())
    ]
    link_pages = link_pages_of(vault, pa.name)
    refusals += error_refusals(
        vault, {pa.path} | {p.path for p in pages} | {p.path for p in link_pages}
    )
    if refusals:
        return Result(OP, refused=tuple(refusals))
    todo = {p.path: p for p in [*pages, *link_pages]} | {pa.path: pa}
    try:
        built = rewrite_pages(vault, list(todo.values()), pa.name, c, "rename")
        if isinstance(built, Refusal):
            return Result(OP, refused=(built,))
        c_path = f"{pa.path.rsplit('/', 1)[0]}/{c}.md"
        a_new = built.new.get(pa.path, (vault.root / pa.path).read_bytes())
        if title is not None:
            a_new = _retitle(a_new, title)
        others = {p: d for p, d in built.new.items() if p != pa.path}
        old = {p: built.old[p] for p in others}
        before = load(root)
        why = _try_out(vault, before, pa, c, others, a_new, c_path)
        if why:
            return Result(
                OP,
                refused=tuple(
                    Refusal(
                        f"{a} and {c}",
                        w,
                        "nothing was written; look at the pages the rename changes by hand, "
                        "or fix the vault, then run this again",
                    )
                    for w in why
                ),
            )
        if not plan and (bad := _write(vault, pa, c_path, others, old, a_new)):
            return Result(OP, refused=(bad,))
    except (OSError, NotUtf8) as e:
        return Result(
            OP,
            refused=(
                Refusal(
                    "the vault",
                    f"could not write: {e}",
                    "check the permissions of the vault's folders, then run this again",
                ),
            ),
        )
    # imported here: `python -m scat_tools.records` must find the module not yet imported
    from scat_tools import records

    # with a store: the Renaming that carries the history of `a` to `c`, after the pages (None: no store, or made)
    lost = None if plan else records.renamed(vault.root, pa.name, c)
    notes = [
        f'the title of `{c}` is kept as it was: `scat rename {pa.name} {c} --title "..."` sets it'
        if title is None
        else f"the title of `{c}` is now {quote(title)}",
    ]
    frontmatter = [
        f"{p.path} (field `{k}`)"
        for p in vault.pages
        if p.type not in (CONTRIBUTOR, LINK_TYPE)
        for k in _fm(p, pa.name)
    ]
    if frontmatter:
        notes.append(
            f"a link to `{pa.name}` in frontmatter is not rewritten (a rename rewrites bodies and link pages only): "
            + ", ".join(frontmatter)
        )
    if built.done:
        top = process_instance.TOP
        notes.append(
            f"a `{top}` narrative whose text changes stays `{top}`: read it again before you rely on it"
        )
    counts = dict(built.counts)
    if pa.path in counts:
        counts[c_path] = counts.pop(pa.path)  # the page's own links are counted where it now is
    return RenameResult(
        OP,
        changed=tuple(sorted(others)),
        notes=tuple(notes),
        a=pa.name,
        c=c,
        plan=plan,
        refused=(lost,) if lost else (),
        moved=(pa.path, c_path),
        done_narratives=tuple(built.done),
        links_rewritten=tuple(sorted(counts.items())),
    )

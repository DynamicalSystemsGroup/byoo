"""The stub operations: pages that a link or a row end entails (page contracts 6).

Writes only new files, never an existing page (a stub of a page that exists with the same type is a
no-op, as stub-pair is), and only when called: checks never run it. A call that
refuses creates nothing. The end of a row entails a node of the layer its type fixes; any other link entails
a page but not its type, so `stub` makes it only when it is given the type.
"""

from pathlib import Path

from scat_tools import coupling, statements
from scat_tools.fix import FixOption
from scat_tools.graph import read_table
from scat_tools.ops.common import find_page, open_vault, taken_names
from scat_tools.ops.files import create_files
from scat_tools.ops.names import (
    CONTRIBUTOR,
    STUBBABLE,
    derive_name,
    name_problem,
    quote,
    title_from_name,
)
from scat_tools.ops.result import Refusal, Result, refusal, refused, reports_mode, run_option
from scat_tools.tbox import TBOX
from scat_tools.vault import Page, Vault

STAKEHOLDER = TBOX.layers[0]
NARRATIVE = TBOX.table_type.slug


def stub_text(slug: str, title: str) -> str:
    """The skeleton of page contracts 6: `type`, `status` (the one a page is born with) and `title`. No other line: a narrative's marks
    (`claim_type`, `kind`) are written when the coder sorts it; absent, `claim_type` is unclassified."""
    out = f"---\ntype: {slug}\nstatus: {coupling.INITIAL}\ntitle: {quote(title)}\n"
    return out + "---\n"


def holders(vault: Vault, name: str) -> list[str]:
    """Paths of every `.md` file whose name is `name`, compared without regard to case."""
    paths = [p.path for p in vault.pages if p.name.lower() == name.lower()]
    paths += [
        p
        for p in vault.non_pages
        if p.rsplit("/", 1)[-1].removesuffix(".md").lower() == name.lower()
    ]
    return sorted(paths)


def name_refusal(
    vault: Vault, name: str, subject: str | None = None, type: str | None = None
) -> Refusal | None:
    """Why `name` cannot be the name of a new page: not legal, or a Markdown file already has it."""
    subject = subject or f"name `{name}`"
    if problem := name_problem(name):
        hint = derive_name(name, taken_names(vault))
        if hint and type:
            return refusal(
                subject,
                problem,
                f"run `scat stub {hint} --type {type}` (the name `{hint}` is made from it by the contract's section 2)",
                run_option(
                    f"run `scat stub {hint} --type {type}`",
                    ("stub", hint, "--type", type),
                    f'scat_tools.stub("{hint}", type="{type}")',
                ),
            )
        fix = (
            f"use the name `{hint}` (made from it by the contract's section 2)"
            if hint
            else "choose a name by hand: only a-z, 0-9 and hyphens"
        )
        return Refusal(subject, problem, fix)
    if held := holders(vault, name):
        return Refusal(
            subject,
            f"a Markdown file already has this name ({', '.join(held)}); names are compared without regard to case",
            "link to the existing page, or choose another name",
        )
    return None


def write_new(op: str, vault: Vault, pages: list[tuple[str, str]], notes=()) -> Result:
    """Create (relative path, text) pages, all or none."""
    try:
        create_files([(vault.root / rel, text) for rel, text in pages])
    except OSError as e:
        return refused(op, pages[0][0], f"could not write: {e}", "check the folder's permissions")
    return Result(op, created=tuple(rel for rel, _ in pages), notes=tuple(notes))


def mode_refusal(vault: Vault, type: str) -> Result | None:
    """The refusal of a contributor page where the vault's mode does not enable attribution (else None)."""
    if type != CONTRIBUTOR or vault.config.attribution in ("required", "optional"):
        return None
    if vault.config.attribution == "disallowed":
        return refused(
            "stub",
            f"type `{type}`",
            "this vault's attribution mode is `disallowed`, so it holds no contributor page (SCAT-ATTR-DISALLOWED)",
            "the coder who wants contributor pages changes `attribution` in scat.toml for the whole vault; "
            "the tool does not change it",
        )
    return refused(
        "stub",
        f"type `{type}`",
        "the vault declares no usable attribution mode, so it is not known whether it may hold a contributor page",
        'write `attribution = "required"`, `"optional"` or `"disallowed"` in scat.toml '
        "(`scat check` says which problem it has), then run this again",
    )


def _wrong_type(type: str) -> Result | None:
    """The refusal for a `type` that is not one a stub may have, with the command that does what was meant."""
    if type in STUBBABLE:
        return None
    if type == "index":
        why = "an index page is made only by the index operation"
        text = "run `scat index` (REPL: `scat_tools.index()`)"
        return Result(
            "stub",
            refused=(
                refusal(
                    f"type `{type}`", why, text, run_option(text, ("index",), "scat_tools.index()")
                ),
            ),
        )
    if TBOX.edge_type_named(type) is not None:
        return refused(
            "stub",
            f"type `{type}`",
            "an edge is a row of a narrative, not a page",
            "run `scat record-edge <type> <from> <to> --told-by <narrative>` "
            '(REPL: `scat_tools.record_edge("<type>", "<from>", "<to>", ["<narrative>"])`)',
        )
    return refused(
        "stub", f"type `{type}`", "this is not a page type", f"use one of: {', '.join(STUBBABLE)}"
    )


@reports_mode
def stub(name: str, type: str | None = None, *, root: str | Path = ".") -> Result:
    """Create one stub page of the given type (a node type, `narrative`, or `contributor` where the mode allows it)."""
    op = "stub"
    vault, bad = open_vault(op, root)
    if bad:
        return bad
    if type is None:
        return refused(
            op,
            f"name `{name}`",
            "a stub needs its type: a link says a page is wanted, not what it is",
            f"give the type, one of: {', '.join(STUBBABLE)}",
        )
    if wrong := _wrong_type(type) or mode_refusal(vault, type):
        return wrong
    same = vault.by_name.get(name, ())
    if len(same) == 1 and same[0].type == type:
        return Result(
            op,
            unchanged=(same[0].path,),
            notes=(f"{same[0].path} already exists, so nothing was written",),
        )
    if bad_name := name_refusal(vault, name, type=type):
        return Result(op, refused=(bad_name,))
    return write_new(op, vault, [(f"{type}/{name}.md", stub_text(type, title_from_name(name)))])


def _wants(vault: Vault, pages: tuple[Page, ...]):
    """What the pages' links ask for: ({name: {layer: [where]}}, notes). Only a row end names a layer."""
    wants: dict[str, dict[str, list[str]]] = {}
    notes: list[str] = []
    typed: set[str] = set()  # names some row end gives a layer, so they are not reported as untyped
    untyped: list[tuple[str, str, int]] = []  # (target, path, line) of a link that reaches no page
    for page in pages:
        if page.frontmatter_error:
            continue
        ends: set[tuple[int, int]] = set()
        if page.type == NARRATIVE:
            table = read_table(page.body.split("\n"), page.body_line).table
            for row in table.rows if table else ():
                et = TBOX.edge_types.get(row.edge_type or "")
                if et is None or not row.well_formed:
                    continue  # an unknown type entails nothing; a malformed row is graded by the check
                for holds, layer in (("from", et.from_type), ("to", et.to_type)):
                    if layer is None:
                        continue  # this edge type does not say what type the end is
                    cell = row.cell(holds)
                    if cell is None or cell.target is None:
                        continue  # an end that is not one link entails nothing
                    ends.add((cell.line, cell.column))
                    target, where = cell.target, f"{page.path}:{cell.line} row {row.n}"
                    if target in vault.by_name:
                        continue  # a page that exists, of whatever type, is the check's business
                    typed.add(target)
                    if problem := name_problem(target):
                        notes.append(
                            f"{where}: [[{target}]] is not a legal name ({problem}); correct the link, nothing created"
                        )
                    elif held := holders(vault, target):
                        notes.append(
                            f"{where}: [[{target}]] is taken by {', '.join(held)}; nothing created"
                        )
                    else:
                        wants.setdefault(target, {}).setdefault(layer, []).append(where)
        for target, line, layers in (
            statements.section_wants(page) if page.type == NARRATIVE else ()
        ):
            if target in vault.by_name or len(layers) != 1:
                continue  # a page that exists is the check's business; no layer, or two, entails nothing
            typed.add(target)
            where = f"{page.path}:{line} statement"
            if problem := name_problem(target):
                notes.append(
                    f"{where}: [[{target}]] is not a legal name ({problem}); correct the link, nothing created"
                )
            elif held := holders(vault, target):
                notes.append(
                    f"{where}: [[{target}]] is taken by {', '.join(held)}; nothing created"
                )
            else:
                wants.setdefault(target, {}).setdefault(next(iter(layers)), []).append(where)
        for link in page.links:
            if link.target not in vault.by_name and (link.line, link.column) not in ends:
                untyped.append((link.target, page.path, link.line))
    for target, path, line in untyped:
        if target not in typed and not name_problem(target) and not holders(vault, target):
            notes.append(
                f"{path}:{line}: [[{target}]] reaches no page, and nothing says what it is; "
                f'run `scat stub {target} --type <type>` (REPL: `scat_tools.stub("{target}", type="<type>")`)'
            )
    return wants, list(dict.fromkeys(notes))


@reports_mode
def stub_links(page: str | None = None, *, root: str | Path = ".") -> Result:
    """Create the node pages that the ends of rows link and the vault lacks, from one page or the whole vault.

    The end of a row entails a node of the layer its type fixes (page contracts 6). Any other link entails a page
    but not its type, so it is only reported. A link that is not a legal name, or is taken by a Markdown file that
    is not a page, entails nothing and is noted.
    """
    op = "stub-links"
    vault, bad = open_vault(op, root)
    if bad:
        return bad
    pages = vault.pages
    if page is not None:
        found, bad = find_page(op, vault, page)
        if bad:
            return bad
        pages = (found,)
    wants, notes = _wants(vault, pages)
    refusals: list[Refusal] = []
    plan: list[tuple[str, str]] = []  # (path, text)
    for target in sorted(wants):
        layers = wants[target]
        if len(layers) > 1:
            refusals.append(
                refusal(
                    f"name `{target}`",
                    "rows name it as different types: "
                    + "; ".join(f"{t} ({', '.join(w)})" for t, w in sorted(layers.items())),
                    f"fix the rows so that one type remains, or run `scat stub {target} --type <type>`",
                    FixOption("manual", "fix the rows so that one type remains"),
                    run_option(
                        f"run `scat stub {target} --type <type>`",
                        ("stub", target, "--type", "<type>"),
                        f'scat_tools.stub("{target}", type="<type>")',
                        "<type>",
                    ),
                )
            )
            continue
        (layer,) = layers
        plan.append((f"{layer}/{target}.md", stub_text(layer, title_from_name(target))))
    if not plan:
        return Result(op, refused=tuple(refusals), notes=tuple(notes))
    made = write_new(op, vault, plan)
    return Result(
        op, created=made.created, refused=made.refused + tuple(refusals), notes=tuple(notes)
    )

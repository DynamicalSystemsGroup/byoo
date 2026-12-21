"""The statement operations: write and take away one statement of a narrative's `Statements` section.

A statement is a path: two or more node pages with an edge type's verb between each pair. `record_statement`
stubs a node page the vault lacks when a hop says its layer, and writes nothing a check would refuse.
"""

from collections.abc import Sequence
from pathlib import Path

from scat_tools import coupling, statements
from scat_tools.ops.common import open_vault
from scat_tools.ops.names import name_problem, title_from_name
from scat_tools.ops.result import Refusal, Result, reports_mode
from scat_tools.ops.stub import holders, stub_text, write_new
from scat_tools.process import instance as process_instance
from scat_tools.tbox import TBOX
from scat_tools.vault import Vault

RECORD = "record-statement"
REMOVE = "remove-statement"
NARRATIVE = TBOX.table_type.slug
VERBS = ", ".join(f"`{e.verb}`" for e in TBOX.edge_types.values())
SHAPE = (
    "a statement is a path of two or more nodes with one verb between each pair, e.g. nodes "
    '`["a", "b", "c"]` and verbs `["holds", "is addressed by"]`'
)


def _list(value) -> list[str] | None:
    if isinstance(value, str):
        return [value]
    if isinstance(value, Sequence) and all(isinstance(x, str) for x in value):
        return list(value)
    return None


def _narrative(op: str, vault: Vault, narrative: str) -> Refusal | None:
    pages = [p for p in vault.by_name.get(narrative, ()) if p.type_key == NARRATIVE]
    if len(pages) != 1:
        return Refusal(
            f"narrative `{narrative}`",
            "this is not one narrative page",
            "name the narrative that tells the statement; `scat stub <name> --type narrative` makes a new one",
        )
    if process_instance.refuses_status(op.replace("-", "_"), pages[0].fields.get("status")):
        top, reopen = process_instance.TOP, coupling.reopened()  # as the edge operations read them
        return Refusal(
            pages[0].path,
            f"the narrative is `{top}`, so `{op}` did not change it",
            f"the coder sets it to `{reopen}` first and to `{top}` again after: that is the coder's step",
        )
    return None


def _bridges(found: dict) -> str:
    said = []
    for pair, by_layer in found.items():
        for layer, items in by_layer.items():
            if items:
                said.append(
                    f"between {pair}, as {layer}: " + ", ".join(f"`{x['name']}`" for x in items[:5])
                )
    return (" Nodes the vault already joins to them: " + "; ".join(said) + ".") if said else ""


@reports_mode
def record_statement(
    narrative: str,
    nodes: Sequence[str],
    verbs: Sequence[str],
    note: str = "",
    *,
    root: str | Path = ".",
) -> Result:
    """Add the statement `nodes[0] verbs[0] nodes[1] ...` to the narrative, with `note` under it.

    Stubs a node page the vault lacks when one of its hops says its layer. Refuses a `done` narrative, a verb that
    is no edge type, a hop that skips a layer, and a statement the page already tells is left as it is.
    """
    op = RECORD
    vault, bad = open_vault(op, root)
    if bad:
        return bad
    names, words = _list(nodes), _list(verbs)
    if names is None or words is None or len(names) < 2 or len(words) != len(names) - 1:
        return Result(op, refused=(Refusal("statement", "this is not a path", SHAPE),))
    if refusal := _narrative(op, vault, narrative):
        return Result(op, refused=(refusal,))
    known = {s.casefold() for e in TBOX.edge_types.values() for s in e.spellings}
    if unknown := [w for w in words if " ".join(w.split()).casefold() not in known]:
        return Result(
            op,
            refused=(
                Refusal(
                    "verbs",
                    ", ".join(f"`{w}`" for w in unknown) + " is not an edge type",
                    f"use one of: {VERBS}",
                ),
            ),
        )
    layers = statements.hop_layers(names, words)
    refusals: list[Refusal] = []
    plan: list[tuple[str, str]] = []
    for name in dict.fromkeys(n for n in names if n not in vault.by_name):
        said = layers.get(name, set())
        if problem := name_problem(name):
            refusals.append(
                Refusal(
                    f"node `{name}`",
                    f"this is not a legal name ({problem})",
                    "give the name of a node page",
                )
            )
        elif held := holders(vault, name):
            refusals.append(
                Refusal(
                    f"node `{name}`", f"the name is taken by {', '.join(held)}", "give another name"
                )
            )
        elif len(said) != 1:
            refusals.append(
                Refusal(
                    f"node `{name}`",
                    "no page has this name, and "
                    + (
                        "its hops give it two layers"
                        if said
                        else "no hop says its layer (the verb joins two nodes of one layer)"
                    ),
                    f"make the page first, `scat stub {name} --type <type>`, with one of: {', '.join(TBOX.layers)}",
                )
            )
        else:
            (layer,) = said
            plan.append((f"{layer}/{name}.md", stub_text(layer, title_from_name(name))))
    if refusals:
        return Result(op, refused=tuple(refusals))
    created: tuple[str, ...] = ()
    if plan:
        made = write_new(op, vault, plan)
        if made.refused:
            return made
        created = made.created
    done = statements.record(narrative, names, words, note, root=root)
    path = next(p.path for p in vault.by_name[narrative] if p.type_key == NARRATIVE)
    if done["result"] == "created":
        return Result(
            op, created=created, changed=(path,), notes=(f"added `- {done['sentence']}` to {path}",)
        )
    if done["result"] == "unchanged":
        return Result(
            op,
            created=created,
            unchanged=(path,),
            notes=(f"{path} already tells `{done['sentence']}`, so nothing was written",),
        )
    return Result(
        op,
        created=created,
        refused=(
            Refusal(
                done.get("sentence") or "statement",
                done["why"],
                "correct the path and run this again; the nodes and the verbs are the coder's."
                + _bridges(done.get("bridges", {})),
            ),
        ),
    )


@reports_mode
def remove_statement(narrative: str, n: int, *, root: str | Path = ".") -> Result:
    """Take the narrative's statement number `n` off the page, with its note. Statements count from 1, in the
    order the page lists them. Refuses a `done` narrative."""
    op = REMOVE
    vault, bad = open_vault(op, root)
    if bad:
        return bad
    if refusal := _narrative(op, vault, narrative):
        return Result(op, refused=(refusal,))
    if not isinstance(n, int) or isinstance(n, bool):
        return Result(
            op,
            refused=(
                Refusal("n", "a statement is named by its number", "give a whole number, from 1"),
            ),
        )
    done = statements.remove(narrative, n, root=root)
    path = next(p.path for p in vault.by_name[narrative] if p.type_key == NARRATIVE)
    if done["result"] == "removed":
        return Result(op, changed=(path,), notes=(f"removed `- {done['sentence']}` from {path}",))
    return Result(
        op,
        refused=(
            Refusal(
                path,
                done["why"],
                "statements count from 1 in the order the page lists them; a line that is no statement has no number",
            ),
        ),
    )

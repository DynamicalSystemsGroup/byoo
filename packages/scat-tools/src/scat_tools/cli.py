"""The `scat` command: a thin layer over the Python API (`scat_tools`). Same operations, same messages.

A command the project's stage does not offer is refused, with no write, as the MCP server refuses it
(`lifecycle.toml`; `scat which-stage`, `scat set-stage`). `check`, `status`, `guide`, `which-stage`, `set-stage`
and the one-off `migrate-stakeholder` are not refused for the stage, except that, with no stage recorded, `check`
and `status` are refused as the server refuses them.

Exit code 0 when there is no error and no refusal (warnings alone are 0), 1 otherwise, 2 for a command
line that cannot be read. Every command takes `--root` (the vault folder; default: the current directory).
"""

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path

import scat_tools
from scat_tools import draw
from scat_tools.marks import CLAIM_TYPES, KINDS
from scat_tools.ops.names import STUBBABLE
from scat_tools.tbox import TBOX


def _parser() -> argparse.ArgumentParser:
    top = argparse.ArgumentParser(
        prog="scat",
        description="Check and work on a SCAT knowledge-graph vault. Every command has a REPL twin "
        "(`import scat_tools`) that gives the same messages.",
        epilog="Run `scat <command> --help` for a command.",
    )
    sub = top.add_subparsers(dest="command", metavar="<command>", required=True)

    def command(name, summary, twin, parent=sub):
        p = parent.add_parser(
            name,
            help=summary,
            description=summary,
            epilog=f"REPL: {twin}",
            formatter_class=argparse.RawDescriptionHelpFormatter,
        )
        p.add_argument(
            "--root", default=".", help="the vault folder, the one with scat.toml (default: here)"
        )
        p.add_argument(
            "--json",
            action="store_true",
            help="print the result as one JSON document (machine-interface contract), nothing else",
        )
        return p

    def marks(p):
        """The two filters of the analysis views: asked for, never applied on their own."""
        p.add_argument(
            "--claim-type",
            action="append",
            metavar="VALUE",
            help=f"limit the view to narratives with this claim type, one of: {', '.join(CLAIM_TYPES)}; "
            "repeat it for more than one (no filter unless you give it)",
        )
        p.add_argument(
            "--kind",
            action="append",
            metavar="VALUE",
            help=f"limit the view to narratives of this kind, one of: {', '.join(KINDS)}; "
            "repeat it for more than one (no filter unless you give it)",
        )

    scope = "PAGE is a page name or its path from the vault folder; without it, the whole vault"
    p = command(
        "check",
        f"Check the vault against the rules. {scope}. Writes nothing.",
        '`scat_tools.check()`, `scat_tools.check("<page>")`, `scat_tools.check("<page>", neighborhood=True)`',
    )
    p.add_argument("page", nargs="?", metavar="PAGE", help="check this page only")
    p.add_argument(
        "--neighborhood",
        action="store_true",
        help="check PAGE and every page one link away, in either direction",
    )
    p = command(
        "status",
        f"Show each page's status and the counts. {scope}.",
        '`scat_tools.status()`, `scat_tools.status("<page>")`, `scat_tools.status("<page>", neighborhood=True)`',
    )
    p.add_argument("page", nargs="?", metavar="PAGE", help="show this page only")
    p.add_argument(
        "--neighborhood",
        action="store_true",
        help="show PAGE and every page one link away, in either direction",
    )
    command(
        "which-stage",
        "Show the project's stage, from `lifecycle.toml`: who set it, its work, its tools, and each move out of it "
        "with who decides and, for a move that opens by itself, whether it holds now. With no stage recorded it "
        "lists the seven stages. Writes nothing.",
        "`scat_tools.which_stage()`",
    )
    p = command(
        "set-stage",
        "Move the project to the stage TO, signed with the name of the person who said so. Only a move the "
        "current stage lists is made; any other is refused and nothing is written. A move that opens by itself "
        "and does not hold now is reported and still made. Writes `lifecycle.toml`.",
        '`scat_tools.set_stage("<stage>", "<name>")`',
    )
    p.add_argument(
        "--to",
        required=True,
        metavar="STAGE",
        help="the stage to move to: plan, capture, code, synthesise, analyse, report or validate",
    )
    p.add_argument(
        "--by",
        metavar="NAME",
        help="the name of the person who said so; without it the move is refused",
    )
    p = command(
        "set-status",
        "Set a page's status to stub, draft or done.",
        '`scat_tools.set_status("<page-name>", "<status>")`',
    )
    p.add_argument("page", metavar="PAGE", help="the page's name or path")
    p.add_argument("status", metavar="STATUS", help="stub, draft or done")
    command(
        "index",
        "Write the index page `index/<type>.base` of each type that has none. Never rewrites one.",
        "`scat_tools.index()`",
    )
    p = command(
        "stub",
        "Create a stub page: a node (stakeholder, concern, affordance or technology), a narrative, or, where the "
        "vault's attribution mode is required or optional, a contributor page (refused where the mode is disallowed).",
        '`scat_tools.stub("<page-name>", type="<type>")`',
    )
    p.add_argument("name", metavar="NAME", help="the new page's name: a-z, 0-9 and hyphens")
    p.add_argument(
        "--type",
        required=True,
        metavar="TYPE",
        help="the page's type, one of: " + ", ".join(STUBBABLE),
    )
    p = command(
        "stub-links",
        "Create the node pages that the ends of rows link and the vault lacks. PAGE limits it to one page.",
        '`scat_tools.stub_links()`, `scat_tools.stub_links("<page>")`',
    )
    p.add_argument("page", nargs="?", metavar="PAGE", help="look at this page's links only")
    p = command(
        "record-edge",
        "Record an edge: add its row to each narrative named by --told-by that has none, stubbing a "
        "missing node or narrative. Leaves the links as they are. Refuses a narrative that is done.",
        '`scat_tools.record_edge("<type>", "<from>", "<to>", ["<narrative>"], note="<text>")`',
    )
    p.add_argument(
        "type",
        metavar="TYPE",
        help="one of: " + ", ".join(f"{s} ({e.layers_text})" for s, e in TBOX.edge_types.items()),
    )
    p.add_argument("from_node", metavar="FROM", help="the name of the node at the first end")
    p.add_argument("to_node", metavar="TO", help="the name of the node at the second end")
    p.add_argument(
        "--told-by",
        action="append",
        required=True,
        metavar="NARRATIVE",
        help="the narrative that tells the edge; repeat it for each narrative",
    )
    p.add_argument("--note", default="", metavar="TEXT", help="the row's note (default: none)")
    p = command(
        "remove-edge",
        "Remove an edge: delete its rows, from the narratives named by --told-by or, without it, from "
        "every narrative that tells it. Leaves the links. Refuses a narrative that is done.",
        '`scat_tools.remove_edge("<from>", "<to>")`, `scat_tools.remove_edge("<from>", "<to>", ["<narrative>"])`',
    )
    p.add_argument("from_node", metavar="FROM", help="the name of the node at the first end")
    p.add_argument("to_node", metavar="TO", help="the name of the node at the second end")
    p.add_argument(
        "--told-by",
        action="append",
        metavar="NARRATIVE",
        help="remove the rows of this narrative only; repeat it for each narrative",
    )
    p = command(
        "record-statement",
        "Record a statement of NARRATIVE: a path of two or more nodes with one verb between each pair, written as "
        "one item under the page's `Statements` heading with --note on the line under it. Stubs a node page the "
        "vault lacks when a hop says its layer. Refuses a narrative that is done, a verb that is no edge type and a "
        "hop that skips a layer.",
        '`scat_tools.record_statement("<narrative>", ["<a>", "<b>", "<c>"], ["<verb>", "<verb>"], note="<text>")`',
    )
    p.add_argument("narrative", metavar="NARRATIVE", help="the narrative that tells the statement")
    p.add_argument(
        "path",
        nargs="+",
        metavar="PART",
        help="the path, node and verb in turn: A VERB B [VERB C ...]; quote a verb of more than one word. "
        "The verbs: " + ", ".join(e.verb for e in TBOX.edge_types.values()),
    )
    p.add_argument(
        "--note", default="", metavar="TEXT", help="the statement's note (default: none)"
    )
    p = command(
        "remove-statement",
        "Remove statement N of NARRATIVE, with its note. Statements count from 1 in the order the page lists them. "
        "Refuses a narrative that is done.",
        '`scat_tools.remove_statement("<narrative>", <n>)`',
    )
    p.add_argument("narrative", metavar="NARRATIVE", help="the narrative that tells the statement")
    p.add_argument("n", type=int, metavar="N", help="the statement's number, from 1")
    p = command(
        "set-broader",
        "Group node page PAGE under the wider node page given by --under, a page of the same type, by writing "
        "`broader` in PAGE's frontmatter; with --top, make PAGE top-level again. The views read the graph at a "
        "tier by following `broader`. No narrative changes, and one call undoes it. Refuses a page of another "
        "type and a loop.",
        '`scat_tools.set_broader("<page>", "<wider>")`, `scat_tools.set_broader("<page>")`',
    )
    p.add_argument("page", metavar="PAGE", help="the node page to group")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--under", metavar="WIDER", help="the wider node page PAGE sits under")
    g.add_argument("--top", action="store_true", help="make PAGE top-level: remove its `broader`")
    p = command(
        "merge",
        "Synthesise node page A into node page B, two pages of one type, so there is one node: every link to A in "
        "the narratives and node pages becomes a link to B, and A's page is removed. No text is moved: A's body is "
        "not copied (git keeps its history), B's body and description are unchanged, and no link page is made. "
        "A becomes B, never the other way round. Refuses, and writes nothing, for a pair of different types, a "
        "page that is not a node page, or a contributor page that links A. Two rows of one narrative that would tell "
        "one edge become one row, their notes joined by `; `. With --plan it writes nothing and shows what the "
        "merge would do.",
        '`scat_tools.merge("<a>", "<b>")`, `scat_tools.merge("<a>", "<b>", plan=True)`',
    )
    p.add_argument("a", metavar="A", help="the node page that becomes B, and is removed")
    p.add_argument("b", metavar="B", help="the node page that stays")
    p.add_argument(
        "--plan", action="store_true", help="show what the merge would do and write nothing"
    )
    p = command(
        "rename",
        "Give node page A the new name C: the page moves to C, and every link to A in the narratives and node pages, "
        "every `from` and `to` cell of a narrative's table, and the `node` of each link page is rewritten to C. The "
        "title is kept unless --title is given. Refuses, and writes nothing, for a name that is taken (two pages that "
        "are one node are made one by merge), a name that is not legal, a page that is not a node page, or a "
        "contributor page that links A. With --plan it writes nothing and shows what the rename would do.",
        '`scat_tools.rename("<a>", "<c>")`, `scat_tools.rename("<a>", "<c>", plan=True)`',
    )
    p.add_argument("a", metavar="A", help="the node page to rename")
    p.add_argument("c", metavar="C", help="its new name: a-z, 0-9 and hyphens")
    p.add_argument("--title", metavar="TITLE", help="also set the page's title (default: keep it)")
    p.add_argument(
        "--plan", action="store_true", help="show what the rename would do and write nothing"
    )
    p = command(
        "link-page",
        "Create the optional link page for one narrative's account of one node: a page with the two links and room for "
        "notes. Nothing requires it. Refuses, and writes nothing, when the narrative or the node does not exist or "
        "the node is not an end of a row of the narrative. An existing page is never written.",
        '`scat_tools.link_page("<narrative>", "<node>")`',
    )
    p.add_argument("narrative", metavar="NARRATIVE", help="the narrative's name")
    p.add_argument(
        "node", metavar="NODE", help="the name of a stakeholder, concern, affordance or technology"
    )
    p = command(
        "migrate-stakeholder",
        "Move a vault that still names the S layer `group` to the stakeholder, once: rename the folder `group/` to "
        "`stakeholder/`, rewrite `type: group` to `type: stakeholder` in each page, replace `index/group.base`, and "
        "move `stakeholder_group_cap` into the `stakeholder` entry of the `[caps]` table in `scat.toml`. It changes "
        "no other text. Run twice, it reports `unchanged`. Refuses, and writes nothing, when `group/` and "
        "`stakeholder/` both exist. With --plan it writes nothing and shows what it would do.",
        "`scat_tools.migrate_stakeholder()`, `scat_tools.migrate_stakeholder(plan=True)`",
    )
    p.add_argument(
        "--plan", action="store_true", help="show what the migration would do and write nothing"
    )
    p = command(
        "where-used",
        "Show where node page A is used: each narrative or node page that links A, with every link and every Edges "
        "told row that names A, and the link pages of A. It is what you read to split A in two, or to move detail "
        "out of it. Writes nothing.",
        '`scat_tools.where_used("<a>")`',
    )
    p.add_argument("a", metavar="A", help="the node page to look up")
    scope = "Writes nothing"
    p = command(
        "fingerprint",
        "Show a narrative's fingerprint: its nodes by layer and the edges its rows tell; with "
        f"--candidates, also the candidates (pairs the account links that no row joins). NARRATIVE is a name; without it, every narrative. {scope}.",
        '`scat_tools.fingerprint()`, `scat_tools.fingerprint("<narrative>", candidates=True)`',
    )
    p.add_argument("narrative", nargs="?", metavar="NARRATIVE", help="show this narrative only")
    p.add_argument(
        "--candidates",
        action="store_true",
        help="also show the candidates: pairs of nodes the account links that no row joins",
    )
    marks(p)
    p = command(
        "edges",
        f"Show every edge of one type, with the narratives that tell it and its status. {scope}.",
        '`scat_tools.edge_table("<type>")`',
    )
    p.add_argument(
        "type",
        metavar="TYPE",
        help="one of: " + ", ".join(f"{s} ({e.layers_text})" for s, e in TBOX.edge_types.items()),
    )
    marks(p)
    p = command(
        "layered",
        "Show the layered view: the union of the fingerprints of the narratives named by --narrative, "
        "or, without it, of every narrative; with --candidates, also the candidates (pairs the account links that no row joins). "
        f"{scope}.",
        '`scat_tools.layered()`, `scat_tools.layered(["<narrative>"], candidates=True)`',
    )
    p.add_argument(
        "--narrative",
        action="append",
        metavar="NARRATIVE",
        help="include this narrative; repeat it for each narrative",
    )
    p.add_argument(
        "--candidates",
        action="store_true",
        help="also show the candidates: pairs of nodes the account links that no row joins",
    )
    marks(p)
    p = command(
        "trace",
        "Follow edges from a node: up toward the stakeholders, down toward the technologies, or both. "
        f"The node itself is left out. {scope}.",
        '`scat_tools.trace("<node>")`, `scat_tools.trace("<node>", "<direction>")`',
    )
    p.add_argument(
        "node", metavar="NODE", help="the name of a stakeholder, concern, affordance or technology"
    )
    p.add_argument(
        "--direction",
        default="both",
        metavar="DIRECTION",
        help="up, down or both (default: both)",
    )
    marks(p)
    p = command(
        "evidence",
        "Show everything the vault says of one node page: the narratives that link it, each with the "
        "paragraph around every link and the linking sentence between >> and <<; its edges with the "
        f"narratives that tell them; and its adjacent nodes by layer. {scope}.",
        '`scat_tools.evidence("<node>")`',
    )
    p.add_argument(
        "node", metavar="NODE", help="the name of a stakeholder, concern, affordance or technology"
    )
    marks(p)
    p = command(
        "review",
        "Show where to look next: every pair of node pages of one type that share a twin row (one narrative tells "
        "the same edge type for both to one other node) or an adjacent node, the pairs with the most shared "
        "adjacent nodes first, with the count, the twin rows, the shared nodes and the link texts coders used. "
        "--node-type keeps the pairs of one type; --node keeps the pairs that include one page. A "
        f"prompt to read, not a finding. {scope}.",
        '`scat_tools.review()`, `scat_tools.review(node_type="concern")`, `scat_tools.review(node="<node>")`',
    )
    p.add_argument(
        "--node-type",
        metavar="TYPE",
        help="only the pairs of this type: stakeholder, concern, affordance or technology",
    )
    p.add_argument("--node", metavar="NODE", help="only the pairs that include this node page")
    p = command(
        "recurrence",
        "Show how often each node and edge recurs: for every node the number of narratives whose rows end at it "
        "and of stakeholders that reach it; for every edge the number of narratives that tell it and of "
        "stakeholders that reach its first end. A count of zero or one is marked a singleton. "
        f"{scope}.",
        '`scat_tools.recurrence()`, `scat_tools.recurrence(claim_type="actual")`',
    )
    marks(p)
    command(
        "attribution",
        "Show the narratives by contributor: each contributor page with the narratives that name it, and "
        "the narratives that name none. Refuses where the vault's attribution mode is disallowed. "
        f"{scope}.",
        "`scat_tools.attribution()`",
    )
    p = command(
        "export-edges",
        "Write each edge table to DIR as `<type>.csv` and `<type>.md`. Overwrites a file only when its "
        "content differs; makes DIR if it is not there. Refuses where `scat edges` would, and then writes "
        "nothing. With `--index`, writes the index of the edges inside the vault instead.",
        '`scat_tools.export_edges("<dir>")`',
    )
    p.add_argument("--out", metavar="DIR", help="the folder the tables go in (no default)")
    p.add_argument(
        "--index",
        action="store_true",
        help="in place of the tables, index the edges in the vault: a Base for each edge type in `index/edges`, "
        "and under `index/edges/notes` a generated note for each edge, for the Base to list. Off unless asked for",
    )
    p = command(
        "guide",
        "Show the guide of a lifecycle stage (plan, capture, code, synthesise, analyse, report or validate), or, without "
        "STAGE, the index of the stages and their moves. Needs no vault. Writes nothing.",
        '`scat_tools.guide()`, `scat_tools.guide("<stage>")`',
    )
    p.add_argument("stage", nargs="?", metavar="STAGE", help="the stage; without it, the index")
    drawing = sub.add_parser(
        "draw",
        help="Draw a view as an image (needs the extra `draw`): `.png` or `.svg`.",
        description="Draw a view as an image in columns by layer. Needs the extra `draw`: "
        '`pip install "scat-tools[draw]"`. The only write is the image file you name with --out.',
        epilog="REPL: `from scat_tools import draw`, then `draw.fingerprint(...)`, `draw.layered(...)` or `draw.trace(...)`",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    which = drawing.add_subparsers(dest="drawing", metavar="<drawing>", required=True)
    out_help = "the image file to write, ending in `.png` or `.svg` (no default)"
    p = command(
        "fingerprint",
        "Draw a narrative's fingerprint: its nodes and edges in four columns, one per layer; with --candidates, the "
        "candidates dashed. Refuses where `scat fingerprint` would, and then writes nothing.",
        '`draw.fingerprint("<narrative>", candidates=True).save("<file>")`',
        which,
    )
    p.add_argument("narrative", metavar="NARRATIVE", help="the narrative's name")
    p.add_argument(
        "--candidates",
        action="store_true",
        help="also draw the candidates: pairs the account links that no row joins, dashed",
    )
    marks(p)
    p.add_argument("--out", required=True, metavar="FILE", help=out_help)
    p = command(
        "layered",
        "Draw the layered view of the narratives named by --narrative or, without it, of every "
        "narrative; with --candidates, the candidates dashed. Refuses where `scat layered` "
        "would, and then writes nothing.",
        '`draw.layered().save("<file>")`, `draw.layered(["<narrative>"], candidates=True).save("<file>")`',
        which,
    )
    p.add_argument(
        "--narrative",
        action="append",
        metavar="NARRATIVE",
        help="include this narrative; repeat it for each narrative",
    )
    p.add_argument(
        "--candidates",
        action="store_true",
        help="also draw the candidates: pairs the account links that no row joins, dashed",
    )
    marks(p)
    p.add_argument("--out", required=True, metavar="FILE", help=out_help)
    p = command(
        "trace",
        "Draw what a node reaches: up toward the stakeholders, down toward the technologies, or both, with the "
        "node itself in its column. Refuses where `scat trace` would, and then writes nothing.",
        '`draw.trace("<node>").save("<file>")`, `draw.trace("<node>", "<direction>").save("<file>")`',
        which,
    )
    p.add_argument(
        "node", metavar="NODE", help="the name of a stakeholder, concern, affordance or technology"
    )
    p.add_argument(
        "--direction",
        default="both",
        metavar="DIRECTION",
        help="up, down or both (default: both)",
    )
    marks(p)
    p.add_argument("--out", required=True, metavar="FILE", help=out_help)
    return top


def _marks(args: argparse.Namespace) -> dict:
    """The filters the person gave, as the keyword arguments of a view; none given, none passed."""
    return {"claim_type": args.claim_type, "kind": args.kind}


def run(args: argparse.Namespace):
    root = args.root
    match args.command:
        case "check":
            return scat_tools.check(args.page, neighborhood=args.neighborhood, root=root)
        case "status":
            return scat_tools.status(args.page, neighborhood=args.neighborhood, root=root)
        case "set-status":
            return scat_tools.set_status(args.page, args.status, root=root)
        case "index":
            return scat_tools.index(root=root)
        case "stub":
            return scat_tools.stub(args.name, args.type, root=root)
        case "record-edge":
            return scat_tools.record_edge(
                args.type, args.from_node, args.to_node, args.told_by, args.note, root=root
            )
        case "record-statement":
            return scat_tools.record_statement(
                args.narrative, args.path[0::2], args.path[1::2], args.note, root=root
            )
        case "remove-statement":
            return scat_tools.remove_statement(args.narrative, args.n, root=root)
        case "remove-edge":
            return scat_tools.remove_edge(args.from_node, args.to_node, args.told_by, root=root)
        case "set-broader":
            return scat_tools.set_broader(args.page, None if args.top else args.under, root=root)
        case "merge":
            return scat_tools.merge(args.a, args.b, plan=args.plan, root=root)
        case "migrate-stakeholder":
            return scat_tools.migrate_stakeholder(plan=args.plan, root=root)
        case "rename":
            return scat_tools.rename(args.a, args.c, title=args.title, plan=args.plan, root=root)
        case "link-page":
            return scat_tools.link_page(args.narrative, args.node, root=root)
        case "where-used":
            return scat_tools.where_used(args.a, root=root)
        case "stub-links":
            return scat_tools.stub_links(args.page, root=root)
        case "fingerprint":
            return scat_tools.fingerprint(
                args.narrative, candidates=args.candidates, root=root, **_marks(args)
            )
        case "edges":
            return scat_tools.edge_table(args.type, root=root, **_marks(args))
        case "layered":
            return scat_tools.layered(
                args.narrative, candidates=args.candidates, root=root, **_marks(args)
            )
        case "trace":
            return scat_tools.trace(args.node, args.direction, root=root, **_marks(args))
        case "evidence":
            return scat_tools.evidence(args.node, root=root, **_marks(args))
        case "review":
            return scat_tools.review(node_type=args.node_type, node=args.node, root=root)
        case "recurrence":
            return scat_tools.recurrence(root=root, **_marks(args))
        case "attribution":
            return scat_tools.attribution(root=root)
        case "export-edges":
            return scat_tools.export_edges(args.out, index=args.index, root=root)
        case "guide":
            return scat_tools.guide(args.stage)
        case "which-stage":
            return scat_tools.which_stage(root=root)
        case "set-stage":
            return scat_tools.set_stage(args.to, args.by, root=root)
        case "draw":
            match args.drawing:
                case "fingerprint":
                    made = draw.fingerprint(
                        args.narrative, candidates=args.candidates, root=root, **_marks(args)
                    )
                case "layered":
                    made = draw.layered(
                        args.narrative, candidates=args.candidates, root=root, **_marks(args)
                    )
                case "trace":
                    made = draw.trace(args.node, args.direction, root=root, **_marks(args))
            return made.save(args.out) if isinstance(made, draw.Drawing) else made
    raise AssertionError(args.command)  # argparse requires a command


# Commands the stage does not gate: the stage commands, the guide (it needs no vault) and the one-off migration
# of an old vault, which may come before any `lifecycle.toml`. Every other command is a tool of the lifecycle.
UNGATED = ("guide", "which-stage", "set-stage", "migrate-stakeholder")
_TOOL = {"edges": "edge_table"}


def _tool(args: argparse.Namespace) -> str:
    """The lifecycle's name for the tool a command runs."""
    name = args.drawing if args.command == "draw" else args.command
    return _TOOL.get(name, name.replace("-", "_"))


def stage_refusal(args: argparse.Namespace):
    """The refusal the vault's stage gives for this command, or None: the same one the MCP server gives."""
    if args.command in UNGATED:
        return None
    from scat_tools.mcp_server import stage  # needs no `mcp`

    return stage.refusal_for(Path(args.root), _tool(args))


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    if args.command == "export-edges" and bool(args.out) == args.index:
        parser.error(
            "export-edges needs one of `--out DIR` (the tables) or `--index` (the index in the vault)"
        )
    result = stage_refusal(args)
    if result is None:
        result = run(args)
    if args.json:
        print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
    else:
        print(result)
    return 0 if result.ok else 1


if __name__ == "__main__":
    sys.exit(main())

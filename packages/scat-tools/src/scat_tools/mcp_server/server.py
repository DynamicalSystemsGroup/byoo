"""The tools, prompts and resource of the MCP server: one tool per operation of the tool, one vault, and it decides nothing.

Each tool returns `to_dict()` of the call it wraps (the machine-interface document). A refusal is a result,
not an exception. Nothing here writes a vault except the tool's own operations.
"""

from pathlib import Path
from typing import Any

import pydantic_core
from byoo.process import Refusal
from mcp.server.fastmcp import FastMCP, Image
from mcp.types import CallToolResult, TextContent

import scat_tools
from scat_tools import draw, views
from scat_tools.mcp_server import prompts, reader, stage
from scat_tools.ops.result import refused, stamp
from scat_tools.process import instance as process_instance
from scat_tools.tbox import TBOX
from scat_tools.vault import read_statements_only

CITE = prompts.CITE
VIEWS_FOLDER = "views"
OUTPUTS = ("table", "plot", "both")
FORMATS = ("png", "svg")
_OWN = f"The CLI tools own conformance, the human user owns interpretation, the AI assistant decides nothing ({CITE}). "


def _not_permitted(page: str, no: Refusal):
    """The refusal the base issued for the assistant, in SCAT's words (the rule carries them)."""
    return refused("set-status", page, no.detail.reason, f"{no.detail.remedy} (see {CITE}, A7)")


def build(vault: str | Path, **settings) -> FastMCP:
    """The server for the vault folder `vault`, read afresh on each call. `settings` go to FastMCP (host, port)."""
    root = Path(vault)
    mcp = FastMCP("scat-tools", **settings)

    def _text(doc: dict[str, Any]) -> TextContent:
        return TextContent(
            type="text", text=pydantic_core.to_json(doc, fallback=str, indent=2).decode()
        )

    def _as_doc(doc: dict[str, Any]) -> CallToolResult:
        """The document as a tool result: its text, and the same document as structured content."""
        return CallToolResult(content=[_text(doc)], structuredContent=doc)

    def _doc(result) -> dict[str, Any]:
        """The document of a result, with the vault's attribution mode (every result reports it)."""
        return stamp(result, root).to_dict()

    @mcp.tool(
        description=_OWN
        + "Check the whole vault; or one page (`page`: a name or a path); or a page and every page one link "
        "away (`neighborhood`, needs `page`). Writes nothing. The check tests structure only: a clean check "
        "does not mean a narrative is correct. Returns the check document."
    )
    def check(page: str | None = None, neighborhood: bool = False) -> dict[str, Any]:
        return _doc(scat_tools.check(page, neighborhood=neighborhood, root=root))

    @mcp.tool(
        description=_OWN
        + "Show each page's status and the counts: the vault, one page, or a page and every page one link "
        "away (`neighborhood`). Writes nothing. Returns the status document."
    )
    def status(page: str | None = None, neighborhood: bool = False) -> dict[str, Any]:
        return _doc(scat_tools.status(page, neighborhood=neighborhood, root=root))

    @mcp.tool(
        description=_OWN
        + "Set a page's status to `stub` or `draft`. Refused when the new status is `done` and refused "
        "when the page is `done` now: the coder sets `done`, and moves a page out of it, in Obsidian "
        "(A7). Returns the operation document."
    )
    def set_status(page: str, status: str) -> dict[str, Any]:
        perms = process_instance.permissions()
        no = perms.check(process_instance.ASSISTANT, process_instance.SET_STATUS, status=status)
        if isinstance(no, Refusal):
            return _doc(_not_permitted(page, no))
        now = scat_tools.status(page, root=root)
        if now.ok:
            for r in getattr(now, "rows", ()):
                no = perms.check(
                    process_instance.ASSISTANT, process_instance.SET_STATUS, from_status=r.status
                )
                if isinstance(no, Refusal):
                    return _doc(_not_permitted(page, no))
        return _doc(scat_tools.set_status(page, status, root=root))

    @mcp.tool(
        description=_OWN
        + "Create a stub page of `type` (stakeholder, concern, affordance, technology, narrative, or contributor "
        "where the vault's attribution mode is required or optional) named `name` "
        "(a-z, 0-9 and hyphens). Writes a stub only, never a narrative's text (A8). Returns the operation "
        "document."
    )
    def stub(name: str, type: str) -> dict[str, Any]:
        return _doc(scat_tools.stub(name, type, root=root))

    @mcp.tool(
        description=_OWN
        + "Create the node pages that links in the vault (or in one `page`) name and the vault lacks. "
        "Returns the operation document."
    )
    def stub_links(page: str | None = None) -> dict[str, Any]:
        return _doc(scat_tools.stub_links(page, root=root))

    @mcp.tool(
        description=_OWN
        + "Group node page `page` under the wider node page `under`, a page of the same type (make it with `stub` "
        "when the vault lacks it); with no `under`, make `page` top-level again. This is how codes are "
        "consolidated: narrow nodes keep what each narrative said, and the views read the graph at a tier (`plot` "
        "with `tier`, `categories`). No narrative changes, and one call undoes it. Refuses a page of another type "
        "and a loop. Returns the operation document."
    )
    def set_broader(page: str, under: str | None = None) -> dict[str, Any]:
        return _doc(scat_tools.set_broader(page, under, root=root))

    @mcp.tool(
        description=_OWN
        + "Record a statement of `narrative`: a path of two or more `nodes` with one of `verbs` between each pair "
        "(nodes `[a, b, c]`, verbs `[holds, is addressed by]` reads `a holds b is addressed by c`), with `note` "
        "under it. The verbs: "
        + ", ".join(e.verb for e in TBOX.edge_types.values())
        + ". Stubs a node page the "
        "vault lacks when a hop says its layer. Refuses a narrative that is `done`, and a hop that skips a layer: "
        "then it names nodes that could sit between. Returns the operation document."
    )
    def record_statement(
        narrative: str, nodes: list[str], verbs: list[str], note: str = ""
    ) -> dict[str, Any]:
        return _doc(scat_tools.record_statement(narrative, nodes, verbs, note, root=root))

    @mcp.tool(
        description=_OWN
        + "Remove statement number `n` of `narrative`, with its note. Statements count from 1 in the order the "
        "page lists them (`narrative` shows them numbered). Refuses a narrative that is `done`. Returns the "
        "operation document."
    )
    def remove_statement(narrative: str, n: int) -> dict[str, Any]:
        return _doc(scat_tools.remove_statement(narrative, n, root=root))

    @mcp.tool(
        description=_OWN
        + "Record an edge of `type` from node `from_node` to node `to_node`: adds its row to each narrative in "
        "`told_by` (never hand-write a row, A9), stubbing what is missing. Refuses a narrative that is "
        "`done`; the coder sets it back to `draft` in Obsidian. Returns the operation document."
    )
    def record_edge(
        type: str, from_node: str, to_node: str, told_by: list[str], note: str = ""
    ) -> dict[str, Any]:
        return _doc(scat_tools.record_edge(type, from_node, to_node, told_by, note, root=root))

    @mcp.tool(
        description=_OWN
        + "Remove an edge between `from_node` and `to_node`: deletes its rows from the narratives in "
        "`told_by`, or from every narrative that tells it. Refuses a narrative that is `done`; the coder "
        "sets it back to `draft` in Obsidian. Returns the operation document."
    )
    def remove_edge(
        from_node: str, to_node: str, told_by: list[str] | None = None
    ) -> dict[str, Any]:
        return _doc(scat_tools.remove_edge(from_node, to_node, told_by, root=root))

    @mcp.tool(
        description=_OWN
        + "Show the plan of making node page `a` into node page `b` (two pages of one type, one node): the files "
        "that would change, the links that would be rewritten, the `done` narratives whose text would change, "
        "or why it is refused. A merge moves no text: `a`'s body is not copied. Writes nothing. Applying a "
        "merge is refused here (`plan` false): the coder runs `scat merge a b`. Returns the operation document."
    )
    def merge(a: str, b: str, plan: bool = True) -> dict[str, Any]:
        if not isinstance(a, str) or not isinstance(b, str):
            return _doc(
                refused(
                    "merge", repr((a, b)), "a page is named by a string", "pass the two page names"
                )
            )
        if plan is not True:
            return _doc(
                refused(
                    "merge",
                    f"{a} and {b}",
                    "this server never applies a merge: that is the coder's act",
                    f"the coder looks at the plan, then runs `scat merge {a} {b}` (see {CITE})",
                )
            )
        return _doc(scat_tools.merge(a, b, plan=True, root=root))

    @mcp.tool(
        description=_OWN
        + "Show the plan of giving node page `a` the new name `c`: the page that would move, every link and "
        "table row that would be rewritten, the `done` narratives whose text would change, or why it is "
        "refused (a name that is taken is a merge). Writes nothing. Applying a rename is refused here (`plan` "
        "false): the coder runs `scat rename a c`. Returns the operation document."
    )
    def rename(a: str, c: str, plan: bool = True) -> dict[str, Any]:
        if not isinstance(a, str) or not isinstance(c, str):
            return _doc(
                refused(
                    "rename",
                    repr((a, c)),
                    "a page is named by a string",
                    "pass the page's two names",
                )
            )
        if plan is not True:
            return _doc(
                refused(
                    "rename",
                    f"{a} and {c}",
                    "this server never applies a rename: that is the coder's act",
                    f"the coder looks at the plan, then runs `scat rename {a} {c}` (see {CITE})",
                )
            )
        return _doc(scat_tools.rename(a, c, plan=True, root=root))

    @mcp.tool(
        description=_OWN
        + "Show where node page `a` is used: the narratives and node pages that link it, with every link and "
        "every Edges told row that names it, and its link pages. It is what the coder reads to split the page "
        "or to move detail out of it. Writes nothing. Returns the operation document."
    )
    def where_used(a: str) -> dict[str, Any]:
        if not isinstance(a, str):
            return _doc(
                refused("where-used", repr(a), "a page is named by a string", "pass the page name")
            )
        return _doc(scat_tools.where_used(a, root=root))

    @mcp.tool(
        description=_OWN
        + "Create the optional link page for one `narrative`'s account of one `node`: a page with the two links "
        "and room for notes, which the coder writes. Nothing requires one. Refuses when the node is no end of "
        "a row of the narrative. Writes the empty page only, never a note (A8). Returns the operation document."
    )
    def link_page(narrative: str, node: str) -> dict[str, Any]:
        return _doc(scat_tools.link_page(narrative, node, root=root))

    @mcp.tool(
        description=_OWN
        + "Write the index page of each type that has none. Never rewrites one. Returns the operation document."
    )
    def index() -> dict[str, Any]:
        return _doc(scat_tools.index(root=root))

    def _view(run, output: str, fmt: str) -> CallToolResult:
        """Run a view's query once; give back what `output` asks of that one result, or the refusal document."""
        if output not in OUTPUTS:
            return _as_doc(
                _doc(
                    refused(
                        "view",
                        f"output {output!r}",
                        "a view is returned as `table`, `plot` or `both`",
                        "pass `output` as `table` (the default), `plot` or `both`",
                    )
                )
            )
        if fmt not in FORMATS:
            return _as_doc(
                _doc(
                    refused(
                        "view",
                        f"format {fmt!r}",
                        "a plot is returned as `png` or `svg`",
                        "pass `format` as `png` (the default) or `svg`",
                    )
                )
            )
        result = run()
        table = _doc(result)
        if output == "table" or not isinstance(result, views.View):
            return _as_doc(table)
        drawing = draw.render(result)
        if not isinstance(drawing, draw.Drawing):
            return _as_doc(_doc(drawing))
        plot = (
            Image(data=drawing.png(), format="png").to_image_content()
            if fmt == "png"
            else TextContent(type="text", text=drawing.svg())
        )
        content = [plot] if output == "plot" else [plot, _text(table)]
        return CallToolResult(content=content)

    ask = (
        " `claim_type` (actual, hypothetical or unclassified) and `kind` (scenario or architecture), each a list of "
        "values, limit it to narratives with one of them, and the document says which filter it applied and which "
        "narratives it left out; with neither, nothing is filtered. Ask only when the person asks."
    )
    same = (
        "`output` is `table` (the view document, the default), `plot` (the picture `scat draw` and the notebook "
        "make) or `both` (the plot, then the table); `format` is `png` (an image, the default) or `svg` (text) "
        "and applies to the plot. One call runs the query once and renders from that one result. A refusal is "
        "returned as the document, never an image."
    )

    @mcp.tool(
        description=_OWN
        + "View: a narrative's fingerprint (its nodes by layer and the edges its rows tell; with `candidates` "
        "true, also the candidates); without `narrative`, every narrative (a plot needs one). Writes "
        "nothing. " + same + ask
    )
    def fingerprint(
        narrative: str | None = None,
        candidates: bool = False,
        output: str = "table",
        format: str = "png",
        claim_type: list[str] | None = None,
        kind: list[str] | None = None,
    ) -> CallToolResult:
        return _view(
            lambda: scat_tools.fingerprint(
                narrative, candidates=candidates, claim_type=claim_type, kind=kind, root=root
            ),
            output,
            format,
        )

    @mcp.tool(
        description=_OWN
        + "View: every edge of one `type` (holds, addressed-by or provided-by), with the narratives that tell "
        "it and its status. Writes nothing. Returns the view document." + ask
    )
    def edge_table(
        type: str, claim_type: list[str] | None = None, kind: list[str] | None = None
    ) -> dict[str, Any]:
        return _doc(scat_tools.edge_table(type, claim_type=claim_type, kind=kind, root=root))

    @mcp.tool(
        description=_OWN
        + "View: the layered view, the union of the fingerprints of `narratives`, or of every narrative; with "
        "`candidates` true, also the candidates (pairs the account links, no row joins), each marked with its narrative. It lists "
        "the orphans (node pages no row tells). Writes nothing. " + same + ask
    )
    def layered(
        narratives: list[str] | None = None,
        candidates: bool = False,
        output: str = "table",
        format: str = "png",
        claim_type: list[str] | None = None,
        kind: list[str] | None = None,
    ) -> CallToolResult:
        return _view(
            lambda: scat_tools.layered(
                narratives, candidates=candidates, claim_type=claim_type, kind=kind, root=root
            ),
            output,
            format,
        )

    @mcp.tool(
        description=_OWN
        + "View: follow edges from `node` up toward the stakeholders, down toward the technologies, or both "
        "(`direction`: up, down or both). Writes nothing. " + same + ask
    )
    def trace(
        node: str,
        direction: str = "both",
        output: str = "table",
        format: str = "png",
        claim_type: list[str] | None = None,
        kind: list[str] | None = None,
    ) -> CallToolResult:
        return _view(
            lambda: scat_tools.trace(node, direction, claim_type=claim_type, kind=kind, root=root),
            output,
            format,
        )

    @mcp.tool(
        description=_OWN
        + "View: everything the vault says of one `node` (a stakeholder, concern, affordance or technology page): "
        "the narratives that link it with the paragraph around each link and the linking sentence marked, "
        "its edges with the narratives that tell them and each row's note, and its adjacent nodes by "
        "layer. Writes nothing. Returns the view document." + ask
    )
    def evidence(
        node: str, claim_type: list[str] | None = None, kind: list[str] | None = None
    ) -> dict[str, Any]:
        return _doc(scat_tools.evidence(node, claim_type=claim_type, kind=kind, root=root))

    @mcp.tool(
        description=_OWN
        + "View: where to look next. Every pair of node pages of one type that share a twin row or an adjacent "
        "node, the pairs with the most shared adjacent nodes first, each with the count, the twin rows, the "
        "shared adjacent nodes and the link texts coders used. A prompt to read, not a finding. With "
        "`node_type` (stakeholder, concern, affordance or technology), only the pairs of that type; with "
        "`node`, only the pairs that include that node page. Writes nothing. Returns the view document."
    )
    def review(node_type: str | None = None, node: str | None = None) -> dict[str, Any]:
        return _doc(scat_tools.review(node_type=node_type, node=node, root=root))

    @mcp.tool(
        description=_OWN
        + "View: how often each node and edge recurs. For every node, how many narratives have a row that ends "
        "at it and how many stakeholders reach it; for every edge, how many narratives tell it and how many "
        "stakeholders reach its first end; a count of zero or one is marked a singleton. Writes nothing. "
        "Returns the view document." + ask
    )
    def recurrence(
        claim_type: list[str] | None = None, kind: list[str] | None = None
    ) -> dict[str, Any]:
        return _doc(scat_tools.recurrence(claim_type=claim_type, kind=kind, root=root))

    @mcp.tool(
        description=_OWN
        + "View: the narratives by contributor, each contributor page with the narratives that name it, and "
        "the narratives that name none. Refused where the vault's attribution mode is disallowed. Writes "
        "nothing. Returns the view document."
    )
    def attribution() -> dict[str, Any]:
        return _doc(scat_tools.attribution(root=root))

    @mcp.tool(
        description=_OWN
        + f"Write the edge tables as CSV and Markdown view files into `{VIEWS_FOLDER}/` of the vault "
        f"(or a folder under it, `folder`), through the tool's export operation only. Refuses where "
        f"edge_table would. Returns the operation document."
    )
    def export_edges(folder: str = VIEWS_FOLDER) -> dict[str, Any]:
        parts = Path(folder).parts
        out = (root / folder).resolve()
        inside = (
            out == (root.resolve() / VIEWS_FOLDER) or (root.resolve() / VIEWS_FOLDER) in out.parents
        )
        if (
            Path(folder).is_absolute()
            or ".." in parts
            or not parts
            or parts[0] != VIEWS_FOLDER
            or not inside
        ):
            return _doc(
                refused(
                    "export-edges",
                    folder,
                    f"view files go in `{VIEWS_FOLDER}/` of the vault, and nowhere else",
                    f"use `{VIEWS_FOLDER}` or a folder under it, such as `{VIEWS_FOLDER}/v1`",
                )
            )
        return _doc(scat_tools.export_edges(root / folder, root=root))

    @mcp.prompt(
        name="code-a-narrative",
        description=f"The coding loop for one narrative; done is the coder's ({CITE}).",
    )
    def code_a_narrative(narrative: str = "(the coder will name it)") -> str:
        return prompts.CODE_A_NARRATIVE.format(narrative=narrative)

    @mcp.prompt(
        name="explain-a-problem",
        description=f"Explain a problem the tool reported, quoting it as reported ({CITE}).",
    )
    def explain_a_problem(problem: str = "(the problem the coder points at)") -> str:
        return prompts.EXPLAIN_A_PROBLEM.format(problem=problem)

    @mcp.prompt(
        name="review-before-done",
        description=f"Review a narrative before the coder sets it to done ({CITE}).",
    )
    def review_before_done(narrative: str = "(the coder will name it)") -> str:
        return prompts.REVIEW_BEFORE_DONE.format(narrative=narrative)

    @mcp.prompt(
        name="draft-a-node-page",
        description=f"Draft one node page as text for the coder to write in ({CITE}).",
    )
    def draft_a_node_page(node: str = "(the coder will name it)") -> str:
        return prompts.DRAFT_A_NODE_PAGE.format(node=node)

    @mcp.prompt(
        name="fill-in-node-pages",
        description=f"Walk the stub node pages, one page per step, each handed back ({CITE}).",
    )
    def fill_in_node_pages() -> str:
        return prompts.FILL_IN_NODE_PAGES

    @mcp.prompt(
        name="look-for-duplicates",
        description=f"Walk the pairs of pages that may be one node, one proposal per step, each handed back ({CITE}).",
    )
    def look_for_duplicates() -> str:
        return prompts.LOOK_FOR_DUPLICATES

    @mcp.resource(
        "scat://assistant-rules",
        name="assistant-rules",
        description=f"What the assistant may and may not do ({CITE}).",
        mime_type="text/plain",
    )
    def assistant_rules() -> str:
        return prompts.RULES

    if read_statements_only(
        root
    ):  # a row of an `Edges told` table tells no edge here: offer the statement tools only
        for name in ("record_edge", "remove_edge"):
            mcp._tool_manager._tools.pop(name, None)
    reader.register(mcp, root)
    for name in (
        reader.TOOLS
    ):  # on the coder's server the reading tools say who owns what, as every tool does
        tool = mcp._tool_manager._tools[name]
        tool.description = _OWN + tool.description
    stage.apply(mcp, root)
    return mcp

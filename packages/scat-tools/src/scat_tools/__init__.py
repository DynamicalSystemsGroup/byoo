"""scat_tools: check and work on a SCAT knowledge-graph vault from the Python REPL.

    import scat_tools

    scat_tools.check()                     # the whole vault in the current directory
    scat_tools.check("concern/x.md")       # one page (a name or a path)
    scat_tools.check("x", neighborhood=True)
    scat_tools.status()                    # the same three scopes, for status
    scat_tools.set_status("x", "draft")
    scat_tools.index()
    scat_tools.stub("x", type="concern")
    scat_tools.stub_links()                # or stub_links("x")
    scat_tools.record_statement("narrative-name", ["a", "b", "c"], ["holds", "is addressed by"], note="")
    scat_tools.remove_statement("narrative-name", 2)   # the narrative's second statement
    scat_tools.record_edge("holds", "a", "b", ["narrative-name"], note="")   # a row of an `Edges told` table
    scat_tools.set_broader("a", "wider")   # group node page a under a wider node of its type; set_broader("a") makes it top-level
    scat_tools.merge("a", "b", plan=True)  # make node page a into b (plan=False applies it); where_used("a")
    scat_tools.rename("a", "c", plan=True) # give node page a the name c, rewriting every link and row (plan=False applies it)
    scat_tools.link_page("narrative", "node")  # the optional page for one narrative's account of one node
    scat_tools.migrate_stakeholder()       # once, for a vault that still names the S layer `group` (plan=True shows it)
    scat_tools.remove_edge("a", "b")       # or remove_edge("a", "b", ["narrative-name"])
    scat_tools.load()                      # the knowledge graph, derived from the pages
    scat_tools.fingerprint("narrative-name")   # views: also edge_table("holds"), layered(), trace("node")
    scat_tools.evidence("node")            # one node: its narratives, paragraphs, edges and adjacent nodes
    scat_tools.recurrence()                # how many narratives and stakeholders reach each node and edge
    scat_tools.review()                    # pairs of pages that share a twin row or an adjacent node (node_type=, node= narrow it)
    scat_tools.attribution()               # narratives by contributor (where the vault's mode allows attribution)
    scat_tools.export_edges("tables")      # the edge tables, as CSV and Markdown, into this folder
    scat_tools.guide("code")               # a lifecycle stage's guide (no stage: the index); no vault needed
    scat_tools.which_stage()               # the project's stage, from `lifecycle.toml`, and its exits
    scat_tools.set_stage("synthesise", "Ada")  # a move the stage lists, signed with the name of the person who said so

The functions above do not look at the project's stage: the REPL is a library. The `scat` command does: it refuses a
command the stage does not offer, as the MCP server does (`scat which-stage`, `scat set-stage`).

Each call takes `root=` (the vault folder; default: the current directory) and returns an object whose
`str()` is the message the `scat` command prints, and which prints as that message. `.ok` is False when
there is an error or a refusal (warnings alone leave it True): it is what the command's exit code is.
"""

from pathlib import Path

from scat_tools.checks import Report, check_neighborhood, check_page, check_vault
from scat_tools.contract import SCHEMA_VERSION
from scat_tools.evidence import evidence
from scat_tools.export import export_edges
from scat_tools.graph import Graph
from scat_tools.graph import load as _load
from scat_tools.guides import guide
from scat_tools.ops import (
    EdgeResult,
    StatusReport,
    index,
    link_page,
    merge,
    migrate_stakeholder,
    record_edge,
    record_statement,
    remove_edge,
    remove_statement,
    rename,
    set_broader,
    set_status,
    stub,
    stub_links,
    where_used,
)
from scat_tools.ops import read_status as _read_status
from scat_tools.ops.common import find_page, open_vault
from scat_tools.ops.result import Result, refused, reports_mode
from scat_tools.review import review
from scat_tools.views import (
    Refused,
    View,
    attribution,
    edge_table,
    fingerprint,
    layered,
    recurrence,
    trace,
)

# At the REPL the result prints as its message (R-8), not as a dataclass dump.
for _cls in (Result, StatusReport, EdgeResult, Refused):
    _cls.__repr__ = lambda self: str(self)


def load(root: str | Path = ".") -> Graph:
    """The public loader (M1): the vault at `root` read into its knowledge graph (`scat_tools.graph.load`)."""
    return _load(root)


def which_stage(root: str | Path = "."):
    """The project's stage, who set it, its work, tools and exits (what `scat which-stage` prints). Writes nothing."""
    from scat_tools.mcp_server import stage

    return stage.which_stage_result(Path(root))


def set_stage(to: str, by: str | None = None, *, root: str | Path = "."):
    """Move the project to the stage `to`, only by a move the current stage lists; `by` signs it (what `scat
    set-stage` does). Without `by`, or for a move not listed, nothing is written and the result is a refusal."""
    from scat_tools.mcp_server import stage

    return stage.set_stage_result(Path(root), to, by)


class CheckResult:
    """What `check` returns: the report of problems, in the catalogue's order, and the text the CLI prints."""

    def __init__(self, report: Report, mode: str | None = None):
        self.report = report
        self.mode = mode  # the vault's attribution mode: set by `check`, from scat.toml

    @property
    def problems(self):
        return self.report.problems

    @property
    def errors(self):
        return self.report.errors

    @property
    def warnings(self):
        return self.report.warnings

    @property
    def ok(self) -> bool:
        return self.report.ok

    def to_dict(self) -> dict:
        return {
            "schema_version": SCHEMA_VERSION,
            "kind": "check",
            "operation": "check",
            "ok": self.ok,
            "mode": self.mode,
            "problems": [p.to_dict() for p in self.problems],
        }

    def __str__(self) -> str:
        e, w = len(self.errors), len(self.warnings)
        head = f"attribution mode: {self.mode or 'not declared'}"
        if not self.problems:
            return f"{head}\nno problems"
        total = f"{e} error{'' if e == 1 else 's'}, {w} warning{'' if w == 1 else 's'}"
        return f"{head}\n{self.report.render()}\n{total}"

    __repr__ = __str__


@reports_mode
def check(
    page: str | None = None, *, neighborhood: bool = False, root: str | Path = "."
) -> CheckResult | Result:
    """Check the vault; one page (`page`: a name or a path); or a page and everything one link away."""
    op = "check"
    vault, bad = open_vault(op, root)
    if bad:
        return bad
    if page is None:
        if neighborhood:
            return refused(
                op, "neighborhood", "this scope needs a page", "give the page's name or path"
            )
        return CheckResult(check_vault(vault))
    found, bad = find_page(op, vault, page)
    if bad:
        return bad
    run = check_neighborhood if neighborhood else check_page
    return CheckResult(run(vault, found))


def status(
    page: str | None = None, *, neighborhood: bool = False, root: str | Path = "."
) -> StatusReport | Result:
    """The status of the vault; of one page; or of a page and everything one link away."""
    if page is None:
        scope = "neighborhood" if neighborhood else "vault"
    else:
        scope = "neighborhood" if neighborhood else "page"
    return _read_status(scope, page, root=root)


__all__ = [
    "CheckResult",
    "EdgeResult",
    "Result",
    "StatusReport",
    "View",
    "attribution",
    "check",
    "edge_table",
    "evidence",
    "export_edges",
    "fingerprint",
    "guide",
    "index",
    "layered",
    "link_page",
    "load",
    "merge",
    "migrate_stakeholder",
    "record_edge",
    "record_statement",
    "recurrence",
    "remove_edge",
    "remove_statement",
    "rename",
    "review",
    "set_broader",
    "set_stage",
    "set_status",
    "status",
    "stub",
    "stub_links",
    "trace",
    "where_used",
    "which_stage",
]

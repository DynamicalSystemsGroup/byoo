"""The operations that write to a vault (R-4), and read its status. Each returns a `Result`."""

from scat_tools.ops.broader import set_broader
from scat_tools.ops.edges import record_edge, remove_edge
from scat_tools.ops.index import index
from scat_tools.ops.linkpage import link_page
from scat_tools.ops.merge import MergeResult, merge
from scat_tools.ops.migrate import migrate_stakeholder
from scat_tools.ops.rename import RenameResult, rename
from scat_tools.ops.result import EdgeResult, Refusal, Result
from scat_tools.ops.statement import record_statement, remove_statement
from scat_tools.ops.status import StatusReport, StatusRow, read_status, set_status
from scat_tools.ops.stub import stub, stub_links
from scat_tools.ops.where_used import UsedPage, WhereUsed, where_used

__all__ = [
    "EdgeResult",
    "MergeResult",
    "Refusal",
    "RenameResult",
    "Result",
    "StatusReport",
    "StatusRow",
    "UsedPage",
    "WhereUsed",
    "index",
    "link_page",
    "merge",
    "migrate_stakeholder",
    "read_status",
    "record_edge",
    "record_statement",
    "remove_edge",
    "remove_statement",
    "rename",
    "set_broader",
    "set_status",
    "stub",
    "stub_links",
    "where_used",
]

"""The narrative marks as filters: `claim_type` and `kind`, the one place the tools read them.

A mark gates no status and changes no output on its own. A view filters by a mark only when the person asks (a
`claim_type` or `kind` argument, `--claim-type` or `--kind` on the command line, the same names on the MCP tools). A
filter keeps the narratives with one of the chosen values and leaves the others out; the edges that no kept narrative
tells go with them, and an edge's narratives and status are those of the kept narratives. The view says which filter
it applied and which narratives it left out, by name. A narrative with no `claim_type` is `unclassified`; a narrative
with no `kind` matches no `kind` value.
"""

from dataclasses import dataclass, replace

from scat_tools.graph import Edge, Graph, Narrative, derived_status
from scat_tools.tbox import TBOX

TABLE = TBOX.table_type
CLAIM_TYPES = TABLE.field("claim_type").value_set
KINDS = TABLE.field("kind").value_set
UNCLASSIFIED = "unclassified"  # what a narrative without a claim type counts as


@dataclass(frozen=True)
class MarkFilter:
    """The values asked for, each mark's as a tuple; `()` means that mark is not filtered."""

    claim_type: tuple[str, ...] = ()
    kind: tuple[str, ...] = ()

    @property
    def active(self) -> bool:
        return bool(self.claim_type or self.kind)

    def keeps(self, nar: Narrative) -> bool:
        if self.claim_type and (nar.claim_type or UNCLASSIFIED) not in self.claim_type:
            return False
        return not self.kind or nar.kind in self.kind

    def apply(self, g: Graph) -> tuple[Graph, list[str]]:
        """The graph of the kept narratives, and the names of those left out (none and no change: no filter)."""
        if not self.active:
            return g, []
        kept = [n for n in g.narratives if self.keeps(n)]
        names = {n.name for n in kept}
        edges = []
        for e in g.edges:
            told = tuple(t for t in e.tellings if t.narrative in names)
            if told:
                edges.append(
                    Edge(
                        e.type, e.from_node, e.to_node, told, derived_status(t.status for t in told)
                    )
                )
        narrowed = replace(
            g,
            narratives=tuple(kept),
            edges=tuple(edges),
            candidates=tuple(c for c in g.candidates if c.narrative in names),
            skipped=tuple(k for k in g.skipped if k.narrative in names),
        )
        return narrowed, [n.name for n in g.narratives if n.name not in names]

    def report(self, left_out: list[str]) -> dict:
        """What a filtered view says: the filter, and the narratives it left out. Nothing for an unfiltered view."""
        if not self.active:
            return {}
        asked = {k: list(v) for k, v in (("claim_type", self.claim_type), ("kind", self.kind)) if v}
        return {"filter": asked, "left_out": left_out}


def _values(what: str, given, allowed: tuple[str, ...]) -> tuple[tuple[str, ...], str | None]:
    """The values of one mark as a tuple, or why they are refused."""
    if given is None:
        return (), None
    items = (given,) if isinstance(given, str) else given
    if (
        not isinstance(items, list | tuple)
        or not items
        or not all(isinstance(v, str) for v in items)
    ):
        return (), f"{what} must be a value or a list of values, each one text"
    for v in items:
        if v not in allowed:
            return (), f"`{v}` is not a {what}"
    return tuple(dict.fromkeys(items)), None


def parse(claim_type=None, kind=None) -> tuple[MarkFilter | None, tuple[str, str, str] | None]:
    """The filter asked for, or (None, (subject, why, fix)) for a value outside a mark's value set."""
    asked = {}
    for what, given, allowed in (
        ("claim type", claim_type, CLAIM_TYPES),
        ("kind", kind, KINDS),
    ):
        values, why = _values(what, given, allowed)
        if why:
            return None, (f"{what} {given!r}", why, f"use one or more of: {', '.join(allowed)}")
        asked[what.replace(" ", "_")] = values
    return MarkFilter(**asked), None

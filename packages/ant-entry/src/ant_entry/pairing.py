"""ANT's pairing, taken whole as one bundle that the base's composing entry accepts, in SCAT's form.

`PAIRING` brings together what ANT's two entries declare and nothing more: the light process
(`process.ONTOLOGY`), its tiers and waiver rule (`process.TIERS`), the domain declaration
(`domain.declaration()`: the TBox of `ant.ttl`, the rules of `rules.ini`, and what the loader keeps none of),
and what check 3 reads beside them (`PAIR`): the operations the domain side supplies for the writing actions
(`operations.OPERATIONS`), and the name map (`NAMES`, PC-35), whose record-type part reads each type the
process writes (ant-rdf's class local name, `Actant`) as the domain's type key (`actant`), the map the case
reader holds (`cases.LOCAL`; N-12). It declares no coupling (CC-1), so the tool runs as two independent factors. It
lists no process field (ANT has no status-bearing type), no guard and no reader function (PC-11): the light
process asks the domain nothing. The readers of the worked cases (`cases.py`) read data into the step, and
are not readers in that sense.

`tool()` is the concrete tool (`byoo.assembly.assemble`); `step(port)` is its step over a trial port, with the
operations and the judge of `cases.py`.
"""

from __future__ import annotations

from byoo.assembly import ConcreteTool, Pairing, assemble
from byoo.assembly.pair import NameMap, PairDeclaration
from byoo.step import Step, TrialPort

from . import cases, domain, process
from .operations import OPERATIONS

ONTOLOGY = process.ONTOLOGY
TIERS = process.TIERS
DOMAIN = domain.declaration()

NAMES = NameMap(record_types={t: cases.LOCAL[t] for t in process.RECORD_TYPES})
"""The name map (PC-35): each written type, as the process names it, to the domain's type key."""

PAIR = PairDeclaration(operations=frozenset(OPERATIONS), names=NAMES)
"""Beside the two ontologies: one operation per writing action and the name map, nothing else (no coupling)."""

PAIRING = Pairing(process=ONTOLOGY, domain=DOMAIN, tiers=TIERS, pair=PAIR, readers=())


def tool() -> ConcreteTool:
    """The base equipped with ANT's pairing (refused with every reason if a part is broken)."""
    return assemble(PAIRING)


def step(port: TrialPort, **kw) -> Step:
    """The step over ANT's pairing and `port`, judging each state by the entry's findings."""
    return tool().step(port, OPERATIONS, judge=kw.pop("judge", None) or cases.judge(), **kw)

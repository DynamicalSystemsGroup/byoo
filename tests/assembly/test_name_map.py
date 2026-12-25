"""WP6b-1 PC-35: the name map on the two entries' pairings (OD-A0-1 (a), R-N8, N-12).

SCAT's two ontologies use the same names, the identity, so its pairing declares no map. ANT's process writes
ant-rdf's class local names (`Actant`) and its domain's type keys are its own (`actant`): N-12's workaround
mapped the two by hand in the case reader (`ant_entry.cases.LOCAL`). The map moves that into the pairing, so
check 3 judges the written types (RR-82) and finds them all; without the map each is refused as an
unresolved name. The reasons themselves are tested on neutral instances in `test_written_types.py`.
"""

from __future__ import annotations

from dataclasses import replace

from byoo.assembly import check
from byoo.assembly.pair import NameMap


def test_scats_pairing_declares_no_map_and_is_accepted():
    from scat_tools.pairing import PAIRING

    assert PAIRING.pair.names == NameMap()
    assert check(PAIRING).accepted


def test_ants_pairing_maps_every_written_type_to_a_domain_type():
    from ant_entry import cases
    from ant_entry.pairing import PAIRING

    domain_types = {t.key for t in PAIRING.domain.types}
    written = {t for a in PAIRING.process.actions for t in a.writes}
    assert written, "ANT's actions list their written types"
    part = PAIRING.pair.names.record_types
    for t in written:
        assert part.get(t, t) in domain_types, t
        assert part.get(t, t) == cases.LOCAL[t]  # the map is the case reader's, now on the pairing
    assert check(PAIRING).accepted


def test_without_its_map_ants_pairing_is_refused_for_each_written_type_unresolved():
    from ant_entry.pairing import PAIRING

    bare = replace(PAIRING, pair=replace(PAIRING.pair, names=NameMap()))
    report = check(bare)
    found = {r.found for r in report.reasons if r.id == "RR-82"}
    written = {t for a in PAIRING.process.actions for t in a.writes}
    domain_types = {t.key for t in PAIRING.domain.types}
    assert found == {f"unresolved name {t} (no mapping)" for t in written - domain_types}
    assert {r.id for r in report.reasons} == {"RR-82"}

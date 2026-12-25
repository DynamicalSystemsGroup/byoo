"""WP5f default 1: the concrete tool hands out the step over its pairing's process ontology."""

import json

from step_kit import ONTOLOGY, OPERATIONS, SEED, book, fixed_clock, put

from byoo.assembly import ConcreteTool, Pairing
from byoo.assembly.domain import DomainDeclaration
from byoo.assembly.tiers import TierDeclaration
from byoo.step import InMemoryTrialPort, Landing, Step


def test_the_tool_hands_out_a_step_over_its_process_ontology():
    tool = ConcreteTool(Pairing(ONTOLOGY, DomainDeclaration(), TierDeclaration()))
    port = InMemoryTrialPort(stage="", records=json.loads(json.dumps(SEED)))
    step = tool.step(port, OPERATIONS, clock=fixed_clock)
    assert isinstance(step, Step) and step.ontology is ONTOLOGY and step.port is port
    assert isinstance(step.land(put({"b3": book("Three")})), Landing)
    assert "b3" in port.records

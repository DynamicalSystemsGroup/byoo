"""A resolution renders as Mermaid, the same text on every run (R-9)."""

from functional.diagram import mermaid
from functional.model import Block, CrossWire, DataType, Port, Resolution, Role, Tier, Wire


class Ask(DataType):
    """A proposal, named "ask"."""


class Now(DataType):
    """The state."""


ASK = Block("ask", Role.BOUNDARY, Tier.BOUND, outputs=(Port("q", Ask),))
RULE = Block(
    "rule", Role.POLICY, Tier.CONCRETE, (Port("q", Ask), Port("s", Now)), (Port("a", Ask),)
)
LOG = Block("log", Role.CONTROL, Tier.CONCRETE, (Port("a", Ask),), (Port("a", Ask),), nullable=True)
APPLY = Block("apply", Role.MECHANISM, Tier.ABSTRACT, (Port("a", Ask),), (Port("s", Now),))
RESOLUTION = Resolution(
    "resolution",
    (ASK, RULE, LOG, APPLY),
    (Wire(ASK, "q", RULE, "q"), Wire(RULE, "a", LOG, "a"), Wire(RULE, "a", APPLY, "a")),
    (CrossWire(APPLY, "s", RULE, "s", name='the "state"'),),
    {'the "state"'},
)

EXPECTED = """\
flowchart LR
    b0(["ask<br/>BoundaryAction · bound"])
    b1["rule<br/>Policy · concrete"]
    b2{{"log<br/>ControlAction · concrete · nullable"}}
    b3[["apply<br/>Mechanism · abstract"]]
    b0 -- "q → q: Ask" --> b1
    b1 -- "a → a: Ask" --> b2
    b1 -- "a → a: Ask" --> b3
    subgraph prev ["resolution n−1"]
        p0["apply<br/>previous resolution"]
    end
    p0 -. "the #quot;state#quot;: s → s: Now" .-> b1
    style prev fill:#fafafa,stroke:#999999,stroke-dasharray:3 3
    classDef previous fill:#ffffff,stroke:#999999,stroke-dasharray:3 3
    class p0 previous
    classDef abstract fill:#eeeeee,stroke:#555555
    classDef concrete fill:#dde8f6,stroke:#2b5797
    classDef bound fill:#f6eedd,stroke:#97652b
    class b3 abstract
    class b1,b2 concrete
    class b0 bound
"""


def test_a_resolution_renders_as_mermaid_with_roles_tiers_ports_and_cross_resolution_wires():
    assert mermaid(RESOLUTION) == EXPECTED

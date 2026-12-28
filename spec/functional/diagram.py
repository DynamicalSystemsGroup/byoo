"""Render a step as a Mermaid flowchart, the same text on every run (R-9).

Shapes show the GDS role, classes the tier; solid arrows are wires inside the step and dotted arrows the
named cross-step wires. A cross-step wire is drawn from the previous step: a subgraph ``step n−1`` holds
one stub node per block that produces a cross-step wire, and each such wire runs from its stub to its
consumer in step n, so no wire is a self-loop or ends in empty space. Everything is emitted in step
order, so the output depends only on the step.
"""

from __future__ import annotations

from functional.model import Role, Resolve, Tier, Wire

SHAPES = {
    Role.BOUNDARY: ('(["', '"])'),
    Role.POLICY: ('["', '"]'),
    Role.MECHANISM: ('[["', '"]]'),
    Role.CONTROL: ('{{"', '"}}'),
}
STYLES = {
    Tier.ABSTRACT: "fill:#eeeeee,stroke:#555555",
    Tier.CONCRETE: "fill:#dde8f6,stroke:#2b5797",
    Tier.BOUND: "fill:#f6eedd,stroke:#97652b",
}


def _text(s: str) -> str:
    return s.replace('"', "#quot;")


def cross_resolve_lines(resolve: Resolve, ids: dict[str, str]) -> list[str]:
    """Return the Mermaid statements that draw a step's cross-step wires from the previous step.

    Reusable by any generator that draws a step: pass the Mermaid id of each block, by block name.

    Parameters
    ----------
    step
        The step whose cross-step wires are drawn.
    ids
        The Mermaid id of each block of the step, by block name.

    Returns
    -------
    list of str
        A subgraph ``prev`` titled ``step n−1`` holding one stub node ``p<i>`` for each block that
        sources a cross-step wire (in step order, labelled with the block's name), then one dotted
        edge from the stub to the consumer for each wire, labelled with the wire's name. Empty when
        the step has no cross-step wires.
    """
    if not resolve.cross:
        return []
    sources = [b for b in resolve.blocks if any(c.source is b for c in resolve.cross)]
    stub = {b.name: f"p{i}" for i, b in enumerate(sources)}
    lines = ['subgraph prev ["step n−1"]']
    lines += [f'    {stub[b.name]}["{_text(b.name)}<br/>previous step"]' for b in sources]
    lines.append("end")
    for c in resolve.cross:
        text = _text(f"{c.name}: {c.source_port} → {c.target_port}: {c.source_type.__name__}")
        lines.append(f'{stub[c.source.name]} -. "{text}" .-> {ids[c.target.name]}')
    lines.append("style prev fill:#fafafa,stroke:#999999,stroke-dasharray:3 3")
    lines.append("classDef previous fill:#ffffff,stroke:#999999,stroke-dasharray:3 3")
    lines.append(f"class {','.join(stub.values())} previous")
    return lines


def mermaid(resolve: Resolve) -> str:
    """Return the Mermaid flowchart of a step.

    Parameters
    ----------
    step
        The step to draw.

    Returns
    -------
    str
        Mermaid source, one statement per line, ending in a newline.
    """
    ids = {b.name: f"b{i}" for i, b in enumerate(resolve.blocks)}

    def arrow(w: Wire) -> str:
        return f"{w.source_port} → {w.target_port}: {w.source_type.__name__}"

    lines = ["flowchart LR"]
    for b in resolve.blocks:
        opened, closed = SHAPES[b.role]
        label = " · ".join([b.role.value, b.tier.value] + ["nullable"] * b.nullable)
        lines.append(f"{ids[b.name]}{opened}{_text(b.name)}<br/>{label}{closed}")
    for w in resolve.wires:
        lines.append(f'{ids[w.source.name]} -- "{_text(arrow(w))}" --> {ids[w.target.name]}')
    lines += cross_resolve_lines(resolve, ids)
    lines += [f"classDef {t.value} {STYLES[t]}" for t in Tier]
    for t in Tier:
        if members := [ids[b.name] for b in resolve.of_tier(t)]:
            lines.append(f"class {','.join(members)} {t.value}")
    return lines[0] + "\n" + "".join(f"    {line}\n" for line in lines[1:])

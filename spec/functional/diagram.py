"""Render a resolve as a Mermaid flowchart, the same text on every run (R-9).

Shapes show the GDS role, classes the tier; solid arrows are wires inside the resolve and dotted arrows the
named cross-resolve wires. A cross-resolve wire is drawn from the previous resolve: a subgraph ``resolve n−1`` holds
one stub node per block that produces a cross-resolve wire, and each such wire runs from its stub to its
consumer in resolve n, so no wire is a self-loop or ends in empty space. Everything is emitted in resolve
order, so the output depends only on the resolve.
"""

from __future__ import annotations

from functional.model import Resolve, Role, Tier, Wire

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
    """Return the Mermaid statements that draw a resolve's cross-resolve wires from the previous resolve.

    Reusable by any generator that draws a resolve: pass the Mermaid id of each block, by block name.

    Parameters
    ----------
    resolve
        The resolve whose cross-resolve wires are drawn.
    ids
        The Mermaid id of each block of the resolve, by block name.

    Returns
    -------
    list of str
        A subgraph ``prev`` titled ``resolve n−1`` holding one stub node ``p<i>`` for each block that
        sources a cross-resolve wire (in resolve order, labelled with the block's name), then one dotted
        edge from the stub to the consumer for each wire, labelled with the wire's name. Empty when
        the resolve has no cross-resolve wires.
    """
    if not resolve.cross:
        return []
    sources = [b for b in resolve.blocks if any(c.source is b for c in resolve.cross)]
    stub = {b.name: f"p{i}" for i, b in enumerate(sources)}
    lines = ['subgraph prev ["resolve n−1"]']
    lines += [f'    {stub[b.name]}["{_text(b.name)}<br/>previous resolve"]' for b in sources]
    lines.append("end")
    for c in resolve.cross:
        text = _text(f"{c.name}: {c.source_port} → {c.target_port}: {c.source_type.__name__}")
        lines.append(f'{stub[c.source.name]} -. "{text}" .-> {ids[c.target.name]}')
    lines.append("style prev fill:#fafafa,stroke:#999999,stroke-dasharray:3 3")
    lines.append("classDef previous fill:#ffffff,stroke:#999999,stroke-dasharray:3 3")
    lines.append(f"class {','.join(stub.values())} previous")
    return lines


def mermaid(resolve: Resolve) -> str:
    """Return the Mermaid flowchart of a resolve.

    Parameters
    ----------
    resolve
        The resolve to draw.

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

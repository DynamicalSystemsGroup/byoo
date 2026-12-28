"""Render a resolution as a Mermaid flowchart, the same text on every run (R-9).

Shapes show the GDS role, classes the tier; solid arrows are wires inside the resolution and dotted arrows the
named wires across resolutions. A wire across resolutions is drawn from the previous resolution: a subgraph ``resolution n−1`` holds
one stub node per block that produces a wire across resolutions, and each such wire runs from its stub to its
consumer in resolution n, so no wire is a self-loop or ends in empty space. Everything is emitted in resolution
order, so the output depends only on the resolution.
"""

from __future__ import annotations

from functional.model import Resolution, Role, Tier, Wire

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


def cross_resolution_lines(resolution: Resolution, ids: dict[str, str]) -> list[str]:
    """Return the Mermaid statements that draw a resolution's wires across resolutions from the previous resolution.

    Reusable by any generator that draws a resolution: pass the Mermaid id of each block, by block name.

    Parameters
    ----------
    resolution
        The resolution whose wires across resolutions are drawn.
    ids
        The Mermaid id of each block of the resolution, by block name.

    Returns
    -------
    list of str
        A subgraph ``prev`` titled ``resolution n−1`` holding one stub node ``p<i>`` for each block that
        sources a wire across resolutions (in resolution order, labelled with the block's name), then one dotted
        edge from the stub to the consumer for each wire, labelled with the wire's name. Empty when
        the resolution has no wires across resolutions.
    """
    if not resolution.cross:
        return []
    sources = [b for b in resolution.blocks if any(c.source is b for c in resolution.cross)]
    stub = {b.name: f"p{i}" for i, b in enumerate(sources)}
    lines = ['subgraph prev ["resolution n−1"]']
    lines += [f'    {stub[b.name]}["{_text(b.name)}<br/>previous resolution"]' for b in sources]
    lines.append("end")
    for c in resolution.cross:
        text = _text(f"{c.name}: {c.source_port} → {c.target_port}: {c.source_type.__name__}")
        lines.append(f'{stub[c.source.name]} -. "{text}" .-> {ids[c.target.name]}')
    lines.append("style prev fill:#fafafa,stroke:#999999,stroke-dasharray:3 3")
    lines.append("classDef previous fill:#ffffff,stroke:#999999,stroke-dasharray:3 3")
    lines.append(f"class {','.join(stub.values())} previous")
    return lines


def mermaid(resolution: Resolution) -> str:
    """Return the Mermaid flowchart of a resolution.

    Parameters
    ----------
    resolution
        The resolution to draw.

    Returns
    -------
    str
        Mermaid source, one statement per line, ending in a newline.
    """
    ids = {b.name: f"b{i}" for i, b in enumerate(resolution.blocks)}

    def arrow(w: Wire) -> str:
        return f"{w.source_port} → {w.target_port}: {w.source_type.__name__}"

    lines = ["flowchart LR"]
    for b in resolution.blocks:
        opened, closed = SHAPES[b.role]
        label = " · ".join([b.role.value, b.tier.value] + ["nullable"] * b.nullable)
        lines.append(f"{ids[b.name]}{opened}{_text(b.name)}<br/>{label}{closed}")
    for w in resolution.wires:
        lines.append(f'{ids[w.source.name]} -- "{_text(arrow(w))}" --> {ids[w.target.name]}')
    lines += cross_resolution_lines(resolution, ids)
    lines += [f"classDef {t.value} {STYLES[t]}" for t in Tier]
    for t in Tier:
        if members := [ids[b.name] for b in resolution.of_tier(t)]:
            lines.append(f"class {','.join(members)} {t.value}")
    return lines[0] + "\n" + "".join(f"    {line}\n" for line in lines[1:])

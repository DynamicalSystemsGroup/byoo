"""Render a step as a Mermaid flowchart, the same text on every run (R-9).

Shapes show the GDS role, classes the tier; solid arrows are wires inside the step and dotted arrows the
named cross-step wires. Everything is emitted in step order, so the output depends only on the step.
"""

from __future__ import annotations

from functional.model import Role, Step, Tier, Wire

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


def mermaid(step: Step) -> str:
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
    ids = {b.name: f"b{i}" for i, b in enumerate(step.blocks)}

    def arrow(w: Wire) -> str:
        return f"{w.source_port} → {w.target_port}: {w.source_type.__name__}"

    lines = ["flowchart LR"]
    for b in step.blocks:
        opened, closed = SHAPES[b.role]
        label = " · ".join([b.role.value, b.tier.value] + ["nullable"] * b.nullable)
        lines.append(f"{ids[b.name]}{opened}{_text(b.name)}<br/>{label}{closed}")
    for w in step.wires:
        lines.append(f'{ids[w.source.name]} -- "{_text(arrow(w))}" --> {ids[w.target.name]}')
    for c in step.cross:
        text = _text(f"{c.name}: {arrow(c)}")
        lines.append(f'{ids[c.source.name]} -. "{text}" .-> {ids[c.target.name]}')
    lines += [f"classDef {t.value} {STYLES[t]}" for t in Tier]
    for t in Tier:
        if members := [ids[b.name] for b in step.of_tier(t)]:
            lines.append(f"class {','.join(members)} {t.value}")
    return lines[0] + "\n" + "".join(f"    {line}\n" for line in lines[1:])

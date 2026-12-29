"""Translate a resolution into a gds-core GDSSpec and SystemIR, and run gds-core's checks on them (R-7).

The exact wire check is :class:`~functional.model.Wire`'s, made when a wire is built. gds-core's G-005
is a cross-check at block level: it types a port by the tokens of its name and compares a wire's label
with the whole signature of each block, not with the wire's own ports. So each GDS port is named by
its type and the type's supertypes (``"Relaxation + Move"``) and each wire is labelled by its
target's port: a conforming wire then always passes G-005, and a mismatch fails it unless the source
block has another output of the target's type. Wires across resolutions become a temporal loop, which G-005
and G-006 leave out. A disturbance block carries gds-core's disturbance tag, so DST-001 applies to it.
"""

from __future__ import annotations

from dataclasses import dataclass

import gds
from gds.verification import spec_checks

from functional.model import DataType, DeclarationError, Resolution, Wire, lineage

SPEC_CHECKS = (
    spec_checks.check_completeness,
    spec_checks.check_determinism,
    spec_checks.check_parameter_references,
    spec_checks.check_type_safety,
    spec_checks.check_canonical_wellformedness,
    spec_checks.check_admissibility_references,
    spec_checks.check_transition_reads,
    spec_checks.check_controlaction_pathway,
    spec_checks.check_execution_contract_compatibility,
    spec_checks.check_disturbance_routing,
)
"""Every gds-core spec check that needs only the spec. SC-003 (reachability) is excluded: it needs
two named blocks and asks a question, not a well-formedness check."""


DISTURBANCE = {"role": "disturbance"}
"""gds-core's disturbance tag, set on a disturbance block so that DST-001 checks its wires."""


def port_name(t: type[DataType]) -> str:
    """Name a data type's GDS port.

    Parameters
    ----------
    t
        The data type.

    Returns
    -------
    str
        Its name and its supertypes' names, nearest first, joined by ``" + "``.
    """
    return " + ".join(c.__name__ for c in lineage(t))


def _types(resolution: Resolution) -> list[type[DataType]]:
    found = {c for b in resolution.blocks for p in (*b.inputs, *b.outputs) for c in lineage(p.type)}
    names = sorted(t.__name__ for t in found)
    if clash := [n for n in names if [x.lower() for x in names].count(n.lower()) > 1]:
        raise DeclarationError(f"gds-core cannot tell {clash[0]!r} and {clash[1]!r} apart")
    return sorted(found, key=lambda t: t.__name__)


def _wiring(w: Wire) -> gds.Wiring:
    return gds.Wiring(
        source_block=w.source.name,
        source_port=port_name(w.source_type),
        target_block=w.target.name,
        target_port=port_name(w.target_type),
    )


def _emit(sw: gds.StructuralWiring) -> gds.WiringIR:
    """gds-core's default emitter, but labelling each wire by its target port."""
    return gds.WiringIR(
        source=sw.source_block,
        target=sw.target_block,
        label=sw.target_port,
        direction=sw.direction,
        is_feedback=sw.origin == gds.WiringOrigin.FEEDBACK,
        is_temporal=sw.origin == gds.WiringOrigin.TEMPORAL,
    )


def build(resolution: Resolution) -> tuple[gds.GDSSpec, gds.SystemIR]:
    """Translate a resolution into a GDSSpec and a compiled SystemIR.

    The blocks are stacked in resolution order; each wire joins the stack where its second block enters.

    Parameters
    ----------
    resolution
        The resolution to translate.

    Returns
    -------
    tuple of GDSSpec and SystemIR
        The spec, with one block per block, a wiring inside the resolution and one across resolutions; and the
        system compiled from the stacked blocks, wires across resolutions as a temporal loop.

    Raises
    ------
    DeclarationError
        If two of the resolution's types have names gds-core would read as one.
    """
    spec = gds.GDSSpec(name=resolution.name)
    for t in _types(resolution):
        spec.register_type(gds.typedef(t.__name__, object))
    atoms = {}
    for b in resolution.blocks:
        atom = getattr(gds, b.role.value)(
            name=b.name,
            interface=gds.interface(
                forward_in=[port_name(p.type) for p in b.inputs],
                forward_out=[port_name(p.type) for p in b.outputs],
            ),
        ).with_tags(
            tier=b.tier.value, trace=" ".join(b.trace), **(DISTURBANCE if b.disturbance else {})
        )
        spec.register_block(atom)
        atoms[b.name] = atom
    for name, wires in (
        (resolution.name, resolution.wires),
        (f"{resolution.name} across resolutions", resolution.cross),
    ):
        gds_wires = [gds.Wire(source=w.source.name, target=w.target.name) for w in wires]
        spec.register_wiring(gds.SpecWiring(name=name, block_names=list(atoms), wires=gds_wires))

    root, seen, pending = None, set(), list(resolution.wires)
    for i, b in enumerate(resolution.blocks):
        seen.add(b.name)
        ready = [w for w in pending if {w.source.name, w.target.name} <= seen]
        pending = [w for w in pending if w not in ready]
        name = f"{resolution.name}/{i}"
        if root is None:
            root = atoms[b.name]
        elif ready:
            wiring = [_wiring(w) for w in ready]
            root = gds.StackComposition(name=name, first=root, second=atoms[b.name], wiring=wiring)
        else:
            root = gds.ParallelComposition(name=name, left=root, right=atoms[b.name])
    if resolution.cross:
        loop = [_wiring(w) for w in resolution.cross]
        root = gds.TemporalLoop(name=resolution.name, inner=root, temporal_wiring=loop)
    return spec, gds.compile_system(resolution.name, root, wiring_emitter=_emit)


@dataclass(frozen=True)
class Verdict:
    """What gds-core found: structural validation errors and every check's findings."""

    spec_errors: list[str]
    findings: list[gds.Finding]

    @property
    def failures(self) -> list[gds.Finding]:
        """The failed findings of error severity."""
        return [f for f in self.findings if not f.passed and f.severity == gds.Severity.ERROR]

    @property
    def warnings(self) -> list[gds.Finding]:
        """The failed findings of warning severity, which do not fail the verdict."""
        return [f for f in self.findings if not f.passed and f.severity == gds.Severity.WARNING]

    @property
    def ok(self) -> bool:
        """True when validation found nothing and no check failed with an error."""
        return not self.spec_errors and not self.failures


def verify(spec: gds.GDSSpec, control_system: gds.SystemIR) -> Verdict:
    """Run gds-core's checks on a translated resolution.

    Parameters
    ----------
    spec, control_system
        What :func:`build` returned.

    Returns
    -------
    Verdict
        The errors of ``validate_spec``, then the findings of :data:`SPEC_CHECKS` and of the
        generic checks G-001 to G-006.
    """
    findings = [f for check in SPEC_CHECKS for f in check(spec)]
    return Verdict(spec.validate_spec(), findings + gds.verify(control_system).findings)

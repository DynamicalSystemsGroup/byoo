"""The readers of the lifecycle's detect predicates: each evaluates one named condition on the vault now.

A thin user of the base's detect registry (`byoo.process`); the readers are SCAT's (`scat_tools.process.readers`).
A reader is keyed by the detect's name in the lifecycle instance (`detects`) and returns `(holds, detail)`.
A detect is advice: nothing here moves a stage (contracts/lifecycle.md, section 1).
"""

from pathlib import Path

from scat_tools.process.readers import NARRATIVES_DONE, REGISTRY, narratives_done

READERS = REGISTRY.readers


def evaluate(name: str, root: Path) -> tuple[bool, str]:
    """The reader of the detect `name`, run on the vault at `root`."""
    return REGISTRY.evaluate(name, Path(root))


__all__ = ["NARRATIVES_DONE", "READERS", "evaluate", "narratives_done"]

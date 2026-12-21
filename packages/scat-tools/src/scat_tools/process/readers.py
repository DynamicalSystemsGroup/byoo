"""SCAT's detect readers: each evaluates one named condition on the vault now (PC-11).

A reader is keyed by the detect's name in the lifecycle instance and returns `(holds, detail)`. A detect is
advice: nothing here moves a stage (contracts/lifecycle.md, section 1).
"""

from pathlib import Path

from byoo.process import DetectRegistry

import scat_tools
from scat_tools.process import instance as process_instance

NARRATIVES_DONE = "every narrative is done and the whole-vault check has no errors"


def narratives_done(root: Path) -> tuple[bool, str]:
    """Holds when there is at least one narrative, every narrative is at the top status, and the check has no errors."""
    status = scat_tools.status(root=root)
    if not status.ok:
        return False, "the vault could not be read: " + "; ".join(r.why for r in status.refused)
    narratives = [r for r in status.rows if r.type == "narrative"]
    top = process_instance.TOP  # the status the process instance locks narratives at
    done = sum(r.status == top for r in narratives)
    check = scat_tools.check(root=root)
    if not check.ok and not hasattr(check, "errors"):
        return False, "the check could not run: " + "; ".join(r.why for r in check.refused)
    errors = len(check.errors)
    plural = "error" if errors == 1 else "errors"
    if not narratives:
        return False, f"there are no narratives; the check has {errors} {plural}"
    detail = f"{done} of {len(narratives)} narratives {top}; the check has {errors} {plural}"
    return done == len(narratives) and errors == 0, detail


REGISTRY = DetectRegistry({NARRATIVES_DONE: narratives_done})

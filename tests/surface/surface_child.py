"""One driver run on one hostile value, and what came out of it; not a test module.

`run_case` is run by the property test for the quick values. As a script it is the child of a full run: it stops
itself above a gigabyte, so a value that blows a producer up fails one test, not the run.
"""

from __future__ import annotations

import json
import os
import sys
import threading
import time
from pathlib import Path
from typing import Any

if __name__ == "__main__":  # the child of a full run: pytest's `pythonpath` does not reach it
    sys.path[:0] = [str(Path(__file__).resolve().parents[1] / f) for f in ("shown", "support")]

import surface_layer  # noqa: F401 (registers the layer's drivers)
import surface_producers  # noqa: F401 (registers the drivers and the extra hostile value)

# isort: split
from budgets import CHILD_CEILING
from own_peak import own_peak_bytes
from shown_drivers import DRIVERS
from shown_hostile import TRIPWIRE
from surface_checks import problems

KILLED = 97
"""The exit status of a child that stopped itself for its memory."""


def run_case(name: str, label: str) -> tuple[dict[str, Any], list[Any]]:
    """The driver `name` run on the hostile value `label` (built before the tripwire is reset): what was
    found about it, and the texts it produced."""
    value = DRIVERS[name].hostile()[label]()
    TRIPWIRE.reset()
    started = time.perf_counter()
    try:
        items, error = list(DRIVERS[name].run(value)), None
    except Exception as raised:  # noqa: BLE001 (a raise out of an entry point is the finding)
        items, error = [], f"{type(raised).__name__}: {ascii(BaseException.__str__(raised))[:200]}"
    seconds = time.perf_counter() - started
    found = {
        "error": error,
        "ticks": TRIPWIRE.count,
        "ticked": list(TRIPWIRE.names[:5]),
        "seconds": seconds,
        "problems": problems(items) if error is None else [],
    }
    return found, items


def _watch() -> None:
    while own_peak_bytes() < CHILD_CEILING:
        time.sleep(0.05)
    os._exit(KILLED)


if __name__ == "__main__":
    threading.Thread(target=_watch, daemon=True).start()
    print(json.dumps(run_case(sys.argv[1], sys.argv[2])[0]))

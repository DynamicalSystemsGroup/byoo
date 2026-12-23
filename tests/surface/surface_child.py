"""One driver run on one hostile value, and what came out of it; not a test module.

`run_case` is what the property test runs in its own process for the quick values. As a script it is the child
process of a full run: it stops itself above a gigabyte, so a value that makes a producer blow up fails one
test, not the run.
"""

from __future__ import annotations

import json
import os
import resource
import sys
import threading
import time
from typing import Any

import surface_layer  # noqa: F401 (puts tests/shown on the path)
import surface_producers  # noqa: F401 (registers the drivers and the extra hostile value)

# isort: split
from shown_drivers import DRIVERS
from shown_hostile import TRIPWIRE
from surface_checks import problems

GIGABYTE = 1 << 30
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
    scale = (
        1 if sys.platform == "darwin" else 1024
    )  # `ru_maxrss` is bytes there, kilobytes elsewhere
    while resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * scale < GIGABYTE:
        time.sleep(0.05)
    os._exit(KILLED)


if __name__ == "__main__":
    threading.Thread(target=_watch, daemon=True).start()
    print(json.dumps(run_case(sys.argv[1], sys.argv[2])[0]))

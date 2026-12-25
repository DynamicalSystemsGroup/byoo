"""One driver run on one hostile value, and what came out of it; not a test module.

`run_case` is run by the property test for the quick values. `in_a_child` runs it in a child process for a full
run, under the watcher that stops the child above a gigabyte, so a value that blows a producer up fails one test,
not the run.
"""

from __future__ import annotations

import time
from typing import Any

import surface_layer  # noqa: F401 (registers the layer's drivers)
import surface_producers  # noqa: F401 (registers the drivers and the extra hostile value)

# isort: split
from child import ChildResult, run_child
from shown_drivers import DRIVERS
from shown_hostile import TRIPWIRE
from support import budgets
from surface_checks import problems

CHILD = """
import json, sys
from surface_child import run_case
print(json.dumps(run_case(sys.argv[1], sys.argv[2])[0]))
"""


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


def in_a_child(name: str, label: str, timeout: float) -> ChildResult:
    """What `run_case` found for the driver `name` on the value `label`, in a child process given `timeout` seconds
    and stopped above the one ceiling."""
    return run_child(CHILD, args=[name, label], timeout=timeout, ceiling=budgets.CHILD_CEILING)

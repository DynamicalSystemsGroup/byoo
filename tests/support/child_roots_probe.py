"""A module a child process loads that imports from the tests' shared folders as a test module does; not a test
module. Imported by a child, or run as a program, it says what it read from `support` and the child's path."""

from __future__ import annotations

import json
import sys

from support import budgets


def report() -> dict:
    return {"ceiling": budgets.CHILD_CEILING, "path": sys.path}


if __name__ == "__main__":
    print(json.dumps(report()))

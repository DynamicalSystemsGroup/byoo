"""The seventh review of the hosted entry point, kept as tests: what the service publishes or writes about
its own settings.

A resource or issuer URL is published to any client (the protected-resource metadata, every 401's
WWW-Authenticate), so one holding a user name, a password, a query or a fragment is refused at start, naming
the variable and never the value. A refusal of the command line names at most an option of the service,
never a value given. The full log detail is taken only when the resource and the bind address are both the
local machine. The service's own loggers are a closed set: a logger under the service's name that is not one
of them (an operator's token hook, say) is any other logger. An empty entry is reported against the entry.
"""

from __future__ import annotations

import logging
import re
from pathlib import Path

import pytest
from byoo_surface.mcp import lines

C = "CANARYSECRET0042"


SOURCE = Path(__file__).resolve().parents[2] / "packages" / "byoo-surface" / "src" / "byoo_surface"


# ---- (4) the service's own loggers are a closed set ----------------------------------------------------


def _loggers_made() -> set[str]:
    made = set()
    for path in SOURCE.rglob("*.py"):
        for argument in re.findall(r"getLogger\(([^)]*)\)", path.read_text(encoding="utf-8")):
            text = argument.strip()
            if not text:
                continue  # the root logger
            literal = re.fullmatch(r"""(["'])([A-Za-z0-9_.]+)\1""", text)
            assert literal, f"{path.name}: a logger named by {text!r}, not by a literal name"
            made.add(literal.group(2))
    return made


def test_U13_every_logger_the_service_makes_is_registered_as_its_own():
    registered = getattr(lines, "OWN_LOGGERS", None)
    assert registered is not None, "no closed set of the service's own loggers"
    made = _loggers_made()
    assert made, "no logger found in the source"
    assert made == set(registered), (sorted(made), sorted(registered))
    assert all(lines.own(name) for name in made)


@pytest.mark.parametrize(
    "name",
    [
        "byoo_surface",
        "byoo_surface.hook",
        "byoo_surface.mcp.hook",
        "byoo_surface.mcpx",
        "byoo_surface_x",
    ],
)
def test_U13_a_logger_under_the_service_s_name_that_is_not_its_own_is_any_other_logger(name):
    assert not lines.own(name)


def test_U13_a_record_of_a_logger_under_the_service_s_name_is_written_as_an_event():
    logger = logging.getLogger("byoo_surface.hook")
    record = logger.makeRecord("byoo_surface.hook", logging.WARNING, "x", 1, "saw %s", (C,), None)
    shown = lines.bounded(record, lines.FIXED)
    assert C not in str(shown.getMessage()), shown.getMessage()
    assert "event=" in shown.getMessage()

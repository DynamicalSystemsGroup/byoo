"""A large process ontology is a legitimate input: the checks of process assembly read it in time that grows with
its size, not with its square.

A case builds a declaration of 100,000 entries of one kind (40,000 for the one whose every entry is a reason,
20,000 for the whole of check 1 at once) and runs the check that reads them in a child process, killed on a time
limit (and by itself above 1 GB): a check that is too slow fails the test, it never hangs it. Each case states
the bound it must finish under, measured on the checks as they are with a margin of 5 and not less than a second
(the bound is printed with the case), and the number of reasons the check finds, so that a case that finishes
fast by judging nothing fails. The families are the ones whose time grew by more than 3 times for 10 times the
declarations: repeated ids, the walk over transitions, the grouping of field names, attachment names, deciders,
readers, the tier and attribute resolution, and the statuses a guard asks at.
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

LIMIT_S = 10
CASES_DIR = Path(__file__).resolve().parent
SUPPORT = str(CASES_DIR.parent / "support")
BIG = 100_000

# family: (declarations, bound in seconds, reasons found). The bounds are wall-clock times with a margin of 5 and
# assume a machine that is not loaded past about 30 (the 1-minute load average); under more, a case can fail
# for the load and not for the check.
CASES = {
    "transition-ids": (BIG, 1.4, 0),
    "status-change-ids": (BIG, 1.0, 0),
    "status-schemes": (BIG, 4.0, 0),
    "reach-reverse": (BIG, 2.5, 0),
    "reach-any": (BIG, 1.6, 0),
    "reach-from-any": (BIG, 1.8, 0),
    "field-names": (BIG, 1.6, 1),
    "attachments": (BIG, 1.0, 0),
    "decider-any": (BIG, 1.9, 0),
    "signed-moves": (BIG, 3.9, 0),
    "readers": (BIG, 1.5, 0),
    "waiver-rules": (BIG, 4.3, 0),
    "waiver-rules-shared-action": (BIG, 2.7, 0),
    "cites-role": (BIG, 1.7, 0),
    "cites-transition": (BIG, 1.9, 0),
    "cites-status-change": (BIG, 1.8, 0),
    "cites-permission-rule": (BIG, 4.1, 0),
    "cites-admissibility-entry": (BIG, 2.9, 0),
    "cites-tier": (BIG, 1.8, 0),
    "cites-waiver-rule": (BIG, 2.2, 0),
    "cites-shared-action": (BIG, 2.1, 0),
    "pair-asks": (BIG, 1.0, 0),
    "pair-asks-miss": (40_000, 6.8, 40_000),
    "pair-asks-miss-typed": (40_000, 3.3, 20_000),
    "pair-tier-miss": (40_000, 6.4, 40_000),
    "whole": (20_000, 3.3, 0),
}

_PRELUDE = f"""
import json, os, sys, threading, time
sys.path.insert(0, {SUPPORT!r})
from budgets import CHILD_CEILING
from own_peak import own_peak_bytes
def _guard():
    while True:
        if own_peak_bytes() > CHILD_CEILING:
            os._exit(97)
        time.sleep(0.05)
threading.Thread(target=_guard, daemon=True).start()
"""

_BODY = """
sys.path.insert(0, {dir!r})
from process_scaling_cases import SCALING
run = SCALING[{family!r}]({n})
t0 = time.perf_counter()
found = run()
seconds = time.perf_counter() - t0
print(json.dumps({{"seconds": seconds, "count": len(found)}}))
"""


def _child(family: str, n: int) -> dict:
    """Run the case in a child process (a limit of 10 s, a self-kill above 1 GB); its last printed line is
    JSON. A timeout is a failure of the test."""
    body = _BODY.format(dir=str(CASES_DIR), family=family, n=n)
    try:
        done = subprocess.run(
            [sys.executable, "-c", _PRELUDE + body],
            check=False,
            capture_output=True,
            text=True,
            timeout=LIMIT_S,
        )
    except subprocess.TimeoutExpired:
        pytest.fail(f"{family} at {n} entries did not finish in {LIMIT_S} s (the child was killed)")
    if done.returncode == 97:
        pytest.fail(f"{family} at {n} entries grew past 1 GB (the child stopped itself)")
    assert done.returncode == 0, done.stderr[-2000:]
    return json.loads(done.stdout.strip().splitlines()[-1])


@pytest.mark.parametrize("family", CASES)
def test_a_large_ontology_is_checked_in_time_that_grows_with_its_size(family):
    n, bound, count = CASES[family]
    got = _child(family, n)
    print(f"{family}: {n} entries, {got['seconds']:.3f} s, bound {bound} s")
    assert got["count"] == count
    assert got["seconds"] < bound, (
        f"{family} at {n} entries took {got['seconds']:.2f} s, over the bound of {bound} s"
    )

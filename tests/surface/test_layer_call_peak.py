"""The layer's call drivers hold memory in proportion to the text they are given, not a hundred times it.

Unit WP8-CI1-M measured where about 900 MB went when `layer-call-data` ran on a million NULs and `layer-call-names`
on a million right-to-left characters (`test_surface_bounded.py`, each case in `surface_child.py`, which stops itself
past a gigabyte): about 630 MB of it was one regular-expression match. The version text of a landed request tells
whether each text has the shape of a `repr` it writes for itself (`byoo.step.state._esc`); the request's parameters
reach it as their JSON text, about six million characters, which opens like the `repr` of a set of texts (`{"...`).
The pattern's quoted member (a run of characters, each plain or escaped) kept one backtracking frame per character,
about 105 bytes each.
This file bounds the peak of the Python heap (`tracemalloc`, which counts the same on Linux and macOS and is not the
process's resident peak a parent's fork carries over on Linux) while each driver runs on a text of the same kind, from
the size of that text as JSON with ASCII escapes (the size the layer writes it at). Each run is a child process with a
time limit. The texts are a quarter of a million characters, so that the unbounded match stays near 200 MB.
"""

from __future__ import annotations

import json
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
LIMIT_SECONDS = 10
CHARACTERS = 250_000
"""The length of each text: a quarter of the million of the hostile values these scale down."""
PER_BYTE = 24
"""Bytes of heap a driver may hold at its peak for each byte of the text as JSON. Measured at a million characters
after the fix: 9.5 (`layer-call-data`, NULs) and 15.3 (`layer-call-names`, right-to-left); at a quarter of a million,
9.4 to 17.5 over the four cases. The driver keeps every outcome and the tool result made of it (each echoing the text);
24 is about one and a half times the larger at a million (the base takes up the rest at a quarter)."""
BASE = 16 * 1024 * 1024
"""Bytes of heap a driver may hold whatever its text: the surface it starts and the outcomes of its calls on an empty
text (under 6 MB measured once the first run has imported and cached what any run needs)."""
TEXTS = {
    "NULs": "\x00",
    "right-to-left characters": "\u05d0\u202e",
}
"""Each kind of text, as the unit its run repeats (`a million NULs`, `a million right-to-left characters` in
`shown_hostile.py`)."""
CASES = [
    ("layer-call-data", "NULs"),
    ("layer-call-names", "right-to-left characters"),
    ("layer-call-data", "right-to-left characters"),
    ("layer-call-names", "NULs"),
]

CHILD = textwrap.dedent(
    """
    import json, sys, tracemalloc
    sys.path.insert(0, {here!r})
    sys.path[:0] = {shared!r}  # what the layer imports: pytest's `pythonpath` does not reach a child
    import surface_child  # registers the drivers
    from shown_drivers import DRIVERS
    from surface_checks import problems

    name, kind, characters = sys.argv[1], sys.argv[2], int(sys.argv[3])
    unit = {texts!r}[kind]
    value = unit * (characters // len(unit))
    list(DRIVERS[name].run(""))  # the first run imports and caches what any run needs: not the text's cost
    tracemalloc.start()
    items = list(DRIVERS[name].run(value))
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    print(json.dumps({{"size": len(json.dumps(value)), "peak": peak, "problems": len(problems(items))}}))
    """
).format(
    here=str(HERE), shared=[str(HERE.parent / "shown"), str(HERE.parent / "support")], texts=TEXTS
)


def _peak(name: str, kind: str) -> dict:
    done = subprocess.run(
        [sys.executable, "-c", CHILD, name, kind, str(CHARACTERS)],
        capture_output=True,
        text=True,
        timeout=LIMIT_SECONDS,
        check=False,
    )
    assert done.returncode == 0, done.stderr[-500:]
    return json.loads(done.stdout.splitlines()[-1])


@pytest.mark.parametrize(("name", "kind"), CASES, ids=[f"{n}|{k}" for n, k in CASES])
def test_a_call_driver_holds_heap_in_proportion_to_its_text(name, kind):
    got = _peak(name, kind)
    bound = PER_BYTE * got["size"] + BASE
    assert got["problems"] == 0
    assert got["peak"] <= bound, (
        f"{name} | {CHARACTERS} {kind}: a heap peak of {got['peak'] / 1e6:.0f} MB, over {bound / 1e6:.0f} MB "
        f"({got['peak'] / got['size']:.0f} bytes for each byte of the text as JSON)"
    )


# ---- the shape test itself, on a quoted member of each kind -------------------------------------------------

SET_CHARACTERS = 1_000_000
"""The length of the quoted member: the million of the hostile values; unbounded, the match holds about 120 MB."""
TEXT_PER_BYTE = 8
"""Bytes of heap the version text of a state may hold at its peak for each byte of the state as JSON: measured at 2.0
(the version text, written once); 8 is four times that. Not `PER_BYTE`: no driver runs here, holding outcomes."""
TEXT_BASE = 1024 * 1024
"""Bytes of heap the version text of a state may hold whatever its size (no surface is started here)."""
QUOTES = {"single": "'", "double": '"'}

SET_CHILD = textwrap.dedent(
    """
    import json, sys, tracemalloc
    from byoo.step.state import version_text

    quote, characters = sys.argv[1], int(sys.argv[2])
    state = {"k": "{" + quote + "a" * characters + quote + "}"}
    tracemalloc.start()
    version_text(state)
    peak = tracemalloc.get_traced_memory()[1]
    print(json.dumps({"size": len(json.dumps(state)), "peak": peak}))
    """
)


@pytest.mark.parametrize("quote", sorted(QUOTES))
def test_a_text_shaped_as_a_set_of_one_long_quoted_text_is_told_in_proportion_to_its_size(quote):
    done = subprocess.run(
        [sys.executable, "-c", SET_CHILD, QUOTES[quote], str(SET_CHARACTERS)],
        capture_output=True,
        text=True,
        timeout=LIMIT_SECONDS,
        check=False,
    )
    assert done.returncode == 0, done.stderr[-500:]
    got = json.loads(done.stdout.splitlines()[-1])
    bound = TEXT_PER_BYTE * got["size"] + TEXT_BASE
    assert got["peak"] <= bound, (
        f"a {quote}-quoted member of {SET_CHARACTERS} characters: a heap peak of {got['peak'] / 1e6:.0f} MB, "
        f"over {bound / 1e6:.0f} MB"
    )

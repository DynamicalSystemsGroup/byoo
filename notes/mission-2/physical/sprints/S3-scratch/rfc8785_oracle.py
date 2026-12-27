"""The oracle check: jcs_example's num and esc against rfc8785 0.1.4 (test-group dependency, not core).

Run:  PYTHONPATH=spec uv run --frozen --with rfc8785==0.1.4 python notes/mission-2/physical/sprints/S3-scratch/rfc8785_oracle.py
"""

import sys
from pathlib import Path

import rfc8785

sys.path.insert(0, str(Path(__file__).parent))
from jcs_example import emit, num

floats = [
    1e21,
    1e-7,
    1.2345678901234568e20,
    1e-6,
    4.5,
    333333333.33333329,
    1e23,
    5e-324,
    1.0,
    1e16,
    1e-5,
    0.1,
    123.456,
    2e-3,
]
assert all(num(x) == rfc8785.dumps(x).decode() for x in floats), "number mismatch"
texts = ["é", "\x01", 'a"b', "\\", "\U0001f600", "\u2028", "\x7f", "tab\t"]
assert all(emit(s) == rfc8785.dumps(s).decode() for s in texts), "string mismatch"
mixed = [["seq", [1, 2.5, None, True, "x"]], ["a", ["b"]]]
assert emit(mixed) == rfc8785.dumps(mixed).decode(), "array mismatch"
print("agrees with rfc8785 on", len(floats), "numbers,", len(texts), "strings and one nested array")

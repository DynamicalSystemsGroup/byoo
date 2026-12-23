"""An example `cases.py` (the shape matrix of A14e's `check_writes`/`names`/`supplied`): one case per shape."""

import collections
import itertools
import sys
import types

from byoo.process import check_attachments, check_writes

# ONTOLOGY: the small accepted process ontology of the unit's own kit (tests/process/engine_kit_a14e.py; the tool
# runs this file with the head's worktree as the working directory)
sys.path.insert(0, "tests/process")
from engine_kit_a14e import ONTOLOGY


def outcome(r):
    return None if r is None else (str(getattr(r, "kind", None)), getattr(r, "cause", None))


WRITTEN = {
    "list": ["T"],
    "tuple": ("T",),
    "set": {"T"},
    "deque": collections.deque(["T"]),
    "iterator": iter(["T"]),
    "map": map(str, ["T"]),
    "chain": itertools.chain(["T"], []),
    "str": "T",
    "bytes": b"T",
    "int": 5,
    "none": None,
}
SUPPLIED = {
    "dict": {},
    "namespace with items (instance attribute)": types.SimpleNamespace(items=lambda: iter(())),
    "mapping proxy": types.MappingProxyType({}),
    "list of pairs": [],
    "none": None,
}

CASES = {
    f"writes:{k}": (lambda v=v: outcome(check_writes(ONTOLOGY, "act", v)))
    for k, v in WRITTEN.items()
}
CASES |= {
    f"attach:{k}": (lambda v=v: outcome(check_attachments(ONTOLOGY, "act", v, "R")))
    for k, v in SUPPLIED.items()
}

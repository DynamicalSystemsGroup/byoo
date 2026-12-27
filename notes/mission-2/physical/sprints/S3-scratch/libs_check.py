from dataclasses import dataclass
from typing import NamedTuple

import msgspec
import pydantic


class Est(NamedTuple):
    l: tuple


@dataclass(frozen=True)
class Finding:
    value: object = None


print("msgspec", msgspec.__version__, "pydantic", pydantic.VERSION)
try:
    print(msgspec.json.encode({("c1", "v"): 1}))
except Exception as e:  # noqa: BLE001 - probe records whatever the library raises
    print("msgspec tuple key:", type(e).__name__, e)
ta = pydantic.TypeAdapter(dict[tuple[str, str], int])
try:
    print("pydantic tuple key dump:", ta.dump_json({("c1", "v"): 1}))
except Exception as e:  # noqa: BLE001 - probe records whatever the library raises
    print("pydantic tuple key:", type(e).__name__, e)
f = Finding(Est((1.0, 2.0)))
print(
    "msgspec NamedTuple in object:",
    msgspec.json.encode(f),
    "->",
    msgspec.json.decode(msgspec.json.encode(f), type=Finding),
)
tf = pydantic.TypeAdapter(Finding)
j = tf.dump_json(f)
print("pydantic:", j, "->", tf.validate_json(j))

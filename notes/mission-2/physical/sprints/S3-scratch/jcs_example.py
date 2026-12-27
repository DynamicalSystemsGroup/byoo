"""S3 and PD-3 scratch: the proposed byte form on one real entry, with the checks quoted in PD-3.

Run from the repository root:  PYTHONPATH=spec uv run --frozen python notes/mission-2/physical/sprints/S3-scratch/jcs_example.py
Needs nothing beyond the repository's own environment (the oracle check, rfc8785_oracle.py, needs --with rfc8785==0.1.4).
Not core code: a sketch of the serialiser (about 45 lines) and of the tagged tree's construction and decoding.
"""

import dataclasses
import hashlib
import json
import math
from decimal import Decimal

from functional import base as ex
from functional.base import Act, Estimated, Who
from logical.processors import Finding


def num(x: float) -> str:
    """ECMAScript Number::toString (RFC 8785 3.2.2.3) from Python's shortest repr; -0.0 gives "0"."""
    if not math.isfinite(x):
        raise ValueError("NaN and infinity have no canonical form")
    if x == 0:
        return "0"
    t = Decimal(repr(abs(x))).normalize().as_tuple()
    digits = "".join(map(str, t.digits))
    k, n = len(digits), len(digits) + t.exponent
    if k <= n <= 21:
        s = digits + "0" * (n - k)
    elif 0 < n <= 21:
        s = digits[:n] + "." + digits[n:]
    elif -6 < n <= 0:
        s = "0." + "0" * (-n) + digits
    else:
        e = n - 1
        s = digits[0] + ("." + digits[1:] if k > 1 else "") + f"e{'+' if e >= 0 else '-'}{abs(e)}"
    return ("-" if x < 0 else "") + s


def esc(s: str) -> str:
    """RFC 8785 3.2.2.2: the required escapes only, raw UTF-8 otherwise; a lone surrogate cannot be encoded."""
    named = {
        '"': '\\"',
        "\\": "\\\\",
        "\b": "\\b",
        "\f": "\\f",
        "\n": "\\n",
        "\r": "\\r",
        "\t": "\\t",
    }
    out = "".join(named.get(c) or (f"\\u{ord(c):04x}" if ord(c) < 0x20 else c) for c in s)
    out.encode("utf-8")  # raises UnicodeEncodeError for a lone surrogate
    return f'"{out}"'


def emit(v) -> str:
    if v is None:
        return "null"
    if v is True or v is False:
        return "true" if v else "false"
    if isinstance(v, str):
        return esc(v)
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return num(v)
    return "[" + ",".join(emit(x) for x in v) + "]"


def order(items):
    """Maps and sets are sorted by the UTF-16 code units of the element's serialised text (RFC 8785 3.2.3's order)."""
    return sorted(items, key=lambda x: emit(x).encode("utf-16-be"))


def tag(v):
    """The tagged tree: base.canonical's, with floats and |n| > 2**53-1 tagged and a NamedTuple a "dc"."""
    if v is None or isinstance(v, (str, bool)):  # bool before int
        return v
    if isinstance(v, int):
        return v if abs(v) <= 2**53 - 1 else ["int", str(v)]
    if isinstance(v, float):
        return ["float", v]
    if isinstance(v, bytes):
        return ["bytes", v.hex()]
    if dataclasses.is_dataclass(v) and not isinstance(v, type):
        return [
            "dc",
            type(v).__name__,
            [[f.name, tag(getattr(v, f.name))] for f in dataclasses.fields(v)],
        ]
    if isinstance(v, tuple) and hasattr(v, "_fields"):
        return ["dc", type(v).__name__, [[f, tag(x)] for f, x in zip(v._fields, v)]]
    if hasattr(v, "items"):
        return ["map", order([tag(k), tag(x)] for k, x in v.items())]
    if isinstance(v, (set, frozenset)):
        return ["set", order(tag(x) for x in v)]
    if isinstance(v, (tuple, list)):
        return ["seq", [tag(x) for x in v]]
    if callable(v):  # declarations only: a function is named, not encoded (PD-3 fingerprint rule)
        return ["ref", f"{v.__module__}:{v.__qualname__}"]
    raise TypeError(f"{type(v).__name__} has no canonical form")


def untag(t, types):
    """Read a tagged tree back; ``types`` maps a dc name to its class. Tuples and lists both come back as tuples."""
    if not isinstance(t, list):
        return t
    kind = t[0]
    if kind == "seq":
        return tuple(untag(x, types) for x in t[1])
    if kind == "set":
        return frozenset(untag(x, types) for x in t[1])
    if kind == "map":
        return {untag(k, types): untag(x, types) for k, x in t[1]}
    if kind == "float":
        return float(t[1])
    if kind == "int":
        return int(t[1])
    if kind == "bytes":
        return bytes.fromhex(t[1])
    return types[t[1]](**{f: untag(x, types) for f, x in t[2]})


def covered(env):
    return [
        [f.name, getattr(env, f.name)]
        for f in dataclasses.fields(env)
        if f.name not in ("id", "hash")
    ]


def digest(env, payload, schema="byoo.entry/1"):
    body = emit(tag([covered(env), payload])).encode("utf-8")
    return body, hashlib.sha256(schema.encode() + b"\n" + body).hexdigest()


def line_of(z, source="urn:byoo:example"):
    """The stored line (PD-4's CloudEvents-shaped line; None omitted) of an entry: env plain, data the tagged tree."""
    env = z.env
    line = {
        "specversion": "1.0",
        "id": env.id,
        "source": source,
        "type": env.kind,
        "subject": env.case,
        "datacontenttype": "application/json",
        "data": tag(z.payload),
        "byooschema": "byoo.entry/1",
        "n": env.n,
        "actor": None
        if env.actor is None
        else {"subject": env.actor.subject, "claims": list(env.actor.claims)},
        "roles": None if env.roles is None else [t for t in tag(env.roles)[1]],
        "versions": dict(env.versions),
        "hash": env.hash,
        "provenance": env.provenance,
        "time": getattr(env, "time", None) or None,
    }
    return {k: v for k, v in line.items() if v is not None}


def verify(line):
    """What an outside verifier does with only the table in PD-3 and RFC 8785: line -> tree -> bytes -> digest."""
    big = lambda n: n if abs(n) <= 2**53 - 1 else ["int", str(n)]
    a = line.get("actor")
    pairs = [
        ("case", line.get("subject")),
        ("n", big(line["n"])),
        (
            "actor",
            None
            if a is None
            else ["dc", "Who", [["subject", a["subject"]], ["claims", ["seq", list(a["claims"])]]]],
        ),
        ("roles", None if "roles" not in line else ["set", order(line["roles"])]),
        ("versions", ["map", order([k, v] for k, v in line.get("versions", {}).items())]),
        ("kind", line["type"]),
        ("provenance", line["provenance"]),
    ]
    pairs.append(("time", line["time"]))  # PD-4 refuses an entry without time
    tree = ["seq", [["seq", [["seq", [k, v]] for k, v in pairs]], line["data"]]]
    body = emit(tree).encode("utf-8")
    return body, hashlib.sha256(line["byooschema"].encode() + b"\n" + body).hexdigest()


def fingerprint(decl, schema="byoo.decls/1"):
    """The declarations' fingerprint: the tagged tree of the data part (callables as refs), the same serialiser."""
    body = emit(tag(decl)).encode("utf-8")
    return hashlib.sha256(schema.encode() + b"\n" + body).hexdigest()


if __name__ == "__main__":
    vectors = [
        (1e21, "1e+21"),
        (1e-7, "1e-7"),
        (1.2345678901234568e20, "123456789012345680000"),
        (1e-6, "0.000001"),
        (4.5, "4.5"),
        (333333333.33333329, "333333333.3333333"),
        (1e23, "1e+23"),
        (5e-324, "5e-324"),
        (1.0, "1"),
        (-0.0, "0"),
        (1e16, "10000000000000000"),
        (1e-5, "0.00001"),
    ]
    for x, want in vectors:
        assert num(x) == want, (x, num(x), want)
    print("number vectors ok:", len(vectors))

    e = ex.Event(
        "write",
        "c1",
        3,
        Who("ann", ("author",)),
        frozenset({"writer", "editor"}),
        {
            "text": "héllo",
            "x": 1.0,
            "big": 10**16,
            "f": 1e16,
            "neg": -0.0,
            "tags": frozenset({"\ue000", "\U0001f600"}),
        },
        False,
    )
    z = ex.entry(e, versions={"class": "1", "metric": "2"})
    body, dig = digest(z.env, z.payload)
    print("proposed body:", len(body), "bytes")
    print(body.decode())
    print("sha256(schema + newline + body) =", dig)

    old = ex._dump(ex.canonical([covered(z.env), z.payload]))
    print("current form:", len(old.encode()), "bytes, sha256 =", ex._h(z.env, z.payload))
    print(old)

    print("current form, the set   :", ex._dump(ex.canonical(frozenset({"\ue000", "\U0001f600"}))))
    print("proposed form, the set  :", emit(tag(frozenset({"\ue000", "\U0001f600"}))))
    pair = frozenset({"~", "\u00e9"})
    print("current form, {~, e-acute}     :", ex._dump(ex.canonical(pair)))
    print("proposed form, {~, e-acute}    :", emit(tag(pair)))
    print(
        "-0.0 and 0.0 hash alike    :",
        digest(z.env, {"a": -0.0})[1] == digest(z.env, {"a": 0.0})[1],
    )
    print(
        "1 and 1.0 hash differently :", digest(z.env, {"a": 1})[1] != digest(z.env, {"a": 1.0})[1]
    )
    print(
        "True and 1 hash differently:", digest(z.env, {"a": True})[1] != digest(z.env, {"a": 1})[1]
    )
    for bad, what in [(float("nan"), "NaN"), ("\ud800", "lone surrogate")]:
        try:
            digest(z.env, {"a": bad})
        except (ValueError, UnicodeEncodeError) as err:
            print(f"{what}: {type(err).__name__}")

    types = {c.__name__: c for c in (Finding, Act, Estimated, Who)}
    f = Finding(
        Act("write", "c1", {"text": "t"}),
        "c1",
        Estimated((1.0,), (0.5,), {"k": {("c1", "v"): 1}}),
        None,
    )
    back = untag(tag(f), types)
    print(
        "Finding with Estimated in an object field and a tuple-keyed map round-trips:",
        back
        == Finding(
            Act("write", "c1", {"text": "t"}),
            "c1",
            Estimated((1.0,), (0.5,), {"k": {("c1", "v"): 1}}),
            None,
        ),
    )

    # Line to tree to hash (R-H): a timed entry with a composite subject (R-I), written as PD-4's line and verified.
    from logical.clock import TimedEnvelope

    def timed(actor):
        ev = ex.Event(
            "write",
            "c1",
            3,
            actor,
            frozenset({"writer", "editor"}),
            {"text": "h\u00e9llo", "x": 1.0},
            False,
        )
        z0 = ex.entry(ev, versions={"class": "1"})
        env = TimedEnvelope(
            **{f.name: getattr(z0.env, f.name) for f in dataclasses.fields(ex.Envelope)},
            time="2026-12-27T02:00:00+00:00",
        )
        h = digest(env, z0.payload)[1]
        return ex.Entry(dataclasses.replace(env, id=f"z-{h[:16]}", hash=h), z0.payload)

    za = timed(Who("https://idp-a.example#ann", ("author",)))
    zb = timed(Who("https://idp-b.example#ann", ("author",)))
    ln = line_of(za)
    print("line:", json.dumps(ln, ensure_ascii=False))
    vbody, vdig = verify(ln)
    print("verifier's digest equals the line's hash:", vdig == ln["hash"], "|", vdig)
    print("two issuers, one sub, distinct hashes:", za.env.hash != zb.env.hash)
    print(
        "claims order matters:",
        digest(za.env, {})[1]
        != digest(dataclasses.replace(za.env, actor=Who(za.env.actor.subject, ("b", "a"))), {})[1],
    )
    print(
        "order of {a, 'a b', 'a!'}: tree",
        [t for t in tag(frozenset({"a", "a b", "a!"}))[1]],
        "raw",
        sorted(["a", "a b", "a!"]),
    )

    from logical.examples import minimal

    decl = minimal.review()
    print("decls fingerprint:", fingerprint(decl))
    print("callables are refs:", emit(tag(minimal.has_text)))

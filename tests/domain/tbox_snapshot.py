"""Helper for WP5b R-3: a plain-data snapshot of every public name and value of SCAT's tbox module.

The module is loaded from its file, so the root environment (which does not install scat_tools)
can compare it. `python tests/domain/tbox_snapshot.py --write` rewrites the pinned snapshot; it was
taken from the module as it stood before the loader refactor (WP5b U2), on the TTL of ae1ba7d.
"""

import dataclasses
import importlib.util
import json
import sys
import types
from importlib import resources
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TBOX_PY = ROOT / "packages" / "scat-tools" / "src" / "scat_tools" / "tbox.py"
SNAPSHOT = Path(__file__).resolve().parent / "data" / "tbox_ae1ba7d.json"
MODULE_NAME = "scat_tools_tbox_under_test"


def load_module():
    spec = importlib.util.spec_from_file_location(MODULE_NAME, TBOX_PY)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[MODULE_NAME] = mod  # dataclasses look the module up by name
    # The root environment does not install scat_tools, and importing its package pulls in the whole
    # tool. ttl_text() asks for the shipped copy by package name: answer with the source folder,
    # where there is no copy, so that it reads ontology/scat.ttl as it does in a checkout.
    real_files = resources.files
    resources.files = lambda name: TBOX_PY.parent
    try:
        spec.loader.exec_module(mod)
    finally:
        resources.files = real_files
    return mod


def plain(obj, depth=0):
    """Reduce a value to JSON data: every public field and property of a dataclass, recursively."""
    if depth > 12:
        raise RecursionError("snapshot too deep")
    if obj is None or isinstance(obj, (bool, int, float, str)):
        return obj
    if isinstance(obj, (tuple, list)):
        return [plain(x, depth + 1) for x in obj]
    if isinstance(obj, (set, frozenset)):
        return sorted(plain(x, depth + 1) for x in obj)
    if isinstance(obj, dict):
        return [[plain(k, depth + 1), plain(v, depth + 1)] for k, v in obj.items()]  # keeps order
    if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
        out = {"__class__": type(obj).__name__}
        for name in dir(obj):
            if name.startswith("_"):
                continue
            val = getattr(obj, name)
            if callable(val):
                continue
            out[name] = plain(val, depth + 1)
        return out
    raise TypeError(f"cannot snapshot {type(obj)}")


def snapshot(mod) -> dict:
    names = {}
    for name in sorted(vars(mod)):
        if name.startswith("_"):
            continue
        val = getattr(mod, name)
        if isinstance(val, types.ModuleType):
            names[name] = {"kind": "module"}
        elif isinstance(val, type):
            members = sorted(n for n in dir(val) if not n.startswith("_"))
            names[name] = {"kind": "class", "members": members}
        elif callable(val):
            names[name] = {"kind": "callable"}
        elif type(val).__module__ == "builtins" or dataclasses.is_dataclass(val):
            names[name] = {"kind": "value", "value": plain(val)}
        else:
            names[name] = {"kind": type(val).__name__}
    # methods with arguments, probed on the real TBox
    t = mod.TBOX
    probes = {}
    for e in t.edge_types.values():
        for a, b in e.ends:
            probes[f"between:{a}:{b}"] = t.edge_type_between(a, b).slug
        for spelling in (e.verb, e.slug, e.verb.upper()):
            probes[f"named:{spelling}"] = t.edge_type_named(spelling).slug
        probes[f"joins:{e.slug}"] = [
            e.joins(a, b) for a in (None, *t.layers) for b in (None, *t.layers)
        ]
    probes["named:none"] = t.edge_type_named("no such verb")
    probes["between:none"] = t.edge_type_between("x", "y")
    for pt in t.page_types.values():
        probes[f"field:{pt.slug}"] = [plain(pt.field(f.key)) == plain(f) for f in pt.fields] + [
            pt.field("no_such_key")
        ]
    return {"names": names, "probes": probes}


if __name__ == "__main__":
    if sys.argv[1:] == ["--write"]:
        SNAPSHOT.write_text(json.dumps(snapshot(load_module()), indent=1, sort_keys=True) + "\n")
        print("wrote", SNAPSHOT)

"""Helper for WP5b U3: SCAT's `checks/problem.py` loaded from its file in the root environment.

The root environment does not install scat_tools, and importing its package pulls in the whole tool.
problem.py needs two things of it: `scat_tools.fix` (a type used in an annotation) and `scat_tools.tbox`
(the facade over the base's loader, itself loaded from its file here). Both are put in `sys.modules`
for the duration of the load and taken out again.
"""

import importlib.util
import sys
import types
from pathlib import Path

from tbox_snapshot import load_module as load_tbox

ROOT = Path(__file__).resolve().parents[2]
SCAT_SRC = ROOT / "packages" / "scat-tools" / "src" / "scat_tools"
PROBLEM_PY = SCAT_SRC / "checks" / "problem.py"
TTL = ROOT / "packages" / "scat-tools" / "ontology" / "scat.ttl"
RULES_INI = SCAT_SRC / "checks" / "rules.ini"


def load_problem():
    names = ("scat_tools", "scat_tools.fix", "scat_tools.tbox", "scat_tools.checks")
    saved = {n: sys.modules.get(n) for n in names}
    pkg = types.ModuleType("scat_tools")
    pkg.__path__ = [str(SCAT_SRC)]
    fix = types.ModuleType("scat_tools.fix")
    fix.Fix = type("Fix", (), {})
    tbox = load_tbox()
    # ttl_text() asks the installed package for its copy of the TTL; answer with the file of the checkout
    tbox.ttl_text = lambda: TTL.read_text(encoding="utf-8")
    sys.modules.update({"scat_tools": pkg, "scat_tools.fix": fix, "scat_tools.tbox": tbox})
    try:
        spec = importlib.util.spec_from_file_location("scat_problem_under_test", PROBLEM_PY)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = mod  # dataclasses look the module up by name
        spec.loader.exec_module(mod)
        return mod
    finally:
        for n, old in saved.items():
            if old is None:
                sys.modules.pop(n, None)
            else:
                sys.modules[n] = old

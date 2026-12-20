"""Oracle run of the TS-1 spike (WP2 R-10): SCAT's own checker on the same 10 cases as requiredfrom_shacl.py.

Runs scat-tools' `check_page` and `check_page_at_done` (reference checkout ae1ba7d, read only) on one stakeholder
page per case, in a temporary directory, and prints the (severity, rule, field) of each message. The unrelated
vault-configuration message SCAT-CAP-CONFIG is left out. Command (no bytecode written into the checkout):
    PYTHONDONTWRITEBYTECODE=1 uv run --isolated --no-project --python 3.12 --with pydantic --with PyYAML \
        --with rdflib python docs/trade-studies/spikes/ts1/scat_oracle.py
"""

import os
import sys
import tempfile
from pathlib import Path


def _refs():
    for c in [
        os.environ.get("BYOO_REFS"),
        *(str(a / "byoo-refs") for a in Path(__file__).resolve().parents),
    ]:
        if c and (Path(c) / "scat-tools/src").is_dir():
            return Path(c)
    raise SystemExit("reference checkouts not found; set BYOO_REFS")


sys.path.insert(0, str(_refs() / "scat-tools/src"))
from scat_tools.checks import check_page, check_page_at_done
from scat_tools.vault import read_vault


def doc(status, missing):
    L = ["---", "type: stakeholder"]
    if status:
        L.append(f"status: {status}")
    if "title" not in missing:
        L.append('title: "Staff"')
    if "description" not in missing:
        L.append('description: "D"')
    return "\n".join(L + ["---", ""])


CASES = [
    ("stub", ["description"], 0),
    ("draft", ["description"], 0),
    ("done", ["description"], 0),
    ("draft", ["description"], 1),
    ("stub", ["title"], 0),
    ("stub", ["status"], 0),
    ("draft", ["title"], 0),
    ("done", ["title", "description"], 0),
    ("done", [], 0),
    (None, ["description"], 0),
]
for status, missing, asdone in CASES:
    d = Path(tempfile.mkdtemp())
    (d / "stakeholder").mkdir()
    (d / "stakeholder/staff.md").write_text(doc(None if "status" in missing else status, missing))
    v = read_vault(d)
    rep = (check_page_at_done if asdone else check_page)(v, "stakeholder/staff.md")
    print(
        status,
        missing,
        asdone,
        sorted(
            {
                (p.severity, p.rule, p.field)
                for p in [*rep.errors, *rep.warnings]
                if p.rule != "SCAT-CAP-CONFIG"
            }
        ),
    )

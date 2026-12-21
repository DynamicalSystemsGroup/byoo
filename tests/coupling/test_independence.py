"""R-22, base side: the factors stay independent in code."""

import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[2] / "src" / "byoo"


def run(code):
    done = subprocess.run([sys.executable, "-c", code], check=False, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr


def test_independence_coupling_imports_with_domain_and_scat_blocked():
    run(
        "import sys\n"
        "for m in ('scat_tools', 'byoo.domain', 'byoo.tiers', 'byoo.assembly'):\n"
        "    sys.modules[m] = None\n"
        "import byoo.coupling\n"
        "assert not any(m.split('.')[0] == 'scat_tools' for m in sys.modules if sys.modules[m])\n"
    )


# byoo/__init__ imports no half (F3), so process could be blocked here too; the source scan covers it.


def test_independence_process_imports_with_coupling_blocked():
    run(
        "import sys\n"
        "for m in ('byoo.coupling', 'byoo.tiers', 'byoo.assembly', 'byoo.domain'):\n"
        "    sys.modules[m] = None\n"
        "import byoo.process\n"
    )


def test_independence_domain_imports_with_coupling_blocked():
    run("import sys\nsys.modules['byoo.coupling'] = None\nimport byoo.domain\n")


def test_independence_sources():
    barred = {
        "process": ("byoo.coupling", "byoo.tiers", "byoo.assembly", "byoo.domain"),
        "domain": ("byoo.coupling",),
        "coupling": ("byoo.process", "byoo.domain", "scat_tools"),
    }
    for pkg, names in barred.items():
        for path in (SRC / pkg).rglob("*.py"):
            text = path.read_text()
            for n in names:
                assert n not in text, (path, n)

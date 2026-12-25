"""R-11: the base runs with no pairing and imports nothing from one."""

from pathlib import Path

from child import run_child

SRC = Path(__file__).resolve().parents[2] / "src" / "byoo"


def test_independence_import_with_scat_tools_blocked():
    """byoo.process imports with scat_tools (and byoo.domain) blocked in sys.modules."""
    code = (
        "import sys\n"
        "sys.modules['scat_tools'] = None\n"
        "sys.modules['byoo.domain'] = None\n"
        "import byoo.process\n"
        "assert not any(m.split('.')[0] == 'scat_tools' for m in sys.modules if sys.modules[m])\n"
    )
    done = run_child(code)
    assert done.returncode == 0, done.stderr


def test_independence_no_import_of_a_pairing_in_the_source():
    for path in SRC.rglob("*.py"):
        text = path.read_text()
        assert "scat_tools" not in text, path
        if "process" in path.parts:
            assert "byoo.domain" not in text, path

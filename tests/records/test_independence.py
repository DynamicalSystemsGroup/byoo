"""R-14: the base holds no vocabulary and no policy, and imports no pairing."""

from __future__ import annotations

import ast
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src" / "byoo" / "records"
SCRIPT = ROOT / "scripts" / "check_vocabulary.py"


def vocabulary(base: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--base", str(base)],
        check=False,
        capture_output=True,
        text=True,
        cwd=ROOT,
    )


def test_records_and_the_command_import_and_run_with_the_pairing_and_the_domain_half_blocked(
    tmp_path,
):
    code = (
        "import sys\n"
        "sys.modules['scat_tools'] = None\n"
        "sys.modules['byoo.domain'] = None\n"
        "import byoo.records as r\n"
        f"s = r.RecordStore({str(tmp_path / 'x')!r}, actor=lambda: 'alice')\n"
        "w = s.append('Waiver', constraint='c', subject='s', justification='j')\n"
        "assert s.records() == (w,)\n"
        "import io\n"
        "import byoo.records.command as c\n"
        "out = io.StringIO()\n"
        "assert c.main(['--help'], stdout=out) == 0 and 'init' in out.getvalue()\n"
        f"assert c.main(['init', '--vault', {str(tmp_path / 'v')!r}], stdout=out) == 0\n"
        "assert not any(m.split('.')[0] == 'scat_tools' for m in sys.modules if sys.modules[m])\n"
    )
    done = subprocess.run([sys.executable, "-c", code], check=False, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr


def test_the_source_imports_nothing_of_a_pairing_or_the_domain_half():
    assert list(SRC.glob("*.py"))
    for path in SRC.glob("*.py"):
        for node in ast.walk(ast.parse(path.read_text())):
            names = []
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [node.module or ""]
            for n in names:
                assert n.split(".")[0] != "scat_tools", (path, n)
                assert not n.startswith("byoo.domain"), (path, n)
                assert not n.startswith(("byoo.coupling", "byoo.tiers", "byoo.assembly")), (path, n)


def test_the_vocabulary_script_is_clean_over_the_base():
    done = vocabulary(ROOT / "src" / "byoo")
    assert done.returncode == 0, done.stdout + done.stderr


def test_a_seeded_pairing_status_word_in_a_scratch_copy_fails(tmp_path):
    copy = tmp_path / "records"
    shutil.copytree(SRC, copy, ignore=shutil.ignore_patterns("__pycache__"))
    assert vocabulary(copy).returncode == 0
    with (copy / "kinds.py").open("a") as f:
        f.write('\nSEEDED = "draft"\n')
    done = vocabulary(copy)
    assert done.returncode == 1 and "draft" in done.stdout


def test_a_seeded_import_of_the_pairing_fails_the_import_rule(tmp_path):
    copy = tmp_path / "records"
    shutil.copytree(SRC, copy, ignore=shutil.ignore_patterns("__pycache__"))
    with (copy / "store.py").open("a") as f:
        f.write("\nimport scat_tools\n")
    assert vocabulary(copy).returncode == 1

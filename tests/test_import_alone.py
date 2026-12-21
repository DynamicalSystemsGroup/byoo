"""The halves of the base import alone (WP5c-U12 follow-up F3): `import byoo` does not import the process half
or the records, so `byoo.domain` can be imported without them, and each half is still reached as before."""

import subprocess
import sys


def run(code: str) -> None:
    done = subprocess.run([sys.executable, "-c", code], check=False, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr


def test_the_domain_half_imports_alone():
    run(
        "import sys\n"
        "import byoo.domain\n"
        "loaded = sorted(m for m in sys.modules if m.split('.')[:2] in (['byoo', 'process'], ['byoo', 'records']))\n"
        "assert not loaded, loaded\n"
    )


def test_the_process_half_imports_alone():
    run(
        "import sys\n"
        "import byoo.process\n"
        "loaded = sorted(m for m in sys.modules if m.split('.')[:2] in (['byoo', 'domain'], ['byoo', 'records']))\n"
        "assert not loaded, loaded\n"
    )


def test_each_half_is_still_reached_from_the_package_as_before():
    run(
        "import byoo\n"
        "from byoo import domain, process, records\n"
        "assert byoo.process is process and byoo.records is records and byoo.domain is domain\n"
        "assert byoo.process.Role and byoo.records.Record and byoo.domain.load_domain\n"
        "assert byoo.__version__ and set(byoo.__all__) == {'__version__', 'domain', 'process', 'records'}\n"
    )
    run(
        "import byoo\nassert byoo.process.Role\n"
    )  # a bare attribute read, with nothing imported before

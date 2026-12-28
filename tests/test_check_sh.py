"""scripts/check.sh takes two flags, --full and --checks; the SCAT flags and their resolutions are gone (WP18-U4).

The first mission's SCAT tier (--scat, the --scat-judge test hook, the baseline judge) went with
packages/scat-tools and baselines/. What stays is refused loudly: a removed flag exits 2 with the usage
message, so that an old command line or CI job fails at once and does not run something else.
"""

import os
import re
import signal
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
CHECK = ROOT / "scripts" / "check.sh"
USAGE = "usage: scripts/check.sh [--full|--checks]"


def run_refused(*args):
    """Run check.sh with `args`, which it must refuse at once; fail if it starts running the resolutions."""
    proc = subprocess.Popen(
        [str(CHECK), *args],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        start_new_session=True,
    )
    try:
        out, err = proc.communicate(timeout=30)
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid, signal.SIGKILL)
        proc.communicate()
        pytest.fail(f"check.sh {' '.join(args)} was not refused: it ran the resolutions")
    return proc.returncode, out, err


@pytest.mark.parametrize(
    "args",
    [
        ("--scat",),
        ("--scat-judge",),
        ("--scat-judge", str(Path(__file__))),
        ("--bogus",),
        ("--full", "--checks"),
        ("--checks", "--scat"),
    ],
)
def test_an_unknown_flag_or_a_second_argument_is_refused_with_the_usage(args):
    code, out, err = run_refused(*args)
    assert code == 2, (out, err)
    assert USAGE in err, err


def test_the_usage_lists_only_the_kept_flags():
    _, _, err = run_refused("--bogus")
    flags = set(re.findall(r"--[a-z-]+", err))
    assert flags == {"--full", "--checks"}, err


def test_the_header_documents_exactly_the_kept_flags():
    header = [ln for ln in CHECK.read_text().splitlines() if ln.startswith("#")]
    documented = {
        m.group(1) for ln in header if (m := re.match(r"#\s+\./scripts/check\.sh (--[a-z-]+)", ln))
    }
    assert documented == {"--full", "--checks"}, header


def test_nothing_of_the_scat_tier_is_left_in_the_script():
    text = CHECK.read_text().lower()
    for gone in (r"scat", r"baselines/", r"--all-packages", r"(?<![-\w])packages/"):
        assert not re.search(gone, text), gone

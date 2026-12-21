"""scripts/check.sh --scat-judge: the exact-skips rule of decision F-1 (WP4-F1)."""

import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
CHECK = ROOT / "scripts" / "check.sh"


def _baseline(key):
    for line in (ROOT / "baselines" / "scat-tools.md").read_text().splitlines():
        if line.startswith(f"{key}: "):
            return int(line.split(": ")[1])
    raise KeyError(key)


TOTAL = _baseline("Total")
PASSED = _baseline("Passed")


def judge(tmp_path, platform, passed, skipped, extra=""):
    f = tmp_path / "pytest.out"
    f.write_text(f"{passed} passed, {skipped} skipped{extra} in 439.59s (0:07:19)\n")
    env = {"PATH": "/usr/bin:/bin:/usr/local/bin", "SCAT_JUDGE_PLATFORM": platform}
    return subprocess.run(
        [str(CHECK), "--scat-judge", str(f)],
        check=False,
        capture_output=True,
        text=True,
        env=env,
        cwd=ROOT,
    )


@pytest.mark.parametrize(
    ("platform", "skipped", "ok"),
    [("Darwin", 26, True), ("Linux", 33, True), ("Darwin", 33, False), ("Linux", 26, False)]
    + [(p, n, False) for p in ("Darwin", "Linux") for n in range(27, 33)],
)
def test_exact_skips_per_platform(tmp_path, platform, skipped, ok):
    r = judge(tmp_path, platform, TOTAL - skipped, skipped)
    assert (r.returncode == 0) == ok, r.stdout + r.stderr


@pytest.mark.parametrize(("platform", "skipped"), [("Darwin", 26), ("Linux", 33)])
def test_wrong_total_fails(tmp_path, platform, skipped):
    assert judge(tmp_path, platform, TOTAL - skipped - 1, skipped).returncode != 0
    assert judge(tmp_path, platform, TOTAL - skipped + 1, skipped).returncode != 0


def test_failures_fail_even_with_right_counts(tmp_path):
    assert judge(tmp_path, "Darwin", PASSED, 26, extra=", 1 failed").returncode != 0


def test_other_platform_fails_naming_it(tmp_path):
    r = judge(tmp_path, "Plan9", PASSED, 26)
    assert r.returncode != 0
    assert "Plan9" in r.stderr

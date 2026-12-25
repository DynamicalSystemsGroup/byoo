"""The form guard lets an evaluator agent bring the disposable form up and down for its own run only.

The ruling it answers: (a) no image builds: the service image the gate tree built must exist, else the run stops
with one line naming it, and nothing is built; (b) one form at a time, through a lock file taken with noclobber,
never overwritten and removed only by its owner; (c) never while a gate runs: a gate lock present refuses, and so
does an unset gate lock variable; (d) down.sh on every exit path, and containers of the form's compose project
left after it are recorded in the caller's findings file, one line each, with a non-zero exit.

No Docker is used: `docker`, up.sh and down.sh are stand-ins in tmp_path that log each call.
"""

from __future__ import annotations

import os
import re
import signal
import subprocess
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
FORM = ROOT / "scripts" / "usertest" / "form.sh"
COMPOSE = ROOT / "deploy" / "compose.yaml"
PROJECT = "byoo-surface-disposable"
FAKE_DOCKER = """#!/bin/sh
echo "docker $*" >> "$FAKE_LOG"
case "$1 $2" in
  "image inspect") [ -z "$FAKE_IMAGE_MISSING" ] || { echo "no such image" >&2; exit 1; }; exit 0 ;;
esac
if [ "$1" = ps ]; then [ -f "$FAKE_LEFTOVERS" ] && cat "$FAKE_LEFTOVERS"; exit 0; fi
exit 0
"""


def service_image() -> str:
    """The tag compose.yaml gives the service it builds: the image up.sh runs with --no-build."""
    return re.search(r"^\s+image:\s*(byoo-surface:\S+)", COMPOSE.read_text(), re.MULTILINE).group(1)


@pytest.fixture
def form(tmp_path: Path) -> dict[str, str]:
    deploy = tmp_path / "deploy"
    (deploy / "disposable").mkdir(parents=True)
    (deploy / "compose.yaml").write_text(COMPOSE.read_text())
    bin_ = tmp_path / "bin"
    bin_.mkdir()
    for path, body in (
        (bin_ / "docker", FAKE_DOCKER),
        (
            deploy / "disposable" / "up.sh",
            '#!/bin/sh\necho "up.sh $*" >> "$FAKE_LOG"\nexit "${FAKE_UP_RC:-0}"\n',
        ),
        (deploy / "disposable" / "down.sh", '#!/bin/sh\necho "down.sh $*" >> "$FAKE_LOG"\n'),
    ):
        path.write_text(body)
        path.chmod(0o755)
    return {
        "PATH": f"{bin_}:/usr/bin:/bin",
        "HOME": str(tmp_path),
        "BYOO_FORM_SCRIPTS": str(deploy / "disposable"),
        "BYOO_FORM_LOCK": str(tmp_path / "form.lock"),
        "BYOO_GATE_LOCK": str(tmp_path / "gate.lock"),
        "FAKE_LOG": str(tmp_path / "calls.log"),
        "FAKE_LEFTOVERS": str(tmp_path / "leftovers"),
        "FINDINGS": str(tmp_path / "findings.txt"),
    }


def run(env: dict[str, str], *args: str) -> subprocess.CompletedProcess[str]:
    cmd = ["bash", str(FORM), "--findings", env["FINDINGS"], *args]
    return subprocess.run(cmd, check=False, env=env, capture_output=True, text=True, timeout=30)


def calls(env: dict[str, str]) -> list[str]:
    log = Path(env["FAKE_LOG"])
    return log.read_text().splitlines() if log.exists() else []


def test_a_second_up_while_the_lock_is_held_is_refused_and_the_lock_is_unchanged(form):
    assert run(form, "up", "first").returncode == 0
    lock = Path(form["BYOO_FORM_LOCK"])
    held = lock.read_text()
    assert "first" in held
    second = run(form, "up", "second")
    assert second.returncode != 0
    assert lock.read_text() == held
    assert [c for c in calls(form) if c.startswith("up.sh")] == ["up.sh "]
    assert run(form, "down", "second").returncode != 0, "only the owner removes the lock"
    assert lock.read_text() == held


def test_a_gate_lock_present_refuses_up(form):
    Path(form["BYOO_GATE_LOCK"]).write_text("123\n")
    result = run(form, "up", "r1")
    assert result.returncode != 0
    assert not any(c.startswith(("up.sh", "down.sh")) for c in calls(form))
    assert not Path(form["BYOO_FORM_LOCK"]).exists()


def test_an_unset_gate_lock_variable_refuses_up(form):
    del form["BYOO_GATE_LOCK"]
    assert run(form, "up", "r1").returncode != 0
    assert not any(c.startswith("up.sh") for c in calls(form))


def test_a_missing_image_refuses_up_in_one_line_and_builds_nothing(form):
    form["FAKE_IMAGE_MISSING"] = "1"
    result = run(form, "up", "r1")
    assert result.returncode != 0
    lines = result.stderr.strip().splitlines()
    assert len(lines) == 1 and service_image() in lines[0]
    assert f"docker image inspect {service_image()}" in calls(form)
    assert not any("build" in c for c in calls(form))
    assert not any(c.startswith("up.sh") for c in calls(form))
    assert not Path(form["BYOO_FORM_LOCK"]).exists()


def test_with_runs_down_when_the_command_fails(form):
    result = run(form, "with", "r1", "--entries", "ant", "--", "sh", "-c", "exit 7")
    assert result.returncode != 0
    ran = [c for c in calls(form) if c.startswith(("up.sh", "down.sh"))]
    assert ran == ["up.sh --entries ant", "down.sh "]
    assert not Path(form["BYOO_FORM_LOCK"]).exists()


def test_with_runs_down_when_killed_by_term(form, tmp_path):
    started = tmp_path / "started"
    cmd = ["bash", str(FORM), "--findings", form["FINDINGS"], "with", "r1", "--"]
    proc = subprocess.Popen([*cmd, "sh", "-c", f"touch {started}; exec sleep 30"], env=form)
    deadline = time.monotonic() + 10
    while not started.exists() and time.monotonic() < deadline:
        time.sleep(0.05)
    assert started.exists()
    proc.send_signal(signal.SIGTERM)
    assert proc.wait(timeout=10) != 0
    assert any(c.startswith("down.sh") for c in calls(form))
    assert not Path(form["BYOO_FORM_LOCK"]).exists()


def test_leftover_containers_are_written_to_the_findings_file_with_a_non_zero_exit(form):
    Path(form["FAKE_LEFTOVERS"]).write_text(f"{PROJECT}-surface-1\n{PROJECT}-proxy-1\n")
    result = run(form, "with", "r1", "--", "true")
    assert result.returncode != 0
    found = Path(form["FINDINGS"]).read_text().splitlines()
    assert len(found) == 2
    assert f"{PROJECT}-surface-1" in found[0] and f"{PROJECT}-proxy-1" in found[1]
    assert any(c.startswith("docker ps") and PROJECT in c for c in calls(form))


def test_the_lock_is_released_after_down(form):
    assert run(form, "up", "r1").returncode == 0
    assert Path(form["BYOO_FORM_LOCK"]).exists()
    result = run(form, "down", "r1")
    assert result.returncode == 0
    assert any(c.startswith("down.sh") for c in calls(form))
    assert not Path(form["BYOO_FORM_LOCK"]).exists()
    assert not Path(form["FINDINGS"]).exists() or not Path(form["FINDINGS"]).read_text()
    assert run(form, "with", "r2", "--", "true").returncode == 0
    assert not os.path.exists(form["BYOO_FORM_LOCK"])

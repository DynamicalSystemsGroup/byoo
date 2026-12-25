"""The run harness starts a fresh agent user in the sandbox, collects its output by pipes and stops it with TERM.

The harness is `scripts/usertest/harness.py --out DIR [--brief FILE] [--client SOURCE] [--document FILE]...
[--env NAME=VALUE]... [--pass NAME]... [--timeout SECONDS] -- COMMAND...`. What it must do, from the rulings
every run carries (the rulings on how runs are made) and the sandbox's own form (`scripts/usertest/sandbox.sh`):

- each agent user starts in a fresh working folder with a fresh home, made by the sandbox; the home holds only
  what the run gives (the brief, the documents and the client, as one folder, `$SANDBOX_CLIENT`);
- the documents keep their places relative to one another (each at its path from the folder all of them share,
  under `$SANDBOX_CLIENT/documents`), so a relative link between two given documents resolves; a document not
  given is not copied in, and a link to it stays unresolved;
- the brief also reaches the agent on its standard input;
- pipes only: the agent's standard output and error are pipes, copied by the harness into `agent.out` and
  `agent.err` in DIR; the files the agent leaves in its working folder are copied into `DIR/work` after the run;
- the agent's environment is the one the run gives (a fixed PATH, HOME and TMPDIR naming the home, the client,
  and each `--env` and `--pass` variable), never the caller's; its tools can make files under `$TMPDIR`;
- the agent reaches a hosted instance on the loopback address (the network is open; no provider is called);
- a run past its time is stopped with TERM, never INT: the sandbox then exits 143;
- processes the agent left behind are recorded, with their pids, as harness findings and stopped by pid;
- a client source the sandbox refuses is refused before anything runs (exit 2);
- `DIR/run.json` records the command, the exit status, the stop, the leftovers and the harness findings.

On Linux the sandbox (bwrap) ends its pid namespace when TERM stops it: the client's own TERM trap never runs,
and the processes it left end with the namespace, leaving none to record. Runs are made on macOS, so the two
tests of the stop and the leftovers skip on Linux, with that reason; a test pins each skip.

Every agent here is a stand-in shell script, never a live agent or provider. The stand-ins print only their own
data, never a file of the repository.
"""

from __future__ import annotations

import http.server
import json
import os
import shutil
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest
from support import budgets

ROOT = Path(__file__).resolve().parents[2]
HARNESS = ROOT / "scripts" / "usertest" / "harness.py"
SHARED = Path("/private/tmp") if sys.platform == "darwin" else Path("/tmp")
pytestmark = pytest.mark.skipif(
    not any(shutil.which(m) for m in ("sandbox-exec", "bwrap")),
    reason="no sandbox mechanism on this machine (neither sandbox-exec nor bwrap on the path)",
)


def stand_in(tmp_path: Path, body: str, name: str = "agent.sh") -> Path:
    """A stand-in agent: a shell script of the test's own, given as the client."""
    folder = tmp_path / "client"
    folder.mkdir(exist_ok=True)
    script = folder / name
    script.write_text("#!/bin/sh\n" + body)
    script.chmod(0o755)
    return folder


def harness(out: Path, *args: str, command: list[str], env=None, timeout=120):
    assert HARNESS.is_file(), f"{HARNESS.relative_to(ROOT)} is missing"
    argv = [sys.executable, str(HARNESS), "--out", str(out), *args, "--", *command]
    return subprocess.run(
        argv, check=False, capture_output=True, text=True, timeout=timeout, env=env
    )


def record(out: Path) -> dict:
    assert (out / "run.json").is_file(), sorted(p.name for p in out.iterdir())
    return json.loads((out / "run.json").read_text())


AGENT = ["/bin/sh", "-c", 'exec "$SANDBOX_CLIENT/client/agent.sh"']
LINUX_REASON = "the Linux sandbox ends its pid namespace on TERM; runs are made on macOS"
skip_on_linux = pytest.mark.skipif(sys.platform.startswith("linux"), reason=LINUX_REASON)


def test_the_agent_reads_its_brief_on_stdin_and_its_output_comes_back_by_pipes(tmp_path):
    client = stand_in(
        tmp_path,
        "cat > brief-as-read\n"
        "echo out-line\n"
        "echo err-line >&2\n"
        "[ -p /dev/fd/1 ] && [ -p /dev/fd/2 ] && echo both-pipes\n"
        "echo noted > statement-log.txt\n",
    )
    brief = tmp_path / "brief.md"
    brief.write_text("Where you are. A stand-in brief.\n")
    out = tmp_path / "run"
    done = harness(out, "--brief", str(brief), "--client", str(client), command=AGENT)
    assert done.returncode == 0, done.stderr[-800:]
    lines = (out / "agent.out").read_text().splitlines()
    assert "out-line" in lines and "both-pipes" in lines, lines
    assert "err-line" in (out / "agent.err").read_text().splitlines()
    assert (out / "work" / "brief-as-read").read_bytes() == brief.read_bytes()
    assert (out / "work" / "statement-log.txt").read_text() == "noted\n"
    got = record(out)
    assert got["status"] == 0 and got["stopped"] is None, got
    assert got["leftovers"] == [] and got["harness_findings"] == [], got
    assert got["command"] == AGENT, got


def test_each_agent_user_starts_with_a_fresh_home_and_working_folder(tmp_path):
    client = stand_in(
        tmp_path,
        'echo "home $HOME"\n'
        'echo "work $PWD"\n'
        'echo "home-holds $(ls -A "$HOME" | tr "\\n" " ")"\n'
        'echo "work-holds $(ls -A . | wc -l | tr -d " ")"\n'
        'echo "given $(ls -A "$SANDBOX_CLIENT" | sort | tr "\\n" " ")"\n'
        'cat "$SANDBOX_CLIENT/documents/onboarding.md"\n',
    )
    document = tmp_path / "onboarding.md"
    document.write_text("an onboarding of the test's own\n")
    brief = tmp_path / "brief.md"
    brief.write_text("brief\n")
    seen = []
    for n in (1, 2):
        out = tmp_path / f"run-{n}"
        given = ["--brief", str(brief), "--client", str(client), "--document", str(document)]
        done = harness(out, *given, command=AGENT)
        assert done.returncode == 0, done.stderr[-800:]
        lines = (out / "agent.out").read_text().splitlines()
        said = dict(line.split(" ", 1) for line in lines[:5])
        assert said["home-holds"].split() == ["given"], said  # only what the run gives
        assert said["work-holds"] == "0", said
        assert said["given"].split() == ["brief.md", "client", "documents"], said
        assert lines[5:] == ["an onboarding of the test's own"], lines
        home, work = Path(said["home"]), Path(said["work"])
        assert home.parent == work.parent and home.parent.parent == SHARED, said
        assert not home.parent.exists(), said  # removed after the run
        got = record(out)
        assert (got["home"], got["working_folder"]) == (str(home), str(work)), got
        seen.append(home)
    assert seen[0] != seen[1]


def test_the_agents_environment_is_the_runs_own_and_its_tools_use_tmpdir(tmp_path):
    client = stand_in(
        tmp_path,
        'env | sort > env-seen\nmade=$(mktemp "$TMPDIR/tool.XXXXXX") && echo "made $made"\n',
    )
    out = tmp_path / "run"
    caller = {**os.environ, "USERTEST_CALLER_ONLY": "x", "USERTEST_PASSED": "p-value"}
    given = ["--client", str(client), "--env", "BYOO_HOSTED=http://127.0.0.1:1"]
    done = harness(out, *given, "--pass", "USERTEST_PASSED", command=AGENT, env=caller)
    assert done.returncode == 0, done.stderr[-800:]
    seen = dict(line.split("=", 1) for line in (out / "work" / "env-seen").read_text().splitlines())
    assert seen["BYOO_HOSTED"] == "http://127.0.0.1:1", seen
    assert seen["USERTEST_PASSED"] == "p-value", seen
    assert "USERTEST_CALLER_ONLY" not in seen, seen
    assert seen["TMPDIR"] == seen["HOME"], seen
    assert seen["SANDBOX_CLIENT"] == seen["HOME"] + "/given", seen
    assert seen["PATH"] == "/usr/bin:/bin:/usr/sbin:/sbin", seen
    for name in seen:
        assert name in {"HOME", "TMPDIR", "SANDBOX_CLIENT", "PATH", "PWD", "SHLVL", "_", "LANG"} | {
            "BYOO_HOSTED",
            "USERTEST_PASSED",
            "OLDPWD",
        }, name
    made = (out / "agent.out").read_text().split()
    assert made[0] == "made" and made[1].startswith(seen["HOME"] + "/tool."), made


def test_the_agent_reaches_a_hosted_instance_on_the_loopback_address(tmp_path):
    class Answer(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"hosted-answer\n")

        def log_message(self, *args):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Answer)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        client = stand_in(tmp_path, '/usr/bin/curl -s "$BYOO_HOSTED/describe"\n')
        out = tmp_path / "run"
        address = f"http://127.0.0.1:{server.server_address[1]}"
        given = ["--client", str(client), "--env", f"BYOO_HOSTED={address}"]
        done = harness(out, *given, command=AGENT)
    finally:
        server.shutdown()
        server.server_close()
    assert done.returncode == 0, done.stderr[-800:]
    assert (out / "agent.out").read_text() == "hosted-answer\n"


@skip_on_linux
def test_a_run_past_its_time_is_stopped_with_term(tmp_path):
    client = stand_in(
        tmp_path,
        "trap 'echo TERM > signal; exit 0' TERM\n"
        "trap 'echo INT > signal; exit 0' INT\n"
        "echo started\n"
        "while :; do sleep 1; done\n",
    )
    out = tmp_path / "run"
    began = time.monotonic()
    done = harness(out, "--client", str(client), "--timeout", "3", command=AGENT)
    assert time.monotonic() - began < budgets.seconds(60)
    assert done.returncode == 128 + signal.SIGTERM, (done.returncode, done.stderr[-800:])
    got = record(out)
    assert got["status"] == 128 + signal.SIGTERM, got
    assert got["stopped"]["signal"] == "TERM", got
    assert (out / "agent.out").read_text() == "started\n"
    assert (out / "work" / "signal").read_text() == "TERM\n"
    made = Path(got["working_folder"]).parent
    assert made.parent == SHARED and not made.exists(), got


def processes_named(marker: str) -> list[int]:
    """The pids of this account's processes whose command line holds `marker`."""
    listing = subprocess.run(
        ["ps", "-axww", "-o", "pid=,command="], check=True, capture_output=True, text=True
    )
    pids = []
    for line in listing.stdout.splitlines():
        pid, _, command = line.strip().partition(" ")
        if marker in command and "ps -axww" not in command:
            pids.append(int(pid))
    return pids


@skip_on_linux
def test_processes_left_behind_are_recorded_and_stopped_by_pid(tmp_path):
    detach = "/usr/bin/perl -e 'use POSIX (); POSIX::setsid(); exec @ARGV' /bin/sleep"
    client = stand_in(
        tmp_path,
        f"{detach} 3017 &\n"  # left in the working folder
        f"(cd / && exec {detach} 3029) &\n"  # left elsewhere
        "sleep 1\n"
        "echo leaving\n",
    )
    out = tmp_path / "run"
    try:
        done = harness(out, "--client", str(client), command=AGENT)
        assert done.returncode == 0, done.stderr[-800:]
        got = record(out)
        left = {entry["pid"]: entry["command"] for entry in got["leftovers"]}
        assert sorted(left.values()) == ["/bin/sleep 3017", "/bin/sleep 3029"], got
        for pid in left:
            with pytest.raises(ProcessLookupError):  # stopped by pid
                os.kill(pid, 0)
        findings = " ".join(got["harness_findings"])
        for pid in left:
            assert str(pid) in findings, got
        made = Path(got["working_folder"]).parent  # named, and removed once they were stopped
        assert made.parent == SHARED and not made.exists(), got
    finally:
        for marker in ("/bin/sleep 3017", "/bin/sleep 3029"):
            for pid in processes_named(marker):
                os.kill(pid, signal.SIGKILL)


def test_a_client_the_sandbox_refuses_is_refused_before_anything_runs(tmp_path):
    out = tmp_path / "run"
    done = harness(out, "--client", str(ROOT / "AGENTS.md"), command=["/usr/bin/true"])
    assert done.returncode == 2, done.returncode
    assert "the client source" in done.stderr, len(done.stderr)
    assert not (out / "work").exists() and not (out / "agent.out").exists()


def test_links_between_given_documents_resolve_and_a_link_to_one_not_given_does_not(tmp_path):
    docs = tmp_path / "docs"
    for folder in ("guide", "reference", "other"):
        (docs / folder).mkdir(parents=True)
    onboarding, reference = docs / "guide" / "start.md", docs / "reference" / "ops.md"
    onboarding.write_text(
        "See [the reference](../reference/ops.md) and [more](../other/not-given.md).\n"
    )
    reference.write_text("Back to [the start](../guide/start.md).\n")
    (docs / "other" / "not-given.md").write_text("not given\n")
    client = stand_in(
        tmp_path,
        'given="$SANDBOX_CLIENT/documents"\n'
        '/usr/bin/find "$given" -type f | sed "s|^$given/||" | sort > listed\n'
        'cat "$given/guide/../reference/ops.md" > followed-from-start\n'
        'cat "$given/reference/../guide/start.md" > followed-from-reference\n'
        '[ -e "$given/guide/../other/not-given.md" ] || echo unresolved > not-given\n',
    )
    out = tmp_path / "run"
    given = ["--client", str(client), "--document", str(onboarding), "--document", str(reference)]
    done = harness(out, *given, command=AGENT)
    assert done.returncode == 0, done.stderr[-800:]
    work = out / "work"
    assert (work / "listed").read_text().split() == ["guide/start.md", "reference/ops.md"]
    assert (work / "followed-from-start").read_bytes() == reference.read_bytes()
    assert (work / "followed-from-reference").read_bytes() == onboarding.read_bytes()
    assert (work / "not-given").read_text() == "unresolved\n"


@pytest.mark.parametrize(
    "name",
    [
        "test_a_run_past_its_time_is_stopped_with_term",
        "test_processes_left_behind_are_recorded_and_stopped_by_pid",
    ],
)
def test_the_stop_and_leftover_tests_skip_skip_on_linux_only_with_the_reason(name):
    marks = [
        mark
        for mark in getattr(globals()[name], "pytestmark", [])
        if mark.name == "skipif" and mark.kwargs.get("reason") == LINUX_REASON
    ]
    assert len(marks) == 1, (name, getattr(globals()[name], "pytestmark", []))
    assert marks[0].args == (sys.platform.startswith("linux"),), marks[0]

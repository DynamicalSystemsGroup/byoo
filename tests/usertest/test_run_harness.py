"""The run harness starts a fresh agent user in the sandbox, collects its output by pipes and stops it with TERM.

The harness is `scripts/usertest/harness.py --out DIR [--brief FILE] [--client SOURCE] [--document FILE]...
[--env NAME=VALUE]... [--pass NAME]... [--timeout SECONDS] -- COMMAND...`. What it must do, from the rulings
every run carries (the rulings on how runs are made) and the sandbox's own form (`scripts/usertest/sandbox.sh`):

- each agent user starts in a fresh working folder with a fresh home, made by the sandbox; the home holds only
  what the run gives (the brief, the documents and the client, as one folder, `$SANDBOX_CLIENT`);
- the documents keep their places relative to one another (each at its path from the folder all of them share,
  under `$SANDBOX_CLIENT/documents`), so a relative link between two given documents resolves; a document not
  given is not copied in, and a link to it stays unresolved;
- the brief also reaches the agent on its standard input; with `--channel`, the input stays open after it, and
  each line the evaluator appends to `DIR/channel` during the run reaches the agent as the evaluator wrote it,
  logged with its time in `DIR/transcript.jsonl`; the input closes when the evaluator makes
  `DIR/channel.closed`, or when the run's time ends;
- pipes only: the agent's standard output and error are pipes, copied by the harness into `agent.out` and
  `agent.err` in DIR; the files the agent leaves in its working folder are copied into `DIR/work` after the run;
- the agent's environment is the one the run gives (a fixed PATH, HOME and TMPDIR naming the home, the client,
  and each `--env` and `--pass` variable), never the caller's; its tools can make files under `$TMPDIR`;
- the agent reaches a hosted instance on the loopback address (the network is open; no provider is called);
- a run past its time is stopped with TERM, never INT: the sandbox then exits 143;
- processes the agent left behind are recorded, with their pids, as harness findings and stopped by pid;
- a client source the sandbox refuses is refused before anything runs (exit 2);
- with `--shared NAME=PATH` the agent is given PATH (made new, or empty) as a shared folder, named by its
  variable NAME: it writes there, and the caller reads what it wrote while the run goes on (a container's
  mount, say); the folder is left in place after the run; the sandbox still refuses a repository read;
- with `--claude` the agent is the Claude Code CLI found on the caller's PATH, run in print mode with streaming
  JSON in and out and one pinned model, which `DIR/run.json` records; the brief and each of the evaluator's
  lines reach it as stream-json user messages, and its tool calls are taken from its output into
  `DIR/actions.jsonl`; the client's credential reaches it by the environment only, and is in no file the run
  leaves (the outputs, the transcript, the record, `DIR/work` and the shared folders);
- `DIR/run.json` records the command, the exit status, the stop, the leftovers and the harness findings.

On Linux the sandbox (bwrap) ends its pid namespace when TERM stops it: the client's own TERM trap never runs,
and the processes it left end with the namespace, leaving none to record. Runs are made on macOS, so the two
tests of the stop and the leftovers skip on Linux, with that reason; a test pins each skip.

Every agent here is a stand-in shell script, never a live agent or provider. The stand-ins print only their own
data, never a file of the repository.
"""

from __future__ import annotations

import hashlib
import http.server
import importlib.util
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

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
    assert "channel" in got and got["channel"] is None, got  # present, and null without --channel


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
    assert time.monotonic() - began < 60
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


def started(out: Path, *args: str, command: list[str]) -> subprocess.Popen:
    """The harness started in the background, for a test that acts while the run goes on."""
    assert HARNESS.is_file(), f"{HARNESS.relative_to(ROOT)} is missing"
    argv = [sys.executable, str(HARNESS), "--out", str(out), *args, "--", *command]
    return subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


def until(holds, running: subprocess.Popen, seconds: float = 30.0) -> None:
    deadline = time.monotonic() + seconds
    while not holds():
        assert running.poll() is None, f"the harness ended first (exit {running.returncode})"
        assert time.monotonic() < deadline, "not within the wait"
        time.sleep(0.1)


def ended(running: subprocess.Popen, seconds: float = 60.0) -> int:
    try:
        return running.wait(timeout=seconds)
    finally:
        if running.poll() is None:
            running.terminate()
            running.wait()


def said(out: Path, name: str = "agent.out") -> list[str]:
    return (out / name).read_text().splitlines() if (out / name).exists() else []


def transcript(out: Path) -> list[dict]:
    assert (out / "transcript.jsonl").is_file(), sorted(p.name for p in out.iterdir())
    return [json.loads(line) for line in (out / "transcript.jsonl").read_text().splitlines()]


ANSWERING = (
    'read -r brief\necho "brief: $brief"\n'
    'while read -r line; do echo "answer: $line"; done\necho input-ended\n'
)


def test_a_message_the_evaluator_writes_mid_run_reaches_the_agent_and_is_answered(tmp_path):
    client = stand_in(tmp_path, ANSWERING)
    brief = tmp_path / "brief.md"
    brief.write_text("A stand-in brief.\n")
    out = tmp_path / "run"
    running = started(
        out, "--brief", str(brief), "--client", str(client), "--channel", command=AGENT
    )
    try:
        until(lambda: "brief: A stand-in brief." in said(out), running)
        assert said(out) == ["brief: A stand-in brief."], said(out)  # nothing more until it is told
        with (out / "channel").open("a") as channel:
            channel.write("Hold until both trials are shown.\n")
        until(lambda: len(said(out)) == 2, running)
        assert said(out)[1] == "answer: Hold until both trials are shown.", said(out)
        (out / "channel.closed").touch()
    finally:
        status = ended(running)
    assert status == 0, running.stderr.read()[-800:]
    assert said(out)[2:] == ["input-ended"], said(out)


def test_the_transcript_logs_each_message_with_its_time(tmp_path):
    client = stand_in(tmp_path, ANSWERING)
    brief = tmp_path / "brief.md"
    brief.write_text("brief\n")
    out = tmp_path / "run"
    running = started(
        out, "--brief", str(brief), "--client", str(client), "--channel", command=AGENT
    )
    try:
        until(lambda: (out / "channel").exists(), running)
        with (out / "channel").open("a") as channel:
            channel.write("Read your documents.\nWhat is outstanding?\n")
        until(lambda: len(said(out)) == 3, running)
        (out / "channel.closed").touch()
    finally:
        status = ended(running)
    assert status == 0, running.stderr.read()[-800:]
    got = record(out)
    words = [e for e in transcript(out) if e["from"] == "evaluator"]
    assert [e["text"] for e in words] == ["Read your documents.", "What is outstanding?"], words
    for entry in words:
        assert got["started"] <= entry["at"] <= got["ended"], (entry, got)
    assert transcript(out)[-1]["from"] == "harness", transcript(out)
    assert got["channel"]["messages"] == 2, got


def test_closing_the_channel_ends_the_agents_input(tmp_path):
    client = stand_in(tmp_path, "cat > heard\necho input-ended\n")
    brief = tmp_path / "brief.md"
    brief.write_text("brief\n")
    out = tmp_path / "run"
    running = started(
        out, "--brief", str(brief), "--client", str(client), "--channel", command=AGENT
    )
    try:
        until(lambda: (out / "channel").exists(), running)
        with (out / "channel").open("a") as channel:
            channel.write("Go on to the next part.\n")
        (out / "channel.closed").touch()
    finally:
        status = ended(running)
    assert status == 0, running.stderr.read()[-800:]
    assert said(out) == ["input-ended"], said(out)
    assert (out / "work" / "heard").read_text() == "brief\nGo on to the next part.\n"
    got = record(out)
    assert (
        got["stopped"] is None and got["channel"]["closed"]["why"] == "the evaluator closed it"
    ), got


def test_a_run_with_a_channel_and_no_message_gives_the_agent_the_brief_alone(tmp_path):
    client = stand_in(tmp_path, "cat > brief-as-read\n")
    brief = tmp_path / "brief.md"
    brief.write_text("Where you are.\n")
    out = tmp_path / "run"
    running = started(
        out, "--brief", str(brief), "--client", str(client), "--channel", command=AGENT
    )
    try:
        until(lambda: (out / "channel").exists(), running)
        (out / "channel.closed").touch()
    finally:
        status = ended(running)
    assert status == 0, running.stderr.read()[-800:]
    assert (out / "work" / "brief-as-read").read_bytes() == brief.read_bytes()
    assert [e for e in transcript(out) if e["from"] == "evaluator"] == []
    got = record(out)
    assert got["leftovers"] == [] and got["harness_findings"] == [], got


def test_an_open_channel_keeps_the_input_open_until_the_runs_time_ends(tmp_path):
    client = stand_in(tmp_path, "echo started\ncat > heard\n")
    out = tmp_path / "run"
    done = harness(out, "--client", str(client), "--channel", "--timeout", "3", command=AGENT)
    assert done.returncode == 128 + signal.SIGTERM, (done.returncode, done.stderr[-800:])
    got = record(out)
    assert got["stopped"]["signal"] == "TERM", got
    assert got["channel"]["closed"]["why"] == "the run ended", got
    assert transcript(out)[-1]["text"] == "the agent's input was closed: the run ended", transcript(
        out
    )


def test_the_agent_writes_a_shared_folder_the_caller_reads_while_the_run_goes_on(tmp_path):
    client = stand_in(
        tmp_path,
        'echo "[project]" > "$ENTRY_DIR/pyproject.toml"\n'
        'cat "$ENTRY_DIR/../neighbour.txt" >/dev/null 2>&1 && echo neighbour-read\n'
        '/bin/cat "$1" >/dev/null 2>&1 && echo repository-read\n'
        'while [ ! -e "$ENTRY_DIR/seen" ]; do sleep 0.2; done\necho done\n',
    )
    (tmp_path / "neighbour.txt").write_text("a neighbour of the shared folder\n")
    shared, out = tmp_path / "maker", tmp_path / "run"
    command = [
        "/bin/sh",
        "-c",
        'exec "$SANDBOX_CLIENT/client/agent.sh" "$0"',
        str(ROOT / "AGENTS.md"),
    ]
    running = started(
        out, "--client", str(client), "--shared", f"ENTRY_DIR={shared}", command=command
    )
    try:
        until(lambda: (shared / "pyproject.toml").is_file(), running)
        assert (shared / "pyproject.toml").read_text() == "[project]\n"  # while the run goes on
        assert running.poll() is None
        (shared / "seen").touch()
    finally:
        status = ended(running)
    assert status == 0, running.stderr.read()[-800:]
    assert said(out) == ["done"], said(out)
    assert (shared / "pyproject.toml").is_file()  # left in place
    assert record(out)["shared"] == {"ENTRY_DIR": str(shared.resolve())}, record(out)


def test_a_shared_folder_that_is_not_empty_is_refused_before_anything_runs(tmp_path):
    shared = tmp_path / "maker"
    shared.mkdir()
    (shared / "left.txt").write_text("left\n")
    out = tmp_path / "run"
    done = harness(out, "--shared", f"ENTRY_DIR={shared}", command=["/usr/bin/true"])
    assert done.returncode == 2 and "is not a new or empty folder" in done.stderr, (
        done.returncode,
        done.stderr,
    )
    assert not (out / "agent.out").exists()


CREDENTIALS = ("ANTHROPIC_API_KEY", "CLAUDE_CODE_OAUTH_TOKEN")
CLI = r"""#!/bin/sh
printf '%s\n' "$@" > args
echo '{"type":"system","subtype":"init"}'
env >&2
env > env-dump
env > "$ENTRY_DIR/env-dump"
key=$(printf %s "$ANTHROPIC_API_KEY" | /usr/bin/shasum -a 256 | cut -d" " -f1)
while IFS= read -r line; do
  printf '%s\n' "$line" >> heard.jsonl
  echo '{"type":"assistant","message":{"content":[{"type":"tool_use","id":"t1","name":"Read","input":{"file_path":"documents/guide.md"}}]}}'
done
echo "{\"type\":\"result\",\"key_sha256\":\"$key\"}"
"""
"""A stand-in for the Claude Code CLI: it speaks stream-json enough for the test, and leaks its environment to
its error output, its working folder and the shared folder, as a careless client might."""


def a_cli_on_the_path(tmp_path: Path, credential: str | None, body: str = CLI) -> dict[str, str]:
    """The caller's environment: the stand-in CLI first on its PATH, and the fake credential, if any, as the
    only credential (a real one of the caller's never reaches a stand-in)."""
    folder = tmp_path / "bin"
    folder.mkdir()
    (folder / "claude").write_text(body)
    (folder / "claude").chmod(0o755)
    env = {k: v for k, v in os.environ.items() if k not in CREDENTIALS}
    env["PATH"] = f"{folder}:{env.get('PATH', '/usr/bin:/bin')}"
    if credential is not None:
        env["ANTHROPIC_API_KEY"] = credential
    return env


def test_the_claude_cli_is_fed_stream_json_and_its_credential_is_in_no_file_the_run_leaves(
    tmp_path,
):
    credential = f"sk-ant-fake-{os.urandom(12).hex()}"  # made fresh: no line of the source holds it
    env = a_cli_on_the_path(tmp_path, credential)
    brief = tmp_path / "brief.md"
    brief.write_text("Where you are.\n")
    shared, out = tmp_path / "maker", tmp_path / "run"
    argv = [sys.executable, str(HARNESS), "--out", str(out), "--brief", str(brief), "--channel"]
    argv += ["--shared", f"ENTRY_DIR={shared}", "--claude"]
    running = subprocess.Popen(
        argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, text=True
    )
    try:
        until(lambda: (out / "channel").exists(), running)
        with (out / "channel").open("a") as channel:
            channel.write("What is outstanding?\n")
        (out / "channel.closed").touch()
    finally:
        status = ended(running)
    stderr = running.stderr.read()
    assert status == 0, stderr[-800:].replace(credential, "[the credential]")
    got = record(out)
    assert got["model"] == "claude-sonnet-5-5", got
    args = (out / "work" / "args").read_text().splitlines()
    for flags in (["-p"], ["--input-format", "stream-json"], ["--output-format", "stream-json"]):
        assert any(args[i : i + len(flags)] == flags for i in range(len(args))), args
    assert args[args.index("--model") + 1] == "claude-sonnet-5-5", args
    heard = [json.loads(line) for line in (out / "work" / "heard.jsonl").read_text().splitlines()]
    texts = [m["message"]["content"][0]["text"] for m in heard]
    assert [m["type"] for m in heard] == ["user", "user"], heard
    assert texts == ["Where you are.\n", "What is outstanding?"], heard
    result = json.loads((out / "agent.out").read_text().splitlines()[-1])
    assert (
        result["key_sha256"] == hashlib.sha256(credential.encode()).hexdigest()
    )  # it reached the CLI
    actions = [json.loads(line) for line in (out / "actions.jsonl").read_text().splitlines()]
    assert [a["tool"] for a in actions] == ["Read", "Read"], actions
    assert actions[0]["input"] == {"file_path": "documents/guide.md"}, actions
    left = [p for root in (out, shared) for p in root.rglob("*") if p.is_file()]
    assert {out / "work" / "env-dump", out / "agent.err", shared / "env-dump"} <= set(left), left
    holding = [str(p) for p in left if credential.encode() in p.read_bytes()]
    assert holding == [], holding
    assert credential not in stderr and credential not in running.stdout.read()
    assert any("credential" in finding for finding in got["harness_findings"]), got


def test_a_claude_run_with_no_credential_in_the_callers_environment_is_refused(tmp_path):
    out = tmp_path / "run"
    argv = [sys.executable, str(HARNESS), "--out", str(out), "--claude"]
    env = a_cli_on_the_path(tmp_path, None)
    done = subprocess.run(argv, check=False, capture_output=True, text=True, env=env, timeout=60)
    assert done.returncode == 2 and "credential" in done.stderr, (done.returncode, done.stderr)
    assert not (out / "agent.out").exists()


def test_a_refused_shared_folder_leaves_no_folder_the_harness_made(tmp_path):
    first = (
        ROOT / f"usertest-probe-{os.urandom(6).hex()}"
    )  # inside a checkout: the sandbox refuses it
    try:
        out = tmp_path / "run"
        done = harness(out, "--shared", f"ENTRY_DIR={first}/inner", command=["/usr/bin/true"])
        assert done.returncode == 2, (done.returncode, done.stderr[-800:])
        assert not first.exists(), first
    finally:
        shutil.rmtree(first, ignore_errors=True)


def test_a_shared_path_that_is_a_dangling_link_is_refused_in_one_line(tmp_path):
    link = tmp_path / "maker"
    link.symlink_to(tmp_path / "nowhere")
    done = harness(tmp_path / "run", "--shared", f"ENTRY_DIR={link}", command=["/usr/bin/true"])
    assert done.returncode == 2, (done.returncode, done.stderr[-800:])
    assert len(done.stderr.splitlines()) == 1 and "--shared" in done.stderr, done.stderr
    assert not (tmp_path / "nowhere").exists()


@pytest.mark.parametrize("given", ["--shared", "--client"])
def test_the_callers_home_is_checked_by_the_sandbox_as_well_as_the_accounts(tmp_path, given):
    home = tmp_path / "home"
    (home / ".claude" / "projects").mkdir(parents=True)
    place = home / ".claude" / "projects" / "entry"
    if given == "--shared":
        value = f"ENTRY_DIR={place}"
    else:
        place.mkdir()
        (place / "agent.sh").write_text("#!/bin/sh\n")
        value = str(place)
    out = tmp_path / "run"
    caller = {**os.environ, "HOME": str(home)}
    done = harness(out, given, value, command=["/usr/bin/true"], env=caller)
    assert done.returncode == 2, (done.returncode, done.stderr[-800:])
    assert "sandbox.sh: the" in done.stderr, done.stderr[-800:]
    assert not (out / "agent.out").exists()
    if given == "--shared":
        assert not place.exists(), place


def a_credential() -> str:
    return f"sk-ant-fake-{os.urandom(12).hex()}"  # made fresh: no line of the source holds it


def claude_run(tmp_path: Path, credential: str, body: str, *more: str) -> subprocess.Popen:
    env = a_cli_on_the_path(tmp_path, credential, "#!/bin/sh\n" + body)
    (tmp_path / "brief.md").write_text("Where you are.\n")
    argv = [sys.executable, str(HARNESS), "--out", str(tmp_path / "run")]
    argv += ["--brief", str(tmp_path / "brief.md"), "--shared", f"ENTRY_DIR={tmp_path / 'maker'}"]
    argv += [*more, "--claude"]
    return subprocess.Popen(
        argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, text=True
    )


def holding(credential: str, *roots: Path) -> list[str]:
    """Every path under the roots whose name, link target or bytes hold the credential (never the value)."""
    found = []
    for root in roots:
        for top, folders, files in os.walk(root):
            for name in folders + files:
                path = Path(top) / name
                if credential in name:
                    found.append(f"the name of {path.parent}/...")
                elif path.is_symlink():
                    if credential in os.readlink(path):
                        found.append(f"the link {path}")
                elif path.is_file() and os.access(path, os.R_OK):
                    found += [str(path)] if credential.encode() in path.read_bytes() else []
    return found


def test_a_name_holding_the_credential_is_renamed_and_no_record_holds_it(tmp_path):
    credential = a_credential()
    body = (
        ': > "f-$ANTHROPIC_API_KEY"\nmkdir "d-$ANTHROPIC_API_KEY"\necho x > "d-$ANTHROPIC_API_KEY/inner"\n'
        ': > "$ENTRY_DIR/f-$ANTHROPIC_API_KEY"\nln -s "/nowhere/$ANTHROPIC_API_KEY" link\ncat > /dev/null\n'
    )
    running = claude_run(tmp_path, credential, body)
    status = ended(running)
    assert status == 0, running.stderr.read()[-800:].replace(credential, "[the credential]")
    out = tmp_path / "run"
    assert holding(credential, out, tmp_path / "maker") == [], holding(
        credential, out, tmp_path / "maker"
    )
    assert (out / "work" / "link").is_symlink()
    assert sum(1 for p in (out / "work").iterdir() if p.name.startswith(("f-", "d-"))) == 2
    findings = record(out)["harness_findings"]
    assert any("renamed" in finding for finding in findings), findings


@skip_on_linux
def test_a_leftover_with_the_credential_on_its_command_line_is_recorded_without_it(tmp_path):
    credential = a_credential()
    body = (
        "/usr/bin/perl -e 'use POSIX (); POSIX::setsid(); sleep 3041' \"$ANTHROPIC_API_KEY\" &\n"
        "sleep 1\ncat > /dev/null\n"
    )
    try:
        running = claude_run(tmp_path, credential, body)
        status = ended(running)
        assert status == 0, running.stderr.read()[-800:].replace(credential, "[the credential]")
        got = record(tmp_path / "run")
        assert any("sleep 3041" in entry["command"] for entry in got["leftovers"]), got
        assert holding(credential, tmp_path / "run") == [], holding(credential, tmp_path / "run")
    finally:
        for pid in processes_named("sleep 3041"):
            os.kill(pid, signal.SIGKILL)


def test_a_file_that_cannot_be_read_is_a_finding_and_the_records_are_still_written(tmp_path):
    credential = a_credential()
    body = "".join(
        f'env > "{folder}a-env"\n: > "{folder}m-locked"\nchmod 000 "{folder}m-locked"\n'
        f'env > "{folder}z-env"\n'
        for folder in ("$ENTRY_DIR/", "")
    )
    running = claude_run(tmp_path, credential, body + "cat > /dev/null\n")
    try:
        status = ended(running)
        assert status == 0, running.stderr.read()[-800:].replace(credential, "[the credential]")
        out = tmp_path / "run"
        findings = record(out)["harness_findings"]
        assert any("could not be checked" in finding for finding in findings), findings
        for path in (
            tmp_path / "maker" / "a-env",
            tmp_path / "maker" / "z-env",
            out / "work" / "z-env",
        ):
            assert path.is_file(), path
        assert holding(credential, out, tmp_path / "maker") == [], holding(credential, out)
    finally:
        for locked in (tmp_path / "maker" / "m-locked", tmp_path / "run" / "work" / "m-locked"):
            if locked.exists():
                locked.chmod(0o600)


def close(out: Path) -> None:
    """Close the channel, if the run has made its folder (a test's failure then ends the run at once)."""
    if out.is_dir():
        (out / "channel.closed").touch()


def test_the_credential_is_taken_out_of_the_agents_output_as_it_comes(tmp_path):
    credential = a_credential()
    body = "env\necho env-dumped\nenv >&2\necho env-dumped >&2\ncat > /dev/null\n"
    running = claude_run(tmp_path, credential, body, "--channel")
    out = tmp_path / "run"
    try:
        for name in ("agent.out", "agent.err"):
            until(lambda name=name: "env-dumped" in said(out, name), running, seconds=10)
            held = credential.encode() in (out / name).read_bytes()
            assert not held, f"{name} held the credential while the run went on"
    finally:
        close(out)  # a failure above then ends the run, and is reported as it is
        status = ended(running, seconds=20)
    assert status == 0, running.stderr.read()[-800:].replace(credential, "[the credential]")


def test_the_working_folder_is_stripped_before_it_is_copied_out(tmp_path, monkeypatch):
    """A failure right after the working folder is copied out leaves no credential in OUT/work."""
    spec = importlib.util.spec_from_file_location("usertest_harness_in_process", HARNESS)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    credential = a_credential()
    env = a_cli_on_the_path(tmp_path, credential, "#!/bin/sh\nenv > env-dump\ncat > /dev/null\n")
    for name in CREDENTIALS:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("PATH", env["PATH"])
    monkeypatch.setenv("ANTHROPIC_API_KEY", credential)
    copy = module.shutil.copytree

    def copied_then_failed(*args, **kwargs):
        copy(*args, **kwargs)
        raise RuntimeError("a failure after the copy")

    monkeypatch.setattr(module.shutil, "copytree", copied_then_failed)
    out = tmp_path / "run"
    given = {"brief": None, "client": None, "document": [], "env": [], "pass_": [], "shared": []}
    args = module.argparse.Namespace(
        out=out, **given, timeout=60.0, channel=False, claude=True, command=[]
    )
    try:
        with pytest.raises(RuntimeError):
            module.run(args)
        assert (out / "work" / "env-dump").is_file()
        assert holding(credential, out) == [], holding(credential, out)
    finally:
        folders = module._sandbox_folders(out / "agent.err") if (out / "agent.err").exists() else {}
        if "working folder" in folders:
            module._remove_made(Path(folders["working folder"]).parent)


def loaded():
    """The harness as a module, for a test of one of its parts."""
    spec = importlib.util.spec_from_file_location("usertest_harness_in_process", HARNESS)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_a_channel_line_not_delivered_is_recorded_without_the_credential(tmp_path):
    credential = a_credential()
    body = 'cat > /dev/null\nwhile [ ! -e "$ENTRY_DIR/go" ]; do sleep 0.2; done\n'
    running = claude_run(tmp_path, credential, body, "--channel")
    out = tmp_path / "run"
    closing = "the agent's input was closed"
    try:
        until(lambda: (out / "channel").exists(), running)
        (out / "channel.closed").touch()
        until(lambda: closing in "".join(said(out, "transcript.jsonl")[-1:]), running)
        with (out / "channel").open("a") as channel:
            channel.write(f"Too late: {credential}\n")
    finally:
        (tmp_path / "maker" / "go").touch()
        status = ended(running, seconds=20)
    assert status == 0, running.stderr.read()[-800:].replace(credential, "[the credential]")
    got = record(out)
    actions = [json.loads(line) for line in (out / "actions.jsonl").read_text().splitlines()]
    late = [a for a in actions if a.get("from") == "harness"]
    assert len(late) == 1 and late[0]["line"].startswith("Too late: "), actions
    assert "closed" in late[0]["why"] and got["started"] <= late[0]["at"] <= got["ended"], late
    assert credential not in late[0]["line"], "the credential is in actions.jsonl"
    assert any("Too late: " in finding for finding in got["harness_findings"]), got
    assert holding(credential, out) == [], holding(credential, out)


def test_a_channel_line_reaches_the_claude_cli_as_a_user_message_during_the_run(tmp_path):
    body = "while IFS= read -r line; do printf 'heard %s\\n' \"$line\"; done\n"
    running = claude_run(tmp_path, a_credential(), body, "--channel")
    out = tmp_path / "run"
    heard = []
    try:
        until(lambda: len([s for s in said(out) if s.startswith("heard ")]) == 1, running)
        with (out / "channel").open("a") as channel:
            channel.write("What is outstanding?\n")
        until(lambda: len([s for s in said(out) if s.startswith("heard ")]) == 2, running)
        assert running.poll() is None, "the run ended before the arrival was shown"
        heard = [json.loads(s[len("heard ") :]) for s in said(out) if s.startswith("heard ")]
    finally:
        close(out)
        status = ended(running, seconds=20)
    assert status == 0, running.stderr.read()[-800:]
    assert heard[1]["type"] == "user", heard
    assert heard[1]["message"]["content"][0]["text"] == "What is outstanding?", heard


def test_the_findings_of_the_strip_name_no_credential(tmp_path):
    """The strip's own findings are redacted where they are made, not only when run.json is written."""
    module, credential = loaded(), a_credential()
    folder = tmp_path / "left"
    folder.mkdir()
    (folder / f"f-{credential}").write_text(credential)
    locked = folder / f"m-{credential}"
    locked.write_text("x")
    locked.chmod(0)
    try:
        findings = module._scrub(folder, [credential.encode()])
    finally:
        locked.chmod(0o600)
    assert any("could not be checked" in f for f in findings), len(findings)
    assert any("renamed" in f for f in findings), len(findings)
    assert [f for f in findings if credential in f] == [], "a finding names the credential"


def test_an_unlistable_folder_under_the_run_folder_is_a_finding_and_the_records_are_written(
    tmp_path,
):
    running = claude_run(tmp_path, a_credential(), "cat > /dev/null\n", "--channel")
    out = tmp_path / "run"
    try:
        until(lambda: (out / "channel").exists(), running)
        (out / "locked").mkdir()
        (out / "locked").chmod(0)
    finally:
        close(out)
        status = ended(running, seconds=20)
        if (out / "locked").exists():
            (out / "locked").chmod(0o700)
    assert status == 0, running.stderr.read()[-800:]
    findings = record(out)["harness_findings"]
    assert any("locked could not be checked" in f for f in findings), findings


def test_the_transcript_never_holds_the_credential_while_the_run_goes_on(tmp_path):
    credential = a_credential()
    running = claude_run(tmp_path, credential, "cat > /dev/null\n", "--channel")
    out = tmp_path / "run"
    try:
        until(lambda: (out / "channel").exists(), running)
        with (out / "channel").open("a") as channel:
            channel.write(f"Your key is {credential}\n")
        until(lambda: any('"evaluator"' in s for s in said(out, "transcript.jsonl")), running)
        held = credential.encode() in (out / "transcript.jsonl").read_bytes()
        assert not held, "the transcript held the credential while the run went on"
    finally:
        close(out)
        status = ended(running, seconds=20)
    assert status == 0, running.stderr.read()[-800:].replace(credential, "[the credential]")


def test_a_tool_call_holding_the_credential_in_json_escapes_is_written_without_it(tmp_path):
    """The actions' own redaction, given an output whose bytes hold the credential only escaped."""
    module, credential = loaded(), a_credential()
    command = "echo \\u0073" + credential[1:]  # its first character escaped, as JSON allows
    call = '{"type":"assistant","message":{"content":[{"type":"tool_use","id":"t1","name":"Bash",'
    call += '"input":{"command":"' + command + '"}}]}}\n'
    (tmp_path / "agent.out").write_text(call)
    module._actions(tmp_path / "agent.out", tmp_path / "actions.jsonl", [credential.encode()])
    actions = [json.loads(line) for line in (tmp_path / "actions.jsonl").read_text().splitlines()]
    assert [a["tool"] for a in actions] == ["Bash"], actions
    assert actions[0]["input"]["command"].startswith("echo "), actions
    assert credential not in (tmp_path / "actions.jsonl").read_text(), "actions.jsonl holds it"


ESCAPED_CALL = r"""key=$ANTHROPIC_API_KEY
printf '{"type":"assistant","message":{"content":[{"type":"tool_use","id":"t1","name":"Bash","input":{"command":"echo \\u0073%s"}}]}}\n' "${key#s}"
"""
"""A stand-in's tool call holding the credential with its first character as a JSON escape (`\u0073`)."""


def decoded(out: Path, name: str) -> list[str]:
    """Each line of an output as it reads: a JSON line by its strings (every escape decoded), else as it is."""
    lines = []
    for line in said(out, name):
        try:
            lines.append(json.dumps(json.loads(line), ensure_ascii=False))
        except ValueError:
            lines.append(line)
    return lines


def test_a_credential_any_json_escape_hides_is_out_of_the_output_as_it_comes(tmp_path):
    credential = a_credential()
    body = ESCAPED_CALL + "echo printed\ncat > /dev/null\n"
    running = claude_run(tmp_path, credential, body, "--channel")
    out = tmp_path / "run"
    try:
        until(lambda: "printed" in said(out), running, seconds=10)
        assert not any(credential in line for line in decoded(out, "agent.out")), "during the run"
    finally:
        close(out)
        status = ended(running, seconds=20)
    assert status == 0, f"the run ended with {status}"
    assert not any(credential in line for line in decoded(out, "agent.out")), "at the end"
    actions = [json.loads(line) for line in (out / "actions.jsonl").read_text().splitlines()]
    assert [a["tool"] for a in actions] == ["Bash"], actions
    assert "withheld" in actions[0]["input"]["command"], actions


def test_a_credential_cut_across_two_reads_or_on_a_line_that_is_not_json_is_taken_out(tmp_path):
    credential = a_credential()
    body = r"""key=$ANTHROPIC_API_KEY
first=$(printf %s "$key" | cut -c1-10)
rest=$(printf %s "$key" | cut -c11-)
echo "plain $key"
printf 'cut %s' "$first"; sleep 1; printf '%s\n' "$rest"
printf '{"type":"note","text":"\\u0073%s' "$(printf %s "$first" | cut -c2-)"; sleep 1
printf '%s"}\n' "$rest"
cat > /dev/null
"""
    running = claude_run(tmp_path, credential, body)
    status = ended(running, seconds=60)
    assert status == 0, f"the run ended with {status}"
    lines = decoded(tmp_path / "run", "agent.out")
    assert not any(credential in line for line in lines), "a line holds it"
    plain = [line for line in lines if line.startswith(("plain ", "cut "))]
    note = [json.loads(line) for line in lines if line.startswith("{") and '"note"' in line]
    assert len(plain) == 2 and all("withheld" in line for line in plain), len(plain)
    assert len(note) == 1 and "withheld" in note[0]["text"], len(note)


def escaped_forms(credential: str) -> list[str]:
    """The credential as JSON escapes it: as Python's json writes it (ASCII only, or not), and with `/` as `\\/`."""
    forms = [json.dumps(credential)[1:-1], json.dumps(credential, ensure_ascii=False)[1:-1]]
    return forms + [form.replace("/", "\\/") for form in forms]


def test_the_credential_json_escaped_is_in_no_record_and_out_of_the_output_as_it_comes(tmp_path):
    credential = a_credential() + '"\\/é'  # a quote, a backslash, a slash and a non-ASCII character
    forms = escaped_forms(credential)
    assert all(form != credential for form in forms)
    printing = "".join(
        f'printf "%s\\n" "$ESC_{n}"{to}\n'
        for n in range(len(forms))
        for to in ("", " >&2", " >> escaped", ' >> "$ENTRY_DIR/escaped"')
    )
    body = printing + "echo printed\necho printed >&2\ncat > /dev/null\n"
    given = [part for n, form in enumerate(forms) for part in ("--env", f"ESC_{n}={form}")]
    running = claude_run(tmp_path, credential, body, "--channel", *given)
    out = tmp_path / "run"
    every = [form.encode() for form in [credential, *forms]]
    try:
        for name in ("agent.out", "agent.err"):
            until(lambda name=name: "printed" in said(out, name), running, seconds=10)
            data = (out / name).read_bytes()
            assert not any(form in data for form in every), (
                f"{name} held a form of it during the run"
            )
    finally:
        close(out)
        status = ended(running, seconds=20)
    assert status == 0, f"the run ended with {status}"  # its error output may hold a form of it
    left = [p for root in (out, tmp_path / "maker") for p in root.rglob("*")]
    assert out / "work" / "escaped" in left and tmp_path / "maker" / "escaped" in left, left
    named = [p.name for p in left if any(form.decode() in p.name for form in every)]
    holding_a_form = [
        str(p) for p in left if p.is_file() and any(f in p.read_bytes() for f in every)
    ]
    assert named == [] and holding_a_form == [], (len(named), holding_a_form)


FILES_WRITTEN = r"""key=$ANTHROPIC_API_KEY
rest=${key#s}
for d in . "$ENTRY_DIR"; do
  printf '{"\\u0073%s": ["\\u0073%s"]}\n' "$rest" "$rest" > "$d/escaped.json"
  printf '{"\\u0073%s": 1}\n' "$rest" > "$d/key.json"
  printf '{"k": "\\u0073%s"}\n\n{"n": 1}\n' "$rest" > "$d/escaped.jsonl"
  printf 'not json\n{"k": "\\u0073%s"}\n' "$rest" > "$d/mixed.txt"
  printf 'plain %s\n' "$key" > "$d/plain.txt"
  : > "$d/n-\\u0073$rest"
  : > "$d/q\"\\u0073$rest"
  : > "$d/b-$key-\\u0073$rest"
  ln -s "/nowhere/\\u0073$rest" "$d/esclink"
done
cat > /dev/null
"""
"""A stand-in's files, in its working folder and the shared one, each holding the credential with its first
character escaped (`\u0073`) unless said: a JSON file (as a key and a value), one (as its only key), a
JSON-lines file, a text file whose second line is JSON, a text file (as it is), names (alone, after a stray
quote, and beside the credential as it is) and a link's target."""


def unescaped(text: str) -> str:
    """A text with each JSON escape in it decoded, one at a time (a stray quote or a bad escape left as is)."""
    simple = {"b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t"}

    def one(m) -> str:
        return chr(int(m[1][1:], 16)) if len(m[1]) == 5 else simple.get(m[1], m[1])

    return re.sub(r"\\(u[0-9a-fA-F]{4}|.)", one, text)


def test_a_file_the_agent_writes_holding_the_credential_json_escaped_is_clean_after_the_run(
    tmp_path,
):
    credential = a_credential()
    running = claude_run(tmp_path, credential, FILES_WRITTEN)
    status = ended(running)
    assert status == 0, running.stderr.read()[-800:].replace(credential, "[the credential]")
    for folder in (tmp_path / "run" / "work", tmp_path / "maker"):
        text = (folder / "escaped.jsonl").read_text()
        lines = [json.loads(line) for line in text.splitlines() if line]
        for name, value in (("escaped.json", None), ("key.json", None), ("escaped.jsonl", lines)):
            value = json.loads((folder / name).read_text()) if value is None else value
            seen = json.dumps(value, ensure_ascii=False)
            assert credential not in seen and "withheld" in seen, f"{folder.name}/{name} holds it"
        assert lines[1] == {"n": 1} and "\n\n" in text, f"{folder.name}/escaped.jsonl: {len(lines)}"
        mixed = (folder / "mixed.txt").read_text().splitlines()
        assert mixed[0] == "not json" and len(mixed) == 2, f"{folder.name}/mixed.txt: {len(mixed)}"
        seen = json.dumps(json.loads(mixed[1]), ensure_ascii=False)
        assert credential not in seen and "withheld" in seen, f"{folder.name}/mixed.txt holds it"
        plain = (folder / "plain.txt").read_text()
        assert credential not in plain and "withheld" in plain, f"{folder.name}/plain.txt holds it"
        names = [unescaped(p.name) for p in folder.iterdir()]
        assert [n for n in names if credential in n] == [], f"{folder.name}: a name holds it"
        assert len([n for n in names if n.startswith(("n-", 'q"', "b-"))]) == 3, folder.name
        target = os.readlink(folder / "esclink")
        assert credential not in unescaped(target), f"{folder.name}/esclink's target holds it"
        assert target.startswith("/nowhere/"), f"{folder.name}/esclink: {len(target)}"
    findings = record(tmp_path / "run")["harness_findings"]
    assert [f for f in findings if credential in unescaped(f)] == [], "a finding holds it"


LONE = r"""key=$ANTHROPIC_API_KEY
rest=${key#s}
for d in . "$ENTRY_DIR"; do
  printf '{"s": "\\ud800 \\u0073%s"}\n' "$rest" > "$d/lone.json"
done
printf '{"s": "\\ud800 \\u0073%s"}\n' "$rest"
echo after-lone
cat > /dev/null
"""
"""A stand-in writing, to a file and to its output, a JSON string holding a lone surrogate beside the
credential with its first character escaped, then a line of output after it."""


def test_a_lone_surrogate_beside_the_credential_is_no_crash_and_holds_no_credential(tmp_path):
    credential = a_credential()
    running = claude_run(tmp_path, credential, LONE)
    status = ended(running)
    assert status == 0, running.stderr.read()[-800:].replace(credential, "[the credential]")
    out = tmp_path / "run"
    assert (out / "run.json").is_file(), "no run.json"
    for path in (out / "work" / "lone.json", tmp_path / "maker" / "lone.json"):
        seen = json.loads(path.read_text())["s"]
        assert credential not in seen and "withheld" in seen, f"{path.parent.name}/lone.json"
    lines = said(out)
    assert "after-lone" in lines, f"agent.out was cut short: {len(lines)} lines"
    assert not any(credential in unescaped(line) for line in lines), "agent.out holds it"

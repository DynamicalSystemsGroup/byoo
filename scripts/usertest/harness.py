"""Run one agent user of a run in the sandbox, against the hosted instance, and collect what it leaves.

    python scripts/usertest/harness.py --out DIR [--brief FILE] [--client SOURCE] [--document FILE]...
        [--env NAME=VALUE]... [--pass NAME]... [--shared NAME=PATH]... [--timeout SECONDS] [--channel]
        (-- COMMAND [ARG...] | --claude [-- CLI-ARG...])

What it does, in order:
  1. Refuses, with exit status 2 and before anything runs, an OUT folder that exists and is not empty, a
     shared PATH that exists and is not an empty folder, and a client SOURCE or a shared PATH the sandbox
     refuses (the sandbox's own check is asked first).
  2. Gathers what the run gives into one folder, `given`: `brief.md` (FILE), `documents/` (each FILE at its
     path from the folder all the FILEs share, so that a relative link between two given documents resolves;
     a document not given is not copied, and a link to it stays unresolved) and `client/` (SOURCE, a file or
     a folder), made in the system's shared temporary folder.
  3. Starts COMMAND in `scripts/usertest/sandbox.sh --client given --keep`: a fresh working folder and a fresh
     home holding only `given` (`$SANDBOX_CLIENT`). The agent's environment is the run's own, never the
     caller's: PATH=/usr/bin:/bin:/usr/sbin:/sbin, the sandbox's HOME, TMPDIR (the home) and SANDBOX_CLIENT,
     each `--env NAME=VALUE`, and each `--pass NAME` with the caller's value (a secret stays off the command
     line). The hosted instance's address and the identity's bearer reach the agent this way; the sandbox
     leaves the network open. Each `--shared NAME=PATH` gives the agent PATH (made if it is missing) as a
     shared folder (`sandbox.sh --share`), named to it by the variable NAME: the agent reads and writes it in
     place, so a process outside the sandbox reads what it writes while the run goes on (the disposable
     form's `up.sh --entry-folder` mounting a maker's folder, say). PATH is a fresh folder under $HOME,
     outside every checkout (`~/byoo-usertest/<run>/entry`, say): colima and Docker Desktop share /Users, not
     /private/tmp, where the sandbox's own folders are. A maker finishes writing the folder before the
     evaluator runs `up.sh --entry-folder` on it. Nothing else is opened by it; the sandbox's check of PATH
     (and of SOURCE) is made against the caller's HOME as well as the account's home. A PATH refused leaves
     no folder the harness made for it.
  4. Pipes only: the brief is written to the agent's standard input, which is then closed; its standard output
     and error are pipes, copied as they come into OUT/agent.out and OUT/agent.err (the sandbox's own first
     lines, naming its folders, are in agent.err). No file the harness opens is given to the agent.
     With --channel the input stays open after the brief, for the evaluator's acts during the run (a hold, a
     release, a relayed message, the next part of the task): the harness makes OUT/channel, an empty file, and
     each line the evaluator appends to it (`echo 'Hold until both trials are shown.' >> OUT/channel`) is
     written to the agent's input as the evaluator wrote it, and logged with its time in OUT/transcript.jsonl
     (one JSON object a line: `at`, `from` (`evaluator`, or `harness` for the brief and the closing) and
     `text`). The input is closed when the evaluator makes OUT/channel.closed (`touch OUT/channel.closed`; the
     lines appended before it are given first), or when the run ends (its time, a stop, or the agent's exit).
     A line not given (appended after the input was closed, or as the run ended) is a harness finding and a
     harness entry in OUT/actions.jsonl (`from`: `harness`, `at`, `line`, `why`).
  5. Past SECONDS (default 3600), or on an interrupt or termination of the harness, stops the run with TERM to
     the sandbox, never INT (an interrupt ignored when the sandbox starts stays ignored); the sandbox stops the
     agent's whole process group and exits 143. A sandbox still running 20 seconds after it is killed by pid,
     and that is a harness finding.
  6. Finds the processes the agent left behind: every process seen descending from the sandbox during the run
     that still runs, and every process whose working folder is inside the run's folders. Each is recorded
     with its pid and command as a harness finding, and stopped by pid (TERM, then KILL).
  7. Copies the agent's working folder into OUT/work (links kept as links, never followed), then removes the
     run's folders and `given`. Each shared folder is left in place, as the agent left it.
  8. Writes OUT/run.json: the command, the exit status, the stop, the sandbox's folders, the shared folders,
     the channel (null without one; else the number of messages given and when and why the input was
     closed), the leftovers and the harness findings (a failure traced to the harness or the sandbox, kept
     apart from the product's).
With --claude the agent is the Claude Code CLI, the `claude` the caller's PATH finds, copied into `given` as
`bin/claude` (the sandbox reads nothing of where it is installed) and run there in print mode with streaming
JSON in and out and one model for every persona, `claude -p --input-format stream-json --output-format
stream-json --verbose --model claude-sonnet-5-5`, then each CLI-ARG as given (no variable in it is expanded).
The brief and each line of the channel reach it as stream-json user messages, one each, in one session; the
model is written to OUT/run.json (`model`, null for a COMMAND), and the tool calls of its output stream, in
order, to OUT/actions.jsonl (one JSON object a line: `tool`, `input`, `id`). The client's credential
(ANTHROPIC_API_KEY or CLAUDE_CODE_OAUTH_TOKEN, each the caller has; a run with neither is refused) reaches it
by the environment only, as `--pass` does: the fresh home holds no login, and no credentials file is copied
in. It is never written where the run leaves files: the harness takes it, as it is and as JSON escapes it
(ASCII only or not, `/` as it is or as `\\/`), out of agent.out and agent.err as they come, line by line
(out of every string of a JSON line, whatever escapes it; a partial line waits for the rest or the end); out
of every text it writes itself (run.json with its findings and leftovers, the transcript, actions.jsonl);
and, after the run, out of every file, file or folder name and link target of the agent's working folder
(before it is copied to OUT/work), of OUT and of each shared folder: a file by the forms above and, if it
is JSON whole, out of every string it decodes to, else out of every string of each of its JSON lines (what
changed is written again, a lone surrogate as an escape); a name, and each part of a link's target, by the
forms above and then as it reads once each valid JSON escape in it is decoded (a stray quote or a bad escape
left as it is; the new name escaped again, so that it stays one name). Each such file, name or link is a
harness finding that names no credential, and so is each file or name it cannot read or change ("could not
be checked"); the run's records are written whatever it finds. Its limits: a credential in an encoding the
harness cannot predict (base64, say) is not found anywhere, only its forms above and JSON's escapes are; and
a line of output that never ends is held until the run ends, then stripped, so it shows late.
On Linux (bwrap) points 5 and 6 hold only in part: TERM to the sandbox ends its pid namespace whole, so the
agent is killed without its own TERM trap running (the exit is still 143), and every process it left ends with
the namespace, so none is left to find or record. Runs are made on macOS (sandbox-exec), where both hold.
Exit status: the sandbox's (the command's; 143 after a stop by TERM; 2 for a refusal; 3 with no sandbox).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SANDBOX = ROOT / "scripts" / "usertest" / "sandbox.sh"
SHARED = Path("/private/tmp") if sys.platform == "darwin" else Path("/tmp")
PATH = "/usr/bin:/bin:/usr/sbin:/sbin"
RESERVED = {"PATH", "HOME", "TMPDIR", "SANDBOX_CLIENT"}
MADE = re.compile(r"sandbox\.[A-Za-z0-9]{6}")
POLL_SECONDS = 0.1
GRACE_SECONDS = 20.0
MODEL = "claude-sonnet-5-5"
CLAUDE = ["-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose"]
CREDENTIALS = ("ANTHROPIC_API_KEY", "CLAUDE_CODE_OAUTH_TOKEN")
WITHHELD = b"[the client's credential, withheld]"
NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
CHANNEL, CLOSED, TRANSCRIPT = "channel", "channel.closed", "transcript.jsonl"


REQUESTS: list[str] = []
"""Why the harness was told to stop (an interrupt or a termination of the harness itself), if it was."""


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def _forms(secrets: Sequence[bytes]) -> list[bytes]:
    """Each secret in every form the run's records can hold it: as it is, and as JSON escapes it (ASCII only
    or not, with `/` as it is or as `\\/`); the longest first, so that no form is cut by a shorter one."""
    found = set()
    for secret in secrets:
        plain = secret.decode(errors="replace")
        texts = (plain, json.dumps(plain)[1:-1], json.dumps(plain, ensure_ascii=False)[1:-1])
        found |= {
            secret,
            *(t.encode() for t in texts),
            *(t.replace("/", "\\/").encode() for t in texts),
        }
    return sorted(found, key=len, reverse=True)


def _withheld(data: bytes, secrets: Sequence[bytes]) -> bytes:
    for secret in secrets:
        data = data.replace(secret, WITHHELD)
    return data


def _redacted(text: str, secrets: Sequence[bytes]) -> str:
    """A text the harness writes, each secret taken out (as it is, and as JSON escapes it once more)."""
    forms = set()
    for secret in secrets:
        plain = secret.decode(errors="replace")
        forms |= {plain, json.dumps(plain)[1:-1]}
    for form in sorted(forms, key=len, reverse=True):
        text = text.replace(form, WITHHELD.decode())
    return text


def _strings(value, texts: Sequence[str], changed: list):
    """A decoded JSON value with each text taken out of every string in it (keys too); `changed` is told."""
    if isinstance(value, str):
        new = value
        for text in texts:
            new = new.replace(text, WITHHELD.decode())
        if new != value:
            changed.append(True)
        return new
    if isinstance(value, list):
        return [_strings(item, texts, changed) for item in value]
    if isinstance(value, dict):
        return {_strings(k, texts, changed): _strings(v, texts, changed) for k, v in value.items()}
    return value


def _cleaned(line: bytes, secrets: Sequence[bytes]) -> bytes:
    """One line of output with each secret taken out: from every string of it if it is JSON (so that every
    escape of it is caught; the line is then written again), and from its bytes in every form."""
    try:
        value = json.loads(line)
    except (ValueError, RecursionError):
        pass
    else:
        changed: list = []
        value = _strings(value, [secret.decode(errors="replace") for secret in secrets], changed)
        if changed:
            try:
                line = json.dumps(value, ensure_ascii=False).encode()
            except UnicodeEncodeError:  # a lone surrogate: written as an escape
                line = json.dumps(value).encode()
    return _withheld(line, secrets)


def _parses(data: bytes) -> bool:
    try:
        json.loads(data)
    except (ValueError, RecursionError):
        return False
    return True


def _file_cleaned(data: bytes, secrets: Sequence[bytes]) -> bytes:
    """A file's bytes with each secret taken out: as `_cleaned` takes it out of a line, from the whole file if
    it is JSON, else from each of its lines (a file holding none is rejoined as it was)."""
    body, end = (data[:-1], b"\n") if data.endswith(b"\n") else (data, b"")
    if _parses(body):
        return _cleaned(body, secrets) + end
    return b"\n".join(_cleaned(line, secrets) for line in body.split(b"\n")) + end


ESCAPE = re.compile(r'\\(?:u([0-9a-fA-F]{4})|(["\\/bfnrt]))')
SIMPLE = {'"': '"', "\\": "\\", "/": "/", "b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t"}


def _unescaped(text: str) -> str:
    """A text with each valid JSON escape in it decoded, one at a time (anything else left as it is)."""
    decoded = ESCAPE.sub(lambda m: chr(int(m[1], 16)) if m[1] else SIMPLE[m[2]], text)
    try:  # a surrogate pair made one character
        return decoded.encode("utf-16", "surrogatepass").decode("utf-16")
    except UnicodeDecodeError:
        return decoded


def _renamed(name: str, secrets: Sequence[bytes]) -> str | None:
    """A name (or a part of a link's target) with each secret taken out, or None if it holds none: by its
    forms, then from what it reads as once its JSON escapes are decoded (the new name then escaped again: a
    backslash, `/`, NUL and a surrogate, so that it stays one name)."""
    texts = [secret.decode(errors="replace") for secret in secrets]
    new = _redacted(name, secrets) if any(text in name for text in texts) else name
    decoded = _unescaped(new)
    if any(text in decoded for text in texts):
        for text in sorted(texts, key=len, reverse=True):
            decoded = decoded.replace(text, WITHHELD.decode())
        new = "".join(
            "\\\\"
            if c == "\\"
            else f"\\u{ord(c):04x}"
            if c in "/\0" or 0xD800 <= ord(c) < 0xE000
            else c
            for c in decoded
        )
    return new if new != name else None


def _shown(path, secrets: Sequence[bytes]) -> str:
    """A path for a finding: each part of it as `_renamed` would name it."""
    return "/".join(_renamed(part, secrets) or part for part in str(path).split("/"))


def _copy(source, target: Path, secrets: Sequence[bytes] = (), found: list | None = None):
    """Copy a pipe into a file as the bytes come (unbuffered both ways: the file holds what has come). With
    secrets, each complete line is written with each secret taken out (`_cleaned`), a partial last line
    waiting for the rest or the end; `found` gets the file's name where one was."""

    def run() -> None:
        held = b""
        with source, target.open("wb", buffering=0) as sink:
            while chunk := os.read(source.fileno(), 65536):
                if not secrets:
                    sink.write(chunk)
                    continue
                held += chunk
                cut = held.rfind(b"\n") + 1
                lines, held = held[:cut].split(b"\n")[:-1], held[cut:]
                if lines:
                    write(sink, b"".join(_cleaned(line, secrets) + b"\n" for line in lines))
            if held:
                write(sink, _cleaned(held, secrets))

    def write(sink, data: bytes) -> None:
        if found is not None and WITHHELD in data and target.name not in found:
            found.append(target.name)
        sink.write(data)

    thread = threading.Thread(target=run)
    thread.start()
    return thread


def _said(text: bytes) -> bytes:
    """One stream-json user message holding `text`."""
    content = [{"type": "text", "text": text.decode(errors="replace")}]
    message = {"type": "user", "message": {"role": "user", "content": content}}
    return json.dumps(message).encode() + b"\n"


def _feed(
    sink,
    data: bytes,
    out: Path | None,
    ended: threading.Event,
    channel: dict,
    stream_json: bool,
    secrets: Sequence[bytes] = (),
    fed: dict | None = None,
) -> threading.Thread:
    """Write the brief to the agent's input, then close it. With a channel (`out` given), first relay each line
    the evaluator appends to OUT/channel, logging it with its time, until OUT/channel.closed is made or the run
    ends (`ended`); `channel` gets the number of messages given and when and why the input was closed, and
    `fed` the number of bytes of OUT/channel given (`taken`). With `stream_json` the brief and each line are
    given as stream-json user messages."""
    fed = {} if fed is None else fed
    fed["taken"] = 0

    def log(who: str, text: str) -> None:
        with (out / TRANSCRIPT).open("a") as transcript:
            entry = json.dumps({"at": _now(), "from": who, "text": text})
            transcript.write(_redacted(entry, secrets) + "\n")

    def give(line: bytes) -> None:
        sink.write(line)
        sink.flush()

    def relay() -> str:
        log("harness", f"the brief was written to the agent's input ({len(data)} bytes)")
        pending = b""
        with (out / CHANNEL).open("rb") as source:
            while True:
                # asked first, so that every line appended before it is given
                last = (out / CLOSED).exists()
                pending += source.read()
                *lines, pending = pending.split(b"\n")
                if last and pending:
                    lines.append(pending)
                for line in lines:
                    give(_said(line) if stream_json else line + b"\n")
                    log("evaluator", line.decode(errors="replace"))
                    channel["messages"] += 1
                    fed["taken"] += len(line) + 1
                if last:
                    return "the evaluator closed it"
                if ended.wait(POLL_SECONDS):
                    return "the run ended"

    def run() -> None:
        why = "the run ended"
        try:
            if data:
                give(_said(data) if stream_json else data)
            if out is not None:
                why = relay()
        except BrokenPipeError:
            why = "the agent no longer read it"
        finally:
            try:
                sink.close()
            except BrokenPipeError:
                pass
            if out is not None:
                channel["closed"] = {"at": _now(), "why": why}
                log("harness", f"the agent's input was closed: {why}")

    thread = threading.Thread(target=run)
    thread.start()
    return thread


def _processes() -> dict[int, tuple[int, str]]:
    """Every process of the machine: pid -> (parent pid, command line)."""
    listing = subprocess.run(
        ["ps", "-axww", "-o", "pid=,ppid=,command="],
        check=False,
        capture_output=True,
        text=True,
        env={"PATH": PATH},
    ).stdout
    found = {}
    for line in listing.splitlines():
        parts = line.split(None, 2)
        if len(parts) >= 2 and parts[0].isdigit() and parts[1].isdigit():
            found[int(parts[0])] = (int(parts[1]), parts[2] if len(parts) == 3 else "")
    return found


def _descendants(root: int, table: dict[int, tuple[int, str]]) -> dict[int, str]:
    children: dict[int, list[int]] = {}
    for pid, (parent, _) in table.items():
        children.setdefault(parent, []).append(pid)
    found, todo = {}, list(children.get(root, []))
    while todo:
        pid = todo.pop()
        if pid not in found:
            found[pid] = table[pid][1]
            todo.extend(children.get(pid, []))
    return found


def _working_folders() -> dict[int, str]:
    """The working folder of each of this account's processes: pid -> path."""
    found = {}
    if sys.platform == "darwin":
        listing = subprocess.run(
            ["lsof", "-nP", "-a", "-u", str(os.getuid()), "-d", "cwd", "-Fpn"],
            check=False,
            capture_output=True,
            text=True,
            env={"PATH": PATH},
        ).stdout
        pid = None
        for line in listing.splitlines():
            if line.startswith("p") and line[1:].isdigit():
                pid = int(line[1:])
            elif line.startswith("n") and pid is not None:
                found[pid] = line[1:]
    else:
        for entry in Path("/proc").iterdir():
            if entry.name.isdigit():
                try:
                    found[int(entry.name)] = os.readlink(entry / "cwd")
                except OSError:
                    pass
    return found


def _stop_by_pid(pid: int) -> None:
    for sig, wait in ((signal.SIGTERM, 3.0), (signal.SIGKILL, 3.0)):
        try:
            os.kill(pid, sig)
        except ProcessLookupError:
            return
        deadline = time.monotonic() + wait
        while time.monotonic() < deadline:
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                return
            time.sleep(POLL_SECONDS)


def _leftovers(seen: dict[int, str], root: Path | None, harness_pid: int) -> list[dict]:
    """The processes still running that the run left: seen descending from the sandbox, or in its folders."""
    table = _processes()
    left = {}
    folders = _working_folders() if root is not None else {}
    for pid, folder in folders.items():
        inside = folder == str(root) or folder.startswith(f"{root}/")
        if inside and pid in table and pid != harness_pid:
            left[pid] = (table[pid][1], f"its working folder is {folder}")
    for pid, command in seen.items():  # the same command as last seen, so not a pid used again
        if pid in table and pid not in left and table[pid][1] == command:
            left[pid] = (command, "seen descending from the sandbox during the run")
    return [{"pid": pid, "command": c, "why": why} for pid, (c, why) in sorted(left.items())]


def _scrub(folder: Path, secrets: Sequence[bytes]) -> list[str]:
    """Take each secret out of every file under `folder`, out of its files' and folders' names and out of its
    links' targets (links never followed); its findings, which name no secret. It never raises: what it cannot
    read or change is a finding of its own."""
    findings: list[str] = []

    def unchecked(path, error: Exception) -> None:
        name = _shown(path, secrets)
        why = getattr(error, "strerror", None) or type(error).__name__
        findings.append(f"{name} could not be checked for the client's credential: {why}")

    walked = os.walk(folder, topdown=False, onerror=lambda error: unchecked(error.filename, error))
    for (
        top,
        folders,
        files,
    ) in walked:  # the deepest first, so that a folder is renamed after what it holds
        for name in sorted(files) + sorted(folders):
            path = Path(top) / name
            shown = _shown(path, secrets)
            try:
                if path.is_symlink():
                    target = os.readlink(path)
                    new_target = _shown(target, secrets)
                    if new_target != target:
                        path.unlink()
                        path.symlink_to(new_target)
                        findings.append(
                            f"the client's credential was in the link {shown}; withheld"
                        )
                elif name in files and path.is_file():
                    data = path.read_bytes()
                    cleaned = _file_cleaned(data, secrets)
                    if cleaned != data:
                        path.chmod(path.stat().st_mode | 0o200)
                        path.write_bytes(cleaned)
                        findings.append(f"the client's credential was found in {shown}; withheld")
                new_name = _renamed(name, secrets)
                if new_name is not None:
                    renamed = path.with_name(new_name)
                    while os.path.lexists(renamed):
                        renamed = renamed.with_name(renamed.name + "+")
                    path.rename(renamed)
                    findings.append(f"the client's credential was in the name {shown}; renamed")
            except (OSError, ValueError) as error:  # ValueError: a name no file name can hold
                unchecked(path, error)
    return findings


def _actions(output: Path, target: Path, secrets: Sequence[bytes]) -> None:
    """The tool calls of a stream-json output, in order, one JSON object a line."""
    with target.open("w") as sink:
        for line in output.read_text(errors="replace").splitlines():
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if not isinstance(event, dict) or event.get("type") != "assistant":
                continue
            for item in (event.get("message") or {}).get("content") or []:
                if isinstance(item, dict) and item.get("type") == "tool_use":
                    call = {
                        "tool": item.get("name"),
                        "input": item.get("input"),
                        "id": item.get("id"),
                    }
                    sink.write(_redacted(json.dumps(call), secrets) + "\n")


def _not_given(out: Path, taken: int, why: str, secrets: Sequence[bytes]) -> list[dict]:
    """The lines of OUT/channel past the `taken` bytes given, each a harness entry saying why it was not."""
    try:
        lines = (out / CHANNEL).read_bytes()[taken:].split(b"\n")
    except OSError:  # the evaluator removed it: nothing left to tell
        return []
    if lines[-1] == b"":
        lines.pop()
    why = f"the agent's input was closed first: {why}"
    return [
        {
            "from": "harness",
            "at": _now(),
            "line": _redacted(line.decode(errors="replace"), secrets),
            "why": why,
        }
        for line in lines
    ]


def _sandbox_folders(err: Path) -> dict[str, str]:
    found = {}
    with err.open(errors="replace") as lines:
        for line in lines:
            if not line.startswith("sandbox.sh: ") or len(found) == 3:
                break
            for key in ("working folder", "home", "client"):
                if line.startswith(f"sandbox.sh: {key} "):
                    found[key] = line[len(f"sandbox.sh: {key} ") :].rstrip("\n")
    return found


def _sandbox_folders_when_written(err: Path, wait: float = 5.0) -> dict[str, str]:
    """The sandbox's folders, once its lines naming them have reached the file (or the wait is over)."""
    deadline = time.monotonic() + wait
    while True:
        found = _sandbox_folders(err) if err.exists() else {}
        if ("working folder" in found and "home" in found) or time.monotonic() >= deadline:
            return found
        time.sleep(POLL_SECONDS)


def _remove_made(root: Path) -> None:
    """Only a folder the sandbox made, by the name it gives, in the shared temporary folder."""
    if root.parent == SHARED and MADE.fullmatch(root.name) and root.is_dir():
        subprocess.run(["chmod", "-R", "u+w", str(root)], check=False, env={"PATH": PATH})
        shutil.rmtree(root, ignore_errors=True)


def _unmake(made: Sequence[Path]) -> None:
    """Remove the folders the harness made, the deepest first; one that is no longer empty stays."""
    for folder in made:
        try:
            folder.rmdir()
        except OSError:
            pass


def _given(
    staging: Path, brief: Path | None, documents: Sequence[Path], client: Path | None
) -> Path:
    given = staging / "given"
    (given / "documents").mkdir(parents=True)
    if brief is not None:
        shutil.copyfile(brief, given / "brief.md")
    if documents:  # each at its path from the folder they all share, so links between them resolve
        sources = [document.resolve() for document in documents]
        shared = Path(os.path.commonpath([source.parent for source in sources]))
        for source in sources:
            target = given / "documents" / source.relative_to(shared)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
    if client is not None:
        if client.is_dir():
            shutil.copytree(client, given / "client", symlinks=True)
        else:
            (given / "client").mkdir()
            shutil.copy2(client, given / "client" / client.name)
    return given


def run(args: argparse.Namespace) -> int:
    out: Path = args.out
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        print(f"harness.py: {out} exists and is not empty", file=sys.stderr)
        return 2
    env = {"PATH": PATH}
    for pair in args.env:
        name, sep, value = pair.partition("=")
        if not sep or not name:
            print(f"harness.py: --env takes NAME=VALUE, not {pair!r}", file=sys.stderr)
            return 2
        env[name] = value
    for name in args.pass_:
        if name not in os.environ:
            print(f"harness.py: --pass {name}: the caller has no such variable", file=sys.stderr)
            return 2
        env[name] = os.environ[name]
    command, cli, secrets = list(args.command), None, []
    if args.claude:
        found = shutil.which("claude", path=os.environ.get("PATH", ""))
        if found is None:
            print("harness.py: --claude: no claude on the caller's PATH", file=sys.stderr)
            return 2
        cli = Path(found).resolve()
        given_names = [name for name in CREDENTIALS if os.environ.get(name)]
        if not given_names:
            print(
                f"harness.py: --claude needs the client's credential in the caller's environment"
                f" ({' or '.join(CREDENTIALS)})",
                file=sys.stderr,
            )
            return 2
        for name in given_names:
            env[name] = os.environ[name]
            secrets.append(os.environ[name].encode())
        # every form taken out, from the output as it comes to the last record
        secrets = _forms(secrets)
        wrapper = 'exec "$SANDBOX_CLIENT/bin/claude" "$@"'
        command = ["/bin/sh", "-c", wrapper, "claude", *CLAUDE, "--model", MODEL, *command]
    elif not command:
        print("harness.py: a COMMAND is needed after --, or --claude", file=sys.stderr)
        return 2
    # The sandbox checks a source or a shared folder against the caller's HOME as well as the account's home;
    # the agent's own HOME is the sandbox's, whatever the caller's is.
    checked = {"HOME": os.environ["HOME"]} if os.environ.get("HOME") else {}
    shared: dict[str, Path] = {}
    for pair in args.shared:
        name, sep, value = pair.partition("=")
        if not sep or not value or not NAME.fullmatch(name) or name in env or name in RESERVED:
            print(
                f"harness.py: --shared takes NAME=PATH, a name of its own, not {pair!r}",
                file=sys.stderr,
            )
            return 2
        folder = Path(value)
        if os.path.lexists(folder) and not (folder.is_dir() and not any(folder.iterdir())):
            print(
                f"harness.py: --shared {name}: {folder} is not a new or empty folder",
                file=sys.stderr,
            )
            return 2
        shared[name] = folder
    made: list[
        Path
    ] = []  # every folder the harness makes, the deepest first, to remove on a refusal
    for name, folder in shared.items():
        made[:0] = [f for f in (folder, *folder.parents) if not os.path.lexists(f)]
        try:
            folder.mkdir(parents=True, exist_ok=True)
        except OSError as failed:
            print(
                f"harness.py: --shared {name}: {folder} cannot be made: {failed}", file=sys.stderr
            )
            _unmake(made)
            return 2
    shared = {name: folder.resolve() for name, folder in shared.items()}
    env.update({name: str(folder) for name, folder in shared.items()})
    shares = [part for folder in shared.values() for part in ("--share", str(folder))]
    if args.client is not None or shares:
        client = ["--client", str(args.client)] if args.client is not None else []
        check = subprocess.run(
            ["bash", str(SANDBOX), *client, *shares, "--", "/usr/bin/true"],
            check=False,
            capture_output=True,
            text=True,
            env={"PATH": PATH, **checked},
        )
        if check.returncode == 2:
            sys.stderr.write(check.stderr)
            _unmake(made)
            return 2
    out.mkdir(parents=True, exist_ok=True)
    channel = {"messages": 0, "closed": None} if args.channel else None
    if args.channel:
        (out / CHANNEL).touch()
    ended = threading.Event()
    fed: dict = {}
    not_given: list[dict] = []
    withheld: list = []
    staging = Path(tempfile.mkdtemp(prefix="usertest.", dir=SHARED))
    findings: list[str] = []
    stopped, status, folders, leftovers = None, None, {}, []
    seen: dict[int, str] = {}
    started = _now()
    try:
        given = _given(staging, args.brief, args.document, args.client)
        if cli is not None:
            (given / "bin").mkdir()
            shutil.copy2(cli, given / "bin" / "claude")
        brief = args.brief.read_bytes() if args.brief is not None else b""
        child = subprocess.Popen(
            ["bash", str(SANDBOX), "--client", str(given), "--keep", *shares, "--", *command],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env={**env, **checked},
            start_new_session=True,
        )
        threads = [
            _feed(
                child.stdin,
                brief,
                out if args.channel else None,
                ended,
                channel or {},
                args.claude,
                secrets,
                fed,
            ),
            _copy(child.stdout, out / "agent.out", secrets, withheld),
            _copy(child.stderr, out / "agent.err", secrets, withheld),
        ]
        deadline = time.monotonic() + args.timeout
        while child.poll() is None:
            seen.update(_descendants(child.pid, _processes()))
            if time.monotonic() >= deadline:
                REQUESTS.append(f"past its time ({args.timeout:g} seconds)")
            if REQUESTS:
                break
            time.sleep(POLL_SECONDS)
        ended.set()
        if child.poll() is None:
            stopped = {"signal": "TERM", "why": REQUESTS[0], "at": _now()}
            child.send_signal(signal.SIGTERM)
            try:
                child.wait(timeout=GRACE_SECONDS)
            except subprocess.TimeoutExpired:
                findings.append(
                    f"the sandbox (pid {child.pid}) still ran {GRACE_SECONDS:g} seconds after TERM;"
                    " it was killed by pid"
                )
                child.kill()
                child.wait()
        status = child.returncode
        # The sandbox's lines are written before its command starts, so they are in agent.err by now; the
        # copies end once every process holding the pipes has ended, which a process left behind may not.
        folders = _sandbox_folders_when_written(out / "agent.err")
        work = Path(folders["working folder"]) if "working folder" in folders else None
        root = work.parent if work is not None else None
        leftovers = _leftovers(seen, root, os.getpid())
        for entry in leftovers:
            findings.append(
                f"a process left behind (pid {entry['pid']}: {entry['command']}; {entry['why']})"
                " was stopped by pid"
            )
            _stop_by_pid(entry["pid"])
        for thread in threads:
            thread.join(timeout=GRACE_SECONDS)
            if thread.is_alive():
                findings.append(
                    "an output pipe was still held open after the run and its processes left behind"
                    " were stopped; the output collected is what came before"
                )
                break
        if channel is not None:  # before the strip, which changes OUT/channel's bytes
            closed = channel["closed"] or {"why": "the run ended"}
            not_given = _not_given(out, fed.get("taken", 0), closed["why"], secrets)
            findings.extend(
                f"a line of the channel was not given to the agent ({entry['why']}): {entry['line']}"
                for entry in not_given
            )
        if secrets and work is not None and work.is_dir():  # before it is copied out
            findings.extend(_scrub(work, secrets))
        if work is not None and work.is_dir():
            try:
                shutil.copytree(work, out / "work", symlinks=True)
            except (OSError, shutil.Error) as failed:
                findings.append(f"the working folder could not be copied whole: {failed}")
        if root is not None:
            _remove_made(root)
        if secrets:
            findings.extend(
                f"the client's credential was taken out of {name} as it came" for name in withheld
            )
            for folder in (out, *shared.values()):
                findings.extend(_scrub(folder, secrets))
        if args.claude:
            _actions(out / "agent.out", out / "actions.jsonl", secrets)
        if not_given:
            with (out / "actions.jsonl").open("a") as sink:
                for entry in not_given:
                    sink.write(_redacted(json.dumps(entry), secrets) + "\n")
    finally:
        ended.set()
        shutil.rmtree(staging, ignore_errors=True)
    result = {
        "command": command,
        "model": MODEL if args.claude else None,
        "status": status,
        "started": started,
        "ended": _now(),
        "stopped": stopped,
        "working_folder": folders.get("working folder"),
        "home": folders.get("home"),
        "shared": {name: str(folder) for name, folder in shared.items()},
        "channel": channel,
        "leftovers": leftovers,
        "harness_findings": findings,
    }
    (out / "run.json").write_text(_redacted(json.dumps(result, indent=2), secrets) + "\n")
    return status


def _stop_requested(signum, frame) -> None:
    REQUESTS.append(f"the harness was sent {signal.Signals(signum).name}")


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument(
        "--out", type=Path, required=True, help="a new or empty folder for what the run leaves"
    )
    ap.add_argument("--brief", type=Path, help="the actor's brief (scripts/usertest/brief.py)")
    ap.add_argument("--client", type=Path, help="the agent's client: a file or a folder")
    ap.add_argument("--document", type=Path, action="append", default=[], help="a document given")
    ap.add_argument("--env", action="append", default=[], metavar="NAME=VALUE")
    ap.add_argument("--pass", dest="pass_", action="append", default=[], metavar="NAME")
    ap.add_argument(
        "--shared",
        action="append",
        default=[],
        metavar="NAME=PATH",
        help="a folder the agent writes and others read during the run, named to it by NAME",
    )
    ap.add_argument("--timeout", type=float, default=3600.0, metavar="SECONDS")
    ap.add_argument(
        "--channel",
        action="store_true",
        help="keep the agent's input open for the evaluator's lines appended to OUT/channel",
    )
    ap.add_argument(
        "--claude",
        action="store_true",
        help="the agent is the Claude Code CLI on the caller's PATH",
    )
    ap.add_argument(
        "command", nargs="*", help="the agent's command (or the CLI's arguments), after --"
    )
    args = ap.parse_args(argv)
    for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(sig, _stop_requested)
    return run(args)


if __name__ == "__main__":
    sys.exit(main())

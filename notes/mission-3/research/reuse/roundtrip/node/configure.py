"""Configure and run one CometBFT node under the round trip's profile (WP33, D-2; defaults 3 and 4).

``cometbft init`` writes a fresh home in a temporary folder, removed after the run, and the profile
is then set in its ``config.toml`` and ``genesis.json``. The keys are v0.38.17's, from its
configuration reference, ``config/toml.go`` at the tag
(https://github.com/cometbft/cometbft/blob/v0.38.17/config/toml.go, read Fri 01 Jan 2027):

- ``proxy_app``, ``[rpc] laddr`` and ``[p2p] laddr`` on 127.0.0.1 only, each on a free address; the
  RPC's gRPC and profiling listeners stay off (``grpc_laddr`` and ``pprof_laddr`` empty), as do
  peer exchange (``[p2p] pex``) and the metrics listener (``[instrumentation] prometheus``);
- ``[consensus] create_empty_blocks = false``: blocks only on traffic; ``timeout_commit``, the wait
  after a commit before the next height's proposal, is left at the tag's 1 s unless a value is given
  (the latency runs, WP33-U6);
- ``[mempool] type = "flood"``, the first-in-first-out list; v0.38 removed the priority mempool and
  the ``priority`` field of ``CheckTx``'s response (``CHANGELOG.md`` at the tag; the field is
  reserved in ``proto/tendermint/abci/types.proto``), so no priority can reorder it;
- ``[mempool] cache_size = 0``: no cache of transactions seen, so none is refused as a byte-identical
  copy of one already seen or committed (``mempool/clist_mempool.go`` at the tag uses a no-op cache at
  0); a repeat is byoo's to judge, by the move's identity (C-B5.26; finding F-2);
- one validator, as ``init`` writes it, and ``consensus_params.block.max_gas = "-1"`` in genesis:
  no block gas limit.
"""

import contextlib
import json
import re
import signal
import subprocess
import tempfile
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

LOCALHOST = "127.0.0.1"


@dataclass(frozen=True)
class Home:
    """A node's home folder and its three local addresses' numbers."""

    path: Path
    rpc: int
    p2p: int
    abci: int


def free_numbers(count):
    """Return ``count`` distinct TCP address numbers on 127.0.0.1 that are free now."""
    with contextlib.ExitStack() as stack:
        held = [
            stack.enter_context(HTTPServer((LOCALHOST, 0), BaseHTTPRequestHandler))
            for _ in range(count)
        ]
        return [server.server_address[1] for server in held]


def set_key(text, section, key, value):
    """Set ``key = value`` in ``[section]`` of a TOML text (top level if ``section`` is None)."""
    lines, current, done = text.splitlines(), None, 0
    for i, line in enumerate(lines):
        if head := re.fullmatch(r"\[([A-Za-z0-9_.]+)\]\s*", line):
            current = head.group(1)
        elif current == section and re.match(rf"{key}\s*=", line):
            lines[i] = f"{key} = {value}"
            done += 1
    if done != 1:
        raise KeyError(f"[{section}] {key} found {done} times")
    return "\n".join(lines) + "\n"


def proxy_address(home):
    """Return the application's address, the node's ``proxy_app``: ``tcp://127.0.0.1:<abci>``."""
    return f"tcp://{LOCALHOST}:{home.abci}"


def configure(binary, home, timeout_commit=None):
    """Run ``cometbft init`` in ``home.path`` and set the profile; ``timeout_commit`` (a Go duration
    such as ``"10ms"``) replaces the tag's default if given."""
    subprocess.run(
        [str(binary), "init", "--home", str(home.path)],
        check=True,
        capture_output=True,
        timeout=60,
    )
    config = home.path / "config" / "config.toml"
    text = config.read_text()
    for section, key, value in [
        (None, "proxy_app", f'"{proxy_address(home)}"'),
        ("rpc", "laddr", f'"tcp://{LOCALHOST}:{home.rpc}"'),
        ("rpc", "grpc_laddr", '""'),
        ("rpc", "pprof_laddr", '""'),
        ("p2p", "laddr", f'"tcp://{LOCALHOST}:{home.p2p}"'),
        ("p2p", "external_address", '""'),
        ("p2p", "pex", "false"),
        ("consensus", "create_empty_blocks", "false"),
        ("mempool", "type", '"flood"'),
        ("mempool", "cache_size", "0"),
        ("instrumentation", "prometheus", "false"),
    ] + ([("consensus", "timeout_commit", f'"{timeout_commit}"')] if timeout_commit else []):
        text = set_key(text, section, key, value)
    config.write_text(text)
    genesis_file = home.path / "config" / "genesis.json"
    genesis = json.loads(genesis_file.read_text())
    if len(genesis["validators"]) != 1:
        raise ValueError("init wrote other than one validator")
    genesis["consensus_params"]["block"]["max_gas"] = "-1"
    genesis_file.write_text(json.dumps(genesis, indent=2))


@contextlib.contextmanager
def node_home(binary, timeout_commit=None):
    """Yield a configured ``Home`` in a fresh temporary folder, removed after."""
    with tempfile.TemporaryDirectory(prefix="byoo-cometbft-run-") as tmp:
        home = Home(Path(tmp) / "home", *free_numbers(3))
        configure(binary, home, timeout_commit)
        yield home


def start(binary, home, proxy_app="kvstore"):
    """Start the node as a child process, its log in ``node.log`` in its home; return the process.

    ``proxy_app`` names a built-in application, such as ``kvstore``; None leaves the configured
    ``proxy_address(home)``, where the harness serves an out-of-process application (WP33-U3).
    """
    flag = [] if proxy_app is None else [f"--proxy_app={proxy_app}"]
    with open(home.path / "node.log", "wb") as log:
        return subprocess.Popen(
            [str(binary), "start", "--home", str(home.path), *flag],
            stdout=log,
            stderr=subprocess.STDOUT,
        )


def stop(proc, timeout=15):
    """Stop the node by its own PID: SIGTERM, then SIGKILL after ``timeout`` seconds."""
    if proc.poll() is None:
        proc.send_signal(signal.SIGTERM)
        try:
            proc.wait(timeout)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout)

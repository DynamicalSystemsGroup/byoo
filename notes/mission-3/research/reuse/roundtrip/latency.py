"""Latency from broadcast to committed reply through the pinned node (WP33-U5; R-6, default 8).

For each run a fresh node and the fishery's application (``app/fishery_app.py``): the season is
opened, then 200 harvests of 0.01, each with its own identity, are broadcast over the RPC on
127.0.0.1 by ``broadcast_tx_commit``, which returns once the transaction is committed, and timed from
the call to its return. The runs: the null with one sender (a block per request, nothing queued);
the null with four senders at once; and a count rule closing at four items with four senders. Each
prints the median and the 95th percentile (nearest rank), the blocks the harvests took and the
empty ones (no request, after the season's block, the proof block after the last harvest among
them), with the machine and the node's block settings. ``--timeout-commit`` sets the node's wait
after each commit (WP33-U6); without it the tag's 1 s stands. It takes several minutes, so
``run.sh`` leaves it out; run it by the README's command.
"""

import argparse
import json
import math
import platform
import statistics
import subprocess
import sys
import time
import tomllib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import compare
from app import fishery_app as fa

RUNS = [("null", None, 1), ("null", None, 4), ("count of 4", 4, 4)]
"""Each run: the batch rule's name, ``close_at`` (None for the null) and the number of senders."""
REQUESTS = 200
SETTLE = 3.0
"""Seconds idle after the last harvest, past any ``timeout_commit`` run, for the proof block."""


def summary(seconds):
    """The median and the nearest-rank 95th percentile."""
    ordered = sorted(seconds)
    return statistics.median(ordered), ordered[math.ceil(0.95 * len(ordered)) - 1]


def measure(close_at, senders, count=REQUESTS, timeout_commit=None):
    """Each harvest's seconds from broadcast to committed reply, how many blocks they took, and how
    many blocks after the season's carry no request (the proof block after the last among them)."""
    app = fa.FisheryApp(close_at=close_at)
    with compare.serving(app, timeout_commit) as home:
        opening = json.dumps({"request": {"action": "open_season"}}).encode()
        opened = int(compare.rpc(home.rpc, f"broadcast_tx_commit?tx=0x{opening.hex()}")["height"])

        def one(k):
            request = {"action": "harvest", "params": {"haul": 0.01}, "identity": f"L{k}"}
            t = json.dumps({"request": request}).encode()
            start = time.perf_counter()
            r = compare.rpc(home.rpc, f"broadcast_tx_commit?tx=0x{t.hex()}")
            assert r["tx_result"]["code"] == 0, r
            return time.perf_counter() - start, int(r["height"])

        with ThreadPoolExecutor(senders) as pool:
            got = list(pool.map(one, range(count)))
        time.sleep(SETTLE)
        last = int(compare.rpc(home.rpc, "status")["sync_info"]["latest_block_height"])
    blocks = len({h for _, h in got})
    return [s for s, _ in got], blocks, last - opened - blocks


def machine():
    """The machine's model, processor and system, and the Python that runs the application."""
    model = cpu = "?"
    if sys.platform == "darwin":
        read = ["sysctl", "-n", "hw.model", "machdep.cpu.brand_string"]
        out = subprocess.run(read, check=True, capture_output=True, text=True).stdout
        model, cpu = out.split("\n")[:2]
    mac = platform.mac_ver()[0]
    system = f"macOS {mac}" if mac else f"{platform.system()} {platform.release()}"
    return f"{model}, {cpu}, {system}, Python {platform.python_version()}"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--timeout-commit", help="the node's timeout_commit, e.g. 0s or 10ms")
    timeout_commit = parser.parse_args(argv).timeout_commit
    with compare.configure.node_home(compare.BINARY, timeout_commit) as home:
        consensus = tomllib.loads((home.path / "config" / "config.toml").read_text())["consensus"]
    print(time.strftime("%a %d %b %Y, %H:%M %Z"), "|", machine())
    print(
        f"CometBFT {compare.fetch.PIN['tag']}, one validator, create_empty_blocks = false,",
        f"timeout_commit = {consensus['timeout_commit']}, {REQUESTS} harvests a run",
    )
    print("| batch rule | senders | blocks | empty blocks | median (ms) | 95th percentile (ms) |")
    print("|---|---|---|---|---|---|")
    for name, close_at, senders in RUNS:
        seconds, blocks, empty = measure(close_at, senders, timeout_commit=timeout_commit)
        median, p95 = summary(seconds)
        print(f"| {name} | {senders} | {blocks} | {empty} | {median * 1e3:.0f} | {p95 * 1e3:.0f} |")


if __name__ == "__main__":
    main()

"""Latency from broadcast to committed reply through the pinned node (WP33-U5; R-6, default 8).

For each run a fresh node and the fishery's application (``app/fishery_app.py``): the season is
opened, then 200 harvests of 0.01, each with its own identity, are broadcast over the RPC on
127.0.0.1 by ``broadcast_tx_commit``, which returns once the transaction is committed, and timed from
the call to its return. The runs: the null with one sender (a block per request, nothing queued);
the null with four senders at once; and a count rule closing at four items with four senders. Each
prints the median and the 95th percentile (nearest rank), with the machine and the node's block
settings. It takes several minutes, so ``run.sh`` leaves it out; run it by the README's command.
"""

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


def summary(seconds):
    """The median and the nearest-rank 95th percentile."""
    ordered = sorted(seconds)
    return statistics.median(ordered), ordered[math.ceil(0.95 * len(ordered)) - 1]


def measure(close_at, senders, count=REQUESTS):
    """Each harvest's seconds from broadcast to committed reply, and how many blocks they took."""
    app = fa.FisheryApp(close_at=close_at)
    with compare.serving(app) as home:
        opening = json.dumps({"request": {"action": "open_season"}}).encode()
        compare.rpc(home.rpc, f"broadcast_tx_commit?tx=0x{opening.hex()}")

        def one(k):
            request = {"action": "harvest", "params": {"haul": 0.01}, "identity": f"L{k}"}
            t = json.dumps({"request": request}).encode()
            start = time.perf_counter()
            r = compare.rpc(home.rpc, f"broadcast_tx_commit?tx=0x{t.hex()}")
            assert r["tx_result"]["code"] == 0, r
            return time.perf_counter() - start, int(r["height"])

        with ThreadPoolExecutor(senders) as pool:
            got = list(pool.map(one, range(count)))
    return [s for s, _ in got], len({h for _, h in got})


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


def main():
    with compare.configure.node_home(compare.BINARY) as home:
        consensus = tomllib.loads((home.path / "config" / "config.toml").read_text())["consensus"]
    print(time.strftime("%a %d %b %Y, %H:%M %Z"), "|", machine())
    print(
        f"CometBFT {compare.fetch.PIN['tag']}, one validator, create_empty_blocks = false,",
        f"timeout_commit = {consensus['timeout_commit']}, {REQUESTS} harvests a run",
    )
    print("| batch rule | senders | blocks | median (ms) | 95th percentile (ms) |")
    print("|---|---|---|---|---|")
    for name, close_at, senders in RUNS:
        seconds, blocks = measure(close_at, senders)
        median, p95 = summary(seconds)
        print(f"| {name} | {senders} | {blocks} | {median * 1e3:.0f} | {p95 * 1e3:.0f} |")


if __name__ == "__main__":
    main()

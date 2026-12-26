"""A client in another process calls the disposable hosted form, serving the glossary entries, and is answered.

The service is the hosted entry point (`python -m byoo_surface.mcp`) started in a child process from the
disposable form's own environment: the image's defaults, then `deploy/compose.yaml`'s, then
`deploy/disposable/compose.entries.yaml`'s with the three variables `up.sh --entries NAMES` sets (the names
installed, the first name as the entry, `<first name>-1` as the instance). Moved onto this machine, as the
deploy tests move it: the store is a fresh folder of this test, the port a free one on 127.0.0.1, the binding
file the one compose mounts, and the token hook the disposable operator's own (`hook_from`) over bearer values
written here. The client is this test's process: it holds a bearer value and the resource URL, shares no store
with the service and never opens one, and calls over HTTP on the loopback address, with the resource's own Host.

No container, no image, no provider and no network beyond 127.0.0.1: the container form of the same service is
`tests/surface/test_deploy.py`'s smoke test, run with the image and `--full` only.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import httpx
import pytest
import yaml
from byoo_surface.layer.registry import Registry
from byoo_surface.mcp import sdk
from byoo_surface.mcp import settings as config
from support import budgets
from test_deploy import digested, disposable_env, host_path

from byoo.process import RoleKind

ROOT = Path(__file__).resolve().parents[2]
DISPOSABLE = ROOT / "deploy" / "disposable"
ENTRIES_FORM = DISPOSABLE / "compose.entries.yaml"
KITS = ROOT / "tests" / "surface"

DOMAIN, PROCESS = "glossary", "agentic"
PAIRINGS = ("agentic-glossary", "heavy-glossary")
PERSONS, AGENT = ("ana", "bo"), "bot"
READY_BASE_SECONDS = 20.0


def entries_env(names: list[str]) -> dict[str, str]:
    """The disposable entries form's environment for `up.sh --entries names`, as the container gets it."""
    first = names[0]
    set_by_up = {
        config.INSTALLED_VARIABLE: ",".join(names),
        config.ENTRY_VARIABLE: first,
        config.INSTANCE_VARIABLE: f"{first}-1",
    }
    env = disposable_env()
    over = yaml.safe_load(ENTRIES_FORM.read_text())["services"]["surface"]["environment"]
    for variable, value in over.items():
        env[variable] = set_by_up[variable] if str(value).startswith("${") else str(value)
    return env


def served(
    tmp_path: Path,
    names: list[str],
    ready_path: str = sdk.READY_PATH,
    ready_base: float = READY_BASE_SECONDS,
    started=lambda child: None,
) -> tuple[subprocess.Popen, str, dict[str, str]]:
    """The service started in a child process, once its readiness route (`ready_path`) answers within the
    budget of `ready_base` seconds; its address and the bearer value of each test identity. `started` is given
    the child as soon as it is started."""
    env = entries_env(names)
    resource = env[config.RESOURCE_VARIABLE]
    bearers = {f"b-{who}": who for who in (*PERSONS, AGENT)}
    values = tmp_path / "bearers.json"
    values.write_text(json.dumps({"audience": resource, "bearers": digested(bearers)}))
    hooks = tmp_path / "hooks"
    hooks.mkdir()
    (hooks / "run_hook.py").write_text(
        "from pathlib import Path\n"
        "from byoo_disposable import hook_from\n"
        f"hook = hook_from(Path({str(values)!r}), Path({str(KITS)!r}))\n"
    )
    store = tmp_path / "store"
    assert not store.resolve().is_relative_to(ROOT), (
        store
    )  # the service's own store, apart from the repository
    port = sdk.free_port()
    env.update(
        {
            config.BINDINGS_VARIABLE: str(host_path(env[config.BINDINGS_VARIABLE])),
            config.STORE_VARIABLE: str(store),
            config.TOKEN_HOOK_VARIABLE: "run_hook:hook",
            "BYOO_SURFACE_HOST": "127.0.0.1",
            "BYOO_SURFACE_PORT": str(port),
            "PYTHONPATH": os.pathsep.join(map(str, (hooks, DISPOSABLE / "operator", KITS))),
            "PATH": os.environ.get("PATH", ""),
        }
    )
    log = (tmp_path / "service.log").open("w")
    child = subprocess.Popen(
        [sys.executable, "-m", "byoo_surface.mcp"],
        env=env,
        cwd=tmp_path,
        stdout=log,
        stderr=subprocess.STDOUT,
    )
    started(child)
    address = f"http://127.0.0.1:{port}"
    try:
        deadline = time.monotonic() + budgets.seconds(ready_base)
        while True:
            assert child.poll() is None, (tmp_path / "service.log").read_text()[-800:]
            try:
                if httpx.get(address + ready_path, timeout=2).status_code == 200:
                    break
            except httpx.TransportError:
                pass
            assert time.monotonic() < deadline, (tmp_path / "service.log").read_text()[-800:]
            time.sleep(0.2)
    except BaseException:
        stopped(child)
        raise
    return child, address, {who: value for value, who in bearers.items()}


def stopped(child: subprocess.Popen) -> None:
    """Stop the child and wait for it, so that no service outlives its test."""
    child.terminate()
    try:
        child.wait(timeout=30)
    except subprocess.TimeoutExpired:
        child.kill()
        child.wait(timeout=30)


def call(address: str, resource: str, bearer: str, name: str, arguments: dict) -> dict:
    """One tool call from this process, over HTTP, with the resource's own Host; its structured result."""
    body = {"jsonrpc": "2.0", "id": 1, "method": "tools/call"}
    body["params"] = {"name": name, "arguments": arguments}
    headers = {
        "Host": sdk.own_hosts(resource)[0],
        "Accept": "application/json, text/event-stream",
        "Authorization": f"Bearer {bearer}",
    }
    got = httpx.post(address + sdk.PATH, json=body, headers=headers, timeout=60)
    assert got.status_code == 200, (got.status_code, got.text[:800])
    return got.json()["result"]["structuredContent"]


@pytest.mark.parametrize("first", PAIRINGS)
def test_a_client_in_another_process_is_answered_by_the_hosted_glossary_form(tmp_path, first):
    names = [first, *(p for p in PAIRINGS if p != first), DOMAIN, PROCESS]
    resource = entries_env(names)[config.RESOURCE_VARIABLE]
    kinds = {
        r.name: r.kind for r in Registry.load([first]).lookup(first).installed.pairing.process.roles
    }
    child, address, bearers = served(tmp_path, names)
    try:
        for pairing in PAIRINGS:
            got = call(address, resource, bearers["ana"], "surface.describe", {"entry": pairing})
            assert got["outcome"] == "result" and got["value"]["entry"] == pairing, got
        unlisted = call(
            address, resource, bearers["ana"], "surface.describe", {"entry": "unlisted"}
        )
        assert unlisted["outcome"] != "result", unlisted
        for name in names:  # the refusal of a name not listed names every name the form lists
            assert name in json.dumps(unlisted), (name, unlisted)
        for who, bearer in bearers.items():
            got = call(address, resource, bearer, "surface.whoami", {})
            wanted = RoleKind.MACHINE if who == AGENT else RoleKind.PERSON
            assert got["outcome"] == "result", (who, got)
            assert kinds.get(got["value"]["role"]) is wanted, (who, got["value"], kinds)
            assert got["value"]["test"] is True, (who, got["value"])
    finally:
        stopped(child)


def test_a_service_that_never_gets_ready_is_stopped_and_reaped(tmp_path):
    names = [*PAIRINGS, DOMAIN, PROCESS]
    children: list[subprocess.Popen] = []
    with pytest.raises(AssertionError):
        served(tmp_path, names, ready_path="/never-ready", ready_base=1.0, started=children.append)
    (child,) = children
    assert child.returncode is not None, child.pid  # stopped and waited for
    with pytest.raises(ProcessLookupError):  # the platform knows no such process any more
        os.kill(child.pid, 0)

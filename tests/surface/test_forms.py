"""R-18 (F-14, UC-4): hosted first, local optional; one scenario in both forms gives equal outcomes.

The scenario is a short working session on the synthetic pairing: a start, landings by a person, a machine
role's refused act, a trial left while another landing moves the state (so its landing is refused as the
base's `STATE_CHANGED`), an undeclared stage, an attachment left out, an identity named in the arguments, an
undeclared operation, a snapshot, and the generic reads (findings, outstanding trials, trajectory, state).

- **Local form**: the command line in local mode, one invocation per step (each a new surface and a new store
  object over one git store root), the actor given with `--actor`, bound by the operator's binding file under
  the issuer `local`.
- **Hosted form**: the MCP adapter's hosted app served over streamable HTTP on a local port, over its own git
  store; each step is a new client session presenting its identity's bearer token, verified by the test token
  hook (no provider, no account, no network beyond the machine). The service binds each identity.

The outcomes are equal step by step: the same results and the same refusals, field for field, once time and
identity values are set aside (times, versions, which are commit ids, and trial handles). The command line's
exit status agrees with the outcome. A client in a separate operating-system process (the command line in
remote mode) reads the same state the in-process client reads.

No test of hosted behaviour reads the store through the file system: hosted outcomes come only from the
service's answers. A check over every surface test function that uses the hosted form keeps it so.
"""

from __future__ import annotations

import ast
import io
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest
from byoo_surface.cli import main as cli_main
from byoo_surface.layer.identity import Bindings
from byoo_surface.layer.registry import Registry
from byoo_surface.layer.session import Surface
from byoo_surface.mcp import sdk
from byoo_surface.mcp.identity import TOKEN_VARIABLE
from byoo_surface.mcp.server import Service, hosted_app
from byoo_surface.stores.git import GitStore
from surface_kit import CRATES, ISSUER, ROLES, ROOT, bindings_for, crate
from test_mcp_paths import hook_for

INSTANCE = "crates-forms"
LAST = "<the last trial>"
SUBJECTS = ("ana", "bo", "bot")

# Each step: (who, operation, arguments). `LAST` stands for the handle of the last trial the form made.
SCENARIO: list[tuple[str, str, dict]] = [
    ("ana", "surface.start", {"entry": "crates", "justification": "first", "seed": "two"}),
    ("ana", "act.pack", {"mode": "land", "params": {"name": "c3", "crate": crate()}}),
    ("bot", "act.unpack", {"mode": "land", "params": {"record": "c1"}}),
    ("bot", "act.pack", {"mode": "trial", "params": {"name": "c4", "crate": crate()}}),
    ("bo", "act.pack", {"mode": "land", "params": {"name": "c5", "crate": crate()}}),
    ("ana", "act.pack", {"mode": "land", "trial": LAST}),
    ("ana", "act.move", {"mode": "land", "params": {"to": "nowhere-declared"}}),
    ("ana", "act.excuse", {"mode": "land", "params": {"record": "c2"}}),
    ("bot", "act.pack", {"mode": "land", "params": {"name": "c6", "crate": crate()}, "actor": "ana"}),
    ("ana", "act.not-declared", {"mode": "land"}),
    ("bo", "surface.snapshot", {"name": "first", "justification": "a point to come back to"}),
    ("bot", "surface.findings", {}),
    ("bot", "surface.outstanding", {}),
    ("ana", "surface.trajectory", {}),
    ("bo", "surface.state", {}),
]  # fmt: skip

COMMIT = re.compile(r"\b[0-9a-f]{12,40}\b")  # a commit id, whole or abbreviated
SET_ASIDE = {"at": "<time>"}  # versions and handles are set aside wherever they appear, below


def set_aside(outcome, handles: set[str]):
    """`outcome` with time and identity values set aside: times (by their key), and versions (commit ids,
    whole or abbreviated) and trial handles in any text, a field's value or a message."""
    if isinstance(outcome, dict):
        return {
            k: (SET_ASIDE[k] if k in SET_ASIDE and v is not None else set_aside(v, handles))
            for k, v in outcome.items()
        }
    if isinstance(outcome, list):
        return [set_aside(v, handles) for v in outcome]
    if isinstance(outcome, str):
        text = COMMIT.sub("<version>", outcome)
        for h in handles:
            text = text.replace(h, "<handle>")
        return text
    return outcome


def _with_handle(arguments: dict, handle: str | None) -> dict:
    return {k: (handle if v == LAST else v) for k, v in arguments.items()}


def _handle_of(outcome: dict) -> str | None:
    value = outcome.get("value")
    return value.get("handle") if isinstance(value, dict) else None


# ---- the local form: the command line, one process-like invocation per step ----------------------------


def local_form(root: Path) -> tuple[list[dict], list[int], set[str]]:
    """The scenario through the command line in local mode over a git store under `root`."""
    bindings = root / "bindings.json"
    rows = [
        {"instance": INSTANCE, "subject": s, "actor": s.capitalize(), "role": r}
        for s, r in zip(SUBJECTS, ROLES["crates"], strict=True)
    ]
    bindings.write_text(json.dumps({"bindings": rows}))
    head = ["--installed", "surface_kit:CRATES", "--bindings", str(bindings)]
    head += ["--store", str(root / "store"), "--instance", INSTANCE]
    outcomes, statuses, handles, last = [], [], set(), None
    for who, name, arguments in SCENARIO:
        group, _, operation = name.partition(".")
        argv = ["act", operation] if group == "act" else [operation]
        given = json.dumps(_with_handle(arguments, last))
        out = io.StringIO()
        status = cli_main.main(
            [*head, "--actor", who, *argv, "--arguments-json", given, "--json"],
            environ={},
            open_store=GitStore,
            out=out,
        )
        got = json.loads(out.getvalue())
        outcomes.append(got)
        statuses.append(status)
        if _handle_of(got):
            last = _handle_of(got)
            handles.add(last)
    return outcomes, statuses, handles


# ---- the hosted form: the MCP service over HTTP on a local port, one client session per step -----------


class HostedForm:
    """The hosted service over its own git store under `root`, served for a `with` block."""

    def __init__(self, root: Path):
        port = sdk.free_port()
        self.url = f"http://127.0.0.1:{port}{sdk.PATH}"
        s = Surface(
            Registry([CRATES]), GitStore(root / "store"), Bindings(bindings_for("crates", INSTANCE))
        )
        app = hosted_app(Service(s, INSTANCE, "crates"), hook_for(self.url), self.url, ISSUER)
        self._served = sdk.background_http(app, port)

    def __enter__(self):
        self._served.__enter__()
        return self

    def __exit__(self, *exc):
        return self._served.__exit__(*exc)

    def call(self, who: str, name: str, arguments: dict) -> dict:
        return sdk.client(self.url, f"t-{who}").call(name, arguments)

    def run(self) -> tuple[list[dict], set[str]]:
        outcomes, handles, last = [], set(), None
        for who, name, arguments in SCENARIO:
            got = self.call(who, name, _with_handle(arguments, last))
            outcomes.append(got)
            if _handle_of(got):
                last = _handle_of(got)
                handles.add(last)
        return outcomes, handles


# ---- R-18 ------------------------------------------------------------------------------------------------


@pytest.fixture(scope="module")
def both(tmp_path_factory):
    local, statuses, local_handles = local_form(tmp_path_factory.mktemp("local"))
    with HostedForm(tmp_path_factory.mktemp("hosted")) as hosted_form:
        hosted, hosted_handles = hosted_form.run()
    return local, statuses, hosted, local_handles | hosted_handles


def test_R18_the_scenario_reaches_results_refusals_and_surface_errors(both):
    local, _, hosted, _ = both
    kinds = [o["outcome"] for o in hosted]
    assert {"result", "refused", "error"} <= set(kinds), kinds
    refused = {o["kind"] for o in hosted if o["outcome"] == "refused"}
    assert {"not-permitted", "state-changed"} <= refused, refused
    assert len(local) == len(hosted) == len(SCENARIO)


def test_R18_one_scenario_in_both_forms_gives_equal_results_and_refusals(both):
    local, _, hosted, handles = both
    for step, (here, there) in enumerate(zip(local, hosted, strict=True)):
        assert set_aside(here, handles) == set_aside(there, handles), SCENARIO[step]


def test_R18_the_command_line_s_exit_status_agrees_with_each_outcome(both):
    local, statuses, _, _ = both
    expected = {
        "result": cli_main.EXIT_RESULT,
        "refused": cli_main.EXIT_REFUSED,
        "error": cli_main.EXIT_ERROR,
    }
    assert statuses == [expected[o["outcome"]] for o in local]


def test_R18_setting_aside_keeps_every_other_difference():
    one = {"outcome": "result", "value": {"at": "t1", "version": "a" * 40, "records": {"c1": 1}}}
    two = {"outcome": "result", "value": {"at": "t2", "version": "b" * 40, "records": {"c1": 2}}}
    assert set_aside(one, set())["value"]["at"] == set_aside(two, set())["value"]["at"]
    assert set_aside(one, set()) != set_aside(two, set())
    assert set_aside({"found": f"at {'c' * 40} ({'d' * 12}), trial h-1"}, {"h-1"}) == {
        "found": "at <version> (<version>), trial <handle>"
    }


def test_R18_a_client_in_another_process_reads_what_the_in_process_client_reads(tmp_path):
    with HostedForm(tmp_path) as hosted_form:
        start = SCENARIO[0]
        hosted_form.call(*start)
        here = hosted_form.call("bo", "surface.state", {})
        env = {k: v for k, v in os.environ.items() if k != TOKEN_VARIABLE}
        env[TOKEN_VARIABLE] = "t-bo"
        done = subprocess.run(
            [sys.executable, "-m", "byoo_surface.cli", "--service", hosted_form.url, "state"]
            + ["--json"],
            capture_output=True,
            text=True,
            env=env,
            cwd=str(ROOT),
            timeout=120,
            check=False,
        )
    assert done.returncode == cli_main.EXIT_RESULT, done.stdout + done.stderr
    assert json.loads(done.stdout) == here


# ---- no hosted test reads the store through the file system ---------------------------------------------

HOSTED_NAMES = {"Hosted", "HostedForm", "hosted_app", "background_http", "http_client"}
FILE_READS = {"read_text", "read_bytes", "iterdir", "glob", "rglob", "listdir", "scandir", "walk"}


def _uses_hosted(fn: ast.AST) -> bool:
    for node in ast.walk(fn):
        if isinstance(node, ast.Name) and node.id in HOSTED_NAMES:
            return True
        if isinstance(node, ast.Attribute) and node.attr in HOSTED_NAMES:
            return True
        if (
            isinstance(node, ast.Attribute)
            and node.attr == "client"
            and isinstance(node.value, ast.Name)
            and node.value.id == "sdk"
        ):
            return True
    return False


STORES = {"GitStore", "MemoryStore"}


def _is_store(node: ast.AST) -> bool:
    """A store object: a store built in place (`GitStore(...)`), or a name or attribute called `store`."""
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        return node.func.id in STORES
    if isinstance(node, ast.Name):
        return node.id == "store" or node.id.endswith("_store")
    if isinstance(node, ast.Attribute):
        return node.attr == "store" or node.attr.endswith("_store")
    return False


def store_reads(source: str) -> list[str]:
    """In each function or class of `source` that uses the hosted form: every read of the file system or a
    store path (an `open`, a path read or listing, a git command, a `.git` or `refs/` path, a store's root),
    and every call of a store's own methods (`GitStore(...).history(...)`, `s.store.open(...)`)."""
    found = []
    tree = ast.parse(source)
    scopes = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef | ast.ClassDef)]
    for scope in scopes:
        if not _uses_hosted(scope):
            continue
        for node in ast.walk(scope):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                if node.func.id == "open":
                    found.append(f"{scope.name}: open(...)")
            elif isinstance(node, ast.Attribute) and node.attr in FILE_READS | {"root"}:
                found.append(f"{scope.name}: .{node.attr}")
            elif (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and _is_store(node.func.value)
            ):
                found.append(f"{scope.name}: a store's own .{node.func.attr}(...)")
            elif (
                isinstance(node, ast.Constant)
                and isinstance(node.value, str)
                and (".git" in node.value or "refs/" in node.value or node.value == "git")
            ):
                found.append(f"{scope.name}: {node.value!r}")
    return found


def test_R18_the_check_finds_a_hosted_test_that_reads_the_store():
    reading = (
        "def test_x(tmp_path):\n"
        "    with Hosted(s, i) as h:\n"
        "        h.calls('t', [])\n"
        "    (tmp_path / 'i.git' / 'refs/heads/state').read_text()\n"
    )
    assert store_reads(reading)
    assert store_reads("def f(r):\n    sdk.client(u)\n    return open(r)\n")
    assert not store_reads("def f(r):\n    return open(r)\n")  # not a hosted test
    assert store_reads("def f(p):\n    with Hosted(s, i):\n        GitStore(p).history('i')\n")
    assert store_reads("def f(s):\n    with Hosted(s, i):\n        s.store.state_at('i', 'v')\n")
    assert not store_reads(
        "def f(p):\n    with Hosted(Surface(r, GitStore(p), b), i):\n        pass\n"
    )


def test_R18_no_hosted_test_reads_the_store_through_the_file_system():
    checked = 0
    for path in sorted((ROOT / "tests" / "surface").glob("test_*.py")):
        source = path.read_text()
        assert not store_reads(source), (path.name, store_reads(source))
        checked += any(_uses_hosted(n) for n in ast.walk(ast.parse(source)))
    assert checked >= 2  # the MCP paths and this file, at least

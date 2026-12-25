"""The disposable hosted form serves a maker's own entry from a named folder (SC-5.1, SC-5.2: the instance hosted).

`deploy/disposable/up.sh --entry-folder DIR` serves the one entry whose declarations are in DIR, in the registry
entry's own form (a `pyproject.toml` declaring it in the entry-point group `byoo_surface.entries`, its module
beside it or under `src/`), as the instance `maker-1`, which the entries form's binding file does not bind (this
test binds it in its own copy). DIR is mounted read-only. A folder that is not such an entry is refused before anything starts, naming what is missing.

The script runs beside a stand-in `docker` that records its arguments and the variables it is given, so nothing
is started. The composed configuration is read with `docker compose config`, which starts nothing, where a
`docker` command exists. The call is made as `test_hosted_call.py` makes it: the hosted entry point in a child
process, from the form's own environment moved onto this machine, with the bindings from this test's own copy.
"""

from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx
import pytest
import yaml
from byoo_surface.mcp import sdk
from byoo_surface.mcp import settings as config
from support import budgets
from test_deploy import digested, disposable_env
from test_hosted_call import call, stopped

ROOT = Path(__file__).resolve().parents[2]
DISPOSABLE = ROOT / "deploy" / "disposable"
UP = DISPOSABLE / "up.sh"
FORMS = (
    ROOT / "deploy" / "compose.yaml",
    DISPOSABLE / "compose.entries.yaml",
    DISPOSABLE / "compose.maker.yaml",
)
KITS = ROOT / "tests" / "surface"
MOUNT = "/opt/byoo-surface/maker"
INSTANCE, NAME = "maker-1", "seed-swap"
ROLES = {"ana": "ethnographer", "bo": "ethnographer", "bot": "scribe"}  # the light process's
STAND_IN = (
    '#!/bin/sh\necho "$@" >> "$STAND_IN_LOG"\nenv | grep "^BYOO_" | sort >> "$STAND_IN_LOG"\n'
)
BASH = shutil.which("bash") or "bash"  # found on this PATH: a test may give up.sh a narrower one
GROUP = '[project.entry-points."byoo_surface.entries"]\n'


def maker_folder(tmp_path: Path, src: bool = True) -> Path:
    """A maker's entry in the registry entry's own form: the light process with a name of the maker's own."""
    folder = tmp_path / "maker"
    module = folder / ("src" if src else "") / "seed_swap"
    module.mkdir(parents=True)
    (module / "__init__.py").write_text(
        "import dataclasses\n\nfrom ant_entry.bundle import BUNDLE as LIGHT\n\n"
        f"BUNDLE = dataclasses.replace(LIGHT, name={NAME!r})\n"
    )
    project = (
        f'[project]\nname = "seed-swap"\nversion = "0.1.0"\n\n{GROUP}{NAME} = "seed_swap:BUNDLE"\n'
    )
    (folder / "pyproject.toml").write_text(project)
    return folder


def up(
    tmp_path: Path, *argv: str, path: str | None = None
) -> tuple[subprocess.CompletedProcess, str, dict[str, str]]:
    """A copy of up.sh run beside the stand-in `docker` (its folder put before `path`, default this PATH): the
    result, its compose call and the variables given."""
    script = tmp_path / "deploy" / "disposable" / "up.sh"
    script.parent.mkdir(parents=True, exist_ok=True)
    script.write_text(UP.read_text())
    docker = tmp_path / "bin" / "docker"
    docker.parent.mkdir(exist_ok=True)
    docker.write_text(STAND_IN)
    docker.chmod(0o755)
    log = tmp_path / "calls.log"
    with socket.socket() as listener:  # the published address, accepting connections
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        env = {
            "PATH": f"{docker.parent}{os.pathsep}{path or os.environ['PATH']}",
            "HOME": str(tmp_path),
            "STAND_IN_LOG": str(log),
            "BYOO_UP_ADDRESS": f"127.0.0.1:{listener.getsockname()[1]}",
            "BYOO_UP_WAIT_SECONDS": "10",
        }
        done = subprocess.run(
            [BASH, str(script), *argv],
            env=env,
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
    lines = log.read_text().splitlines() if log.exists() else []
    calls = [line for line in lines if "compose" in line]
    given = dict(line.split("=", 1) for line in lines if line.startswith("BYOO_") and "=" in line)
    return done, "\n".join(calls), given


@pytest.mark.parametrize(
    ("shape", "named"),
    [
        ("absent", "no such folder"),
        ("no project", "pyproject.toml"),
        ("no entry", "byoo_surface.entries"),
        ("two entries", "more than one entry"),
        ("no module", "seed_swap"),
        ("not toml", "pyproject.toml is not valid TOML"),
        ("no attribute", "seed_swap:BUNDLE"),
        ("module does not parse", "seed_swap"),
    ],
)
def test_up_refuses_a_folder_that_is_not_an_entry_before_anything_starts(tmp_path, shape, named):
    folder = tmp_path / "maker"
    if shape != "absent":
        folder = maker_folder(tmp_path)
    if shape == "two entries":
        (folder / "pyproject.toml").write_text(GROUP + 'a = "a:A"\nb = "b:B"\n')
    if shape == "no project":
        (folder / "pyproject.toml").unlink()
    if shape == "no entry":
        (folder / "pyproject.toml").write_text('[project]\nname = "seed-swap"\n')
    if shape == "no module":
        shutil.rmtree(folder / "src")
    if shape == "not toml":
        (folder / "pyproject.toml").write_text('[project\nname = "seed-swap"\n')
    if shape == "no attribute":
        (folder / "src" / "seed_swap" / "__init__.py").write_text("OTHER = 1\n")
    if shape == "module does not parse":
        (folder / "src" / "seed_swap" / "__init__.py").write_text("BUNDLE = (\n")
    done, calls, _ = up(tmp_path, "--entry-folder", str(folder))
    assert done.returncode == 2 and done.stdout == "", done
    assert done.stderr.startswith("up.sh: ") and named in done.stderr, done.stderr
    assert done.stderr.count("\n") == 1, done.stderr
    assert calls == "" and not (tmp_path / "deploy" / "disposable" / "run").exists()


@pytest.mark.parametrize(
    "where", ["disposable", "its parent", "a link to it", "the harness folder"]
)
def test_up_refuses_a_folder_whose_mount_would_show_the_harness_folder(tmp_path, where):
    """The harness's copy of the test bearers (deploy/disposable/harness/) is never mounted: a maker's folder
    that is it, holds it or lies inside it is refused in one line, symlinks resolved, before anything starts."""
    disposable = tmp_path / "deploy" / "disposable"
    entry = maker_folder(
        tmp_path
    )  # a valid entry, moved to where it would mount the harness folder
    place = {
        "disposable": disposable,
        "its parent": disposable.parent,
        "a link to it": disposable,
        "the harness folder": disposable / "harness",
    }[where]
    place.mkdir(parents=True, exist_ok=True)
    for item in entry.iterdir():
        shutil.move(str(item), str(place / item.name))
    folder = place
    if where == "a link to it":
        folder = tmp_path / "link"
        folder.symlink_to(disposable, target_is_directory=True)
    done, calls, _ = up(tmp_path, "--entry-folder", str(folder))
    assert done.returncode == 2 and done.stdout == "" and calls == "", done
    assert done.stderr.startswith("up.sh: --entry-folder") and "harness" in done.stderr, done.stderr
    assert done.stderr.count("\n") == 1, done.stderr
    assert not (disposable / "run").exists()


def test_up_refuses_a_folder_together_with_listed_entries(tmp_path):
    done, calls, _ = up(tmp_path, "--entries", "ant", "--entry-folder", str(maker_folder(tmp_path)))
    assert done.returncode == 2 and calls == "", done
    assert "give --entries or --entry-folder, not both" in done.stderr, done.stderr


@pytest.mark.parametrize("argv", [("--entry-folder", ""), ("--entry-folder=",)])
def test_up_refuses_an_empty_folder_name_rather_than_start_the_default_form(tmp_path, argv):
    done, calls, _ = up(tmp_path, *argv)
    assert done.returncode == 2 and done.stdout == "" and calls == "", done
    assert done.stderr.startswith("up.sh: --entry-folder") and done.stderr.count("\n") == 1, done


def old_python(tmp_path: Path) -> Path:
    """A folder holding a stand-in `python3` below 3.11 (no tomllib) and `dirname`."""
    tools = tmp_path / "old"
    tools.mkdir()
    old = tools / "python3"
    old.write_text(
        '#!/bin/sh\ncase "$*" in *tomllib*) echo "ModuleNotFoundError: tomllib" >&2; exit 1;; esac\n'
        f'exec "{sys.executable}" "$@"\n'
    )
    old.chmod(0o755)
    (tools / "dirname").symlink_to(shutil.which("dirname"))
    return tools


def test_an_old_python3_first_on_the_path_never_refuses_valid_toml(tmp_path):
    folder = maker_folder(tmp_path)
    project = folder / "pyproject.toml"  # single-quoted values and an inline table, valid TOML
    project.write_text(
        f"[project]\nname = 'seed-swap'\nurls = {{ home = 'x' }}\n\n{GROUP}{NAME} = 'seed_swap:BUNDLE'\n"
    )
    tools = old_python(tmp_path)
    (tools / "python3.12").symlink_to(sys.executable)  # a later interpreter, found after python3
    done, _, given = up(
        tmp_path, "--entry-folder", str(folder), path=f"{tools}{os.pathsep}{os.environ['PATH']}"
    )
    assert done.returncode == 0, done
    assert given[config.INSTALLED_VARIABLE] == "seed_swap:BUNDLE", given


def test_with_no_python_that_reads_toml_the_folder_is_refused_in_one_line(tmp_path):
    folder = maker_folder(tmp_path)
    done, calls, _ = up(tmp_path, "--entry-folder", str(folder), path=str(old_python(tmp_path)))
    assert done.returncode == 2 and calls == "", done
    assert "needs Python 3.11 or later" in done.stderr and done.stderr.count("\n") == 1, done


@pytest.mark.parametrize("src", [True, False], ids=["src", "flat"])
def test_up_serves_the_folder_s_one_entry_as_maker_1(tmp_path, src):
    folder = maker_folder(tmp_path, src=src)
    done, call, given = up(tmp_path, f"--entry-folder={folder}")
    assert done.returncode == 0, done
    files = [Path(f).name for f in call.split("--file ")[1:]]
    assert [f.split()[0] for f in files] == [f.name for f in FORMS], call
    assert given[config.INSTALLED_VARIABLE] == "seed_swap:BUNDLE", given
    assert given[config.ENTRY_VARIABLE] == NAME and given[config.INSTANCE_VARIABLE] == INSTANCE, (
        given
    )
    assert f"instance {INSTANCE} runs {NAME}" in done.stdout, done.stdout
    assert "--entry-folder" in up(tmp_path / "help", "--help")[0].stdout


def composed(given: dict[str, str]) -> dict:
    """The service's configuration as compose composes it from the maker form's files: nothing is started."""
    files = [arg for f in FORMS for arg in ("--file", str(f))]
    command = ["docker", "compose", "--project-name", "byoo-surface-disposable", *files, "config"]
    done = subprocess.run(
        [*command, "--format", "json"],
        env={**os.environ, **given},
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)["services"]["surface"]


@pytest.mark.skipif(
    shutil.which("docker") is None, reason="no docker command to compose the configuration"
)
def test_the_composed_service_mounts_the_folder_read_only_and_runs_maker_1(tmp_path):
    folder = maker_folder(tmp_path)
    _, _, given = up(tmp_path, "--entry-folder", str(folder))
    service = composed(given)
    (mount,) = [v for v in service["volumes"] if v["target"] == MOUNT]
    assert mount["type"] == "bind" and Path(mount["source"]) == folder.resolve(), mount
    assert mount["read_only"] is True, mount
    env = service["environment"]
    assert (
        env[config.INSTANCE_VARIABLE] == INSTANCE
        and env[config.INSTALLED_VARIABLE] == "seed_swap:BUNDLE"
    )
    assert env["PYTHONPATH"] == f"{MOUNT}/src", env
    assert env[config.BINDINGS_VARIABLE].endswith("/bindings-entries.json"), env


def ready(address: str) -> bool:
    try:
        return httpx.get(address + sdk.READY_PATH, timeout=2).status_code == 200
    except httpx.TransportError:
        return False


def maker_env(given: dict[str, str], folder: Path) -> dict[str, str]:
    """The maker form's environment as the container gets it, the folder's mount moved onto this machine."""
    env = disposable_env()
    for form in FORMS[1:]:
        for variable, value in yaml.safe_load(form.read_text())["services"]["surface"][
            "environment"
        ].items():
            value = str(value)
            env[variable] = given[value[2:].split(":")[0]] if value.startswith("${") else value
    env["PYTHONPATH"] = env["PYTHONPATH"].replace(MOUNT, str(folder))
    return env


def test_a_client_in_another_process_is_answered_by_the_maker_s_instance(tmp_path):
    folder = maker_folder(tmp_path)
    done, _, given = up(tmp_path, "--entry-folder", str(folder))
    assert done.returncode == 0, done
    env = maker_env(given, folder)
    resource = env[config.RESOURCE_VARIABLE]
    run = tmp_path / "run"
    run.mkdir()
    bearers = {f"b-{who}": who for who in ROLES}
    held = {"audience": resource, "bearers": digested(bearers)}
    (run / "bearers.json").write_text(json.dumps(held))
    rows = [
        {
            "instance": INSTANCE,
            "subject": who,
            "actor": who.capitalize(),
            "role": role,
            "clients": [f"{who}-client"],
            "test": True,
        }
        for who, role in ROLES.items()
    ]
    (run / "bindings.json").write_text(json.dumps({"bindings": rows}))  # this test's own copy
    (run / "run_hook.py").write_text(
        "from pathlib import Path\nfrom byoo_disposable import hook_from\n"
        f"hook = hook_from(Path({str(run / 'bearers.json')!r}), Path({str(KITS)!r}))\n"
    )
    port = sdk.free_port()
    env.update(
        {
            config.BINDINGS_VARIABLE: str(run / "bindings.json"),
            config.STORE_VARIABLE: str(tmp_path / "store"),
            config.TOKEN_HOOK_VARIABLE: "run_hook:hook",
            "BYOO_SURFACE_HOST": "127.0.0.1",
            "BYOO_SURFACE_PORT": str(port),
            "PYTHONPATH": os.pathsep.join(
                (env["PYTHONPATH"], str(run), str(DISPOSABLE / "operator"), str(KITS))
            ),
            "PATH": os.environ.get("PATH", ""),
        }
    )
    log = tmp_path / "service.log"
    child = subprocess.Popen(
        [sys.executable, "-m", "byoo_surface.mcp"],
        env=env,
        cwd=tmp_path,
        stdout=log.open("w"),
        stderr=subprocess.STDOUT,
    )
    address = f"http://127.0.0.1:{port}"
    try:
        deadline = time.monotonic() + budgets.seconds(20.0)
        while not ready(address):
            assert child.poll() is None and time.monotonic() < deadline, log.read_text()[-800:]
            time.sleep(0.2)
        described = call(address, resource, "b-ana", "surface.describe", {"entry": NAME})
        assert described["outcome"] == "result" and described["value"]["entry"] == NAME, described
        for value, who in bearers.items():
            got = call(address, resource, value, "surface.whoami", {})
            assert got["outcome"] == "result" and got["value"]["role"] == ROLES[who], (who, got)
    finally:
        stopped(child)

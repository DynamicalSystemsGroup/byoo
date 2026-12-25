"""D-7 and R-21: the deployable service and the disposable environment in `deploy/`, checked with no container
runtime.

The definitions are read as data and held against the code they start:

- the service is configured by environment alone (design 12.1): the variables the container, compose and the
  hosted example (`deploy/hosted.env`) set are among those the surface's code reads (derived from the code,
  not copied) and are settings of the entry point (`byoo_surface.mcp.settings.OPTIONS`); each definition sets
  every setting the code calls required, and dropping any one stops the service; test identities are
  allowed in the disposable environment only, and the hosted example holds placeholders only;
- the health check fetches the readiness route, which answers the container's own Host: the hosted app is
  started in-process on a local port, for the proxy's resource name, and the path is fetched from it;
- the proxies pass the Host header on as it came, so the resource URL's own host is the one answered;
- the container runs as a non-root user, its base images are pinned by tag, and the store's persistent volume
  is the path the operator's surface keeps the store under;
- the proxy terminates TLS for placeholder hosts only (`.invalid`, `.test`), with no wildcard and no response
  buffering, in front of the service's own name and port;
- compose publishes ports on the local host only; no deploy file holds a secret; the disposable scripts stay
  on the local machine (no `sudo`, no piped installer, no image push, no cloud CLI, no pull, no build); every
  file is named in `deploy/README.md`;
- the disposable service, started from its own environment (its installed pairing and token hook in
  `deploy/disposable/operator/byoo_disposable.py`, its binding file beside it), serves the synthetic
  pairing over the git store, in-process, with every identity a marked test identity;
- the readiness record names only tests that exist, marks each of the chief engineer's steps as his act,
  names the entry point's variables and none of its options, and states the issuer's requirements with the
  code's own figures.

One smoke test brings the compose environment up on 127.0.0.1 and down again. It needs a running container
runtime and a locally built image, and runs only with `--full`.
"""

from __future__ import annotations

import ast
import hashlib
import importlib
import importlib.metadata
import json
import math
import os
import re
import shutil
import socket
import ssl
import subprocess
import sys
import threading
import time
import tomllib
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

import httpx
import pytest
import yaml  # in the workspace lock (scat-tools depends on it); used here to read compose.yaml
from byoo_surface.layer.identity import SYNTHETIC
from byoo_surface.mcp import __main__ as entry
from byoo_surface.mcp import oidc, operator, sdk
from byoo_surface.mcp import settings as config
from byoo_surface.mcp.identity import TOKEN_VARIABLE
from byoo_surface.mcp.lines import one_line
from byoo_surface.mcp.oidc import FETCH_DEADLINE, KEY_GRACE, KEY_SET_TTL, LEEWAY, REFETCH_GAP
from byoo_surface.mcp.server import Service, hosted_app
from support import budgets
from surface_kit import ANA, BO, BOT, ISSUER, PACKAGE, ROOT, bindings_for, started
from test_mcp_paths import hook_for

DEPLOY = ROOT / "deploy"
CONTAINERFILE = DEPLOY / "Containerfile"
COMPOSE = DEPLOY / "compose.yaml"
PROXY = DEPLOY / "proxy" / "Caddyfile"
DISPOSABLE_PROXY = DEPLOY / "disposable" / "Caddyfile"
OPERATOR = DEPLOY / "disposable" / "operator" / "byoo_disposable.py"
BINDING_FILE = DEPLOY / "disposable" / "operator" / "bindings.json"
HOSTED_ENV = DEPLOY / "hosted.env"
SCRIPTS = tuple(DEPLOY / "disposable" / f"{n}.sh" for n in ("up", "down", "reset"))
README = DEPLOY / "README.md"
RUNTIME = DEPLOY / "disposable" / "run"
READINESS = ROOT / "docs" / "surface" / "readiness.md"

SERVICE = "surface"
PROXY_SERVICE = "proxy"


# ---- reading the definitions ---------------------------------------------------------------------------


def instructions(path: Path = CONTAINERFILE) -> list[tuple[str, str]]:
    """The Containerfile's instructions, (KEYWORD, rest), continuation lines joined, comments dropped."""
    out: list[tuple[str, str]] = []
    pending = ""
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if not pending and (not line or line.startswith("#")):
            continue
        if line.endswith("\\"):
            pending += line[:-1] + " "
            continue
        whole = (pending + line).strip()
        pending = ""
        keyword, _, rest = whole.partition(" ")
        out.append((keyword.upper(), rest.strip()))
    return out


def compose() -> dict:
    return yaml.safe_load(COMPOSE.read_text())


def image_env() -> dict[str, str]:
    """The variables the Containerfile's ENV instructions set, with their values."""
    out: dict[str, str] = {}
    for keyword, rest in instructions():
        if keyword == "ENV":
            for name, value in re.findall(r'([A-Za-z_][A-Za-z0-9_]*)=("[^"]*"|\S*)', rest):
                out[name] = value.strip('"')
    return out


def compose_env() -> dict[str, str]:
    """The variables compose sets on the service, with their values."""
    env = compose()["services"][SERVICE].get("environment") or {}
    if isinstance(env, list):
        env = dict(e.split("=", 1) for e in env)
    return {str(k): str(v) for k, v in env.items()}


def env_file(path: Path) -> dict[str, str]:
    """A `NAME=value` file's settings, comments and blank lines left out."""
    assert path.is_file(), f"{path}: missing"
    out: dict[str, str] = {}
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if line and not line.startswith("#"):
            name, _, value = line.partition("=")
            out[name.strip()] = value.strip()
    return out


def digested(bearers: dict[str, str]) -> dict[str, str]:
    """The disposable form's bearer file holds each bearer's sha256 (hex), never the value itself."""
    return {hashlib.sha256(value.encode()).hexdigest(): who for value, who in bearers.items()}


def disposable_env() -> dict[str, str]:
    """The disposable service's environment: the image's defaults, then compose's."""
    return {**image_env(), **compose_env()}


def hosted_env() -> dict[str, str]:
    """The hosted service's environment as the example gives it: the image's defaults, then hosted.env."""
    return {**image_env(), **env_file(HOSTED_ENV)}


FILLED = ".byoo-operator.net"
"""What the tests put in place of the hosted example's `.invalid` placeholders: a name the code takes."""


def filled(env: dict[str, str]) -> dict[str, str]:
    """`env` with every placeholder name under `.example.invalid` replaced, as the operator replaces it."""
    return {k: v.replace(".example.invalid", FILLED) for k, v in env.items()}


def setting(variable: str) -> str:
    """The disposable environment's value of `variable`."""
    env = disposable_env()
    assert variable in env, f"the disposable environment does not set {variable}"
    return env[variable]


OPTION_VARIABLES = {o.variable for o in config.OPTIONS}
REQUIRED = {o.variable for o in config.OPTIONS if "required" in o.meaning}
"""The settings the code calls required (its own table's meanings), derived, not copied."""


def code_variables() -> set[str]:
    """Every environment variable the surface's code reads: a `*_VARIABLE` text constant, or a literal name
    given to `environ.get`, `os.getenv` or `environ[...]`."""
    found: set[str] = set()

    def is_environ(node: ast.AST) -> bool:
        return (isinstance(node, ast.Name) and node.id in ("environ", "os")) or (
            isinstance(node, ast.Attribute) and node.attr == "environ"
        )

    def text(node: ast.AST | None) -> str | None:
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            return node.value
        return None

    for path in sorted((PACKAGE / "src").rglob("*.py")):
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.Assign) and text(node.value) is not None:
                if any(
                    isinstance(t, ast.Name) and t.id.endswith("_VARIABLE") for t in node.targets
                ):
                    found.add(text(node.value))
            elif (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr in ("get", "getenv")
                and is_environ(node.func.value)
                and node.args
                and text(node.args[0]) is not None
            ):
                found.add(text(node.args[0]))
            elif (
                isinstance(node, ast.Subscript)
                and is_environ(node.value)
                and text(node.slice) is not None
            ):
                found.add(text(node.slice))
    return found


def deploy_variables() -> set[str]:
    """Every environment variable the container and compose definitions set or interpolate."""
    names: set[str] = set()
    for keyword, rest in instructions():
        if keyword in ("ENV", "ARG"):
            for part in re.findall(r"([A-Za-z_][A-Za-z0-9_]*)(?==|\s|$)", rest.split(" ", 1)[0]):
                names.add(part)
            if keyword == "ENV" and "=" in rest:
                names.update(re.findall(r"(?:^|\s)([A-Za-z_][A-Za-z0-9_]*)=", rest))
    text = COMPOSE.read_text()
    names.update(re.findall(r"\$\{?([A-Za-z_][A-Za-z0-9_]*)", text))
    names.update(env_file(HOSTED_ENV))
    for svc in compose()["services"].values():
        env = svc.get("environment") or {}
        if isinstance(env, list):
            names.update(e.split("=", 1)[0] for e in env)
        else:
            names.update(env)
        assert "env_file" not in svc, "an env_file sets variables this check cannot see"
    return names


def health_command() -> list[str]:
    """The container's health check: its exec-form command."""
    (rest,) = [r for k, r in instructions() if k == "HEALTHCHECK"]
    form = rest.split("CMD", 1)[1].strip()
    assert form.startswith("["), f"the health check is not exec form: {rest}"
    return json.loads(form)


def health_url() -> tuple[int, str]:
    """The port and path the container's health check fetches with the image's own environment."""
    code = health_command()[-1]
    found = re.search(r"(/[a-z]+)'", code)
    assert found, code
    return int(image_env()[config.PORT_VARIABLE]), found.group(1)


def run_health_check(environ: dict[str, str]) -> int:
    """The health check's exit status, run here with this Python and `environ` as the container's."""
    command = [sys.executable, *health_command()[1:]]
    done = subprocess.run(command, env=environ, capture_output=True, timeout=30, check=False)
    return done.returncode


def sites(path: Path) -> list[tuple[str, str]]:
    """A Caddyfile's top-level blocks: (head, body). The global options block has the head ''."""
    out, depth, head, body = [], 0, None, []
    for raw in path.read_text().splitlines():
        line = raw.split("#", 1)[0].rstrip() if not raw.strip().startswith("#") else ""
        if not line.strip():
            continue
        if depth == 0:
            assert line.strip().endswith("{"), f"a top-level line outside a block: {line!r}"
            head, body = line.strip()[:-1].strip(), []
        else:
            body.append(line.strip())
        depth += line.count("{") - line.count("}")
        if depth == 0:
            out.append((head, "\n".join(body[:-1])))
    assert depth == 0, f"unbalanced braces in {path}"
    return out


def site_hosts(path: Path) -> list[str]:
    hosts = []
    for head, _ in sites(path):
        for address in re.split(r"[\s,]+", head):
            if address:
                hosts.append(address)
    return hosts


def deploy_files() -> list[Path]:
    """Every file under deploy/, the runtime folder's throwaway values and caches excepted."""
    out = []
    for path in sorted(DEPLOY.rglob("*")):
        if not path.is_file() or "__pycache__" in path.parts:
            continue
        if RUNTIME in path.parents:
            continue
        out.append(path)
    return out


# ---- the service: variables, options, health check ------------------------------------------------------


def test_D7_the_definitions_exist():
    for path in (CONTAINERFILE, COMPOSE, PROXY, DISPOSABLE_PROXY, OPERATOR, README, *SCRIPTS):
        assert path.is_file(), path
    for path in (HOSTED_ENV, BINDING_FILE):
        assert path.is_file(), path


def test_D7_the_container_and_compose_set_only_variables_the_surface_reads():
    reads = code_variables()
    assert {
        "BYOO_SURFACE_ACTOR",
        "BYOO_SURFACE_TOKEN",
    } <= reads  # the derivation finds the adapter's
    assert deploy_variables() <= reads, deploy_variables() - reads


def test_D7_the_service_is_configured_by_its_environment_alone():
    # The hosted form is configured by environment (design 12.1): no command line replaces it, and the
    # image's own command is not one (a `--help` there would print and stop instead of serving).
    assert "command" not in compose()["services"][SERVICE]
    assert not [r for k, r in instructions() if k == "CMD"]
    s = config.settings([], disposable_env())
    assert s.http and s.resource and s.issuer and s.token_hook
    assert (
        s.host == "0.0.0.0"
    )  # inside the container; compose publishes only the proxy, on 127.0.0.1
    exposed = {int(r.split("/")[0]) for k, r in instructions() if k == "EXPOSE"}
    assert exposed == {s.port} and health_url()[0] == s.port
    assert config.settings([], filled(hosted_env())).port == s.port


def test_D7_every_variable_the_definitions_set_is_an_entry_point_setting():
    for name, env in (
        ("image", image_env()),
        ("compose", compose_env()),
        ("hosted", env_file(HOSTED_ENV)),
    ):
        assert env, name
        assert set(env) <= OPTION_VARIABLES, (name, set(env) - OPTION_VARIABLES)


def test_D7_each_definition_sets_every_setting_the_hosted_form_requires():
    assert REQUIRED >= {
        config.STORE_VARIABLE,
        config.BINDINGS_VARIABLE,
        config.INSTANCE_VARIABLE,
        config.RESOURCE_VARIABLE,
        config.ISSUER_VARIABLE,
    }  # the derivation finds the code's
    for name, env in (("disposable", disposable_env()), ("hosted", filled(hosted_env()))):
        s = config.settings([], env)
        assert s.http, name
        # The installed pairings, the store and the binding file are read (an operator's surface
        # reference would leave all three unread).
        assert config.INSTALLED_VARIABLE in env and config.SURFACE_VARIABLE not in env, name
        for variable in sorted(REQUIRED | {config.INSTALLED_VARIABLE}):
            assert env.get(variable), (name, variable)
            without = {k: v for k, v in env.items() if k != variable}
            with pytest.raises(config.SettingsError):
                config.settings([], without)


def test_D7_the_health_check_targets_an_endpoint_the_service_serves():
    # Served as the container serves it: the resource is the proxy's name, so the health check's own
    # Host (127.0.0.1:port) is not an allowed host; only the readiness route answers it.
    _, path = health_url()
    s, instance = started("crates")
    port = sdk.free_port()
    resource = setting(config.RESOURCE_VARIABLE)
    app = hosted_app(Service(s, instance), hook_for(resource), resource, ISSUER)
    with sdk.background_http(app, port) as base:
        got = httpx.get(f"{base}{path}", timeout=10)
        metadata = httpx.get(f"{base}/.well-known/oauth-protected-resource/mcp", timeout=10)
    assert got.status_code == 200 and got.content == b"", got
    assert metadata.status_code == 421  # why the health check cannot use the metadata route


def test_D7_the_health_check_fetches_the_readiness_route():
    assert health_url()[1] == sdk.READY_PATH
    for name, svc in compose()["services"].items():
        if name == SERVICE and "healthcheck" in svc:
            assert sdk.READY_PATH in " ".join(map(str, svc["healthcheck"]["test"])), svc


def test_D7_the_container_runs_as_a_non_root_user():
    users = [r for k, r in instructions() if k == "USER"]
    assert users, "no USER instruction: the container would run as root"
    who = users[-1].split(":")[0]
    assert who not in ("root", "0", ""), who
    if who.isdigit():
        assert int(who) >= 1000
    for name, svc in compose()["services"].items():
        assert str(svc.get("user", who)).split(":")[0] not in ("root", "0"), name
    assert compose()["services"][SERVICE].get("read_only") is True


def test_D7_the_base_images_are_pinned_by_tag():
    stages = set()
    images = []
    for keyword, rest in instructions():
        if keyword == "FROM":
            parts = [p for p in rest.split() if not p.startswith("--")]
            images.append(parts[0])
            if len(parts) >= 3 and parts[1].upper() == "AS":
                stages.add(parts[2])
    for name, svc in compose()["services"].items():
        if "build" not in svc:
            images.append(svc["image"])
    assert images
    for image in images:
        if image in stages:
            continue
        name, _, tag = image.split("@")[0].rpartition(":")
        assert name and "/" not in tag, f"{image}: no tag"
        assert tag != "latest" and re.search(r"\d+\.\d+", tag), f"{image}: not a version tag"


def test_D7_the_store_volume_is_the_persistent_path_the_operator_keeps_the_store_under():
    (volume,) = [r for k, r in instructions() if k == "VOLUME"]
    path = json.loads(volume)[0] if volume.startswith("[") else volume.split()[0]
    mounts = compose()["services"][SERVICE]["volumes"]
    named = [m for m in mounts if not str(m).startswith((".", "/"))]
    assert any(str(m).split(":")[1] == path for m in named), (path, mounts)
    for env in (disposable_env(), hosted_env()):
        store = Path(env[config.STORE_VARIABLE])
        assert Path(path) in store.parents, (path, store)


# ---- R-21: the local host only, no secret, the scripts stay local --------------------------------------


def test_R21_compose_publishes_ports_on_the_local_host_only():
    published = []
    for name, svc in compose()["services"].items():
        for port in svc.get("ports", []):
            text = port if isinstance(port, str) else port.get("host_ip", "") + ":"
            assert str(text).startswith("127.0.0.1:"), (name, port)
            published.append(name)
    assert published == [PROXY_SERVICE]  # the service itself is reached only through the proxy


def test_R21_the_proxy_terminates_tls_for_placeholder_hosts_only():
    upstream = f"{SERVICE}:{config.settings([], disposable_env()).port}"
    for path in (PROXY, DISPOSABLE_PROXY):
        hosts = site_hosts(path)
        assert hosts, path
        for host in hosts:
            assert "*" not in host, (path, host)
            assert not host.startswith("http://"), (path, host)  # TLS is terminated here
            name = urlparse(host if "://" in host else f"https://{host}").hostname or ""
            assert name.endswith((".invalid", ".test")), (path, host)
        bodies = [b for h, b in sites(path) if h]
        for body in bodies:
            assert f"reverse_proxy {upstream}" in body, (path, body)
            assert "flush_interval -1" in body, (path, body)
        text = path.read_text()
        assert "auto_https off" not in text and "http_port" not in text, path
    assert "tls internal" in DISPOSABLE_PROXY.read_text()
    assert "tls internal" not in PROXY.read_text()  # the hosted proxy obtains a real certificate


LONG = re.compile(r"[A-Za-z0-9+/_-]{32,}={0,2}")
SECRET_PATTERNS = (
    re.compile(r"\b[0-9a-fA-F]{32,}\b"),
    re.compile(r"(?i)\b(password|passwd|secret|token|api[_-]?key|bearer)\s*[=:]\s*\S"),
    re.compile(r"BEGIN [A-Z ]*PRIVATE KEY"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
)
SEGMENT = re.compile(r"[A-Za-z0-9]{20,}")


def entropy(text: str) -> float:
    """Shannon entropy of `text`, in bits per character."""
    counts = Counter(text)
    return -sum(n / len(text) * math.log2(n / len(text)) for n in counts.values())


def secrets_in(text: str) -> list[str]:
    """Long base64-like runs mixing digits, small and capital letters (a path or a word mixes none of
    them), long unbroken runs of letters and digits of high entropy, long hex runs, `password=`-style
    literals, cloud access key ids and private keys."""
    found = [
        m.group(0)
        for m in LONG.finditer(text)
        if all(re.search(c, m.group(0)) for c in (r"\d", r"[a-z]", r"[A-Z]"))
    ]
    found += [
        m.group(0)
        for m in SEGMENT.finditer(text)
        if re.search(r"\d", m.group(0))
        and re.search(r"[A-Za-z]", m.group(0))
        and entropy(m.group(0)) >= 3.5
    ]  # a long unbroken run of letters and digits that looks random; a path breaks at its separators
    return found + [m.group(0) for p in SECRET_PATTERNS for m in p.finditer(text)]


def test_R21_no_deploy_file_holds_a_secret():
    assert secrets_in("token=abc") and secrets_in("aB3" * 12) and secrets_in("f0" * 20)
    assert secrets_in(
        "k3j9x0q2m7v1z8w4p6r5t0y9u2i8o7a1s3"
    )  # 34 characters, small letters and digits
    assert secrets_in("AKIA" + "ABCDEFGHIJ234567")
    for plain in (
        "/.well-known/oauth-protected-resource/mcp",
        "cpython-3-12-12-macos-aarch64-none",
        "byoo-surface-disposable",
        "python:3.12.8-slim-bookworm",
    ):
        assert not secrets_in(plain), plain
    for path in deploy_files():
        assert not secrets_in(path.read_text()), (path, secrets_in(path.read_text()))


CLOUD = {"aws", "gcloud", "az", "fly", "flyctl", "doctl", "heroku", "railway", "hcloud", "kubectl"}
CLOUD |= {"terraform", "pulumi", "ssh", "scp", "rsync"}


def script_lines(path: Path) -> list[str]:
    return [line for line in path.read_text().splitlines() if not line.lstrip().startswith("#")]


def test_R21_the_disposable_scripts_stay_on_the_local_machine():
    for path in SCRIPTS:
        text = path.read_text()
        assert text.startswith("#!/usr/bin/env bash\n"), path
        assert "set -euo pipefail" in text, path
        for line in script_lines(path):
            words = set(re.split(r"[\s;|&()`$\"']+", line))
            assert "sudo" not in words, (path, line)
            assert not re.search(r"\b(curl|wget)\b.*\|\s*(ba|z)?sh\b", line), (path, line)
            assert "push" not in words, (path, line)
            assert not words & CLOUD, (path, line)
            assert not words & {"curl", "wget"}, (path, line)
            assert not re.search(
                r"\b(pull|build)\b", line.replace("--pull never", "").replace("--no-build", "")
            ), (path, line)
    up = (DEPLOY / "disposable" / "up.sh").read_text()
    assert "--pull never" in up and "--no-build" in up


def test_D7_every_deploy_file_is_named_in_the_readme():
    text = README.read_text()
    for path in deploy_files():
        assert f"| `{path.relative_to(DEPLOY)}` |" in text, f"{path}: no row in the README's table"


# ---- the disposable environment's operator references, in-process --------------------------------------


def test_D7_the_disposable_resource_agrees_across_compose_the_proxy_and_the_up_script():
    resource = urlparse(setting(config.RESOURCE_VARIABLE))
    up = (DEPLOY / "disposable" / "up.sh").read_text()
    assert f'resource="{setting(config.RESOURCE_VARIABLE)}"' in up
    assert resource.hostname in site_hosts(DISPOSABLE_PROXY)
    ports = compose()["services"][PROXY_SERVICE]["ports"]
    assert any(str(p).startswith(f"127.0.0.1:{resource.port}:") for p in ports), ports
    # the tests' issuer, whose identities the binding file binds
    assert setting(config.ISSUER_VARIABLE) == ISSUER


def host_path(container_path: str) -> Path:
    """The file on the developer's machine that compose mounts at `container_path` in the service."""
    for mount in compose()["services"][SERVICE]["volumes"]:
        source, target = str(mount).split(":")[:2]
        if source.startswith(".") and (container_path + "/").startswith(target.rstrip("/") + "/"):
            return (COMPOSE.parent / source / container_path[len(target) :].lstrip("/")).resolve()
    raise AssertionError(f"{container_path}: not under a bind mount of the service")


def disposable_settings(monkeypatch, store: Path, resource: str, **changed: str):
    """The disposable service's settings with its store and resource moved onto this machine."""
    env = disposable_env()
    env[config.BINDINGS_VARIABLE] = str(host_path(setting(config.BINDINGS_VARIABLE)))
    env[config.STORE_VARIABLE] = str(store)
    env[config.RESOURCE_VARIABLE] = resource
    env.update(changed)
    monkeypatch.syspath_prepend(str(OPERATOR.parent))
    return config.settings([], env)


def test_D7_the_disposable_operator_files_are_where_compose_mounts_them():
    assert host_path(setting(config.BINDINGS_VARIABLE)) == BINDING_FILE.resolve()
    workdir = compose()["services"][SERVICE]["working_dir"]
    for variable in (config.INSTALLED_VARIABLE, config.TOKEN_HOOK_VARIABLE):
        module = setting(variable).partition(":")[0]
        assert host_path(f"{workdir}/{module}.py") == OPERATOR.resolve(), variable


def test_D7_the_disposable_binding_file_binds_the_kit_s_identities_as_test_identities():
    instance = setting(config.INSTANCE_VARIABLE)
    bound = operator.read_bindings(str(BINDING_FILE), setting(config.ISSUER_VARIABLE))
    rows = json.loads(BINDING_FILE.read_text())["bindings"]
    assert len(rows) == 3 and all(r.get("test") is True for r in rows)
    for expected, claim in zip(bindings_for("crates", instance), (ANA, BO, BOT), strict=True):
        got = bound.bind(claim, instance)
        expected_actor = f"{SYNTHETIC}{expected.actor}"  # a test identity is recorded as such
        assert (got.actor, got.role, got.test) == (expected_actor, expected.role, True), claim


def test_D7_test_identities_are_allowed_in_the_disposable_environment_only():
    on = setting(config.TEST_IDENTITIES_VARIABLE)
    assert on.strip().lower() in config.ON
    assert config.settings([], disposable_env()).test_identities
    host = urlparse(setting(config.RESOURCE_VARIABLE)).hostname
    assert config.reserved_for_tests(host), host  # the code refuses test identities elsewhere
    for name, env in (("image", image_env()), ("hosted", env_file(HOSTED_ENV))):
        assert config.TEST_IDENTITIES_VARIABLE not in env, name
        assert config.TOKEN_HOOK_VARIABLE not in env, name  # hosted: the built-in verifier
    assert not config.settings([], filled(hosted_env())).test_identities


def test_D7_the_disposable_service_starts_from_its_environment_and_serves_marked_test_identities(
    tmp_path, monkeypatch
):
    port = sdk.free_port()
    resource = f"http://127.0.0.1:{port}/mcp"
    s = disposable_settings(monkeypatch, tmp_path / "store", resource)
    values = tmp_path / "bearers.json"
    bearers = digested({"b-1": "ana", "b-2": "bot"})
    values.write_text(json.dumps({"audience": resource, "bearers": bearers}))
    monkeypatch.delitem(sys.modules, "byoo_disposable", raising=False)
    monkeypatch.setattr(importlib.import_module("byoo_disposable"), "VALUES", values)
    hook = operator.token_hook(s)
    assert hook("b-unknown") is None
    assert hook("b-1").claim.marked and hook("b-1").audience == resource
    service = Service(operator.surface(s), s.instance, s.entry)
    app = hosted_app(service, hook, resource, s.issuer)
    with sdk.background_http(app, port):
        start = {"entry": s.entry, "justification": "first", "seed": "two"}
        got = sdk.client(resource, "b-1").call("surface.start", start)
        whoami = sdk.client(resource, "b-2").call("surface.whoami", {})
    assert got["outcome"] == "result", got
    assert got["value"]["entry"]["actor"].startswith(SYNTHETIC), got["value"]["entry"]
    assert whoami["value"]["role"] == "robot"
    # Without the setting the disposable service does not start at all (its issuer is a name reserved
    # for tests), and the guard refuses every marked token of its hook (the transport's 401).
    with pytest.raises(config.SettingsError, match=config.ISSUER_VARIABLE):
        disposable_settings(
            monkeypatch, tmp_path / "store", resource, **{config.TEST_IDENTITIES_VARIABLE: "0"}
        )
    assert operator.guarded(operator.named(s.token_hook), False)("b-1") is None


def test_D7_the_proxies_pass_the_host_header_on_as_it_came():
    # The service answers only its allowed hosts (unset: the resource URL's own host and port), so the
    # proxy must forward the Host the client sent, which Caddy's reverse_proxy does unless told otherwise.
    for path in (PROXY, DISPOSABLE_PROXY):
        for _, body in sites(path):
            for line in body.splitlines():
                words = line.split()
                if words and words[0] == "header_up":
                    assert words[1].lstrip("+-").lower() != "host", (path, line)
            assert "upstream_host" not in body, path
    disposable = urlparse(setting(config.RESOURCE_VARIABLE))
    ports = compose()["services"][PROXY_SERVICE]["ports"]
    assert any(str(p).startswith(f"127.0.0.1:{disposable.port}:") for p in ports), ports
    assert config.ALLOWED_HOSTS_VARIABLE not in disposable_env()
    assert sdk.own_hosts(disposable.geturl()) == [f"{disposable.hostname}:{disposable.port}"]
    assert disposable.hostname in site_hosts(DISPOSABLE_PROXY)
    hosted = hosted_env()
    name = urlparse(hosted[config.RESOURCE_VARIABLE])
    assert name.port is None and name.hostname in site_hosts(PROXY), (name, site_hosts(PROXY))
    allowed = config.settings([], filled(hosted)).allowed_hosts
    assert allowed is None or urlparse(filled(hosted)[config.RESOURCE_VARIABLE]).hostname in allowed


def test_D7_the_hosted_example_as_it_stands_refuses_to_start_naming_the_placeholder_host():
    # Every other setting is valid: the image's defaults and the example's own. Left as it stands, the
    # example stops the service with one line naming the variable and the host, one placeholder at a time.
    env = hosted_env()
    for variable in (config.RESOURCE_VARIABLE, config.ISSUER_VARIABLE):
        host = urlparse(env[variable]).hostname
        assert host and host.endswith(".invalid"), (variable, host)
        with pytest.raises(config.SettingsError) as refused:
            config.settings([], env)
        line = str(refused.value)
        assert variable in line and repr(host) in line and "\n" not in line, line
        env = {**env, variable: filled({variable: env[variable]})[variable]}
    assert config.settings([], env).http  # every placeholder replaced: it starts
    assert env == filled(hosted_env())


def test_D7_the_docs_say_the_hosted_example_refuses_to_start_until_its_placeholders_are_replaced():
    header = [line for line in HOSTED_ENV.read_text().splitlines() if line.startswith("#")]
    assert "refuses to start" in " ".join(header), "hosted.env says it refuses as it stands"
    (row,) = [
        line for line in README.read_text().splitlines() if line.startswith("| `hosted.env` |")
    ]
    assert "refuses to start" in row and "names the variable and the host" in row, row
    numbered = steps_of(READINESS.read_text())
    check = next(
        (i for i, line in enumerate(numbered) if "**His act.** Check the configuration" in line),
        None,
    )
    assert check is not None, "a step checks the configuration before the first deploy"
    line = numbered[check]
    assert "names the variable and the host" in line and ".invalid" in line, line
    assert "before the first deploy" in line and "after the first deploy" not in line, line
    assert config.RESOURCE_VARIABLE in line and config.ISSUER_VARIABLE in line, line
    first = next(i for i, line in enumerate(numbered) if "**His act.** First deploy" in line)
    assert check < first, (check, first)


def loopback_warning() -> str:
    """The reason the service's start gives for a loopback URL under a wider bind, read from the code."""
    env = {**filled(hosted_env()), config.ISSUER_VARIABLE: "http://127.0.0.1:9000"}
    s = config.settings([], env)
    assert not config.on_local_machine(s.host), s.host  # the image binds a wider address
    (warning,) = [w for w in operator.startup_lines(s, ["h"]) if w.startswith("WARNING:")]
    assert config.ISSUER_VARIABLE in warning, warning
    return warning.split(f"binds {s.host}: ", 1)[1]


def test_D7_the_hosted_form_refuses_unusable_hosts_and_warns_of_a_loopback_one():
    # Pinned through the settings parser on the hosted example with every placeholder replaced.
    good = filled(hosted_env())
    assert config.settings([], good).http
    refused = [f"https://{d}/mcp" for d in config.EXAMPLE_DOMAINS]
    refused += [f"https://sub.{config.EXAMPLE_DOMAINS[0]}/mcp"]
    refused += [f"https://surface{suffix}/mcp" for suffix in config.RESERVED_SUFFIXES]
    refused += [
        "https:///mcp",
        "https://surface.byoo-operator.net:99999/mcp",
        "https://a\x07b.net/mcp",
        "https://surface%2ebyoo-operator.net/mcp",  # a percent sign: an escaped character
        "https://[fe80::1%25eth0]/mcp",  # a percent sign: a zone id
        "https://a\u200cb.byoo-operator.net/mcp",  # a joiner IDNA2008 does not allow there
    ]
    for variable in (config.RESOURCE_VARIABLE, config.ISSUER_VARIABLE, config.JWKS_VARIABLE):
        for value in refused:
            with pytest.raises(config.SettingsError) as stopped:
                config.settings([], {**good, variable: value})
            line = str(stopped.value)
            assert variable in line and "\n" not in line, (variable, value, line)
    assert loopback_warning()


def test_D7_the_docs_state_the_startup_refusals_and_the_loopback_warning():
    reason = loopback_warning()
    readme = README.read_text().split("## What stops the service at start", 1)
    assert len(readme) == 2, "the README has the section"
    (bullet,) = [
        line
        for line in READINESS.read_text().splitlines()
        if line.startswith("- **What stops the service at start.**")
    ]
    for path, said_in in ((README, readme[1].split("\n## ", 1)[0]), (READINESS, bullet)):
        text = " ".join(said_in.split())
        for name in (*config.EXAMPLE_DOMAINS, *config.RESERVED_SUFFIXES):
            assert f"`{name}`" in text or f"`*{name}`" in text, (path, name)
        for said in (
            "with test identities off",
            "an empty host",
            "a port out of range",
            "a character that cannot be printed",
            "a host with a percent sign",
            "a host the service's URL parser refuses",
            "a non-ASCII host that is not a valid internationalised name",
            "under 1 KiB",
            "one line naming the variable and the host",
            config.JWKS_VARIABLE,
            "one warning line",
            reason,
        ):
            assert said in text, (path, said)
    header = " ".join(
        line.lstrip("# ") for line in HOSTED_ENV.read_text().splitlines() if line.startswith("#")
    )
    assert "refuses to start" in header and config.EXAMPLE_DOMAINS[0] in header, header
    numbered = steps_of(READINESS.read_text())
    (check,) = [line for line in numbered if "**His act.** Check the configuration" in line]
    for said in (config.EXAMPLE_DOMAINS[0], "loopback", "one warning line"):
        assert said in check, said


def test_D7_the_hosted_definitions_hold_placeholders_only():
    hosted = env_file(HOSTED_ENV)
    urls = [v for v in hosted.values() if "://" in v]
    assert urls
    for value in urls:
        assert (urlparse(value).hostname or "").endswith(".invalid"), value
    for path in (HOSTED_ENV, PROXY, CONTAINERFILE):
        text = path.read_text()
        for host in re.findall(r"(?:https?://|@)([A-Za-z0-9.-]+\.[A-Za-z]{2,})", text):
            assert host.endswith(".invalid") or host in ("ghcr.io",), (path, host)
        assert not secrets_in(text), path
    for name in site_hosts(PROXY):
        assert name.endswith(".invalid"), name
    image = image_env()
    assert set(image) <= {
        config.HTTP_VARIABLE,
        config.HOST_VARIABLE,
        config.PORT_VARIABLE,
        config.STORE_VARIABLE,
    }, image  # the image names no host, issuer, pairing or binding: those are the operator's


# ---- the readiness record --------------------------------------------------------------------------------


def test_D7_the_readiness_record_names_existing_tests_and_marks_his_acts():
    text = READINESS.read_text()
    defined = set()
    for path in (ROOT / "tests").rglob("test_*.py"):
        defined.update(re.findall(r"^def (test_\w+)", path.read_text(), re.MULTILINE))
    cited = set(re.findall(r"\b(test_[A-Za-z0-9_]+)\b", text)) - {
        p.stem for p in (ROOT / "tests").rglob("test_*.py")
    }
    assert cited and cited <= defined, cited - defined
    for heading in ("## Ready", "## Not yet", "## The chief engineer's steps"):
        assert heading in text, heading
    steps = text.split("## The chief engineer's steps", 1)[1].split("\n## ", 1)[0]
    numbered = [line for line in steps.splitlines() if re.match(r"^\d+\. ", line)]
    assert len(numbered) >= 10
    for line in numbered:
        assert "**His act.**" in line, line


# ---- the one smoke test: the compose environment on 127.0.0.1, with --full only ------------------------


def _runtime_ready() -> str | None:
    if os.environ.get("BYOO_FULL") != "1":
        return "brings a container environment up: runs with scripts/check.sh --full only"
    if shutil.which("docker") is None:
        return "no container runtime on this machine (docker not found)"
    if subprocess.run(["docker", "info"], capture_output=True, check=False).returncode != 0:
        return "the container runtime is not running (docker info fails)"
    image = compose()["services"][SERVICE]["image"]
    probe = ["docker", "image", "inspect", image]
    if subprocess.run(probe, capture_output=True, check=False).returncode != 0:
        return f"the image {image} is not built locally (build it once: see deploy/README.md)"
    return None


REMOVAL = "docker compose --project-name byoo-surface-disposable --file deploy/compose.yaml down --volumes"


def _existing_environment(env: dict[str, str] | None = None) -> str | None:
    """Why the smoke test must not start: containers or volumes of the disposable project already exist.

    The smoke test throws its environment away when it ends (`reset.sh` deletes the project's volumes), so it
    must never start over one it did not create, such as a developer's own store volume."""
    project = compose()["name"]
    label = f"label=com.docker.compose.project={project}"
    listings = (
        ("containers", ["docker", "ps", "-a", "-q", "--filter", label]),
        ("volumes", ["docker", "volume", "ls", "-q", "--filter", label]),
    )
    found = []
    for kind, command in listings:
        done = subprocess.run(command, capture_output=True, text=True, check=False, env=env)
        if done.returncode != 0 or done.stdout.strip():
            found.append(kind)
    if found:
        return (
            f"{' and '.join(found)} of the project {project} exist already (or cannot be listed): the "
            "smoke test never starts over, or removes, an environment it did not create. Remove it "
            f"yourself if you do not need it: {REMOVAL} (`deploy/disposable/reset.sh` does the same and "
            "removes the bearer values; `down.sh` keeps the volumes)"
        )
    return None


def _fetch_verified(port: int, host: str, path: str, root: Path) -> tuple[int, str, str]:
    """GET `path` from the proxy on 127.0.0.1:`port` as `host`, the certificate checked against `root`.
    The Host header carries the port, as a client of the resource URL sends it (the service answers only
    the resource URL's own host and port)."""
    context = ssl.create_default_context(cafile=str(root))
    with (
        socket.create_connection(("127.0.0.1", port), timeout=10) as raw,
        context.wrap_socket(raw, server_hostname=host) as tls,
    ):
        request = f"GET {path} HTTP/1.1\r\nHost: {host}:{port}\r\nConnection: close\r\n\r\n"
        tls.sendall(request.encode())
        reply = b""
        while chunk := tls.recv(65536):
            reply += chunk
    head, _, body = reply.decode().partition("\r\n\r\n")
    return int(head.split()[1]), head, body


@pytest.mark.skipif(_runtime_ready() is not None, reason=str(_runtime_ready()))
def test_D7_the_disposable_environment_comes_up_on_the_local_host_and_goes_away(tmp_path):
    # An environment of the project that exists makes this test FAIL, naming it and how to remove it (never
    # a skip: a gate does not pass by skipping its smoke test), before anything is brought up or removed.
    existing = _existing_environment()
    assert existing is None, existing
    resource = urlparse(setting(config.RESOURCE_VARIABLE))
    _, path = health_url()
    up, reset = SCRIPTS[0], SCRIPTS[2]
    root = tmp_path / "root.crt"
    local_root = f"{PROXY_SERVICE}:/data/caddy/pki/authorities/local/root.crt"
    try:
        subprocess.run(["bash", str(up)], check=True, capture_output=True, timeout=300)
        subprocess.run(
            ["docker", "compose", "--project-name", compose()["name"], "-f", str(COMPOSE)]
            + ["cp", local_root, str(root)],
            check=True,
            capture_output=True,
            timeout=60,
        )
        status, _, body = _fetch_verified(resource.port, resource.hostname, path, root)
        assert status == 200 and body == "", (status, body)
        status, head, _ = _fetch_verified(resource.port, resource.hostname, resource.path, root)
        assert status == 401 and "www-authenticate:" in head.lower(), head
        metadata = "/.well-known/oauth-protected-resource" + resource.path
        status, _, body = _fetch_verified(resource.port, resource.hostname, metadata, root)
        assert status == 200 and setting(config.RESOURCE_VARIABLE) in body, (status, body)
    finally:
        subprocess.run(["bash", str(reset)], check=False, capture_output=True, timeout=300)


def _call_through_the_proxy(
    port: int, host: str, root: Path, token: str, name: str, arguments: dict
):
    """One MCP tool call over the proxy on 127.0.0.1:`port` as `host`, the certificate checked against
    `root` (the service is stateless: a call needs no handshake). Returns the call's structured result."""
    context = ssl.create_default_context(cafile=str(root))
    body = {"jsonrpc": "2.0", "id": 1, "method": "tools/call"}
    body["params"] = {"name": name, "arguments": arguments}
    headers = {
        "Host": f"{host}:{port}",
        "Accept": "application/json, text/event-stream",
        "Authorization": f"Bearer {token}",
    }
    with httpx.Client(verify=context, timeout=30) as client:
        got = client.post(
            f"https://127.0.0.1:{port}/mcp",
            json=body,
            headers=headers,
            extensions={"sni_hostname": host},
        )
    assert got.status_code == 200, (got.status_code, got.text)
    return got.json()["result"]["structuredContent"]


@pytest.mark.skipif(_runtime_ready() is not None, reason=str(_runtime_ready()))
def test_D7_the_disposable_entries_form_serves_ant_and_scat_by_name_through_the_proxy(tmp_path):
    # As the smoke test above: an existing environment of the project fails this test, never skips it. It
    # needs the image built after the Containerfile installs the two entries (deploy/README.md).
    existing = _existing_environment()
    assert existing is None, existing
    resource = urlparse(setting(config.RESOURCE_VARIABLE))
    up, reset = SCRIPTS[0], SCRIPTS[2]
    root = tmp_path / "root.crt"
    local_root = f"{PROXY_SERVICE}:/data/caddy/pki/authorities/local/root.crt"
    try:
        done = subprocess.run(
            ["bash", str(up), "--entries", "ant,scat"],
            check=True,
            capture_output=True,
            text=True,
            timeout=300,
        )
        bearers = dict(re.findall(r"^(ana|bo|bot): (\S+)$", done.stdout, re.MULTILINE))
        assert set(bearers) == {"ana", "bo", "bot"}, done.stdout
        subprocess.run(
            ["docker", "compose", "--project-name", compose()["name"], "-f", str(COMPOSE)]
            + ["cp", local_root, str(root)],
            check=True,
            capture_output=True,
            timeout=60,
        )
        call = _call_through_the_proxy
        for name in ("ant", "scat"):
            got = call(
                resource.port,
                resource.hostname,
                root,
                bearers["ana"],
                "surface.describe",
                {"entry": name},
            )
            assert got["outcome"] == "result" and got["value"]["entry"] == name, got
        roles = {}
        for who in ("ana", "bo", "bot"):
            got = call(resource.port, resource.hostname, root, bearers[who], "surface.whoami", {})
            roles[who] = got["value"]["role"]
        assert roles == {"ana": "ethnographer", "bo": "ethnographer", "bot": "scribe"}, roles
    finally:
        subprocess.run(["bash", str(reset)], check=False, capture_output=True, timeout=300)


def test_D7_the_image_holds_no_operator_module_and_no_tests():
    copied = " ".join(r for k, r in instructions() if k in ("COPY", "ADD"))
    assert copied and "deploy" not in copied and "tests" not in copied, copied


# ---- the build context, the project name, the container's privileges, the scripts' deletions ----------

IGNORE = DEPLOY / "Containerfile.dockerignore"


def _pattern(rule: str) -> re.Pattern:
    out = ""
    i = 0
    while i < len(rule):
        if rule.startswith("**", i):
            out += ".*"
            i += 2
        elif rule[i] == "*":
            out += "[^/]*"
            i += 1
        elif rule[i] == "?":
            out += "[^/]"
            i += 1
        else:
            out += re.escape(rule[i])
            i += 1
    return re.compile(out)


def ignored(path: str, rules: list[str]) -> bool:
    """Whether the build context leaves `path` out: the last rule that matches it or a folder above it
    decides, `!` re-including (the rule form of a `.dockerignore`)."""
    parts = path.split("/")
    prefixes = ["/".join(parts[: i + 1]) for i in range(len(parts))]
    out = False
    for rule in rules:
        negated = rule.startswith("!")
        body = rule[1:] if negated else rule
        body = body.strip("/")
        if body.startswith("**/"):
            regexes = [_pattern(body), _pattern(body[3:])]
        else:
            regexes = [_pattern(body)]
        if any(r.fullmatch(p) for r in regexes for p in prefixes):
            out = not negated
    return out


def ignore_rules() -> list[str]:
    lines = [line.strip() for line in IGNORE.read_text().splitlines()]
    return [line for line in lines if line and not line.startswith("#")]


def tracked() -> list[str]:
    done = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True)
    return done.stdout.split()


def test_D7_the_build_context_leaves_out_tests_and_git_and_keeps_what_the_image_installs():
    rules = ignore_rules()
    for left_out in (
        ".git/HEAD",
        ".venv/bin/python",
        "tests/surface/test_deploy.py",
        "packages/scat-tools/tests/test_cli.py",
        "packages/byoo-surface/src/byoo_surface/__pycache__/x.cpython-312.pyc",
        "deploy/compose.yaml",
        "work-packages/INDEX.md",
        "docs/surface/design.md",
        "src/byoo/tests/test_x.py",
        "packages/byoo-surface/src/byoo_surface/tests/test_x.py",
    ):
        assert ignored(left_out, rules), left_out
    needed = ["pyproject.toml", "uv.lock", "LICENSE", "NOTICE"]
    for name in tracked():
        parts = name.split("/")
        if parts[0] == "src" or (parts[0] == "packages" and len(parts) > 2 and parts[2] == "src"):
            needed.append(name)
        if parts[0] == "packages" and parts[-1] == "pyproject.toml" and len(parts) == 3:
            needed.append(name)
            project = tomllib.loads((ROOT / name).read_text())
            readme = project.get("project", {}).get("readme")
            if isinstance(readme, str):
                needed.append(f"{parts[0]}/{parts[1]}/{readme}")
            hatch = project.get("tool", {}).get("hatch", {})
            extra = (
                hatch.get("build", {}).get("targets", {}).get("wheel", {}).get("force-include", {})
            )
            needed += [f"{parts[0]}/{parts[1]}/{f}" for f in extra]
    for name in needed:
        assert (ROOT / name).exists(), name
        assert not ignored(name, rules), name
    copied = " ".join(r for k, r in instructions() if k == "COPY" and "--from" not in r)
    sources = [w for w in copied.split() if not w.startswith("./")]
    assert set(sources) <= {
        "pyproject.toml",
        "uv.lock",
        "LICENSE",
        "NOTICE",
        "README.md",
        "src",
        "packages",
    }
    for name in tracked():
        if "tests" in name.split("/") or name.startswith(("deploy/", ".git")):
            assert ignored(name, rules), name


def test_D7_the_build_context_lets_in_only_the_data_files_a_wheel_takes_in():
    rules = ignore_rules()
    wanted = set()
    for project in (ROOT / "packages").glob("*/pyproject.toml"):
        meta = tomllib.loads(project.read_text())
        hatch = meta.get("tool", {}).get("hatch", {})
        extra = hatch.get("build", {}).get("targets", {}).get("wheel", {}).get("force-include", {})
        wanted |= {f"packages/{project.parent.name}/{f}" for f in extra}
        if isinstance(meta.get("project", {}).get("readme"), str):  # read when the project is built
            wanted.add(f"packages/{project.parent.name}/{meta['project']['readme']}")
    for name in tracked():
        parts = name.split("/")
        if parts[0] != "packages" or len(parts) < 3 or parts[2] in ("src", "pyproject.toml"):
            continue
        if not ignored(name, rules):
            assert name in wanted, f"{name}: in the build context, not taken in by any wheel"


def test_D7_the_build_context_rule_reader_reads_docker_s_rules():
    rules = ["*", "!src", "**/__pycache__", "**/tests"]
    assert ignored("README.md", rules) and not ignored("src/a.py", rules)
    assert ignored("src/__pycache__/a.pyc", rules) and ignored("src/x/tests/t.py", rules)


def compose_lines(path: Path) -> list[str]:
    return [line for line in script_lines(path) if "docker compose" in line]


def test_R21_every_script_names_the_disposable_project_so_it_touches_no_other():
    name = compose()["name"]
    for path in SCRIPTS:
        lines = compose_lines(path)
        assert lines, path
        for line in lines:
            assert f"--project-name {name}" in line, (path, line)


def test_R21_the_containers_hold_no_privilege_beyond_their_own():
    text = COMPOSE.read_text()
    assert "docker.sock" not in text
    for name, svc in compose()["services"].items():
        assert not svc.get("privileged"), name
        assert "cap_add" not in svc, name
        assert svc.get("network_mode") not in ("host",), name
        assert "pid" not in svc and "ipc" not in svc, name
        for mount in svc.get("volumes", []):
            assert "/var/run" not in str(mount), (name, mount)
    surface = compose()["services"][SERVICE]
    assert "ALL" in surface.get("cap_drop", [])
    assert "no-new-privileges:true" in surface.get("security_opt", [])


def test_R21_the_scripts_delete_only_named_files_quoted():
    for path in SCRIPTS:
        for line in script_lines(path):
            words = line.split()
            if "rm" not in words:
                continue
            flags = [w for w in words[words.index("rm") + 1 :] if w.startswith("-")]
            assert all("r" not in f.lower() for f in flags), (path, line)
            unquoted = re.sub(r'"[^"]*"', "", line)
            assert "$" not in unquoted and "*" not in unquoted, (path, line)


def test_D7_the_image_installs_git_and_the_workspace_from_the_lock_as_it_is():
    runs = [r for k, r in instructions() if k == "RUN"]
    installs = [r for r in runs if "apt-get install" in r]
    assert installs and all(re.search(r"\bgit\b", r) for r in installs), installs
    syncs = [r for r in runs if "uv sync" in r]
    assert syncs and all("--frozen" in r and "--no-dev" in r for r in syncs), syncs


def test_D7_the_readiness_steps_open_the_ports_before_the_certificate_is_obtained():
    text = READINESS.read_text()
    steps = text.split("## The chief engineer's steps", 1)[1].split("\n## ", 1)[0]
    numbered = [line for line in steps.splitlines() if re.match(r"^\d+\. ", line)]
    opened = next(i for i, line in enumerate(numbered) if "Open ports 80 and 443" in line)
    first = next(i for i, line in enumerate(numbered) if "**His act.** First deploy" in line)
    assert opened < first, (opened, first)


def need_row(text: str, need: str) -> list[str]:
    """The cells of the "Not yet" table's row for `need`."""
    (row,) = [line for line in text.splitlines() if line.startswith(f"| {need} |")]
    return [c.strip() for c in row.strip().strip("|").split("|")]


def test_D7_the_readiness_record_marks_the_needs_u13_met_with_their_evidence():
    text = READINESS.read_text()
    for need in ("N-1", "N-3", "N-4", "N-5", "N-9"):
        row = " | ".join(need_row(text, need))
        assert "*Met by U13.*" in row and "pending" not in row and "Not met" not in row, need
        assert re.search(r"`test_\w+`", row), f"{need}: no test named as evidence"
    assert "pending" not in text.split("## Not yet", 1)[1].split("\n## ", 1)[0]
    for note in ("**No SBOM", "**SIGTERM.**", "**Log level.**", "**File descriptors.**", "(NFS)"):
        assert note in text, note


def test_D7_the_readiness_record_s_one_writer_rule_is_what_it_blocks():
    cells = need_row(READINESS.read_text(), "N-8")
    assert len(cells) == 4, cells
    assert "volume" not in cells[2], cells[2]  # where it shows: code only
    assert "share one volume" in cells[3] and "(NFS)" in cells[3], cells[3]


def steps_of(text: str) -> list[str]:
    steps = text.split("## The chief engineer's steps", 1)[1].split("\n## ", 1)[0]
    return [line for line in steps.splitlines() if re.match(r"^\d+\. ", line)]


def test_D7_the_readiness_configuration_step_names_the_environment_variables():
    (configure,) = [
        line for line in steps_of(READINESS.read_text()) if "Set the configuration" in line
    ]
    for variable in sorted(REQUIRED | {config.INSTALLED_VARIABLE, config.HTTP_VARIABLE}):
        assert f"`{variable}" in configure, variable
    assert config.TEST_IDENTITIES_VARIABLE not in configure
    assert config.TOKEN_HOOK_VARIABLE not in configure  # the built-in verifier
    assert "deploy/hosted.env" in configure


def test_D7_the_docs_name_only_the_entry_point_s_variables_and_none_of_its_options():
    for path in (READINESS, README, CONTAINERFILE, COMPOSE, HOSTED_ENV):
        text = path.read_text()
        named = set(re.findall(r"\bBYOO_SURFACE_[A-Z_]+\b", text))
        assert named <= OPTION_VARIABLES | {TOKEN_VARIABLE}, (path, named - OPTION_VARIABLES)
        for o in config.OPTIONS:
            assert not re.search(rf"(?<![\w-]){re.escape(o.flag)}(?![\w-])", text), (path, o.flag)
        assert not WILDCARD_ALLOWED.search(text), path


WILDCARD_ALLOWED = re.compile(
    r"BYOO_SURFACE_ALLOWED_(?:HOSTS|ORIGINS)[\"'`]?\s*[=:]\s*[\"'`]?[^\s\"'`]*\*"
)
"""An allowed hosts or origins value with a wildcard, as a doc or definition would write it."""


def test_D7_the_wildcard_check_finds_a_wildcard_allowed_value():
    for written in (
        "BYOO_SURFACE_ALLOWED_HOSTS=*",
        "`BYOO_SURFACE_ALLOWED_HOSTS=surface.example.invalid:*`",
        'BYOO_SURFACE_ALLOWED_ORIGINS: "https://*.example.invalid"',
    ):
        assert WILDCARD_ALLOWED.search(written), written
    assert not WILDCARD_ALLOWED.search("BYOO_SURFACE_ALLOWED_HOSTS=surface.example.invalid:8443")


def allowed_examples(text: str, variable: str) -> list[str]:
    """The values a doc's examples give `variable` (`VARIABLE=value`), each split at its commas."""
    found = re.findall(rf"\b{variable}=([^\s`]+)", text)
    return [v for value in found for v in value.split(",") if v]


def test_D7_the_docs_tell_allowed_hosts_from_allowed_origins():
    # Hosts are what the proxy forwards in the Host header (a name and port, no scheme); origins are what
    # clients send in the Origin header (a scheme, a name and a port). Never "set both to the same".
    for path in (README, READINESS):
        text = path.read_text()
        assert "set both to exactly what" not in text and "sets both to exactly what" not in text, (
            path
        )
    text = README.read_text()
    hosts = allowed_examples(text, config.ALLOWED_HOSTS_VARIABLE)
    origins = allowed_examples(text, config.ALLOWED_ORIGINS_VARIABLE)
    assert hosts and origins, "the README gives an example of each"
    for host in hosts:
        assert "://" not in host and "/" not in host, host
    for origin in origins:
        parts = urlparse(origin)
        assert parts.scheme == "https" and parts.hostname and parts.path in ("", "/"), origin
    for host in hosts:
        assert any(urlparse(o).netloc == host for o in origins), (host, origins)


def test_D7_the_readiness_record_states_the_issuer_s_requirements_as_the_code_has_them():
    text = READINESS.read_text()
    assert "## Registering the issuer" in text
    section = text.split("## Registering the issuer", 1)[1].split("\n## ", 1)[0]
    for variable in (
        config.ISSUER_VARIABLE,
        config.RESOURCE_VARIABLE,
        config.JWKS_VARIABLE,
        config.KEY_GRACE_VARIABLE,
    ):
        assert f"`{variable}`" in section, variable
    for figure in (
        f"{LEEWAY} s",
        f"{KEY_GRACE} s",
        f"{KEY_SET_TTL} s",
        f"{config.KEY_GRACE_CAP} s",
        f"{config.KEY_GRACE_WARNING} s",
        f"at most once in any {REFETCH_GAP} s",
        f"is cut at {FETCH_DEADLINE} s",
    ):
        assert figure in section, figure
    assert "audience" in section and "clock" in section and "rotat" in section
    design = (ROOT / "docs" / "surface" / "design.md").read_text()
    reference = design.split("### 12.4 Environment reference", 1)[1].split("\n## ", 1)[0]
    quoted = [line[2:].strip() for line in section.splitlines() if line.startswith("> ")]
    assert quoted, "the trade-off is quoted from design 12.4, not written anew"
    for line in quoted:
        assert line.strip('*"') in reference, line


def test_D7_the_readiness_steps_verify_from_outside_before_the_service_is_announced():
    numbered = steps_of(READINESS.read_text())
    first = next(i for i, line in enumerate(numbered) if "**His act.** First deploy" in line)
    verify = next(
        i for i, line in enumerate(numbered) if "**His act.** Verify from outside" in line
    )
    line = numbered[verify]
    assert sdk.READY_PATH in line and "401" in line and "WWW-Authenticate" in line, line
    announce = next(i for i, line in enumerate(numbered) if "public exposure" in line)
    assert first < verify <= announce, (first, verify, announce)
    assert "Commission" not in "\n".join(numbered)  # the hook and operator module are in the code


# ---- the health check follows the port and address settings ------------------------------------------


def test_D7_the_health_check_reads_the_port_and_address_from_the_environment():
    # The image's port and bind address are settings: a container started with another port must not
    # report itself unhealthy for ever. The check is run here as the container runs it.
    assert health_command()[0].startswith("/opt/byoo-surface/app/.venv/")  # the image's own Python
    s, instance = started("crates")
    port = sdk.free_port()
    resource = setting(config.RESOURCE_VARIABLE)
    app = hosted_app(Service(s, instance), hook_for(resource), resource, ISSUER)
    base = {"PATH": os.environ.get("PATH", "")}
    with sdk.background_http(app, port):
        for host in ("0.0.0.0", "127.0.0.1"):
            env = {**base, config.PORT_VARIABLE: str(port), config.HOST_VARIABLE: host}
            assert run_health_check(env) == 0, host
        other = sdk.free_port()
        assert run_health_check({**base, config.PORT_VARIABLE: str(other)}) != 0


# ---- the reviewer's probes, committed as tests ------------------------------------------------------------

REAL_RESOURCE = "https://surface.byoo-operator.net/mcp"


def test_D7_probe_the_hosted_example_s_host_matrix():
    good = filled(hosted_env())
    refused = [
        "x.invalid", "x.example", "x.test", "a.localhost", "example.com", "www.example.com",
        "example.net", "example.org", "a.example.org", "x.example.invalid", "EXAMPLE.COM",
        "Surface.INVALID", "x.invalid.", "example.com.", "[fe80::1%25eth0]", "fe80::1%eth0",
        "a\u200cb.net", "ex%41mple.net", "a%2Eb.net", "x.net:99999", "x.net:abc",
        "\uff25\uff38\uff21\uff2d\uff30\uff2c\uff25.\uff23\uff2f\uff2d", "example\u3002com",
        "x.invalid\u3002", "a.b.localhost.",
    ]  # fmt: skip
    taken = ["x.net", "x.org", "bücher.net", "[2001:db8::1]", "192.0.2.1", "10.0.0.1", "127.0.0.1"]
    taken += ["localhost", "LOCALHOST", "[::1]"]
    for host in refused:
        with pytest.raises(config.SettingsError) as stopped:
            config.settings([], {**good, config.RESOURCE_VARIABLE: f"https://{host}/mcp"})
        assert config.RESOURCE_VARIABLE in str(stopped.value), host
    for host in taken:
        assert config.settings([], {**good, config.RESOURCE_VARIABLE: f"https://{host}/mcp"}), host
    for variable in (config.ISSUER_VARIABLE, config.JWKS_VARIABLE):
        for host in ("x.invalid", "example.org", "[fe80::1%25eth0]", "a\u200cb.net"):
            with pytest.raises(config.SettingsError, match=variable):
                config.settings([], {**good, variable: f"https://{host}/k"})
    for variable in (config.ALLOWED_HOSTS_VARIABLE, config.ALLOWED_ORIGINS_VARIABLE):
        for value in ("*", "*.byoo-operator.net", "a,*"):
            with pytest.raises(config.SettingsError, match=variable):
                config.settings([], {**good, variable: value})


def test_D7_probe_the_start_lines_warn_of_a_loopback_url_only_under_a_wide_bind():
    good = filled(hosted_env())

    def warnings(**changed: str) -> list[str]:
        s = config.settings([], {**good, **changed})
        return [w for w in operator.startup_lines(s, ["h"]) if w.startswith("WARNING:")]

    assert warnings() == []
    loop = {
        config.ISSUER_VARIABLE: "http://127.0.0.1:9000",
        config.RESOURCE_VARIABLE: "http://[::1]:8000/mcp",
        config.JWKS_VARIABLE: "http://LOCALHOST/k",
    }
    (warned,) = warnings(**loop)
    for variable in loop:
        assert variable in warned, variable
    assert warnings(**loop, **{config.HOST_VARIABLE: "127.0.0.1"}) == []
    for issuer in (
        "http://127.0.0.1:9",
        "http://LocalHost:9",
        "http://[::1]:9",
        "https://127.0.0.1",
    ):
        assert len(warnings(**{config.ISSUER_VARIABLE: issuer})) == 1, issuer
    for issuer in (
        "http://0.0.0.0:9",
        "http://[::]:9",
        "http://a.localhost:9",
        "http://localhost%2e:9",
    ):
        try:
            got = warnings(**{config.ISSUER_VARIABLE: issuer})
        except config.SettingsError:
            continue
        assert len(got) == 1, issuer  # never taken silently


def test_D7_probe_every_start_line_and_refusal_stays_under_a_kibibyte(capsys):
    good = filled(hosted_env())
    for changed in (
        {config.INSTANCE_VARIABLE: "\u00e9" * 5000},
        {config.INSTANCE_VARIABLE: "\U00010348" * 3000},
        {config.ALLOWED_HOSTS_VARIABLE: ",".join(f"h{i}.net" for i in range(3000))},
    ):
        s = config.settings([], {**good, **changed})
        for line in operator.startup_lines(s, list(s.allowed_hosts or ["h"])):
            assert len(one_line(line).encode()) < 1024
    for changed in (
        {config.RESOURCE_VARIABLE: "https://" + "\U0001f600" * 3000 + ".net/mcp"},
        {config.RESOURCE_VARIABLE: "https://" + "\u0645" * 3000 + ".invalid/mcp"},
        {config.RESOURCE_VARIABLE: "https://" + "\u0645" * 3000 + ".net:99999/mcp"},
    ):
        assert entry.main([], {**good, **changed}) == 2
        err = capsys.readouterr().err
        assert err.count("\n") == 1 and len(err.encode()) < 1024, err[:120]


def test_D7_probe_the_hosted_example_stops_the_entry_point_with_one_line(tmp_path, capsys):
    env = {**hosted_env(), config.STORE_VARIABLE: str(tmp_path / "store")}
    assert entry.main([], env) == 2
    err = capsys.readouterr().err
    host = urlparse(env[config.RESOURCE_VARIABLE]).hostname
    assert err.count("\n") == 1 and config.RESOURCE_VARIABLE in err and repr(host) in err, err
    assert not (tmp_path / "store").exists()  # a failed start makes nothing on disk


def test_D7_probe_the_kits_the_disposable_service_imports_need_no_test_tool():
    # The image installs no test tools; the mounted kits must import without them, and with only tests/surface
    # on the path (deploy/compose.yaml mounts that one folder as the kits): an environment of its own.
    code = (
        "import sys, surface_kit; "
        "print(sorted(m for m in sys.modules if m in ('pytest', 'yaml', 'httpx', 'hypothesis')))"
    )
    done = subprocess.run(
        [sys.executable, "-c", code],
        env={"PATH": os.environ.get("PATH", ""), "PYTHONPATH": str(ROOT / "tests" / "surface")},
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert done.returncode == 0 and done.stdout.strip() == "[]", done.stdout + done.stderr


# ---- every claim the docs make about the code, against the code -------------------------------------------

REFUSALS = {
    "an empty host": ("https:///mcp", "names no host"),
    "a port out of range": (
        "https://surface.byoo-operator.net:99999/mcp",
        "not a URL with a usable host and port",
    ),
    "port 0": ("https://surface.byoo-operator.net:0/mcp", "port 0"),
    "an empty port": ("https://surface.byoo-operator.net:/mcp", "port that is not a number"),
    "a host with a percent sign": ("https://a%2Eb.byoo-operator.net/mcp", "percent sign"),
    "a backslash": ("https://a\\b.byoo-operator.net/mcp", "backslash"),
    "a host that parser reads as neither a name nor an address": (
        "https://a'b.byoo-operator.net/mcp",
        "is not a host name, an address or an internationalised name",
    ),
    "a host the service's URL parser refuses": (
        "https://a\u200cb.byoo-operator.net/mcp",
        "URL parser refuses",
    ),
    "a character that cannot be printed": (
        "https://a\x07b.byoo-operator.net/mcp",
        "cannot be printed",
    ),
}
"""The refusals the docs list beside the placeholder names: for each, a value the code refuses and the
words of the code's own refusal line."""


def _flat(text: str) -> str:
    return " ".join(text.split())


def _listed_refusals(text: str) -> set[str]:
    """The refusals a doc lists in its sentence `... which has A, B, ... or Z, is refused at startup`."""
    found = re.search(r"which has (.+?), is refused at startup", _flat(text))
    assert found, "the doc lists the refusals"
    plain = re.sub(r"\s*\([^()]*\)", "", found.group(1))
    return {item.strip() for item in re.split(r", | or ", plain) if item.strip()}


def _url_host_raises() -> int:
    """How many distinct refusals the code's URL host check raises (read from its source)."""
    tree = ast.parse((PACKAGE / "src/byoo_surface/mcp/settings.py").read_text())
    (fn,) = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "_url_host"]
    return sum(isinstance(n, ast.Raise) for n in ast.walk(fn))


def test_D7_the_docs_list_exactly_the_refusals_the_code_makes():
    good = filled(hosted_env())
    messages = set()
    for phrase, (value, words) in REFUSALS.items():
        with pytest.raises(config.SettingsError) as stopped:
            config.settings([], {**good, config.RESOURCE_VARIABLE: value})
        messages.add(str(stopped.value))
        assert config.RESOURCE_VARIABLE in str(stopped.value), phrase
        assert words in str(stopped.value), (phrase, str(stopped.value))
    # Every refusal of the host check is listed (the joiner rule is one of the IDNA refusal's).
    assert len(messages) >= _url_host_raises() - 1, messages
    for path in (README, READINESS):
        assert _listed_refusals(path.read_text()) == set(REFUSALS), path


def _host_check_answers() -> tuple[int, int, int]:
    """The hosted app's answers to another Host, another Origin, and the readiness route under any Host."""
    s, instance = started("crates")
    port = sdk.free_port()
    resource = f"http://127.0.0.1:{port}/mcp"
    app = hosted_app(Service(s, instance), hook_for(resource), resource, ISSUER)
    with sdk.background_http(app, port) as base:
        host = httpx.get(f"{base}/mcp", headers={"Host": "elsewhere.net"}, timeout=10).status_code
        origin = httpx.get(
            f"{base}/mcp", headers={"Origin": "https://elsewhere.net"}, timeout=10
        ).status_code
        ready = httpx.get(f"{base}{sdk.READY_PATH}", headers={"Host": "x.net"}, timeout=10)
    return host, origin, ready.status_code


def test_D7_the_docs_state_the_host_check_s_answers_as_the_app_gives_them():
    # The app is served by a helper: a test that serves the hosted form reads no file (R-18's check).
    host, origin, ready = _host_check_answers()
    assert (host, origin, ready) == (421, 403, 200)
    readme = _flat(README.read_text())
    assert f"another Host gets {host}, another Origin {origin}" in readme
    assert f"`{sdk.READY_PATH}` is answered whatever the Host header" in readme
    (verify,) = [
        l for l in steps_of(READINESS.read_text()) if "**His act.** Verify from outside" in l
    ]
    assert f"another Host is refused ({host})" in verify, verify
    assert "answers 401 with a `WWW-Authenticate` header" in verify, verify


def test_D7_the_docs_state_the_definitions_values_as_the_files_have_them(tmp_path, capsys):
    image = image_env()
    disposable = compose_env()
    for path in (README, READINESS):
        text = path.read_text()
        for variable, value in re.findall(r"`(BYOO_SURFACE_[A-Z_]+)=([^`\s]+)`", text):
            if variable in image:
                assert value == image[variable], (path, variable, value)
            elif variable in disposable:
                assert value == disposable[variable], (path, variable, value)
    # The exit status of a refused start, as the entry point gives it.
    status = entry.main([], {**hosted_env(), config.STORE_VARIABLE: str(tmp_path / "s")})
    capsys.readouterr()
    for path in (README, READINESS):
        for said in re.findall(r"exit status (\d+)", path.read_text()):
            assert int(said) == status, (path, said)
    readme = _flat(README.read_text())
    uid = [r for k, r in instructions() if k == "USER"][-1].split(":")[0]
    assert f"(uid {uid}, not root)" in readme
    (published,) = compose()["services"][PROXY_SERVICE]["ports"]
    address = published.rsplit(":", 1)[0]
    assert f"published on `{address}` only" in readme, address
    assert "which only this file sets" in readme  # test identities: the compose row
    assert "host is the proxy's site name, on the default port" in readme
    readiness = _flat(READINESS.read_text())
    assert (
        f"`{config.TEST_IDENTITIES_VARIABLE}=1` is set in `deploy/compose.yaml` only" in readiness
    )


def test_D7_the_configuration_check_step_says_what_the_start_line_holds():
    good = filled(hosted_env())
    s = config.settings([], good)
    (line,) = operator.startup_lines(s, ["h"])
    head = line.split(" at ", 1)[0].rsplit(" ", 1)[0]  # the line's opening words, from the code
    warned = operator.startup_lines(
        config.settings([], {**good, config.ISSUER_VARIABLE: "http://127.0.0.1:9"}), ["h"]
    )
    prefix = warned[0].split(" ", 1)[0]
    (check,) = [
        l for l in steps_of(READINESS.read_text()) if "**His act.** Check the configuration" in l
    ]
    assert f"`{head}`" in check and f"no `{prefix}` line" in check, check
    for named in ("instance", "resource", "issuer", "hosts"):
        assert named in check.split(head, 1)[1], named
    assert "ready to deploy" not in check and "stop the container" in check, check


def test_D7_the_proxies_mention_the_host_only_in_their_proxying_directives():
    allowed = {"reverse_proxy", "tls", "flush_interval", "transport"}
    for path in (PROXY, DISPOSABLE_PROXY):
        for _, body in sites(path):
            for line in body.splitlines():
                plain = line.replace('"', "").replace("'", "").replace("`", "")
                words = plain.split()
                if words and "host" in plain.lower():
                    assert words[0] in allowed, (path, line)


def test_D7_no_url_in_the_definitions_carries_a_user_or_password():
    for name, env in (
        ("hosted", env_file(HOSTED_ENV)),
        ("compose", compose_env()),
        ("image", image_env()),
    ):
        for variable, value in env.items():
            if "://" in value:
                parts = urlparse(value)
                assert parts.username is None and parts.password is None, (name, variable)


def test_D7_the_health_check_reaches_a_wildcard_bind_on_the_loopback_address():
    # Which URL the check fetches for each bind address, read by running its code with a fetch that only
    # records the URL (no network).
    code = health_command()[-1]
    fake = (
        "import urllib.request as u\n"
        "class R:\n    status = 200\n"
        "def fetch(url, timeout):\n    print(url)\n    return R()\n"
        "u.urlopen = fetch\n"
    )
    expected = {
        "0.0.0.0": "http://127.0.0.1:9100/healthz",
        "::": "http://[::1]:9100/healthz",
        "10.1.2.3": "http://10.1.2.3:9100/healthz",
        "": "http://127.0.0.1:9100/healthz",
    }
    for bind, url in expected.items():
        env = {"PATH": os.environ.get("PATH", ""), config.PORT_VARIABLE: "9100"}
        if bind:
            env[config.HOST_VARIABLE] = bind
        done = subprocess.run(
            [sys.executable, "-c", fake + code],
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        assert done.returncode == 0 and done.stdout.strip() == url, (bind, done.stdout, done.stderr)
    default = subprocess.run(
        [sys.executable, "-c", fake + code],
        env={"PATH": os.environ.get("PATH", "")},
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert default.stdout.strip().endswith(f":{image_env()[config.PORT_VARIABLE]}{sdk.READY_PATH}")


# ---- the settings the start refuses beyond the URLs, and the allowed hosts' forms --------------------------

SETTING_REFUSALS = {
    "a control character": "a\x01b",
    "a lone surrogate": "a\ud800b",
    "a line or paragraph separator": "a\u2028b",
    "a bidirectional control": "a\u202eb",
}
"""What any setting may not hold, with a value of each."""


def test_D7_the_docs_state_the_settings_and_forms_the_start_refuses():
    good = filled(hosted_env())
    for value in SETTING_REFUSALS.values():
        with pytest.raises(config.SettingsError, match=config.INSTANCE_VARIABLE):
            config.settings([], {**good, config.INSTANCE_VARIABLE: value})
    for bind in ("[::1]", "a b", "host:80", "-x.net"):
        with pytest.raises(config.SettingsError, match=config.HOST_VARIABLE):
            config.settings([], {**good, config.HOST_VARIABLE: bind})
    for bind in ("a_b", "\u00e4.net", "surface"):  # a compose service name; a name in its IDNA form
        assert config.settings([], {**good, config.HOST_VARIABLE: bind}).host == bind
    for value in ("https://a.net", "a.net/", "a.net,a.net", "user@a.net", "a.net,"):
        with pytest.raises(config.SettingsError, match=config.ALLOWED_HOSTS_VARIABLE):
            config.settings([], {**good, config.ALLOWED_HOSTS_VARIABLE: value})
    for value in ("a.net", "ftp://a.net", "https://a.net/x", "https://u@a.net"):
        with pytest.raises(config.SettingsError, match=config.ALLOWED_ORIGINS_VARIABLE):
            config.settings([], {**good, config.ALLOWED_ORIGINS_VARIABLE: value})
    for path in (README, READINESS):
        text = _flat(path.read_text())
        for said in (
            *SETTING_REFUSALS,
            (
                "a bind address (`BYOO_SURFACE_HOST`) that is neither an IP address nor a host name in "
                "labels of letters, digits, hyphens and underscores (an internationalised name in its "
                "IDNA form)"
            ),
            BIND_ONCE,
            "`localhost`, a 127.0.0.0/8 address or `::1`, however it is spelt (`127.1` included)",
            "`name` or `name:port`",
            "`scheme://name[:port]`",
        ):
            assert said in text, (path, said)


def test_D7_the_readme_s_allowed_hosts_and_origins_examples_pass_the_code_s_checks():
    text = README.read_text()
    hosts = allowed_examples(text, config.ALLOWED_HOSTS_VARIABLE)
    origins = allowed_examples(text, config.ALLOWED_ORIGINS_VARIABLE)
    env = {
        **filled(hosted_env()),
        config.ALLOWED_HOSTS_VARIABLE: ",".join(hosts),
        config.ALLOWED_ORIGINS_VARIABLE: ",".join(origins),
    }
    s = config.settings([], env)
    assert s.allowed_hosts == tuple(hosts) and s.allowed_origins == tuple(origins)


def _start(environ: dict[str, str]) -> subprocess.CompletedProcess:
    """The entry point started as a program with `environ` (and this machine's PATH)."""
    return subprocess.run(
        [sys.executable, "-m", "byoo_surface.mcp"],
        env={
            "PATH": os.environ.get("PATH", ""),
            "PYTHONPATH": str(ROOT / "tests" / "surface"),
            **environ,
        },
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )


def test_D7_probe_a_taken_port_or_an_unresolvable_bind_stops_the_program_before_it_serves(tmp_path):
    env = {
        **filled(hosted_env()),
        config.INSTALLED_VARIABLE: "surface_kit:CRATES",
        config.BINDINGS_VARIABLE: str(BINDING_FILE),
        config.INSTANCE_VARIABLE: "crates-1",
        config.ENTRY_VARIABLE: "crates",
        config.STORE_VARIABLE: str(tmp_path / "store"),
        config.HOST_VARIABLE: "127.0.0.1",
    }
    with socket.socket() as held:
        held.bind(("127.0.0.1", 0))
        held.listen()
        done = _start({**env, config.PORT_VARIABLE: str(held.getsockname()[1])})
    assert done.returncode == 2 and config.PORT_VARIABLE in done.stderr, done.stderr
    assert done.stderr.count("\n") == 1 and "byoo-surface: instance" not in done.stderr
    done = _start({**env, config.HOST_VARIABLE: "no-such-host.invalid", config.PORT_VARIABLE: "0"})
    assert done.returncode == 2 and config.HOST_VARIABLE in done.stderr, done.stderr
    assert done.stderr.count("\n") == 1


def test_D7_the_loopback_spellings_the_docs_name_are_the_code_s():
    for url in ("http://127.1:9", "http://LOCALHOST.:9", "http://[::1]:9", "http://127.0.0.9:9"):
        assert oidc.loopback(oidc.url_host(url)), url
    assert not oidc.loopback(oidc.url_host("http://128.0.0.1:9"))


def _origin_answers(origins: list[str]) -> list[int]:
    """The hosted app's answers to requests carrying each Origin in turn."""
    s, instance = started("crates")
    port = sdk.free_port()
    resource = f"http://127.0.0.1:{port}/mcp"
    app = hosted_app(Service(s, instance), hook_for(resource), resource, ISSUER)
    own = f"http://127.0.0.1:{port}"
    with sdk.background_http(app, port) as base:
        return [
            httpx.get(f"{base}/mcp", headers={"Origin": o.format(own=own)}, timeout=10).status_code
            for o in origins
        ]


def test_D7_the_docs_state_which_origins_are_refused_whatever_they_name():
    held = ["{own}/x", "{own}?q=1", "{own}#f"]
    answers = _origin_answers(held)
    assert set(answers) == {403}, answers
    for path in (README, READINESS):
        text = _flat(path.read_text())
        assert (
            "an Origin holding a path, a query, a fragment, a user or an empty port is refused (403)"
            in text
        ), path


def _spelling_answers(resource: str, headers: list[dict[str, str]]) -> list[int]:
    """The hosted app for `resource` (served on a local port) answering requests with each header set."""
    s, instance = started("crates")
    port = sdk.free_port()
    app = hosted_app(Service(s, instance), hook_for(resource), resource, ISSUER)
    with sdk.background_http(app, port) as base:
        return [httpx.get(f"{base}/mcp", headers=h, timeout=10).status_code for h in headers]


def test_D7_the_docs_say_hosts_and_origins_are_compared_without_case_and_default_port():
    for resource, name, default in (
        ("https://surface.byoo-operator.net/mcp", "surface.byoo-operator.net", 443),
        ("http://localhost/mcp", "localhost", 80),
    ):
        scheme = resource.split(":", 1)[0]
        plain = {"Host": name, "Origin": f"{scheme}://{name}"}
        spelt = {
            "Host": f"{name.upper()}:{default}",
            "Origin": f"{scheme.upper()}://{name.upper()}:{default}",
        }
        other = {"Host": f"other.{name}"}
        answers = _spelling_answers(resource, [plain, spelt, other])
        assert answers == [401, 401, 421], (
            resource,
            answers,
        )  # no token: the same answer either way
    for path in (README, READINESS):
        text = _flat(path.read_text())
        assert (
            "hosts and origins are compared without case, and the scheme's default port is the same as "
            "none" in text
        ), path


NAME_LIMITS = (
    "each label 1 to 63 characters, at most 253 in all, no label empty or beginning or ending with a "
    "hyphen, a non-ASCII name taken in its IDNA form"
)
MAPPED_LOOPBACK = (
    "the IPv4-mapped form (`[::ffff:7f00:1]`, as the URL parser reads `[::ffff:127.0.0.1]`)"
)


def test_D7_the_docs_state_the_bind_name_limits_the_code_enforces():
    good = filled(hosted_env())
    longest = ".".join(["a" * 63] * 3) + "." + "a" * 61
    assert len(longest) == 253
    for taken in ("a" * 63 + ".net", longest, "\u00e4.net"):
        assert config.settings([], {**good, config.HOST_VARIABLE: taken}).host == taken
    for refused in ("a" * 64 + ".net", longest + "a", "-a", "a-", "a..b"):
        with pytest.raises(config.SettingsError, match=config.HOST_VARIABLE):
            config.settings([], {**good, config.HOST_VARIABLE: refused})
    for path in (README, READINESS):
        assert NAME_LIMITS in _flat(path.read_text()), path


def test_D7_the_docs_name_the_ipv4_mapped_loopback_form():
    for url in ("http://[::ffff:7f00:1]:9", "http://[::ffff:127.0.0.1]:9"):
        assert oidc.url_host(url) == "[::ffff:7f00:1]" and oidc.loopback(oidc.url_host(url)), url
    for path in (README, READINESS):
        assert MAPPED_LOOPBACK in _flat(path.read_text()), path


BIND_ONCE = (
    "the bind address and port are bound once exactly as the HTTP server binds them: a bind address that "
    "does not resolve, is not an address of this machine, or is one the server's sockets cannot take (an "
    "IPv4-mapped IPv6 address such as `::ffff:127.0.0.1`) is refused naming `BYOO_SURFACE_HOST`, and a "
    "port already taken or not the service's to take naming `BYOO_SURFACE_PORT`"
)
LOG_DETAIL_SAID = (
    (
        "`BYOO_SURFACE_LOG_DETAIL` takes `fixed` (the default) or `full`; any other value is refused at start "
        "naming the variable."
    ),
    (
        "`full` is refused at start unless both the resource and the bind address (`BYOO_SURFACE_HOST`) are "
        "on the local machine (loopback), and is announced by a `WARNING:` line at start."
    ),
    (
        "With `fixed` the service's own loggers write fixed messages and every other logger is written as its "
        "event name and exception class names, never a value a request carried."
    ),
)


def test_D7_the_docs_state_the_log_detail_setting_as_the_code_has_it():
    good = filled(hosted_env())
    assert config.settings([], good).log_detail == "fixed"
    with pytest.raises(config.SettingsError, match=config.LOG_DETAIL_VARIABLE):
        config.settings([], {**good, config.LOG_DETAIL_VARIABLE: "verbose"})
    with pytest.raises(config.SettingsError, match=config.LOG_DETAIL_VARIABLE):
        config.settings(
            [], {**good, config.LOG_DETAIL_VARIABLE: "full"}
        )  # a resource off the machine
    local = {
        **good,
        config.RESOURCE_VARIABLE: "http://127.0.0.1:8000/mcp",
        config.HOST_VARIABLE: "127.0.0.1",
        config.LOG_DETAIL_VARIABLE: "full",
    }
    for off_machine in (
        {config.HOST_VARIABLE: "0.0.0.0"},  # the resource on the machine, the bind address not
        {
            config.RESOURCE_VARIABLE: "https://svc.hosted.net/mcp"
        },  # the bind address on the machine, the resource not
    ):
        with pytest.raises(config.SettingsError, match=config.LOG_DETAIL_VARIABLE):
            config.settings([], {**local, **off_machine})
    warned = [
        w
        for w in operator.startup_lines(config.settings([], local), ["h"])
        if w.startswith("WARNING:")
    ]
    assert any(config.LOG_DETAIL_VARIABLE in w for w in warned), warned
    for name, env in (
        ("image", image_env()),
        ("compose", compose_env()),
        ("hosted", env_file(HOSTED_ENV)),
    ):
        assert config.LOG_DETAIL_VARIABLE not in env, (
            name
        )  # every definition keeps the default, `fixed`
    for path in (README, READINESS):
        text = _flat(path.read_text())
        for said in LOG_DETAIL_SAID:
            assert said in text, (path, said)
        assert "A hosted service leaves it unset." in text, path
    (configure,) = [
        line for line in steps_of(READINESS.read_text()) if "Set the configuration" in line
    ]
    assert f"`{config.LOG_DETAIL_VARIABLE}` stays unset (`fixed`)." in configure


def test_D7_probe_an_ipv4_mapped_bind_address_stops_the_program_naming_the_host(tmp_path):
    env = {
        **filled(hosted_env()),
        config.INSTALLED_VARIABLE: "surface_kit:CRATES",
        config.BINDINGS_VARIABLE: str(BINDING_FILE),
        config.INSTANCE_VARIABLE: "crates-1",
        config.ENTRY_VARIABLE: "crates",
        config.STORE_VARIABLE: str(tmp_path / "store"),
        config.HOST_VARIABLE: "::ffff:127.0.0.1",
        config.PORT_VARIABLE: "0",
    }
    done = _start(env)
    assert done.returncode == 2 and config.HOST_VARIABLE in done.stderr, done.stderr
    assert done.stderr.count("\n") == 1 and "byoo-surface: instance" not in done.stderr
    for path in (README, READINESS):
        assert BIND_ONCE in _flat(path.read_text()), path


# ---- the refusals the code's own lines make, each one in both docs ----------------------------------------

SETTINGS_SOURCE = PACKAGE / "src/byoo_surface/mcp/settings.py"
REFUSING_FUNCTIONS = {"resolve", "_url_host", "_grace", "_log_detail", "_switch", "error"}
"""The functions of the settings module whose refusal lines the docs list (`error` is the command line's)."""

RES = config.RESOURCE_VARIABLE
HOST_URL = "https://surface.byoo-operator.net"
LISTED_REFUSALS = (
    # (a fragment of the code's own refusal line, what triggers it (environment values, or `argv`), the words
    # the docs use for it)
    (
        " holds a space or a character that cannot be printed",
        {RES: HOST_URL + "/m cp"},
        "a space in a URL",
    ),
    (
        " is not a URL with a usable host and port",
        {RES: HOST_URL + ":99999/mcp"},
        "a port out of range",
    ),
    (" names a port that is not a number", {RES: HOST_URL + ":/mcp"}, "an empty port"),
    (" names port 0, which", {RES: HOST_URL + ":0/mcp"}, "port 0"),
    (" names no host", {RES: "https:///mcp"}, "an empty host"),
    (
        " names a host with a percent sign",
        {RES: "https://a%2Eb.byoo-operator.net/mcp"},
        "a percent sign",
    ),
    (
        " holds a joiner outside an internationalised host",
        {RES: HOST_URL + "/m\u200dcp"},
        "a joiner",
    ),
    (" holds a backslash, which", {RES: "https://a\\b.byoo-operator.net/mcp"}, "a backslash"),
    (
        " names a host the service's URL parser refuses",
        {RES: "https://a\u200cb.byoo-operator.net/mcp"},
        "URL parser refuses",
    ),
    (
        " names a host that is not a host name, an address",
        {RES: "https://a'b.byoo-operator.net/mcp"},
        "neither a name nor an address",
    ),
    (" is a number of at most ", {config.KEY_GRACE_VARIABLE: "1" * 17}, "more than 16 characters"),
    (
        " is a whole number of seconds, 0 upward",
        {config.KEY_GRACE_VARIABLE: "ten"},
        "a key grace that is not a whole number of seconds",
    ),
    (" is at most ", {config.KEY_GRACE_VARIABLE: "86401"}, "a key grace over 86400 seconds"),
    (
        " is `fixed` (the default) or `full`",
        {config.LOG_DETAIL_VARIABLE: "loud"},
        "`fixed` (the default) or `full`",
    ),
    (
        " is a switch: 1, true, yes or on, or 0, false, no or off",
        {config.TEST_IDENTITIES_VARIABLE: "maybe"},
        "a switch that is neither 1, true, yes or on, nor 0, false, no or off",
    ),
    ("the instance is required", {config.INSTANCE_VARIABLE: ""}, "no instance"),
    (
        "name the surface (--surface or ",
        {config.INSTALLED_VARIABLE: ""},
        "neither a surface nor installed pairings",
    ),
    (
        " applies to the hosted form only",
        {config.HTTP_VARIABLE: "0", config.TEST_IDENTITIES_VARIABLE: "1"},
        "test identities on without the hosted form",
    ),
    (
        " is the local form's: hosted, each call's identity is its token's",
        {config.ACTOR_VARIABLE: "someone"},
        "`BYOO_SURFACE_ACTOR` set",
    ),
    ("the hosted form needs ", {config.ISSUER_VARIABLE: ""}, "a missing resource or issuer"),
    (
        " must be an https URL (or http on the local host)",
        {config.ISSUER_VARIABLE: "http://idp.byoo-operator.net"},
        "not https (http is taken on the local machine only)",
    ),
    (
        " holds a user name or password: give the URL with none",
        {config.JWKS_VARIABLE: "https://u:p@idp.byoo-operator.net/jwks"},
        "a key set URL with a user name or password",
    ),
    (
        ", not both",
        {
            config.JWKS_VARIABLE: "https://idp.byoo-operator.net/jwks",
            config.TOKEN_HOOK_VARIABLE: "pkg:hook",
        },
        "a key set URL together with a token hook",
    ),
    (" needs a store root", {config.STORE_VARIABLE: ""}, "a missing store root"),
    (" needs a binding file", {config.BINDINGS_VARIABLE: ""}, "a missing binding file"),
    (
        " is published to every client",
        {RES: HOST_URL + "/mcp?x=1"},
        "a resource or issuer URL with a user name, password, query or fragment",
    ),
    (
        " needs a resource whose host is reserved for tests",
        {config.TEST_IDENTITIES_VARIABLE: "1"},
        "test identities on a resource whose host is not reserved for tests",
    ),
    (
        ", reserved for tests and examples",
        {RES: "https://surface.example.invalid/mcp"},
        "whose host is a placeholder",
    ),
    (
        "=full shows what requests carry",
        {config.LOG_DETAIL_VARIABLE: "full"},
        "`full` is refused at start unless both",
    ),
    (
        "the command line is not understood",
        {"argv": ["--not-an-option"]},
        "a command line that is not understood",
    ),
    (
        "(--port) is a port number from 0 to 65535",
        {config.PORT_VARIABLE: "70000"},
        "a port that is not a whole number from 0 to 65535",
    ),
)


def _refusal_texts() -> list[str]:
    """The constant text of each refusal the settings module raises in `REFUSING_FUNCTIONS` (its f-string
    parts joined, what is filled in left out)."""
    tree = ast.parse(SETTINGS_SOURCE.read_text())
    texts = []
    for fn in ast.walk(tree):
        if isinstance(fn, ast.FunctionDef) and fn.name in REFUSING_FUNCTIONS:
            for raised in ast.walk(fn):
                if isinstance(raised, ast.Raise) and isinstance(raised.exc, ast.Call):
                    text = "".join(
                        n.value
                        for n in ast.walk(raised.exc)
                        if isinstance(n, ast.Constant) and isinstance(n.value, str)
                    )
                    if text:
                        texts.append(text)
    return texts


def test_D7_every_refusal_line_the_code_has_is_in_the_table_of_listed_refusals():
    texts = _refusal_texts()
    assert len(texts) >= 25, len(texts)  # the walk reads the module's refusals
    fragments = [fragment for fragment, _, _ in LISTED_REFUSALS]
    for text in texts:  # a refusal added to the code is not in the table until a doc lists it
        assert any(fragment in text for fragment in fragments), text
    for fragment in fragments:  # and no row of the table is stale
        assert any(fragment in text for text in texts) or fragment in config.PORT_TEXT, fragment


@pytest.mark.parametrize("row", LISTED_REFUSALS, ids=[w for _, _, w in LISTED_REFUSALS])
def test_D7_each_listed_refusal_is_the_codes_and_each_doc_lists_it(row):
    fragment, trigger, words = row
    argv = trigger.get("argv", [])
    env = {**filled(hosted_env()), **{k: v for k, v in trigger.items() if k != "argv"}}
    with pytest.raises(config.SettingsError) as stopped:
        config.settings(argv, env)
    assert fragment.strip() in str(stopped.value) or fragment in config.PORT_TEXT, str(
        stopped.value
    )
    for path in (README, READINESS):
        assert words in _flat(path.read_text()), (path, words)


def test_D7_the_readme_pulls_the_pinned_proxy_image_before_the_first_up():
    # `up.sh` starts compose with `--pull never`, and `build` builds only the service: the proxy image must
    # already be on the machine.
    image = compose()["services"][PROXY_SERVICE]["image"]
    assert ":" in image and not image.endswith(":latest"), image  # pinned by tag
    assert "--pull" in SCRIPTS[0].read_text() and "never" in SCRIPTS[0].read_text()
    text = README.read_text()
    section = text.split("## Running the disposable environment", 1)[1].split("\n## ", 1)[0]
    pull = f"docker pull {image}"
    assert pull in section, f"the README's running steps say `{pull}`"
    assert section.index(pull) < section.index("`deploy/disposable/up.sh`")
    assert "proxy image" in _flat(section)


# ---- the smoke test never touches an environment it did not create ------------------------------------------

STAND_IN_DOCKER = """#!/bin/sh
# a stand-in `docker`: answers the listing commands from STAND_IN_CONTAINERS and STAND_IN_VOLUMES
echo "$@" >> "$STAND_IN_LOG"
case "$1 $2" in
  "ps -a") printf '%s' "$STAND_IN_CONTAINERS" ;;
  "volume ls") printf '%s' "$STAND_IN_VOLUMES" ;;
  *) exit 1 ;;
esac
"""


def _stand_in(tmp_path, containers: str, volumes: str) -> tuple[dict[str, str], Path]:
    docker = tmp_path / "docker"
    docker.write_text(STAND_IN_DOCKER)
    docker.chmod(0o755)
    log = tmp_path / "calls.log"
    env = {
        "PATH": f"{tmp_path}:{os.environ['PATH']}",
        "STAND_IN_CONTAINERS": containers,
        "STAND_IN_VOLUMES": volumes,
        "STAND_IN_LOG": str(log),
    }
    return env, log


@pytest.mark.parametrize(
    ("containers", "volumes", "refused"),
    [
        ("", "", None),
        ("0123456789ab\n", "", "containers"),
        ("", "byoo-surface-disposable_store\n", "volumes"),
        ("0123456789ab\n", "byoo-surface-disposable_store\n", "containers"),
    ],
)
def test_D7_the_smoke_test_refuses_to_start_over_an_environment_that_exists(
    tmp_path, containers, volumes, refused
):
    env, log = _stand_in(tmp_path, containers, volumes)
    why = _existing_environment(env)
    project = compose()["name"]
    if refused is None:
        assert why is None, why
    else:
        assert why and refused in why and project in why, why
    calls = log.read_text().splitlines() if log.exists() else []
    assert any(
        c.startswith("ps -a") and f"label=com.docker.compose.project={project}" in c for c in calls
    )
    assert any(
        c.startswith("volume ls") and f"label=com.docker.compose.project={project}" in c
        for c in calls
    )
    assert not any(c.split()[0] in ("rm", "stop", "kill", "compose", "down") for c in calls), calls


def test_D7_the_smoke_test_checks_before_it_brings_anything_up_and_removes_only_its_own():
    source = Path(__file__).read_text()
    body = source.split("def test_D7_the_disposable_environment_comes_up_on_the_local_host", 1)[1]
    body = body.split("\ndef test_", 1)[0]
    assert "_existing_environment()" in body, "the test body checks the environment first"
    assert body.index("_existing_environment()") < body.index("try:") < body.index("str(reset)")
    ready = source.split("def _runtime_ready", 1)[1].split("\ndef ", 1)[0]
    assert (
        "_existing_environment" not in ready
    )  # an existing environment fails the test, never skips it
    assert "pytest.skip" not in body


def test_D7_the_health_check_route_is_served_and_an_unserved_path_is_not_with_the_resource_host():
    # What the earlier form of the health check test asserted, with the Host a client of the resource URL
    # sends (the allowed-hosts check answers 421 to any other Host before it routes).
    _, path = health_url()
    s, instance = started("crates")
    port = sdk.free_port()
    resource = setting(config.RESOURCE_VARIABLE)
    host = {"Host": urlparse(resource).netloc}
    app = hosted_app(Service(s, instance), hook_for(resource), resource, ISSUER)
    with sdk.background_http(app, port) as base:
        got = httpx.get(f"{base}{path}", headers=host, timeout=10)
        missing = httpx.get(f"{base}{path}-not-served", headers=host, timeout=10)
        metadata = httpx.get(
            f"{base}/.well-known/oauth-protected-resource{urlparse(resource).path}",
            headers=host,
            timeout=10,
        )
        elsewhere = httpx.get(f"{base}{path}-not-served", timeout=10)  # the health check's own Host
    assert got.status_code == 200 and got.content == b""
    assert missing.status_code == 404
    assert metadata.status_code == 200 and metadata.json()["resource"] == resource
    assert elsewhere.status_code == 421


# ---- the image installs what the disposable service imports, and nothing else ----------------------------------


def _workspace() -> dict[str, tuple[str, Path]]:
    """The workspace's importable top-level names, each with its distribution name and source folder."""
    found = {}
    roots = [ROOT] + sorted((ROOT / "packages").glob("*"))
    for root in roots:
        pyproject = root / "pyproject.toml"
        if not pyproject.is_file() or not (root / "src").is_dir():
            continue
        name = tomllib.loads(pyproject.read_text())["project"]["name"]
        for top in (root / "src").iterdir():
            if top.is_dir() and (top / "__init__.py").is_file():
                found[top.name] = (name, root / "src")
    return found


def _module_file(dotted: str, roots: list[Path]) -> Path | None:
    for root in roots:
        base = root.joinpath(*dotted.split("."))
        if (base / "__init__.py").is_file():
            return base / "__init__.py"
        if base.with_suffix(".py").is_file():
            return base.with_suffix(".py")
    return None


def _imported_names(path: Path, dotted: str, everywhere: bool) -> set[str]:
    """The modules `path` imports: those at its top level (an import in a function runs only when called),
    or every one if `everywhere`."""
    tree = ast.parse(path.read_text())
    package = dotted if path.name == "__init__.py" else dotted.rpartition(".")[0]
    names = set()
    nodes = ast.walk(tree) if everywhere else _top_level(tree)
    for node in nodes:
        if isinstance(node, ast.Import):
            names.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                parts = package.split(".")[: len(package.split(".")) - (node.level - 1)]
                base = ".".join(parts + ([node.module] if node.module else []))
            names.add(base)
            names.update(f"{base}.{a.name}" for a in node.names)
    return names


def _top_level(tree: ast.Module):
    """The statements run when the module loads: the module's own, and those inside its `if` and `try`."""
    todo = list(tree.body)
    while todo:
        node = todo.pop()
        yield node
        if isinstance(node, ast.If | ast.Try):
            todo += node.body + node.orelse
            if isinstance(node, ast.Try):
                todo += node.finalbody + [h for handler in node.handlers for h in handler.body]


def imported_distributions() -> set[str]:
    """The workspace distributions the disposable service loads: what the entry point imports at load, what the
    operator module imports (all it names), and what the tests' kits it mounts import at load, followed through
    the workspace's own modules (read statically: no import is run)."""
    workspace = _workspace()
    kits = ROOT / "tests" / "surface"
    roots = [src for _, src in workspace.values()] + [kits]
    seen: set[str] = set()
    needed: set[str] = set()
    todo = [("byoo_surface.mcp.__main__", False), ("byoo_disposable", True)]
    while todo:
        dotted, everywhere = todo.pop()
        if dotted in seen:
            continue
        seen.add(dotted)
        path = OPERATOR if dotted == "byoo_disposable" else _module_file(dotted, roots)
        if path is None:
            continue
        top = dotted.split(".")[0]
        if top in workspace:
            needed.add(workspace[top][0])
        for name in _imported_names(path, dotted, everywhere):
            if name.split(".")[0] in workspace or _module_file(name, [kits]):
                todo.append((name, False))
    return needed


def _synced_packages() -> tuple[str, list[str]]:
    (line,) = [rest for key, rest in instructions() if key == "RUN" and "uv sync" in rest]
    return line, re.findall(r"--package[ =](\S+)", line)


def _entry_packages() -> set[str]:
    """The workspace distributions that declare entries in the group `byoo_surface.entries`: the packages the
    surface installs by name (`--installed ant`) and never imports."""
    found = set()
    for project in [ROOT / "pyproject.toml", *(ROOT / "packages").glob("*/pyproject.toml")]:
        data = tomllib.loads(project.read_text())["project"]
        if "byoo_surface.entries" in data.get("entry-points", {}):
            found.add(data["name"])
    return found


def test_D7_the_image_installs_the_packages_the_disposable_service_imports_and_not_the_whole_workspace():
    line, packages = _synced_packages()
    assert "--all-packages" not in line, line
    assert "--frozen" in line and "--no-dev" in line, line
    assert packages, line
    assert len(packages) == len(set(packages)), packages
    assert set(packages) <= {name for name, _ in _workspace().values()}, packages
    wanted = (
        imported_distributions() | _entry_packages()
    )  # the entries' packages are installed by name
    assert set(packages) == wanted, (packages, wanted)


def test_D7_the_imports_the_service_needs_reach_the_surface_and_the_base_and_no_other_entry():
    needed = imported_distributions()
    assert {"byoo", "byoo-surface"} <= needed, needed
    assert "scat-tools" not in needed and "byoo-ant" not in needed, needed


@pytest.mark.parametrize(
    ("url", "kind"),
    [
        ("https://256.1.1.1/mcp", "host name or address"),
        ("https://a<b.byoo-operator.net/mcp", "host name or address"),
        ("https://a\u200cb.byoo-operator.net/mcp", "internationalised name"),
    ],
)
def test_D7_the_refusal_of_a_host_the_url_parser_refuses_reads_as_english(url, kind):
    with pytest.raises(config.SettingsError) as stopped:
        config.settings([], {**filled(hosted_env()), config.RESOURCE_VARIABLE: url})
    assert str(stopped.value).endswith(f"not a valid {kind}"), str(stopped.value)


def test_D7_the_readme_says_the_checkout_must_be_where_the_container_runtime_can_see_it():
    # The compose file bind-mounts folders of the checkout (the operator module, the kits, the bearer values,
    # the Caddyfiles). A runtime that runs in a VM sees only the paths it shares with it: elsewhere the
    # mounts are empty folders and the service stops at start.
    section = (
        README.read_text().split("## Running the disposable environment", 1)[1].split("\n## ", 1)[0]
    )
    text = _flat(section)
    for said in (
        "the checkout must be under a path the container runtime shares with its VM",
        "Colima shares the home directory and `/tmp/colima` by default",
        "Docker Desktop shares the paths of its file-sharing list",
        "the service stops at start in one line saying its working directory is empty",
        "the proxy cannot read its Caddyfile",
    ):
        assert said in text, said
    assert text.index("the checkout must be under") < text.index("`deploy/disposable/up.sh`")


@pytest.mark.parametrize(
    ("containers", "volumes", "named"),
    [
        ("0123456789ab\n", "", "containers"),
        ("", "byoo-surface-disposable_store\n", "volumes"),
    ],
)
def test_D7_the_smoke_test_fails_over_an_existing_environment_and_says_how_to_remove_it(
    tmp_path, monkeypatch, containers, volumes, named
):
    env, log = _stand_in(tmp_path, containers, volumes)
    for name, value in env.items():
        monkeypatch.setenv(name, value)
    smoke = globals()["test_D7_the_disposable_environment_comes_up_on_the_local_host_and_goes_away"]
    failure = None
    try:
        smoke(tmp_path)
    except (
        AssertionError,
        pytest.skip.Exception,
    ) as exc:  # a failure is an AssertionError; a skip is not
        failure = exc
    assert isinstance(failure, AssertionError), repr(failure)
    assert named in str(failure) and compose()["name"] in str(failure), str(failure)
    assert REMOVAL in str(failure), str(failure)
    calls = log.read_text().splitlines()
    assert not any(c.split()[0] in ("rm", "stop", "kill", "compose", "down") for c in calls), calls
    assert REMOVAL.split()[0:2] == ["docker", "compose"] and "down" in REMOVAL
    assert (
        "--volumes" in REMOVAL and "--volumes" in (SCRIPTS[2]).read_text()
    )  # `reset.sh` does the same


# ---- a reference that cannot be found in an empty working directory ------------------------------------------

EMPTY_FOLDER_SAID = (
    "a module that cannot be found while the working directory is empty (a folder the container runtime does "
    "not share with its VM)"
)


def _refused_with(call, *args):
    try:
        call(*args)
    except Exception as exc:  # noqa: BLE001 -- the test reads whichever refusal comes
        return exc
    return None


def test_D7_an_empty_working_directory_is_named_when_a_module_reference_cannot_be_found(
    tmp_path, monkeypatch
):
    empty = tmp_path / "mounted"
    empty.mkdir()
    monkeypatch.chdir(empty)
    for call in (operator.named, lambda ref: operator.installed([ref])):
        got = _refused_with(call, "byoo_absent_module:thing")
        assert isinstance(got, config.SettingsError), repr(got)
        text = str(got)
        assert "\n" not in text and len(text.encode()) < 1024, text
        assert (
            "working directory" in text and "is empty" in text and "byoo_absent_module" in text
        ), text
        assert "Colima shares only the home directory and /tmp/colima" in text, text
        assert "does not share" in text, text


def test_D7_a_working_directory_with_files_keeps_the_ordinary_refusal(tmp_path, monkeypatch):
    (tmp_path / "other.txt").write_text("x")
    monkeypatch.chdir(tmp_path)
    got = _refused_with(operator.named, "byoo_absent_module:thing")
    assert isinstance(got, ModuleNotFoundError), repr(got)
    got = _refused_with(lambda ref: operator.installed([ref]), "byoo_absent_module:thing")
    assert isinstance(got, config.SettingsError), repr(got)
    assert "is empty" not in str(got) and "ModuleNotFoundError" in str(got), str(got)


def test_D7_an_empty_working_directory_does_not_hide_a_module_that_is_found(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)  # empty
    assert operator.named("json:dumps").__name__ == "dumps"
    got = _refused_with(operator.named, "json:no_such_attribute")
    assert isinstance(got, AttributeError), repr(got)


def test_D7_the_service_stops_at_start_in_one_line_when_its_mounted_folder_is_empty(
    tmp_path, monkeypatch, capsys
):
    empty = tmp_path / "mounted"
    empty.mkdir()
    monkeypatch.chdir(empty)
    env = {
        **filled(hosted_env()),
        config.TOKEN_HOOK_VARIABLE: "byoo_absent_module:hook",
        config.STORE_VARIABLE: str(tmp_path / "store"),
    }
    assert entry.main([], env) == 2
    err = capsys.readouterr().err
    assert err.count("\n") == 1 and len(err.encode()) < 1024, err
    assert config.TOKEN_HOOK_VARIABLE in err and "is empty" in err and "Colima" in err, err
    assert "ModuleNotFoundError" not in err and not (tmp_path / "store").exists()


def test_D7_the_docs_list_the_empty_working_directory_refusal():
    for path in (README, READINESS):
        assert EMPTY_FOLDER_SAID in _flat(path.read_text()), path


def test_D7_a_module_that_is_found_but_misses_its_own_import_is_not_blamed_on_the_folder(
    tmp_path, monkeypatch
):
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    (elsewhere / "byoo_half_module.py").write_text("import byoo_nothing_here_either\nthing = 1\n")
    empty = tmp_path / "mounted"
    empty.mkdir()
    monkeypatch.syspath_prepend(str(elsewhere))
    monkeypatch.chdir(empty)
    got = _refused_with(operator.named, "byoo_half_module:thing")
    assert isinstance(got, ModuleNotFoundError), repr(got)
    got = _refused_with(lambda ref: operator.installed([ref]), "byoo_half_module:thing")
    assert isinstance(got, config.SettingsError) and "is empty" not in str(got), repr(got)


# ---- up.sh returns only when the published address answers ------------------------------------------------

UP_ADDRESS_VARIABLE = "BYOO_UP_ADDRESS"
UP_WAIT_VARIABLE = "BYOO_UP_WAIT_SECONDS"
UP_STAND_IN = """#!/bin/sh
# a stand-in `docker`: every command succeeds (nothing is run)
echo "$@" >> "$STAND_IN_LOG"
exit 0
"""


def _up_in(tmp_path) -> tuple[Path, dict[str, str]]:
    """A copy of up.sh beside a stand-in `docker` (up.sh writes its bearer values next to itself)."""
    folder = tmp_path / "deploy" / "disposable"
    folder.mkdir(parents=True)
    script = folder / "up.sh"
    script.write_text(SCRIPTS[0].read_text())
    docker = tmp_path / "bin" / "docker"
    docker.parent.mkdir()
    docker.write_text(UP_STAND_IN)
    docker.chmod(0o755)
    env = {
        "PATH": f"{docker.parent}:{os.environ['PATH']}",
        "HOME": str(tmp_path),
        "STAND_IN_LOG": str(tmp_path / "calls.log"),
    }
    return script, env


def _free_local_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def _listen_after(seconds: float, port: int, stop: threading.Event) -> threading.Thread:
    def serve():
        time.sleep(seconds)
        with socket.socket() as server:
            server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server.bind(("127.0.0.1", port))
            server.listen()
            server.settimeout(0.2)
            while not stop.is_set():
                try:
                    server.accept()[0].close()
                except OSError:
                    pass

    thread = threading.Thread(target=serve, daemon=True)
    thread.start()
    return thread


def test_D7_up_returns_only_when_the_published_address_accepts_a_connection(tmp_path):
    script, env = _up_in(tmp_path)
    port = _free_local_port()
    stop = threading.Event()
    thread = _listen_after(2.0, port, stop)
    wait = 20
    started = time.monotonic()
    try:
        done = subprocess.run(
            ["bash", str(script)],
            env={**env, UP_ADDRESS_VARIABLE: f"127.0.0.1:{port}", UP_WAIT_VARIABLE: str(wait)},
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
    finally:
        stop.set()
        thread.join(timeout=5)
    elapsed = time.monotonic() - started
    assert done.returncode == 0, done.stderr
    # it waited for the listener, and not for the bound
    assert 1.5 <= elapsed <= budgets.seconds(10) and elapsed < wait, elapsed
    last = done.stdout.strip().splitlines()[-1]
    assert last.startswith("up: ") and f"127.0.0.1:{port}" in last, done.stdout


def test_D7_up_names_the_address_and_exits_non_zero_when_it_never_answers(tmp_path):
    script, env = _up_in(tmp_path)
    port = _free_local_port()  # nothing listens
    started = time.monotonic()
    done = subprocess.run(
        ["bash", str(script)],
        env={**env, UP_ADDRESS_VARIABLE: f"127.0.0.1:{port}", UP_WAIT_VARIABLE: "2"},
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert done.returncode != 0, done.stdout
    assert time.monotonic() - started <= 10
    assert not any(line.startswith("up:") for line in done.stdout.splitlines()), done.stdout
    assert done.stderr.count("\n") == 1 and f"127.0.0.1:{port}" in done.stderr, done.stderr
    assert "port forward" in done.stderr, done.stderr


def test_D7_up_defaults_to_the_published_address_and_a_bound_of_30_seconds_and_the_readme_says_so():
    up = SCRIPTS[0].read_text()
    published = urlparse(setting(config.RESOURCE_VARIABLE)).port
    assert f'"${{{UP_ADDRESS_VARIABLE}:-127.0.0.1:{published}}}"' in up
    assert f'"${{{UP_WAIT_VARIABLE}:-30}}"' in up
    for variable in (UP_ADDRESS_VARIABLE, UP_WAIT_VARIABLE):
        assert variable in up.split("set -euo pipefail", 1)[0], variable  # in the script's header
        assert f"`{variable}`" in README.read_text(), variable
    text = _flat(README.read_text())
    assert "`up.sh` returns only when the published address accepts a connection" in text
    assert "no later than 30 seconds" in text


# ---- the entries form: the image installs ANT and SCAT by name, up.sh --entries serves them ----------------

ENTRIES_COMPOSE = DEPLOY / "disposable" / "compose.entries.yaml"
ENTRIES_BINDINGS = DEPLOY / "disposable" / "operator" / "bindings-entries.json"
ENTRIES_FORM = {
    config.INSTALLED_VARIABLE: "ant,scat",
    config.ENTRY_VARIABLE: "ant",
    config.INSTANCE_VARIABLE: "ant-1",
}
"""What `up.sh --entries ant,scat` gives the override file's three interpolated variables."""


def _entry_package_folders() -> dict[str, str]:
    """Each workspace package's distribution name, with its folder under `packages/`."""
    return {
        tomllib.loads(project.read_text())["project"]["name"]: project.parent.name
        for project in (ROOT / "packages").glob("*/pyproject.toml")
    }


def test_D7_the_image_syncs_every_entry_s_package_by_name_with_no_extra_and_no_matplotlib():
    # D7's rule: the image installs every entry's package by name. The expected set is read from the
    # workspace's `byoo_surface.entries` declarations, so a new entry needs only its sync and keep lines.
    line, packages = _synced_packages()
    entries = _entry_packages()
    assert entries, "no workspace package declares an entry"
    assert set(packages) - imported_distributions() == entries, (packages, entries)
    for name in entries:
        assert f"--package {name}" in line, (name, line)
    rules = ignore_rules()
    folders = _entry_package_folders()
    for name in entries:
        folder = f"packages/{folders[name]}"
        project = tomllib.loads((ROOT / folder / "pyproject.toml").read_text())["project"]
        kept = [f"{folder}/pyproject.toml", f"{folder}/{project['readme']}"]
        kept += [
            f for f in tracked() if f.startswith(f"{folder}/src/") and "tests" not in f.split("/")
        ]
        for path in kept:
            assert not ignored(path, rules), (name, path)
    named = {r.lstrip("!").split("/")[1] for r in rules if r.lstrip("!").startswith("packages/")}
    named.discard("*")
    installed = {folders[n] for n in set(packages) if n in folders}
    assert named <= installed, (
        named,
        installed,
    )  # the keep-list names no package the image leaves out
    assert "--no-editable" in line, line
    assert not re.search(r"--(all-)?extras?\b|--group|--all-groups", line), line
    assert "matplotlib" not in CONTAINERFILE.read_text()


def test_D7_the_entries_binding_file_binds_the_test_identities_on_every_listed_pairing_in_its_roles():
    from ant_entry.bundle import BUNDLE as ANT
    from scat_tools.bundle import BUNDLE as SCAT

    bound = operator.read_bindings(str(ENTRIES_BINDINGS), setting(config.ISSUER_VARIABLE))
    rows = json.loads(ENTRIES_BINDINGS.read_text())["bindings"]
    assert all(r.get("test") is True for r in rows), rows
    # Exactly the rows the declared entries give: each `byoo_surface.entries` entry whose bundle is a
    # pairing runs the instance `<name>-1` (up.sh's rule), with the two persons in a person role of its
    # process and the agent in a machine role, each through its own client. An entry with one side only (a
    # domain or a process) runs no instance and has no row. A missing or an extra row fails.
    want: dict[tuple[str, str], str] = {}
    for point in importlib.metadata.entry_points(group="byoo_surface.entries"):
        if getattr(point.load(), "pairing", None) is not None:
            for claim in (ANA, BO, BOT):
                want[(f"{point.name}-1", claim.subject)] = "MACHINE" if claim is BOT else "PERSON"
    got = {(r["instance"], r["subject"]): r for r in rows}
    assert len(got) == len(rows) and set(got) == set(want), (sorted(got), sorted(want))
    for (instance, subject), kind in want.items():
        point = instance.removesuffix("-1")
        (entry,) = importlib.metadata.entry_points(group="byoo_surface.entries", name=point)
        kinds = {r.name: r.kind.name for r in entry.load().pairing.process.roles}
        row = got[(instance, subject)]
        assert kinds.get(row["role"]) == kind, (instance, subject, row["role"], kinds)
        assert row["clients"] == [f"{subject}-client"], row
    expected = {
        "ant-1": (ANT, {"ana": "ethnographer", "bo": "ethnographer", "bot": "scribe"}),
        "scat-1": (SCAT, {"ana": "coder", "bo": "organiser", "bot": "assistant"}),
    }
    for instance, (bundle, roles) in expected.items():
        kinds = {r.name: r.kind.name for r in bundle.pairing.process.roles}
        for claim in (ANA, BO, BOT):
            got = bound.bind(claim, instance)
            assert got.role == roles[claim.subject] and got.test is True, (instance, claim)
            assert got.actor == f"{SYNTHETIC}{claim.subject.capitalize()}", got.actor
            assert got.role in kinds, (instance, got.role, kinds)
        assert kinds[roles["ana"]] == kinds[roles["bo"]] == "PERSON", kinds
        assert kinds[roles["bot"]] == "MACHINE", kinds


def test_D7_the_entries_override_sets_only_the_surface_s_variables_over_the_one_service():
    over = yaml.safe_load(ENTRIES_COMPOSE.read_text())
    assert set(over) == {"services"} and set(over["services"]) == {SERVICE}, over
    env = over["services"][SERVICE]["environment"]
    assert set(env) <= OPTION_VARIABLES, set(env) - OPTION_VARIABLES
    assert set(ENTRIES_FORM) <= set(env), env
    for variable in ENTRIES_FORM:  # taken from the script's environment, refused when it is not set
        assert env[variable].startswith("${" + variable + ":?"), (variable, env[variable])
    path = env[config.BINDINGS_VARIABLE]
    assert host_path(path) == ENTRIES_BINDINGS.resolve(), path


def test_D7_up_documents_the_entries_switch_and_the_readme_and_header_say_so():
    up = SCRIPTS[0].read_text()
    header = up.split("set -euo pipefail", 1)[0]
    assert "--entries" in header and "--help" in header
    readme = _flat(README.read_text())
    assert "`deploy/disposable/up.sh --entries ant,scat`" in readme
    assert "The default run is unchanged" in readme
    for row in ("disposable/compose.entries.yaml", "disposable/operator/bindings-entries.json"):
        assert f"| `{row}` |" in README.read_text(), row


def _up_run(tmp_path, *argv, listening=False):
    """up.sh (the copy beside a stand-in `docker`) run with `argv`: (the result, the stand-in's calls)."""
    script, env = _up_in(tmp_path)
    port = _free_local_port()
    stop = threading.Event()
    thread = _listen_after(0.0, port, stop) if listening else None
    try:
        done = subprocess.run(
            ["bash", str(script), *argv],
            env={**env, UP_ADDRESS_VARIABLE: f"127.0.0.1:{port}", UP_WAIT_VARIABLE: "10"},
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
    finally:
        stop.set()
        if thread is not None:
            thread.join(timeout=5)
    log = tmp_path / "calls.log"
    return done, log.read_text() if log.exists() else ""


def test_D7_up_help_names_the_switch_and_touches_no_docker(tmp_path):
    done, calls = _up_run(tmp_path, "--help")
    assert done.returncode == 0 and "--entries" in done.stdout and "ant" in done.stdout, done
    assert calls == "" and not (tmp_path / "deploy" / "disposable" / "run").exists()


@pytest.mark.parametrize(
    "argv",
    [
        ("--bogus",),
        ("--entries",),
        ("--entries", "crates"),
        ("--entries", "ant,,scat"),
    ],
)
def test_D7_up_refuses_an_unknown_switch_or_entry_in_one_line_before_it_runs_anything(
    tmp_path, argv
):
    done, calls = _up_run(tmp_path, *argv)
    assert done.returncode == 2 and done.stdout == "", done
    assert done.stderr.startswith("up.sh: ") and "usage: up.sh" in done.stderr, done.stderr
    assert calls == "" and not (tmp_path / "deploy" / "disposable" / "run").exists()


def test_D7_up_entries_puts_the_override_over_compose_and_names_the_first_entry_s_instance(
    tmp_path,
):
    done, calls = _up_run(tmp_path, "--entries", "scat,ant", listening=True)
    assert done.returncode == 0, done
    (call,) = [c for c in calls.splitlines() if "compose" in c]
    files = re.findall(r"--file (\S+)", call)
    assert [Path(f).name for f in files] == ["compose.yaml", "compose.entries.yaml"], files
    assert "--project-name byoo-surface-disposable" in call and "--no-build" in call, call
    assert "instance scat-1 runs scat" in done.stdout, done.stdout
    assert done.stdout.strip().splitlines()[-1].startswith("up: https://surface.test"), done.stdout
    default, calls = _up_run(tmp_path / "again", listening=True)
    assert default.returncode == 0 and "compose.entries.yaml" not in calls, (default, calls)


def test_D7_the_entries_form_serves_ant_and_scat_by_name_from_its_own_environment(
    tmp_path, monkeypatch
):
    port = sdk.free_port()
    resource = f"http://127.0.0.1:{port}/mcp"
    changed = {
        **ENTRIES_FORM,
        config.BINDINGS_VARIABLE: str(ENTRIES_BINDINGS),
    }
    s = disposable_settings(monkeypatch, tmp_path / "store", resource, **changed)
    assert tuple(s.installed) == ("ant", "scat") and s.instance == "ant-1" and s.entry == "ant"
    values = tmp_path / "bearers.json"
    bearers = {"b-1": "ana", "b-2": "bo", "b-3": "bot"}
    values.write_text(json.dumps({"audience": resource, "bearers": digested(bearers)}))
    monkeypatch.delitem(sys.modules, "byoo_disposable", raising=False)
    monkeypatch.setattr(importlib.import_module("byoo_disposable"), "VALUES", values)
    hook = operator.token_hook(s)
    service = Service(operator.surface(s), s.instance, s.entry)
    app = hosted_app(service, hook, resource, s.issuer)
    with sdk.background_http(app, port):
        listed = sdk.client(resource, "b-1").call("surface.entries", {})
        described = {
            e: sdk.client(resource, "b-1").call("surface.describe", {"entry": e})
            for e in ("ant", "scat")
        }
        roles = [
            sdk.client(resource, t).call("surface.whoami", {})["value"]["role"] for t in bearers
        ]
    assert [e["name"] for e in listed["value"]] == ["ant", "scat"], listed
    assert all(e["accepted"] for e in listed["value"]), listed
    for name, got in described.items():
        assert got["outcome"] == "result" and got["value"]["entry"] == name, got
    assert roles == ["ethnographer", "ethnographer", "scribe"], roles

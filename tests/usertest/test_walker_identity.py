"""One real person on the disposable hosted form, with guardrails on the test-identity marking (protocol 3).

The disposable form's token hook marks every claim of its three test identities, so their acts land under a
`synthetic:` actor. A walker (a real person acting under their own identity) is added for one walk by an
operator step, `deploy/disposable/walker.sh NAME ROLE INSTANCE`, which prints a throwaway bearer once and writes
the person's binding row and the bearer's sha256 into the runtime folder that git ignores (`walker.json`), never
into a committed file (the bearer itself is never written); `up.sh`,
finding it there, writes the run's binding file beside it (the form's committed rows and the person's one row)
and lays `compose.walker.yaml` over the form, which points the service at that file. The guardrails:

- the form takes at most one binding row that is not a test identity, and refuses to start with two or more,
  naming them; such a row is refused in a committed binding file too;
- every committed binding file binds test identities only;
- at start the form writes one line naming the unmarked actor, and none when every row is a test identity;
- every other claim stays marked, and test identities are refused as before when they are not allowed; the
  walker's claim lands under the person's own actor.

The hook and the start check are Python, called here directly; walker.sh and up.sh run on a copy of the form's
files, up.sh beside a stand-in `docker` that records its arguments, so nothing is started.
"""

from __future__ import annotations

import hashlib
import hmac
import importlib
import io
import json
import os
import re
import shutil
import socket
import stat
import subprocess
import sys
from pathlib import Path

import pytest
import yaml
from byoo_surface.layer.identity import SYNTHETIC
from byoo_surface.mcp import operator
from byoo_surface.mcp import settings as config
from surface_kit import ISSUER

ROOT = Path(__file__).resolve().parents[2]
DISPOSABLE = ROOT / "deploy" / "disposable"
OPERATOR_DIR = DISPOSABLE / "operator"
WALKER_SH = DISPOSABLE / "walker.sh"
WALKER_FORM = DISPOSABLE / "compose.walker.yaml"
COMMITTED = sorted(OPERATOR_DIR.glob("bindings*.json"))
ENTRIES = OPERATOR_DIR / "bindings-entries.json"
TESTS_SUBJECTS = ("ana", "bo", "bot")
NAME, ROLE, INSTANCE = "Orla Quennby", "ethnographer", "ant-1"  # an invented person
SUBJECT = "orla-quennby"
USERTEST = OPERATOR_DIR / "bindings-usertest.json"
STAND_IN = '#!/bin/sh\necho "$@" >> "$STAND_IN_LOG"\n'


@pytest.fixture
def disposable(monkeypatch):
    """The operator module, imported afresh with no binding file named, given back afterwards."""
    monkeypatch.syspath_prepend(str(OPERATOR_DIR))
    monkeypatch.delitem(sys.modules, "byoo_disposable", raising=False)
    monkeypatch.delenv(config.BINDINGS_VARIABLE, raising=False)
    module = importlib.import_module("byoo_disposable")
    yield module
    sys.modules.pop("byoo_disposable", None)


def form_copy(tmp_path: Path) -> Path:
    """A copy of the form's scripts and committed binding files under `tmp_path`: its disposable folder."""
    assert WALKER_SH.is_file(), f"{WALKER_SH}: missing"
    here = tmp_path / "deploy" / "disposable"
    if not here.is_dir():
        (here / "operator").mkdir(parents=True)
        for path in (WALKER_SH, DISPOSABLE / "up.sh", *COMMITTED):
            shutil.copy(path, here / path.relative_to(DISPOSABLE))
    return here


def walked(tmp_path: Path, *argv: str) -> tuple[subprocess.CompletedProcess, Path]:
    """walker.sh run on a copy of the form: its result and runtime folder."""
    here = form_copy(tmp_path)
    done = subprocess.run(
        ["bash", str(here / "walker.sh"), *argv],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    return done, here / "run"


def upped(tmp_path: Path, *argv: str, **env: str) -> tuple[subprocess.CompletedProcess, str, Path]:
    """up.sh run on a copy of the form beside the stand-in `docker`, with `env` added: its result, its compose
    call and its runtime folder."""
    here = form_copy(tmp_path)
    docker = tmp_path / "bin" / "docker"
    docker.parent.mkdir(exist_ok=True)
    docker.write_text(STAND_IN)
    docker.chmod(0o755)
    log = tmp_path / "calls.log"
    log.unlink(missing_ok=True)
    with socket.socket() as listener:  # the published address, accepting connections
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        given = {
            "PATH": f"{docker.parent}{os.pathsep}{os.environ['PATH']}",
            "HOME": str(tmp_path),
            "STAND_IN_LOG": str(log),
            "BYOO_UP_ADDRESS": f"127.0.0.1:{listener.getsockname()[1]}",
            "BYOO_UP_WAIT_SECONDS": "10",
            **env,
        }
        done = subprocess.run(
            ["bash", str(here / "up.sh"), *argv],
            env=given,
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
    calls = log.read_text() if log.exists() else ""
    return done, calls, here / "run"


def sha256(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def digested(bearers: dict[str, str]) -> dict[str, str]:
    """A bearer file's form: each bearer's sha256 (hex), never the value itself."""
    return {sha256(value): who for value, who in bearers.items()}


def printed_bearer(done: subprocess.CompletedProcess) -> str:
    (bearer,) = re.findall(rf"^{SUBJECT}: (\S+)$", done.stdout, re.MULTILINE)
    return bearer


def rows_of(path: Path) -> list[dict]:
    return json.loads(path.read_text())["bindings"]


def row(actor: str, subject: str, test: bool, instance: str = INSTANCE) -> dict:
    return {"instance": instance, "subject": subject, "actor": actor, "role": ROLE, "test": test}


def binding_file(tmp_path: Path, rows: list[dict]) -> Path:
    path = tmp_path / "bindings.json"
    path.write_text(json.dumps({"bindings": rows}))
    return path


# ---- (G-b) the person's row comes from the runtime folder, never from a committed file ------------------


def test_every_committed_binding_file_binds_test_identities_only():
    assert COMMITTED, OPERATOR_DIR
    for path in COMMITTED:
        rows = json.loads(path.read_text())["bindings"]
        assert rows and all(r.get("test") is True for r in rows), path


def test_walker_writes_the_person_s_row_and_bearer_into_the_ignored_runtime_folder(tmp_path):
    done, run = walked(tmp_path, NAME, ROLE, INSTANCE)
    assert done.returncode == 0, done.stderr
    held = json.loads((run / "walker.json").read_text())
    person = (SUBJECT, NAME, f"{SUBJECT}-client", ROLE, INSTANCE)
    assert tuple(held.get(k) for k in ("subject", "actor", "client", "role", "instance")) == person
    bearer = printed_bearer(done)
    assert len(bearer) >= 32 and "bearer" not in held and held["bearer_sha256"] == sha256(bearer)
    assert sorted(p.name for p in run.iterdir()) == ["walker.json"]  # up.sh writes the binding file
    for name in ("walker.json", "bindings.json"):  # the real runtime folder is the one git ignores
        ignored = subprocess.run(
            ["git", "check-ignore", "-q", str(DISPOSABLE / "run" / name)], cwd=ROOT, check=False
        )
        assert ignored.returncode == 0, name


def test_walker_refuses_a_test_identity_s_name_and_ill_formed_arguments(tmp_path):
    for i, argv in enumerate(
        (("Ana", ROLE, INSTANCE), ("Bot", ROLE, INSTANCE), ("", ROLE, INSTANCE), (NAME, ROLE))
        + ((NAME, "Bad Role", INSTANCE), (NAME, ROLE, "../x"), ("x;rm", ROLE, INSTANCE))
    ):
        done, run = walked(tmp_path / str(i), *argv)
        assert done.returncode == 2 and "walker.sh:" in done.stderr, (argv, done)
        assert not run.exists(), argv


def test_up_lays_the_walker_form_and_writes_the_run_s_binding_file_only_with_a_walker(tmp_path):
    done, calls, run = upped(tmp_path, "--entries", "ant")
    assert done.returncode == 0 and "compose.walker.yaml" not in calls, (done.stderr, calls)
    assert not (run / "bindings.json").exists()  # the shipped form, as before
    walked(tmp_path, NAME, ROLE, INSTANCE)
    for argv, form in ((("--entries", "ant"), ENTRIES), ((), OPERATOR_DIR / "bindings.json")):
        done, calls, run = upped(tmp_path, *argv)
        assert done.returncode == 0, done.stderr
        laid = [w for w in calls.split() if w.endswith(".yaml")]
        assert laid[-1].endswith("/compose.walker.yaml"), calls  # laid over the form's own files
        person = {"instance": INSTANCE, "subject": SUBJECT, "actor": NAME, "role": ROLE}
        expected = [*rows_of(form), {**person, "clients": [f"{SUBJECT}-client"], "test": False}]
        assert rows_of(run / "bindings.json") == expected, argv
        assert NAME in done.stdout, done.stdout


def test_the_walker_form_reads_the_binding_walker_writes():
    assert WALKER_FORM.is_file(), f"{WALKER_FORM}: missing"
    service = yaml.safe_load(WALKER_FORM.read_text())["services"]["surface"]
    assert set(service["environment"]) == {config.BINDINGS_VARIABLE}
    assert service["environment"][config.BINDINGS_VARIABLE] == "/run/byoo-surface/bindings.json"
    header = WALKER_FORM.read_text().split("services:")[0]
    assert "up.sh writes" in header and "walker.sh writes" not in header, header
    compose = yaml.safe_load((ROOT / "deploy" / "compose.yaml").read_text())
    mounts = compose["services"]["surface"]["volumes"]
    assert "./disposable/run:/run/byoo-surface:ro" in mounts  # the runtime folder, read-only


def mode(path: Path) -> int:
    return stat.S_IMODE(path.stat().st_mode)


def test_the_service_side_holds_only_digests_and_the_harness_copy_is_private(
    disposable, tmp_path, monkeypatch
):
    done, run = walked(tmp_path, NAME, ROLE, INSTANCE)
    assert done.returncode == 0, done.stderr
    walker = printed_bearer(done)  # printed once, at start
    up, _, run = upped(tmp_path, "--entries", "ant", BYOO_DISPOSABLE_USERTEST="1")
    assert up.returncode == 0, up.stderr
    printed = dict(re.findall(r"^([a-z]+): ([A-Za-z0-9_-]{20,})$", up.stdout, re.MULTILINE))
    assert set(printed) == {*TESTS_SUBJECTS, *(r["subject"] for r in rows_of(USERTEST))}, up.stdout
    plain = [walker, *printed.values()]
    # The service side (the folder mounted into the container): digests only, read by the service's user.
    for name in ("walker.json", "bearers.json", "bindings.json"):
        text = (run / name).read_text()
        assert not [p for p in plain if p in text], f"{name} holds a bearer in plain text"
        assert mode(run / name) == 0o644, name
    assert sha256(walker) in (run / "walker.json").read_text()
    held = json.loads((run / "bearers.json").read_text())
    assert held["bearers"] == {sha256(v): who for who, v in printed.items()}
    # The harness's copy of the test bearers: a 0600 file in a 0700 folder; never the walker's bearer.
    harness = run.parent / "harness"
    copy = harness / "bearers.json"
    assert harness.is_dir() and mode(harness) == 0o700, "no private harness folder"
    assert mode(copy) == 0o600
    assert json.loads(copy.read_text())["bearers"] == {v: who for who, v in printed.items()}
    for path in (p for p in (*run.rglob("*"), copy) if p.is_file()):
        assert walker not in path.read_text(), f"{path.name} holds the walker's bearer"
    # The hook accepts exactly those bearers, comparing hex digests in constant time over every one.
    compared: list[tuple] = []
    real = hmac.compare_digest

    def recorded(a, b):
        compared.append((a, b))
        return real(a, b)

    monkeypatch.setattr(disposable.hmac, "compare_digest", recorded)
    hook = disposable.hook_from(run / "bearers.json")
    got = hook(walker)
    assert got is not None and not got.claim.marked and got.claim.subject == SUBJECT
    assert all(hook(v).claim.marked for v in printed.values())
    compared.clear()
    assert hook(printed["ana"]).claim.subject == "ana"
    assert len(compared) == len(printed) + 1, (
        compared
    )  # no early exit: which bearer failed is not shown
    for a, b in compared:
        assert all(
            re.fullmatch(r"[0-9a-f]{64}", str(x, "ascii") if isinstance(x, bytes) else x)
            for x in (a, b)
        ), (a, b)
    assert (
        hook(sha256(walker)) is None and hook(sha256(printed["ana"])) is None
    )  # a digest is no bearer


def bind_sources() -> list[Path]:
    """Every bind-mount source of the form's compose files, resolved against each file's folder. A source set
    at run time (the maker's own folder, `${...}`) is the maker's, never the form's runtime folder."""
    found = []
    for path in (ROOT / "deploy" / "compose.yaml", *sorted(DISPOSABLE.glob("compose*.yaml"))):
        for service in (yaml.safe_load(path.read_text()).get("services") or {}).values():
            for volume in service.get("volumes", []):
                if isinstance(volume, dict):
                    source = volume.get("source", "") if volume.get("type") == "bind" else ""
                else:
                    source = volume.split(":")[0] if volume.startswith((".", "/", "~")) else ""
                if source and "${" not in source:
                    found.append((path.parent / Path(source).expanduser()).resolve())
    return found


def test_the_harness_copy_is_outside_every_folder_the_containers_mount(tmp_path):
    done, _, run = upped(tmp_path, "--entries", "ant")
    assert done.returncode == 0, done.stderr
    (ana,) = re.findall(r"^ana: (\S+)$", done.stdout, re.MULTILINE)
    here = run.parent
    (copy,) = [p for p in here.rglob("*") if p.is_file() and ana in p.read_text()]
    assert mode(copy) == 0o600 and mode(copy.parent) == 0o700, copy
    real = (DISPOSABLE / copy.relative_to(here)).resolve()  # where up.sh writes it in the checkout
    sources = bind_sources()
    assert DISPOSABLE.resolve() / "run" in sources, sources  # the runtime folder the service reads
    assert not [s for s in sources if real.is_relative_to(s)], (real, sources)
    ignored = subprocess.run(["git", "check-ignore", "-q", str(real)], cwd=ROOT, check=False)
    assert ignored.returncode == 0, f"{real} is not ignored by git"


# ---- (G-a, G-c) the start check -----------------------------------------------------------------------


def test_two_unmarked_rows_refuse_the_start_naming_both(disposable, tmp_path):
    assert hasattr(disposable, "startup"), "the operator module has no start check"
    rows = [row("Ana", "ana", True), row(NAME, SUBJECT, False), row("Ada", "ada", False)]
    path = binding_file(tmp_path, rows)
    with pytest.raises(config.SettingsError) as refused:
        disposable.startup({config.BINDINGS_VARIABLE: str(path)}, io.StringIO(), tmp_path / "c")
    for named in (NAME, SUBJECT, "Ada", "ada"):
        assert named in str(refused.value), refused.value
    assert "Ana" not in str(refused.value)  # a test identity's row is not named


def test_a_missing_test_field_counts_as_unmarked_as_the_service_reads_it(disposable, tmp_path):
    assert hasattr(disposable, "startup"), "the operator module has no start check"
    bare = {k: v for k, v in row("Ada", "ada", True).items() if k != "test"}
    path = binding_file(tmp_path, [row(NAME, SUBJECT, False), bare])
    with pytest.raises(config.SettingsError, match="ada"):
        disposable.startup({config.BINDINGS_VARIABLE: str(path)}, io.StringIO(), tmp_path / "c")


def test_the_form_refuses_at_import_where_the_service_imports_its_hook(monkeypatch, tmp_path):
    path = binding_file(tmp_path, [row(NAME, SUBJECT, False), row("Ada", "ada", False)])
    monkeypatch.syspath_prepend(str(OPERATOR_DIR))
    monkeypatch.delitem(sys.modules, "byoo_disposable", raising=False)
    monkeypatch.setenv(config.BINDINGS_VARIABLE, str(path))
    try:
        with pytest.raises(config.SettingsError, match=SUBJECT):
            operator.named("byoo_disposable:hook")
    finally:
        sys.modules.pop("byoo_disposable", None)


def test_an_unmarked_row_in_a_committed_file_is_refused(disposable, tmp_path):
    assert hasattr(disposable, "startup"), "the operator module has no start check"
    committed = tmp_path / "operator"
    committed.mkdir()
    path = committed / "bindings.json"
    path.write_text(json.dumps({"bindings": [row(NAME, SUBJECT, False)]}))
    with pytest.raises(config.SettingsError, match="runtime folder"):
        disposable.startup({config.BINDINGS_VARIABLE: str(path)}, io.StringIO(), committed)


def test_one_unmarked_row_is_named_in_one_line_and_none_in_no_line(disposable, tmp_path):
    assert hasattr(disposable, "startup"), "the operator module has no start check"
    out = io.StringIO()
    path = binding_file(tmp_path, [row("Ana", "ana", True), row(NAME, SUBJECT, False)])
    got = disposable.startup({config.BINDINGS_VARIABLE: str(path)}, out, tmp_path / "c")
    assert got is not None and got["actor"] == NAME
    (line,) = out.getvalue().splitlines()
    assert NAME in line and SUBJECT in line and INSTANCE in line and "not a test identity" in line
    for environ in (
        {config.BINDINGS_VARIABLE: str(binding_file(tmp_path, [row("Ana", "ana", True)]))},
        {},
    ):
        quiet = io.StringIO()
        assert disposable.startup(environ, quiet, tmp_path / "c") is None
        assert quiet.getvalue() == "", environ
    for path in COMMITTED:  # every committed form starts with no line and no refusal
        quiet = io.StringIO()
        assert (
            disposable.startup({config.BINDINGS_VARIABLE: str(path)}, quiet, OPERATOR_DIR) is None
        )
        assert quiet.getvalue() == "", path


# ---- (G-d) the hook: every other claim stays marked --------------------------------------------------------


def test_the_walker_s_claim_lands_under_the_person_s_own_actor_and_the_rest_stay_marked(
    disposable, tmp_path
):
    done, run = walked(tmp_path, NAME, ROLE, INSTANCE)
    assert done.returncode == 0, done.stderr
    assert upped(tmp_path, "--entries", "ant")[0].returncode == 0
    bearer = printed_bearer(done)
    values = run / "bearers.json"
    bearers = digested({"b-ana": "ana", "b-bot": "bot"})
    values.write_text(json.dumps({"audience": "aud", "bearers": bearers}))
    hook = disposable.hook_from(values)
    walker, ana, bot = hook(bearer), hook("b-ana"), hook("b-bot")
    assert walker is not None, "the walker's bearer is not accepted"
    assert not walker.claim.marked and walker.claim.subject == SUBJECT and walker.audience == "aud"
    assert ana.claim.marked and bot.claim.marked and hook("b-unknown") is None
    bindings = operator.read_bindings(str(run / "bindings.json"), ISSUER)
    assert bindings.bind(walker.claim, INSTANCE).actor == NAME  # never `synthetic:`
    assert bindings.bind(ana.claim, INSTANCE).actor == SYNTHETIC + "Ana"
    # Test identities not allowed: the marked are refused as before; the person is not a test identity.
    refusing = operator.guarded(hook, False)
    assert refusing("b-ana") is None and refusing("b-bot") is None
    assert refusing(bearer) is not None
    (run / "walker.json").unlink()
    assert hook(bearer) is None and hook("b-ana").claim.marked  # no walker, no unmarked claim


def test_a_walker_file_naming_a_test_identity_never_unmarks_it(disposable, tmp_path):
    values = tmp_path / "bearers.json"
    values.write_text(json.dumps({"audience": "aud", "bearers": digested({"b-ana": "ana"})}))
    for subject in TESTS_SUBJECTS:
        walker = {"subject": subject, "actor": "X", "client": f"{subject}-client"}
        walker["bearer_sha256"] = sha256("w-1")
        (tmp_path / "walker.json").write_text(json.dumps(walker))
        hook = disposable.hook_from(values)
        assert hook("w-1") is None, subject
        assert hook("b-ana").claim.marked, subject

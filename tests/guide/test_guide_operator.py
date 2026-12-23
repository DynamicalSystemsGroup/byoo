"""R-8 (WP8, unit W-C3; needs H-5, H-8, H-12, H-18): the operator's guide, `docs/guide/operator.md`, says only
what exists.

Every expectation is read from the code, the settings table and the deploy files, never from the guide:

- every setting the entry point reads is in the guide's table with its default, and the guide names no other
  `BYOO_` variable; the values the image sets are the ones the guide gives;
- every operation, refusal kind, grant, endpoint and file the guide names exists;
- the binding example is read by the service's own reader and binds as the guide says; the default grants are
  the guide's;
- the commands for backup and restore, taken from the guide, are run on a git store: the restored store reads
  the version and digest the instance had, and is also the way out of an outside change;
- two writers from one version, and an outside commit, answer as the guide says;
- every relative link resolves.

One test needs the disposable hosted form; it runs only when `BYOO_GUIDE_DISPOSABLE` names the address the form
is published on (for example `127.0.0.1:8443`) and `BYOO_GUIDE_DISPOSABLE_CA` the proxy's root certificate, and
skips otherwise.
"""

from __future__ import annotations

import http.client
import importlib.util
import os
import re
import shlex
import socket
import ssl
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
GUIDE = ROOT / "docs" / "guide" / "operator.md"
sys.path.insert(0, str(ROOT / "tests" / "surface"))

from byoo_surface.cli import local as cli_local
from byoo_surface.cli import main as cli_main
from byoo_surface.layer import identity, refusals, snapshot, wiring
from byoo_surface.layer import operations as ops
from byoo_surface.layer.refusals import Refused, SurfaceError, encode
from byoo_surface.mcp import operator, sdk
from byoo_surface.mcp.settings import OPTIONS
from byoo_surface.stores import git as gitstore
from byoo_surface.stores import outside
from byoo_surface.stores.git import GitStore
from entries_kit import crate
from surface_kit import ANA, BO, BOT, SEED, bindings_for, kind_installed, surface

from byoo.step import StepRefusalKind

TEXT = GUIDE.read_text()
INSTANCE = "crates-guide"


def _table() -> dict[str, str]:
    """The settings table: variable to its default cell."""
    rows = {}
    for line in TEXT.splitlines():
        m = re.match(r"\| `(BYOO_[A-Z_]+)` \| (.+?) \|", line)
        if m:
            rows[m.group(1)] = m.group(2)
    return rows


def _indented() -> list[str]:
    return [ln[4:] for ln in TEXT.splitlines() if ln.startswith("    ") and ln.strip()]


# ---- settings ----------------------------------------------------------------------------------------


def test_every_setting_the_entry_point_reads_is_in_the_table_with_its_default():
    table = _table()
    assert set(table) == {o.variable for o in OPTIONS}
    for o in OPTIONS:
        want = f"`{o.default}`" if o.default is not None else "unset"
        assert table[o.variable].startswith(want), (o.variable, table[o.variable], want)


def test_the_guide_names_no_variable_the_entry_point_does_not_read():
    from byoo_surface.mcp.identity import TOKEN_VARIABLE  # the client's, read by the remote mode

    named = set(re.findall(r"BYOO_[A-Z_]+", TEXT))
    assert named <= {o.variable for o in OPTIONS} | {TOKEN_VARIABLE}, named


def test_the_values_the_guide_gives_for_the_image_are_the_images():
    image = (ROOT / "deploy" / "Containerfile").read_text()
    for needle in ("BYOO_SURFACE_HTTP=1", "BYOO_SURFACE_HOST=0.0.0.0"):
        assert needle in image
    assert "BYOO_SURFACE_STORE=/var/lib/byoo-surface/store" in image
    assert "`/var/lib/byoo-surface/store`" in TEXT and "`0.0.0.0`" in TEXT


def test_the_stated_limits_are_the_code_s():
    from byoo_surface.mcp import settings
    from byoo_surface.mcp.oidc import KEY_GRACE

    assert settings.KEY_GRACE_CAP == 86400 and settings.KEY_GRACE_WARNING == 3600
    assert KEY_GRACE == 900
    assert "from 0 to 86400" in TEXT and "above 3600" in TEXT and "600 second" in TEXT


def test_the_start_line_begins_as_the_guide_says():
    assert "byoo-surface: instance" in (Path(operator.__file__).read_text()), (
        "the guide quotes the start line's beginning"
    )
    assert "`byoo-surface: instance`" in TEXT


# ---- operations, refusals, grants, endpoints ---------------------------------------------------------


def test_every_operation_the_guide_names_is_offered():
    offered = {s.name for s in wiring.specs()}
    named = set(re.findall(r"`(surface\.[a-z-]+)`", TEXT)) - {
        "surface.test"
    }  # the proxy's host name
    assert {"surface.start", "surface.snapshot", "surface.return", "surface.migrate"} <= named
    assert named <= offered, named - offered
    assert "surface.whoami" in offered  # the command `whoami` of the remote example
    assert "--service" in cli_main.global_options().format_help()


def test_every_refusal_kind_the_guide_names_exists():
    kinds = {
        v
        for mod in (refusals, outside)
        for v in vars(mod).values()
        if isinstance(v, str) and v.startswith("surface:")
    }
    named = set(re.findall(r"`(surface:[a-z-]+)`", TEXT))
    assert {
        "surface:unbound",
        "surface:not-granted",
        "surface:busy",
        "surface:version-moved",
        "surface:outside-change",
    } <= named
    assert named <= kinds, named - kinds
    assert StepRefusalKind.STATE_CHANGED.value == "state-changed"
    assert "`state-changed`" in TEXT and "`STATE_CHANGED`" in TEXT


def test_the_acts_outside_every_process_and_their_defaults_are_the_guide_s():
    assert identity.PERSON_BOUND == {"start", "return", "migrate"}
    assert identity.ANY_BOUND == {"snapshot"}
    assert outside.ADMIT_OUTSIDE == "admit-outside" and "`admit-outside`" in TEXT
    # the two acts that resolve an outside change are not operations of any adapter
    offered = {s.name for s in wiring.specs()}
    assert not [n for n in offered if "outside" in n or "written" in n]


def test_the_endpoints_are_the_services():
    assert sdk.READY_PATH == "/healthz" and sdk.PATH == "/mcp"
    paths = set(re.findall(r"`(?:GET )?(/[a-z]+)`", TEXT))
    assert paths == {"/healthz", "/mcp"}


# ---- files, commands, links --------------------------------------------------------------------------


def test_every_file_the_guide_names_exists_and_the_scripts_run():
    for path in set(re.findall(r"`((?:deploy|docs)/[A-Za-z0-9_./-]+?)`", TEXT)):
        assert (ROOT / path).exists(), path
    for script in ("up", "down", "reset"):
        p = ROOT / "deploy" / "disposable" / f"{script}.sh"
        assert os.access(p, os.X_OK), p
    for line in _indented():
        if line.startswith(("docker ", "deploy/")):
            assert line in (ROOT / "deploy" / "README.md").read_text(), line
    compose = (ROOT / "deploy" / "compose.yaml").read_text()
    assert "image: caddy:2.8.4-alpine" in compose
    up = (ROOT / "deploy" / "disposable" / "up.sh").read_text()
    assert "up: ${resource}" in up and 'resource="https://surface.test:8443/mcp"' in up
    assert "`up: https://surface.test:8443/mcp`" in TEXT
    for who in ("ana", "bo", "bot"):
        assert f'"{who}"' in up and f"`{who}`" in TEXT
    assert "crates-1" in compose and "BYOO_SURFACE_ENTRY: crates" in compose


def test_every_relative_link_resolves_and_the_guide_has_no_anchor_links():
    links = re.findall(r"\]\(([^)]+)\)", TEXT)
    assert links
    for link in links:
        assert not link.startswith(("http:", "https:", "#")), link
        assert "#" not in link, link
        assert (GUIDE.parent / link).resolve().exists(), link


# ---- identities --------------------------------------------------------------------------------------


def _binding_examples() -> list[str]:
    """Each indented block of the guide that begins `{"bindings"`."""
    blocks, current = [], None
    for ln in TEXT.splitlines():
        if ln.startswith('    {"bindings"'):
            current = [ln]
        elif current is not None and ln.startswith("    "):
            current.append(ln)
        elif current is not None:
            blocks.append("\n".join(current))
            current = None
    return blocks


def test_the_binding_examples_are_read_by_the_service_and_bind_as_the_guide_says(tmp_path):
    one, several = _binding_examples()
    assert one.count("\n") <= 4  # the operator's own file is a few lines
    issuer = "https://issuer.example.test"
    path = tmp_path / "one.json"
    path.write_text(one)
    mine = operator.read_bindings(str(path), issuer)
    got = mine.bind(identity.Claim(issuer, "me", "my-client"), "instance-1")
    assert (got.actor, got.role, got.test) == ("Me", "keeper", False)
    for claim in (
        identity.Claim(issuer, "me", "other-client"),
        identity.Claim(issuer, "you", "my-client"),
    ):
        with pytest.raises(Exception) as err:
            mine.bind(claim, "instance-1")
        assert err.value.error.kind == refusals.UNBOUND
    with pytest.raises(Exception) as err:  # no binding file at all, and an empty one: unbound
        operator.read_bindings(None, issuer).bind(
            identity.Claim(issuer, "me", "my-client"), "instance-1"
        )
    assert err.value.error.kind == refusals.UNBOUND
    # the capabilities line is read, by the hosted reader and by the command line's local one
    assert got.capabilities == {"start", "snapshot", "return", "migrate", "admit-outside"}
    assert got.may("admit-outside", None) and got.may("return", None)
    local = cli_local.read_bindings(str(tmp_path / "one.json")).bind(
        identity.Claim(identity.LOCAL, "me"), "instance-1"
    )
    assert (local.actor, local.role) == ("Me", "keeper")
    assert "admit-outside" in local.capabilities and "return" in local.capabilities
    path = tmp_path / "bindings.json"
    path.write_text(several)
    bindings = operator.read_bindings(str(path), issuer)
    got = bindings.bind(identity.Claim(issuer, "ana", "ana-client"), "instance-1")
    assert (got.actor, got.role, got.test) == ("Ana", "keeper", False)
    with pytest.raises(Exception) as err:
        bindings.bind(identity.Claim(issuer, "ana", "bot-client"), "instance-1")
    assert err.value.error.kind == refusals.UNBOUND
    with pytest.raises(Exception) as err:
        bindings.bind(identity.Claim(issuer, "bo", "ana-client"), "instance-1")
    assert err.value.error.kind == refusals.UNBOUND
    for name in ("BYOO_SURFACE_BINDINGS", "--bindings"):  # where it is given
        assert name in TEXT
    assert "--bindings" in cli_main.global_options().format_help()
    # a capabilities list replaces the defaults, as the guide says
    row = identity.Binding(
        "i",
        "x",
        "s",
        "S",
        "robot",
        capabilities=frozenset({"start", "snapshot", "return", "migrate"}),
    )
    assert identity.Bound(identity.Claim("x", "s"), "i", "S", "robot", row.capabilities, False).may(
        "start", None
    )


def _crates(store):
    return surface(kind_installed("crates"), bindings=bindings_for("crates", INSTANCE), store=store)


def _started(store):
    s = _crates(store)
    got = ops.start(s.session(ANA, INSTANCE), "crates", "the first state", SEED["crates"])
    assert isinstance(got, ops.Admitted), got
    return s


def test_by_default_a_person_may_start_and_an_agent_may_only_snapshot(tmp_path):
    s = _started(GitStore(tmp_path / "store"))
    process = s.registry.accepted("crates").installed.pairing.process
    ana, bot = (s.bindings.bind(c, INSTANCE) for c in (ANA, BOT))
    assert [ana.may(a, process) for a in ("start", "snapshot", "return", "migrate")] == [True] * 4
    assert [bot.may(a, process) for a in ("start", "snapshot", "return", "migrate")] == [
        False,
        True,
        False,
        False,
    ]
    fresh = surface(
        kind_installed("crates"),
        bindings=bindings_for("crates", "fresh"),
        store=GitStore(tmp_path / "s2"),
    )
    refused = ops.start(fresh.session(BOT, "fresh"), "crates", "no", SEED["crates"])
    assert isinstance(refused, SurfaceError) and refused.kind == "surface:not-granted", refused


# ---- collective use ----------------------------------------------------------------------------------


def test_two_writers_from_one_version_the_second_gets_state_changed_with_the_acts_since(tmp_path):
    root = tmp_path / "store"
    a, b = _started(GitStore(root)), _crates(GitStore(root))
    ana, bo = a.session(ANA, INSTANCE), b.session(BO, INSTANCE)
    t_ana = ops.act(ana, "pack", "trial", None, {}, {"name": "c5", "crate": crate()})
    t_bo = ops.act(bo, "pack", "trial", None, {}, {"name": "c6", "crate": crate()})
    assert isinstance(ops.act(ana, "pack", "land", t_ana.handle, {}, None), ops.Landed)
    second = ops.act(bo, "pack", "land", t_bo.handle, {}, None)
    assert isinstance(second, Refused), second
    out = encode(second)
    assert out["outcome"] == "refused" and out["kind"] == "state-changed"
    assert "new trial" in out["required"]
    assert [(x["action"], x["actor"]) for x in out["since"]] == [("pack", "Ana")]
    assert "c6" not in ops.state(bo).records  # nothing of his was written
    again = ops.act(bo, "pack", "trial", None, {}, {"name": "c6", "crate": crate()})
    assert isinstance(ops.act(bo, "pack", "land", again.handle, {}, None), ops.Landed)


def _env(tmp: Path) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(
        GIT_CONFIG_GLOBAL=os.devnull,
        GIT_CONFIG_NOSYSTEM="1",
        GIT_AUTHOR_NAME="Outsider",
        GIT_AUTHOR_EMAIL="outsider@outside.invalid",
        GIT_COMMITTER_NAME="Outsider",
        GIT_COMMITTER_EMAIL="outsider@outside.invalid",
        HOME=str(tmp),
    )
    return env


def _git(env, *args, cwd=None):
    return subprocess.run(
        ["git", *args], cwd=cwd, env=env, check=True, capture_output=True, text=True
    )


def _repository(store: GitStore) -> Path:
    return store.repository(INSTANCE).path


def _outside_commit(repo: Path, tmp: Path) -> None:
    env, work = _env(tmp), tmp / "outsider"
    _git(env, "clone", "-q", str(repo), str(work))
    _git(env, "commit", "-q", "--allow-empty", "-m", "an edit made outside", cwd=work)
    _git(env, "push", "-q", "origin", "HEAD:" + gitstore.STATE_REF, cwd=work)


def _is_outside(got) -> bool:
    return isinstance(got, SurfaceError) and got.kind == "surface:outside-change"


def _guide_command(prefix: str) -> str:
    (line,) = [ln for ln in _indented() if ln.startswith(prefix)]
    return line


def _run_guide(line: str, placeholders: dict[str, Path]) -> None:
    words = [placeholders.get(w, w) for w in shlex.split(line)]
    assert words[0] == "git"
    subprocess.run([str(w) for w in words], check=True, capture_output=True, env=_env(Path.home()))


def test_an_outside_commit_ends_every_read_and_write_until_a_backup_is_restored(tmp_path):
    root = tmp_path / "store"
    store = GitStore(root)
    s = _started(store)
    ana = s.session(ANA, INSTANCE)
    assert isinstance(snapshot.snapshot(ana, "first", "before the changes"), ops.Admitted)
    before = ops.state(ana)
    repo = _repository(store)

    # the guide's backup command, on this store
    assert re.fullmatch(rf"{INSTANCE}-[0-9a-f]{{12}}\.git", repo.name), repo.name
    bundle = tmp_path / "backup.bundle"
    _run_guide(
        _guide_command("git -C"),
        {"STORE/INSTANCE_REPOSITORY": repo, "BACKUP_FILE": bundle},
    )
    assert bundle.exists()

    _outside_commit(repo, tmp_path)
    after = _crates(GitStore(root)).session(ANA, INSTANCE)
    assert _is_outside(ops.state(after))
    assert _is_outside(snapshot.snapshot(after, "second", "on top of it"))

    # the guide's restore command: into an empty store, then read what the instance had
    restored = tmp_path / "restored"
    restored.mkdir()
    _run_guide(
        _guide_command("git clone --mirror"),
        {"BACKUP_FILE": bundle, "STORE/INSTANCE_REPOSITORY": restored / repo.name},
    )
    back = _crates(GitStore(restored)).session(ANA, INSTANCE)
    got = ops.state(back)
    assert (got.version, got.digest) == (before.version, before.digest)
    assert [s.name for s in snapshot.snapshots(back)] == ["first"]
    again = snapshot.snapshot(back, "second", "the restored instance takes writes")
    assert isinstance(again, ops.Admitted), again


# ---- the disposable hosted form ----------------------------------------------------------------------

ADDRESS = os.environ.get("BYOO_GUIDE_DISPOSABLE")
ROOT_CERT = os.environ.get(
    "BYOO_GUIDE_DISPOSABLE_CA"
)  # the proxy's root.crt, copied out as deploy/README.md says


@pytest.mark.skipif(
    not (ADDRESS and ROOT_CERT),
    reason="BYOO_GUIDE_DISPOSABLE and BYOO_GUIDE_DISPOSABLE_CA name no running disposable form",
)
def test_the_running_disposable_form_answers_as_the_guide_says():
    host, _, port = ADDRESS.rpartition(":")
    context = ssl.create_default_context(cafile=ROOT_CERT)  # the proxy's own local authority

    def get(path: str):
        raw = socket.create_connection((host, int(port)), timeout=10)
        conn = http.client.HTTPSConnection("surface.test", int(port), context=context)
        conn.sock = context.wrap_socket(raw, server_hostname="surface.test")
        conn.request("GET", path, headers={"Host": f"surface.test:{port}"})
        resp = conn.getresponse()
        body = resp.read()
        return resp.status, body, resp.getheader("WWW-Authenticate")

    status, body, _ = get("/healthz")
    assert (status, body) == (200, b"")
    status, _, challenge = get("/mcp")
    assert status == 401 and challenge


def test_a_started_instance_refuses_another_entry_name_as_the_guide_says(tmp_path):
    from byoo_surface.mcp.server import Service

    s = _started(GitStore(tmp_path / "store"))
    assert Service(s, INSTANCE, None).entry == "crates"  # unset: the instance's own
    assert Service(s, INSTANCE, "crates").entry == "crates"
    with pytest.raises(ValueError, match="runs under .*crates.*, not .*ant"):
        Service(s, INSTANCE, "ant")
    assert "runs under Y, not Z" in TEXT and "surface.migrate" in TEXT


def test_the_hosted_try_out_says_there_is_no_mode_without_a_provider():
    assert "no mode of the hosted service without an identity provider" in TEXT
    assert "BYOO_SURFACE_TOKEN_HOOK" in TEXT
    hook = (ROOT / "deploy" / "disposable" / "operator" / "byoo_disposable.py").read_text()
    assert "def hook" in hook  # the shipped hook is the disposable form's
    for env in ("hosted.env", "Containerfile"):
        assert "TOKEN_HOOK=" not in (ROOT / "deploy" / env).read_text().replace(" ", "")


def test_the_image_build_is_said_the_same_way_in_the_guide_and_the_deploy_records():
    build = "docker compose --file deploy/compose.yaml build"
    for text in (
        TEXT,
        (ROOT / "deploy" / "README.md").read_text(),
        (ROOT / "docs" / "surface" / "readiness.md").read_text(),
    ):
        assert build in text
        assert "docker build" not in text


def _outside_commands() -> list[list[str]]:
    return [
        shlex.split(ln)
        for ln in _indented()
        if ln.startswith("byoo-surface ") and ("admit-outside" in ln or "--outside" in ln)
    ]


def test_the_outside_commands_name_only_options_the_command_line_declares():
    commands = _outside_commands()
    assert len(commands) == 2
    globals_ = {o for a in cli_main.global_options()._actions for o in a.option_strings}
    for words in commands:
        at = next(i for i, w in enumerate(words) if w in ("admit-outside", "return"))
        before = [w for w in words[1:at] if w.startswith("--")]
        assert before and set(before) <= globals_, before
        assert {"--installed", "--store", "--instance", "--bindings", "--actor"} <= set(before)


@pytest.mark.skipif(
    importlib.util.find_spec("byoo_surface.cli.outside") is None,
    reason="the local outside commands (unit U26) are not in this tree yet",
)
def test_the_outside_commands_are_accepted_by_the_commands_own_parser():
    import argparse

    from byoo_surface.cli import outside as cli_outside

    for words in _outside_commands():
        at = next(i for i, w in enumerate(words) if w in ("admit-outside", "return"))
        got = cli_outside.asked(words[at:], argparse.ArgumentParser)
        assert got is not None and got.justification
    assert cli_outside.ADMIT == "admit-outside"

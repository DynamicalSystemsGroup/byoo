"""One real person on the disposable hosted form, with guardrails on the test-identity marking (protocol 3).

The disposable form's token hook marks every claim of its three test identities, so their acts land under a
`synthetic:` actor. A walker (a real person acting under their own identity) is added for one walk by an
operator step, `deploy/disposable/walker.sh NAME ROLE INSTANCE`, which writes the person's binding row and
throwaway bearer into the runtime folder that git ignores, never into a committed file. The guardrails:

- the form takes at most one binding row that is not a test identity, and refuses to start with two or more,
  naming them; such a row is refused in a committed binding file too;
- every committed binding file binds test identities only;
- at start the form writes one line naming the unmarked actor, and none when every row is a test identity;
- every other claim stays marked, and test identities are refused as before when they are not allowed; the
  walker's claim lands under the person's own actor.

The hook and the start check are Python, called here directly; walker.sh runs on a copy of the form's files.
"""

from __future__ import annotations

import importlib
import io
import json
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
TESTS_SUBJECTS = ("ana", "bo", "bot")
NAME, ROLE, INSTANCE = "Grace Hopper", "ethnographer", "ant-1"
SUBJECT = "grace-hopper"


@pytest.fixture
def disposable(monkeypatch):
    """The operator module, imported afresh with no binding file named, given back afterwards."""
    monkeypatch.syspath_prepend(str(OPERATOR_DIR))
    monkeypatch.delitem(sys.modules, "byoo_disposable", raising=False)
    monkeypatch.delenv(config.BINDINGS_VARIABLE, raising=False)
    module = importlib.import_module("byoo_disposable")
    yield module
    sys.modules.pop("byoo_disposable", None)


def walked(tmp_path: Path, *argv: str) -> tuple[subprocess.CompletedProcess, Path]:
    """A copy of walker.sh run beside copies of the committed binding files: its result and runtime folder."""
    assert WALKER_SH.is_file(), f"{WALKER_SH}: missing"
    here = tmp_path / "deploy" / "disposable"
    (here / "operator").mkdir(parents=True)
    script = here / "walker.sh"
    script.write_text(WALKER_SH.read_text())
    for path in COMMITTED:
        (here / "operator" / path.name).write_text(path.read_text())
    done = subprocess.run(
        ["bash", str(script), *argv], capture_output=True, text=True, timeout=60, check=False
    )
    return done, here / "run"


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
    assert (held["subject"], held["actor"], held["client"]) == (SUBJECT, NAME, f"{SUBJECT}-client")
    assert len(held["bearer"]) >= 32 and held["bearer"] in done.stdout
    rows = json.loads((run / "bindings.json").read_text())["bindings"]
    committed = [r for p in COMMITTED for r in json.loads(p.read_text())["bindings"]]
    unmarked = [r for r in rows if r.get("test") is not True]
    assert unmarked == [
        {
            "instance": INSTANCE,
            "subject": SUBJECT,
            "actor": NAME,
            "role": ROLE,
            "clients": [f"{SUBJECT}-client"],
            "test": False,
        }
    ]
    assert [r for r in rows if r.get("test") is True] == committed  # every other row as committed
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


def test_the_walker_form_reads_the_binding_walker_writes():
    assert WALKER_FORM.is_file(), f"{WALKER_FORM}: missing"
    service = yaml.safe_load(WALKER_FORM.read_text())["services"]["surface"]
    assert set(service["environment"]) == {config.BINDINGS_VARIABLE}
    assert service["environment"][config.BINDINGS_VARIABLE] == "/run/byoo-surface/bindings.json"
    compose = yaml.safe_load((ROOT / "deploy" / "compose.yaml").read_text())
    mounts = compose["services"]["surface"]["volumes"]
    assert "./disposable/run:/run/byoo-surface:ro" in mounts  # the runtime folder, read-only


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
    bearer = json.loads((run / "walker.json").read_text())["bearer"]
    values = run / "bearers.json"
    values.write_text(json.dumps({"audience": "aud", "bearers": {"b-ana": "ana", "b-bot": "bot"}}))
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
    values.write_text(json.dumps({"audience": "aud", "bearers": {"b-ana": "ana"}}))
    for subject in TESTS_SUBJECTS:
        walker = {"subject": subject, "actor": "X", "client": f"{subject}-client", "bearer": "w-1"}
        (tmp_path / "walker.json").write_text(json.dumps(walker))
        hook = disposable.hook_from(values)
        assert hook("w-1") is None, subject
        assert hook("b-ana").claim.marked, subject

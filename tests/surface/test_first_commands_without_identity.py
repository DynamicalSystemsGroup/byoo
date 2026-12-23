"""The first commands of a user work with no identity set up (the local form's defaults).

Every row runs the installed `byoo-surface` as a subprocess in a fresh temporary directory, with only the
settings a user gives: `--installed ant` or `scat` (by name), `--store DIR`, `--instance`, and where a row says
so a binding file or `BYOO_ACTOR`. No row passes a binding file, an actor or an instance unless it says so.
Nothing here imports a kit: the entries are the ones the distributions ship.

* `entries`, `attributes --entry` and `describe --entry` read the installed pairings alone: they need no
  `--actor`, no `--bindings`, no `--instance` and no store.
* With no binding file the local form binds the actor (the operating-system user unless `--actor` or
  `BYOO_ACTOR` says otherwise) on any instance, in a person role of the pairing: a first user starts an
  instance, acts, reads the state and the data product with no file; the log records the user as the actor
  and the role the act was made in.
* The default grant includes `admit-outside` and `return`: the first user admits or returns an outside change.
* A binding file given replaces the default entirely: another user, another instance, or an act the file does
  not grant, is refused as before. The hosted form never defaults an identity.
* The role of an act, for a pairing with several person roles, is the first the pairing's permissions let take
  it (`Session.role_for`).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
from byoo_surface.layer.identity import LOCAL, Bindings, Bound, Claim
from byoo_surface.layer.refusals import Stop
from byoo_surface.layer.session import Session
from byoo_surface.mcp import operator

from byoo.process import PermissionRule

BIN = Path(sys.executable).parent
USER = "ada"
INSTANCE = "demo"
KEYCARD = "https://w3id.org/ant/cases/hotel-keys/actant/keycard"
FOB = "https://w3id.org/ant/cases/hotel-keys/actant/fob"
LABEL = "Weighted brass fob"
START = ("start", "--entry", "ant", "--justification", "first visit", "--seed", "hotel-keys")
RESULT, REFUSED, ERROR = 0, 3, 4


def _environment(**given: str) -> dict[str, str]:
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith(("BYOO_", "GIT_")) and k not in ("USER", "LNAME", "USERNAME")
    }
    env["LOGNAME"] = USER  # the operating-system user's name, as getpass reads it
    env.update(given)
    return env


@pytest.fixture
def home(tmp_path):
    work = tmp_path / "work"
    work.mkdir()
    return work


def surface(home, *argv, env=None, store=None):
    """`byoo-surface` as a user runs it in `home`: the arguments as given, and `--json`."""
    place = ["--store", str(store)] if store is not None else []
    done = subprocess.run(
        [str(BIN / "byoo-surface"), *place, "--json", *argv],
        cwd=home,
        env=_environment(**(env or {})),
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert "Traceback" not in done.stderr + done.stdout, done.stderr
    return done


def said(done):
    return json.loads(done.stdout)


def value(done):
    assert done.returncode == RESULT, (done.returncode, done.stdout, done.stderr)
    got = said(done)
    assert got["outcome"] == "result", got
    return got["value"]


def kind_of(done, status):
    got = said(done)
    assert done.returncode == status, (done.returncode, done.stdout, done.stderr)
    return got["kind"]


# ---- the views of the installed pairings need no identity


@pytest.mark.parametrize("name", ["ant", "scat"])
def test_entries_attributes_and_describe_need_nothing_but_the_installed_name(home, name):
    entries = value(surface(home, "--installed", name, "entries"))
    assert [(e["name"], e["accepted"]) for e in entries] == [(name, True)]
    stated = value(surface(home, "--installed", name, "attributes", "--entry", name))
    assert stated["entry"] == name
    described = value(surface(home, "--installed", name, "describe", "--entry", name))
    assert described["entry"] == name and described["operations"]


def test_the_views_work_with_both_entries_and_in_the_text_form(home):
    done = surface(home, "--installed", "ant", "--installed", "scat", "entries")
    assert sorted(e["name"] for e in value(done)) == ["ant", "scat"]
    plain = subprocess.run(
        [str(BIN / "byoo-surface"), "--installed", "ant", "entries"],
        cwd=home,
        env=_environment(),
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert plain.returncode == RESULT and "name: ant" in plain.stdout, plain.stderr


def test_a_view_of_an_entry_not_installed_is_still_refused_by_name(home):
    done = surface(home, "--installed", "ant", "attributes", "--entry", "scat")
    assert kind_of(done, ERROR) == "surface:not-installed"


# ---- a first user, with no binding file


def test_a_first_user_goes_from_start_to_a_product_with_no_binding_file(home):
    store = home / "store"
    run = lambda *a, **k: surface(
        home, "--installed", "ant", "--instance", INSTANCE, *a, store=store, **k
    )
    started = value(run(*START))
    assert (started["entry"]["actor"], started["entry"]["role"]) == (USER, "ethnographer")
    who = value(run("whoami"))
    assert (who["actor"], who["role"]) == (USER, "ethnographer")
    record = {"type": "Actant", "fields": {"label": ["Key card"], "description": ["A card"]}}
    landed = value(
        run(
            "act",
            "create_record",
            "--mode",
            "land",
            "--params",
            json.dumps({"name": KEYCARD, "record": record}),
        )
    )
    assert (landed["landing"]["entry"]["actor"], landed["landing"]["entry"]["role"]) == (
        USER,
        "ethnographer",
    )
    assert KEYCARD in value(run("state"))["records"]
    trajectory = value(run("trajectory"))["entries"]
    assert [(e["action"], e["actor"], e["role"]) for e in trajectory][-1] == (
        "create_record",
        USER,
        "ethnographer",
    )
    product = value(run("product"))
    assert product["built"] is True
    folder = Path(product["folder"]) / INSTANCE / "current"
    assert "Key card" in (folder / "product.md").read_text()
    assert "Key card" in (folder / "product.ttl").read_text()


def test_the_actor_comes_from_the_option_or_the_environment_before_the_os_user(home):
    run = lambda *a, **k: surface(home, "--installed", "ant", "--instance", INSTANCE, *a, **k)
    named = value(run("--actor", "bo", "whoami"))
    assert named["actor"] == "bo"
    from_env = value(run("whoami", env={"BYOO_ACTOR": "cy"}))
    assert from_env["actor"] == "cy"
    both = value(run("--actor", "bo", "whoami", env={"BYOO_ACTOR": "cy"}))
    assert both["actor"] == "bo"
    assert value(run("whoami"))["actor"] == USER


def test_a_scat_first_user_is_bound_in_the_first_person_role_and_starts_with_no_file(home):
    run = lambda *a: surface(
        home, "--installed", "scat", "--instance", "study", *a, store=home / "store"
    )
    started = value(run("start", "--entry", "scat", "--justification", "first"))
    assert (started["entry"]["actor"], started["entry"]["role"]) == (USER, "coder")
    assert value(run("whoami"))["role"] == "coder"


# ---- an outside change: the default grant


def git(*args, cwd=None):
    env = _environment(
        GIT_CONFIG_GLOBAL=os.devnull,
        GIT_CONFIG_NOSYSTEM="1",
        GIT_AUTHOR_NAME="Mallory",
        GIT_AUTHOR_EMAIL="mallory@outside.invalid",
        GIT_COMMITTER_NAME="Mallory",
        GIT_COMMITTER_EMAIL="mallory@outside.invalid",
    )
    return subprocess.run(
        ["git", *args], cwd=cwd, env=env, check=True, capture_output=True, text=True
    ).stdout.strip()


def outside_relabel(home, store, label):
    """Another program changes the label of the fob in a clone of the instance's repository and pushes."""
    repo = next(store.glob("*.git"))
    work = home / f"outsider-{len(list(home.glob('outsider-*')))}"
    git("clone", "-q", str(repo), str(work))
    path = work / "form/cases/hotel-keys/perspectives/_default/actant.ttl"
    held = path.read_text()
    assert LABEL in held
    path.write_text(held.replace(LABEL, label))
    git("add", "-A", cwd=work)
    git("commit", "-q", "-m", "an edit made outside", cwd=work)
    git("push", "-q", "origin", "HEAD:refs/heads/state", cwd=work)


def label_of(run):
    return value(run("state"))["records"][FOB]["fields"]["label"]


@pytest.fixture
def started(home):
    store = home / "store"

    def run(*argv, bindings=None, env=None):
        more = ["--bindings", str(bindings)] if bindings is not None else []
        return surface(
            home, "--installed", "ant", "--instance", INSTANCE, *more, *argv, store=store, env=env
        )

    value(run(*START))
    run.store, run.home = store, home
    return run


def test_admit_outside_works_with_the_default_binding_and_records_the_user(started):
    outside_relabel(started.home, started.store, "Heavy brass fob")
    assert kind_of(started("state"), ERROR) == "surface:outside-change"
    admitted = value(started("admit-outside", "--justification", "relabelled by hand"))
    assert admitted["entry"]["action"] == "@admit-outside"
    assert (admitted["entry"]["actor"], admitted["entry"]["role"]) == (USER, "ethnographer")
    assert label_of(started) == ["Heavy brass fob"]


def test_return_outside_works_with_the_default_binding(started):
    outside_relabel(started.home, started.store, "Heavy brass fob")
    returned = value(started("return", "--outside", "--justification", "the hand edit was wrong"))
    assert (returned["entry"]["actor"], returned["entry"]["role"]) == (USER, "ethnographer")
    assert label_of(started) == [LABEL]


# ---- a binding file given replaces the default entirely


def write_bindings(home, *rows):
    path = home / "bindings.json"
    path.write_text(json.dumps({"bindings": list(rows)}))
    return path


def row(subject, instance=INSTANCE, **more):
    return {
        "instance": instance,
        "subject": subject,
        "actor": subject,
        "role": "ethnographer",
        **more,
    }


def test_a_given_file_replaces_the_default_a_user_it_does_not_name_is_refused(started):
    given = write_bindings(started.home, row("ana"))
    for argv in (("whoami",), ("state",), ("act", "verify", "--mode", "land")):
        assert kind_of(started(*argv, bindings=given), ERROR) == "surface:unbound"
    assert value(started("--actor", "ana", "whoami", bindings=given))["actor"] == "ana"
    assert value(started("--actor", "ana", "state", bindings=given))["records"]
    assert kind_of(started("--actor", "ada", "whoami", bindings=given), ERROR) == "surface:unbound"


def test_a_given_file_binds_only_the_instances_it_names(started):
    given = write_bindings(started.home, row("ana", "elsewhere"))
    done = surface(
        started.home, "--installed", "ant", "--instance", INSTANCE, "--actor", "ana",
        "--bindings", str(given), "whoami", store=started.store,
    )  # fmt: skip
    assert kind_of(done, ERROR) == "surface:unbound"


def test_a_given_file_grants_what_it_says_not_the_defaults_grant(started):
    outside_relabel(started.home, started.store, "Heavy brass fob")
    given = write_bindings(started.home, row("ana", capabilities=["start", "snapshot"]))
    done = started("--actor", "ana", "admit-outside", "--justification", "no grant", bindings=given)
    assert kind_of(done, ERROR) == "surface:not-granted"
    assert (
        kind_of(
            started(
                "--actor", "ana", "return", "--outside", "--justification", "no", bindings=given
            ),
            ERROR,
        )
        == "surface:not-granted"
    )
    # the default grants it: the same change is admitted by the user the file does not name, with no file
    assert (
        value(started("admit-outside", "--justification", "by the default"))["entry"]["actor"]
        == USER
    )


# ---- the hosted form never defaults an identity


def test_the_hosted_form_with_no_bindings_is_refused_at_start(home):
    ran = subprocess.run(
        [
            sys.executable,
            "-m",
            "byoo_surface.mcp",
            "--http",
            "--installed",
            "ant",
            "--instance",
            INSTANCE,
            "--entry",
            "ant",
            "--store",
            str(home / "store"),
            "--resource",
            "http://localhost:8000/mcp",
            "--issuer",
            "http://localhost:9000",
        ],
        cwd=home,
        env=_environment(),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert ran.returncode == 2 and "binding file" in ran.stderr, (ran.returncode, ran.stderr)
    assert "Traceback" not in ran.stderr


def test_the_hosted_bindings_hold_no_default_and_refuse_a_local_claim():
    bindings = operator.read_bindings(None, "https://issuer.example")
    assert isinstance(bindings, Bindings) and bindings.local_default is None
    with pytest.raises(Stop) as refused:
        bindings.bind(Claim(LOCAL, USER), INSTANCE)
    assert refused.value.error.kind == "surface:unbound"


# ---- how a role is chosen when the pairing has several person roles


def _session_with(roles, rules):
    process = SimpleNamespace(permissions=rules)
    entry = SimpleNamespace(installed=SimpleNamespace(pairing=SimpleNamespace(process=process)))
    bound = Bound(Claim(LOCAL, USER), INSTANCE, USER, roles[0], None, False, roles, True)
    return SimpleNamespace(bound=bound, entry=lambda: entry)


def test_the_role_of_an_act_is_the_first_person_role_its_permissions_allow():
    deny = PermissionRule("coder", "approve", allow=False, reason="a second person approves")
    session = _session_with(("coder", "organiser"), (deny,))
    assert Session.role_for(session, "approve") == "organiser"
    assert Session.role_for(session, "code") == "coder"
    only = PermissionRule("organiser", "plan", allow=True, reason="the organiser plans")
    assert Session.role_for(_session_with(("coder", "organiser"), (only,)), "plan") == "organiser"


def test_no_role_that_is_allowed_leaves_the_first_for_the_base_to_refuse():
    rules = tuple(
        PermissionRule(r, "approve", allow=False, reason="no") for r in ("coder", "organiser")
    )
    assert Session.role_for(_session_with(("coder", "organiser"), rules), "approve") == "coder"

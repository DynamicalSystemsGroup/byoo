"""ANT's entry is an installable bundle found by name: `byoo-surface --installed ant` (and
`BYOO_SURFACE_INSTALLED=ant`, and the hosted `python -m byoo_surface.mcp --installed ant`) resolves the name
through the entry-point group `byoo_surface.entries` that the `byoo-ant` distribution declares.

Every check runs the installed command as a subprocess in a fresh temporary directory, with only the settings
a user gives (the installed entry, the instance, `BYOO_ACTOR`, a binding file) and reads what the user sees.
Nothing here imports a kit or builds a bundle: the entry is the one the distribution ships. The surface
itself imports no entry package.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

BIN = Path(sys.executable).parent
INSTANCE = "visit"
QUESTIONS = (
    "who acts, agents or people",
    "what a decision must carry to be admitted",
    "how deep review goes",
    "what is signed and by whom",
)


def _environment(**given: str) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("BYOO_")}
    env.update(given)
    return env


@pytest.fixture
def home(tmp_path):
    """A fresh folder holding the binding file a user writes: one person, bound to the person role."""
    (tmp_path / "bindings.json").write_text(
        json.dumps(
            {
                "bindings": [
                    {
                        "instance": INSTANCE,
                        "subject": "ana",
                        "actor": "ana",
                        "role": "ethnographer",
                    }
                ]
            }
        )
    )
    return tmp_path


def surface(home, *args, installed=("ant",), env=None):
    """The `byoo-surface` console script, as a user runs it in `home`."""
    flags = [x for name in installed for x in ("--installed", name)]
    done = subprocess.run(
        [
            str(BIN / "byoo-surface"),
            *flags,
            "--instance",
            INSTANCE,
            "--bindings",
            str(home / "bindings.json"),
            "--json",
            *args,
        ],
        cwd=home,
        env=_environment(BYOO_ACTOR="ana", **(env or {})),
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    return done, json.loads(done.stdout) if done.stdout.strip() else None


def test_entries_lists_ant_accepted_and_names_the_versions_it_reads(home):
    done, out = surface(home, "entries")
    assert done.returncode == 0, done.stderr
    (ant,) = [e for e in out["value"] if e["name"] == "ant"]
    assert ant["accepted"] is True and ant["problems"] == [] and ant["reasons"] == []
    assert {"byoo-ant", "byoo", "process", "domain"} <= set(ant["versions"])
    assert all(v for v in ant["versions"].values())


def test_the_name_may_come_from_the_environment(home):
    done, out = surface(home, "entries", installed=(), env={"BYOO_SURFACE_INSTALLED": "ant"})
    assert done.returncode == 0, done.stderr
    assert [e["name"] for e in out["value"]] == ["ant"]
    assert out["value"][0]["accepted"] is True


def test_the_module_attribute_form_still_names_the_same_entry(home):
    done, out = surface(home, "entries", installed=("ant_entry.bundle:BUNDLE",))
    assert done.returncode == 0, done.stderr
    assert [(e["name"], e["accepted"]) for e in out["value"]] == [("ant", True)]


def test_attributes_shows_the_four_when_and_why_attributes(home):
    done, out = surface(home, "attributes", "--entry", "ant")
    assert done.returncode == 0, done.stderr
    assert out["value"]["entry"] == "ant"
    stated = out["value"]["attributes"]
    assert tuple(stated) == QUESTIONS
    for question in QUESTIONS:
        assert stated[question]["answer"].strip() and stated[question]["cites"], question


def test_start_creates_an_instance_from_the_entry_s_own_seed(home):
    done, out = surface(
        home, "start", "--entry", "ant", "--seed", "hotel-keys", "--justification", "first visit"
    )
    assert done.returncode == 0, done.stderr
    assert out["outcome"] == "result", out
    value = out["value"]
    assert value["entry"]["actor"] == "ana" and value["entry"]["role"] == "ethnographer"
    admission = next(r for r in value["records"] if r["name"] == "admission")
    made = json.loads(admission["content"])
    assert made["entry"] == "ant" and made["seed"] == "hotel-keys"
    assert made["made under"]["byoo-ant"], made
    # the seed is the entry's own worked case: its findings are the entry's own checks reading it
    assert value["entry"]["findings"], "the seed's own findings are shown"
    assert all(f["id"].startswith("ANT-") for f in value["entry"]["findings"])


def test_start_without_a_seed_names_none(home):
    done, out = surface(home, "start", "--entry", "ant", "--justification", "empty start")
    assert done.returncode == 0, done.stderr
    admission = next(r for r in out["value"]["records"] if r["name"] == "admission")
    assert json.loads(admission["content"])["seed"] is None


def test_a_seed_the_entry_does_not_supply_is_refused(home):
    done, out = surface(
        home, "start", "--entry", "ant", "--seed", "nothing", "--justification", "wrong seed"
    )
    assert done.returncode != 0 and out["outcome"] != "result", out


def test_a_name_not_found_is_refused_by_name_listing_the_names_found(home):
    done, out = surface(home, "entries", installed=("nonesuch",))
    assert done.returncode == 4, (done.returncode, out)
    assert out["kind"] == "surface:not-installed"
    assert "`nonesuch`" in out["found"] and "ant" in out["found"], out
    assert "\n" not in out["found"]


def test_the_hosted_form_resolves_the_same_name(home):
    argv = [
        sys.executable,
        "-m",
        "byoo_surface.mcp",
        "--store",
        str(home / "store"),
        "--bindings",
        str(home / "bindings.json"),
        "--instance",
        INSTANCE,
        "--entry",
        "ant",
    ]
    ran = subprocess.run(
        [*argv, "--installed", "ant"],
        cwd=home,
        env=_environment(),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert ran.returncode == 0, ran.stderr
    refused = subprocess.run(
        [*argv, "--installed", "nonesuch"],
        cwd=home,
        env=_environment(),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    assert refused.returncode == 2, refused.stderr
    assert "`nonesuch`" in refused.stderr and "ant" in refused.stderr, refused.stderr
    assert "Traceback" not in refused.stderr


def test_the_surface_imports_no_entry_package(tmp_path):
    code = (
        "import sys\n"
        "for name in ('ant_entry', 'scat_tools'):\n"
        "    sys.modules[name] = None\n"
        "import byoo_surface, byoo_surface.cli.main, byoo_surface.mcp.operator\n"
        "import byoo_surface.layer.discover\n"
        "from byoo_surface.layer.registry import Registry\n"
        "try:\n"
        "    Registry.load(['ant'])\n"
        "except ImportError:\n"
        "    print('ok')\n"
    )
    done = subprocess.run(
        [sys.executable, "-I", "-c", code],
        cwd=tmp_path,
        env=_environment(),
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert done.returncode == 0 and done.stdout.strip() == "ok", done.stderr

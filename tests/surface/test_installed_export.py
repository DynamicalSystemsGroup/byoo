"""A data product is reachable through the installed command: `export` and `product` (F-11).

Every row runs the console script as a subprocess in a fresh temporary directory with only the settings a user
gives: `--store`, `--export`, `--installed module:attribute` (the tests' own bundle, a file on `PYTHONPATH`: the
by-name form comes with the entry distributions), `--instance`, `--actor` and a binding file. A row checks what
the user sees on standard output and the status, and what is in the product folder.

* `describe` offers `export` and `product`; the command line has them as commands.
* With a store root the product folder is next to it (`<store>-products`) and never inside it; `--export DIR`
  or `BYOO_SURFACE_EXPORT` names another. `product` states the folder and the files, and they exist.
* Every landing rebuilds the product before the command returns: after the next act the manifest names the
  new version. `export` rebuilds now (after the product was lost or damaged outside the surface).
* No folder set (no store, no `--export`): `export` and `product` answer a named refusal, never silence.
* A folder that cannot be used (a file, under a file, unwritable, the store root or inside it) is a bounded
  refusal naming it before any command runs, and is left as it was.
* The hosted form attaches the exporter by the same function, from the same settings.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
SCRIPT = Path(sys.executable).parent / "byoo-surface"
BUNDLE = "surface_kit:CRATES"
ERROR_STATUS = 4
INSTANCE = "yard-1"
START = ("start", "--entry", "crates", "--justification", "first", "--seed", "two")
PACK = ("act", "pack", "--mode", "land")


def pack(name):
    return (*PACK, "--params", json.dumps({"name": name, "crate": {}}))


def environment(extra=None):
    env = {k: v for k, v in os.environ.items() if not k.startswith("BYOO_")}
    env["PYTHONPATH"] = str(HERE)
    env.update(extra or {})
    return env


@pytest.fixture
def user(tmp_path):
    """One user's place: a working folder, a binding file, and a runner of the console script there."""
    work = tmp_path / "work"
    work.mkdir()
    bindings = work / "bindings.json"
    bindings.write_text(
        json.dumps(
            {
                "bindings": [
                    {"instance": INSTANCE, "subject": "ana", "actor": "Ana", "role": "keeper"}
                ]
            }
        )
    )

    def run(*argv, environ=None):
        return subprocess.run(
            [
                str(SCRIPT),
                "--installed",
                BUNDLE,
                "--bindings",
                str(bindings),
                "--instance",
                INSTANCE,
                "--actor",
                "ana",
                "--json",
                *argv,
            ],
            capture_output=True,
            text=True,
            cwd=work,
            env=environment(environ),
            timeout=120,
            check=False,
        )

    run.work = work
    return run


def said(done):
    return json.loads(done.stdout)


def value(done):
    assert done.returncode == 0, (done.returncode, done.stdout, done.stderr)
    got = said(done)
    assert got["outcome"] == "result", got
    return got["value"]


def refusal_of(done, *kinds):
    """The refusal a command ended in: four parts, one of `kinds`, a status of 4, no traceback."""
    got = said(done)
    assert done.returncode == ERROR_STATUS, (done.returncode, done.stdout, done.stderr)
    assert got["outcome"] == "error" and got["kind"] in kinds, got
    assert got["kind"] != "surface:raised", got
    assert all(isinstance(got[k], str) and got[k] for k in ("found", "where", "required")), got
    assert "Traceback" not in done.stderr + done.stdout
    return got


def landed(user, store, *more, name="c3"):
    done = user("--store", str(store), *more, *pack(name))
    assert done.returncode == 0, (done.stdout, done.stderr)
    return done


def version_of(user, store, *more):
    return value(user("--store", str(store), *more, "state"))["version"]


def manifest_of(folder):
    return json.loads((Path(folder) / "manifest.json").read_text())


def started(user, store, *more):
    assert user("--store", str(store), *more, *START).returncode == 0


# ---- offered


def test_describe_offers_export_and_product_and_the_command_line_has_them(user, tmp_path):
    described = user("describe", "--entry", "crates")
    names = {o["name"] for o in value(described)["operations"]}
    assert {"surface.export", "surface.product"} <= names
    helped = user("--pairing", "crates", "export", "--help")
    assert helped.returncode == 0 and "product" in helped.stdout.lower()
    assert user("--pairing", "crates", "product", "--help").returncode == 0


# ---- with a store root


def test_a_started_and_landed_instance_has_a_product_the_user_can_find(user, tmp_path):
    store = tmp_path / "store"
    started(user, store)
    landed(user, store)
    got = value(user("--store", str(store), "product"))
    folder = tmp_path / "store-products"
    assert got["built"] is True and Path(got["folder"]) == folder
    assert not str(folder).startswith(str(store) + os.sep)
    names = {f["name"] for f in got["files"]}
    assert {"product.ttl", "product.md", "manifest.json"} <= names
    for f in got["files"]:
        assert Path(f["path"]).is_file() and Path(f["path"]).stat().st_size == f["size"]
        assert str(folder) in f["path"]
    assert got["version"] == version_of(user, store) == manifest_of(got["current"])["version"]
    assert got["manifest"]["pairing"]["entry"] == "crates" and got["manifest"]["landings"] >= 2
    assert all(p.name == ".scratch" or p.name.endswith(".git") for p in store.iterdir())


def test_a_landing_rebuilds_the_product_before_the_command_returns(user, tmp_path):
    store = tmp_path / "store"
    started(user, store)
    first = value(user("--store", str(store), "product"))
    landed(user, store, name="c3")
    second = value(user("--store", str(store), "product"))
    assert second["version"] != first["version"]
    assert second["version"] == version_of(user, store)
    assert second["manifest"]["landings"] == first["manifest"]["landings"] + 1
    landed(user, store, name="c4")
    third = value(user("--store", str(store), "product"))
    assert third["version"] == version_of(user, store) != second["version"]
    assert "c4" in (Path(third["current"]) / "product.md").read_text()


def test_the_option_and_the_variable_name_the_product_folder(user, tmp_path):
    store, chosen, other = tmp_path / "store", tmp_path / "chosen", tmp_path / "other"
    started(user, store, "--export", str(chosen))
    got = value(user("--store", str(store), "--export", str(chosen), "product"))
    assert Path(got["folder"]) == chosen and (chosen / INSTANCE / "current").exists()
    assert not (tmp_path / "store-products").exists()
    env = {"BYOO_SURFACE_EXPORT": str(other)}
    from_env = value(user("--store", str(store), "product", environ=env))
    assert (
        Path(from_env["folder"]) == other and from_env["built"] is False
    )  # nothing built there yet
    value(user("--store", str(store), "export", environ=env))
    assert (other / INSTANCE / "current" / "manifest.json").is_file()


def test_export_rebuilds_a_product_lost_or_damaged_outside_the_surface(user, tmp_path):
    store = tmp_path / "store"
    started(user, store)
    landed(user, store)
    before = value(user("--store", str(store), "product"))
    shutil.rmtree(Path(before["folder"]))
    gone = value(user("--store", str(store), "product"))
    assert gone["built"] is False and gone["folder"] == before["folder"] and not gone["files"]
    built = value(user("--store", str(store), "export"))
    assert built["rebuilt"] is True and built["built"] is True
    assert built["version"] == before["version"] == manifest_of(built["current"])["version"]
    (Path(built["current"]) / "manifest.json").write_text("not json")
    damaged = user("--store", str(store), "product")
    assert damaged.returncode == ERROR_STATUS and "Traceback" not in damaged.stdout + damaged.stderr
    mended = value(user("--store", str(store), "export"))
    assert manifest_of(mended["current"])["version"] == before["version"]
    assert value(user("--store", str(store), "product"))["built"] is True


# ---- with no folder set


def test_with_no_store_and_no_export_setting_the_operations_say_so_by_name(user):
    for command in ("export", "product"):
        got = refusal_of(user("--pairing", "crates", command), "surface:not-installed")
        assert "no product folder" in got["found"]
        assert "--export" in got["required"] and "--store" in got["required"]
    assert [p.name for p in user.work.iterdir()] == [
        "bindings.json"
    ]  # nothing was written anywhere


# ---- a folder that cannot be used


def test_a_product_folder_that_is_a_file_is_refused_and_left_alone(user, tmp_path):
    file = tmp_path / "afile"
    file.write_text("not a folder")
    got = refusal_of(
        user("--store", str(tmp_path / "s"), "--export", str(file), *START), "surface:bad-arguments"
    )
    assert "file" in got["found"] and "--export" in got["where"]
    assert file.read_text() == "not a folder" and not (tmp_path / "s").exists()


def test_a_product_folder_under_a_file_is_refused(user, tmp_path):
    file = tmp_path / "afile"
    file.write_text("x")
    got = refusal_of(user("--export", str(file / "sub"), "state"), "surface:bad-arguments")
    assert "under a file" in got["found"]


@pytest.mark.skipif(os.geteuid() == 0, reason="the superuser can write any folder")
def test_a_product_folder_this_user_cannot_write_is_refused(user, tmp_path):
    held = tmp_path / "readonly"
    held.mkdir()
    held.chmod(0o555)
    try:
        for folder in (held, held / "sub"):
            got = refusal_of(
                user("--store", str(tmp_path / "s"), "--export", str(folder), *START),
                "surface:bad-arguments",
            )
            assert "write" in got["found"]
        assert list(held.iterdir()) == []
    finally:
        held.chmod(0o755)


@pytest.mark.skipif(os.geteuid() == 0, reason="the superuser can write any folder")
def test_a_default_folder_next_to_a_store_in_an_unwritable_place_is_refused_by_name(user, tmp_path):
    parent = tmp_path / "parent"
    (parent / "store").mkdir(parents=True)
    parent.chmod(0o555)
    try:
        got = refusal_of(user("--store", str(parent / "store"), "state"), "surface:bad-arguments")
        assert "next to the store root" in got["where"] and "--export" in got["where"]
        assert "store-products" in got["where"], got  # the default folder is named
        assert "cannot write" in got["found"], got
    finally:
        parent.chmod(0o755)


def test_a_product_folder_inside_the_store_root_is_refused(user, tmp_path):
    store = tmp_path / "store"
    for inside in (store, store / "products"):
        got = refusal_of(
            user("--store", str(store), "--export", str(inside), *START), "surface:bad-arguments"
        )
        assert "store root" in got["found"]
    assert not store.exists()


def test_a_long_hostile_product_folder_name_is_shown_bounded(user, tmp_path):
    file = tmp_path / "afile"
    file.write_text("x")
    long = str(file) + "/" + "d" * 200 + "/" + "e" * 200
    done = user("--export", long, "state")
    refusal_of(done, "surface:bad-arguments")
    assert len(done.stdout) < 4000


# ---- the hosted form


HOSTED = textwrap.dedent(
    """
    import json, sys
    from byoo_surface.layer import operations as ops
    from byoo_surface.layer.identity import Claim, LOCAL
    from byoo_surface.mcp import operator, settings, __main__ as entry

    given = entry.parser(dict(__import__("os").environ)).parse_args(["--installed", "surface_kit:CRATES",
        "--instance", "yard-1", "--bindings", sys.argv[1], "--store", sys.argv[2]])
    s = settings.resolve(given)
    surface = operator.surface(s)
    operator.prepare(s)
    claim = Claim(LOCAL, "ana")
    out = {}
    out["before"] = ops.call(surface, claim, "yard-1", "surface.product", {}).built
    started = ops.call(surface, claim, "yard-1", "surface.start",
                       {"entry": "crates", "justification": "j", "seed": "two"})
    out["started"] = type(started).__name__
    out["landed"] = type(ops.call(surface, claim, "yard-1", "act.pack", {"mode": "land",
        "params": {"name": "c3", "crate": {}}, "justification": "j"})).__name__
    got = ops.call(surface, claim, "yard-1", "surface.product", {})
    out["built"] = got.built
    out["folder"] = got.folder
    out["version"] = got.version
    bare = operator.surface(settings.resolve(entry.parser({}).parse_args(
        ["--installed", "surface_kit:CRATES", "--instance", "yard-1", "--bindings", sys.argv[1]])))
    out["bare"] = ops.call(bare, claim, "yard-1", "surface.export", {}).kind
    out["same_function"] = operator.attach.attach is __import__("byoo_surface.cli.local", fromlist=["x"]).attach.attach
    print(json.dumps(out))
    """
)


def test_the_hosted_form_attaches_the_exporter_by_the_same_function(user, tmp_path):
    store = tmp_path / "hosted-store"
    done = subprocess.run(
        [sys.executable, "-c", HOSTED, str(user.work / "bindings.json"), str(store)],
        capture_output=True,
        text=True,
        cwd=user.work,
        env=environment(),
        timeout=120,
        check=False,
    )
    assert done.returncode == 0, (done.stdout, done.stderr)
    got = json.loads(done.stdout.splitlines()[-1])
    assert got["same_function"] is True and got["before"] is False and got["built"] is True
    assert (
        got["bare"] == "surface:not-installed"
    )  # no store and no folder: the refusal, in the hosted form too
    assert Path(got["folder"]) == tmp_path / "hosted-store-products"
    assert manifest_of(Path(got["folder"]) / INSTANCE / "current")["version"] == got["version"]


# ---- what a client is told of the two tools


def test_the_mcp_tools_list_marks_export_as_writing_files_and_product_as_read_only():
    probe = (
        "import json, sys\n"
        "sys.path.insert(0, sys.argv[1])\n"
        "from byoo_surface.layer import catalogue\n"
        "from byoo_surface.mcp import tools\n"
        "import surface_kit\n"
        "got = tools.tools(catalogue.catalogue(surface_kit.CRATES.pairing))\n"
        "print(json.dumps({t['name']: t['annotations'] for t in got}))\n"
    )
    done = subprocess.run(
        [sys.executable, "-c", probe, str(HERE)], capture_output=True, text=True, check=False
    )
    assert done.returncode == 0, done.stderr
    marks = json.loads(done.stdout)
    assert marks["surface.export"] == {"readOnlyHint": False, "idempotentHint": True}
    assert marks["surface.product"] == {"readOnlyHint": True}
    assert marks["surface.state"] == {"readOnlyHint": True}
    assert marks["surface.snapshot"] == {"readOnlyHint": False}
    assert all("idempotentHint" not in v for k, v in marks.items() if k != "surface.export")

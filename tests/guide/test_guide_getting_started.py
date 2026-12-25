"""R-1, R-2, R-3, R-5 (WP8, unit W-B2): the getting-started paths, heavy (SCAT) and light (ANT), are run as written.

Each path is a page of `docs/guide/` whose fenced `sh` blocks hold the commands and whose `text` blocks hold the
results a user will see. This module reads the page back and plays it, in an empty temporary folder, through the
installed command (`byoo-surface`, as a subprocess, the environment's own), and checks:

- every `byoo-surface` command runs, in order, and exits with the status the page states (`# exits N` after the
  command; none stated means 0);
- the `text` block after a command is the result: each of its lines, a line holding `...` taking any text, and a
  line that is only `...` any lines, is found in the command's output, in order;
- `export NAME=VALUE` sets the command's environment, `cat > FILE <<'EOF'` writes a file, and `HANDLE` in a
  command is the handle the last trial printed; the lines that install (`uv`, `source`) are not run;
- the path's own claims: the entry's attributes are read through the surface and their keys are named in the
  page (R-3); the product `product` names exists, with its files, and says who did what and with what words
  (R-1); the page names the one thing that is not offered where it says so (SCAT's other page-changing
  actions); the user's set lists the page.

The hosted form: the same commands take `--service URL` and a token (`BYOO_SURFACE_TOKEN`) instead of the local
settings. One test runs them against an in-process hosted service, to check the way the commands are given; the
test against the running disposable form (it serves a synthetic pairing, not SCAT or ANT) runs only when
`BYOO_GUIDE_DISPOSABLE` and `BYOO_GUIDE_DISPOSABLE_CA` name it, and skips otherwise. Run it with:

    deploy/disposable/up.sh        (after: docker compose --file deploy/compose.yaml build; docker pull caddy:2.8.4-alpine)
    BYOO_GUIDE_DISPOSABLE=127.0.0.1:8443 BYOO_GUIDE_DISPOSABLE_CA=root.crt uv run --frozen --all-packages \\
        pytest tests/guide/test_guide_getting_started.py -k disposable
    deploy/disposable/reset.sh

with `root.crt` the proxy's root certificate copied out as `deploy/README.md` says.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
GUIDE = ROOT / "docs" / "guide"
BIN = Path(sys.executable).parent
PROGRAM = "byoo-surface"
FENCE = re.compile(r"^```(\w*)\n(.*?)^```", re.DOTALL | re.MULTILINE)
NOT_RUN = ("uv ", "source ")
HANDLE = re.compile(r"^handle: (\S+)$", re.MULTILINE)


@dataclass
class Step:
    argv: list[str]
    line: str
    exits: int
    shown: list[str] = field(default_factory=list)


@dataclass
class Played:
    steps: list[Step]
    outputs: list[str]
    env: dict[str, str]
    cwd: Path


def read_page(name: str) -> list[tuple[str, str]]:
    return [(lang, body) for lang, body in FENCE.findall((GUIDE / name).read_text())]


def parse(name: str) -> list[object]:
    """The page as a list of items in order: ('env', K, V), ('file', path, text), a Step."""
    items: list[object] = []
    blocks = read_page(name)
    last: Step | None = None
    for lang, body in blocks:
        if lang == "text":
            assert last is not None, f"{name}: a result block with no command before it"
            last.shown = body.rstrip("\n").split("\n")
            last = None
            continue
        if lang != "sh":
            continue
        lines = body.split("\n")
        i = 0
        while i < len(lines):
            line = lines[i]
            i += 1
            if not line.strip():
                continue
            if line.startswith(NOT_RUN):
                continue
            m = re.match(r"cat > (\S+) <<'EOF'$", line)
            if m:
                text = []
                while lines[i] != "EOF":
                    text.append(lines[i])
                    i += 1
                i += 1
                items.append(("file", m.group(1), "\n".join(text) + "\n"))
                continue
            if line.startswith("export "):
                for word in shlex.split(line)[1:]:
                    k, _, v = word.partition("=")
                    items.append(("env", k, v))
                continue
            assert line.startswith(PROGRAM + " "), (
                f"{name}: a line that is not understood: {line!r}"
            )
            while line.endswith("\\"):
                line = line[:-1] + lines[i].strip()
                i += 1
            exits = re.search(r"#\s*exits (\d+)\s*$", line)
            words = shlex.split(line, comments=True)
            last = Step(words, line, int(exits.group(1)) if exits else 0)
            items.append(last)
    return items


def matches(shown: list[str], actual: str) -> str | None:
    """None when each shown line is found in `actual`, in order; else the first line not found."""
    have = [ln.strip() for ln in actual.split("\n")]
    at = 0
    for raw in shown:
        want = raw.strip()
        if want in ("", "..."):
            continue
        pattern = re.compile(".*".join(re.escape(part) for part in want.split("...")))
        for j in range(at, len(have)):
            if pattern.fullmatch(have[j]):
                at = j + 1
                break
        else:
            return raw
    return None


def clean_env() -> dict[str, str]:
    return {k: v for k, v in os.environ.items() if not k.startswith("BYOO_")}


def play(name: str, cwd: Path) -> Played:
    env = clean_env()
    steps: list[Step] = []
    outputs: list[str] = []
    handle = ""
    for item in parse(name):
        if isinstance(item, tuple) and item[0] == "env":
            env[item[1]] = item[2]
        elif isinstance(item, tuple) and item[0] == "file":
            (cwd / item[1]).write_text(item[2])
        else:
            step = item
            argv = [str(BIN / PROGRAM), *[w.replace("HANDLE", handle) for w in step.argv[1:]]]
            done = subprocess.run(
                argv, cwd=cwd, env=env, capture_output=True, text=True, timeout=120, check=False
            )
            out = done.stdout + done.stderr
            where = f"{name}: {step.line}\n{out[:1500]}"
            assert "Traceback" not in out, where
            assert done.returncode == step.exits, (
                f"exit {done.returncode}, not {step.exits}: {where}"
            )
            if step.shown:
                missing = matches(step.shown, out)
                assert missing is None, (
                    f"the result shows {missing!r}, which did not appear: {where}"
                )
            found = HANDLE.findall(out)
            handle = found[-1] if found else handle
            steps.append(step)
            outputs.append(out)
    return Played(steps, outputs, env, cwd)


def attribute_keys(played: Played, entry: str) -> list[str]:
    """The keys of the entry's attributes, as the surface prints them (the second-level lines)."""
    run = subprocess.run(
        [str(BIN / PROGRAM), "--installed", entry, "attributes", "--entry", entry, "--json"],
        cwd=played.cwd,
        env=clean_env(),
        capture_output=True,
        text=True,
        timeout=120,
        check=True,
    )
    return list(json.loads(run.stdout)["value"]["attributes"])


def product_of(played: Played) -> Path:
    """The `current` folder the last `product` command named, which must exist with its three files."""
    for step, out in zip(reversed(played.steps), reversed(played.outputs), strict=True):
        if step.argv[1:] and "product" in step.argv[1:] and "folder:" in out:
            current = re.search(r"^current: (.+)$", out, re.MULTILINE)
            assert current, out
            folder = Path(current.group(1))
            assert folder.is_dir(), folder
            for name in ("product.md", "product.ttl", "manifest.json"):
                assert (folder / name).is_file(), (folder, name)
            return folder
    raise AssertionError("the path never runs `product`")


# ---- the pages are played ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def heavy(tmp_path_factory):
    return play("heavy.md", tmp_path_factory.mktemp("heavy"))


@pytest.fixture(scope="module")
def light(tmp_path_factory):
    return play("light.md", tmp_path_factory.mktemp("light"))


def kinds(played: Played) -> list[str]:
    """The kinds of the refusals and errors the path met (each one's own top-level `kind`), in order."""
    found = []
    for out in played.outputs:
        found += re.findall(r'^  "kind": "([^"]+)"', out, re.MULTILINE)
    return found


def test_the_heavy_path_runs_as_written_and_shows_the_results_it_states(heavy):
    assert len(heavy.steps) >= 12
    assert (
        sum(1 for s in heavy.steps if s.shown) >= 10
    )  # a result is stated for the steps that matter


def test_the_heavy_path_reads_the_attributes_and_names_every_key(heavy):
    text = (GUIDE / "heavy.md").read_text()
    keys = attribute_keys(heavy, "scat")
    assert len(keys) == 4
    for key in keys:
        assert key in text, key  # R-3: every key the entry states is carried or named by the path
    assert "cite" in text  # and the page says how to cite them in a reason


def test_the_heavy_path_lands_through_the_step_and_meets_each_rule_it_names(heavy):
    assert kinds(heavy) == ["guard-failed", "decider-not-allowed", "not-permitted"]
    versions = [re.search(r"^version: (\w{40})$", o, re.MULTILINE) for o in heavy.outputs]
    landed = [v.group(1) for v in versions if v]
    assert len(set(landed)) >= 4  # start, stub, set_status, ... each made a new state version


def test_the_heavy_path_exports_a_product_with_its_provenance(heavy):
    folder = product_of(heavy)
    md = (folder / "product.md").read_text()
    assert "## Landings" in md and '"@start"' in md and '"stub"' in md and '"set_status"' in md
    assert 'attesting over "set_status' in md and "signed: the page is started" in md
    manifest = json.loads((folder / "manifest.json").read_text())
    assert {"version", "digest", "outputs"} <= set(manifest)
    assert manifest["pairing"]["entry"] == "scat"
    assert (folder / "product.ttl").read_text().strip()


def test_the_heavy_path_says_what_is_not_offered():
    text = (GUIDE / "heavy.md").read_text()
    assert "**not offered**" in text and "`stub`" in text and "`set_status`" in text


def test_the_light_path_runs_as_written_and_shows_the_results_it_states(light):
    assert len(light.steps) >= 12
    assert sum(1 for s in light.steps if s.shown) >= 10


def test_the_light_path_reads_the_attributes_and_names_every_key(light):
    text = (GUIDE / "light.md").read_text()
    keys = attribute_keys(light, "ant")
    assert len(keys) == 4
    for key in keys:
        assert key in text, key
    assert "cite" in text


def test_the_light_path_trials_then_lands_reads_refusals_and_waives(light):
    assert kinds(light) == ["not-in-state-space", "plan-without-person", "declaration-unmet"]
    handles = [h for out in light.outputs for h in HANDLE.findall(out)]
    assert len(handles) == 1  # one trial, landed by its handle
    waived = [o for s, o in zip(light.steps, light.outputs, strict=True) if "findings" in s.argv]
    assert any("waived: true" in o for o in waived)


def test_the_light_path_exports_a_product_with_its_provenance(light):
    folder = product_of(light)
    md = (folder / "product.md").read_text()
    for action in ('"@start"', '"ingest"', '"create_record"', '"edit_record"', '"waive"'):
        assert action in md, action
    assert "the carrier is named in chapter 3" in md  # the words a person gave, in the product
    manifest = json.loads((folder / "manifest.json").read_text())
    assert manifest["pairing"]["entry"] == "ant"
    assert (folder / "product.ttl").read_text().strip()


def test_the_light_path_uses_the_case_the_guide_credits():
    text = (GUIDE / "light.md").read_text()
    assert "hotel-keys" in text and "CC-BY-4.0" in text and "d71b34e" in text


def test_the_users_set_lists_both_paths_and_links_them():
    readme = (GUIDE / "README.md").read_text()
    assert "(heavy.md)" in readme and "(light.md)" in readme
    for name in ("heavy.md", "light.md"):
        assert (GUIDE / name).is_file()


def test_the_matcher_finds_lines_in_order_with_wildcards_and_reports_the_first_missing():
    actual = "a: 1\nb:\n  c: xyz\nd: 4\n"
    assert matches(["a: 1", "...", "c: ...", "d: 4"], actual) is None
    assert matches(["d: 4", "a: 1"], actual) == "a: 1"  # out of order
    assert matches(["a: 2"], actual) == "a: 2"
    assert matches(["c: x...z"], actual) is None


def test_a_changed_result_on_the_page_is_caught(tmp_path, monkeypatch):
    """The probe of R-2: a page whose stated result is changed fails its own test."""
    page = (
        (GUIDE / "heavy.md").read_text().replace("    status: stub\n", "    status: finished\n", 1)
    )
    (tmp_path / "scratch").mkdir()
    scratch = tmp_path / "guide"
    scratch.mkdir()
    (scratch / "heavy.md").write_text(page)
    monkeypatch.setattr(sys.modules[__name__], "GUIDE", scratch)
    work = tmp_path / "work"
    work.mkdir()
    with pytest.raises(AssertionError, match="did not appear"):
        play("heavy.md", work)


# ---- the hosted form --------------------------------------------------------------------------------

ADDRESS = os.environ.get("BYOO_GUIDE_DISPOSABLE")
ROOT_CERT = os.environ.get("BYOO_GUIDE_DISPOSABLE_CA")

RESOLVE = (
    "import socket, sys\n"
    "real = socket.getaddrinfo\n"
    "socket.getaddrinfo = lambda h, *a, **k: real('127.0.0.1' if h == 'surface.test' else h, *a, **k)\n"
    "from byoo_surface.cli.main import main\n"
    "raise SystemExit(main())\n"
)


def remote(url: str, token: str, *words: str, env: dict[str, str] | None = None):
    """The command line in remote mode: `--service URL`, the token in `BYOO_SURFACE_TOKEN`. `surface.test`
    (the disposable form's name) is resolved to this machine inside the process, so no hosts file is edited."""
    full = {**clean_env(), "BYOO_SURFACE_TOKEN": token, **(env or {})}
    return subprocess.run(
        [sys.executable, "-c", RESOLVE, "--service", url, *words],
        env=full,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )


def test_the_remote_form_takes_the_commands_the_pages_use(tmp_path):
    """`--service URL` with a token reads the entry and the state of a hosted instance, as the pages say."""
    sys.path.insert(0, str(ROOT / "tests" / "surface"))
    from byoo_surface.stores.git import GitStore
    from test_hosted_git import hosted

    with hosted("ant", GitStore(tmp_path / "repos"), "ant-1") as url:
        started = remote(
            url,
            "t-ana",
            "start",
            "--entry",
            "ant",
            "--seed",
            "hotel-keys",
            "--justification",
            "first state",
        )
        assert started.returncode == 0, started.stdout + started.stderr
        entries = remote(url, "t-bo", "entries")
        assert entries.returncode == 0 and "name: ant" in entries.stdout
        state = remote(url, "t-bo", "state")
        assert state.returncode == 0 and "hotel-keys" in state.stdout
        who = remote(url, "t-bo", "whoami")
        assert who.returncode == 0 and "role: " in who.stdout


@pytest.mark.skipif(
    not (ADDRESS and ROOT_CERT),
    reason="BYOO_GUIDE_DISPOSABLE and BYOO_GUIDE_DISPOSABLE_CA name no running disposable form",
)
def test_the_running_disposable_form_takes_the_remote_commands_of_the_pages():
    """The disposable service (a synthetic pairing, `crates`) with the bearer values `up.sh` made for this run."""
    held = json.loads((ROOT / "deploy" / "disposable" / "run" / "bearers.json").read_text())
    token = next(t for t, who in held["bearers"].items() if who == "ana")
    port = ADDRESS.rpartition(":")[2]
    url = f"https://surface.test:{port}/mcp"
    env = {"SSL_CERT_FILE": ROOT_CERT}
    who = remote(url, token, "whoami", env=env)
    assert who.returncode == 0, who.stdout + who.stderr
    assert "test: true" in who.stdout
    entries = remote(url, token, "entries", env=env)
    assert (
        entries.returncode == 0
        and "name: crates" in entries.stdout
        and "accepted: true" in entries.stdout
    )

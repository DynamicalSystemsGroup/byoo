"""WP36-E5: R-3's static check of the image's Containerfile (S13's A; C-B5.23). Nothing is built.

The file parses in the Dockerfile format's shape (continuations joined, comments dropped, each line a
known instruction), names the pinned engine release and its recorded SHA-256, and holds what S13's
recommendation lists: two stages, bases by digest, uv by version and digest, the lock installed as
locked, the closure's own pins, a numeric user, one volume, a health check and entry point in exec form.
"""

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parents[1] / "research" / "reuse" / "roundtrip" / "node"))

import fetch

INSTRUCTIONS = {"FROM", "COPY", "ADD", "ENV", "WORKDIR", "RUN", "USER", "VOLUME", "HEALTHCHECK"}
INSTRUCTIONS |= {"ENTRYPOINT", "CMD", "ARG", "LABEL", "EXPOSE", "SHELL", "STOPSIGNAL", "ONBUILD"}
PINS = {"grpcio-tools==1.86.1", "grpcio==1.86.1", "protobuf==7.37.1", "websockets==17.4"}
PINS |= {"mcp==2.4.1", "click==8.5.1"}
"""The closure's ``uv run --with`` pins: the fishery's runs' and S12's two."""
DIGEST = r"@sha256:[0-9a-f]{64}"


def parsed(path=HERE / "Containerfile"):
    """Each instruction as ``(word, rest)``, continuations joined and comments dropped."""
    text = re.sub(r"\\\n\s*", " ", path.read_text())
    lines = [x.strip() for x in text.splitlines()]
    return [tuple(x.split(None, 1)) for x in lines if x and not x.startswith("#")]


def test_r_3_the_containerfile_parses_and_names_the_pinned_engine_release():
    got = parsed()
    assert all(w in INSTRUCTIONS and len(x) > 0 for w, x in got), got
    adds = [x for w, x in got if w == "ADD"]
    (engine,) = [x for x in adds if "cometbft" in x]
    tag, sha = fetch.PIN["tag"], fetch.PIN["sha256"]["linux_amd64"]
    assert f"--checksum=sha256:{sha}" in engine and f"/download/{tag}/" in engine
    assert engine.split()[1].startswith(fetch.PREFIX)  # only the CometBFT project's releases


def test_s13_two_stages_pinned_by_digest_and_the_lock_installed_as_locked():
    got = parsed()
    stages = [x for w, x in got if w == "FROM"]
    assert len(stages) == 2 and stages[0].endswith(" AS build")
    assert all(
        s.startswith("--platform=linux/amd64 ") for s in stages
    )  # the engine's recorded build
    assert all(re.search(DIGEST, s) for s in stages) and "latest" not in str(got)
    (uv,) = [x for w, x in got if w == "COPY" and "astral-sh/uv" in x]
    assert re.search(r"uv:\d+\.\d+\.\d+" + DIGEST, uv)
    runs = [x for w, x in got if w == "RUN"]
    assert any("uv sync --frozen --no-dev --no-editable" in r for r in runs)
    (pins,) = [r for r in runs if "uv pip install" in r]
    assert {p for p in pins.split() if "==" in p} == PINS


def test_s13_a_numeric_user_one_volume_and_exec_forms():
    got = parsed()
    final = got[[w for w, _ in got].index("FROM", 1) :]
    words = dict(final)
    assert re.fullmatch(r"\d+:\d+", words["USER"]) and words["USER"].split(":")[0] != "0"
    assert [w for w, _ in got].count("VOLUME") == 1 and json.loads(words["VOLUME"])
    assert words["HEALTHCHECK"].startswith("CMD [") and json.loads(words["HEALTHCHECK"][4:])
    entry = json.loads(words["ENTRYPOINT"])
    assert entry[0] == "python" and entry[1].endswith("closure/adapter/seam.py")
    assert (HERE.parent / "adapter" / "seam.py").exists()  # the one process: node and app together
